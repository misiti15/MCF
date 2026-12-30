# SETUP PULSE 2 (1230): results — priming rebuilt on the 2-year history

**Educational only — not financial advice.** Research only. Nothing was switched on: no config, setup, exit,
assignment or trading change, no orders, no PR, no Alpaca calls. Pre-registration `PREREG.md` (commit 74d6c6834e,
pushed before any scoring; sha256 in `PREREG.sha256`). **Configurations counted: 6** (all shown), scored once.
Owner approval for this one study (chat 2026-12-29), over the 12-28 research hold; rule 26 = study only.

## Verdict (plain words)
**FAIL on the pre-registered bar — but one clean lead came out of it.**
- **What could be rebuilt:** only the **Setup Generator (GEN) setups** — 165 of them (109 long, 56 short). Each is a
  list of 2-4 conditions, so "one condition short" can be counted exactly on every 5-minute bar. The hand-built
  families (CWT, L3, heat fades, ORB...) could not be rebuilt without a new engine, so they are not in this study.
- **The picked reading (PF-1000: short-vs-long setups primed or fired by 10:00)** called SPY's rest-of-day right on
  **51.8% of 195 score days** (always-long 52.8%, SPY-direction 49.2%), +2.6 bp/day (always-long +1.6, SPY-direction
  +1.3), day t 0.67, best-day share 32%. It clears 2 of 5 checks (bp above both baselines, best-day share) and misses
  3 (hit rate below always-long, t 0.67 < 1.5, pulse term after SPY-so-far t 0.78 < 1.5). **As a market gauge:
  not shown.** One-sided rule on the pick: +1,056R difference, t 0.40, one day = 65% — fail.
