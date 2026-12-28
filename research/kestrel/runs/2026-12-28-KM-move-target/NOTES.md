Educational only — not financial advice

# KM-01 — Kestrel-M v1 "predict the move, not R" (2026-12-28)

**Verdict: FAIL.** The entry features did not show that they rank the signed 60-minute move after entry:
per-session rank correlation +0.027, day t 1.24 against 2.22 needed. Nothing carries to realised R (0 of 5 bridge
items). "No lift" on a second target that has no stop / target geometry in it. Research only, report-only.

## 1. The question
Kestrel-M v0 (2026-12-26) found that MCF's entry-time features do not rank a lot's R after costs. R is the move seen
through a stop, a target and costs. Does the same feature set rank the stock's signed move 30 / 60 minutes after
entry (in prior-day ATR units) on the same lots, and if so does that reach realised R?

## 2. What was done
- **Source: Live** lots only (paper fills, ten journals incl. Graveyard as data, identical signals once), R on the
  LR8 cost basis, plus cached Alpaca SIP 5-minute bars. Labels are returns measured on bars. No simulator.
- 47,822 lots, 306 setups, 57 sessions 2026-10-06..12-24. **Out of sample (OOS): 36 sessions 2026-11-04..12-24,
  34,811 lots**, 8 walk-forward folds by session date (v0's folds and rows). OOS avg R −0.128 per lot.
- Same 30 features + family code, same model and settings as v0. The only change is the target.
- **Rule-change context:** ARENA from session 2026-12-02 (1R = 0.125% of equity, −2R per-setup stop everywhere,
  −20R halt, SHOCK-V, cost filter 0.15R) sits inside the OOS window (19 sessions before, 17 after). LR8 costs
  effective 2026-11-12; the LR8 basis is applied to every row.
- No session after 2026-12-24 was read (kept for the forward re-score, KM-09). The locked block was not read.
- Pre-registration: `PREREG.md` (commit 6a5593e), pushed before any score existed.
- **Post-registration correction (builder, before any score):** the cached bars are split-adjusted as of the pull
  date and the journal fills are not. 195 lots (0.41%; 17 symbols; 77 in OOS) were off basis by the split ratio and
  were put back on the journal basis. With the literal unrepaired labels the result is the same (+0.028, t 1.27;
  also trained on them +0.030, t 1.36). With those lots dropped from scoring: +0.028, t 1.24.

## 3. Results (Live, OOS 36 sessions, 34,811 lots)

### Does the score rank the move? (per-session Spearman; day t = t over the 36 session values)
| test | needed | result | pass |
|---|---|---|---|
| **P1 (primary): 60-min model vs 60-min move (ATR)** | day t ≥ 2.22 | **+0.027, t 1.24**, p 0.112; 95% interval −0.02..+0.07; 19 of 36 sessions > 0; +0.011 (t 0.55) w/o best 2 sessions | **no** |
| P2: 30-min model vs 30-min move | Holm, t ≥ 2.22 | +0.031, t 1.66, p 0.053 | no |
| P3: R-unit model vs 60-min move in R units | Holm | +0.021, t 0.96 | no |
| R1: 60-min model vs SPY-adjusted move | t ≥ 2.0 | +0.008, t 0.51 | no |

| score vs the 60-min move | per-session Spearman | day t |
|---|---|---|
| **v1 60-min move model (M2)** | +0.027 | 1.24 |
| v1 without the setup-form features (M5, diagnostic) | −0.005 | −0.25 |
| setup's own prior average move (B1) | −0.017 | −0.91 |
| v0 R model used as a move score (B3) | +0.002 | 0.08 |
| setup running avg R / shrunk avg R (B4 / B5) | −0.032 / −0.035 | −2.02 / −1.99 |
| random, 20 seeds (range) | −0.011..+0.013 | −2.20..+2.41 |

- Top 10% of lots by the score each session vs the rest: +0.018 ATR (t 1.88; +0.014 w/o best session). The top
  decile's own average move is +0.001 ATR (−0.005 w/o best day, −0.010 w/o top 2 days, day-clustered t 0.29; its
  best session is larger than the whole total). In R units before costs it is about 0.00R against a 0.04R cost.
- The score ranks the **size** of the move: |score| vs |move| +0.068, t 4.46. That is the known direction-free
  result (KQ-01), not new lift.
- Longs only +0.010 (t 0.46); shorts only −0.020 (t −0.80). Before ARENA +0.031 (t 0.97); from ARENA +0.024 (t 0.74).
- Power: this sample would see a true rank correlation of about +0.07 or more 80% of the time. A small true
  ranking is not ruled out; one large enough to pay after costs (about +0.10 or more) is.

