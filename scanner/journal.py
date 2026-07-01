"""
journal.py — keeps a record of every signal, and (from backtests) settled trades,
so you can measure whether your strategy actually works.
"""
import datetime
import json
import os


class Journal:
    def __init__(self, path="data"):
        os.makedirs(path, exist_ok=True)
        self.signals = os.path.join(path, "signals.jsonl")
        self.trades = os.path.join(path, "trades.json")

    def log_signal(self, symbol, signal):
        rec = {
            "ts": datetime.datetime.now().isoformat(timespec="seconds"),
            "symbol": symbol,
            "dir": signal.direction,
            "entry": signal.entry,
            "stop": signal.stop,
            "target": signal.target,
            "reason": signal.reason,
            "conf": signal.confidence,
        }
        with open(self.signals, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec) + "\n")

    def log_trade(self, rec):
        data = self.load_trades()
        data.append(rec)
        json.dump(data, open(self.trades, "w"), indent=2)

    def load_trades(self):
        if not os.path.exists(self.trades):
            return []
        try:
            return json.load(open(self.trades))
        except Exception:
            return []


def print_stats(trades):
    """Win rate / profit factor / expectancy over a list of settled trades."""
    if not trades:
        print("No settled trades yet. Run a backtest first:  python run.py backtest")
        return
    pnls = [t.get("pnl", t.get("pts", 0)) for t in trades]
    wins = [p for p in pnls if p > 0]
    losses = [p for p in pnls if p < 0]
    pf = (sum(wins) / abs(sum(losses))) if losses else float("inf")
    exp = sum(pnls) / len(pnls)
    print("=" * 52)
    print("  STRATEGY PERFORMANCE")
    print("=" * 52)
    print(f"  Trades       : {len(pnls)}")
    if len(pnls) < 20:
        print("  [!] Small sample — aim for 20-30+ before trusting it.")
    print(f"  Win rate     : {100*len(wins)/len(pnls):.0f}%  ({len(wins)}W / {len(losses)}L)")
    print(f"  Profit factor: {pf:.2f}")
    print(f"  Expectancy   : {exp:+.2f} per trade")
    print(f"  Net          : {sum(pnls):+.2f}")
    print("=" * 52)
    print("  Rule of thumb: profit factor > 1.3 on 30+ trades = worth forward-testing.")
