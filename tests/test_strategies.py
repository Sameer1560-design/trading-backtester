import pandas as pd
import pytest

from backtester.strategies import sma_crossover


def make_prices(closes):
    dates = pd.date_range("2024-01-01", periods=len(closes), freq="D")
    return pd.DataFrame({"Close": closes}, index=dates)


def test_rising_prices_end_in_market():
    prices = make_prices(list(range(1, 61)))
    position = sma_crossover(prices, short_window=5, long_window=20)
    assert position.iloc[-1] == 1


def test_falling_prices_end_in_cash():
    prices = make_prices(list(range(60, 0, -1)))
    position = sma_crossover(prices, short_window=5, long_window=20)
    assert position.iloc[-1] == 0


def test_no_position_before_enough_history():
    prices = make_prices(list(range(1, 61)))
    position = sma_crossover(prices, short_window=5, long_window=20)
    assert (position.iloc[:19] == 0).all()


def test_invalid_windows_raise_error():
    prices = make_prices(list(range(1, 61)))
    with pytest.raises(ValueError):
        sma_crossover(prices, short_window=20, long_window=5)
