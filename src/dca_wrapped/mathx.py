"""Pure math for DCA Wrapped. No I/O, no network.

Model (stated in every report):
- Buys happen on a fixed schedule (weekly: every 7 days from the start
  date; monthly: the same day-of-month each month, clamped to the last
  day of shorter months) for a fixed USD amount.
- Each buy uses the actual CoinGecko price of its scheduled day (nearest
  available day within +/-3 days, otherwise the buy is skipped and
  counted as a data gap). No interpolation anywhere.
- The lump-sum comparison invests the SAME total amount, once, at the
  first executed buy's price.
"""
from __future__ import annotations

import calendar
from datetime import date, timedelta
from typing import Optional


def _add_month_clamped(anchor: date, months: int) -> date:
    """Date `months` months after `anchor`, day clamped to month length."""
    total = (anchor.year * 12 + (anchor.month - 1)) + months
    year, month0 = divmod(total, 12)
    month = month0 + 1
    last_day = calendar.monthrange(year, month)[1]
    return date(year, month, min(anchor.day, last_day))


def generate_buy_dates(start: date, end: date, frequency: str) -> list:
    """All scheduled buy dates in [start, end] for the frequency.

    weekly  -> start, start+7d, start+14d, ...
    monthly -> same day-of-month monthly (Jan 31 -> Feb 28/29 -> Mar 31).
    """
    if end < start:
        return []
    dates = []
    if frequency == "weekly":
        d = start
        while d <= end:
            dates.append(d)
            d += timedelta(days=7)
    elif frequency == "monthly":
        n = 0
        while True:
            d = _add_month_clamped(start, n)
            if d > end:
                break
            dates.append(d)
            n += 1
    else:
        raise ValueError(f"unknown frequency: {frequency!r}")
    return dates


def accumulate(buys: list) -> dict:
    """Aggregate executed buys: [{date, price, amount_usd, coins}, ...]."""
    invested = sum(b["amount_usd"] for b in buys)
    coins = sum(b["coins"] for b in buys)
    return {
        "total_invested": invested,
        "coins": coins,
        "n_buys": len(buys),
        "avg_cost": (invested / coins) if coins > 0 else None,
    }


def return_pct(value: float, invested: float) -> Optional[float]:
    """Percentage return of `value` over `invested` (None if invested<=0)."""
    if invested is None or invested <= 0:
        return None
    return (value / invested - 1.0) * 100.0


def lump_sum(total_invested: float, first_price: float,
             current_price: float) -> dict:
    """Invest the whole amount once at `first_price`; value it today."""
    coins = total_invested / first_price if first_price > 0 else 0.0
    value = coins * current_price
    return {"coins": coins, "value": value,
            "return_pct": return_pct(value, total_invested)}


def longest_underwater(series: list, buys: list) -> dict:
    """Longest stretch where portfolio value < cumulative invested.

    `series` is [(date, price), ...] sorted by date (daily). Buys are the
    executed buys. A day counts as underwater when the value of the coins
    bought up to and including that day is below the cash put in by then.
    Returns {"days": int, "start": date|None, "end": date|None,
             "currently": bool}. Simple by design: one pass, daily steps.
    """
    if not series or not buys:
        return {"days": 0, "start": None, "end": None, "currently": False}
    buys_sorted = sorted(buys, key=lambda b: b["date"])
    invested = 0.0
    coins = 0.0
    bi = 0
    run_start = None
    best = {"days": 0, "start": None, "end": None}
    currently = False
    for d, price in series:
        while bi < len(buys_sorted) and buys_sorted[bi]["date"] <= d:
            invested += buys_sorted[bi]["amount_usd"]
            coins += buys_sorted[bi]["coins"]
            bi += 1
        if invested <= 0:
            continue
        underwater = coins * price < invested - 1e-9
        if underwater:
            if run_start is None:
                run_start = d
            span = (d - run_start).days + 1
            if span > best["days"]:
                best = {"days": span, "start": run_start, "end": d}
            currently = True
        else:
            run_start = None
            currently = False
    best["currently"] = currently
    return best
