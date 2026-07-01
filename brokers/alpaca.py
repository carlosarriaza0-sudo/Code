"""
alpaca.py — LIVE execution through Alpaca (US stocks + crypto). Free API keys,
a PAPER endpoint (fake money) and a LIVE endpoint (real money). Stdlib only.

Set in config/settings.json:
  "execution": {
    "mode": "live",
    "broker": "alpaca",
    "keys": {
      "api_key": "YOUR_KEY",
      "api_secret": "YOUR_SECRET",
      "base_url": "https://paper-api.alpaca.markets"   <- paper first!
    }
  }
Switch base_url to https://api.alpaca.markets (real money) only after you've
proven the strategy in backtest AND paper. Real trading is at your own risk.

Need a different broker (Interactive Brokers, a crypto exchange, futures via
NinjaTrader)? See brokers/ninjatrader.py, or ask Claude to write an adapter that
subclasses Broker just like this one.
"""
import json
import urllib.request

from scanner.execution import Broker


class AlpacaBroker(Broker):
    name = "alpaca"

    def __init__(self, cfg):
        keys = cfg.get("execution", {}).get("keys", {})
        self.key = keys.get("api_key")
        self.secret = keys.get("api_secret")
        self.base = keys.get("base_url") or "https://paper-api.alpaca.markets"
        if not self.key or not self.secret:
            raise ValueError("Alpaca keys missing. Add them under execution.keys in settings.json.")
        live = "paper" not in self.base
        print(f"   [ALPACA] connected ({'LIVE - REAL MONEY' if live else 'paper'})")

    def submit(self, signal, symbol, qty):
        body = json.dumps({
            "symbol": symbol,
            "qty": qty,
            "side": "buy" if signal.direction == "long" else "sell",
            "type": "market",
            "time_in_force": "gtc",
        }).encode()
        req = urllib.request.Request(
            self.base + "/v2/orders", data=body, method="POST",
            headers={
                "APCA-API-KEY-ID": self.key,
                "APCA-API-SECRET-KEY": self.secret,
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=15) as r:
            resp = json.load(r)
        print(f"   [ALPACA] {resp.get('side')} {qty} {symbol} -> order {resp.get('id')}")
        return resp
