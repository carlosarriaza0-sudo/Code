"""
engine.py — the live scan loop.

Pulls bars for each symbol on an interval, asks YOUR strategy if there's a setup,
runs it through risk guardrails, alerts you, and (optionally) places the trade via
the configured execution mode: alert / paper / live. See scanner/execution.py.
"""
import datetime
import json
import os
import time

from scanner.alerts import emit
from scanner.datafeed import get_bars
from scanner.execution import get_broker
from scanner.freshness import is_fresh
from scanner.journal import Journal
from scanner.loader import load_strategy
from scanner.risk import RiskManager


def load_settings(path="config/settings.json"):
    if not os.path.exists(path):
        raise FileNotFoundError(
            "config/settings.json missing. Run:  python run.py setup"
        )
    return json.load(open(path))


def run(once=False, settings_path="config/settings.json"):
    cfg = load_settings(settings_path)
    strat = load_strategy(cfg["strategy"])
    risk = RiskManager(cfg)
    data_dir = cfg.get("data_dir", "data")
    jr = Journal(data_dir)
    symbols = cfg.get("symbols", [])
    tf = cfg.get("timeframe", getattr(strat, "timeframe", "5m"))
    poll = cfg.get("poll_seconds", 60)
    dpp = cfg.get("dollars_per_point", 1.0)
    logfile = os.path.join(data_dir, "signals.log")
    lookback = getattr(strat, "lookback", 200)
    broker = get_broker(cfg)  # None (alert-only), PaperBroker, or your live broker
    mode = cfg.get("execution", {}).get("mode", "alert").lower()

    print(
        f"TraderForge live — strategy '{strat.name}', "
        f"{len(symbols)} symbol(s), {tf} bars, every {poll}s, mode={mode.upper()}. "
        f"Ctrl+C to stop."
    )
    if strat.name in ("unnamed", "blank-template"):
        print(
            "  [!] Your strategy is still BLANK — it will never signal until you "
            "teach it. Run:  python run.py build-strategy"
        )

    day = {"date": str(datetime.date.today()), "trades": 0, "realized": 0}
    seen = set()
    while True:
        today = str(datetime.date.today())
        if day["date"] != today:
            day = {"date": today, "trades": 0, "realized": 0}
            seen = set()
        for sym in symbols:
            try:
                df = get_bars(sym, tf, lookback)
                if df is None or len(df) < min(lookback, 30):
                    continue
                sig = strat.evaluate(df)
                if not sig:
                    continue
                key = (sym, str(df.index[-1]))
                if key in seen:
                    continue
                ok, reason = risk.accepts(sig, day)
                if not ok:
                    print(f"[skip] {sym} {sig.direction} — {reason}")
                    continue
                seen.add(key)
                size = risk.position_size(sig.entry, sig.stop, dpp)
                sig.meta["size"] = size
                emit(sig, sym, cfg, logfile)
                jr.log_signal(sym, sig)
                day["trades"] += 1
                # place the trade if execution is enabled (paper or live)
                if broker and size > 0:
                    max_age = cfg.get("execution", {}).get("max_bar_age_min")
                    if not is_fresh(df, tf, max_age):
                        print(f"   [freshness] {sym} data looks stale — alert only, NOT trading.")
                    else:
                        try:
                            broker.submit(sig, sym, size)
                        except Exception as ex:
                            print(f"   [exec error] {sym}: {ex}")
            except Exception as e:
                print(f"[err] {sym}: {e}")
        if once:
            break
        time.sleep(poll)
