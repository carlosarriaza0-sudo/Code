"""
execution.py — turns signals into (optional) orders. SAFE BY DEFAULT.

Three modes, set in config/settings.json -> "execution": {"mode": "..."}:
  "alert"  -> do nothing here; the engine just notifies you (DEFAULT).
  "paper"  -> simulate fills locally with fake money, to prove the strategy works.
  "live"   -> place REAL orders through YOUR broker, using YOUR API keys.

LIVE TRADING is opt-in. It runs on your machine, through your own broker account,
with your own keys, at your own risk. No order can ever be placed without a broker
you authenticate yourself. To add a broker we don't include, write an adapter that
subclasses Broker (see examples/alpaca_broker_example.py) and point
"execution": {"mode": "live", "broker": "scanner/execution.py:YourBroker"} at it.
"""
import datetime
import importlib.util
import json
import os


class Broker:
    """Interface every broker adapter implements."""
    name = "broker"

    def submit(self, signal, symbol, qty):
        """Place an order. Return a dict describing the result."""
        raise NotImplementedError

    def positions(self):
        return {}


class PaperBroker(Broker):
    """Simulated broker. Records 'fills' at the signal's entry price. No real money."""
    name = "paper"

    def __init__(self, cfg):
        self.data_dir = cfg.get("data_dir", "data")
        os.makedirs(self.data_dir, exist_ok=True)
        self.log = os.path.join(self.data_dir, "paper_orders.json")

    def submit(self, signal, symbol, qty):
        order = {
            "ts": datetime.datetime.now().isoformat(timespec="seconds"),
            "mode": "paper",
            "symbol": symbol,
            "side": "buy" if signal.direction == "long" else "sell",
            "qty": qty,
            "entry": signal.entry,
            "stop": signal.stop,
            "target": signal.target,
        }
        data = []
        if os.path.exists(self.log):
            try:
                data = json.load(open(self.log))
            except Exception:
                data = []
        data.append(order)
        json.dump(data, open(self.log, "w"), indent=2)
        print(f"   [PAPER] simulated {order['side']} {qty} {symbol} @ {signal.entry}")
        return order


# shorthand names -> included adapters (so config can just say "ninjatrader")
_BUILTIN = {
    "ninjatrader": "brokers/ninjatrader.py:NinjaTraderBroker",
    "nt8": "brokers/ninjatrader.py:NinjaTraderBroker",
    "alpaca": "brokers/alpaca.py:AlpacaBroker",
}


def _load_live_broker(cfg):
    """Dynamically load the live broker adapter named in config."""
    spec = cfg.get("execution", {}).get("broker", "")
    spec = _BUILTIN.get(spec.lower(), spec)  # expand shorthand if used
    if not spec:
        raise ValueError(
            "execution.mode is 'live' but no execution.broker is set. Use a builtin "
            "('ninjatrader' or 'alpaca') or a path like 'brokers/ninjatrader.py:NinjaTraderBroker'."
        )
    path, _, cls = spec.partition(":")
    if not os.path.exists(path):
        raise FileNotFoundError(f"Broker adapter not found: {path}")
    mod_spec = importlib.util.spec_from_file_location("live_broker", path)
    mod = importlib.util.module_from_spec(mod_spec)
    mod_spec.loader.exec_module(mod)
    broker_cls = getattr(mod, cls) if cls else None
    if broker_cls is None:
        raise ValueError(f"Specify the broker class, e.g. '{path}:MyBroker'")
    return broker_cls(cfg)


def get_broker(cfg):
    """Return a Broker for the configured mode, or None for alert-only."""
    mode = cfg.get("execution", {}).get("mode", "alert").lower()
    if mode == "paper":
        return PaperBroker(cfg)
    if mode == "live":
        broker = _load_live_broker(cfg)
        print(f"   [LIVE] execution ARMED via '{broker.name}' — REAL orders enabled.")
        return broker
    return None  # alert-only
