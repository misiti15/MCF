Educational only — not financial advice

# KM-01 — Skeptic 2: statistics and "is it tradeable information" (2026-12-28)

**Bottom line: the registered verdict FAIL survives every attack I ran. Five pieces of the surrounding wording are
stronger than the data and need the corrected wording in section 7.**

- Source for every number: **Live** lots (paper fills, ten journals incl. Graveyard as data, LR8 R after costs) plus
  cached Alpaca SIP 5-minute bars. No simulator. OOS = 36 sessions 2026-11-04..2026-12-24, 34,811 lots, 8 folds.
- Rule-change context: ARENA from session 2026-12-02 sits inside the window (19 sessions before, 17 after); LR8
  costs effective 2026-11-12, applied to every row.
- My code: `skeptic_stats.py` (this folder), numbers in `results/skeptic_stats.json`. It reads
  `v1_oos.parquet` (analyst A's scores) and `v1.parquet` (stop, ATR, features). I fitted no model.
- Not done: a 12-seed shuffled-label null (post-hoc) was started and stopped — the shared box was too loaded to
  finish one seed in 13 minutes. No number came out of it and its script is removed.
- Nothing committed. Report only: no filter, gate, exit or size change is proposed.

## 1. (a) Primary test and R-bridge recomputed from the OOS file

Per-session Spearman, 36 sessions. Bootstrap = 10,000 resamples of whole sessions.

| test | mean | day t | one-sided p | bootstrap 95% | sessions > 0 (sign-test p) | Wilcoxon p | median session | w/o best session (t) | w/o best 2 (t) |
|---|---|---|---|---|---|---|---|---|---|
| **P1** `mhat60` vs move60_atr | +0.0275 | 1.24 | 0.112 | −0.015..+0.071 | 19 of 36 (0.43) | 0.18 | +0.003 | +0.019 (0.88) | +0.011 (0.55) |
| P2 `mhat30` vs move30_atr | +0.0307 | 1.66 | 0.053 | −0.006..+0.067 | 18 of 36 (0.57) | 0.10 | +0.002 | +0.023 (1.32) | +0.017 (1.04) |
| P3 `mhat60r` vs move60_r | +0.0206 | 0.96 | 0.171 | −0.021..+0.063 | 19 of 36 (0.43) | 0.19 | +0.011 | +0.011 (0.57) | +0.004 (0.22) |
| R1 `mhat60` vs move60_atr_adj | +0.0078 | 0.51 | 0.307 | −0.022..+0.036 | 19 of 36 (0.43) | 0.24 | +0.012 | +0.004 (0.26) | −0.000 (−0.00) |
| Bridge 1 `mhat60` vs LR8 R | +0.0127 | 0.53 | 0.300 | −0.033..+0.060 | 16 of 36 (0.80) | 0.39 | −0.006 | +0.003 (0.14) | −0.004 (−0.20) |
| M4 `r_hat` vs LR8 R (v0 re-fit) | +0.0153 | 0.59 | 0.279 | −0.035..+0.065 | 21 of 36 (0.20) | 0.26 | +0.030 | +0.006 (0.24) | −0.001 (−0.06) |
| paired `mhat60` − `r_hat` vs R | −0.0026 | −0.12 | | −0.045..+0.041 | 18 of 36 | | | | |
| paired `mhat60` − B4 / − B5 vs R | +0.010 / +0.011 | 0.33 / 0.35 | | | 17 / 15 of 36 | | | | |

- Every figure of analysts A and B that I recomputed matches to the last digit shown.
- P1 needed day t ≥ 2.22. It has 1.24, the median session is +0.003, and the sign test is a coin flip (19 of 36).
  Two sessions (2026-12-10 +0.34, 2026-11-11 +0.27) carry 60% of the mean.
- Holm on my p-values: P2 0.053 > 0.0167, stop. None of P1, P2, P3 is rejected.
- Bridge: 0 of 5 items. Top decile by `mhat60`: 3,500 lots, total −236.0R, avg −0.067R, −0.095R w/o best day,
  −0.126R w/o top 2 days, best-day share n/a (total negative), day-clustered t −1.57. Gap vs rest +0.040R
  (t 0.81, bootstrap −0.055..+0.137), +0.018 w/o best session, −0.001 w/o best 2.
- Dependence checks: lag-1 autocorrelation of the per-session P1 values is +0.15 (so the day t is, if anything,
  slightly generous). Clustering by fold (8 folds, one model each) gives t 1.96 on 7 df, p 0.045 one-sided, still
  short of the 0.0167 level.
- Power: the standard error of the P1 mean is 0.022. The 95% interval is −0.018..+0.073. The test had 80% power
  only for a true rank correlation of about +0.07 or more.

## 2. (b) Multiple testing and un-registered numbers

Configurations actually run, from the scripts:

| script | model fits per fold | registered? |
|---|---|---|
| `v1_train.py` (analyst A) | 6: M1, M2, M3, M4, M5, M6. Baselines B1-B5, random = 20 seeds | yes: 6 fits + 5 baselines = 11, as registered |
| `replicate_b.py` (analyst B) | 6: M1, M2, M3, M4, M6 **plus `mhat60_rawtgt`** (M2 trained on the unrepaired label) | 5 registered + **1 un-registered fit**, labelled a sensitivity. B also ran the whole thing twice (first run dropped 35 SPY lots); both results are reported. |
| `analyst_c.py` (analyst C) | 0 fits. Oracle rankings by the true label; 7 synthetic-score levels x 20 seeds | not configurations; the synthetic "reading aid" is labelled post-hoc |
| `skeptic_stats.py` (me) | 0 fits | — |

So: 11 registered configurations, 1 extra fit (B's raw-target sensitivity, t 1.36, changes nothing). The
confirmatory family is 3 tests and Holm rejects none.

Numbers shown that the pre-registration did not list as tests. None is claimed as a pass, but each is a place
where a reader could take a number for a result:

1. A's table 1 scores models against targets they were not trained on (`mhat30` vs move60, `mhat60r` vs
   move60_atr, `mhat60` vs move30 and vs move60_r, B4 / B5 vs move60, M6 / B1 / B3 vs the SPY-adjusted move).
   PREREG section 7 lists move tests on the model's own target only. These 10 rows are extra score-target pairs.
2. A's "top-decile gap +0.018 ATR, t 1.88" is a registered metric but not a registered test. A says so. My
   bootstrap interval is −0.000..+0.037; w/o best session +0.013, w/o best 2 +0.010.
3. B's JSON carries the gap decomposition although it was registered to run only if P1 passed.
4. C's "+0.14 rank correlation needed" comes from a noise model added after registration. It is labelled so in
   ANALYST_C.md but the swarm summary repeats it without the label.
5. My own cuts in sections 3-5 are post-hoc too. I count about 50 cells (16 subsets x 3 targets). One cell reaches
   t 2.81 (section 4); at 50 looks that is expected by chance about one time in five.

## 3. (c) Fragility of P1 and the bridge (`mhat60`; per-session Spearman, day t)

| cut | lots | sessions | P1 vs move60_atr | R1 vs SPY-adjusted | vs LR8 R |
|---|---|---|---|---|---|
| all | 34,811 | 36 | +0.028 (1.24) | +0.008 (0.51) | +0.013 (0.53) |
| w/o best session | | 35 | +0.019 (0.88) | +0.004 (0.26) | +0.003 (0.14) |
| w/o best 2 sessions | | 34 | +0.011 (0.55) | −0.000 (−0.00) | −0.004 (−0.20) |
| first 18 OOS sessions | 23,100 | 18 | +0.029 (0.86) | +0.015 (0.63) | +0.002 (0.05) |
| last 18 OOS sessions | 11,711 | 18 | +0.026 (0.87) | +0.001 (0.03) | +0.024 (0.66) |
| before 2026-12-02 | 23,889 | 19 | +0.031 (0.97) | +0.022 (0.92) | +0.001 (0.04) |
| ARENA, from 2026-12-02 | 10,922 | 17 | +0.024 (0.74) | −0.008 (−0.40) | +0.025 (0.67) |
| longs only | 18,071 | 36 | +0.010 (0.46) | **+0.050 (2.81)** | −0.022 (−0.94) |
| shorts only | 16,740 | 36 | −0.020 (−0.80) | −0.009 (−0.49) | −0.001 (−0.03) |
| Graveyard-journal lots dropped | 22,184 | 36 | +0.026 (1.00) | +0.006 (0.28) | +0.014 (0.54) |
| Graveyard-journal lots only | 12,627 | 36 | +0.024 (0.84) | +0.030 (1.45) | +0.014 (0.48) |
| entries from 15:00 dropped | 34,505 | 36 | +0.027 (1.19) | +0.007 (0.45) | +0.012 (0.52) |
| truncated labels dropped | 34,371 | 36 | +0.025 (1.11) | +0.005 (0.35) | +0.010 (0.43) |
| stale labels dropped | 34,801 | 36 | +0.028 (1.24) | +0.008 (0.52) | +0.013 (0.53) |
| two early-close sessions dropped | 33,843 | 34 | +0.030 (1.30) | +0.003 (0.21) | +0.013 (0.56) |
| 77 split-repaired lots dropped | 34,734 | 36 | +0.028 (1.24) | +0.008 (0.52) | +0.013 (0.53) |
| first lot per symbol-day-side | 20,694 | 36 | +0.029 (1.27) | +0.010 (0.65) | +0.016 (0.60) |
| last fold (one session) dropped | 34,515 | 35 | +0.025 (1.09) | +0.005 (0.34) | +0.008 (0.32) |

- No cut lifts P1 or the bridge to t 2. The FAIL is not an artefact of late entries, truncation, the split repair,
  the Graveyard, or one half of the window.
- By account, P1 runs from −0.065 (Testing C, t −1.08) to +0.096 (Testing E, t 1.76); no account reaches t 2.
- The one cell above t 2 is longs only on the SPY-adjusted move: +0.050, t 2.81, 24 of 36 sessions, +0.045 w/o
  best session, +0.041 w/o best 2, +0.052 before ARENA and +0.047 after. It does not reach money: inside longs
  `mhat60` vs LR8 R is −0.022 (t −0.94), the top-decile gap in the adjusted move is +0.008 ATR (t 0.73), and the
  long top decile books −0.152R per lot (−0.173 w/o best day, day-clustered t −2.73, best-day share n/a). It is one
  of about 50 post-hoc cells. I record it so it is not found later and taken for news.

## 4. (d) Market-drift and "volatile names" confound

Per-session Spearman, 36 sessions:

| relation | mean | day t |
|---|---|---|
| realised move60_atr vs side x SPY's same 60 minutes | +0.365 | 12.9 |
| `mhat60` vs side x SPY's same 60 minutes | +0.011 | 0.27 |
| `mhat60` vs side x SPY-vs-open at entry (a feature) | +0.113 | 2.85 |
| realised move60_atr vs side x SPY-vs-open at entry | +0.003 | 0.15 |
| `mhat60` vs side x stock's move from the open at entry | +0.055 | 1.70 |
| realised move60_atr vs the same | +0.007 | 0.48 |
| P1 after removing side and side x SPY from both, inside each session | +0.019 | 1.41 |
| paired P1 − R1 | +0.020 | 0.91 |

- The market moves the label a lot (+0.365) and the score cannot foresee the market's next hour (+0.011). The model
  leans on "the market has gone my way since the open" (+0.113), and that had no relation to the next hour's move
  (+0.003). So the score carries a market-continuation bet that paid nothing out of sample.
- The session-by-session gap between P1 and R1 tracks how the top decile's long tilt lined up with SPY that hour
  (rank correlation +0.62 over 36 sessions). The big P1 sessions are market luck, which is why the per-session
  spread of P1 (sd 0.134) is three to four times that of a random score (about 0.04).
- That same fact makes the random-score range a poor yardstick. `mhat60`'s mean (+0.0275) is above all 1,000 of my
  random scores (95% of them fall in −0.011..+0.012), also when the random score is held constant per
  symbol-day-side. It still has day t 1.24. Other structured scores land as far away on the other side:
  M6 −0.028 (A) and +0.012 (B, different shuffle), B4 −0.032, B5 −0.035, B1 −0.017. A fitted score's noise band on
  this sample is about ±0.03, as A's concern 1 says.
- The drop from P1 to R1 is not itself established (paired t 0.91). See corrected wording 2.

Does the model just rank volatile or wide-stop names? No, and A's description of this is wrong in one word:

| `mhat60` group (within session) | LR8 cost, R | stop / ATR (median) | prior ATR % (median) | mean \|move60\| ATR | move60_atr | LR8 R |
|---|---|---|---|---|---|---|
| top decile by signed score | 0.041 | 0.259 | 5.13 | 0.137 | +0.001 | −0.067 |
| bottom decile by signed score | 0.051 | 0.269 | 3.86 | 0.164 | −0.029 | −0.193 |
| top decile by \|score\| | 0.049 | 0.264 | 3.94 | 0.155 | −0.013 | −0.149 |
| bottom decile by \|score\| | 0.042 | 0.263 | 5.14 | 0.135 | −0.012 | −0.091 |

- Signed score vs LR8 cost: −0.020 (t −0.81). Top decile's cost minus the rest: −0.001R (t −0.54). The score does
  not rank costs.
- \|score\| vs LR8 cost: +0.062 (t 2.83). \|score\| vs stop width in ATR: +0.016 (t 0.67). \|score\| vs prior ATR %:
  **−0.105 (t −5.20)**. Large predictions sit on LOWER-ATR% names with the same stop width and slightly higher
  cost in R, entered earlier in the day (\|score\| vs minutes from open −0.116, t −2.86).
- \|score\| vs LR8 R: −0.015 (t −0.75). Top decile by \|score\| minus the rest: −0.053R (t −1.06). "Big predictions
  lose more" is not established.

## 5. (e) Economic size: is the ranked difference bigger than costs?

All per lot, OOS, Live. Mean LR8 cost = 0.042R (median 0.028R) = 0.010 ATR. Median stop = 0.26 ATR.

| top decile by `mhat60` (3,500 lots) | top avg | w/o best day | w/o top 2 days | best-day share | day-clustered t | gap vs rest (t) | gap bootstrap 95% |
|---|---|---|---|---|---|---|---|
| move60, ATR | +0.001 | −0.005 | −0.010 | above 100% (total +3.7 ATR) | 0.29 | +0.018 (1.88) | −0.000..+0.037 |
| move60, R units, no costs | −0.007 | −0.028 | −0.049 | n/a (total < 0) | 0.06 | +0.060 (1.54) | −0.012..+0.137 |
| move60, R units clipped ±3, no costs | +0.002 | −0.018 | −0.039 | above 100% | 0.29 | +0.063 (1.75) | −0.004..+0.132 |
| realised gross R | −0.027 | −0.054 | −0.084 | n/a | −0.66 | +0.039 (0.80) | −0.050..+0.137 |
| realised LR8 R | −0.067 | −0.095 | −0.126 | n/a | −1.57 | +0.040 (0.81) | −0.055..+0.137 |
| LR8 cost | 0.041 | | | | | −0.001 (−0.54) | |

- The model's best tenth of lots has an average signed move of **about zero before costs** (−0.007R, or +0.002R
  clipped) against a cost of 0.041R. The pre-cost move would have to be twenty times larger just to pay the cost.
  Without its best session it is negative in every unit.