### Bridge to realised LR8 R — 0 of 5 items hold
| score | Spearman vs R (t) | top-decile − rest gap (t) | top-decile avg R | avg R w/o best day | w/o top 2 days | best-day share | day-clustered t |
|---|---|---|---|---|---|---|---|
| **v1 60-min move model** | +0.013 (0.53) | +0.040R (0.81); +0.018 w/o best | −0.067 | −0.095 | −0.126 | n/a (total −236R) | −1.57 |
| v1 30-min move model | +0.025 (1.29) | +0.038R (0.81) | −0.098 | −0.143 | −0.160 | n/a (total −341R) | −1.56 |
| v1 R-unit move model | +0.009 (0.43) | +0.004R (0.11) | −0.137 | −0.154 | −0.174 | n/a (total −479R) | −2.33 |
| v0 R model, re-fit (M4) | +0.015 (0.59) | +0.003R (0.05) | −0.068 | −0.101 | −0.126 | n/a (total −236R) | −1.99 |
| setup running avg R (B4) | +0.002 (0.12) | −0.048R (−1.01) | −0.150 | −0.197 | −0.221 | n/a (total −581R) | −3.11 |
| shrunk avg R (B5) | +0.001 (0.06) | −0.017R (−0.28) | −0.124 | −0.179 | −0.200 | n/a (total −493R) | −2.11 |
| random, 20 seeds | −0.012..+0.009 | −0.018..+0.033 | −0.143..−0.098 | −0.157..−0.110 | | | −4.90..−2.46 |

- v1 vs v0 on R, paired: −0.003 (t −0.12). v1 vs B4 / B5: +0.010 (t 0.33) / +0.011 (t 0.35). Every top decile
  loses money after costs.
- M4 reproduces v0 exactly (+0.0153 vs +0.0153), so the pipeline is v0's.
- Calibration: predictions span −0.14..+0.09 ATR; realised moves stay between −0.04 and 0.00 ATR in every decile.

## 4. Anatomy of move vs R (analyst C; description of labels, no model)
- R is the move, squeezed at both ends: per-session Spearman of LR8 R on the 60-minute move +0.64 (range
  0.48..0.78), about a third of R's variance. The stop caps the left tail, the target caps the right.
- Ceiling (uses the future, an upper bound only): ranking lots by their TRUE 60-minute move, the top decile books
  +0.76R per lot after LR8 costs (+0.748 w/o best day, best-day share 9%, day t +19.3), against +1.40R for ranking
  by R itself. The bridge from move to R is open; what is missing is a score that ranks the move.
- Of the average LR8 R of −0.139 per lot (all 57 sessions), roughly half is the 60-minute move measured from the
  fill, a third is LR8 cost and the rest stop / target / exit timing. The split is loose (direction 23%..77%,
  geometry −11%..+35%), and about half of the "direction" part is entry slip (section 5).
- The average 60-minute move from the paper fill was −0.019 ATR OOS (day t −2.67, −0.022 w/o best day): −0.027
  (t −3.03) in the 19 OOS sessions before ARENA, −0.002 (t −0.26) in the 17 ARENA sessions (30-minute move still
  −0.007, t −2.73). Different lot mix; a description, not evidence that a rule fixed direction.
- Post-hoc reading aid (noise model, not registered, decides nothing): a score would need a rank correlation with
  the move near +0.14 before its top decile turns positive after costs.

## 5. What the skeptics confirmed and broke
Two skeptics (leak / label lens: `SKEPTIC_LEAK.md`; statistics lens: `SKEPTIC_STATS.md`). Both ran; the FAIL stands.

**Confirmed**
- An independent re-fit matches analyst A's scores exactly; analyst B's blind replication matches P1 to four
  decimals and rebuilt every label from the bars with zero difference.
- No leak: no feature removes more than 0.03 (largest +0.010, `spy_vs_open`); features are point in time on
  47,822 of 47,822 lots; missingness carries nothing; no train / test contamination across the purge.
- Overlapping lots do not drive it (one lot per symbol-session-30-min bucket: +0.030, t 1.41).
- Session clustering is the right error unit: the same pooled rank slope has t 4.63 treating lots as independent,
  3.62 clustered by symbol-day and 0.94 clustered by session.

**Corrected (the skeptic's wording wins)**
- "The average lot moves against its side after entry" is weakened. The label starts at the paper fill and holds
  an entry slip of 0.010 ATR (about 0.04R, day t −18.8) that is given back by the next 5-minute bar open. Measured
  from that bar open the 60-minute move is −0.009 ATR, day t −0.54: not distinguishable from zero. Shorts carry
  what is left once SPY is removed (−0.028, t −2.85); longs do not (−0.004, t −0.45).
- The small positive in P1 is partly a forecast of the entry cost: `spread_bps` "ranks" the registered move at
  t −2.98 and the move measured after the fill at t −0.10. On the re-based label P1 is +0.023, t 1.02.
- P1's point estimate is not stable (refuted as a stable reading): blanking one feature (`dist_vwap_atr`, wrong on
  the 195 split lots in v0 and v1 alike) on 0.4% of rows and re-fitting gives +0.016, t 0.71; analyst B's first run
  without 35 SPY lots gave +0.021, t 1.00.
