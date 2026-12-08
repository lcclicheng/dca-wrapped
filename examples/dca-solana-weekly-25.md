# DCA Wrapped — Solana (SOL)

**$25 a week into SOL from 2024-12-08 to 2026-12-08 → $1,349.51, -48.59%**

Generated 2026-12-08 13:29 UTC from CoinGecko data. Data attribution: CoinGecko API (https://www.coingecko.com/en/api).

## The numbers

- Total invested: $2,625.00 (105 buys of $25)
- SOL accumulated: 22.55196 (average cost $116.40)
- Current price: $59.84 (source: GET /simple/price)
- Current value: $1,349.51
- Return: -48.59%
- Best buy: $56.57 on 2026-12-06 · Worst buy: $262.09 on 2025-01-19
- Longest underwater stretch: 326 days (2025-11-04 to 2026-09-25) — and the position is underwater on the last day

## DCA vs lump sum

The same $2,625.00, invested all at once on 2024-12-08 at $238.74:

- Lump-sum SOL: 10.995381 → $657.96 (-74.93%)
- DCA SOL: 22.55196 → $1,349.51 (-48.59%)

On this window, dca finished ahead by $691.55. That is a statement about these dates and these prices — not a rule. DCA never had to pick the day; its average cost was $116.40 versus the day-one price of $238.74.

## Methodology

- Schedule: $25 every week from 2024-12-08 to 2026-12-08 (105 scheduled buys, 105 executed, 0 skipped).
- Each buy uses the actual CoinGecko daily price of its scheduled day — the last price point of that UTC day from `/coins/{id}/market_chart/range`. If a day has no price, the nearest available day within +/-3 days is used; beyond that the buy is skipped and counted in Data gaps. Prices are never interpolated.
- Current value = accumulated coins x current price (`/simple/price`, falling back to the last history point).
- Longest underwater stretch: consecutive days where the value of coins bought so far was below the cash invested so far, computed on the daily series.
- Lump sum: the DCA total invested once at the first executed buy's price, valued at the same current price. No fees, taxes or slippage are modelled (real buys would have all three).

## Data gaps

- None. Every scheduled buy found a price and every endpoint answered.

## Sources

- Price history: `GET /coins/solana/market_chart/range?vs_currency=usd`
- Current price: `GET /simple/price?ids=solana&vs_currencies=usd`
- Identity: `GET /coins/solana`

---

This report is generated automatically from public API data for research and entertainment purposes only. It is **not financial advice**. A backtest of past prices does not predict anything; verify every figure against the cited source before drawing conclusions.
