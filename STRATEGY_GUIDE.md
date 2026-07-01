# How to Describe Your Strategy

You don't need to know how to code. You just need to describe your trading the way you'd
explain it to a friend. Claude turns that into the actual rules. This guide shows you how
to describe it clearly enough that the scanner can act on it.

---

## A strategy is just 4 answers
Every mechanical strategy boils down to:
1. **When do I look?** (which symbols, which timeframe)
2. **What gets me IN?** (the entry trigger)
3. **Where do I get OUT if wrong?** (stop loss)
4. **Where do I take PROFIT?** (target)

If you can answer those four, you have a strategy the scanner can run.

---

## Make it mechanical
The scanner needs rules a computer can check. Turn feelings into conditions:

| Vague (won't work) | Mechanical (works) |
|---|---|
| "Buy when it looks strong" | "Buy when price closes above the 20 EMA **and** RSI > 50" |
| "Sell at the top" | "Sell when price tags the upper Bollinger Band **and** RSI > 70" |
| "Get in on a dip" | "Buy when price pulls back to the 50 EMA in an uptrend" |
| "Cut losses fast" | "Stop = 1.5 × ATR below entry" |
| "Let winners run" | "Target = 3 × the risk (3R)" |

Don't worry about getting the numbers perfect — backtest and adjust.

---

## Building blocks the scanner already knows
Claude can use any of these when writing your rules (they're in `scanner/indicators.py`):
- **Moving averages** — EMA, SMA (trend, pullback levels)
- **RSI** — overbought/oversold momentum
- **ATR** — volatility, great for sizing stops and targets
- **Bollinger Bands** — stretch from the mean
- **VWAP** — intraday fair value
- **MACD** — momentum/trend shifts
- Raw price action — highs, lows, breakouts, closes, prior-bar comparisons

---

## Three worked examples
You can hand Claude something this simple:

**Pullback (trend-following)**
> "Trade SPY on the 15m. When the 50 EMA is above the 200 EMA (uptrend) and price
> pulls back to touch the 20 EMA then closes green, go long. Stop 1.5×ATR below entry,
> target 2R. Long only."

**Mean reversion**
> "Trade BTC-USD on the 5m. Go long when RSI drops under 30 and the current bar closes
> back above the lower Bollinger Band. Stop below the low of the signal bar, target the
> middle band. Risk 1% per trade."

**Breakout**
> "Trade TSLA on the 5m, mornings only. Go long when price breaks above the high of the
> first 30 minutes on above-average volume. Stop at the breakout level, target 2R."

---

## Tips for a good result
- **Start simple.** One clear entry + one stop + one target. Add filters later.
- **Pick liquid symbols** for clean data (SPY, QQQ, AAPL, BTC-USD).
- **Match timeframe to your life.** Daily/1h if you can't watch screens; 1m/5m if you can.
- **Trust the backtest, not your hopes.** If profit factor < 1, the edge isn't there yet —
  tell Claude and iterate.
- **You can have several strategies.** Each is its own file in `strategies/`; switch by
  changing `"strategy"` in `config/settings.json`.

---

## Want to peek at finished code?
Open `examples/ema_cross_demo.py`. That's exactly the shape Claude will produce for you —
a small class with an `evaluate()` method that returns a `Signal` or `None`. You never
have to write it yourself, but it's there if you're curious.
