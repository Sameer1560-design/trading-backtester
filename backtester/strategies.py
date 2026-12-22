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


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index (Wilder's smoothing), from 0 to 100."""
    change = close.diff()
    gain = change.clip(lower=0)
    loss = -change.clip(upper=0)
    avg_gain = gain.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    avg_loss = loss.ewm(alpha=1 / period, min_periods=period, adjust=False).mean()
    return 100 - 100 / (1 + avg_gain / avg_loss)


def rsi_reversion(prices: pd.DataFrame, period: int = 14,
                  oversold: float = 30, exit_level: float = 50) -> pd.Series:
    """Buy when RSI drops below `oversold`; sell when it rises above `exit_level`.

    Between the two levels the previous position is kept.
    """
    if oversold >= exit_level:
        raise ValueError("oversold must be below exit_level")

    r = rsi(prices["Close"], period)
    signal = pd.Series(index=prices.index, dtype=float)
    signal[r < oversold] = 1
    signal[r > exit_level] = 0
    position = signal.ffill().fillna(0).astype(int)
    position.name = "position"
    return position


def breakout(prices: pd.DataFrame, entry_window: int = 20, exit_window: int = 10) -> pd.Series:
    """Channel breakout strategy.

    Buy when the close rises above the highest close of the previous
    `entry_window` days; sell when it falls below the lowest close of the
    previous `exit_window` days. Between those events the position is kept.
    """
    if entry_window < 2 or exit_window < 2:
        raise ValueError("entry_window and exit_window must be at least 2")

    close = prices["Close"]
    upper = close.rolling(entry_window).max().shift(1)
    lower = close.rolling(exit_window).min().shift(1)

    signal = pd.Series(index=prices.index, dtype=float)
    signal[close > upper] = 1
    signal[close < lower] = 0
    position = signal.ffill().fillna(0).astype(int)
    position.name = "position"
    return position
