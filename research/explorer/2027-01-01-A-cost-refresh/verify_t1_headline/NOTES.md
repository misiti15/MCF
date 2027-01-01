Educational only — not financial advice

# A22 cost refresh — independent check of track T1 headline (2027-01-01)

Research only. Every number is **Live (paper, run 1)**, 10 journals, costs in. TEST = 2026-12-02..12-31, 21 sessions.
Own code (`check.py`) from the raw pack (live.parquet + exitbars.parquet): cleaning, cost, cell lookup, clip and
bootstrap re-written from the text of `calib_live.py`; nothing imported from `build/` or `t1_headline/`.
Output: `check.json`. Run: `python check.py`.

## Result in short
- **The track's headline holds. Every number I recomputed matches to the 4th decimal.**
- Pooled E = **-0.0137R** per trade (range -0.0187 .. -0.0083, session t -4.4), 12,065 trades. Same as the track.
- Verdict by the PREREG + AMENDMENTS letter: **PROMISING** (15 primary cells, 4 MISS, 0 UNRESOLVED). Same as the track.
- The 4 MISS cells are the four primary stop cells. None gets a "1 day" tag, none is "mix, not drift".
- One wording point differs (below): "Testing and Graveyard are in the same class" is only true with the cell rule.
- Ranges are somewhat too narrow with 21 sessions (A3).

## Claim by claim
| claim (track) | my number | status |
|---|---|---|
| Rows used FIT 32,111 / GAP 2,028 / TEST 12,065 | 32,111 / 2,028 / 12,065 | CONFIRMED |
| Windows: FIT 10-14..11-25 (31 sessions), GAP 11-27, 11-30, 12-01, TEST 12-02..12-31 (21) | same | CONFIRMED |
| A1 bounds from cleaned FIT -0.379R / +0.608R, applied unchanged | -0.3791 / +0.6084 | CONFIRMED |
| FIT in-sample E -0.00001R; worst cell $5-10 stop -0.0019R | -0.00001R; 0.0019R | CONFIRMED |
| Pooled E -0.0137R, range -0.0187 .. -0.0083, t -4.4 | -0.0137, -0.0187 .. -0.0083, -4.4 | CONFIRMED |
| Real 0.1208R vs charged 0.1071R | 0.1208 / 0.1071 | CONFIRMED |
| 14.4 bps real vs 13.9 charged, 0.5 bps short | 14.43 / 13.91 / -0.52 (real from clipped R; unclipped 14.51) | CONFIRMED |
| $10-20 stop -0.044R (-0.063 .. -0.025) MISS | -0.0436 (-0.0629 .. -0.0254) MISS | CONFIRMED |
| $20-50 stop -0.034R (-0.045 .. -0.024) MISS | -0.0344 (-0.0446 .. -0.0241) MISS | CONFIRMED |
| $50-100 stop -0.053R (-0.066 .. -0.039) MISS | -0.0533 (-0.0657 .. -0.0390) MISS | CONFIRMED |
| $100+ stop -0.051R (-0.063 .. -0.040) MISS | -0.0514 (-0.0628 .. -0.0398) MISS | CONFIRMED |
| Other 11 primary cells all "ok" | all "ok" (largest: $5-10 market -0.021R) | CONFIRMED |
| Verdict PROMISING, 4 MISS of 15, 0 UNRESOLVED | PROMISING, 4 of 15, 0 | CONFIRMED |
| No MISS is a one-day result (A5b) | dropping ANY one session leaves each at 0.032R or more (closest: $20-50 stop 0.0315R) | CONFIRMED |
| No MISS disappears on the FIT width mix (A6b) | -0.046 / -0.033 / -0.052 / -0.050 | CONFIRMED |
| All stops -0.046R (-0.052 .. -0.040), t -10.7, -4.1 bps; real 0.173R vs 0.127R | -0.0462 (-0.0518 .. -0.0405), -10.7, -4.09; 0.1734 / 0.1272 | CONFIRMED |
| Market -0.006R (-0.013 .. +0.002); target +0.010R (+0.004 .. +0.017) | -0.0058 (-0.0134 .. +0.0023); +0.0101 (+0.0040 .. +0.0166) | CONFIRMED |
| Longs -0.009R (t -0.7); Shorts -0.019R (t -3.5) | -0.0094 (-0.0164 .. -0.0019, -0.7); -0.0185 (-0.0302 .. -0.0072, -3.5) | CONFIRMED |
| LR8-research -0.0508R (-0.0560 .. -0.0455) | -0.0508 (-0.0560 .. -0.0455) | CONFIRMED |
| A6(a) FIT cell shares -0.0146R (-0.0192 .. -0.0094) | -0.0146 (-0.0192 .. -0.0094) | CONFIRMED |
| Testing only -0.0109R; Graveyard -0.0189R | -0.0109 (-0.0169 .. -0.0047); -0.0189 (-0.0271 .. -0.0107) | CONFIRMED |
| "Both same direction, same class" (NOTES) | by size alone Graveyard is above 0.015R, Testing below; with the cell rule both are PROMISING | DIFFERS (wording) |
| Own-window clip -0.0143R; no clip -0.0153R; without 12-24 -0.0132R | -0.0143; -0.0153; -0.0132 | CONFIRMED |
| A9 bound -0.0003R (-0.0052 .. +0.0051), 322 rows, 98.8% on the lower clip; moved stops 8.86% of TEST stops | same on all four | CONFIRMED |
| [added] stops without holdtr -0.045R (n 2,764); holdtr stops -0.051R (n 550) | -0.0452 (2,764); -0.0512 (550) | CONFIRMED |
| Clipped share TEST 0.41% low / 1.04% high | 0.41% / 1.04% | CONFIRMED |
| GAP -0.0055R on 2,028 (+0.006, -0.003, -0.017) | -0.0055; +0.0059, -0.0030, -0.0172 | CONFIRMED |
| 18 of 21 sessions negative, median -0.016R, worst -0.035R (12-24), best +0.026R (12-02); first 11 -0.0131R, last 10 -0.0146R | same | CONFIRMED |
| Info cell $5-10 stop n 148, -0.032R (-0.069 .. +0.015) UNRESOLVED; -0.008R without 12-18 | -0.0315 (-0.0691 .. +0.0150); -0.0081 | CONFIRMED |
| TEST exit mix 27 / 53 / 20 vs FIT 36 / 28 / 36 | 27.5 / 52.7 / 19.8 vs 35.7 / 28.3 / 36.0 | CONFIRMED |
| Configurations tried: 8 | 7 planned ones run (refit not run here) + 1 [added] = 8 | CONFIRMED |
| Entry / exit split on stops (0.008R -> 0.038R, 0.113R -> 0.134R) | not recomputed | NOT CHECKED |
| Week table (-0.024R, -0.017R, ...) | not recomputed (per-session numbers match) | NOT CHECKED |
| E in bps per cell, A6(b) for non-stop cells, LR8-research per cell | not recomputed | NOT CHECKED |

