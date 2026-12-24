Educational only — not financial advice

# B3 — can a "spread across days" filter find setups that hold up? (Explorer-B, 2026-12-23) — verdict: **FAIL**

**Short answer: no. Setups whose past profit was spread more evenly did no better in 2026 than the rest, and both lost about 0.10R per trade after costs.
The strict filter we planned could not be tested, because not one money-making setup passed it. Nothing here is ready for a seat.**

- **36,000 random generator setups, 15,460 active enough to judge, 925 profitable to the end of 2025.** Those 925 went from **+0.114R to −0.101R** per trade in 2026.
- **0 of the 925 passed the planned filter (F6).** That is partly the filter's fault: 216 days is short, and it would also reject about 95% of genuinely good setups.
- **A looser, relative version (added after the first scores) shows no lift:** −0.002R (p 0.95). It would have caught a real +0.10R edge in 1 setup out of 20, not a +0.05R one.
- **The ten best "spread" picks all lost in 2026,** −0.094R on average.
- **The bigger lesson is cost.** In 2026 the 15,460 rules made +0.002R before costs and paid 0.122R in costs. There was almost no entry edge for any filter to find.

![finalists](charts/finalists.png)

Source is the **2-year screen** unless labelled Live. R after LR8 costs. FIT = 216 usable sessions to 2025-12-31, VALID = 240 sessions in 2026.
"Excess" = R minus a same-minute, same-side trade in the average stock. "Effective days" = how many equal-sized days the trades amount to when they bunch.
PREREG.md was pushed (1cfeb550) before scoring; ADDENDUM.md (28d14a18) before the relative version. Two critics fixed the plan; three skeptics attacked the results, and their corrections are included.

## 1. The six planned filters
| filter (on FIT) | passed, of 925 | VALID avg R, half long / half short | result |
|---|---|---|---|
| F1 best-day share < 50% | 29 | −0.097 | FAIL (too few for the main lift test) |
| F2 best-day share < 20% | 1 | n/a | FAIL (not testable) |
| F3 profitable w/o top 2 days | 66 | −0.101 | FAIL (too few for the main lift test) |
| F4 average day profitable | 163 | −0.106 | FAIL (lift −0.001R, p 0.95; long side only) |
| F5 60+ effective days | 25 | −0.083 | FAIL (too few for the main lift test) |
| **F6 = F2 + F4 + F5 (primary)** | **0** | n/a | **FAIL as a tool: nothing to select** |

F1, F3 and F5 also miss the bar on level: their passers lost money.

## 2. Relative version (post hoc, top third in each group of like setups)
| filter | lift R (p) | lift excess (p) | excess lift vs setups with the same day t |
|---|---|---|---|
| R1 lowest best-day share | −0.003 (0.81) | +0.007 (0.10) | +0.002 |
| R2 most effective days | +0.002 (0.79) | −0.001 (0.92) | +0.003 |
| R3 best avg w/o top 2 days | −0.006 (0.66) | +0.004 (0.53) | −0.006 |
| R4 best average day | −0.002 (0.95) | +0.002 (0.75) | +0.005 |
| R5 most winning days | −0.010 (0.44) | −0.001 (0.91) | +0.002 |
| **R6 = R1 + R2 + R4 (primary)** | **−0.002 (0.95)** | **+0.001 (0.81)** | **+0.001** |

Smallest lift the test could see: 0.020-0.032R. Run backwards in time, R3 looked good (+0.023 excess, p 0.005), but forwards it showed nothing.

## 3. Ten finalists (post hoc; picked on FIT only)
| | n FIT / VALID | avg R FIT → VALID | VALID day t | VALID w/o best day | FIT best-day share |
|---|---|---|---|---|---|
| F01 short, QQQ down > 0.6%, small bounce, 09:50-10:30 | 275 / 604 | +0.306 → −0.032 | −0.36 | −0.053 | 24% |
| F02 long, QQQ down > 0.6%, new low, 14:00-15:00 | 5,151 / 4,489 | +0.021 → −0.132 | −1.82 | −0.159 | 142% |
| F03 long, dip in a strong stock, 10:30-12:00 | 481 / 510 | +0.122 → −0.004 | −0.05 | −0.046 | 18% |
| F04 long, turn up from a dip, 09:50-11:00 | 469 / 1,192 | +0.103 → −0.025 | −0.56 | −0.035 | 79% |
| F05 long, failed range break, 14:00-15:00 | 264 / 86 | +0.156 → −0.028 | −0.25 | −0.059 | 24% |
| F06 long | 877 / 1,327 | +0.003 → −0.167 | −2.91 | −0.183 | 1,161% |
| F07 short | 276 / 458 | +0.091 → −0.070 | −0.73 | −0.119 | 49% |
| F08 long | 477 / 504 | +0.053 → −0.145 | −2.34 | −0.162 | 34% |
| F09 long | 1,365 / 2,302 | +0.009 → −0.150 | −3.46 | −0.176 | 114% |
| F10 short | 800 / 921 | +0.362 → −0.186 | −2.96 | −0.210 | 87% |

