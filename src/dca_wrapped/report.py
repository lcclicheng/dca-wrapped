"""Render DCA Wrapped outputs: a Markdown summary and the HTML card.

The card is a single self-contained HTML file (inline CSS + inline SVG,
no external assets) designed to be screenshotted and shared. Every figure
comes from the result dict built by dca.run_dca; unavailable data is
stated in a "Data gaps" section — never estimated silently.
"""
from __future__ import annotations

import html
from datetime import datetime, timezone

DISCLAIMER = ("This report is generated automatically from public API data "
              "for research and entertainment purposes only. It is **not "
              "financial advice**. A backtest of past prices does not "
              "predict anything; verify every figure against the cited "
              "source before drawing conclusions.")

ATTRIBUTION = "Data attribution: CoinGecko API (https://www.coingecko.com/en/api)"


def _now() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")


def _usd(v, dp=2) -> str:
    if v is None:
        return "unavailable"
    f = float(v)
    if f != 0 and abs(f) < 0.01:
        return "$" + f"{f:.6f}".rstrip("0")
    return f"${f:,.{dp}f}"


def _pct(v) -> str:
    return "unavailable" if v is None else f"{float(v):+.2f}%"


def _coins(v) -> str:
    if v is None:
        return "unavailable"
    f = float(v)
    if f >= 1000:
        return f"{f:,.2f}"
    return f"{f:,.6f}".rstrip("0").rstrip(".")


def _freq_word(res) -> str:
    return "week" if res["frequency"] == "weekly" else "month"


def _verdict(res) -> str:
    diff = abs(res["current_value"] - res["lump"]["value"])
    if res["winner"] == "tie":
        return ("Dead heat: DCA and lump sum finish at the same value on "
                "this window.")
    who = "DCA" if res["winner"] == "dca" else "Lump sum"
    return (f"On this window, {who.lower()} finished ahead by "
            f"{_usd(diff)}. That is a statement about these dates and "
            f"these prices — not a rule. DCA never had to pick the day; "
            f"its average cost was {_usd(res['avg_cost'])} versus the "
            f"day-one price of {_usd(res['buys'][0]['price'])}.")


# ----------------------------------------------------------------------
# Markdown
# ----------------------------------------------------------------------

def render_markdown(res: dict) -> str:
    uw = res["underwater"]
    uw_txt = (f"{uw['days']} days ({uw['start']} to {uw['end']})"
              if uw["days"] else "never underwater")
    if uw["currently"]:
        uw_txt += " — and the position is underwater on the last day"
    lines = [
        f"# DCA Wrapped — {res['name']} ({res['symbol']})",
        "",
        f"**{_usd(res['amount'], 0)} a {_freq_word(res)} into "
        f"{res['symbol']} from {res['start']} to {res['end']} → "
        f"{_usd(res['current_value'])}, {_pct(res['return_pct'])}**",
        "",
        f"Generated {_now()} from CoinGecko data. {ATTRIBUTION}.",
        "",
        "## The numbers",
        "",
        f"- Total invested: {_usd(res['total_invested'])} "
        f"({res['n_buys']} buys of {_usd(res['amount'], 0)})",
        f"- {res['symbol']} accumulated: {_coins(res['coins'])} "
        f"(average cost {_usd(res['avg_cost'])})",
        f"- Current price: {_usd(res['current_price'])} "
        f"(source: {res['sources'].get('current_price', 'n/a')})",
        f"- Current value: {_usd(res['current_value'])}",
        f"- Return: {_pct(res['return_pct'])}",
        f"- Best buy: {_usd(res['best_buy']['price'])} on "
        f"{res['best_buy']['price_date']} · Worst buy: "
        f"{_usd(res['worst_buy']['price'])} on "
        f"{res['worst_buy']['price_date']}",
        f"- Longest underwater stretch: {uw_txt}",
        "",
        "## DCA vs lump sum",
        "",
        f"The same {_usd(res['total_invested'])}, invested all at once on "
        f"{res['buys'][0]['price_date']} at "
        f"{_usd(res['buys'][0]['price'])}:",
        "",
        f"- Lump-sum {res['symbol']}: {_coins(res['lump']['coins'])} → "
        f"{_usd(res['lump']['value'])} ({_pct(res['lump']['return_pct'])})",
        f"- DCA {res['symbol']}: {_coins(res['coins'])} → "
        f"{_usd(res['current_value'])} ({_pct(res['return_pct'])})",
        "",
        _verdict(res),
        "",
        "## Methodology",
        "",
        f"- Schedule: {_usd(res['amount'], 0)} every "
        f"{res['frequency'].rstrip('ly')} from {res['start']} to "
        f"{res['end']} ({res['n_scheduled']} scheduled buys, "
        f"{res['n_buys']} executed, {res['n_skipped']} skipped).",
        "- Each buy uses the actual CoinGecko daily price of its "
        "scheduled day — the last price point of that UTC day from "
        "`/coins/{id}/market_chart/range`. If a day has no price, the "
        "nearest available day within +/-3 days is used; beyond that the "
        "buy is skipped and counted in Data gaps. Prices are never "
        "interpolated.",
        "- Current value = accumulated coins x current price "
        "(`/simple/price`, falling back to the last history point).",
        "- Longest underwater stretch: consecutive days where the value "
        "of coins bought so far was below the cash invested so far, "
        "computed on the daily series.",
        "- Lump sum: the DCA total invested once at the first executed "
        "buy's price, valued at the same current price. No fees, taxes "
        "or slippage are modelled (real buys would have all three).",
        "",
        "## Data gaps",
        "",
    ]
    if res["gaps"]:
        lines += [f"- {g}" for g in res["gaps"]]
    else:
        lines.append("- None. Every scheduled buy found a price and every "
                     "endpoint answered.")
    lines += [
        "",
        "## Sources",
        "",
        f"- Price history: `GET /coins/{res['coin_id']}/market_chart/range"
        f"?vs_currency={res['vs']}`",
        f"- Current price: `GET /simple/price?ids={res['coin_id']}"
        f"&vs_currencies={res['vs']}`",
        f"- Identity: `GET /coins/{res['coin_id']}`",
        "",
        "---",
        "",
        DISCLAIMER,
        "",
    ]
    return "\n".join(lines)


