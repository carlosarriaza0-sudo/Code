"""
ema_cross_demo.py — A DEMO so you can SEE the shape of a finished strategy file.

This is a generic, textbook EMA crossover. It is NOT a recommended edge and is
NOT part of your scanner. It lives in examples/ (not strategies/) on purpose.
Study it, then delete it. Your real strategy gets built by Claude from YOUR rules.

To run this demo once:
  1. In config/settings.json set "strategy": "examples/ema_cross_demo.py"
  2. python run.py backtest --symbol BTC-USD
Then switch "strategy" back to "strategies/_template.py" and build your own.
"""
from scanner import indicators as ta
from scanner.strategy_base import Signal, Strategy


class EmaCrossDemo(Strategy):
    name = "ema-cross-demo"
    timeframe = "15m"
    lookback = 120

    def evaluate(self, df):
        if len(df) < 30:
            return None
        close = df["close"]
        fast = ta.ema(close, 9)
        slow = ta.ema(close, 21)
        atr = ta.atr(df, 14)
        price = float(close.iloc[-1])
        a = float(atr.iloc[-1])

        crossed_up = fast.iloc[-2] <= slow.iloc[-2] and fast.iloc[-1] > slow.iloc[-1]
        crossed_dn = fast.iloc[-2] >= slow.iloc[-2] and fast.iloc[-1] < slow.iloc[-1]

        if crossed_up:
            return Signal(
                "long", round(price, 2), round(price - 1.5 * a, 2),
                round(price + 3 * a, 2), "EMA9 crossed above EMA21", 1.0,
            )
        if crossed_dn:
            return Signal(
                "short", round(price, 2), round(price + 1.5 * a, 2),
                round(price - 3 * a, 2), "EMA9 crossed below EMA21", 1.0,
            )
        return None
