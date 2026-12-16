from dataclasses import FrozenInstanceError
from datetime import datetime
from decimal import Decimal

import pytest

from backtester.data import Candle
from backtester.exceptions import CorruptedMarketDataException

TS = datetime(2026, 1, 1)


def make(open="100", high="105", low="95", close="102", volume="10"):
    return Candle(TS, Decimal(open), Decimal(high), Decimal(low), Decimal(close), Decimal(volume))


def test_valid_candle_is_created():
    candle = make()
    assert candle.close == Decimal("102")


def test_candle_is_immutable():
    candle = make()
    with pytest.raises(FrozenInstanceError):
        candle.close = Decimal("1")


def test_flat_candle_is_valid():
    candle = make("100", "100", "100", "100", "0")
    assert candle.volume == 0


@pytest.mark.parametrize("field", ["open", "high", "low", "close"])
def test_non_positive_price_rejected(field):
    with pytest.raises(CorruptedMarketDataException):
        make(**{field: "0"})


def test_negative_volume_rejected():
    with pytest.raises(CorruptedMarketDataException):
        make(volume="-1")


def test_high_below_close_rejected():
    with pytest.raises(CorruptedMarketDataException):
        make(high="101", close="102")


def test_low_above_open_rejected():
    with pytest.raises(CorruptedMarketDataException):
        make(low="101", open="100")


@pytest.mark.parametrize("field", ["open", "high", "low", "close", "volume"])
@pytest.mark.parametrize("value", ["Infinity", "NaN"])
def test_non_finite_value_rejected(field, value):
    with pytest.raises(CorruptedMarketDataException, match="skończonymi"):
        make(**{field: value})