# ----------------------------------------------------------------------
# HTML card
# ----------------------------------------------------------------------

def _downsample(seq: list, cap: int = 240) -> list:
    if len(seq) <= cap:
        return list(seq)
    step = len(seq) / cap
    out = [seq[int(i * step)] for i in range(cap)]
    if out[-1] is not seq[-1]:
        out.append(seq[-1])
    return out


def _svg_value_chart(vs: list, w: int = 880, h: int = 280) -> str:
    """Portfolio value (area) vs cumulative invested (line), same $ scale."""
    if not vs:
        return ""
    pts = _downsample(vs)
    top = max(max(p["value"], p["invested"]) for p in pts) * 1.05 or 1.0
    n = len(pts)
    X = lambda i: 8 + (w - 16) * (i / max(n - 1, 1))          # noqa: E731
    Y = lambda v: h - 24 - (h - 44) * (v / top)               # noqa: E731
    value_line = " ".join(f"{X(i):.1f},{Y(p['value']):.1f}"
                          for i, p in enumerate(pts))
    inv_line = " ".join(f"{X(i):.1f},{Y(p['invested']):.1f}"
                        for i, p in enumerate(pts))
    area = f"8,{h - 24} " + value_line + f" {w - 8:.1f},{h - 24}"
    return f"""<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Portfolio value versus amount invested">
<polygon points="{area}" fill="rgba(126,231,135,0.13)"/>
<polyline points="{inv_line}" fill="none" stroke="#8b949e" stroke-width="2" stroke-dasharray="5 4"/>
<polyline points="{value_line}" fill="none" stroke="#7ee787" stroke-width="2.5"/>
<text x="8" y="16" fill="#8b949e" font-size="12">{_usd(top / 1.05)}</text>
<text x="8" y="{h - 6}" fill="#8b949e" font-size="12">{pts[0]['date']}</text>
<text x="{w - 8}" y="{h - 6}" fill="#8b949e" font-size="12" text-anchor="end">{pts[-1]['date']}</text>
</svg>"""


