from __future__ import annotations

import csv
from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Iterator, TextIO

from backtester.data.candle import Candle
from backtester.exceptions import CorruptedMarketDataException

REQUIRED_COLUMNS = ("timestamp", "open", "high", "low", "close", "volume")


class DataFeed(ABC):
    """Abstrakcja źródła danych.

    Silnik backtestu zna tylko ten interfejs, więc CSV można podmienić
    na JSON albo API bez żadnych zmian w silniku (abstrakcja + polimorfizm).
    """

    @abstractmethod
    def __iter__(self) -> Iterator[Candle]:
        """Zwraca świece w kolejności chronologicznej."""


class CsvDataFeed(DataFeed):
    """Wczytuje świece z pliku CSV (kolumny: timestamp,open,high,low,close,volume)."""

    def __init__(self, path: str | Path) -> None:
        self._path = Path(path)

    def __iter__(self) -> Iterator[Candle]:
        try:
            # utf-8-sig czyta zwykłe UTF-8 oraz pliki z BOM zapisane w Excelu
            handle = self._path.open(newline="", encoding="utf-8-sig")
        except FileNotFoundError as exc:
            raise CorruptedMarketDataException(
                f"Nie znaleziono pliku z danymi: {self._path}"
            ) from exc
        except OSError as exc:  # np. ścieżka do folderu albo brak uprawnień
            raise CorruptedMarketDataException(
                f"Nie można otworzyć pliku z danymi: {self._path}"
            ) from exc

        with handle:
            try:
                yield from self._read_candles(handle)
            except UnicodeDecodeError as exc:
                raise CorruptedMarketDataException(
                    f"Plik nie jest zapisany w UTF-8: {self._path}"
                ) from exc

    def _read_candles(self, handle: TextIO) -> Iterator[Candle]:
        reader = csv.DictReader(handle)
        missing = [c for c in REQUIRED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise CorruptedMarketDataException(
                f"Brak wymaganych kolumn: {', '.join(missing)}"
            )

        previous: datetime | None = None
        for line_no, row in enumerate(reader, start=2):  # linia 1 to nagłówek
            candle = self._parse_row(row, line_no)
            if previous is not None:
                # Python nie umie porównać daty ze strefą z datą bez strefy
                if (candle.timestamp.tzinfo is None) != (previous.tzinfo is None):
                    raise CorruptedMarketDataException(
                        f"Linia {line_no}: pomieszane daty ze strefą czasową i bez strefy"
                    )
                if candle.timestamp <= previous:
                    raise CorruptedMarketDataException(
                        f"Linia {line_no}: znaczniki czasu nie rosną chronologicznie"
                    )
            previous = candle.timestamp
            yield candle

    @staticmethod
    def _parse_row(row: dict[str, str], line_no: int) -> Candle:
        try:
            return Candle(
                timestamp=datetime.fromisoformat(row["timestamp"]),
                open=Decimal(row["open"]),
                high=Decimal(row["high"]),
                low=Decimal(row["low"]),
                close=Decimal(row["close"]),
                volume=Decimal(row["volume"]),
            )
        except (ValueError, InvalidOperation, TypeError) as exc:
            raise CorruptedMarketDataException(
                f"Linia {line_no}: niepoprawne dane ({exc})"
            ) from exc
        except CorruptedMarketDataException as exc:
            raise CorruptedMarketDataException(f"Linia {line_no}: {exc}") from exc