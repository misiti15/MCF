Educational only — not financial advice

# PREREG — B14: which stock-level behaviour pays when the market is quiet? (Explorer-B, 2026-12-26)

Written before any score of this study was computed. Two critics (statistics; data and prior work) attacked the draft (431c12f6); their fixes are in this version.

**Question.** About 47% of sessions end flat from 09:50 (SPY within ±0.3% at the close). Can that be known at entry, and does any stock-level behaviour move price by more than its cost on such a tape?

**Prior work: mostly negative, so a pass is unlikely.**
- ex30 (2026-11-03) built XS3, XS4, PR2, PR4, TM1, TM2, MC3 for quiet tapes: none passed; most lost 0.05 to 0.19R after costs on 2025-26. Event A is close to TM2 (−0.094 / −0.121R); CWT13 and outsider s15 are the VWAP versions, also failed.
- swarm1010/w2_neutral (324 configs, hedged, 2024-10 on): fading a stock's residual lost −0.101R, following it −0.116R. **C is therefore expected to fail.**
- PR1 / MH4 peer laggards lost after costs, but MH4 beat a random entry by about 0.06R. **B has the best case.**

**New here:** Part 1 (can a flat rest of day be known, and do stocks shrink with SPY?); these events on 2021-04 to 2024-09; quiet against loud before costs with the smallest visible effect printed first.

