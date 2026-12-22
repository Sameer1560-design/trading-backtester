"""Charts for backtest results."""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save charts to files without needing a screen
import matplotlib.pyplot as plt


def plot_results(results: dict, title: str, path) -> Path:
    """Save an equity-curve and drawdown chart for one or more backtests.

    results maps a label (e.g. "SMA crossover") to a BacktestResult.
    """
    fig, (top, bottom) = plt.subplots(
        2, 1, figsize=(10, 7), sharex=True, gridspec_kw={"height_ratios": [2, 1]}
    )
    for label, result in results.items():
        equity = result.equity
        drawdown = (equity / equity.cummax() - 1) * 100
        top.plot(equity.index, equity, label=label)
        bottom.plot(drawdown.index, drawdown, label=label)

    top.set_title(title)
    top.set_ylabel("Portfolio value")
    top.legend()
    top.grid(alpha=0.3)
    bottom.set_ylabel("Drawdown (%)")
    bottom.grid(alpha=0.3)
    fig.tight_layout()

    out = Path(path)
    out.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out, dpi=120)
    plt.close(fig)
    return out