def _svg_price_chart(series: list, buys: list, w: int = 880,
                     h: int = 150) -> str:
    """Price line with a dot on every executed buy."""
    if not series:
        return ""
    pts = _downsample(series)
    prices = [p for _, p in series]
    lo, hi = min(prices), max(prices)
    span = (hi - lo) or 1.0
    lo -= span * 0.05
    hi += span * 0.05
    d0, d1 = series[0][0], series[-1][0]
    total_days = max((d1 - d0).days, 1)
    X = lambda d: 8 + (w - 16) * ((d - d0).days / total_days)  # noqa: E731
    Y = lambda v: h - 18 - (h - 34) * ((v - lo) / (hi - lo))    # noqa: E731
    line = " ".join(f"{X(d):.1f},{Y(p):.1f}" for d, p in pts)
    dots = "".join(
        f'<circle cx="{X(b["price_date"]):.1f}" cy="{Y(b["price"]):.1f}" '
        f'r="2.4" fill="#f0b429"/>'
        for b in buys)
    return f"""<svg viewBox="0 0 {w} {h}" width="100%" role="img" aria-label="Price history with buy markers">
<polyline points="{line}" fill="none" stroke="#58a6ff" stroke-width="2"/>
{dots}
<text x="8" y="14" fill="#8b949e" font-size="12">high {_usd(hi)}</text>
<text x="8" y="{h - 4}" fill="#8b949e" font-size="12">low {_usd(lo)}</text>
</svg>"""


