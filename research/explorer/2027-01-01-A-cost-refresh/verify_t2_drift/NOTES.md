Educational only — not financial advice

# A22 cost refresh — independent check of track T2 "where did it move" (2027-01-01)

Research only. Every number is **Live (paper, run 1)**, 10 journals, costs in. `check.py` starts from the raw pack
(`live.parquet` + `exitbars.parquet`), re-implements the cleaning of `calib_live.py prep()` and the frozen-cell
prediction, and uses its own bootstrap code. None of the track's code or the builder's `scored.parquet` is used.
Output: `check.json`. No setup's R record is cited (cost numbers only), so no avg-R-without-best-day table applies.

## Result in short
**The track's point numbers all reproduce (to the 4th decimal where I checked). One thing differs: the ranges it
prints beside E.** Those are ranges of the *change* in E from FIT to TEST (FIT sessions resampled too), not of E in
TEST as A3 defines it. The A3 ranges are narrower and match T1:

| number | track | my A3 range (TEST dates only, seed 20270101) | what the track's range really is |
|---|---|---|---|
| pooled E, TEST | -0.0137 (-0.021..-0.006) | **-0.0137 (-0.019..-0.008)** = T1 | E change FIT -> TEST: -0.021..-0.006 (reproduced) |
| stop exits E | -0.046 (-0.060..-0.033) | **-0.046 (-0.052..-0.041)** | reproduced as change: -0.060..-0.033 |
| market exits E | -0.006 (-0.015..+0.004) | -0.006 (-0.013..+0.002) | reproduced as change |
| target exits E | +0.010 (+0.001..+0.019) | +0.010 (+0.004..+0.017) | reproduced as change |
| stop cells E: $10-20 / $20-50 / $50-100 / $100+ | -0.044 / -0.034 / -0.053 / -0.051 | same points; ranges -0.063..-0.025 / -0.045..-0.024 / -0.066..-0.039 / -0.063..-0.040 | wider in the track |
| $5-10 stops (148 trades) | -0.032 (-0.071..+0.020) | -0.032 (-0.069..+0.015) | includes zero either way |

