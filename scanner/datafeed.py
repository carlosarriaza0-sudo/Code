"""
datafeed.py — where price bars come from.

Default source is yfinance (free, no API key): stocks (AAPL), crypto (BTC-USD),
ETFs (SPY), futures (ES=F), FX (EURUSD=X). To use a different broker/data provider,
this is the ONE file you swap — keep get_bars()'s signature the same and the rest
of the scanner won't change.
"""
import pandas as pd

try:
    import yfinance as yf
except ImportError:
    yf = None

# scanner timeframe -> yfinance interval
_INTERVAL = {
    "1m": "1m", "2m": "2m", "5m": "5m", "15m": "15m",
    "30m": "30m", "60m": "60m", "1h": "60m", "1d": "1d",
}
# yfinance caps history per interval; pick a safe lookback window
_PERIOD = {
    "1m": "7d", "2m": "7d", "5m": "60d", "15m": "60d",
    "30m": "60d", "60m": "730d", "1h": "730d", "1d": "5y",
}


def get_bars(symbol, timeframe="5m", lookback=300):
    """Return a DataFrame [open,high,low,close,volume] or None if no data."""
    if yf is None:
        raise RuntimeError(
            "yfinance not installed. Run: pip install -r requirements.txt"
        )
    interval = _INTERVAL.get(timeframe, "5m")
    period = _PERIOD.get(timeframe, "60d")
    df = yf.download(
        symbol, interval=interval, period=period,
        progress=False, auto_adjust=False,
    )
    if df is None or df.empty:
        return None
    # newer yfinance returns MultiIndex columns even for one ticker
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = [c[0] for c in df.columns]
    df = df.rename(columns=str.lower)
    cols = ["open", "high", "low", "close", "volume"]
    df = df[[c for c in cols if c in df.columns]].dropna()
    return df.tail(lookback)
