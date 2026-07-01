# TraderForge 🔨📈

**Build your own trading scanner by talking to Claude.**

TraderForge is a complete, blank trading-scanner framework. The engine, market-data
feed, risk guardrails, alerts, journal, and backtester are all built and ready. The
*one* piece that's missing is the trading strategy — **and that's the point.** You don't
get someone else's recycled, off-the-internet system. You open this folder in Claude,
describe how *you* trade, and Claude writes a scanner that's uniquely yours.

> Runs three ways: **alert** (just notify you — default), **paper** (simulated trades to
> prove it works), or **live** (auto-trade through *your own* broker + keys). Safe by
> default, you flip on live yourself. You stay in control.

---

## Why it's different
- 🧠 **Yours, not borrowed.** Ships with **no** built-in strategies. Claude builds yours
  from a short interview about your own rules.
- 🔌 **Plug-in strategies.** Each strategy is one small file. Keep many, switch with one
  line of config.
- 📊 **Honest backtester.** No look-ahead. See real win rate / profit factor before you
  risk a cent.
- 🛰️ **Free data.** Stocks, crypto, futures, and forex via yfinance — no API key.
- 📱 **Alerts your way.** Console out of the box; optional Telegram.
- ⚡ **Alert · paper · live.** Get alerts, paper-trade to prove it, or auto-trade for real.
  Live is opt-in with your own keys.
- 🔗 **Any platform.** Same hands-off system (real bracket orders + watchdog) on whatever you
  trade — Alpaca & NinjaTrader included; your AI wires up any other broker on request.
- 🛡️ **Safe by default.** Ships in alert mode. Risk caps built in. You enable live yourself.

---

## 60-second quickstart
```bash
pip install -r requirements.txt
python run.py setup            # create your config
python run.py build-strategy   # prints the prompt — paste it to Claude
# ...answer Claude's questions; it writes your strategy...
python run.py backtest         # see how it would have done
python run.py scan             # go live (alerts)
```

New to this? Read **[HOW-IT-WORKS.md](HOW-IT-WORKS.md)** for the big picture, then
**[SETUP.md](SETUP.md)** for the full walkthrough, then
**[STRATEGY_GUIDE.md](STRATEGY_GUIDE.md)** to learn how to describe a strategy. To connect
a broker and let it trade for you, see **[CONNECT-AND-AUTOTRADE.md](CONNECT-AND-AUTOTRADE.md)**
(Alpaca for stocks/crypto, NinjaTrader for futures).

---

## What's in the box
```
traderforge/
├─ run.py                 # all commands: setup / build-strategy / scan / backtest / stats
├─ CLAUDE.md              # instructions Claude reads to build your strategy
├─ SETUP.md               # step-by-step setup guide
├─ STRATEGY_GUIDE.md      # how to turn your trading style into rules
├─ SELLING.md             # (for resellers) how to distribute this kit
├─ config/
│  └─ settings.example.json
├─ scanner/              # the engine (already built — you don't touch this)
│  ├─ engine.py  datafeed.py  indicators.py  strategy_base.py
│  ├─ risk.py    alerts.py    journal.py     backtest.py   loader.py
├─ strategies/
│  └─ _template.py        # YOUR blank strategy — Claude fills this in
├─ examples/
│  └─ ema_cross_demo.py   # a demo so you can see the shape of a finished strategy
└─ prompts/
   └─ BUILD_MY_STRATEGY.md
```

---

## License & Legal
- **License:** [LICENSE](LICENSE) — personal/internal use only, **no resale or redistribution**.
- **Selling it yourself?** Read **[LEGAL.md](LEGAL.md)** — business setup, taxes, required
  policies, and the trading-specific rules (disclaimers, no profit claims, CFTC backtest
  notice) you need before you take a payment.

## ⚠️ Disclaimer
TraderForge is educational software for research and alerting. It is not financial
advice. Trading involves substantial risk of loss. Backtested results do not guarantee
future performance. You are responsible for your own trades. Always test on paper first.
See [LEGAL.md](LEGAL.md) Appendix A for the full disclaimer.
