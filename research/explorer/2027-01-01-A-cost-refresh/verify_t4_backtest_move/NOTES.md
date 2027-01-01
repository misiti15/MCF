Educational only — not financial advice

# A22 cost refresh — independent check of track T4 (backtest movement), 2027-01-01

Research only. Every number is **Live (paper, run 1)**, costs in, 10 journals. `check.py` rebuilds everything from the raw
pack (live.parquet + exitbars.parquet) with its own cleaning, cost, fit and bootstrap code; no track or builder code is
imported. Output: `check.json`. No 2-year backtest was run, no locked-block data read, no network call.

## Result in short
- **The track's numbers reproduce.** All of its cost figures match my rebuild to the 4th decimal: 26 of 27 claims
  checked are CONFIRMED, 1 DIFFERS (a folder count), 2 parts NOT CHECKED.
- **Pooled movement +0.0137R per trade** (range +0.0083 to +0.0187, per-session t 4.38, 12,065 trades, 21 sessions
  12-02..12-31). Positive on 18 of 21 sessions; without its most extreme session (12-02) it is +0.016R.
- **Stop exits +0.0462R** (range +0.0405 to +0.0518, t 10.7, n 3,314), positive on 20 of 21 sessions.
- **One thing the track does not say loudly enough** [added by verifier, no verdict]: the stop number rests on the
  moved-stop filter. Moved (trailed) stops are 8.9% of December stop exits against 2.6% in the fit. Kept in at the clip
  bound, the December stop movement is **-0.002R** instead of +0.046R (fit window on the same basis: -0.013R). That is
  a one-direction bound, not an estimate, but it means "+0.045R per stop-exit trade" applies only to stops that were
  not trailed.
- By the PREREG letter the four primary stop cells are MISS (|E| > 0.03R, range excludes zero) and pooled |E| is 0.014R,
  so the class is PROMISING. T1 owns that verdict; my cell numbers agree with its verdict.json.

## Claim by claim
| # | Track claim | Mine | Status |
|---|---|---|---|
| 1 | Rows FIT 32,111 / GAP 2,028 / TEST 12,065; TEST 12-02..12-31, 21 sessions | same; FIT 10-14..11-25 (31), GAP 11-27..12-01 (3) | CONFIRMED |
| 2 | A1 clip bounds -0.379R / +0.608R from FIT, used unchanged | -0.37908 / +0.60837; TEST clipped 0.41% low, 1.04% high | CONFIRMED |
| 3 | Pooled +0.0137R, range +0.0083..+0.0187, t 4.4 | +0.0137, +0.0083..+0.0187, t 4.38 (other seed +0.0081..+0.0185) | CONFIRMED |
| 4 | Stops +0.046 (+0.041..+0.052, t 10.7, n 3,314) | +0.0462 (+0.0405..+0.0518), t 10.66 | CONFIRMED |
| 5 | Market +0.006 (-0.002..+0.013, n 6,360) | +0.0058 (-0.0023..+0.0134), t 1.19 | CONFIRMED |
| 6 | Targets -0.010 (-0.017..-0.004, n 2,391) | -0.0101 (-0.0166..-0.0040), t -1.70 | CONFIRMED |
| 7 | Primary stop cells +0.044 / +0.034 / +0.053 / +0.051, all ranges exclude zero | +0.0436 / +0.0344 / +0.0533 / +0.0514, all exclude zero | CONFIRMED |
| 8 | $5-10 stop +0.032, n 148, range includes zero, info only | +0.0315 (-0.015..+0.069), t -0.35 | CONFIRMED |
| 9 | Realised mixes: FIT +0.015, TEST +0.014, even +0.014 | +0.0146 / +0.0137 / +0.0139 | CONFIRMED |
| 10 | Candidate mixes: FIT +0.017, TEST +0.014, A12 grid +0.027 | +0.0171 / +0.0143 / +0.0271 | CONFIRMED |
| 11 | [added] 8-width grid +0.026; supported points +0.014 | +0.0262 / +0.0139 | CONFIRMED |
| 12 | 74 of 120 points supported; -0.038..+0.070 there; -0.34..+0.54 elsewhere | 74; -0.0384..+0.0700; -0.338..+0.541 | CONFIRMED |
| 13 | Short +0.019 (+0.007..+0.030, t 3.5) | +0.0185 (+0.0072..+0.0302), t 3.49 | CONFIRMED |
| 14 | Long +0.009 (+0.002..+0.016), per-session t 0.7 | +0.0094 (+0.0019..+0.0164), t 0.73; 15 of 21 sessions positive | CONFIRMED |
| 15 | Candidate on TEST mix: long +0.015, short +0.013; FIT mix +0.017 both | +0.0152 / +0.0133; +0.0170 / +0.0172 | CONFIRMED |
| 16 | Testing +0.011, Graveyard +0.019 | +0.0109 (+0.0047..+0.0169) / +0.0189 (+0.0107..+0.0271) | CONFIRMED |
| 17 | Stops without holdtr +0.045 (n 2,764); holdtr +0.051 (n 550) | +0.0452 / +0.0512, same counts | CONFIRMED |
| 18 | TEST halves +0.047 / +0.045; GAP stops +0.029 (n 423) | +0.0471 / +0.0447; +0.0294 | CONFIRMED |
| 19 | Stopped trades: entry part +0.008 -> +0.038, exit part +0.113 -> +0.134 | +0.0081 -> +0.0382; +0.1128 -> +0.1340 | CONFIRMED |
| 20 | Exit mix FIT -> TEST: stops 36 -> 27%, market 28 -> 53%, targets 36 -> 20% | 35.7 -> 27.5, 28.3 -> 52.7, 36.0 -> 19.8 | CONFIRMED |
| 21 | Rule of thumb 0.046 x stops + 0.006 x market - 0.010 x targets | rebuilds the pooled +0.0137 on TEST shares; +0.0145 on FIT shares | CONFIRMED |
| 22 | In-sample realised minus candidate -0.0005R | -0.0005 | CONFIRMED |
| 23 | Candidate cells (all-TEST refit, spec v1) | my own OLS gives the same mixes; file equals T3's candidate for the cells compared | CONFIRMED |
| 24 | 32 research folders hold Python reading the cells (51 .py files) | 32 folders, 51 files (grep cells_live.json or predict_R, this study excluded) | CONFIRMED |
| 25 | 62 research folders mention LIVE-L | 66 (LIVE-L only) to 67 (also cells_live / predict_R), top-level folders, this study excluded | DIFFERS |
| 26 | exposed.csv: 45 figures, 15 files, 13 folders; 32 negative, 13 positive; positive below 2 / 4; abs below 4 / 6 / 9 / 9 | same from the csv; smallest positives +0.001, +0.011, +0.014, +0.017, then +0.050 | CONFIRMED |
| 27 | missed_whatif.py says LIVE-L but does not read the cells | no cells_live / predict_R in the file; costs are written out in it | CONFIRMED |
| 28 | The 45 figures match their source files; the 4 thin ones "already called failed" | spot-checked 5 (+0.050, +0.001, +0.017, +0.011 and the two left-out ones): all found as quoted; the other 40 not opened | NOT CHECKED (in full) |
| 29 | What to do (section 5 of the track) | a recommendation, not a number; see the two notes below | NOT CHECKED |

