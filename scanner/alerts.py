"""
alerts.py — how a signal reaches you. Console always; Telegram optional.

This handles ALERTS only. Whether a signal also gets traded (paper/live) is decided
separately in scanner/execution.py based on config execution.mode. Alerts fire in
every mode, so you always see what the scanner did.
"""
import datetime
import urllib.parse
import urllib.request


def _telegram(token, chat_id, text):
    try:
        url = f"https://api.telegram.org/bot{token}/sendMessage"
        data = urllib.parse.urlencode({"chat_id": chat_id, "text": text}).encode()
        urllib.request.urlopen(url, data=data, timeout=10)
    except Exception as e:
        print(f"[alert] telegram failed: {e}")


def emit(signal, symbol, cfg, logfile=None):
    size = signal.meta.get("size")
    size_str = f" x{size}" if size else ""
    line = (
        f"[SIGNAL] {datetime.datetime.now():%Y-%m-%d %H:%M} {symbol} "
        f"{signal.direction.upper()}{size_str} @ {signal.entry} "
        f"stop {signal.stop} target {signal.target} "
        f"(R:R {abs(signal.target-signal.entry)/max(abs(signal.entry-signal.stop),1e-9):.1f}) "
        f"| {signal.reason}"
    )
    print(line)
    if logfile:
        with open(logfile, "a", encoding="utf-8") as f:
            f.write(line + "\n")
    tg = cfg.get("alerts", {}).get("telegram", {})
    if tg.get("enabled") and tg.get("bot_token") and tg.get("chat_id"):
        _telegram(tg["bot_token"], tg["chat_id"], line)
