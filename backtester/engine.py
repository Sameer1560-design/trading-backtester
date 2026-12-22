"""Run a strategy over historical prices and measure the results."""
from dataclasses import dataclass

import numpy as np
import pandas as pd

TRADING_DAYS_PER_YEAR = 252


@dataclass
class BacktestResult:
    equity: pd.Series   # portfolio value at the end of each day
    returns: pd.Series  # daily strategy returns
    trades: int         # number of buy and sell orders
    metrics: dict


def run_backtest(
    prices: pd.DataFrame,
    position: pd.Series,
    initial_capital: float = 100_000.0,
    cost_per_trade: float = 0.001,
) -> BacktestResult:
    """Simulate holding the stock on days when position == 1.

    A signal is decided with the day's closing price, so the position only
    starts earning returns from the next day (shift by 1). This avoids
    look-ahead bias. cost_per_trade is charged on every buy or sell as a
    fraction of the amount traded (0.001 = 0.1%).
    """
    close = prices["Close"]
    held = position.reindex(close.index).fillna(0).shift(1).fillna(0)
    market_returns = close.pct_change().fillna(0)
    trade_days = held.diff().abs().fillna(0)

    strategy_returns = held * market_returns - trade_days * cost_per_trade
    equity = initial_capital * (1 + strategy_returns).cumprod()
    trades = int(trade_days.sum())

    metrics = compute_metrics(equity, strategy_returns, held, trades, initial_capital)
    return BacktestResult(equity, strategy_returns, trades, metrics)


def buy_and_hold(prices: pd.DataFrame, **kwargs) -> BacktestResult:
    """Benchmark: buy on the first day and hold until the end."""
    always_in = pd.Series(1, index=prices.index)
    return run_backtest(prices, always_in, **kwargs)


def compute_metrics(equity, returns, held, trades, initial_capital) -> dict:
    """Summary statistics for a backtest."""
    final_value = equity.iloc[-1]
    total_return = final_value / initial_capital - 1
    years = len(returns) / TRADING_DAYS_PER_YEAR
    cagr = (final_value / initial_capital) ** (1 / years) - 1 if years > 0 else 0.0
    max_drawdown = (equity / equity.cummax() - 1).min()
    std = returns.std()
    sharpe = returns.mean() / std * np.sqrt(TRADING_DAYS_PER_YEAR) if std > 0 else 0.0
    return {
        "final_value": round(float(final_value), 2),
        "total_return_pct": round(float(total_return) * 100, 2),
        "cagr_pct": round(float(cagr) * 100, 2),
        "max_drawdown_pct": round(float(max_drawdown) * 100, 2),
        "sharpe_ratio": round(float(sharpe), 2),
        "trades": trades,
        "time_in_market_pct": round(float(held.mean()) * 100, 1),
    }
