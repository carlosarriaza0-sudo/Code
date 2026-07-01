"""
ninjatrader.py — LIVE execution through NinjaTrader 8 (futures: MES, ES, NQ, MNQ...).

This is the "let the scanner trade for you" path for futures traders. It uses a
proven file-bridge design:

  TraderForge  ->  writes orders/pending_order.json
  PythonBridge (running on your NT8 chart)  ->  polls that file every second,
      places a REAL bracket order on your connected account
      (market entry + OCO stop + OCO target), writes orders/result.json.

So the stop and target are REAL exchange orders — the trade manages and closes
itself even if TraderForge or your PC goes down. Full setup: CONNECT-AND-AUTOTRADE.md.

SAFETY: every order is stamped with created_epoch. The bridge rejects any entry
older than 15 seconds, so a stale/queued order can never fire "naked" later.
"""
import json
import os
import time

from scanner.execution import Broker


class NinjaTraderBroker(Broker):
    name = "ninjatrader"

    def __init__(self, cfg):
        ex = cfg.get("execution", {})
        self.orders_dir = ex.get("orders_dir", "orders")
        self.tick_size = float(ex.get("tick_size", 0.25))  # MES/ES/NQ/MNQ = 0.25
        os.makedirs(self.orders_dir, exist_ok=True)
        self.pending = os.path.join(self.orders_dir, "pending_order.json")
        self.result = os.path.join(self.orders_dir, "result.json")
        print(f"   [NT8] file-bridge at {os.path.abspath(self.orders_dir)} "
              f"(tick_size={self.tick_size}) — PythonBridge must be running on your chart.")

    def _ticks(self, a, b):
        return max(1, round(abs(a - b) / self.tick_size))

    def submit(self, signal, symbol, qty):
        order = {
            "direction": "LONG" if signal.direction == "long" else "SHORT",
            "qty": int(qty),
            "stop_ticks": self._ticks(signal.entry, signal.stop),
            "target_ticks": self._ticks(signal.entry, signal.target),
            "created_epoch": int(time.time()),
            "symbol": symbol,
        }
        with open(self.pending, "w") as f:
            json.dump(order, f)
        print(f"   [NT8] queued {order['direction']} {qty} {symbol} "
              f"stop {order['stop_ticks']}t / target {order['target_ticks']}t")
        return self._await_ack()

    def close(self, symbol=None):
        """Flatten whatever is open (always safe — exempt from the age gate)."""
        order = {"direction": "CLOSE", "created_epoch": int(time.time())}
        with open(self.pending, "w") as f:
            json.dump(order, f)
        print("   [NT8] flatten sent")
        return self._await_ack()

    def _await_ack(self, timeout=8):
        start = time.time()
        while time.time() - start < timeout:
            if os.path.exists(self.result):
                try:
                    return json.load(open(self.result))
                except Exception:
                    pass
            time.sleep(0.5)
        return {"status": "no_ack",
                "note": "bridge did not confirm — is PythonBridge running AND enabled on your chart?"}
