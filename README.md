# DCA Wrapped

**Spotify Wrapped, but for dollar-cost averaging.** Everyone has asked
the question: *"What if I had just put $25 a week into SOL and stopped
thinking about it?"* DCA Wrapped answers it with real CoinGecko
historical prices and hands back a beautiful, self-contained HTML
**report card** — the kind of thing you'd screenshot and send to a
friend. Every figure on the card comes from the actual price on each
scheduled buy date. Nothing is interpolated, estimated silently, or
hyped: if the honest answer is "you'd be down 48%, but lump sum would
have been down 75%", that is exactly what the card says.

Built for the **CoinGecko × Superteam "Long Tail" Hackathon — Consumer
Apps track** (December 2026). This is a new project built from scratch
during the hackathon window (from 1 Dec 2026), and a deliberately
different product from the builder's other entries in the same
hackathon: the Token Due-Diligence Agent (AI Agents track), the LP
Position Planner (Trading track) and the Launchpad Survival Study
(Analytics track) are professional research tools for analysts; this one
is a consumer toy for normal people with a savings habit.

**Demo video:** https://www.youtube.com/watch?v=NJJ2NvedR_c

## The two live examples (Analyst key, 8 Dec 2026)

### $25/week into SOL, 8 Dec 2024 → 8 Dec 2026 (`examples/dca-solana-weekly-25.html`)

SOL fell hard over this window — and the card does not flinch:

- 105 weekly buys, **$2,625 invested → 22.55196 SOL**, average cost $116.40
- Current price $59.84 → **current value $1,349.51 (−48.59%)**
- Lump sum (same $2,625 on day one at $238.74): 10.995 SOL → $657.96
  (−74.93%). **DCA finished ahead by $691.55** — because it kept buying
  the dip (best buy $56.57 on 2026-12-06; worst buy $262.09 on
  2025-01-19). Longest underwater stretch: 326 days.

### $100/month into BTC, 8 Dec 2023 → 8 Dec 2026 (`examples/dca-bitcoin-monthly-100.html`)

The opposite outcome — which is the point of showing both:

- 37 monthly buys, **$3,700 invested → 0.051502 BTC**, average cost
  $71,841.29
- Current price $47,433 → **current value $2,442.91 (−33.98%)**
- Lump sum (same $3,700 on day one at $43,285.62): 0.085479 BTC →
  $4,054.51 (+9.58%). **Lump sum finished ahead by $1,611.60** — BTC ran
  first (worst buy $121,463.12 in Oct 2025), so steady buying averaged
  *up* into the top before the fall.

An independent recomputation of the SOL example from the cached raw API
response (separate code path) reproduced the headline figures exactly:
105 buys, $2,625.00 invested, 22.55196 SOL, average cost $116.40, lump
sum 10.995381 SOL → $657.96. (The report values the position at
`/simple/price` $59.84; the last daily history point, $59.16, would give
$1,334.27 — the source used is printed on the card.)

## Quick start (judges: this is all you need)

```bash
git clone <this-repo-url>
cd dca-wrapped
python3 -m venv .venv && source .venv/bin/activate   # Python 3.11+
pip install -r requirements.txt
cp .env.example .env   # optional: fill in COINGECKO_API_KEY for the Pro/Analyst base
# Pro / Analyst keys: also set COINGECKO_API_BASE=https://pro-api.coingecko.com/api/v3

# The SOL example: $25 a week for the last 24 months
PYTHONPATH=src python -m dca_wrapped \
  --coin solana --amount 25 --frequency weekly --months 24 --out out
# -> out/dca-wrapped.md  and  out/dca-wrapped.html  (open the .html!)

# The BTC example: $100 a month for the last 36 months
PYTHONPATH=src python -m dca_wrapped \
  --coin bitcoin --amount 100 --frequency monthly --months 36 --out out-btc

# Any coin, any habit:
PYTHONPATH=src python -m dca_wrapped \
  --coin ethereum --amount 50 --frequency weekly \
  --start 2025-01-06 --end 2026-01-05 --out out-eth
```

### Options

| Flag | Meaning | Default |
|---|---|---|
| `--coin` | CoinGecko coin id — presets solana / bitcoin / ethereum; any id works | solana |
| `--amount` | USD per buy (required) | — |
| `--frequency` | `weekly` (every 7 days) or `monthly` (same day-of-month, clamped to short months) | weekly |
| `--start` | Start date YYYY-MM-DD | — |
| `--months` | Alternative to `--start`: look back N months from the end date | 24 |
| `--end` | End date YYYY-MM-DD | today |
| `--vs` | Quote currency | usd |
| `--out` | Output directory | `./out` |
| `--cache-dir` | Price-history cache directory (raw API responses, git-ignored) | `./cache` |
| `--refresh` | Ignore the cache and re-fetch | off |

Never commit a real key: `.env` is git-ignored and the repo contains
only `.env.example`.

## What the card shows

- **Headline** — current value and return % for your exact habit:
  amount, frequency, coin, dates.
- **Value-vs-invested chart** (inline SVG) — portfolio value against the
  cash put in, same dollar scale, so underwater stretches are visible at
  a glance.
