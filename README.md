# Backtester

Silnik algorytmicznego tradingu i backtestingu (CLI, Python).

Projekt w trakcie tworzenia.

## Rejestr użycia LLM

| Plik / fragment | Narzędzie | Do czego użyto i jak zweryfikowano |
|---|---|---|
| `pyproject.toml` | Claude | wygenerowana konfiguracja pakietu; przeczytano, weryfikacja przebiegiem CI |
| `src/backtester/__init__.py` | Claude | wygenerowany szkielet pakietu z wersją; przeczytano, weryfikacja testem kontrolnym w CI |
| `tests/test_version.py` | Claude | wygenerowany test kontrolny; weryfikacja uruchomieniem w CI |
| `.github/workflows/ci.yml` | Claude | wygenerowany workflow GitHub Actions; weryfikacja przebiegiem w zakładce Actions |
| `README.md` | Claude | wygenerowany stub i tabela rejestru, uzupełnione ręcznie |
| `src/backtester/exceptions.py` | Claude | wygenerowana hierarchia wyjątków; przeczytano, weryfikacja testami w CI |
| `tests/test_exceptions.py` | Claude | wygenerowane testy wyjątków; weryfikacja uruchomieniem w CI |
| `src/backtester/data/candle.py` | Claude | konsultacja struktury klasy Candle i walidacji; weryfikacja testami w CI |
| `tests/test_candle.py` | Claude | konsultacja przypadków testowych (brzegowe i błędne dane); weryfikacja w CI |