- VALID best-day share does not exist for any of them, because every total is negative. Five of the ten were not really "spread" even on FIT. Up / flat / down days and since-October results are in results/finalists_scored.csv; full rules in finalists_definitions.csv.
- **0 of 10 pass,** but the pass bar needs a true edge of about +0.16R or more at these sample sizes. The average loss (95% range −0.143 to −0.042R) is the real evidence.
- **Against ten matched non-spread setups: UNDERPOWERED.** The gap is −0.011R; only about 0.10R could have been seen.
- F01 on easy-to-borrow common stocks was flat: n 565, +0.004R, day t 0.05, −0.013R w/o best day, best-day share 393%.

## 4. How to read "best-day share ≥ 50%"
- Among FIT winners the median share was 170%, and 97% were at 50% or more. It mostly restates a low day t (0.86 of the explained 0.89); the two are linked by arithmetic.
- **It is weak evidence either way at our sample sizes.** With 20-30 effective days, about half of truly good (+0.05R) setups in profit would show it, against 63-74% of worthless ones (simulation).
  It cannot clear or condemn a setup alone. **This is no reason to drop the owner's one-big-day check:** the concentration it flags is real.
- **One week carries the older period.** 2025-04-07 to 04-10 holds the best day of 55% of the FIT winners. Without 04-02 to 04-11, only 356 of the 925 stay profitable.
- **How long until we know?** At typical noise, +0.05R needs about 200 effective days to expect a day t of 2, and about 400 for a good (80%) chance. Tight ±0.5R exits need about 75-150.
- **The 200 pool picks** (GEN-POOL-1222, FIT days only): F1 4, F2 0, F3 13, F4 27, F5 5, F6 0.

## 5. What does carry over (post hoc split)
- Past rank did predict 2026 excess (best minus worst tenth +0.074), but **about 92% of that is lower cost relative to the stop.** Cost carries over almost perfectly (rank correlation 0.93), R before costs not at all (0.00).
- Any lasting entry signal is at most about 0.01R per trade and is not proven. A coarser check that matched on cost left +0.021, probably leftover cost inside the groups.
- **Cheap is not enough:** the best tenth made +0.003R before costs, paid 0.096R and lost 0.093R. This is not a case for changing the live cost filter.

## 6. Live link (descriptive; kept apart from the screen)
- 55 generator setups with 30+ Live lots on 8+ sessions (10-19..12-22, no Graveyard). Screen best-day share vs Live avg R: **+0.04 (range −0.35 to +0.40). We cannot tell.**
- Pooled Live −0.053R (6,912 lots, day t −1.50, −0.065R w/o best day); the screen's older period showed +0.048R for the same setups, but it helped pick them.
- FAC1218 and DECAY-1222 also found no link; they share most of the Live data, so they are not separate proof.
- Rule changes inside the window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA 12-02. The same setups averaged −0.188R up to 11-11 and about zero after.

## Counting and limits
- **Configs:** 6 planned filters + 6 relative + 8 ranking measures + 10 finalists = 30, plus 10 placebos. The 36,000 random setups are the test population.
- **Deviations:** the relative filters, finalists, cost split and simulation are post hoc. The wider interval that also redraws FIT days was run for F1-F6 only. R6 has 304 or 305 members depending on rounding; the same ten finalists come out.
- **Scope:** random indicator rules on the screen. It says nothing direct about MCF's hand-built setups.
- The finalist list was fixed before its own 2026 results by file time and hash, not by a commit. 2026 was already seen by earlier generator work.
- Excluded days (cut-short bar packs, half days, the weeks after the locked gap) are listed in PREREG.md. The locked block was never read. The easy-to-borrow list is one snapshot (2026-10-05).
- **Rule 26:** no book was chosen by smoothness. R5 is the closest thing to it, showed nothing, and must not be used that way.

Files: PREREG.md, ADDENDUM.md, PROPOSALS.md, code/ (score, filters, relative, t2 = why, carry, t4 = finalists, live_link, sk = skeptics; needs the generator panel, B3_PANEL), results/, charts/.
