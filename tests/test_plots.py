import pandas as pd

from backtester.engine import buy_and_hold
from backtester.plots import plot_results


def test_plot_results_saves_an_image(tmp_path):
    dates = pd.date_range("2024-01-01", periods=5, freq="D")
    prices = pd.DataFrame({"Close": [100, 105, 95, 110, 120]}, index=dates)
    result = buy_and_hold(prices)
    out = plot_results({"Buy and hold": result}, "Test chart", tmp_path / "chart.png")
    assert out.exists()
    assert out.stat().st_size > 0
