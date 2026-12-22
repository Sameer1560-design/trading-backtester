# Trading Strategy Backtester

A Python tool for testing trading strategies on historical stock prices. It downloads daily prices, turns a strategy into buy/hold signals, simulates trading with costs, and reports performance metrics, so you can see how a strategy *would have* done before trusting it.

## Features

- **Price data loader**: downloads daily prices from Yahoo Finance (via `yfinance`) and caches them as CSV
- **Strategies**: moving-average (SMA) crossover
- **Backtest engine**: simulates positions with trading costs and avoids look-ahead bias
- **Metrics**: total return, CAGR, maximum drawdown, Sharpe ratio, number of trades, time in market
- **Benchmark**: compares every strategy with simple buy-and-hold
- **Tests**: unit tests with `pytest`

## Installation

```bash
git clone https://github.com/Sameer1560-design/trading-backtester.git
cd trading-backtester
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

```python
from backtester.data import load_prices
from backtester.strategies import sma_crossover
from backtester.engine import run_backtest, buy_and_hold

prices = load_prices("RELIANCE.NS", "2022-01-01", "2025-01-01")
strategy = run_backtest(prices, sma_crossover(prices, short_window=20, long_window=50))
benchmark = buy_and_hold(prices)

print(strategy.metrics)
print(benchmark.metrics)
```

## Example result

Reliance Industries (RELIANCE.NS), Jan 2022 to Dec 2024, starting capital 1,00,000, cost 0.1% per trade:

| Metric | SMA crossover (20/50) | Buy and hold |
