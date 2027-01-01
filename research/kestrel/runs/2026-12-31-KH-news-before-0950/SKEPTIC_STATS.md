Educational only — not financial advice

# KH-10 News before 09:50 as a "who is in play" tag — STATISTICS SKEPTIC

Run 2026-12-31-20 KH, lane H, area KH-10. Written after the holdout was scored (commit `708b1eb6`); nothing here
re-scores or changes a verdict rule. **Every number: bar study on Live session bars with live-ingested news
stamps** (pre-live baseline refits: 2-year history bars to 2026-10-05, then Live session bars). HOLDOUT = 24
sessions 2026-11-16..2026-12-23, 28,436 name-sessions, 1,113 movers (`y`), 6,906 headline name-sessions. Not Live
trades, not a 2-year backtest, not a Session replay. No trade, no R, no cost line (nothing to apply LR8 to).
Own code, no import from the analysts' or the holdout script: `code/skeptic_stats_01_recompute.py`,
`code/skeptic_stats_02_baseline.py`; outputs in `skeptic_stats/`. Locked block and sessions after 2026-12-23 not
read. Alpaca 0, MarcoFlow 0.

**In plain words.**
1. All gated numbers reproduce to the last digit. The three FAIL verdicts stand.
2. Lane A is a firmer "no" than HOLDOUT.md says: no headline weight of any size adds recall on these sessions,
   not even one fitted on the holdout itself, and the tag does no better than a random tag of the same width.
