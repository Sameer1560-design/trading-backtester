"""Compare strategies across several stocks.

Usage: python -m backtester.compare --symbols RELIANCE.NS TCS.NS --output docs/comparison.md
"""
import argparse
from pathlib import Path

import pandas as pd

from backtester.data import load_prices
from backtester.engine import buy_and_hold, run_backtest
from backtester.strategies import breakout, rsi_reversion, sma_crossover

STRATEGIES = {"sma": sma_crossover, "rsi": rsi_reversion, "breakout": breakout}
DEFAULT_SYMBOLS = ["RELIANCE.NS", "TCS.NS", "INFY.NS", "HDFCBANK.NS", "ICICIBANK.NS"]
METRICS = ["total_return_pct", "max_drawdown_pct", "sharpe_ratio", "trades", "time_in_market_pct"]


def compare(symbols, start, end, cost_per_trade=0.001, loader=load_prices) -> pd.DataFrame:
    """Backtest every strategy, plus buy-and-hold, on every symbol."""
    rows = []
    for symbol in symbols:
        prices = loader(symbol, start, end)
        results = {
            name: run_backtest(prices, strategy(prices), cost_per_trade=cost_per_trade)
            for name, strategy in STRATEGIES.items()
        }
        results["buy_and_hold"] = buy_and_hold(prices, cost_per_trade=cost_per_trade)
        for name, result in results.items():
            rows.append({"symbol": symbol, "strategy": name,
                         **{m: result.metrics[m] for m in METRICS}})
    return pd.DataFrame(rows)


def summarize(table: pd.DataFrame) -> pd.DataFrame:
    """Average each metric per strategy, and count how often it beat buy-and-hold."""
    summary = table.groupby("strategy")[METRICS].mean().round(2)
    benchmark = table[table["strategy"] == "buy_and_hold"].set_index("symbol")["total_return_pct"]
    beat = table.assign(beat=table["total_return_pct"] > table["symbol"].map(benchmark))
    summary["beat_buy_and_hold"] = beat.groupby("strategy")["beat"].sum().astype("Int64")
    summary.loc["buy_and_hold", "beat_buy_and_hold"] = pd.NA  # not compared with itself
    return summary.sort_values("sharpe_ratio", ascending=False).reset_index()


def to_markdown(df: pd.DataFrame) -> str:
    """Render a DataFrame as a Markdown table (no extra libraries needed)."""
    lines = ["| " + " | ".join(df.columns) + " |", "|" + "---|" * len(df.columns)]
    for row in df.itertuples(index=False):
        lines.append("| " + " | ".join("" if pd.isna(v) else str(v) for v in row) + " |")
    return "\n".join(lines)


def main(argv=None):
    parser = argparse.ArgumentParser(
        prog="python -m backtester.compare", description="Compare strategies across stocks."
    )
    parser.add_argument("--symbols", nargs="+", default=DEFAULT_SYMBOLS)
    parser.add_argument("--start", default="2022-01-01")
    parser.add_argument("--end", default="2025-01-01")
    parser.add_argument("--cost", type=float, default=0.001)
    parser.add_argument("--output", help="also write the report to this Markdown file")
    args = parser.parse_args(argv)

    table = compare(args.symbols, args.start, args.end, args.cost)
    report = "\n\n".join([
        f"# Strategy comparison\n\n{', '.join(args.symbols)} from {args.start} to {args.end}, "
        f"cost {args.cost:.2%} per trade.",
        "## Average per strategy\n\n" + to_markdown(summarize(table)),
        "## All results\n\n" + to_markdown(table),
    ])
    print(report)
    if args.output:
        Path(args.output).parent.mkdir(parents=True, exist_ok=True)
        Path(args.output).write_text(report + "\n")
        print(f"\nReport saved to {args.output}")


if __name__ == "__main__":
    main()
