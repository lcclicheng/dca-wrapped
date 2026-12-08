"""CLI entry point.

Examples:
  python -m dca_wrapped --coin solana --amount 25 --frequency weekly --months 24
  python -m dca_wrapped --coin bitcoin --amount 100 --frequency monthly --start 2023-12-08
  python -m dca_wrapped --coin ethereum --amount 50 --frequency weekly --start 2025-01-06 --end 2026-01-05
"""
from __future__ import annotations

import argparse
import calendar
import os
import sys
from datetime import date, timedelta
from pathlib import Path

from .client import CoinGeckoClient
from .dca import run_dca
from .report import render_card, render_markdown

PRESETS = ("solana", "bitcoin", "ethereum")


def _load_dotenv() -> None:
    env_file = Path(".env")
    if env_file.exists():
        for line in env_file.read_text().splitlines():
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                k, v = line.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


def _months_ago(today: date, months: int) -> date:
    total = (today.year * 12 + (today.month - 1)) - months
    year, month0 = divmod(total, 12)
    month = month0 + 1
    last = calendar.monthrange(year, month)[1]
    return date(year, month, min(today.day, last))


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(
        prog="dca_wrapped",
        description="DCA Wrapped — what steady buying would have done "
                    "(CoinGecko historical prices)")
    parser.add_argument("--coin", default="solana",
                        help="CoinGecko coin id (presets: solana, bitcoin, "
                             "ethereum; any coin id works) (default solana)")
    parser.add_argument("--amount", type=float, required=True,
                        help="USD amount per buy")
    parser.add_argument("--frequency", choices=["weekly", "monthly"],
                        default="weekly", help="buy frequency (default weekly)")
    parser.add_argument("--start", help="start date YYYY-MM-DD")
    parser.add_argument("--months", type=int,
                        help="alternative to --start: look back N months "
                             "from the end date")
    parser.add_argument("--end", help="end date YYYY-MM-DD (default today)")
    parser.add_argument("--vs", default="usd", help="quote currency (default usd)")
    parser.add_argument("--out", default="out", help="output directory (default ./out)")
    parser.add_argument("--cache-dir", default="cache",
                        help="price-history cache directory (default ./cache)")
    parser.add_argument("--refresh", action="store_true",
                        help="ignore the cache and re-fetch history")
    args = parser.parse_args(argv)

    end = (date.fromisoformat(args.end) if args.end
           else date.today())
    if args.start:
        start = date.fromisoformat(args.start)
    elif args.months:
        start = _months_ago(end, args.months)
    else:
        start = _months_ago(end, 24)
    if start >= end:
        parser.error("--start must be before --end")

    _load_dotenv()
    cg = CoinGeckoClient()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    res = run_dca(cg, args.coin, args.amount, args.frequency, start, end,
                  vs=args.vs, cache_dir=Path(args.cache_dir),
                  refresh=args.refresh)
    md_path = out / "dca-wrapped.md"
    html_path = out / "dca-wrapped.html"
    md_path.write_text(render_markdown(res))
    html_path.write_text(render_card(res))
    print(f"Wrote {md_path}")
    print(f"Wrote {html_path}")
    if res["gaps"]:
        print("Data gaps (also listed in the report):", file=sys.stderr)
        for g in res["gaps"]:
            print(f"  - {g}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
