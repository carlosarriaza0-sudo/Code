"""
risk.py — generic, broker-agnostic risk guardrails.

This is intentionally simple and SAFE-by-default. It never places a real order.
It (a) sizes positions off your account + risk-per-trade, and (b) blocks signals
that break your daily rules. Tune everything in config/settings.json -> "risk".
"""


class RiskManager:
    def __init__(self, cfg):
        r = cfg.get("risk", {})
        self.account = r.get("account_size", 25000)
        self.risk_per_trade = r.get("risk_per_trade_pct", 1.0) / 100.0
        self.max_trades = r.get("max_trades_per_day", 5)
        self.daily_loss_cap = abs(r.get("daily_loss_cap", 500))
        self.min_rr = r.get("min_rr", 1.5)
        self.cooldown_min = r.get("cooldown_minutes_after_loss", 10)

    def position_size(self, entry, stop, dollars_per_point=1.0):
        """How many units/contracts to risk no more than risk_per_trade of the account."""
        risk_dollars = self.account * self.risk_per_trade
        points = abs(entry - stop)
        if points <= 0:
            return 0
        return max(0, round(risk_dollars / (points * dollars_per_point)))

    def accepts(self, signal, day_state):
        """Return (ok: bool, reason: str)."""
        if day_state.get("trades", 0) >= self.max_trades:
            return False, "max trades/day reached"
        if day_state.get("realized", 0) <= -self.daily_loss_cap:
            return False, "daily loss cap hit"
        risk = abs(signal.entry - signal.stop)
        if risk <= 0:
            return False, "invalid stop (zero risk)"
        rr = abs(signal.target - signal.entry) / risk
        if rr < self.min_rr:
            return False, f"R:R {rr:.2f} below minimum {self.min_rr}"
        return True, "ok"