Which is right: for "E in TEST" the A3 range (mine, T1's) is the one PREREG asks for. The track's wider range is a
valid range for a different thing (drift of E against a resampled FIT). No sign, no zero-crossing and no conclusion
changes; the track's own caveat "T1 is the reference" covers it. It should be relabelled, not recomputed.

## Checks asked for
- **Windows:** FIT 10-14..11-25, 31 sessions, 32,111 trades; GAP 11-27..12-01, 3 sessions, 2,028; TEST 12-02..12-31,
  21 sessions, 12,065. Matches. No data from 2024-11-01..2025-02-28 (asserted in the script).
- **Winsorising:** A1 bounds rebuilt from the cleaned FIT set: -0.37908R / +0.60837R, identical to the builder's.
  Clipped share FIT 1.00% / 1.00%, TEST 0.41% / 1.04%: matches the track. Parts clipped at their own FIT 1st / 99th
  percentile (track's own convention, disclosed): reproduced.
- **Bootstrap:** clustered by session date, 2,000 draws, 5 / 95 percentile, TEST seed 20270101. My TEST-only ranges
  equal T1's to 4 decimals, so the draw order is the same as T1's (the track could not confirm this; it holds).
  FIT dates with seed 20270102 drawn independently: reproduced exactly (pooled cost change -0.0031..+0.0170).
- **Re-weighted ranges:** the track re-draws the cell shares together with the sessions. With that convention I get its
  ranges (within-cell +0.009..+0.023 / +0.006..+0.020). With the shares held fixed at the point values the ranges are
  wider: **+0.005..+0.026 / +0.003..+0.022**. Both exclude zero. Same for the holiday equal-mix contrast: -0.001R,
  range -0.009..+0.008 (shares re-drawn, track) or -0.015..+0.014 (shares fixed). The track's convention is
  defensible; the notes should say which one is used.
- **Lookahead in the refit split:** not applicable, T2 fits nothing. The frozen cells are read unchanged; FIT E pooled
  is -0.00001R.
- **Labels:** "Live (paper, run 1), costs in" on the notes, chart title and summary. First line of NOTES.md is the
  disclaimer. OK.
- **Configs counted:** drift.json lists 74 entries, 19 with [added]. Matches the claim. Mine: 0 scoring configurations
  of A13; this check recomputes about 30 of the track's cuts and adds 2 range variants (fixed shares; E in TEST only).
- **Chart (drift.png):** bars and labels agree with the numbers (total 0.114 -> 0.121; stops 0.129 -> 0.173; LIVE-L
  0.128 -> 0.127; market 0.094 -> 0.101; target 0.114 -> 0.100). Two small points: the stop FIT bar is labelled 0.129
  while the text says 0.128 (value 0.1285, rounding); the footnote names only ARENA 12-02 as a rule change and leaves
  out the 11-20 stop-rounding change (the track says so itself).
- **Verdict:** T2 carries none (information track); nothing to check against the PREREG classes. The stop-cell E
  values it quotes (4 price buckets beyond -0.03R, ranges excluding zero) agree with T1's 4 MISS cells.

## Claim by claim (my number where it differs)
| claim | status | my number |
|---|---|---|
| Pooled cost 0.1136 -> 0.1208R, +0.0073 (-0.0031..+0.0170) | CONFIRMED | identical |
| bps 13.0 -> 14.4 (+1.4, +0.4..+2.5); cents 15.6 -> 15.6 | CONFIRMED | 13.03 -> 14.45; 15.64c -> 15.55c (clipped; raw means 16.2c -> 15.7c) |
| Within price x kind x width: +0.016 / +0.013; mix -0.009 / -0.006; TEST at FIT mix 0.1295R | CONFIRMED (points); ranges depend on convention | fixed-share ranges +0.005..+0.026 / +0.003..+0.022 |
| Prediction 0.1135 -> 0.1071, within-cell change 0.000R | CONFIRMED | +0.0005R within 60 cells |
| Pooled E TEST -0.0137 (-0.021..-0.006) | DIFFERS (range only) | -0.0137 (-0.0187..-0.0083), session t -4.38 |
| E at FIT mix -0.0155 | CONFIRMED in size | -0.0146 over the 15 price x kind cells (= T1 A6a); the track's -0.0155 uses 60 cells |
| Stops 0.1285 -> 0.1734 (+0.045, +0.029..+0.060); entry +0.027, exit +0.014; n 11,459 / 3,314 | CONFIRMED | identical |
| Stops E -0.046 (-0.060..-0.033) | DIFFERS (range only) | -0.0462 (-0.052..-0.041) |
| Market +0.007 (-0.004..+0.019); target -0.014 (-0.024..-0.004) | CONFIRMED | identical |
| Mix: market 28.3 -> 52.7%, stops 35.7 -> 27.5%, targets 36.0 -> 19.8%; entries before 10:30 27.4 -> 14.1% | CONFIRMED | identical |
| Risk $ ratios by account (H x0.12 ... C x1.04) | CONFIRMED | F x0.87 vs 0.88, rest identical |
| Dose-response: cut +0.003, unchanged +0.009, difference -0.006 (-0.017..+0.005) | CONFIRMED | +0.0027 / +0.0085 / -0.0058 (-0.017..+0.005) |
| Same account x setup: 38 pairs, 34%, +0.015 (-0.003..+0.034) | CONFIRMED | 38 pairs, 33.9%, +0.0147 (-0.003..+0.034); fixed shares -0.001..+0.032 |
| With exit kind held +0.009; same setup x kind any account (66%) +0.009 | CONFIRMED in direction, size depends on the floor | the track uses a 10-trade floor here (not 20; not stated in the summary). With 20: +0.006 (-0.014..+0.027) on 24% of TEST, and +0.006 (-0.007..+0.017) on 54% |
| Fees per share unchanged: $50-100 stops 3.84c -> 3.82c, $10-20 2.21c -> 2.20c | CONFIRMED | identical |
| Fee slope 0.09 bps per unit of 1/shares | NOT CHECKED | |
| Graveyard 0.122 -> 0.138 (+0.016, +0.003..+0.030; exit +0.020); Testing +0.002 (-0.009..+0.013) | CONFIRMED | identical; E Graveyard -0.019 (-0.027..-0.011), Testing -0.011 (-0.017..-0.005) = T1 |
| Holiday weeks +0.007 (-0.007..+0.022); equal mix 0.000 (-0.008..+0.009) | CONFIRMED | +0.0069 (-0.007..+0.022); -0.001 (-0.009..+0.008) |
| Width medians 111 -> 123 (targets 97 -> 126, stops 102 -> 105); a/width term -0.001 (-0.006..+0.003) | CONFIRMED | identical |
| Cost by width +0.038 / +0.020 / +0.009 / -0.004 | CONFIRMED | identical |
| E by spread quartile, FIT and TEST | CONFIRMED | identical (edges 4.2 / 8.6 / 15.1 bp) |
| [added] Stops inside 15 min 18.1% -> 9.7%; under 5 min -0.101R; mix +0.010, +0.035 (+0.020..+0.048) remains | CONFIRMED | 18.07% -> 9.69%; -0.1005R; +0.0101 / +0.0348 |
| [added] Same 20 setups: quick-stop share 10.9% -> 8.2% | CONFIRMED | 10.9% is FIT at TEST setup weights; unweighted FIT is 12.8% |
| [added] Stop slip median 1.71c / 2.59c / 2.83c; at or better 17.9 / 9.4 / 6.4%; +1.4c (+0.6..+2.2) = +0.018R (+0.013..+0.024) | CONFIRMED | identical; 4 sessions, 1,321 of 2,455 stops on one day confirmed |
| [added] Stops without holdtr 0.127 -> 0.174, E -0.045; holdtr E -0.036 -> -0.051 | CONFIRMED | identical |
| Entry delay median 72 s -> 82 s | CONFIRMED | 72.4 s -> 82.7 s |
| Moved stops 8.9% of TEST stops vs 2.6% FIT | CONFIRMED | 8.86% / 2.64% |
| 11-20 step is the stop-rounding ledger change | NOT CHECKED | date match only, as the track says; the ledger entry was not read here |
| 74 cuts, 19 [added] | CONFIRMED | |

## Reading of the track's wording
- "All of it is stop exits" is fair for the under-charge: stops E -0.046R, market -0.006R (range includes zero),
  targets +0.010R. Market exits also cost +0.007R more, not resolved.
- "ARENA size is not the cause" rests on unchanged fees per share (solid) and on a dose-response whose range includes
  zero (-0.017..+0.005): the data do not show a size effect, which is weaker than ruling one out.
- All ranges come from 31 / 21 sessions and are somewhat too narrow, as the track says.

## What can be used, next step
The track's picture stands on an independent rebuild: the frozen cells under-charge stop exits by about 0.046R in every
price bucket with enough trades, mix hides about half of the within-cell rise, and the 11-20 step in stop slip is in
the raw data. Fix before the report is merged: label the E ranges as "change vs FIT" or replace them with T1's
TEST-only ranges, and state the share convention beside the re-weighted ranges.
