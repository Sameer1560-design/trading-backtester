import pandas as pd
import pytest

from backtester.engine import buy_and_hold, run_backtest


def make_prices(closes):
    dates = pd.date_range("2024-01-01", periods=len(closes), freq="D")
    return pd.DataFrame({"Close": closes}, index=dates)


def test_staying_in_cash_keeps_capital_unchanged():
    prices = make_prices([100, 110, 90, 120])
    position = pd.Series(0, index=prices.index)
    result = run_backtest(prices, position, initial_capital=1000, cost_per_trade=0)
    assert result.equity.iloc[-1] == pytest.approx(1000)
    assert result.trades == 0


def test_buy_and_hold_follows_the_price():
    prices = make_prices([100, 110, 90, 120])
    result = buy_and_hold(prices, initial_capital=1000, cost_per_trade=0)
    assert result.equity.iloc[-1] == pytest.approx(1200)


def test_signal_only_earns_from_the_next_day():
    prices = make_prices([100, 200, 200])
    position = pd.Series([0, 1, 1], index=prices.index)
    result = run_backtest(prices, position, initial_capital=1000, cost_per_trade=0)
    # The jump from 100 to 200 happened on the signal day itself, so it is missed.
    assert result.equity.iloc[-1] == pytest.approx(1000)


def test_trading_costs_reduce_the_result():
    prices = make_prices([100, 110, 120, 130])
    no_cost = buy_and_hold(prices, cost_per_trade=0)
    with_cost = buy_and_hold(prices, cost_per_trade=0.01)
    assert with_cost.equity.iloc[-1] < no_cost.equity.iloc[-1]


def test_max_drawdown_is_measured_from_the_peak():
    prices = make_prices([100, 120, 90, 130])
    result = buy_and_hold(prices, cost_per_trade=0)
    assert result.metrics["max_drawdown_pct"] == pytest.approx(-25.0)
