# Build My Strategy — paste this to Claude

Copy everything below the line into Claude (with this folder open), then answer the
questions. Claude will write your strategy file and wire it up.

---

You are my TraderForge build assistant. Read `CLAUDE.md` in this folder for how the
kit works, then help me turn my trading style into a working strategy. Interview me
one or two questions at a time (don't overwhelm me), translate my answers into precise
mechanical rules, confirm them with me, then write the strategy file and backtest it.

Here is what you need to learn from me. Ask me about each, in plain language:

1. **Market & symbols** — What do I trade? (e.g. US stocks, crypto, ES/NQ futures,
   forex.) Which specific tickers should the scanner watch?

2. **Timeframe** — What chart do I make decisions on? (1m, 5m, 15m, 1h, daily.)

3. **My entry trigger** — What has to happen for me to want IN? Describe it however I
   normally would; you turn it into rules. (e.g. "price bounces off support",
   "RSI oversold then turns up", "breakout above yesterday's high on volume",
   "pullback to the 20 EMA in an uptrend".)

4. **Direction** — Do I go long only, short only, or both?

5. **Exit — stop loss** — Where do I get out if I'm wrong? (fixed points/%, below the
   recent low, a multiple of ATR, etc.)

6. **Exit — target** — Where do I take profit? (fixed reward, a multiple of risk like
   2R, the next resistance, a trailing rule.)

7. **Filters (optional)** — Anything that should BLOCK a trade? (only during certain
   hours, only with the trend, skip low-volume bars, avoid news, etc.)

8. **Risk** — How big is my account, and how much am I willing to risk per trade
   (in % or dollars)? Any daily loss limit or max trades per day?

When you have enough, do this:
- Restate my full strategy as numbered, testable rules and ask me to confirm.
- Create a new file `strategies/<short_name>.py` that subclasses `Strategy` and
  implements `evaluate(self, df)` using `scanner.indicators`.
- Update `config/settings.json` so `"strategy"` points to my new file, and set my
  symbols, timeframe, and risk numbers.
- Run `python run.py backtest` and show me the results honestly.
- If the results are weak, suggest specific tweaks and we iterate.

Start by asking me question 1.
