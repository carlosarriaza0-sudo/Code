# TraderForge — Step-by-Step Setup

This guide takes you from zero to a running, personalized scanner. No coding required —
Claude writes the code. You just answer questions about how you trade.

Estimated time: **15–20 minutes.**

---

## Step 0 — What you need
- A computer (Windows, Mac, or Linux).
- **Python 3.10 or newer.** Check with `python --version`. If you don't have it, get it
  from [python.org](https://www.python.org/downloads/) (tick "Add Python to PATH" on
  Windows).
- **Claude** — either [Claude Code](https://claude.com/claude-code) (best, runs in your
  terminal) or the Claude desktop/web app. This is what builds your strategy.

---

## Step 1 — Get the kit
**Option A — Download ZIP:** click *Code ▸ Download ZIP* on the GitHub page, then unzip
it somewhere easy like your Desktop.

**Option B — Git clone:**
```bash
git clone <the-repo-url> traderforge
cd traderforge
```

---

## Step 2 — Install the requirements
Open a terminal **inside the `traderforge` folder** and run:
```bash
pip install -r requirements.txt
```
This installs the data feed (yfinance) and math libraries. One time only.

---

## Step 3 — Create your config
```bash
python run.py setup
```
This creates `config/settings.json`. Open it in any text editor and set:
- `"symbols"` — what to watch, e.g. `["AAPL","TSLA","BTC-USD"]`
  (stocks = ticker, crypto = `BTC-USD`, futures = `ES=F`, forex = `EURUSD=X`)
- `"timeframe"` — your chart: `"1m"`, `"5m"`, `"15m"`, `"1h"`, or `"1d"`
- `"risk"` — your account size, % risked per trade, daily loss cap, max trades/day

Leave `"strategy"` as-is for now — Claude sets that next.

---

## Step 4 — Teach Claude your strategy (the important part)
```bash
python run.py build-strategy
```
This prints a prompt. **Open this `traderforge` folder in Claude**, paste that prompt,
and hit enter. Claude will:
1. Ask you a few questions about how you trade (market, timeframe, entry, exit, risk).
2. Restate your strategy as clear rules and confirm with you.
3. **Write your strategy file** into `strategies/` and point your config at it.

👉 If you're not sure how to describe your strategy, read **[STRATEGY_GUIDE.md](STRATEGY_GUIDE.md)** first.

---

## Step 5 — Backtest it
```bash
python run.py backtest
```
You'll see win rate, profit factor, and net result over recent history. If it looks
weak, just tell Claude — it'll adjust the rules and you backtest again. Repeat until
you're happy. **Aim for a profit factor above ~1.3 over 30+ trades before trusting it.**

---

## Step 6 — Go live (alerts)
```bash
python run.py scan
```
The scanner now watches your symbols and prints an alert whenever your setup appears.
It runs until you press `Ctrl+C`. To test a single pass without waiting:
```bash
python run.py scan --once
```

### Optional — phone alerts via Telegram
1. In Telegram, message **@BotFather**, send `/newbot`, copy the **bot token**.
2. Message your new bot once, then open
   `https://api.telegram.org/bot<TOKEN>/getUpdates` in a browser to find your
   **chat id**.
3. In `config/settings.json`, set `alerts.telegram.enabled` to `true` and paste the
   token + chat id.

---

## Everyday commands
| Command | What it does |
|---|---|
| `python run.py scan` | Run the live scanner (alerts) |
| `python run.py scan --once` | One pass then exit (testing) |
| `python run.py backtest` | Replay history through your strategy |
| `python run.py backtest --symbol BTC-USD` | Backtest one symbol |
| `python run.py stats` | Show the last backtest's performance |
| `python run.py build-strategy` | Change or add a strategy (talk to Claude) |

---

## Troubleshooting
- **`python: command not found`** → try `python3` instead, or reinstall Python with
  "Add to PATH" checked.
- **`yfinance not installed`** → rerun `pip install -r requirements.txt`.
- **"strategy is still BLANK / never signals"** → you haven't built it yet. Run
  `python run.py build-strategy` and go through Step 4.
- **No data / empty backtest** → the symbol or timeframe may be unsupported by the free
  feed (e.g. 1m data only goes back ~7 days). Try a larger timeframe or a common symbol
  like `SPY` or `BTC-USD`.
- **Want to see what a finished strategy looks like?** Set `"strategy":
  "examples/ema_cross_demo.py"` in your config and run a backtest. Then switch it back.
