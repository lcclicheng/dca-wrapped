"""Gather -> analyse for DCA Wrapped.

Fetches the coin's daily price history from CoinGecko (cached locally),
walks the buy schedule, and computes every figure on the report card.
Every figure carries the endpoint that produced it; anything missing is
recorded in `gaps` and printed in the report — never estimated silently.
"""
from __future__ import annotations

import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from typing import Optional

from . import mathx
from .client import ApiError

MAX_SHIFT_DAYS = 3  # a buy may use the nearest available day within +/-3d

EP_RANGE = "GET /coins/{id}/market_chart/range"
EP_PRICE = "GET /simple/price"
EP_INFO = "GET /coins/{id}"


def _ts(d: date) -> int:
    return int(datetime.combine(d, time.min, tzinfo=timezone.utc).timestamp())


def parse_daily_series(raw: dict) -> list:
    """Reduce a market_chart response to [(date, price)] one per UTC day.

    CoinGecko returns hourly points for short ranges and daily points for
    long ones; for days with several points the LAST point of the UTC day
    is kept, so every day has exactly one price.
    """
    by_day = {}
    for ms, price in raw.get("prices", []):
        d = datetime.fromtimestamp(ms / 1000, tz=timezone.utc).date()
        by_day[d] = float(price)
    return sorted(by_day.items())


def fetch_series(client, coin_id: str, vs: str, start: date, end: date,
                 cache_dir: Optional[Path], refresh: bool = False) -> list:
    """Daily price series for [start, end], from cache when available."""
    cache_file = None
    if cache_dir is not None:
        cache_dir = Path(cache_dir)
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_file = cache_dir / f"{coin_id}-{vs}-{start.isoformat()}-{end.isoformat()}.json"
        if cache_file.exists() and not refresh:
            return parse_daily_series(json.loads(cache_file.read_text()))
    raw = client.coin_market_chart_range(coin_id, vs, _ts(start),
                                         _ts(end) + 86399)
    if cache_file is not None:
        cache_file.write_text(json.dumps(raw))
    return parse_daily_series(raw)


def price_on(series_map: dict, target: date):
    """(price, actual_date) for target or nearest day within +/-3 days."""
    if target in series_map:
        return series_map[target], target
    for shift in range(1, MAX_SHIFT_DAYS + 1):
        for cand in (target - timedelta(days=shift),
                     target + timedelta(days=shift)):
            if cand in series_map:
                return series_map[cand], cand
    return None, None


def run_dca(client, coin_id: str, amount: float, frequency: str,
            start: date, end: date, vs: str = "usd",
            cache_dir: Optional[Path] = None, refresh: bool = False) -> dict:
    """Run the full DCA simulation. Returns a result dict for the report."""
    gaps: list = []
    sources: dict = {}

    # --- identity (name / symbol) -------------------------------------
    name, symbol = coin_id, coin_id.upper()
    try:
        info = client.coin_info(coin_id)
        name = info.get("name") or coin_id
        symbol = (info.get("symbol") or symbol).upper()
        sources["identity"] = EP_INFO
    except ApiError as exc:
        gaps.append(f"Coin identity lookup failed ({exc}); the card falls "
                    f"back to the coin id '{coin_id}'.")

    # --- price history --------------------------------------------------
    series = fetch_series(client, coin_id, vs, start, end, cache_dir, refresh)
    if not series:
        raise ValueError(f"CoinGecko returned no price history for "
                         f"'{coin_id}' in {start}..{end} — nothing to compute.")
    sources["history"] = EP_RANGE
    series_map = dict(series)
    first_day, last_day = series[0][0], series[-1][0]
    if first_day > start:
        gaps.append(f"Price history starts {first_day.isoformat()}, after "
                    f"the requested start {start.isoformat()}; the schedule "
                    f"is unchanged and early buys resolve by the "
                    f"+/-{MAX_SHIFT_DAYS}-day nearest-day rule or are skipped.")

    # --- current price --------------------------------------------------
    current_price = series[-1][1]
    current_source = f"last point of {EP_RANGE}"
    try:
        sp = client.simple_price(coin_id, vs)
        live = float(sp[coin_id][vs])
        if live > 0:
            current_price = live
            current_source = EP_PRICE
            sources["current_price"] = EP_PRICE
    except (ApiError, KeyError, TypeError, ValueError) as exc:
        gaps.append(f"Current-price lookup failed ({exc}); the last "
                    f"history point ({series[-1][1]}) is used instead.")
    sources.setdefault("current_price", current_source)

    # --- walk the schedule ---------------------------------------------
    schedule = mathx.generate_buy_dates(start, end, frequency)
    buys, skipped, shifted = [], 0, 0
    for d in schedule:
        price, actual = price_on(series_map, d)
        if price is None or price <= 0:
            skipped += 1
            continue
        if actual != d:
            shifted += 1
        buys.append({"date": d, "price_date": actual, "price": price,
                     "amount_usd": amount, "coins": amount / price})
    if skipped:
        gaps.append(f"{skipped} of {len(schedule)} scheduled buys were "
                    f"skipped: no price within +/-{MAX_SHIFT_DAYS} days of "
                    f"the buy date (counted here, never interpolated).")
    if shifted:
        gaps.append(f"{shifted} buys used the nearest available day's "
                    f"price (within +/-{MAX_SHIFT_DAYS} days of schedule).")
    if not buys:
        raise ValueError("Every scheduled buy was skipped (no prices) — "
                         "nothing to compute.")

    # --- headline figures -------------------------------------------------
    agg = mathx.accumulate(buys)
    current_value = agg["coins"] * current_price
    ret = mathx.return_pct(current_value, agg["total_invested"])
    best = min(buys, key=lambda b: b["price"])
    worst = max(buys, key=lambda b: b["price"])
    underwater = mathx.longest_underwater(series, buys)
    lump = mathx.lump_sum(agg["total_invested"], buys[0]["price"],
                          current_price)
    if abs(current_value - lump["value"]) < 1e-9:
        winner = "tie"
    else:
        winner = "dca" if current_value > lump["value"] else "lump"

    # --- portfolio value series (for the chart) ---------------------------
    value_series = []
    bi, inv, held = 0, 0.0, 0.0
    buys_sorted = sorted(buys, key=lambda b: b["date"])
    for d, price in series:
        while bi < len(buys_sorted) and buys_sorted[bi]["date"] <= d:
            inv += buys_sorted[bi]["amount_usd"]
            held += buys_sorted[bi]["coins"]
            bi += 1
        if inv > 0:
            value_series.append({"date": d, "price": price,
                                 "invested": inv, "value": held * price,
                                 "coins": held})

    return {
        "coin_id": coin_id, "name": name, "symbol": symbol, "vs": vs,
        "amount": amount, "frequency": frequency,
        "start": start, "end": end,
        "series": series, "value_series": value_series, "buys": buys,
        "n_scheduled": len(schedule), "n_skipped": skipped,
        "n_shifted": shifted,
        "total_invested": agg["total_invested"], "coins": agg["coins"],
        "avg_cost": agg["avg_cost"], "n_buys": agg["n_buys"],
        "current_price": current_price, "current_value": current_value,
        "return_pct": ret, "best_buy": best, "worst_buy": worst,
        "underwater": underwater, "lump": lump, "winner": winner,
        "sources": sources, "gaps": gaps,
    }