def render_card(res: dict) -> str:
    e = html.escape
    name, symbol = e(str(res["name"])), e(str(res["symbol"]))
    ret = res["return_pct"] or 0.0
    ret_cls = "pos" if ret >= 0 else "neg"
    lump = res["lump"]
    bar_max = max(res["current_value"], lump["value"], 1.0)
    dca_w = res["current_value"] / bar_max * 100
    lump_w = lump["value"] / bar_max * 100
    uw = res["underwater"]
    uw_txt = (f"{uw['days']} days" if uw["days"] else "never")
    tiles = [
        ("Total invested", _usd(res["total_invested"])),
        (f"{symbol} accumulated", _coins(res["coins"])),
        ("Average cost", _usd(res["avg_cost"])),
        ("Buys made", f"{res['n_buys']} of {res['n_scheduled']}"),
        ("Current price", _usd(res["current_price"])),
        ("Longest underwater", uw_txt),
        ("Best buy", f"{_usd(res['best_buy']['price'])} · "
                      f"{res['best_buy']['price_date']}"),
        ("Worst buy", f"{_usd(res['worst_buy']['price'])} · "
                       f"{res['worst_buy']['price_date']}"),
    ]
    tiles_html = "".join(
        f'<div class="tile"><div class="tile-label">{e(k)}</div>'
        f'<div class="tile-value">{e(v)}</div></div>' for k, v in tiles)
    gaps_html = "".join(f"<li>{e(g)}</li>" for g in res["gaps"]) or \
        "<li>None — every scheduled buy found a price and every endpoint answered.</li>"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>DCA Wrapped — {name} ({symbol})</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: #06080d; color: #e6edf3; font-family: -apple-system,
    "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
    padding: 28px 14px; }}
  .card {{ max-width: 940px; margin: 0 auto; background:
    linear-gradient(160deg, #131a2e 0%, #0b0f18 55%, #0a0d14 100%);
    border: 1px solid #26314d; border-radius: 20px; padding: 34px 36px;
    box-shadow: 0 18px 60px rgba(0,0,0,.55); }}
  .kicker {{ color: #f0b429; letter-spacing: .22em; font-size: 12px;
    text-transform: uppercase; font-weight: 700; }}
  .plan {{ color: #aab4c4; font-size: 17px; margin-top: 8px; }}
  .plan b {{ color: #e6edf3; }}
  .headline {{ display: flex; align-items: baseline; gap: 16px;
    flex-wrap: wrap; margin: 20px 0 4px; }}
  .big {{ font-size: 64px; font-weight: 800; line-height: 1; }}
  .pill {{ font-size: 22px; font-weight: 700; padding: 4px 14px;
    border-radius: 999px; }}
  .pos {{ color: #3fb950; background: rgba(63,185,80,.13); }}
  .neg {{ color: #f85149; background: rgba(248,81,73,.13); }}
  .sub {{ color: #8b949e; font-size: 15px; margin-bottom: 18px; }}
  .legend {{ color: #8b949e; font-size: 13px; margin: 4px 0 14px; }}
  .legend .sw {{ display: inline-block; width: 22px; height: 3px;
    vertical-align: middle; margin: 0 6px 0 14px; }}
  .tiles {{ display: grid; grid-template-columns: repeat(4, 1fr);
    gap: 12px; margin: 20px 0; }}
  .tile {{ background: rgba(255,255,255,.045); border: 1px solid #232c42;
    border-radius: 12px; padding: 13px 14px; }}
  .tile-label {{ color: #8b949e; font-size: 12px; text-transform:
    uppercase; letter-spacing: .08em; }}
  .tile-value {{ font-size: 19px; font-weight: 700; margin-top: 5px; }}
  h2 {{ font-size: 19px; margin: 26px 0 10px; }}
  .bar-row {{ display: grid; grid-template-columns: 110px 1fr 170px;
    align-items: center; gap: 12px; margin: 8px 0; font-size: 15px; }}
  .bar {{ background: rgba(255,255,255,.06); border-radius: 7px;
    height: 26px; overflow: hidden; }}
  .bar > div {{ height: 100%; border-radius: 7px; }}
  .bar-dca {{ background: linear-gradient(90deg, #2ea043, #7ee787); }}
  .bar-lump {{ background: linear-gradient(90deg, #1f6feb, #58a6ff); }}
  .verdict {{ color: #c9d4e3; font-size: 15px; line-height: 1.55;
    margin-top: 10px; }}
  footer {{ color: #77808e; font-size: 13px; line-height: 1.6;
    margin-top: 28px; border-top: 1px solid #1d2537; padding-top: 16px; }}
  footer ul {{ margin: 6px 0 6px 18px; }}
  @media (max-width: 700px) {{ .tiles {{ grid-template-columns:
    repeat(2, 1fr); }} .big {{ font-size: 44px; }} }}
</style>
</head>
<body>
<div class="card">
  <div class="kicker">DCA Wrapped</div>
  <div class="plan">What if you had put <b>{_usd(res['amount'], 0)} a
    {_freq_word(res)}</b> into <b>{name} ({symbol})</b> from
    <b>{res['start']}</b> to <b>{res['end']}</b> — and never thought
    about timing once?</div>
  <div class="headline">
    <div class="big">{_usd(res['current_value'])}</div>
    <div class="pill {ret_cls}">{_pct(res['return_pct'])}</div>
  </div>
  <div class="sub">from {_usd(res['total_invested'])} invested across
    {res['n_buys']} buys · {_coins(res['coins'])} {symbol} accumulated ·
    current price {_usd(res['current_price'])}</div>

  {_svg_value_chart(res['value_series'])}
  <div class="legend">Portfolio value<span class="sw" style="background:#7ee787"></span>
    Amount invested<span class="sw" style="background:#8b949e"></span></div>

  <div class="tiles">{tiles_html}</div>

  <h2>DCA vs lump sum</h2>
  <div class="bar-row"><div>DCA</div>
    <div class="bar"><div class="bar-dca" style="width:{dca_w:.1f}%"></div></div>
    <div>{_usd(res['current_value'])} ({_pct(res['return_pct'])})</div></div>
  <div class="bar-row"><div>Lump sum</div>
    <div class="bar"><div class="bar-lump" style="width:{lump_w:.1f}%"></div></div>
    <div>{_usd(lump['value'])} ({_pct(lump['return_pct'])})</div></div>
  <p class="verdict">{e(_verdict(res))}</p>

  <h2>The road: price &amp; every buy</h2>
  {_svg_price_chart(res['series'], res['buys'])}
  <div class="legend">Price<span class="sw" style="background:#58a6ff"></span>
    Each dot is one scheduled buy<span class="sw" style="background:#f0b429; border-radius:50%; width:8px; height:8px"></span></div>

  <footer>
    <b>Methodology.</b> Buys on a fixed {_usd(res['amount'], 0)}/
    {res['frequency'].rstrip('ly')} schedule use the actual CoinGecko
    daily price of the scheduled day (last price point of the UTC day,
    from /coins/{"{id}"}/market_chart/range); a missing day falls back to
    the nearest available day within ±3 days, otherwise the buy is
    skipped — prices are never interpolated. Current value uses
    /simple/price. Underwater = consecutive days where coins bought so
    far were worth less than cash invested so far. No fees, taxes or
    slippage modelled.
    <br><b>Data gaps.</b>
    <ul>{gaps_html}</ul>
    {e(ATTRIBUTION)} · Generated {_now()}.<br>
    {e(DISCLAIMER.replace('**', ''))}
  </footer>
</div>
</body>
</html>
"""