- The gap to the rest (+0.06R before costs) is about 1.4 costs in size, but a gap is not income: the rest of the
  lots lose, and the top decile merely loses less. Its interval includes zero in every unit.
- Post-hoc, top decile minus BOTTOM decile: +0.029 ATR (t 1.96), +0.117R clipped (t 1.97), realised LR8 R +0.136R
  (t 1.63; +0.105 w/o best session, +0.072 w/o best 2; positive in 19 of 36 sessions). This is the largest spread I
  could find. It comes from the bottom decile being bad (−0.193R), not from the top being good, it is not
  significant, and it was not registered.
- C's oracle reproduces: ranking by the true move60_atr, the top decile books +0.760R after costs (+0.748 w/o best
  day, best-day share 9%, gap +0.949R, t 22.0). C's noise model puts break-even near a rank correlation of +0.14.
  My 95% interval for P1 tops out at +0.073. So a score good enough to pay is excluded by this sample, even though
  a small positive one is not.

## 6. (f) One verdict per claim

| # | claim | verdict | deciding number |
|---|---|---|---|
| 1 | Registered verdict FAIL: P1 +0.027, t 1.24 vs 2.22 needed (A, B) | **holds** | +0.0275, t 1.236, p 0.112; bootstrap −0.015..+0.071; 19 of 36 sessions; +0.011 (t 0.55) w/o best 2 |
| 2 | Holm: none of P1, P2, P3 rejected | **holds** | smallest p 0.053 (P2) vs 0.0167 |
| 3 | R1 fails (+0.008, t 0.51) | **holds** | +0.0078, t 0.51; −0.000 w/o best 2 |
| 4 | "What little there is disappears once the market's move is taken out" (A); "shrinks by about 70%" (B) | **weakened** | paired P1 − R1 +0.020, t 0.91; partialled version +0.019, t 1.41; longs-only adjusted +0.050, t 2.81 |
| 5 | Bridge: 0 of 5 items; `mhat60` no better than v0 `r_hat` on R | **holds** | +0.013 (t 0.53); paired −0.003 (t −0.12); top decile −0.067R, −0.095 w/o best day, day t −1.57 |
| 6 | M4 reproduces v0 (+0.0153) | **holds** from the score file; the fit itself I did not re-run (B did) | +0.0153, t 0.59 |
| 7 | The score ranks the SIZE of the move (+0.068, t 4.46); KQ-01 re-found, not lift | **holds** | +0.068, t 4.46, 27 of 36 sessions, t 4.01 w/o best 2 |
| 8 | "Big predicted moves in either direction mark volatile lots, and those lose more" (A, calibration) | **refuted** on "volatile", **weakened** on "lose more" | \|score\| vs prior ATR % −0.105 (t −5.20); top-\|score\| decile vs rest −0.053R (t −1.06) |
| 9 | "Pooled, the highest predicted decile has the WORST realised move (−0.041 ATR) and R (−0.229)" (A) | **weakened** | 46% of that decile's lots come from 3 sessions; its day-clustered t on R is −0.41; against its own sessions' averages it is −0.014R and +0.001 ATR |
| 10 | "The average lot moves against its side after entry" (A, B, C): move60 −0.019 ATR, day t −2.67 | **holds** as a number for the window, **weakened** as a general statement | before ARENA −0.027 (t −3.03); ARENA −0.002 (t −0.26); difference t 2.58, p 0.016 |
| 11 | "That holds on both sides" (C summary) | **weakened** | OOS longs −0.014 (t −1.59), SPY-adjusted −0.004 (t −0.45); shorts −0.025 (t −1.63), SPY-adjusted −0.028 (t −2.85) |
| 12 | "The entry itself is slightly adverse on average; geometry is not what hides an edge" (A, what is worth keeping) | **weakened** | the move is measured from the paper fill, so entry slippage is inside it and cannot be separated (for scale, the whole LR8 round-trip cost is 0.010 ATR against the −0.019); geometry share interval −11%..+35%; no test of "geometry hides an edge" was registered |
| 13 | "Of the average LR8 R, about 54% is direction, 11% geometry, 35% cost" (C) | **weakened** | session-bootstrap 95%: direction 23%..77%, geometry −11%..+35%, cost 26%..49%; OOS 62 / 5 / 33; ARENA sessions 12 / 12 / 76 |
| 14 | "The 60-minute move explains about a third of realised R" (C) | **holds** | per-session Spearman +0.642 (t 55), range 0.48..0.78, OOS |
| 15 | "A perfect move60 forecast would book +0.76R in its top decile" (C) | **holds** as an upper bound that uses the future | +0.760R, +0.748 w/o best day, best-day share 9% |
| 16 | "A score needs a rank correlation of about +0.14 before its top decile turns positive after costs" (C, in the summary) | **unverified** | post-hoc noise model that assumes the score's errors are unrelated to stop / target geometry; I did not re-run it |
| 17 | "Under ARENA the 60-minute move is flat" (C) | **weakened** | 60 min −0.002 (t −0.26), but 30 min −0.007 (t −2.73); 17 sessions; LR8 R still −0.054 (t −1.76) |
| 18 | "SPY-adjusting changes nothing material; the negative drift is stock-level" (C) | **holds** for all lots and shorts, not for longs (see 11) | OOS −0.019 → −0.015 ATR (t −3.13) |
| 19 | "The split repair does not change the verdict" (B, A) | **holds** | 77 repaired lots dropped: +0.0276, t 1.24 |
| 20 | "P1 is similar before and after ARENA" (A, B) | **holds** | +0.031 (t 0.97) / +0.024 (t 0.74) |
| 21 | "M6 is outside the random range; the honest noise band for a fitted score is at least ±0.03" (A) | **holds**; the registered check "M6 must sit inside the random range" was the wrong yardstick | A's M6 −0.028, B's M6 +0.012 (same recipe, different shuffle); B4 −0.032, B5 −0.035 |
| 22 | "11 configurations run, nothing else fitted" (A) | **holds** for A's script; the run as a whole has 1 extra fit (B) | `replicate_b.py` line 168 |
| 23 | B's recomputed targets match the builder's exactly | **unverified** (not my lens; I did not rebuild labels) | — |
| 24 | C's top-decile gap split (73% target capping, 32% stopped) | **unverified** | conditions on the exit reason, which is an outcome |

