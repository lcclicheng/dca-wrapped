# DCA Wrapped — Bitcoin (BTC)

**$100 a month into BTC from 2023-12-08 to 2026-12-08 → $2,442.91, -33.98%**

Generated 2026-12-08 13:29 UTC from CoinGecko data. Data attribution: CoinGecko API (https://www.coingecko.com/en/api).

## The numbers

- Total invested: $3,700.00 (37 buys of $100)
- BTC accumulated: 0.051502 (average cost $71,841.29)
- Current price: $47,433.00 (source: GET /simple/price)
- Current value: $2,442.91
- Return: -33.98%
- Best buy: $43,285.62 on 2023-12-08 · Worst buy: $121,463.12 on 2025-10-08
- Longest underwater stretch: 80 days (2026-06-02 to 2026-08-20) — and the position is underwater on the last day

## DCA vs lump sum

The same $3,700.00, invested all at once on 2023-12-08 at $43,285.62:

- Lump-sum BTC: 0.085479 → $4,054.51 (+9.58%)
- DCA BTC: 0.051502 → $2,442.91 (-33.98%)

On this window, lump sum finished ahead by $1,611.60. That is a statement about these dates and these prices — not a rule. DCA never had to pick the day; its average cost was $71,841.29 versus the day-one price of $43,285.62.

## Methodology

- Schedule: $100 every month from 2023-12-08 to 2026-12-08 (37 scheduled buys, 37 executed, 0 skipped).
- Each buy uses the actual CoinGecko daily price of its scheduled day — the last price point of that UTC day from `/coins/{id}/market_chart/range`. If a day has no price, the nearest available day within +/-3 days is used; beyond that the buy is skipped and counted in Data gaps. Prices are never interpolated.
- Current value = accumulated coins x current price (`/simple/price`, falling back to the last history point).
- Longest underwater stretch: consecutive days where the value of coins bought so far was below the cash invested so far, computed on the daily series.
- Lump sum: the DCA total invested once at the first executed buy's price, valued at the same current price. No fees, taxes or slippage are modelled (real buys would have all three).

## Data gaps

- None. Every scheduled buy found a price and every endpoint answered.

## Sources

- Price history: `GET /coins/bitcoin/market_chart/range?vs_currency=usd`
- Current price: `GET /simple/price?ids=bitcoin&vs_currencies=usd`
- Identity: `GET /coins/bitcoin`

---

This report is generated automatically from public API data for research and entertainment purposes only. It is **not financial advice**. A backtest of past prices does not predict anything; verify every figure against the cited source before drawing conclusions.
