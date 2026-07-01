"""
strategy_base.py — the contract every strategy follows.

A "strategy" is a small Python class with one job: look at recent price bars and
return a Signal (or None). The scanner engine handles everything else — data,
risk, alerts, logging. You don't touch this file; Claude writes a NEW file in
strategies/ that subclasses Strategy.
"""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Signal:
    """One trade idea produced by a strategy."""
    direction: str                 # "long" or "short"
    entry: float                   # suggested entry price
    stop: float                    # protective stop price
    target: float                  # profit target price
    reason: str = ""               # human-readable why (shows in the alert)
    confidence: float = 1.0        # 0-1, your strategy's conviction
    meta: dict = field(default_factory=dict)


class Strategy:
    """
    Base class. Your strategy MUST set a name and implement evaluate().

    Attributes you can override:
      name       : str  — shows in alerts/logs
      timeframe  : str  — bar size: "1m","5m","15m","30m","1h","1d"
      lookback   : int  — how many bars of history evaluate() needs
    """
    name = "unnamed"
    timeframe = "5m"
    lookback = 200

    def evaluate(self, df) -> Optional[Signal]:
        """
        df: a pandas DataFrame of recent bars with columns
            [open, high, low, close, volume], oldest first, newest last.
        Return a Signal to fire an alert, or None to do nothing.
        """
        raise NotImplementedError(
            "This strategy is blank. Build it by talking to Claude — "
            "run: python run.py build-strategy"
        )

    @staticmethod
    def rr(signal: Signal) -> float:
        """Reward-to-risk ratio of a signal."""
        risk = abs(signal.entry - signal.stop)
        reward = abs(signal.target - signal.entry)
        return reward / risk if risk else 0.0