Does any write-up claim more than the pass bar allows? No one claims a pass, a signal or a trading change. The
excess is all in the other direction or in side remarks: claims 4, 8, 9, 10-13 and 17 state a mechanism or a
general fact where the data give a point estimate inside noise.

## 7. Corrected wording

1. **Headline (A, B: "The move is not ranked. No lift.").** The verdict word is the registered one. The sentence
   under it should read: "The model did not show that it ranks the 60-minute move: per-session rank correlation
   +0.027, day t 1.24 against 2.22 needed, 95% interval −0.02..+0.07. A small true ranking cannot be ruled out; one
   large enough to pay after costs (about +0.10 or more) can."
2. **Market (A item 2, B section 2).** "The SPY-adjusted check also fails (+0.008, t 0.51). The drop from +0.027 is
   inside noise (paired t 0.91), so this run does not show the raw figure was market drift. Both are
   indistinguishable from zero."
3. **Calibration (A).** Replace the two bullets on the pooled top decile and the inverted U with: "Pooled across
   sessions the highest predicted decile has the lowest realised move (−0.041 ATR) and R (−0.229), but 46% of those
   lots come from three sessions and the decile is no worse than its own sessions' averages (−0.014R, +0.001 ATR).
   The model predicts high on days that turned out bad; it does not invert lot by lot. Large predictions in either
   direction sit on lower-ATR% names entered earlier in the day; their R is not reliably worse (top decile by size
   of prediction vs the rest −0.053R, day t −1.06)."