**Rule 26.** Failed breaks are in the topic line but belong to the CWT14 family (new variants need the owner's yes; 96 configs all lost). **Not scored.** No day-type switch or gate on a live setup is tested or proposed; a quiet tape is only part of a NEW setup's entry.

## Data
Alpaca SIP 5-minute bars, split-adjusted, 1,226 lab symbols + SPY. The locked block 2024-11-01..2025-02-28 is never requested. Source label: **5-minute event study** (returns, not a simulator).
Periods: **FIT** 2021-04-01..2022-12-30, **CHECK** 2023-01-03..2024-09-30, **RECENT** from the 61st usable session after 2025-03-01 to 2026-12-23. The two bar ranges are processed apart, so no window ever crosses the locked gap.
Half days and 2026-12-02/03/15/16 are removed from scoring and from look-back windows. A look-back needs at least 50 valid sessions of 60.
Universe on a day: ordinary shares (B13 classes.csv kind STOCK), prior-day RAW price ≥ $5 (split factor per day; missing factor = dropped), 20-day dollar volume ≥ $50M, daily ATR20 1.5-12% of price (all prior-day data), real 09:30 and 09:50 bars, overnight jump ≤ 40%. Shorts: easy-to-borrow only (2026-10-05 snapshot).
**Tilt:** the symbol list is today's, so names that died are missing and later winners are over-represented. That flatters longs in 2021-2024; long and short are always shown apart, and a pass resting on longs alone is capped at PROMISING.

## Quiet tape (known at the decision)
Decision slots c = 10:30, 11:00, ..., 14:30 (9). Using SPY bars from 09:50 that closed by c: move = |return|, range = (high − low)/09:50 price. **Quiet = both at or below their own median at that same c over the previous 60 sessions.** Loud = both above. The rest is "mixed".

## Part 1 — can a flat tape be known?
For each c: rest-of-day SPY move (c+5 → 15:55) and stock-level residual moves, quiet vs loud.
- **1a (primary):** P(|SPY c+5→15:55| ≤ 0.3%) on quiet minus not-quiet slots, taken inside each c, the 9 differences averaged equally, blocks of 10 sessions redrawn. "Yes, usefully" only if the 95% lower bound is ≥ +10 points on FIT+CHECK and the difference is > 0 in RECENT; otherwise "only weakly" (lower bound > 0) or "no".
- 1b: logistic model fitted on FIT with 6 inputs (move, range, 09:30-09:50 range, prior-day range, 5/20-day range ratio, c); AUC on CHECK and RECENT against quiet alone.
- 1c: how much the average stock's 60-minute residual move (absolute) shrinks on quiet tapes against SPY's. If stocks shrink as much as SPY, cost weighs more on such days, whatever the direction.

## Part 2 — three events, one direction each, fixed in advance
Residual = stock return − beta × SPY return; beta from 5-minute returns over the prior 60 sessions, clipped 0.2-2.5. z = residual / its root mean square for the same clock window over the prior 60 sessions, all recomputed with today's beta. RVOL = volume 09:30→c / its same-clock 20-session average.
| | Event at c (first c per stock, event, side and day over all 9 slots; it then takes that slot's quiet / mixed / loud label) | Trade | Mechanism, and what would falsify it |
|---|---|---|---|
| **A Range fade** | 09:50→c stock range ≥ 0.5 daily ATR; last close in its outer 10%; RVOL < 1.5 | against the stretch | no index news and no volume means nobody follows, so liquidity suppliers pull it back. False if no reversal on quiet tapes, or no stronger than on loud ones |
| **B Peer catch-up** | the 10 closest peers' mean residual over the last 60 minutes has \|z\| ≥ 1.5 (z of that mean); the stock's own residual z between −0.5 and +0.5 | with the peers | group news reaches slower names late; on a quiet tape the group move is not index noise |
| **C Own-news carry** | stock residual 09:50→c \|z\| ≥ 2.5 and RVOL ≥ 2 | with the move | with nothing else to trade, attention and large orders stay on the few names that move |

Peers: residual 30-minute return correlation over the prior 60 sessions, refreshed on the first session of each month, prior data only.
Entry = open of the bar starting at c+5 (never the print that made the signal). Exit = 60 minutes later (open), second look 15:55. **Hedged move** = side × (stock return − beta × SPY return), in bp.
**Primary score:** mean of day averages (days with ≥ 3 scored quiet events of that type), quiet label, 60 minutes, FIT+CHECK. Three tests, two-sided day t, Holm at 5%.
**Drift gate:** the hedged move minus the same-slot, same-side mean hedged move of all eligible stocks must be > 0 with day t ≥ 1.5. If only this fails, the wording is "market drift, not the event".
**Secondary:** quiet minus loud inside the same c, weighted by quiet counts per c, days redrawn together (3 tests, own Holm); trade-weighted average; RECENT; long and short apart; 15:55 exit; days that turned out flat (**hindsight, never evidence**).
Cost per event = 2 × (1 raw cent + 1 bp) + 1.4 bp on the stock, ×3 when |gap| ≥ 20% (B13 tier), plus 2.2 bp × beta when hedged. Event counts, days dropped and the smallest effect visible at 80% power (3.25 × SE, spread taken from non-event stock-slots) are printed **before** any event mean.

**Verdict, first line that fits.** SIZE-PASS: positive, Holm p < 0.05, drift gate met, trade-weighted > 0, net of cost > 0 in FIT+CHECK and in RECENT, > 0 without the best day in both. PROMISING: positive, Holm p < 0.05, drift gate met, trade-weighted > 0 and RECENT > 0, and 95% upper bound ≥ cost.
REAL BUT TOO SMALL: the same, upper bound < cost. UNDERPOWERED: upper bound ≥ cost + 5 bp. Else FAIL. Tag: QUIET-SPECIFIC only if quiet minus loud is > 0 with Holm p < 0.05, else "not shown to be specific to quiet tapes".

## Part 3 — setups (always run, so a trade is judged as a trade)
3 events × 4 exits (stop 0.25 or 0.5 daily ATR; time exit at 60 minutes, or 1R target with flat at 15:55) = **12 configs**, unhedged, quiet label, entry = the same bar open as Part 2 (c+5), stop first, gaps through, LR8-strict costs.
Code = B13 build.py `path` (label E4, reused, not a new simulator) with a mirrored long side and an end-bar argument; the short side must reproduce the original on random paths before use.
**Order:** counts and power → Part 3 on FIT only → best exit per event by FIT avg R pushed → CHECK and RECENT opened for Parts 2 and 3 together, once.
**PASS:** CHECK and RECENT both avg R > 0, pooled day t ≥ 2.24 (3 finalists), > 0 without the best day, best-day share < 50%, beats a same-minute, same-side average stock with the same exit. **PROMISING:** both > 0, pooled day t ≥ 1.5, > 0 without the best day. Else FAIL.
Parts 2 and 3 are two separate 5% families, so about a 10% chance of one false pass overall.

## Part 4 — Live (description only)
Live lots 2026-10-06..12-23, no Graveyard, LR8 R, one lot per signal across accounts. Split by the same quiet / mixed / loud label at entry, by side and family. No gate may be read from it.

## Counting
3 (part 1) + 6 (part 2) + 12 (part 3) = 21 planned. Anything else is post hoc, counted and marked. Three skeptics (rebuild from raw bars; statistics; meaning) attack before a verdict is written.
