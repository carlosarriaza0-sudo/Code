"""
backtest.py — replay history bar-by-bar through your strategy to see how it WOULD
have done. Simple, honest, no look-ahead: it enters at the next bar's open and
exits when price hits the stop or target.

Results are in POINTS (price units), so they're comparable across any symbol.
Multiply by dollars_per_point for a dollar figure.
"""
import json

from scanner.datafeed import get_bars
from scanner.journal import Journal
from scanner.loader import load_strategy


def backtest(settings_path="config/settings.json", symbol=None, save=True):
    cfg = json.load(open(settings_path))
    strat = load_strategy(cfg["strategy"])
    symbols = [symbol] if symbol else cfg.get("symbols", [])
    tf = cfg.get("timeframe", strat.timeframe)
    results = []

    for sym in symbols:
        df = get_bars(sym, tf, lookback=2000)
        if df is None or len(df) < strat.lookback + 10:
            print(f"{sym}: not enough history for this timeframe.")
            continue
        i = strat.lookback
        while i < len(df) - 1:
            sig = strat.evaluate(df.iloc[: i + 1])
            if sig:
                entry = float(df["open"].iloc[i + 1])
                outcome = None
                exit_idx = i + 1
                for j in range(i + 1, len(df)):
                    hi, lo = float(df["high"].iloc[j]), float(df["low"].iloc[j])
                    if sig.direction == "long":
                        if lo <= sig.stop:
                            outcome = sig.stop - entry
                        elif hi >= sig.target:
                            outcome = sig.target - entry
                    else:
                        if hi >= sig.stop:
                            outcome = entry - sig.stop
                        elif lo <= sig.target:
                            outcome = entry - sig.target
                    if outcome is not None:
                        exit_idx = j
                        break
                if outcome is not None:
                    results.append(
                        {"symbol": sym, "dir": sig.direction, "pts": round(outcome, 2)}
                    )
                    i = exit_idx  # don't overlap trades
            i += 1

    if not results:
        print(
            "No trades generated. Either the strategy is still the blank template, "
            "or your rules are too strict. Build/loosen it with:  python run.py build-strategy"
        )
        return []

    from scanner.journal import print_stats
    if save:
        import json as _json
        import os as _os
        jr = Journal(cfg.get("data_dir", "data"))
        # overwrite with this run's results (no double-counting across backtests)
        _json.dump(results, open(jr.trades, "w"), indent=2)
    print_stats([{"pts": r["pts"]} for r in results])
    return results