## Process checks
- **Windows:** correct. FIT starts 10-14 because earlier trades have no bar_time. No locked-block dates touched.
- **Clipping:** as A1 says, one pair of FIT bounds everywhere. Sensitivities on the pooled number: own-window clip
  +0.0143R, no clip +0.0153R, without 12-24 +0.0132R. None changes the picture.
- **Bootstrap:** clustered by session date (all accounts of a date together), 2,000 draws, 5 / 95, seed 20270101. My own
  resampler gives the same range; a second seed moves the ends by 0.0003R at most. The track says "somewhat too narrow"
  beside its ranges, as A3 requires.
- **Lookahead in the refit:** the T4 candidate is fitted on all of TEST and compared with TEST, so it is in-sample by
  design. The track labels it UNVALIDATED everywhere and keeps realised-minus-frozen as the main number. The split
  refit (12-02..12-16 fit, 12-17..12-31 score) is T3's and is not in this track.
- **A12 letter:** candidate-minus-frozen is allowed "only if A11 passes". The track computed it before T3 reported and
  made its use conditional. Acceptable as shown, but the candidate columns must be dropped from any summary if T3's refit
  does not pass.
- **Labels:** "Live (paper, run 1)" is on the notes, the json and the chart. First line of NOTES.md is correct.
- **Configs:** 7 is a fair count (2 cost models + 5 [added] cuts). By the A13 letter the all-TEST candidate is not one of
  the 8 planned scoring runs, so it should also read as carrying no verdict; the track treats it that way.
- **Chart:** bars, ranges and the three-mix panel match the csv values. Two small points: the legend covers the top of
  the $5-10 and $10-20 stop whiskers, and the two info-only cells ($5-10 stop and target) are not marked as such.

## Two things to carry into the summary
1. **Moved stops** [added by verifier, 1 extra configuration, no verdict]. Stop exits with the dropped moved stops kept
   in and clipped at the A1 bounds:

   | window | stop exits | moved | kept only (track basis) | moved kept in |
   |---|---|---|---|---|
   | FIT | 11,770 | 311 (2.6%) | +0.000R | -0.013R |
   | GAP | 435 | 12 (2.8%) | +0.029R | +0.015R |
   | TEST | 3,636 | 322 (8.9%) | +0.046R | -0.002R |

   The kept-in rows book the trail's gain as negative cost, so this is the far end, not an estimate. On that basis
   December is still 0.011R above the fit, against 0.046R on the track's basis. Read "+0.045R per stop-exit trade" as
   the figure for stops that did not trail; for a backtest with trailing stops the true add-on is somewhere below it.
2. **The +0.027R even-grid figure should not be quoted as the top of a range.** On the A12 grid itself only 43 of 60
   points have 30 or more December trades nearby (35 bp: 7 of 15 cells); on those the candidate movement is +0.0145R.
   The track says this, but its headline "range to quote +0.014 to +0.027R" in NOTES.md still uses the inflated end.
   The supported range is **+0.014 to +0.017R per trade**.

Smaller: the count "4 positive figures below the movement" turns on +0.017 (hand-copied, rounded) being below 0.0171;
it is a tie, not a margin. The long-side movement is real in the trade-weighted mean but weak per session (t 0.73).

## Configurations run here
Frozen LIVE-L with A1 bounds (re-run of the track's primary); my own all-TEST refit (re-run of the track's candidate);
3 clip / half-day sensitivities of the pooled number (own clip, no clip, without 12-24; re-runs of planned ones);
1 [added] moved-stop bound on stop exits. Total 6, of which 1 is new and carries no verdict.
No setup record is cited, so no avg R w/o best day / best-day share / day t table applies.

## What can be used, next step
The track's sizes are solid to build on: about +0.014 to +0.017R per trade on supported mixes, almost all from
non-trailed stop exits. Next step is T1 / T2's: explain why the entry part of stopped trades rose from +0.008R to
+0.038R, and settle how trailed stops should be charged before any per-stop add-on is proposed.

Rule changes inside the window (ledger): 12-02 ARENA (1R halved, one rulebook, seat moves), 12-03 halt scale, 12-20
one-pool judging.
