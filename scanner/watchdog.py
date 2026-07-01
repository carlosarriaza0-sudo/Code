"""
watchdog.py — the immortal supervisor. Runs the scanner hands-off, over and over,
during your trading session, and keeps itself from stacking duplicates.

Mirrors a battle-tested design:
  - Runs one scan pass every `poll_seconds`, only inside your session window.
  - Singleton heartbeat lock: a second watchdog exits instead of double-trading.
  - Purges any leftover pending order on startup, so a stale order from a crash
    can't fire late when your broker bridge reconnects.
  - Optional Telegram ping on start + on crash.

Run it:  python run.py watch
Leave it running (or have your OS relaunch it) during market hours.
"""
import datetime
import os
import time

from scanner.engine import load_settings, run as scan_once

HEARTBEAT_STALE_SEC = 180  # if the lock's heartbeat is older than this, take over


def _read_hb(lock):
    try:
        return float(open(lock).read().strip())
    except Exception:
        return 0.0


def _singleton_ok(lock):
    """Return True if we may run (no live watchdog holding the lock)."""
    if os.path.exists(lock) and (time.time() - _read_hb(lock)) < HEARTBEAT_STALE_SEC:
        return False
    _beat(lock)
    return True


def _beat(lock):
    try:
        with open(lock, "w") as f:
            f.write(str(time.time()))
    except Exception:
        pass


def _in_session(cfg):
    """Session window from config['watchdog']. Default: always on (good for crypto)."""
    wd = cfg.get("watchdog", {})
    window = wd.get("session_et", "")          # e.g. "09:25-16:15"; "" = 24/7
    days = wd.get("days", "0-6")               # Mon=0..Sun=6; default all
    if not window:
        return True
    now_et = datetime.datetime.utcnow() - datetime.timedelta(hours=4)  # rough EDT
    lo_d, hi_d = (int(x) for x in days.split("-"))
    if not (lo_d <= now_et.weekday() <= hi_d):
        return False
    start_s, end_s = window.split("-")
    sh, sm = (int(x) for x in start_s.split(":"))
    eh, em = (int(x) for x in end_s.split(":"))
    t = now_et.hour * 60 + now_et.minute
    return sh * 60 + sm <= t <= eh * 60 + em


def _notify(cfg, msg):
    tg = cfg.get("alerts", {}).get("telegram", {})
    if not (tg.get("enabled") and tg.get("bot_token") and tg.get("chat_id")):
        return
    try:
        import urllib.parse
        import urllib.request
        url = f"https://api.telegram.org/bot{tg['bot_token']}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": tg["chat_id"], "text": msg}).encode()
        urllib.request.urlopen(url, data=data, timeout=10)
    except Exception:
        pass


def run():
    cfg = load_settings()
    data_dir = cfg.get("data_dir", "data")
    os.makedirs(data_dir, exist_ok=True)
    lock = os.path.join(data_dir, "watchdog.lock")

    if not _singleton_ok(lock):
        print("[watchdog] another watchdog is already running — exiting (no stacking).")
        return

    # stale-order purge (so nothing fires late on broker reconnect)
    orders_dir = cfg.get("execution", {}).get("orders_dir", "orders")
    pending = os.path.join(orders_dir, "pending_order.json")
    if os.path.exists(pending):
        try:
            os.remove(pending)
            print("[watchdog] purged a leftover pending order on startup.")
        except OSError:
            pass

    poll = cfg.get("poll_seconds", 60)
    print(f"[watchdog] running — scan every {poll}s during session. Ctrl+C to stop.")
    _notify(cfg, "TraderForge watchdog started.")
    try:
        while True:
            _beat(lock)
            if _in_session(cfg):
                try:
                    scan_once(once=True)
                except Exception as e:
                    print(f"[watchdog] scan error: {e}")
                    _notify(cfg, f"TraderForge watchdog: scan error — {e}")
            time.sleep(poll)
    except KeyboardInterrupt:
        print("\n[watchdog] stopped.")
