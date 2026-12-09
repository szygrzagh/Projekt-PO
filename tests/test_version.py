import backtester


def test_package_exposes_version():
    assert backtester.__version__ == "0.0.1"
