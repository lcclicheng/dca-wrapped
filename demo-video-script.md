# Demo Video Script — DCA Wrapped (≤ 3 minutes)

Record screen + voiceover (or captions). Total target: **~2:00**.
Show the generated HTML cards full-screen — they are the product.
Numbers below are from the committed live runs of 8 Dec 2026; if you
re-run before recording, update them from the fresh cards.

## Scene 1 — The question everyone has asked (0:00–0:25)
- **Screen:** The SOL card (`examples/dca-solana-weekly-25.html`) full
  screen, slowly scrolling from the headline down to the chart.
- **VO:** "Everyone who has ever watched a crypto chart has asked this:
  what if I had just put twenty-five dollars a week into SOL, and never
  thought about timing once? Not a trading strategy. Just a habit. This
  is DCA Wrapped — Spotify Wrapped for dollar-cost averaging — and it
  answers with the real price on every single buy date."

## Scene 2 — The honest answer (0:25–1:00)
- **Screen:** Zoom the SOL card's headline and stat tiles: $1,349.51,
  −48.59%, 105 buys, average cost $116.40, best buy $56.57.
- **VO:** "And the answer is not a sales pitch. SOL fell hard over these
  two years, so the card says so: two thousand six hundred twenty-five
  dollars in, twenty-two and a half SOL accumulated, worth one thousand
  three hundred forty-nine today — down forty-eight point six percent.
  No cherry-picked window, no 'if you had bought the bottom'. Every buy
  is a dot on the real price chart, and the longest underwater stretch —
  three hundred twenty-six days — is printed on the card, not hidden."

## Scene 3 — The lump-sum twist (1:00–1:30)
- **Screen:** The DCA-vs-lump-sum bars on the SOL card; then cut to the
  BTC card (`examples/dca-bitcoin-monthly-100.html`) and its bars.
- **VO:** "But look at the comparison. The same money, all in on day
  one, would be worth six hundred fifty-eight dollars — down seventy-
  five percent. Steady buying finished six hundred ninety-two dollars
  ahead, because it kept buying the dip. Now the twist: run it on
  Bitcoin, a hundred a month for three years, and lump sum wins instead
  — four thousand fifty-five against two thousand four hundred forty-
  three. Same tool, opposite winners. The card states the winner
  plainly and adds: this is a statement about these dates and these
  prices — not a rule."

## Scene 4 — How it works, and what it refuses to do (1:30–1:55)
- **Screen:** Terminal: run
  `python -m dca_wrapped --coin ethereum --amount 50 --frequency weekly --months 12`
  and open the fresh card. Then scroll to the Methodology / Data gaps
  footer of either card.
- **VO:** "Under the hood it's one CoinGecko history call, one current-
  price call, and a schedule. Each buy uses the actual daily price of
  its day — never interpolated. If a day's price is missing, the buy is
  skipped and counted in the open, in a Data gaps section. No fees are
  modelled, and the card says that too. Any coin, any amount, weekly or
  monthly — the whole card is one self-contained HTML file, no external
  assets, ready to screenshot and share."

## Scene 5 — Close (1:55–2:10)
- **Screen:** Both cards side by side; then the README on GitHub.
- **VO:** "DCA Wrapped: your savings habit, replayed honestly. Down
  forty-eight percent can still beat down seventy-five — and sometimes
  the boring answer loses, and the card will tell you that too. Code,
  tests and both live cards are in the repo. It's a backtest, not
  financial advice — thanks for watching."

## Recording checklist
- [ ] Open the two committed cards from `examples/` — do not re-run
      live for scenes 1–3 (the narration matches those exact figures)
- [ ] Scene 4's fresh ETH run is fine with any numbers — no figures are
      quoted for it
- [ ] Browser zoom ~110–125% so tiles and bars read clearly on video
- [ ] Export ≤ 3:00, upload unlisted/public to YouTube or Loom; paste
      the link into README.md and submission-copy.md
