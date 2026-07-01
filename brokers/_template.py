"""
_template.py — blank broker adapter. Your AI fills this in for YOUR platform.

TraderForge is platform-agnostic. It already includes:
  - brokers/alpaca.py       (US stocks + crypto)
  - brokers/ninjatrader.py  (futures, via the NinjaTrader file bridge)

For ANY other platform — Interactive Brokers, Tradovate, Coinbase, Binance,
Kraken, Bybit, OANDA (forex), MetaTrader 5, TradeLocker, a prop-firm platform,
etc. — you don't hand-code it. Open this folder in Claude and run:

    python run.py connect

Tell Claude which platform you trade on; it writes the adapter here from that
broker's API, wires up config/settings.json, and tests it in paper first.

CONTRACT: subclass Broker and implement submit(). That's the only required method.
Read keys/endpoints from config execution.keys and execution.*.
"""
from scanner.execution import Broker


class MyBroker(Broker):
    name = "my-broker"

    def __init__(self, cfg):
        ex = cfg.get("execution", {})
        self.keys = ex.get("keys", {})
        # Set up your platform's API client / connection here.

    def submit(self, signal, symbol, qty):
        # Place an order through YOUR platform's API. You have:
        #   side   = "buy" if signal.direction == "long" else "sell"
        #   qty    = how many units/contracts/shares
        #   signal.entry / signal.stop / signal.target  (prices)
        # Return whatever the API returns (or a dict describing the result).
        raise NotImplementedError(
            "This broker is blank. Run:  python run.py connect  "
            "— Claude will build it for your platform."
        )

    def close(self, symbol=None):
        # Optional: flatten an open position on your platform.
        pass
