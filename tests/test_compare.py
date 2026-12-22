import pandas as pd

from backtester.compare import STRATEGIES, compare, summarize, to_markdown


def fake_loader(symbol, start, end):
    dates = pd.date_range("2024-01-01", periods=120, freq="D")
    step = 1 if symbol == "UP" else -1
    return pd.DataFrame({"Close": [200 + step * i for i in range(120)]}, index=dates)


def test_compare_has_one_row_per_symbol_and_strategy():
    table = compare(["UP", "DOWN"], "2024-01-01", "2024-05-01", loader=fake_loader)
    assert len(table) == 2 * (len(STRATEGIES) + 1)
    assert set(table["strategy"]) == set(STRATEGIES) | {"buy_and_hold"}


def test_summary_has_one_row_per_strategy():
    table = compare(["UP", "DOWN"], "2024-01-01", "2024-05-01", loader=fake_loader)
    summary = summarize(table)
    assert len(summary) == len(STRATEGIES) + 1
    assert "beat_buy_and_hold" in summary.columns


def test_to_markdown_builds_a_table():
    df = pd.DataFrame({"a": [1, 2], "b": ["x", None]})
    lines = to_markdown(df).splitlines()
    assert lines[0] == "| a | b |"
    assert lines[1] == "|---|---|"
    assert lines[3] == "| 2 |  |"
