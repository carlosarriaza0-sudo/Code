# How TraderForge Works

TraderForge is a complete trading machine with **two blanks: your strategy and your
platform.** Everything in between is already built. You fill the two blanks by *talking
to Claude* — it interviews you and writes the code. In about 20 minutes you have a scanner
that runs your strategy, on your platform, hands-free.

```
   YOU describe          AI builds              THE ENGINE (already built)
 ┌───────────────┐   ┌────────────────┐   ┌──────────────────────────────────┐
 │ your strategy │──▶│ strategies/*.py │──▶│ scan → risk check → bracket order │
 │ your platform │──▶│  brokers/*.py   │──▶│  → watchdog → safety gates        │
 └───────────────┘   └────────────────┘   └──────────────────────────────────┘
```

---

## The 5 steps

**1. Build your strategy** — `python run.py build-strategy`
Open this folder in Claude and paste the prompt. Claude asks how *you* trade (market,
timeframe, entry, stop, target, risk), then writes your strategy into `strategies/`.
No coding, and no recycled internet system — it's built from your own rules.

**2. Connect your platform** — `python run.py connect`
Tell Claude what you trade on. Alpaca (stocks/crypto) and NinjaTrader (futures) are
included; for anything else — Interactive Brokers, Tradovate, Coinbase, Binance, Kraken,
OANDA, MetaTrader, prop-firm platforms — Claude writes the adapter for you. **The rest of
the system works the same no matter your platform.**

**3. Prove it** — `python run.py backtest`
Replays real historical data through your strategy (no look-ahead) and shows your true
**win rate and profit factor.** If it's weak, tell Claude and iterate. Aim for a profit
factor above ~1.3 over 30+ trades before risking anything.

**4. Trade it** — `python run.py scan`
Runs in one of three modes (set in `config/settings.json` → `execution.mode`):
- **alert** — just notifies you (default).
- **paper** — trades fake money so you can watch it work with zero risk.
- **live** — places **real orders** through your own broker + keys. Every trade goes on
  with a real stop and target (a bracket), so it manages and closes itself.

**5. Go hands-off** — `python run.py watch`
The supervisor scans on a loop during your session so you don't babysit it. It won't
stack duplicates and clears stale orders on startup.

---

## The three modes (always move up in order)
```
alert   →   paper   →   live
notify      fake $       real $ (your broker)
```
Never skip to live. Prove it in backtest, then paper, then start live with the smallest size.

---

## Built-in safety (works on every platform)
- **Risk sizing + daily caps** — set risk per trade, max trades/day, and a daily loss
  limit in `config/settings.json` → `risk`.
- **Real bracket stop + target** on every trade — your risk is defined before you're in.
- **Stale-order age gate** — an old/queued order can never fire "naked" late.
- **Freshness gate** — if market data looks frozen, it alerts but will NOT auto-trade.

---

## What you need
- A computer with **Python** (free — see SETUP.md).
- Access to **Claude** (Claude Code or the Claude app) — this is what builds your strategy
  and platform adapter.
- For live trading: an account + API keys with your own broker (paper keys to start).

---

## Where to go next
- **SETUP.md** — install + first run, step by step.
- **STRATEGY_GUIDE.md** — how to describe your strategy (no coding needed).
- **CONNECT-AND-AUTOTRADE.md** — connect your platform and enable auto-trading.

> ⚠️ TraderForge is an educational tool. Live trading uses your own broker, keys, and money,
> at your own risk. It is not financial advice; trading involves substantial risk of loss.
> See `customer-legal/01-DISCLAIMER.md`.
