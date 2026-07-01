"""
indicators.py — a plain math toolbox (RSI, EMA, ATR, Bollinger, VWAP, MACD).

These are PUBLIC-DOMAIN technical-analysis formulas, not a strategy. They are the
building blocks Claude will use when it writes YOUR strategy. Nothing in here decides
to buy or sell — your strategy file does that, using these helpers.
"""
import pandas as pd


def sma(series, n):
    """Simple moving average."""
    return series.rolling(n).mean()


def ema(series, n):
    """Exponential moving average."""
    return series.ewm(span=n, adjust=False).mean()


def rsi(series, n=14):
    """Relative Strength Index (0-100)."""
    delta = series.diff()
    up = delta.clip(lower=0).rolling(n).mean()
    down = (-delta.clip(upper=0)).rolling(n).mean()
    rs = up / down.replace(0, 1e-9)
    return 100 - 100 / (1 + rs)


def atr(df, n=14):
    """Average True Range — typical bar volatility, used to size stops/targets."""
    high, low, close = df["high"], df["low"], df["close"]
    prev_close = close.shift(1)
    true_range = pd.concat(
        [high - low, (high - prev_close).abs(), (low - prev_close).abs()], axis=1
    ).max(axis=1)
    return true_range.rolling(n).mean()


def bollinger(series, n=20, k=2):
    """Returns (middle, upper, lower) bands."""
    mid = sma(series, n)
    sd = series.rolling(n).std()
    return mid, mid + k * sd, mid - k * sd


def vwap(df):
    """Volume-Weighted Average Price (cumulative)."""
    typical = (df["high"] + df["low"] + df["close"]) / 3
    return (typical * df["volume"]).cumsum() / df["volume"].cumsum().replace(0, 1e-9)


def macd(series, fast=12, slow=26, signal=9):
    """Returns (macd_line, signal_line, histogram)."""
    line = ema(series, fast) - ema(series, slow)
    sig = ema(line, signal)
    return line, sig, line - sig
