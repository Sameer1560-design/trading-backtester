import pandas as pd

import backtester.__main__ as cli


def fake_prices(*args):
    dates = pd.date_range("2024-01-01", periods=80, freq="D")
    return pd.DataFrame({"Close": [100 + i for i in range(80)]}, index=dates)


def test_cli_prints_metrics_for_strategy_and_benchmark(monkeypatch, capsys):
    monkeypatch.setattr(cli, "load_prices", fake_prices)
    cli.main(["--symbol", "TEST", "--strategy", "sma"])
    output = capsys.readouterr().out
    assert "sma" in output
    assert "buy_and_hold" in output
    assert "total_return_pct" in output


def test_cli_can_save_a_chart(monkeypatch, tmp_path):
    monkeypatch.setattr(cli, "load_prices", fake_prices)
    chart = tmp_path / "chart.png"
    cli.main(["--symbol", "TEST", "--strategy", "rsi", "--chart", str(chart)])
    assert chart.exists()