- **Stat tiles** — total invested, coins accumulated, average cost,
  buys made (of scheduled), current price, longest underwater stretch,
  best buy, worst buy.
- **DCA vs lump sum** — the same total invested all on day one, side by
  side, with the winner stated plainly and without hype ("a statement
  about these dates and these prices — not a rule").
- **Price chart** (inline SVG) — the real price series with a dot on
  every executed buy.
- **Methodology + Data gaps footer** — how each figure was produced,
  and anything that went missing along the way.

The HTML is a **single file**: inline CSS, inline SVG, no fonts, no CDN,
no external assets at all — it renders offline and screenshots cleanly.

## Methodology (printed on every card)

- Each buy uses the actual CoinGecko daily price of its scheduled day —
  the last price point of that UTC day from
  `/coins/{id}/market_chart/range`. If a day has no price, the nearest
  available day within ±3 days is used and the buy is marked shifted; if
  no price exists within ±3 days, the buy is **skipped and counted in
  Data gaps**. Prices are never interpolated.
- Current value = accumulated coins × current price (`/simple/price`,
  falling back to the last history point; the source used is printed).
- Longest underwater stretch: consecutive days where the value of the
  coins bought so far was below the cash invested so far, computed on
  the daily series.
- Lump sum: the DCA total, invested once at the first executed buy's
  price, valued at the same current price.
- No fees, taxes or slippage are modelled — real buys would have all
  three, and the card says so.

## How CoinGecko API is used

CoinGecko is the only data source; there is no card without it:

| Purpose | Endpoint |
|---|---|
| Daily price history for the whole window | `GET /coins/{id}/market_chart/range?vs_currency=usd&from=…&to=…` |
| Current price for the headline valuation | `GET /simple/price?ids={id}&vs_currencies=usd` |
| Coin name / symbol for the card | `GET /coins/{id}` (minimal fields) |

Both bases are supported via `COINGECKO_API_BASE`
(`https://api.coingecko.com/api/v3` for Demo/free,
`https://pro-api.coingecko.com/api/v3` for Pro/Analyst), with the
matching key header (`x-cg-demo-api-key` / `x-cg-pro-api-key`),
retry/backoff on 429/5xx, raw responses cached locally (git-ignored) so
a card is reproducible from the same snapshot, and CoinGecko attribution
on every generated report, per the CoinGecko attribution guide.

## How Solana is used

DCA Wrapped is chain-agnostic price math — it does not invent onchain
mechanics it doesn't have. What makes it a Solana-ecosystem consumer
app: **SOL is the first-class preset and the hero example**, and the
coins people DCA into here (SOL, and the majors quoted against it) are
the assets Solana-ecosystem savers actually hold in Solana wallets and
trade on Solana markets. The habit the tool celebrates — small, regular,
boring buys of SOL instead of timing the market — is the Solana retail
saver's habit. Prices themselves come from CoinGecko's aggregated market
data, and the report says exactly that.

## Project structure

```
src/dca_wrapped/
  client.py   CoinGecko client (key handling, retries)
  mathx.py    pure math: buy schedules, accumulation, lump sum, underwater
  dca.py      gather -> analyse (each fact carries its source endpoint)
  report.py   Markdown summary + the designed self-contained HTML card
  cli.py      argument parsing, .env loading, file output
tests/        unit tests with mock responses (no network)
examples/     cards + summaries from real live runs (Analyst key, 8 Dec 2026)
cache/        raw API responses (git-ignored, reproducible snapshots)
```

## Tests

```bash
PYTHONPATH=src python -m unittest discover -s tests -v
# 20 tests, all offline (mock CoinGecko client), covering:
# weekly/monthly schedules incl. month-length clamping (Jan 31 -> Feb 29),
# accumulation and average cost, return %, lump-sum comparison,
# longest-underwater, missing-price skip + gap counting,
# nearest-day shifting, endpoint-failure degradation,
# HTML escaping of coin names, and card self-containment.
```

## Screenshots

The "screenshots" for this project are the product itself — open the
committed cards in `examples/` in any browser:

- `dca-solana-weekly-25.html` — headline $1,349.51 / −48.59%, value line
  visibly below the invested line for most of 2026, DCA bar longer than
  the lump-sum bar, 105 buy dots along the falling price line.
- `dca-bitcoin-monthly-100.html` — headline $2,442.91 / −33.98%, the
  lump-sum bar longer this time — the two cards side by side are the
  whole pitch: same tool, opposite winners, zero spin.

## Known limitations (stated honestly)

- Daily granularity: intraday timing is invisible by design — a "buy"
  is the day's last price point, not a tradable quote.
- No fees, taxes or slippage (printed on the card).
- The last history day is in progress; `/simple/price` and the last
  daily point can differ slightly, and the card names the source used.
- Very long windows depend on the API tier's history depth; whatever
  the API returns is what gets computed, and a short series shows up as
  a data gap, not a silent truncation.

## License

MIT — see `LICENSE`.

*DCA Wrapped produces backtests from public data. It is not financial advice.*