- **Why:** when the setups' market-context layers are counted, priming is partly a re-statement of "SPY is already
  down" (correlation with SPY-so-far −0.24 to −0.48). In the choose block the priming still said something beyond
  that (t 2.0-2.4 in the idea's direction on all three clocks), but it shrank on the score block (0.5-1.7). Direction
  right, size too small to trade as an SPY call.
- **The lead (seen data, not a pass — it was not the pick):** drop the market-context layers and count only the
  **stock-level** conditions (STOCK-1030). On days when short setups were priming more than usual by 10:30, the GEN
  **long book after 10:30 was weak in all three blocks**: −20R/day vs +139R/day (choose, 214 days), **−47 vs +80
  (score, 195 days; rule-minus-no-rule day t 2.83, best day 14%, still positive w/o top 2 days; t 2.03 after
  SPY-so-far)**, −35 vs +92 (live-era dates on history, 37 days). 59 long setups better off sitting out vs 38 worse
  off, in both choose and score. Shorts were not better on those days (short book about the same either way), so
  this is the owner's **one-sided** shape: "shorts priming → longs needn't play", not "→ short more".
- **Honest limits of the lead:** it is 1 of 6 variants × 2 targets; in the score block the plain "SPY is down so far"
  rule did about as well on the long book (t 2.60) though it was negative in the choose block (the priming version
  was positive in both); book R comes from the quick-screen engine on setups that were themselves chosen on this
  history (levels are optimistic; the DOWN-vs-UP *gap* is less exposed to that); no slots / latch / halt; GEN
  setups only.

## What this means for the owner's idea
The instinct holds up better than study 1 suggested once near-misses are visible: short-side priming does line up
with a poor day for *longs*. It does not predict SPY well enough to call the day, and it gives no reason to press
shorts. Suggested next step (owner decision, rule 26 — nothing is done without a yes): pre-register STOCK-1030 +
the one-sided rule as the single hypothesis and log it forward as a shadow reading on live sessions (no switch),
scored against the live long book of the GEN accounts.

## Every variant — SPY target (call × SPY return from T to 15:55)
Source: **2-year history** frames. LIVE-ERA* = the same history frames on 2026-10-13..12-03 (37 days) — consistency
check only, NOT Live, never blended. Best-day share "n/a" = total not positive; values above 1 = total near zero.

| Variant | Block | Days | DOWN share | Hit | Signed bp/day | Day t | Best-day share | Total bp w/o top 2 | Always-long hit | Always-long bp | SPYDIR-1030 hit | SPYDIR-1030 bp | MOM-T hit | MOM-T bp | Corr with SPY-so-far | Pulse t after SPY-so-far (negative = idea's direction) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PF-1000 | CHOOSE | 214 | 0.49 | 0.486 | 8.4 | 1.25 | 0.49 | 395 | 0.547 | 3.9 | 0.491 | 1.9 | 0.467 | -1.0 | -0.27 | -2.04 |
| PF-1000 | SCORE | 195 | 0.52 | 0.518 | 2.6 | 0.67 | 0.32 | 208 | 0.528 | 1.6 | 0.492 | 1.3 | 0.508 | 4.3 | -0.24 | -0.78 |
| PF-1000 | LIVE-ERA* | 37 | 0.46 | 0.351 | -17.3 | -1.0 | n/a | -1011 | 0.486 | -22.2 | 0.541 | 27.5 | 0.432 | -3.9 | -0.1 | -0.25 |
| PF-1030 | CHOOSE | 214 | 0.52 | 0.556 | 3.8 | 0.57 | 1.12 | -372 | 0.565 | 3.0 | 0.491 | 1.9 | 0.491 | 1.9 | -0.4 | -2.43 |
| PF-1030 | SCORE | 195 | 0.51 | 0.492 | 0.3 | 0.08 | 3.01 | -265 | 0.523 | 1.2 | 0.492 | 1.3 | 0.492 | 1.3 | -0.38 | -0.48 |
| PF-1030 | LIVE-ERA* | 37 | 0.43 | 0.622 | 2.7 | 0.18 | 1.78 | -235 | 0.514 | -9.2 | 0.541 | 27.5 | 0.541 | 27.5 | -0.35 | 0.44 |
| PF-1100 | CHOOSE | 214 | 0.52 | 0.519 | 4.6 | 0.71 | 1.04 | -272 | 0.565 | 4.9 | 0.491 | 1.9 | 0.533 | 0.2 | -0.48 | -2.18 |
| PF-1100 | SCORE | 195 | 0.52 | 0.508 | 3.9 | 1.14 | 0.23 | 400 | 0.492 | -0.6 | 0.492 | 1.3 | 0.477 | -3.5 | -0.34 | -1.72 |
| PF-1100 | LIVE-ERA* | 37 | 0.49 | 0.541 | 6.8 | 0.52 | 1.0 | -158 | 0.541 | -12.5 | 0.541 | 27.5 | 0.541 | 20.0 | -0.53 | 1.19 |
| NEAR-1030 | CHOOSE | 214 | 0.53 | 0.547 | 2.5 | 0.38 | 1.71 | -647 | 0.565 | 3.0 | 0.491 | 1.9 | 0.491 | 1.9 | -0.4 | -2.39 |
| NEAR-1030 | SCORE | 195 | 0.52 | 0.497 | 0.5 | 0.15 | 1.56 | -214 | 0.523 | 1.2 | 0.492 | 1.3 | 0.492 | 1.3 | -0.38 | -0.37 |
| NEAR-1030 | LIVE-ERA* | 37 | 0.43 | 0.622 | 2.1 | 0.14 | 2.28 | -257 | 0.514 | -9.2 | 0.541 | 27.5 | 0.541 | 27.5 | -0.37 | 0.47 |
| STOCK-1030 | CHOOSE | 214 | 0.48 | 0.491 | -0.0 | -0.0 | n/a | -1191 | 0.565 | 3.0 | 0.491 | 1.9 | 0.491 | 1.9 | 0.38 | 0.75 |
| STOCK-1030 | SCORE | 195 | 0.52 | 0.564 | 4.5 | 1.24 | 0.23 | 509 | 0.523 | 1.2 | 0.492 | 1.3 | 0.492 | 1.3 | 0.42 | -2.12 |
| STOCK-1030 | LIVE-ERA* | 37 | 0.35 | 0.432 | -20.1 | -1.38 | n/a | -1063 | 0.514 | -9.2 | 0.541 | 27.5 | 0.541 | 27.5 | 0.3 | 0.11 |
| GY-1030 | CHOOSE | 214 | 0.51 | 0.547 | 1.9 | 0.29 | 2.21 | -766 | 0.565 | 3.0 | 0.491 | 1.9 | 0.491 | 1.9 | -0.31 | -1.63 |
| GY-1030 | SCORE | 195 | 0.5 | 0.533 | 2.4 | 0.68 | 0.34 | 158 | 0.523 | 1.2 | 0.492 | 1.3 | 0.492 | 1.3 | -0.36 | -1.38 |
| GY-1030 | LIVE-ERA* | 37 | 0.46 | 0.541 | 3.0 | 0.2 | 2.57 | -332 | 0.514 | -9.2 | 0.541 | 27.5 | 0.541 | 27.5 | -0.34 | 0.4 |

## Every variant — one-sided rule (longs sit out on DOWN calls; shorts untouched)
Engine: **generator quick-screen engine** (entry at 5-minute bar close, lab exits, flat 15:55, production costs of
RESEARCH_RULES rule 1 — not the LR8 live cost model, which this engine does not carry; no slots / latch / halt).
"Rule minus no-rule" is a with/without difference inside this engine — never "R saved".

| Variant | Block | Long book R/day on DOWN calls | on UP calls | DOWN-call t after SPY-so-far | Rule minus no-rule, R | Day t | Best-day share | w/o top 2 | Same with MOM-T calls, R | MOM-T day t | Short book R/day DOWN | UP | Long setups better off | worse off |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PF-1000 | CHOOSE | -1.6 | 126.8 | -0.81 | 170 | 0.08 | 4.97 | -1201 | -1588 | -0.53 | 27.1 | 18.7 | 63 | 46 |
| PF-1000 | SCORE | -10.4 | 45.7 | -0.43 | 1056 | 0.4 | 0.65 | 30 | 3452 | 2.14 | 5.1 | 11.1 | 58 | 50 |
| PF-1000 | LIVE-ERA* | 164.9 | -37.4 | 1.23 | -2803 | -0.75 | n/a | -3109 | -379 | -0.29 | 1.8 | 6.9 | 52 | 47 |
| PF-1030 | CHOOSE | 15.1 | 113.7 | -0.99 | -1671 | -0.84 | n/a | -2544 | -1433 | -0.52 | 1.3 | 38.8 | 41 | 55 |
| PF-1030 | SCORE | -6.2 | 35.1 | -0.79 | 618 | 0.23 | 1.11 | -424 | 2758 | 2.6 | 3.2 | 11.5 | 49 | 47 |
| PF-1030 | LIVE-ERA* | 148.1 | -29.7 | 1.07 | -2370 | -0.73 | n/a | -2690 | 1704 | 2.66 | 15.6 | 12.4 | 47 | 43 |
| PF-1100 | CHOOSE | -11.9 | 120.5 | -2.33 | 1338 | 0.96 | 0.45 | 244 | -13449 | -1.09 | 7.2 | 21.3 | 55 | 25 |
| PF-1100 | SCORE | -5.6 | 21.6 | -1.18 | 562 | 0.25 | 1.09 | -386 | -5052 | -1.18 | 10.2 | -0.9 | 42 | 38 |
| PF-1100 | LIVE-ERA* | 64.1 | -23.1 | 0.99 | -1154 | -0.48 | n/a | -1761 | 1273 | 2.28 | 55.3 | 0.1 | 44 | 34 |
| NEAR-1030 | CHOOSE | 14.1 | 116.8 | -1.03 | -1592 | -0.8 | n/a | -2465 | -1433 | -0.52 | 0.4 | 40.6 | 41 | 55 |
| NEAR-1030 | SCORE | -7.5 | 37.0 | -0.85 | 761 | 0.28 | 0.9 | -281 | 2758 | 2.6 | 3.4 | 11.4 | 50 | 46 |
| NEAR-1030 | LIVE-ERA* | 151.0 | -31.9 | 1.12 | -2416 | -0.75 | n/a | -2736 | 1704 | 2.66 | 16.6 | 11.6 | 46 | 45 |
| STOCK-1030 | CHOOSE | -19.9 | 139.1 | -0.95 | 2052 | 1.22 | 0.25 | 1091 | -1433 | -0.52 | 15.4 | 23.0 | 59 | 38 |
| STOCK-1030 | SCORE | -46.5 | 80.2 | -2.03 | 4742 | 2.83 | 0.14 | 3398 | 2758 | 2.6 | 8.6 | 5.8 | 59 | 38 |
| STOCK-1030 | LIVE-ERA* | -34.5 | 91.5 | -1.02 | 448 | 1.11 | 0.42 | 93 | 1704 | 2.66 | -11.4 | 27.4 | 49 | 41 |
| GY-1030 | CHOOSE | 5.2 | 123.2 | -1.09 | -575 | -0.28 | n/a | -1613 | -1433 | -0.52 | 4.7 | 34.8 | 48 | 49 |
| GY-1030 | SCORE | -7.3 | 35.3 | -0.77 | 712 | 0.26 | 0.96 | -476 | 2758 | 2.6 | 11.5 | 3.0 | 44 | 52 |
| GY-1030 | LIVE-ERA* | 102.7 | 0.0 | 0.75 | -1746 | -0.53 | n/a | -2430 | 1704 | 2.66 | 27.8 | 1.8 | 51 | 39 |

## Confound ("already falling")
- With context layers (PF / NEAR / GY) the reading correlates −0.24..−0.48 with SPY 09:50→T: partly the same thing.
  After partialling SPY-so-far the pulse term is t 2.0-2.4 (choose) → 0.5-1.7 (score) in the idea's direction.
- Stock-only (STOCK-1030) correlates **+0.38..+0.42** with SPY-so-far: short setups prime when names are stretched
  *up*, so it is not "already falling" at all. For SPY it flips sign between blocks (choose wrong way t 0.75, score
  right way t 2.12) — not a gauge. For the long book it holds after SPY-so-far (t 0.95 choose, 2.03 score, 1.02
  live-era dates, same sign).

## Per-setup effect (remedies rule)
Pick PF-1000, score block: 58 long setups better off sitting out on DOWN calls, 50 worse off (`per_setup_pick.csv`).
Lead STOCK-1030: 59 better / 38 worse (choose), 59 / 38 (score), 49 / 41 (live-era dates). No passer, so no remedy.

## Notes
- Blocks: CHOOSE 2024-10-01..2025-12-31 (214 call days after the 20-session warm-up), SCORE 2026-01-01..2026-10-12
  (195). Locked block 2024-11-01..2025-02-28 never read. Rule changes in the live era do not apply (no Live data).
- Graveyard-only reading (GY-1030, the 65 GEN members): 53.3% on score, +2.4 bp, t 0.68 — study 1's 70% did not
  carry over. Plain SPY direction 09:50→10:30: 49.2% on both blocks (65% in study 1's 20 days was noise); 54% / t 1.93
  on the 37 live-era dates.
- Deviations from PREREG: none in definitions. Check 5 is read in the idea's direction (more short priming → lower
  SPY), which is a negative coefficient in the tables.
- Files: `results.json`, `variants.csv`, `days_pick.csv`, `per_setup_pick.csv`, `sp2_extract.py`, `sp2_score.py`.

Educational only — not financial advice.