## Method checks
- **Window dates:** right. No TEST or GAP session lacks bar_time; FIT really starts 10-14.
- **Winsorising:** as A1. One pair of bounds from the cleaned FIT set, used on TEST, every cell and every draw.
- **Bootstrap:** clustered by session date (not date x account), 21 dates, 2,000 draws, seed 20270101, 5 / 95 percentile,
  one set of draws for everything. My ranges equal the track's exactly because the natural numpy call with that seed gives
  the same draws. **[added]** with another seed (7) the pooled range is -0.0185 .. -0.0081 and the stop cells move by
  0.0007R or less: no flag changes.
- **Without 12-24:** the track reuses the draws with 12-24 at zero weight. **[added]** a fresh 20-date resample gives
  -0.0181 .. -0.0077 against -0.0183 .. -0.0076. No difference that matters.
- **Lookahead in the refit split:** not applicable to this track. No refit code is in `score.py`; `verdict.json` was
  written without it (A11a).
- **Labels:** "Live (paper, run 1)" is on the notes, the verdict file and the chart. Footer line present on the chart.
- **Chart (`cells.png`):** matches the table. Four red diamonds are the four stop cells, all left of the 0.03R band;
  the two hollow rows are the cells under 200 trades; the pooled dot sits at -0.014R inside the band.
- **Cell MISS by chance (A5c):** stated by the track. Four stop cells, all one sign, session t -2.8 to -6.5.

## Where the wording should be tightened
1. **Account groups (A7).** The track writes "same class" for Testing and Graveyard. By pooled size, Testing is
   -0.0109R (inside 0.015R) and Graveyard -0.0189R (outside). The track's own `verdict.json` shows this
   (`testing_class` PASS-size, `graveyard_class` PROMISING-size). "No split" is still right by the A7 letter, which tests
   Testing-only against pooled, and both are PROMISING once cells count. **[added]** the stop miss is in both groups:
   Testing stops -0.047R (n 1,938, range -0.054 .. -0.040), Graveyard stops -0.045R (n 1,376, range -0.060 .. -0.030).
   Inside Testing three of the four stop cells MISS; $10-20 stop has only 71 trades there (-0.038R, range crosses zero).
2. **"0.5 bps of price short"** uses the clipped realised cost. Unclipped, real cost is 14.5 bps, so 0.6 bps short.
3. **The parity gate.** I confirm the builder's finding (17 of 18 cells, $5-10 stop off by 0.0019R on FIT). That cell is
   information-only, so it cannot move the verdict, but PREREG says a failed gate stops the run as INFRA. The decision to
   continue is the coordinator's and must be written in the report. It is not a finding of this track.

## What can be used
- The pooled answer is firm: frozen LIVE-L is short by about 0.014R per trade on December Live trades.
- The stop-exit answer is firm and the larger one: about 0.046R short per stop-out, in every primary price bucket, in both
  account groups, with and without the trailing-stop family.
- Next step is the one pre-registered refit, as the track says.

## Configurations run by this check: 11
1-8: the track's eight runs repeated (primary, LR8-research, own-window clip, no clip, without 12-24, Testing only,
A9 bound, [added] holdtr stops). 9 **[added]** second bootstrap seed. 10 **[added]** fresh 20-date resample without 12-24.
11 **[added]** stop cells inside Testing and inside Graveyard. The [added] ones carry no verdict.

Paper fills, not real-money fills. No setup record is cited, so no per-setup table applies.
