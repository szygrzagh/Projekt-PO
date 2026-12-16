import pytest

from backtester.exceptions import (
    BacktesterError,
    CorruptedMarketDataException,
    InsufficientFundsException,
    InvalidOrderPriceException,
    InvalidOrderQuantityException,
    InvalidParameterException,
)


@pytest.mark.parametrize(
    "exc",
    [
        CorruptedMarketDataException,
        InvalidOrderPriceException,
        InsufficientFundsException,
        InvalidOrderQuantityException,
        InvalidParameterException,
    ],
)
def test_all_custom_exceptions_share_base(exc):
    assert issubclass(exc, BacktesterError)


def test_base_error_catches_specific_one():
    with pytest.raises(BacktesterError):
        raise InsufficientFundsException("brak środków")