Educational only — not financial advice

# A22 cost refresh — independent check of track T3 (the one refit), 2027-01-01

Research only. Every number is **Live (paper, run 1)**, 10 journals, costs in. Nothing is adopted.

## Result in short
- **All of T3's headline numbers reproduce.** I rebuilt everything from the raw pack (live.parquet + exitbars.parquet)
  with my own cleaning, fit and bootstrap code (`check.py`; nothing imported from build/ or t3_refit/).
- **The "better" verdict stands by the letter of PREREG + A11**: mean absolute error over the primary cells falls 40.3%
  (rule: 25%) and the pooled absolute error is smaller (0.0033R vs 0.0146R).
- **It is not firm**, as T3 says: the fall reaches 25% in only 62% of bootstrap draws, and its range is 3%..63%.
- Two claims could not be checked (run order against T1's verdict file; that the script ran once). No claim differs.

## Numbers, mine next to T3's
| item | T3 | my rebuild | |
|---|---|---|---|
| Cleaned rows FIT / GAP / TEST | 32,111 / 2,028 / 12,065 | 32,111 / 2,028 / 12,065 | same |
| A1 clip bounds (FIT 1st / 99th pct) | -0.379R / +0.608R | -0.3791R / +0.6084R | same |
| Fit half | 12-02..12-16, 11 sessions, 7,175 trades | same | same |
| Scoring half | 12-17..12-31, 10 sessions, 4,890 trades | same | same |
| Realised cost, scoring half | 0.126R | 0.1263R | same |
| Frozen / refit predicted cost | 0.112R / 0.130R | 0.1117R / 0.1295R | same |
| Pooled E frozen (range; session t) | -0.0146R (-0.0199..-0.0087; -3.3) | -0.0146R (-0.0199..-0.0087; -3.32) | same |
| Pooled E refit (range; session t) | +0.0033R (-0.0034..+0.0107; +0.5) | +0.0033R (-0.0034..+0.0107; +0.53) | same |
| Mean abs E, 13 scored primary cells | 0.0156R -> 0.0093R, -40.3% | 0.0156R -> 0.0093R, -40.3% | same |
| Range of the fall | 3%..63% | 3.4%..62.8% | same |
| Draws with fall >= 25% / refit lower / pooled not larger | 62% / 97% / 93% | 61.6% / 96.8% / 92.8% | same |
| 11 price x kind cells only | 0.0166R -> 0.0078R, -53% (9%..57%) | 0.0166R -> 0.0078R, -53.1% (8.8%..56.7%) | same |
| Cells closer with the refit | 11 of 13 | 11 of 13 (worse: 10-20 market, long side) | same |
| Frozen E, stops 20-50 / 50-100 / 100+ | -0.036 / -0.038 / -0.048R | -0.0363 / -0.0382 / -0.0481R | same |
| Refit E, stops 20-50 / 50-100 / 100+ | +0.009 / +0.034 / +0.018R | +0.0093 / +0.0341 / +0.0183R | same |
| Refit 50-100 stop range | +0.012..+0.061 | +0.0115..+0.0609 | same |
| Long / short, frozen -> refit | -0.001 -> +0.013 / -0.030 -> -0.008R | -0.0011 -> +0.0130 / -0.0303 -> -0.0081R | same |
| Share of scored trades at the clip bounds | 0.45% low, 1.06% high | 0.45% / 1.06% | same |
| Refit in-sample E on its fit half | +0.0005R | +0.0005R | same |
| [added] all-TEST minus frozen, TEST mix | +0.0143R mean, 0.021R mean abs | +0.0143R, 0.0212R | same |
| [added] all-TEST minus frozen at FIT median width | stops > $10 +0.035..+0.054; market +0.002..+0.019; targets -0.014..+0.006R | +0.0352..+0.0539; +0.0017..+0.0189; -0.0144..+0.0056R | same |
| [added] second half vs first half, cost level | 0.018R mean abs (0.011R w/o 5-10 stop), 13 of 14 within 0.03R, max 0.113R | 0.0180R (0.0107R), 13 of 14, 0.1126R | same |
| [added] slope a, second / first half | 0.28..1.30, lower in 11 of 14 | 0.282..1.298, lower in 11 of 14 | same |
| Candidate file vs my all-TEST fit | — | largest coefficient gap 7e-15 | same |
| Candidate vs T4's file | identical | identical (gap 0.0) | same |

Ranges: 2,000 draws of the 21 TEST dates, seed 20270101, 5th / 95th percentile. With so few sessions they are somewhat too narrow.

## Checks asked for
- **Window dates:** right. FIT really starts 10-14 (no bar_time before). The 21 TEST sessions split 11 / 10 at 12-16 / 12-17.
- **No lookahead:** every fit date is before every scored date; the refit clips at its own fit-half percentiles
  (-0.309R / +0.612R) and never sees the scoring half. Frozen cells are the stored file.
- **Winsorising:** as A1 / A11(b) — both models scored against realised cost clipped at the one FIT pair of bounds.
- **Bootstrap:** clustered by session date, as A3. T3 draws the 21 TEST dates and uses the scoring dates inside each
  draw. Drawing the 10 scoring dates directly gives the same picture: pooled frozen -0.0198..-0.0083R, refit
  -0.0032..+0.0109R, fall 5%..62%, fall >= 25% in 62.5% of draws.
- **Verdict under other readings of "mean |E| over the primary cells"** (mine, [added], no verdict): all 15 primary
  cells with no 100-trade floor -41.8%; the 13 cells unweighted -45.2%; price x kind only -53.1%. "Better" holds in each.
- **Cell rule on the refit:** one primary cell is over 0.03R with a range excluding zero: 50-100 stop (+0.034R,
  over-charging). T3 reports it. Frozen cells over the line in the scoring half: the four stop cells above $10 and the short side.
- **Labels:** every table and the result file say Live (paper, run 1). First line of NOTES.md is the required one.
- **Configurations:** refit.py holds 3 fits of one spec (fit half, scored; all-TEST and second half, unscored). Matches the count of 3.
- **Chart:** T3 made no chart, so there is nothing to compare.
- **Holiday weeks:** 8 of the 10 scoring sessions are on or after 12-21. Correct.

## Not checked
- **A11(a) run order.** File times do not settle it: T1's verdict.json carries a later time (06:38:49) than T3's
  outputs (06:38:33), but T1's score.py has the same second as its outputs, so the times look like a rewrite or a
  sync, not the run order. T3's own result file lists verdict.json as present at run time. T3 also says it had seen
  T1's frozen last-10-session pooled error before running; the refit has no tunable choice that number could steer.
- **"The script ran once."** Nothing on disk can prove or disprove it.
- **Refit with moved stops kept** (T3 did not run it; neither did I — it would be a new configuration).

## Points for the coordinator
- The sides (long / short) count the same trades as the price x kind cells, so the 13-cell mean counts each trade twice.
  The rule passes with or without them.
- The refit's gain is almost all in stop exits, and it overshoots there in the scoring half. The safe wording is
  "stop exits cost about 0.04R to 0.05R more than LIVE-L charges in both halves of December", not "the refit is validated".
- The candidate file has no out-of-sample score. T3 says so, and the file name and its note say so.

## Configurations I ran
1 check of T3's scored refit, plus 2 unscored fits to rebuild its [added] tables. [added] by me, no verdict:
bootstrap over the 10 scoring dates directly; mean abs E with no 100-trade floor; mean abs E unweighted.

## Files
`check.py`, `check_result.json`, `check_cells.csv`, `check_levels.csv`, `NOTES.md`.
