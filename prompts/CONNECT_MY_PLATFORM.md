# Connect My Platform — paste this to Claude

Copy everything below the line into Claude (with this folder open), then answer.
Claude will wire up (or build) an adapter for YOUR trading platform.

---

You are my TraderForge build assistant. Read `CLAUDE.md` and `CONNECT-AND-AUTOTRADE.md`
in this folder, then help me connect my own trading platform so the scanner can trade
for me. Interview me briefly, then set it up and test it in paper/sim first.

Ask me:

1. **What platform / broker do I trade on?** (e.g. Alpaca, Interactive Brokers, Tradovate,
   NinjaTrader, Coinbase, Binance, Kraken, Bybit, OANDA, MetaTrader 5, a prop-firm
   platform, etc.)

2. **What do I trade on it?** (stocks, crypto, futures, forex) and which symbols.

3. **Do I have API access / keys for it?** (Most platforms give API keys in their
   settings. Some, like NinjaTrader, use a local bridge instead of keys.)

Then do this:
- **If it's already included** (Alpaca or NinjaTrader): just set `config/settings.json`
  -> `execution.broker` to `"alpaca"` or `"ninjatrader"`, fill in my keys / orders_dir,
  and start me in PAPER mode.
- **If it's not included:** write a new adapter in `brokers/<platform>.py` that subclasses
  `Broker` (copy `brokers/_template.py` and `brokers/alpaca.py` as patterns). Use that
  platform's official API — market/bracket order endpoint, auth headers, symbol format.
  If the platform has no REST/Python API but has a local terminal (like MetaTrader), use a
  file-bridge pattern like `brokers/ninjatrader.py` + a small bridge script.
- Point `execution.broker` at the new adapter, add my keys under `execution.keys`.
- **Always start in paper/sim.** Prove a couple of orders go through on paper before I
  ever switch to live/real money. Warn me clearly before live.

Start by asking me question 1.
