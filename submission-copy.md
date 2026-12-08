# Superteam Earn Submission Copy — Long Tail (Consumer Apps track)

Copy-paste into the submission form. Replace the bracketed placeholder.

## Project name
DCA Wrapped

## Team / contact
- Builder: Ernest Li
- X handle: [@rillvela](https://x.com/rillvela)
- GitHub repo: https://github.com/lcclicheng/dca-wrapped
- Live demo: the committed report cards in `examples/` (open the HTML files in any browser — they are fully self-contained) + demo video: https://www.youtube.com/watch?v=NJJ2NvedR_c

## One-line description
Spotify Wrapped for dollar-cost averaging: pick a coin, an amount and a weekly or monthly habit, and get a beautiful, shareable report card showing what steady buying would actually have done — real CoinGecko prices, the lump-sum comparison side by side, and the honest result even when it's a loss.

## Description
Everyone has asked the question: "What if I had just put $25 a week into SOL and stopped thinking about it?" DCA Wrapped answers it with real CoinGecko historical prices and produces a single-file HTML report card designed to be screenshotted and shared: a big headline number, a value-vs-invested chart drawn from the real daily series, stat tiles (total invested, coins accumulated, average cost, buys made, best and worst buy, longest underwater stretch), a price chart with a dot on every executed buy, and the DCA-vs-lump-sum comparison with the winner stated plainly — no hype in either direction. Live examples (Analyst key, 8 Dec 2026): $25/week into SOL for 24 months — 105 buys, $2,625 invested, 22.55196 SOL accumulated at a $116.40 average cost, worth $1,349.51 today (−48.59%); lump sum on day one would be worth $657.96 (−74.93%), so DCA finished ahead by $691.55 by buying the dip all the way down (best buy $56.57). The BTC example flips the verdict: $100/month for 36 months — $3,700 in, 0.051502 BTC, worth $2,442.91 (−33.98%), while lump sum finished ahead at $4,054.51 (+9.58%). Same tool, opposite winners, zero spin — both cards are committed in `examples/`. The methodology is printed on the card: each buy uses the actual daily price of its scheduled day (last price point of the UTC day from market_chart/range); a missing day falls back to the nearest available day within ±3 days, otherwise the buy is skipped and counted in a Data gaps section; prices are never interpolated, and no fees/taxes/slippage are modelled (stated on the card). The SOL headline figures were reproduced exactly by an independent recomputation from the cached raw API responses. The project includes 20 offline unit tests with mock API responses.

## How CoinGecko API is used
CoinGecko is the only data source. Daily price history for the full window comes from `GET /coins/{id}/market_chart/range?vs_currency=usd&from=…&to=…` (Analyst tier for multi-year daily history); the headline valuation uses `GET /simple/price?ids={id}&vs_currencies=usd`; the coin's name and symbol come from `GET /coins/{id}` with minimal fields. Raw responses are cached locally (git-ignored) so every card is reproducible from the same snapshot; the client supports both API bases via environment variables, retries with backoff, and attributes all data to CoinGecko in every report.

## How Solana is used
DCA Wrapped is chain-agnostic price math and does not invent onchain mechanics it doesn't have. What makes it a Solana-ecosystem consumer app: SOL is the first-class preset and the hero example, and the habit it celebrates — small, regular, boring buys of SOL instead of timing the market — is the Solana retail saver's habit; the coins offered as presets are the assets Solana-ecosystem savers hold in Solana wallets and trade on Solana markets. Prices come from CoinGecko's aggregated market data, and the card says exactly that.

## What was built during the hackathon
The entire project — client, schedule/statistics module, analysis orchestration, the designed HTML card renderer, CLI, tests, docs — was written from scratch during the Long Tail build window (from 1 Dec 2026) for the Consumer Apps track. It is a separate, new project from the Token Due-Diligence Agent (AI Agents track), the LP Position Planner (Trading track) and the Launchpad Survival Study (Analytics track) entered in the same hackathon (one project, one track, as the rules require); those are professional research tools, this is a consumer product for a different audience — only general engineering patterns (env-based key handling, source-cited reports, explicit data gaps) carry over.

## Anything else
Backtests only — every card carries a "not financial advice" note and states that a backtest of past prices predicts nothing. The HTML card is a single self-contained file (inline CSS + inline SVG, no external assets) so it renders offline and screenshots cleanly. MIT licensed.
