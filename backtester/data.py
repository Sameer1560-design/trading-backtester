"""Download and cache daily price data."""
from pathlib import Path

import pandas as pd
import yfinance as yf

CACHE_DIR = Path("data")


def load_prices(symbol: str, start: str, end: str, use_cache: bool = True) -> pd.DataFrame:
    """Return daily prices (Open, High, Low, Close, Volume) for a stock.

    Dates are 'YYYY-MM-DD'. Prices are adjusted for splits and dividends.
    A CSV copy is saved in data/ so repeated runs don't re-download.
    """
    CACHE_DIR.mkdir(exist_ok=True)
    cache_file = CACHE_DIR / f"{symbol}_{start}_{end}.csv"

    if use_cache and cache_file.exists():
        return pd.read_csv(cache_file, index_col="Date", parse_dates=True)

    prices = yf.Ticker(symbol).history(start=start, end=end, auto_adjust=True)
    if prices.empty:
        raise ValueError(f"No price data found for {symbol} between {start} and {end}")

    prices = prices[["Open", "High", "Low", "Close", "Volume"]]
    prices.index = prices.index.tz_localize(None)
    prices.index.name = "Date"
    prices.to_csv(cache_file)
    return prices
