# Trading Strategy Backtester

A Python tool for testing trading strategies on historical stock prices. It downloads daily prices, turns a strategy into buy/hold signals, simulates trading with costs, and reports performance metrics, so you can see how a strategy *would have* done before trusting it.

## Features

- **Price data loader**: downloads daily prices from Yahoo Finance (via `yfinance`) and caches them as CSV
- **Strategies**: moving-average (SMA) crossover, RSI mean reversion, channel breakout
- **Backtest engine**: simulates positions with trading costs and avoids look-ahead bias
- **Metrics**: total return, CAGR, maximum drawdown, Sharpe ratio, number of trades, time in market
- **Benchmark**: compares every strategy with simple buy-and-hold
- **Charts**: equity curve and drawdown for any backtest
- **Command line**: run a backtest or a multi-stock comparison with one command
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

### Command line

```bash
# One stock, one strategy (sma, rsi or breakout), with a chart
python -m backtester --symbol RELIANCE.NS --strategy rsi --chart docs/reliance_rsi.png

# Every strategy on several stocks, saved as a Markdown report
python -m backtester.compare --symbols RELIANCE.NS TCS.NS INFY.NS HDFCBANK.NS ICICIBANK.NS --output docs/comparison.md
```

Options: `--start` and `--end` (dates as YYYY-MM-DD, default 2022-01-01 to 2025-01-01) and `--cost` (cost per trade, default 0.001 = 0.1%).

### Python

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
|---|---|---|
| Final value | 1,11,474 | 1,10,573 |
| Total return | 11.47% | 10.57% |
| CAGR | 3.77% | 3.49% |
| Max drawdown | -23.48% | -24.46% |
| Sharpe ratio | 0.32 | 0.26 |
| Trades | 16 | 1 |
| Time in market | 47% | 99.9% |

The crossover strategy slightly beat buy-and-hold with a little less drawdown while invested about half the time. This is one stock over one period, so it says little about how the strategy would do elsewhere.

The RSI mean-reversion strategy (14-day RSI, buy below 30, sell above 50) returned 6.14% with a much smaller maximum drawdown of -13.08% (Sharpe 0.30, 10 trades), while invested only 13.9% of the time.

![Equity curve and drawdown](docs/reliance_sma_vs_buyhold.png)

### Across several stocks

`python -m backtester.compare` runs every strategy on several large NSE stocks and writes the results to [docs/comparison.md](docs/comparison.md), including how often each strategy beat buy-and-hold.

## How it works

1. **Signals**: a strategy returns a position for each day (1 = hold the stock, 0 = cash).
   - *SMA crossover*: hold while the 20-day average is above the 50-day average.
   - *RSI mean reversion*: buy when the 14-day RSI falls below 30, sell when it rises above 50.
   - *Channel breakout*: buy on a close above the previous 20-day high, sell on a close below the previous 10-day low.
2. **No look-ahead bias**: signals are calculated with a day's closing price, so the position only earns returns from the next day.
3. **Costs**: every buy or sell is charged a cost (default 0.1% of the amount traded).
4. **Metrics**: daily returns are compounded into an equity curve, from which the metrics are calculated.

## Running the tests

```bash
python -m pytest -v
```

## Project structure

```
backtester/
  data.py         # download and cache prices
  strategies.py   # trading strategies
  engine.py       # backtest simulation and metrics
  plots.py        # equity curve and drawdown charts
  compare.py      # multi-stock strategy comparison
  __main__.py     # command-line interface
docs/             # charts and reports
tests/            # unit tests
```

## Roadmap

- [x] RSI mean-reversion strategy
- [x] Channel breakout strategy
- [x] Charts for the equity curve and drawdown
- [x] Command-line interface
- [x] Compare strategies across several stocks
- [ ] Walk-forward testing to reduce overfitting
- [ ] Position sizing and stop-losses
- [ ] Parameter sensitivity analysis

## Disclaimer

This project is for learning and research only. It is not investment advice, and past performance does not predict future results.

## License

MIT