3. Lane B has a small matched link left (about +0.5 point after the matcher's own bias). It fails every bar and
   sits only in names the price list already holds.
4. Two "strong" descriptive rows (results headlines +20.7, headline names inside the top 50 +13.3) shrink by more
   than half when controls must have the same price score. They are not leads at the t 3.2 level.
5. The baseline is not a straw man. Amendment 1 was legitimate.

**Extra configurations tried by this skeptic: 18** (all post-hoc, descriptive, none can be a finalist; list in
section 9). Run total becomes 81 + 18 = **99** before the other two skeptics. Shuffle controls are not counted.

## 1. Verdict per claim

| # | claim in HOLDOUT.md | verdict | my number |
|---|---|---|---|
| 1 | A1 = −0.74 points, day t −0.95, carry t −1.05, FAIL | **stands** | identical (239 vs 247 of 1,113; pooled −0.72) |
| 2 | A2 = −1.11, t −1.41 / −1.45, fail | **stands** | identical (235 vs 247; pooled −1.08) |
| 3 | B1 = +0.73, ratio 1.17, t 2.02 / 1.77, FAIL | **stands** | identical; pooled +0.84 (5.18% vs 4.34%) |
| 4 | "the matcher alone gives two thirds of B1" (PB1 +0.48) | **weakened** | PB1 is one noisy draw (se 0.41). Shuffle estimate of the matcher's bias: +0.19 (inside the matching cell) / +0.12 (inside the session). B1 net of that: **+0.54**, shuffle p 0.044 / 0.022 one-sided, uncorrected. Still under the +1.0 floor, the 1.20 ratio and the t bar |
| 5 | C1 = +0.24 (net −0.24), FAIL | **stands** | identical; inside the shuffle noise (p 0.43) |
| 6 | "only effects above the MDE, about +2.6 points, are ruled out"; "cannot tell a true +1.0 from zero" (lane A) | **corrected** | A true +1.0 is rejected at the uncorrected 5% level: t −2.22, p 0.018 (A2: p 0.006); one-sided 95% upper bound of A1 = **+0.60**. Not at the 4-test level (needs p 0.0125). The MDE figure (2.56) is right as a design number |
| 7 | "the weight c / b = 0.47 was fitted where the tag mostly meant results today" (season shift as the reason) | **weakened as an excuse** | No weight works: every fixed c / b from 0.1 to 1.5 is below zero, and the weight fitted IN-SAMPLE on the holdout (0.167) gives −0.72 |
| 8 | "A1 fails on sign: fewer movers, not more" | **stands, reworded** | True as a count, but a random tag of the same width at the same weight gives −1.13 (sd 0.49). −0.74 is what noise does (p 0.21). Read it as "no information for the list", not "headlines hurt" |
| 9 | DC3 results headline +20.71 (t 4.35 / 5.35) as a lead row | **weakened** | Controls have a lower price score (s9 −2.12 vs −1.99). With a 0.10 caliper on s9: **+7.51**, n 112, t 1.44 / 1.54. Not a t 3.2 row |
| 10 | DB4 headline names inside s9's top 50 +13.26 (t 4.48 / 4.46) | **weakened** | Same flaw. Caliper match: **+5.60**, n 393, t 1.83 / 1.77 |
| 11 | frozen s9 is a fair baseline (W4 guards DA1, DA2) | **stands** | Refits to 2026-10-16 are equal or worse; A1 is below zero on every baseline (section 5) |
| 12 | "M1 falsified on these 24 sessions; M0 stands" | **stands by the registered rule**, with the limit in row 4 | a small matched link in already-busy names is not excluded |
| 13 | no PASS / PROMISING wording anywhere | **stands** | no lane clears the 2.40 bar; lane B has no lead tier in PREREG |
| 14 | Amendment 1 made before any score, on counts only | **stands** | section 8 |

## 2. Gated cells rebuilt (HOLDOUT, 24 sessions)

| cell | n | mine | published | levels | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | + / − / 0 days | sign p | session bootstrap 95% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | 28,436 (1,113 movers) | −0.741 | −0.741 | 21.63 vs 22.37 | −0.72 | −1.06 | −1.38 | n/a (total < 0) | −0.95 | −1.05 | 7 / 12 / 5 | 0.92 | −2.25 .. +0.79 |
| A2 | 28,436 | −1.105 | −1.105 | 21.27 vs 22.37 | −1.08 | −1.51 | −1.79 | n/a | −1.41 | −1.45 | 5 / 14 / 5 | 0.99 | −2.58 .. +0.44 |
| B1 | 6,906 units | +0.730 | +0.730 | 5.10 vs 4.37 | +0.84 | +0.58 | +0.47 | 23% (2026-11-24) | 2.02 | 1.77 | 15 / 9 / 0 | 0.15 | +0.04 .. +1.42 |
| PB1 | 6,905 | +0.476 | +0.476 | 4.76 vs 4.29 | — | +0.26 | +0.11 | 47% (2026-12-04) | 1.16 | 1.44 | 12 / 11 / 1 | 0.50 | −0.29 .. +1.28 |
| B1 − PB1 | 6,906 | +0.254 | +0.254 | — | — | +0.05 | −0.15 | 80% (2026-11-23) | 0.44 | 0.40 | 14 / 10 / 0 | 0.27 | −0.88 .. +1.36 |
| C1 | 6,752 units | +0.240 | +0.240 | 4.44 vs 4.20 | +0.35 | +0.15 | +0.07 | 38% (2026-11-18) | 0.73 | 0.63 | 14 / 10 / 0 | 0.27 | −0.41 .. +0.85 |
| C1 − PB1 | 6,752 | −0.236 | −0.236 | — | — | −0.45 | −0.68 | n/a | −0.41 | −0.41 | 13 / 11 / 0 | 0.42 | −1.35 .. +0.83 |

- The one fitted number: my DEV refit gives b 1.0601, c 0.4967, c / b 0.46854 = the frozen value.
- Swap count: 359 names swapped in 24 sessions (15.0 a session); 29 hits in, 37 out; net −8 movers.
- Pooled against mean of day means: same sign and size in every cell (movers a session are near constant).
- B1's sign test is weak (15 of 24 up, p 0.15); its t of 2.02 leans on size, not on breadth.

## 3. Clustering, carry, one day, one week

| cell | lag-1 autocorrelation | leave-one-session-out range | leave-one-week-out range | first 12 / last 12 sessions |
|---|---|---|---|---|
| A1 | −0.06 | −1.06 .. −0.47 | −1.15 .. −0.03 | +0.34 / −1.83 |
| A2 | +0.02 | −1.51 .. −0.77 | −1.72 .. −0.25 | +0.33 / −2.54 |
| B1 | +0.20 | +0.58 .. +0.87 | +0.34 .. +1.13 | +0.79 / +0.67 |
| C1 | +0.13 | +0.15 .. +0.36 | −0.16 .. +0.58 | +0.15 / +0.33 |

- No session and no week flips a sign in A1, A2 or B1. Day t and carry t agree everywhere (no serial carry).
- A1 and A2 are mildly positive in the first 12 sessions and clearly negative in the last 12. No reading is taken
  from a half (12 sessions); it says the DEV-like weeks ended in early December, not that a lift exists.
- B1 loses half its size without one week (+0.34): the matched link is thin, not one-day carried (share 23%).

## 4. Shuffling the headline mark inside each session

| cell | observed | shuffle mean | shuffle sd | 5%..95% | p (observed or higher) | shuffles |
|---|---|---|---|---|---|---|
| A1, shuffle inside the session | −0.74 | **−1.13** | 0.49 | −1.94 .. −0.34 | 0.21 | 2,000 |
| A1, shuffle inside session x price-score band | −0.74 | −0.92 | 0.48 | −1.69 .. −0.12 | 0.35 | 2,000 |
| A2, inside the session | −1.11 | −1.08 | 0.50 | −1.89 .. −0.27 | 0.53 | 2,000 |
| A2, inside session x band | −1.11 | −1.57 | 0.53 | −2.44 .. −0.71 | 0.21 | 2,000 |
| B1, inside session x matching cell (re-matched) | +0.73 | **+0.19** | 0.33 | −0.37 .. +0.71 | 0.044 | 500 |
| B1, inside the session (re-matched) | +0.73 | +0.12 | 0.29 | −0.31 .. +0.58 | 0.022 | 500 |
| C1 against the B1 cell shuffle | +0.24 | +0.19 | 0.33 | — | 0.43 | 500 |

- **The zero line is the wrong yardstick for lane A.** Adding any tag with weight 0.47 to the score costs about
  one point of recall by itself. The real tag costs 0.74. It is inside the noise of a random tag.
- **The matcher is biased upward by about +0.2** even for a random mark (likely: units at the edge of a cell get
  controls from the crowded middle). PB1 (+0.48, t 1.16) measures the same thing with more noise. Subtracting
  PB1 session by session makes the net series noisier (sd 2.85 against 1.77) and gives it 27% power at the
  +1.0 floor. The registered gate is conservative here; it is kept, and B1 fails it either way.

## 5. Is frozen s9 a straw man? (descriptive; recall@50 on the HOLDOUT)

| baseline (same nine facts, plain logistic unless stated) | fit sessions | recall@50 | vs s9 (day t / carry t) | A1 form on it | w/o best | w/o top 2 | day t | carry t | + / − days |
|---|---|---|---|---|---|---|---|---|---|
| s9 frozen (to 2026-05-21) | 280 | 22.37 | — | −0.74 | −1.06 | −1.38 | −0.95 | −1.05 | 7 / 12 |
| refit 2025-04-07..2026-05-21 (reproduction; largest weight gap 4e-7) | 280 | 22.37 | 0.00 | −0.74 | −1.06 | −1.38 | −0.95 | −1.05 | 7 / 12 |
| refit 2025-04-07..2026-10-16 | 382 | 22.18 | −0.20 (−0.74 / −1.03) | −0.63 | −0.95 | −1.20 | −0.96 | −1.11 | 6 / 13 |
| refit 2026-06-01..2026-10-16 (recent only) | 97 | 22.68 | +0.30 (0.52 / 0.60) | −1.05 | −1.30 | −1.56 | −1.59 | −1.46 | 6 / 13 |
| refit to 2026-10-16 + DEV | 398 | 22.09 | −0.29 (−1.17 / −1.28) | −0.55 | −0.85 | −1.10 | −0.85 | −0.95 | 7 / 12 |
| refit DEV only (= DA1) | 16 | 22.26 | −0.11 | −1.00 | −1.35 | −1.69 | −1.20 | −1.30 | 7 / 10 |
| tree t9 (= DA2) | 280 | 23.25 | +0.88 (1.16 / 1.26) | −0.27 | −0.38 | −0.50 | −0.84 | −1.18 | 5 / 8 |

Best-day share is not defined on any A1 row (every total is below zero). n = 28,436 on every row.

- **Not a straw man.** Refitting on everything up to the day before the first live session gives the same or a
  slightly worse list. The tree is 0.9 point better (not significant) and the tag adds nothing to it either.
- s9's recall@50 by block: fit span 29.9%, June to 16 October 2026 (after the fit, 97 sessions) 22.5%, DEV
  32.4%, HOLDOUT 22.4%. The holdout level equals the honest out-of-sample level. DEV was the unusual block
  (results season), which is why DEV rows looked better than they were.
- A weaker baseline on the holdout makes it EASIER for a new fact to add recall. It still did not.

## 6. Would another headline weight have worked? (upper bounds, never results)

| weight c / b | A1 on the HOLDOUT | w/o best | w/o top 2 | day t | carry t | + / − days | swaps a session |
|---|---|---|---|---|---|---|---|
| 0.10 | −0.09 | −0.28 | −0.40 | −0.25 | −0.27 | 4 / 6 | 3.1 |
| 0.20 | −0.54 | −0.75 | −0.89 | −1.42 | −1.66 | 4 / 11 | 6.2 |
| 0.30 | −0.56 | −0.77 | −0.99 | −1.09 | −1.15 | 6 / 11 | 9.5 |
| 0.469 (frozen) | −0.74 | −1.06 | −1.38 | −0.95 | −1.05 | 7 / 12 | 15.0 |
| 0.70 | −1.66 | −2.14 | −2.63 | −1.56 | −1.37 | 6 / 15 | 20.7 |
| 1.00 | −3.30 | −3.88 | −4.45 | −2.45 | −1.93 | 5 / 16 | 26.9 |
| 1.50 | −5.12 | −5.70 | −6.17 | −3.98 | −2.94 | 5 / 17 | 30.2 |
| fitted in-sample on the HOLDOUT (0.167) | −0.72 | −0.94 | −1.09 | −1.85 | −2.06 | 3 / 11 | — |
| fitted leave-one-session-out on the HOLDOUT (0.167) | −0.54 | −0.75 | −0.89 | −1.51 | −1.80 | 3 / 10 | — |

- The holdout's own best logistic weight is a third of the DEV weight (0.167 against 0.469), and even that loses
  recall. On DEV names without a results headline the fitted weight is 0.183: the DEV weight was a results-season
  number, as PREREG warned. But the weight is not why lane A failed. **There is no weight that passes.**
- The DEV weight is stable inside DEV (first 8 sessions 0.480, last 8 0.453; without 2026-10-30: 0.479, A1
  unchanged at −0.74).

## 7. Multiple testing and power

- Gated bar: t(23) one-sided 5% over 4 cells = 2.398 (2.40 as registered). Counting KH-06's earlier look at the
  same fact on these sessions as a fifth test: 2.50. No gated cell is near either. B1's best p is 0.028 (day t)
  / 0.044 (cell shuffle) against a needed 0.0125.
- All 64 tested holdout rows (68 scored less the 4 level rows): two-sided Bonferroni bar t 3.87 (3.96 over 81).
  Rows that clear it on both day t and carry t: DB8 (not fresh, KH-06's row), DB4_in, DC3, U5. After the caliper
  re-match (section 1, rows 9-10) DB4_in and DC3 do not. **No fresh row of this run survives the full count.**
- 17 rows have |t| of 2 or more on both t's (13 up, 4 down) against 3.7 expected by chance, but the rows share one
  flag and one set of controls, so they are one finding seen many times: a small matched link in busy names.
- **Power.** A1: sd 3.84, se 0.78. MDE at 80% power 2.56 (bar 2.40) / 2.01 (bar 1.71). Power to PASS with a true
  +1.0 point: **15%**. B1: sd 1.77, MDE 1.18, power at +1.0 on B1 alone 65%; on the net-of-PB1 series 27%.
  C1 net at +0.5: 8%. The design could FAIL or stay unread; it could hardly PASS. That was stated in PREREG and
  is not a reason to re-run on the same sessions.

## 8. Amendment 1

- Order of commits (UTC, 2027-01-01): build `ad01d4f9` 02:20; first-pass INFRA `ba932e44` 02:22; **Amendment
  `e1702428` 02:24**; rebuild `47caf48b` 02:45; analysts `88ecc9da` 02:51; freeze `5ffeac72` 02:56; holdout run
  started 02:56:50; holdout commit `708b1eb6` 02:58. No analyst, freeze or holdout file exists in git before the
  amendment. `build_counts.json` and `check_build.json` hold no recall, precision or rate by any feature.
- (a) The floor. 25 up + 25 down with 11 names on both is a full target; "40 distinct names" measured list
  overlap. The trigger was a DEV session; no session was added or dropped, and the one fitted number does not
  move without that session (0.479 against 0.469; A1 −0.74 both ways).
- (b) The target. `y` and `y1530` differ on 5 of 28,436 holdout rows; the side check gives −0.74 / −1.10 / +0.76 /
  +0.27. The choice could not move a verdict.
- **Legitimate: made on counts, before any score, and it changes no number.** One housekeeping note: the
  amendment header says 2026-12-31 (ET); the commit clock is 2027-01-01 UTC. Same moment.

## 9. Extra configurations (18, post-hoc, descriptive)

1. A1 with the headline weight fitted without DEV 2026-10-30.
2-4. X1 DB4_in with controls inside the top 50 (+11.73, n 470, w/o best +10.36, w/o top 2 +9.19, share 15%, t 4.40
   / 3.94); X2 DB4_in with s9 caliper 0.10 (+5.60, n 393, 24 sessions, w/o best +4.54, w/o top 2 +3.42, share
   22%, t 1.83 / 1.77); X3 inside the top 50 unmatched (+12.92, n 470, w/o best +11.81, w/o top 2 +10.69, share
   12%, t 5.44 / 5.55).
5. X4 DC3 with s9 caliper 0.10 (+7.51, n 112, 22 sessions, w/o best +5.49, w/o top 2 +3.26, share 30%, t 1.44 /
   1.54). The caliper drops 42 of 154 units, the ones with the highest price score, so it is a lower reading.
6-7. X5 B1 with liquidity tercile and common-stock added to the match (+1.41, n 6,667, w/o best +1.30, w/o top 2
   +1.18, share 12%, t 4.24 / 3.42); X6 its own control-against-control placebo (**+0.84**, n 6,142, w/o best
   +0.66, w/o top 2 +0.54, share 25%, t 2.36 / 2.09). Net about +0.57: the tighter match raises the placebo as
   much as the cell. Same size as section 4.
8-10. A1 form on three refitted baselines (section 5).
11-16. A1 at six other fixed weights (section 6).
17-18. A1 with the weight fitted in-sample and leave-one-session-out on the HOLDOUT (section 6).

## 10. Recommended run verdict

**FAIL in all three lanes, as scored.** Suggested wording for NOTES.md:
- Lane A: "FAIL — no lift over the price facts. On 24 sessions a true +1.0 point is rejected at the uncorrected 5%
  level (upper bound +0.60); no headline weight adds recall, including one fitted on the holdout; the tag does no
  better than a random tag of the same width."
- Lane B: "FAIL. A small matched link remains (+0.73 raw, about +0.5 after the matcher's bias, ratio 1.17, p about
  0.03-0.04 uncorrected, under every registered bar), only in names already in the list."
- Lane C: "FAIL."
- Drop "results headlines still mark movers strongly" as a holdout finding, or give it with the caliper number
  (+7.5, n 112, t 1.5): 154 units in an off-season block cannot carry it. KH-29 stays an open question for a
  results-season block, not a lead from this run.
- No proposal. No re-cut on these 43 sessions. A forward re-score is only worth it for lane B's small link, and
  only with many more sessions (MDE for +0.5 at t 2.40 needs roughly 130 sessions at this sd).
