Educational only — not financial advice

# GW4 grossedge — gross edge vs cost, per setup (BDI green-week wave, 2027-01-02) — verdict: **FAIL** (one measurement PASS)

**Short answer.** Cost is a bigger part of the story than the week review's "−55R gross + 211R costs" says, because the
journal's "gross" already pays the quoted spread (paper fills copy the quote: entry fill vs decision mid = +5.9 bp, half
spread 5.8 bp, Testing D check). Counting the spread, A–H friction is about **0.10R per lot** (spread ≈ 0.070 ESTIMATE +
LR8 0.032) against a pre-friction edge of about **+0.061R** (ESTIMATE). But no setup has a clear pre-friction edge that
friction alone turns negative, no pre-trade bucket (price, spread, stop width, cost filter value) holds the loss in both
halves, and dropping the "drag" setups chosen on the first half would have **cost** the second half +72.5R (SIMULATED).
Setup records flip sign between halves (rank correlation −0.45), so a 30-lot record cannot pick what to drop.

Source: **Live**, journal run 1, Testing A–H (8 accounts; the Setup Generator account is left out to match the review,
AMENDMENTS A1), 2026-12-02..12-31, 21 sessions, 6,670 lots; R after LR8 (`cost_r_lr8`). Parity: gross −55.2R, LR8 cost
210.9R, net −266.1R — same as research/week_review_1231/REVIEW.md. Rule changes inside the window: 12-02 ARENA (1R =
0.125%, one rulebook, seat moves), 12-03 halt scale; GEN seats added 12-20..12-29. Locked block not read.
Configurations: 27 pre-registered (PREREG.md) + 3 post hoc (AMENDMENTS A2) = 30, all reported.

## 1. Classes (pre-registered; 60 setups with ≥ 30 lots, 5,292 lots)
| Class | Setups | Lots | Gross R | LR8 cost R | Net R |
|---|---|---|---|---|---|
| C1 cost-flipped (gross > 0, net ≤ 0) | 6 | 548 | +12.4 | 19.3 | −6.9 |
| C2 gross-negative (drag) | 36 | 3,344 | −301.3 | 96.6 | −397.9 |
| C3 net-positive | 18 | 1,400 | +282.3 | 47.1 | +235.2 |

- **C1: none is a real edge eaten by cost.** All 6 have gross avg R w/o best day < 0 (−0.015 to −0.554) and gross
  edges of +0.003 to +0.034R. Per-setup columns (gross / net avg, w/o best day, best-day share, day t, w/o top 2 days,
  cost > 0.10R share): per_setup.csv. LR8 cost per lot is 0.008-0.060R in every setup; only 2.4% of lots pay > 0.10R.
- **Post hoc, counting the spread (P2, per_setup_midgross.csv):** 38 of 60 setups are positive before spread + LR8, 17 also
  w/o their best day, and 3 of those end net ≤ 0: GEN-261029-06 (mid gross +0.066, w/o best day +0.008, day t 0.07 —
  nothing), RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (+0.059 / +0.002 / day t 1.15 — nothing),
  GEN-261205-24-RangeExp…-short (+0.087 / +0.056 / day t 2.41, but 64 lots on 6 days — reps, not a verdict; its
  narrow-spread lots did worse than its wide ones, so no universe tweak suggests itself).

## 2. Where cost eats the edge (pooled A–H; friction_buckets.csv, buckets.csv)
| Stop width | Lots | Pre-friction R (est.) | Spread R (est.) | LR8 R | Net R |
|---|---|---|---|---|---|
| < 50 bp | 320 | +0.080 | 0.083 | 0.077 | −0.079 |
| 50–100 bp | 1,811 | **+0.124** | 0.094 | 0.046 | −0.016 |
| 100–200 bp | 2,506 | +0.038 | 0.076 | 0.028 | −0.067 |
| ≥ 200 bp | 2,033 | +0.032 | 0.038 | 0.016 | −0.022 |

- Friction per R is a stop-width story: tight stops pay 0.14-0.16R per lot. It is not a cheap-stock story: $100+ names pay
  the most spread (0.085R), < $10 names are only 91 lots. In the 13 sessions before ARENA (11-12..12-01, 9,910 lots) the
  same tight-stop bucket was −0.014R before friction, so the 50–100 bp edge is not stable.
