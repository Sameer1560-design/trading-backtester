"""Command line: python -m backtester --symbol RELIANCE.NS --strategy rsi"""
import argparse

from backtester.data import load_prices
from backtester.engine import buy_and_hold, run_backtest
from backtester.plots import plot_results
from backtester.strategies import breakout, rsi_reversion, sma_crossover

STRATEGIES = {"sma": sma_crossover, "rsi": rsi_reversion, "breakout": breakout}


def parse_args(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m backtester", description="Backtest a strategy on daily prices."
    )
    parser.add_argument("--symbol", required=True, help="ticker, e.g. RELIANCE.NS")
    parser.add_argument("--strategy", choices=sorted(STRATEGIES), default="sma")
    parser.add_argument("--start", default="2022-01-01")
    parser.add_argument("--end", default="2025-01-01")
    parser.add_argument("--cost", type=float, default=0.001, help="cost per trade (0.001 = 0.1%%)")
    parser.add_argument("--chart", help="save a chart to this PNG file")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    prices = load_prices(args.symbol, args.start, args.end)
    position = STRATEGIES[args.strategy](prices)
    results = {
        args.strategy: run_backtest(prices, position, cost_per_trade=args.cost),
        "buy_and_hold": buy_and_hold(prices, cost_per_trade=args.cost),
    }

    print(f"{args.symbol}, {args.start} to {args.end}")
    for name, result in results.items():
        print(f"\n{name}")
        for key, value in result.metrics.items():
            print(f"  {key:20} {value}")

    if args.chart:
        title = f"{args.symbol}: {args.strategy} vs buy and hold"
        print("\nChart saved to", plot_results(results, title, args.chart))


if __name__ == "__main__":
    main()
