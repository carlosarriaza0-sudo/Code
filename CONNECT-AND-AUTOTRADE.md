# Connect Your Platform & Let TraderForge Trade for You

**The whole system works the same no matter what you trade on.** Scan -> risk check →
real bracket order (entry + stop + target) -> hands-off watchdog -> stale-data guard. The
*only* part that changes for your platform is a thin **adapter** that speaks its API.
Pick yours, plug it in, done.

```
alert   ->   paper   ->   live
notify      fake $        real $ (YOUR platform)
```

Set the mode in `config/settings.json` under `"execution"`. Move up one step at a time.

---

## Step 1 — Pick your platform
| Your platform | What to do |
|---|---|
| **Alpaca** (US stocks + crypto) | Included. Set `execution.broker: "alpaca"` + your keys. |
| **NinjaTrader 8** (futures: MES/ES/NQ…) | Included. Set `execution.broker: "ninjatrader"` + install the bridge (below). |
| **Anything else** — Interactive Brokers, Tradovate, Coinbase, Binance, Kraken, Bybit, OANDA, MetaTrader, a prop-firm platform… | Run `python run.py connect`. Your AI builds the adapter for it from that platform's API, then tests it in paper. |

You are never locked to one broker — it's a plug-in.

---

## Step 2 — Always prove it in paper first
1. Build + backtest your strategy (`python run.py build-strategy`) until profit factor > ~1.3.
2. Set `"execution": { "mode": "paper" }`, run `python run.py scan`. It "trades" fake
   money; fills log to `data/paper_orders.json`.
3. Happy? Move to live on your platform.

---

## Step 3 — Go live on YOUR platform

### If it's included (Alpaca)
```json
"execution": {
  "mode": "live",
  "broker": "alpaca",
  "keys": { "api_key": "YOUR_KEY", "api_secret": "YOUR_SECRET",
            "base_url": "https://paper-api.alpaca.markets" }
}
```
Keep `base_url` on the paper endpoint until confident; switch to
`https://api.alpaca.markets` for real money.

### If it's included (NinjaTrader 8 — futures, the file-bridge)
TraderForge writes an order to a folder; a small strategy on your NT8 chart reads it and
places a **real OCO bracket** on your connected account — so the stop/target are real
exchange orders that manage the trade even if your PC drops.
1. In NT8: **NinjaScript Editor -> New Strategy**, paste `ninjatrader/PythonBridge.cs`, **F5** to compile.
2. Add **PythonBridge** to your instrument's chart; set its **OrderFolder** parameter to
   an absolute path; **enable** it (green dot).
3. In `config/settings.json`:
   ```json
   "execution": { "mode": "live", "broker": "ninjatrader",
                  "orders_dir": "C:/Users/YOU/Documents/TraderForge/orders", "tick_size": 0.25 }
   ```
4. `python run.py scan` — real bracket orders fire on your signals.

### If it's any other platform
```
python run.py connect
```
Paste the prompt into Claude, say which platform you use, and it writes a `brokers/<yours>.py`
adapter from that platform's API (or a local bridge if it has no API), wires your keys, and
tests it in paper. Same as the included ones — nothing about the rest of the system changes.

---

## Step 4 — Run it hands-off (the watchdog)
```
python run.py watch
```
Scans on a loop during your session, won't stack duplicates (heartbeat lock), and purges
any leftover order on startup so nothing fires late after a reconnect. Set your session in
`config/settings.json` -> `"watchdog"` (empty `session_et` = 24/7 for crypto; `"09:25-16:15"`
+ days `"0-4"` for stock/futures RTH). Have your OS relaunch it (Task Scheduler / cron) to
keep it always-on.

---

## Guardrails (identical on every platform)
- **Risk sizing + daily caps** — `config/settings.json` -> `"risk"`.
- **Real bracket stop + target** on every trade.
- **Stale-order age gate** — a queued/old entry can't fire late.
- **Freshness gate** — stale market data -> alert only, no auto-trade (`execution.max_bar_age_min`).

## ⚠️ Before real money
Live trading uses YOUR platform, YOUR keys, on YOUR machine, at YOUR risk. Prove it in
backtest and paper first; start with the smallest size. Trading involves substantial risk
of loss. See `customer-legal/01-DISCLAIMER.md`.
