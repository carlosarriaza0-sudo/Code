#!/usr/bin/env python
"""
TraderForge — command line entry point.

  python run.py setup            # create your config from the example
  python run.py build-strategy   # print the prompt that teaches Claude YOUR strategy
  python run.py connect          # connect YOUR trading platform (talk to Claude)
  python run.py scan             # run the scanner (alert / paper / live per config)
  python run.py scan --once      # one pass, then exit (good for testing)
  python run.py watch            # hands-off supervisor: scan on a loop
  python run.py backtest         # replay history through your strategy
  python run.py backtest --symbol BTC-USD
  python run.py stats            # performance of the last backtest
"""
import argparse
import os
import shutil
import sys

# Make console output UTF-8 safe (Windows terminals default to cp1252 and choke
# on arrows/emoji/box characters that show up in guides and AI-written content).
try:
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def cmd_setup(args):
    os.makedirs("config", exist_ok=True)
    src, dst = "config/settings.example.json", "config/settings.json"
    if os.path.exists(dst) and not args.force:
        print(f"{dst} already exists (use --force to overwrite).")
    else:
        shutil.copy(src, dst)
        print(f"Created {dst}")
    print("\nNext steps:")
    print("  1. Edit config/settings.json — set your symbols + risk numbers.")
    print("  2. Teach Claude your strategy:  python run.py build-strategy")
    print("  3. Test it:                     python run.py backtest")
    print("  4. Go live (alerts):            python run.py scan")


def cmd_build(args):
    path = "prompts/BUILD_MY_STRATEGY.md"
    print(open(path, encoding="utf-8").read())
    print("\n" + "=" * 60)
    print("HOW TO USE THIS: open this folder in Claude (Claude Code or the")
    print("desktop app), paste the prompt above, and answer the questions.")
    print("Claude will write your strategy file into strategies/ for you.")
    print("=" * 60)


def cmd_scan(args):
    from scanner.engine import run
    run(once=args.once)


def cmd_watch(args):
    from scanner.watchdog import run
    run()


def cmd_connect(args):
    path = "prompts/CONNECT_MY_PLATFORM.md"
    print(open(path, encoding="utf-8").read())
    print("\n" + "=" * 60)
    print("Paste the prompt above into Claude (with this folder open). It will")
    print("wire up — or build — an adapter for YOUR trading platform, then test")
    print("it in paper mode. The rest of the system works the same on any platform.")
    print("=" * 60)


def cmd_backtest(args):
    from scanner.backtest import backtest
    backtest(symbol=args.symbol)


def cmd_stats(args):
    from scanner.journal import Journal, print_stats
    print_stats(Journal().load_trades())


def main():
    p = argparse.ArgumentParser(prog="TraderForge")
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("setup", help="create config from example")
    s.add_argument("--force", action="store_true")
    s.set_defaults(func=cmd_setup)

    b = sub.add_parser("build-strategy", help="print the teach-Claude prompt")
    b.set_defaults(func=cmd_build)

    sc = sub.add_parser("scan", help="run the live scanner")
    sc.add_argument("--once", action="store_true", help="one pass then exit")
    sc.set_defaults(func=cmd_scan)

    w = sub.add_parser("watch", help="run the hands-off supervisor (scan on a loop)")
    w.set_defaults(func=cmd_watch)

    cn = sub.add_parser("connect", help="connect YOUR trading platform (talk to Claude)")
    cn.set_defaults(func=cmd_connect)

    bt = sub.add_parser("backtest", help="replay history through your strategy")
    bt.add_argument("--symbol", help="limit to one symbol")
    bt.set_defaults(func=cmd_backtest)

    st = sub.add_parser("stats", help="show last backtest performance")
    st.set_defaults(func=cmd_stats)

    args = p.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
