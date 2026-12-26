Educational only — not financial advice

# PREREG — B14: which stock-level behaviour pays when the market is quiet? (Explorer-B, 2026-12-26)

Written before any score of this study was computed. (DRAFT until the critics' section at the end is filled.)

**Question.** About 47% of sessions end flat from 09:50 (SPY within ±0.3% at the close). Can that be known at entry, and does any stock-level behaviour move price by more than its cost on such a tape?

**Prior work (why this is not a repeat).** ex30 (2026-11-03) built XS3, XS4, PR2, PR4, TM1, TM2 and MC3 for quiet tapes: all lost after costs on 2025-26, −0.05 to −0.19R. PR1 / MH4 peer laggards lost too. Those were scored as trades with stops, unhedged, on 2024-10 onward only,
with a "quiet" rule of SPY within ±0.20-0.25% of its open. Still unanswered: (1) whether a quiet tape can be recognised at all, (2) the size of the move before costs and with the market removed, (3) 2021-2024, which those setups never saw.
Expectation: these priors make a pass unlikely.

**Rule 26.** Failed breaks are in the topic line but belong to the CWT14 family (new variants need the owner's yes; 96 configs all lost). **Not scored.** No day-type switch or gate on a live setup is tested or proposed; a quiet tape is only part of a NEW setup's entry.

## Data
Alpaca SIP 5-minute bars, split-adjusted, 1,226 lab symbols + SPY. The locked block 2024-11-01..2025-02-28 is never requested. Source label: **5-minute event study** (returns, not a simulator).
Periods: **FIT** 2021-04-01..2022-12-30, **CHECK** 2023-01-03..2024-09-30, **RECENT** from the 61st session after 2025-03-01 to 2026-12-23. Half days, 2026-12-02/03/15/16 out.
Universe on a day: ordinary shares (B13 classes.csv kind STOCK), split-adjusted price ≥ $5, 20-day dollar volume ≥ $50M, daily ATR20 1.5-12% of price (all prior-day data). Shorts: easy-to-borrow only (2026-10-05 snapshot).

## Quiet tape (known at the decision)
Decision slots c = 10:30, 11:00, ..., 14:30 (9). Using SPY bars from 09:50 that closed by c: move = |return|, range = (high − low)/09:50 price. **Quiet = both at or below their own median at that same c over the previous 60 sessions.** Loud = both above. The rest is "mixed".

## Part 1 — can a flat tape be known?
For each c: rest-of-day SPY move (c+5 → 15:55) and stock-level residual moves, quiet vs loud.
- **1a (primary):** P(|SPY c+5→15:55| ≤ 0.3%) on quiet minus not-quiet slots, pooled over c, days redrawn.
- 1b: logistic model fitted on FIT with 6 inputs (move, range, 09:30-09:50 range, prior-day range, 5/20-day range ratio, c); AUC on CHECK and RECENT against quiet alone.
- 1c: how much the average stock's 60-minute residual move (absolute) shrinks on quiet tapes against SPY's. If stocks shrink as much as SPY, cost weighs more on such days, whatever the direction.

## Part 2 — three events, one direction each, fixed in advance
Residual = stock return − beta × SPY return; beta from 5-minute returns over the prior 60 sessions, clipped 0.2-2.5. z = residual / its root mean square for the same window over the prior 60 sessions. RVOL = volume 09:30→c / its same-clock 20-session average.
| | Event at c (first c per stock, event and day) | Trade | Mechanism, and what would falsify it |
|---|---|---|---|
| **A Range fade** | 09:50→c stock range ≥ 0.5 daily ATR; last close in its outer 10%; RVOL < 1.5 | against the stretch | no index news and no volume means nobody follows, so liquidity suppliers pull it back. False if no reversal on quiet tapes, or no stronger than on loud ones |
| **B Peer catch-up** | the 10 closest peers' mean residual over the last 60 minutes has \|z\| ≥ 1.5 (z of that mean); the stock's own residual z between −0.5 and +0.5 | with the peers | group news reaches slower names late; on a quiet tape the group move is not index noise |
| **C Own-news carry** | stock residual 09:50→c \|z\| ≥ 2.5 and RVOL ≥ 2 | with the move | with nothing else to trade, attention and large orders stay on the few names that move |

Peers: residual 30-minute return correlation over the prior 60 sessions, refreshed on the first session of each month, prior data only.
Entry = open of the bar starting at c+5 (never the print that made the signal). Exit = 60 minutes later (open), second look 15:55. **Hedged move** = side × (stock return − beta × SPY return), in bp.
**Primary score:** mean of day averages (each day with ≥ 3 events counts once), quiet slots, 60 minutes, FIT+CHECK. Three tests, two-sided day t, Holm at 5%.
**Secondary:** quiet minus loud for each event (3 tests, Holm on their own); trade-weighted average; RECENT; long and short apart; 15:55 exit; the same on days that turned out flat (**hindsight, never evidence**).
Cost per event = 2 × (1 cent + 1 bp) + 1.4 bp on the stock, plus 2.2 bp × beta when hedged. Also printed: event counts and the smallest effect visible at 80% power, **before** any mean is computed.

**Verdict per event.** SIZE-PASS: Holm p < 0.05, positive in FIT, CHECK and RECENT, still positive without the best day, and mean above cost. PROMISING: Holm p < 0.05 and positive in all three, but below cost. Otherwise FAIL, or UNDERPOWERED if the 95% range still includes cost + 5 bp.

## Part 3 — setups (always run, so a trade is judged as a trade)
3 events × 4 exits (stop 0.25 or 0.5 daily ATR; time exit at 60 minutes, or 1R target with flat at 15:55) = **12 configs**, unhedged, quiet slots, next-bar-open fills, stop first, gaps through, LR8-strict costs (B13 build.py `path`, label E4).
Per event the best exit on FIT is frozen and pushed; then CHECK and RECENT are scored once.
**PASS:** CHECK and RECENT both avg R > 0, pooled day t ≥ 2.24 (3 finalists), > 0 without the best day, best-day share < 50%, beats a same-minute same-side average stock. **PROMISING:** both > 0 but misses another line. Else FAIL.

## Part 4 — Live (description only)
Live lots 2026-10-06..12-23, no Graveyard, LR8 R, one lot per signal across accounts. Split by the same quiet / mixed / loud label at entry, by side and family. No gate may be read from it.

## Counting
3 (part 1) + 6 (part 2) + 12 (part 3) = 21 planned. Anything else is post hoc, counted and marked. Three skeptics (rebuild from raw bars; statistics; meaning) attack before a verdict is written.
