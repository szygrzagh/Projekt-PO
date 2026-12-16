from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

from backtester.exceptions import CorruptedMarketDataException


@dataclass(frozen=True, slots=True)
class Candle:
    """Niezmienna świeca OHLCV.

    Walidacja odbywa się w konstruktorze, więc nie da się utworzyć
    świecy o niespójnych danych (hermetyzacja + obsługa błędów).
    Ceny to Decimal, żeby uniknąć błędów zaokrągleń float w obliczeniach finansowych.
    """

    timestamp: datetime
    open: Decimal
    high: Decimal
    low: Decimal
    close: Decimal
    volume: Decimal

    def __post_init__(self) -> None:
        prices = (self.open, self.high, self.low, self.close)
        if not all(v.is_finite() for v in (*prices, self.volume)):
            raise CorruptedMarketDataException(
                f"Ceny i wolumen muszą być liczbami skończonymi: {self.timestamp}"
            )
        if any(p <= 0 for p in prices):
            raise CorruptedMarketDataException(
                f"Ceny muszą być dodatnie: {self.timestamp}"
            )
        if self.volume < 0:
            raise CorruptedMarketDataException(
                f"Wolumen nie może być ujemny: {self.timestamp}"
            )
        if self.high < max(self.open, self.close, self.low):
            raise CorruptedMarketDataException(
                f"High jest niższe niż pozostałe ceny: {self.timestamp}"
            )
        if self.low > min(self.open, self.close, self.high):
            raise CorruptedMarketDataException(
                f"Low jest wyższe niż pozostałe ceny: {self.timestamp}"
            )