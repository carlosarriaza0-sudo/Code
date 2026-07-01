"""
_template.py — YOUR strategy starts BLANK.

This is on purpose. TraderForge does not ship with anyone else's strategy.
The scanner will run, but it will NEVER signal until you teach it how YOU trade.

To fill this in, DON'T hand-code it. Open this folder in Claude and run:

    python run.py build-strategy

Answer Claude's questions about your trading style, and Claude will write the
logic inside evaluate() (or create a brand-new file next to this one).
"""
from scanner.strategy_base import Signal, Strategy


class MyStrategy(Strategy):
    name = "blank-template"
    timeframe = "5m"     # 1m / 5m / 15m / 30m / 1h / 1d
    lookback = 200       # how many bars your rules need

    def evaluate(self, df):
        # No rules yet — the scanner stays silent until you teach it.
        #
        # When Claude builds your strategy, this method will look at `df`
        # (recent bars: df['close'], df['high'], etc.) and return either:
        #   return Signal("long", entry, stop, target, "why", confidence)
        #   return Signal("short", entry, stop, target, "why", confidence)
        # or None to stay flat.
        return None
