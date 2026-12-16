from decimal import Decimal
from pathlib import Path

import pytest

from backtester.data import Candle, CsvDataFeed, DataFeed
from backtester.exceptions import CorruptedMarketDataException

HEADER = "timestamp,open,high,low,close,volume\n"
SAMPLE = Path(__file__).resolve().parent.parent / "data" / "sample.csv"


def write(tmp_path, body, header=HEADER):
    path = tmp_path / "data.csv"
    path.write_text(header + body, encoding="utf-8")
    return path


def test_datafeed_cannot_be_instantiated():
    with pytest.raises(TypeError):
        DataFeed()


def test_csv_feed_is_a_datafeed():
    assert issubclass(CsvDataFeed, DataFeed)


def test_loads_sample_file():
    candles = list(CsvDataFeed(SAMPLE))
    assert len(candles) == 90
    assert all(isinstance(c, Candle) for c in candles)
    assert candles[0].open == Decimal("100.00")


def test_candles_are_chronological():
    candles = list(CsvDataFeed(SAMPLE))
    assert [c.timestamp for c in candles] == sorted(c.timestamp for c in candles)


def test_empty_file_with_header_yields_nothing(tmp_path):
    assert list(CsvDataFeed(write(tmp_path, ""))) == []


def test_missing_file_raises(tmp_path):
    with pytest.raises(CorruptedMarketDataException, match="Nie znaleziono"):
        list(CsvDataFeed(tmp_path / "nope.csv"))


def test_missing_column_raises(tmp_path):
    path = write(tmp_path, "2026-01-01T00:00:00,1,1,1,1\n", header="timestamp,open,high,low,close\n")
    with pytest.raises(CorruptedMarketDataException, match="volume"):
        list(CsvDataFeed(path))


def test_non_numeric_price_raises_with_line_number(tmp_path):
    path = write(tmp_path, "2026-01-01T00:00:00,abc,2,1,1,10\n")
    with pytest.raises(CorruptedMarketDataException, match="Linia 2"):
        list(CsvDataFeed(path))


def test_bad_timestamp_raises(tmp_path):
    path = write(tmp_path, "not-a-date,1,2,1,1,10\n")
    with pytest.raises(CorruptedMarketDataException):
        list(CsvDataFeed(path))


def test_inconsistent_candle_raises_with_line_number(tmp_path):
    path = write(tmp_path, "2026-01-01T00:00:00,10,9,8,10,5\n")
    with pytest.raises(CorruptedMarketDataException, match="Linia 2"):
        list(CsvDataFeed(path))


def test_non_chronological_rows_raise(tmp_path):
    body = "2026-01-02T00:00:00,10,11,9,10,5\n2026-01-01T00:00:00,10,11,9,10,5\n"
    with pytest.raises(CorruptedMarketDataException, match="chronologicznie"):
        list(CsvDataFeed(write(tmp_path, body)))


def test_file_with_bom_is_loaded(tmp_path):
    path = tmp_path / "excel.csv"
    path.write_text(HEADER + "2026-01-01T00:00:00,10,11,9,10,5\n", encoding="utf-8-sig")
    assert len(list(CsvDataFeed(path))) == 1


def test_wrong_encoding_raises(tmp_path):
    path = tmp_path / "cp1250.csv"
    path.write_bytes(HEADER.encode("utf-8") + "żółw,10,11,9,10,5\n".encode("cp1250"))
    with pytest.raises(CorruptedMarketDataException, match="UTF-8"):
        list(CsvDataFeed(path))


def test_directory_instead_of_file_raises(tmp_path):
    with pytest.raises(CorruptedMarketDataException, match="Nie można otworzyć"):
        list(CsvDataFeed(tmp_path))


def test_mixed_timezones_raise_with_line_number(tmp_path):
    body = "2026-01-01T00:00:00,10,11,9,10,5\n2026-01-02T00:00:00+00:00,10,11,9,10,5\n"
    with pytest.raises(CorruptedMarketDataException, match="Linia 3.*stref"):
        list(CsvDataFeed(write(tmp_path, body)))
