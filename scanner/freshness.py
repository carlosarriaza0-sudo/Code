"""
freshness.py — don't trade on stale data.

Before placing a trade, the engine checks the latest bar isn't old. A frozen or
lagging data feed is how automated systems take bad trades (a falling market can
look "oversold" on stale bars). If data is stale, TraderForge still ALERTS but
skips auto-execution. Tune with config execution.max_bar_age_min (0 = disable).
"""
import datetime

# sensible default "too old" per timeframe, in minutes
_DEFAULT_MAX_AGE = {
    "1m": 3, "2m": 6, "5m": 12, "15m": 35,
    "30m": 65, "60m": 130, "1h": 130, "1d": 2000,
}


def bar_age_minutes(df):
    """Minutes since the last bar's timestamp (UTC-aware safe)."""
    last = df.index[-1]
    try:
        ts = last.to_pydatetime()
    except AttributeError:
        ts = last
    now = datetime.datetime.now(ts.tzinfo) if getattr(ts, "tzinfo", None) else datetime.datetime.now()
    return (now - ts).total_seconds() / 60.0


def is_fresh(df, timeframe, max_age_min=None):
    """True if the latest bar is recent enough to trade on."""
    if max_age_min is None:
        max_age_min = _DEFAULT_MAX_AGE.get(timeframe, 60)
    if max_age_min <= 0:
        return True  # gate disabled
    try:
        return bar_age_minutes(df) <= max_age_min
    except Exception:
        return True  # never block on a parsing hiccup
