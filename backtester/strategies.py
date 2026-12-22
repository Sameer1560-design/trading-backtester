"""Trading strategies that turn prices into position signals."""
import pandas as pd


def sma_crossover(prices: pd.DataFrame, short_window: int = 20, long_window: int = 50) -> pd.Series:
    """Moving-average crossover strategy.

    Returns a Series of positions: 1 = hold the stock, 0 = stay in cash.
    We hold while the short moving average is above the long one.
    """
    if short_window >= long_window:
        raise ValueError("short_window must be smaller than long_window")

    close = prices["Close"]
    short_ma = close.rolling(short_window).mean()
    long_ma = close.rolling(long_window).mean()

    position = (short_ma > long_ma).astype(int)
    position[long_ma.isna()] = 0  # not enough history yet
    position.name = "position"
    return position