- **No pre-registered fix candidate:** no price / spread / stop-width / cost-filter bucket of the C1 set has gross ≥ 0 and
  net < 0 in both halves (12-02..12-15, 12-16..12-31).
- **Post hoc spread lead, failed to replicate (P3):** in ARENA, lots with decision spread ≥ 10 bp were −0.105R/lot worse
  gross than < 10 bp (day t −3.36, 17/21 days, 42 of 63 setups worse; all of A–H's net loss sits in them: −302R vs +36R).
  Taking the spread out leaves −0.045 (day t −1.47). Before ARENA the gap is −0.036 (day t −1.05) and +0.012 before
  friction. So it is mostly the spread itself, and narrow-spread lots also lost before ARENA (−0.145R net). Any spread-cap
  change is PROT-19 (guard: blocked replay ≥ 20 sessions, spread charged) — not proposed.

## 3. Drag setups against the exit rules (ARENA-window record only; flagged, not decided)
| Setup | Account | Lots | Days | Net avg | w/o best day | Day t | w/o top 2 | Last 10 R | FOOTRACE-EXIT | RETIRE-R3 |
|---|---|---|---|---|---|---|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD | Testing F | 474 | 21 | −0.150 | −0.244 | −2.73 | −0.318 | −91.3 | meets | meets |
| CWT14-failbrk-orl-p10-long-WB5 | Testing D | 309 | 19 | −0.068 | −0.107 | −1.75 | −0.146 | +6.9 | meets | no |
| RW3-gapdn-rsi5pop-flowsell-short-FD | Testing H | 162 | 20 | −0.105 | −0.154 | −1.78 | −0.208 | −25.6 | meets | meets |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | Testing H | 159 | 21 | −0.047 | −0.108 | +0.05 | −0.158 | −15.3 | no | meets |

Best-day share is n/a for all four (totals negative). The other 32 drag setups have < 15 active days in the window (no
verdict: rule 24 / rule 26 early-kill guardrail). The Friday review judges on the whole record, not this window.

## 4. Green days without the drag setups (SIMULATED; never "the rule cost us R")
| | Green days | Net R |
|---|---|---|
| Hindsight, all 21 sessions, 36 C2 setups out | 5 → 12 of 21 | −266 → +132 |
| **Walk-forward: 28 setups gross ≤ 0 on 12-02..12-15 (≥ 15 lots) out in 12-16..12-31** | **1 → 3 of 11** | **−300 → −373** |

- The hindsight line is not usable: it picks losers after the fact.
- Walk-forward, the dropped set made **+72.5R** in the second half (767 lots; day t +1.23; +30.6R w/o its best day; up on
  4 of 11 days). 9 dropped setups would have helped (+41.3R), 8 would have hurt (−113.9R). The two extra green days are
  12-28 (−1.6 → +6.3) and 12-30 (−0.4 → +5.3): coin-flip days near zero.
- Gross sign does not persist: 35 setups with ≥ 15 lots in both halves, rank correlation −0.45; 45% of first-half
  gross-negative setups stayed negative, 4% of positive ones stayed positive. This matches the pipeline reviewer's
  split-half finding (REVIEW.md, −0.04 / +0.17).
- Pass bar (PREREG): removed-set second-half net < 0 with day t ≤ −2.0 → it was +72.5R at day t +1.23. **FAIL.**

## What this means (optimistic read, honest numbers)
- The book does carry a small edge before friction (≈ +0.06R per lot, ESTIMATE, ARENA window only; −0.08R before ARENA).
  The lever that would matter is friction per R (≈ 0.10R), which is set by stop width and quoted spread, not by which
  setups are seated. Ideas that lower friction per R without new filters from short samples: wider-stop / longer-hold
  variants through the Workbench (≤ 2 changes, WB2 / C3-WB hold applies), and seating new setups whose 2-year screen edge
  per R clears 0.10R friction at their own stop width. Latency / limit-entry work is a guardrail and is not proposed.
- Nothing here is a change to ship. No owner decision needed.

Files: PREREG.md, AMENDMENTS.md, load.py, analyze.py, posthoc_spread.py, posthoc2.py, posthoc3.py, per_setup.csv,
per_setup_midgross.csv, buckets.csv, c1_halves.csv, friction_buckets.csv, results.json.
