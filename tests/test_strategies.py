import pandas as pd
import pytest

from backtester.strategies import breakout, rsi, rsi_reversion, sma_crossover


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


def test_rsi_is_100_when_prices_only_rise():
    close = pd.Series(range(1, 41), dtype=float)
    assert rsi(close).iloc[-1] == pytest.approx(100)


def test_rsi_stays_between_0_and_100():
    close = pd.Series([100, 102, 99, 101, 98, 103, 97, 104, 96, 105] * 5, dtype=float)
    values = rsi(close).dropna()
    assert ((values >= 0) & (values <= 100)).all()


def test_rsi_reversion_buys_after_a_sharp_fall():
    prices = make_prices(list(range(100, 130)) + list(range(130, 100, -1)))
    position = rsi_reversion(prices)
    assert position.iloc[-1] == 1


def test_rsi_reversion_rejects_bad_levels():
    prices = make_prices(list(range(1, 61)))
    with pytest.raises(ValueError):
        rsi_reversion(prices, oversold=60, exit_level=40)


def test_breakout_buys_when_price_makes_new_highs():
    prices = make_prices(list(range(100, 160)))
    position = breakout(prices, entry_window=20, exit_window=10)
    assert position.iloc[-1] == 1


def test_breakout_sells_when_price_makes_new_lows():
    prices = make_prices(list(range(100, 160)) + list(range(160, 120, -1)))
    position = breakout(prices, entry_window=20, exit_window=10)
    assert position.iloc[-1] == 0


def test_breakout_holds_nothing_before_enough_history():
    prices = make_prices(list(range(100, 160)))
    position = breakout(prices, entry_window=20, exit_window=10)
    assert (position.iloc[:20] == 0).all()


def test_breakout_rejects_tiny_windows():
    prices = make_prices(list(range(1, 61)))
    with pytest.raises(ValueError):
        breakout(prices, entry_window=1)