4. **Descriptive (A "what is worth keeping", C short answer 2, the summaries).** "Over the 36 OOS sessions the
   average lot's 60-minute move, measured from its paper fill (so entry slippage is inside it), was −0.019 ATR
   (day t −2.67), next to an LR8 cost of 0.010 ATR. That is the 19 sessions before ARENA (−0.027, t −3.03); in the
   17 ARENA sessions it is −0.002 (t −0.26) at 60 minutes and −0.007 (t −2.73) at 30. Shorts carry it once SPY is
   removed (−0.028, t −2.85); longs do not (−0.004, t −0.45). Descriptive only; it says nothing about why."
   Drop "geometry is not what hides an edge".
5. **Decomposition (C).** "Of the average LR8 R of −0.139 per lot, roughly half is the 60-minute move measured from
   the fill, a third is LR8 cost and the rest is stop / target / exit timing. The split is loose: direction
   23%..77%, geometry −11%..+35% (session bootstrap), and in the 17 ARENA sessions cost is the largest part
   (76%)."
6. **ARENA (C).** "Under ARENA (17 sessions) the 60-minute move is near zero (−0.002 ATR, t −0.26); the 30-minute
   move is still negative (−0.007, t −2.73)."
7. **Break-even (summary of C).** Add the label: "post-hoc noise model, not pre-registered, decides nothing".

## 8. What I could not break, and what is left

- The FAIL. Nothing I removed, split or re-weighted moves P1, R1 or the bridge to their bars.
- The economic reading is stronger than the statistical one: even taking the point estimate at face value, the
  model's best tenth of lots moves about 0.00R before costs against a 0.04R cost.
- Worth a forward look in KM-09, as an observation and not a proposal: the bottom decile by `mhat60` (−0.193R,
  −0.029 ATR) is where the top-minus-bottom spread comes from. It is not significant here (t 1.6-2.0, post-hoc).
  Turning it into "skip the low scores" would be a live filter from a short sample (rule 26 STOP2 (2): 0 of 31
  passed, 8 of 31 worse, −58.2R, research/crunch/w4_conditions/RESULTS.md) and needs the owner first.
- Limits: 36 sessions, one market stretch, paper fills, one rule change inside the window, scores taken from
  analyst A's file (B's independent fit agrees on P1 to four decimals).