- "The market explains it" is not shown either: the drop from +0.027 to the SPY-adjusted +0.008 is inside noise
  (paired t 0.91). Both are indistinguishable from zero.
- "Big predictions mark volatile lots that lose more" is refuted on "volatile" (large predictions sit on LOWER
  ATR% names, t −5.20) and not established on "lose more" (−0.053R, t −1.06). The pooled worst-decile reading
  (−0.229R) is three sessions (46% of its lots), not a lot-by-lot inversion.

**Where analysts A and B differ: the null fit (M6)**
- A's shuffled-label fit scored −0.028 (outside the random range); B's, same recipe with a different shuffle,
  +0.012 (inside). Neither is wrong: one draw is not a null. The leak skeptic ran 30 shuffles (post-hoc): mean
  −0.004, sd 0.011, range −0.029..+0.022. A's draw is a tail value, and the real fit (+0.027) is above all 30.
- So the fit is probably not pure fitting noise. It still does not generalise across sessions (day t 1.24), which
  is the registered test. The statistics skeptic adds that other structured scores land as far out on the other
  side (B4 −0.032, B5 −0.035), so about ±0.03 is still a fair band for a score built from setup records.
- Everything else A and B report agrees to the digit shown.

**Unverified**
- Whether paper fills behave like real fills for a move label: 3.9% of fills lie outside the traded range of
  their own 5-minute bar; there is no real-fill sample to compare.
- C's +0.14 break-even (post-hoc noise model) and C's exit-reason split of the top-decile gap (conditions on the
  outcome).

**Recorded so it is not later taken for news (post-hoc, about 50 cells looked at):** longs only on the SPY-adjusted
move +0.050 (t 2.81), which does not reach R (−0.022, t −0.94; long top decile −0.152R, −0.173 w/o best day,
day-clustered t −2.73, best-day share n/a); top-minus-bottom decile on LR8 R +0.136R (t 1.63; +0.105 w/o best
session), driven by a weak bottom decile (−0.193R); `log_price` alone vs the re-based move t −3.45.

## 6. Configurations
- **Registered: 11** (6 model fits M1-M6 + 5 baselines B1-B5; random = 20 seeds as a range). **Run: all 11**,
  nothing tuned, every one reported above or in `ANALYST_A.md`.
- **Post-hoc fits, labelled, deciding nothing: 34.** Analyst B: 1 (M2 trained on the unrepaired label). Leak
  skeptic: 3 walk-forward fits (re-based label, purge 5, `dist_vwap_atr` blanked on split lots) + 30
  shuffled-label fits. Analyst B also ran its replication twice (first run dropped 35 SPY lots by a bug; both
  reported). Analyst C and the statistics skeptic fitted nothing.
- The gap decomposition was registered to run only if P1 passed, so it decides nothing.

## 7. Limits
- 36 OOS sessions, one market stretch, 8 folds (the last is one session); ARENA changes the lot mix mid-window.
- Paper fills; the label starts at the paper fill; 5-minute closes (median horizon 58.7 minutes).
- Lots are a selected sample (only moments a setup fired) and overlap within a session.
- The setup-form features are R-based; `fam_code` picks its top-40 families over the whole dataset (6 families,
  2,094 OOS rows; it cannot be helping, permuting it raises P1).

## 8. Verdict: FAIL
P1 does not pass, so by the registered bar the move is not ranked. Honest reading: v0's result holds on a
geometry-free target. MCF's entry-time features tell how BIG the next hour is, not which WAY.

## 9. What next (hopeful, not inflated)
- The raw material is there: the spread between lots is large next to costs (best tenth of true moves +0.76R,
  cost 0.04R), and the move converts to R in an orderly way. The gap is a direction read, and these 30 features
  do not hold one. New information is the route, not a new model on the same columns.
- Clean the label before the next fit: start it at the first bar open after entry, take the market out, drop the
  cost-tied features, fix `dist_vwap_atr` (KM-12).
- Settle the three post-hoc cells forward, once, with no refit (KM-11, alongside KM-09).
- Give every future fitted score a many-seed null and session-clustered errors from one shared helper (KM-13).
- Look from the label side for inputs the 30 features lack: what the best and worst true moves share at entry
  (KM-14).
- Files: `PREREG.md`, `BUILD_CHECKS.md`, `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `SKEPTIC_LEAK.md`,
  `SKEPTIC_STATS.md`, `PROPOSALS.md`, `results/`; model files `research/kestrel/model/v1_*`, `V1_RESULTS.md`.

Report only. No order, filter, gate, exit, size, setup or config change follows from this run.
