"""Własne wyjątki projektu.

Wszystkie dziedziczą po BacktesterError, dzięki czemu CLI może złapać
jeden typ i wyświetlić czytelny komunikat zamiast surowego stack trace'a.
"""


class BacktesterError(Exception):
    """Bazowy wyjątek całej aplikacji."""


class CorruptedMarketDataException(BacktesterError):
    """Dane rynkowe są uszkodzone lub niespójne (np. high < low)."""


class InvalidOrderPriceException(BacktesterError):
    """Cena zlecenia jest niepoprawna (np. ujemna)."""


class InsufficientFundsException(BacktesterError):
    """Brak wystarczających środków lub depozytu zabezpieczającego."""