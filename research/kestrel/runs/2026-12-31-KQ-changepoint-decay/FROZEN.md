Educational only — not financial advice

# KQ-07 FROZEN — detectors, thresholds and the run order, fixed before the single HOLDOUT run

Every number here: **Live** (paper run 1 closed lots), R after **LR8** costs, arena setup x active session, **DEV
sessions only (idx 0..39, 2026-10-06..12-01, all before ARENA 12-02)**; Block S = redraws of those 40 sessions for 42
surviving setups. No row of idx >= 40 has been read by any analyst script or by the integrator at the time of this file.
Rule changes inside DEV (none is "decay"): −2R latch in testing 10-20 / off 10-23, cost filter 10-30, LR8 booked 11-12,
half-size lots 11-17, EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23.
**Count so far: 20 configurations scored on DEV; 47 scored runs; 146 calibrated thresholds (+20 reverse transfer);
0 HOLDOUT statistics.** Report-only: an alarm is a mark on a chart, never a verdict on a setup.

## 1. Failures and limits first (known before the HOLDOUT is opened)
1. **Bar (a) can already be read, and it is a FAIL.** Bar (a) is a Block S (redrawn DEV) quantity and does not depend
   on the HOLDOUT. Pair picked on SELECT worlds (`results/select.csv`): best baseline **B-ROLL10** (RMD20 12.92), best
   outside configuration **A-PH-d025** (13.38). On EVAL worlds, −0.40R step at session 26, matched 10% false-alarm
   rate: Delta = 12.90 − 13.34 = **−0.44 active sessions (95% over series −0.68 to −0.22)**: the rolling mean is
   faster on 30 of 42 series. At −0.60R: −0.61 (−0.89 to −0.34). Ramp +0.20 (−0.03 to 0.41); late step +0.30 (0.07 to
   0.52). Without 11-25: −0.31 (−0.63 to 0.01). By the PREREG verdict table the run's verdict is FAIL whatever bar (b)
   says. The HOLDOUT is still run once, as registered, because bar (b) and the alarm tables are part of the answer.
2. **The winning baseline is a level rule.** B-ROLL10 holds 10% only at a true +0.10R edge (27% at 0, 56% at −0.10R) and
   its date transfer is 5.8% / 15.4% (factor 2.7, outside the registered factor 2). Against the like-for-like anchor
   B-ROLLZ10 (a change rule) the best outside configuration is +1.15 sessions faster (1.09 to 1.21): about 1 session,
   still under the 2.0 of bar (a).
3. **Small drops are invisible to all 20 configurations** (−0.05 / −0.10 / −0.20R caught within 20 active sessions in
   3-13% / 4-18% / 10-33% of worlds at a 10% false-alarm rate): below what this record length can show for any method
   (single-setup minimum detectable drop 0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; −0.10R needs 302 sessions).
4. **Bar (b) is expected to read INFRA**: about 0.9 chance alarms per configuration on 267 monitored HOLDOUT
   setup-sessions; 8 are needed; minimum detectable gap 0.29R at 8 alarms.
5. The HOLDOUT code paths of the three alarm scripts have never run on idx >= 40 (only on DEV rows with shifted bands
   or a made-up panel). A crash is resumed from the failed step with the same frozen inputs and reported.

## 2. Cross-check of the three independent calibrations (`code/int_freeze.py` -> `results/crosscheck.json`)
| Check (PREREG 8 tolerance) | Result |
|---|---|
| World builder: 5 series x worlds 0..4, t1..t5 and sum of t1..60 (1e-9) | A = B = C, max difference 0.0 (25 rows each) |
| Anchor B-ROLLZ10, X1, 10%: CAL threshold (within 1%) | A 3.011043, B 3.011043, C 3.01104 (spread 0.0001%) |
| Anchor CONFIRM false-alarm rate (within 0.5 points) | A 9.875%, B 9.875%, C 9.875% (spread 0.00 points) |
| Anchor at 5% / 20% and on X2 (A vs C) | thresholds equal to 6 digits; rates equal |
| Anchor per-series RMD20, all plants and world sets (3,570-3,612 rows per pair) | max difference 0.0005 sessions (file rounding); valid-world counts equal |
| C's own copy of A-CUS-S-k025 vs A (10%) | threshold 5.907451 = 5.907451; per-series RMD20 max difference 0.0005 |
| C's own copy of B-BOC-l60-L10 vs B (10%) | threshold 0.469002 = 0.469002; per-series RMD20 difference 0.0 |
| B's re-threshold of its primary to C's as-is rates (`results/b_asis_rethreshold.csv`) | 0.246025 / 0.620239, RMD20 12.05 / 17.97 = C's copy exactly |
| A's curve at the as-is rates (`a_asis_curve.csv`, 32% / 33% and 5%) | RMD20 9.44 / 9.31 and 15.30, bracketing C's copy 9.39 and 15.32 |
**The three calibrations agree; no disagreement to reconcile.** All 20 configurations are matchable at 10% on X1 (CONFIRM
9.72-10.03%) and none is uneven on X1 (largest per-series p90 21%, B-CUM; B-CUM is uneven on X2, 32%).

**DEV-only check.** `a_core.load_dev` cuts at idx 39 and asserts date <= 2026-12-01 and `arena_era == 0`;
`b_core.load_panel` cuts at `through_idx()` = 39 unless `KQ07_UNLOCK_HOLDOUT=1` and asserts it; `c_core.load_panel`
raises on idx > 39 unless `KQ07_ALLOW_HOLDOUT=1`. Neither variable was set in any analyst run; no `a_holdout_run.json`,
`alarms_B_full.csv` or `c_alarm_dates_full.csv` exists; every alarm file holds band = DEV only; worlds draw
`integers(0, 40)`. The threshold files carry `dev_end_idx` 39 and the panel hash of `data/hashes.json`.

## 3. Frozen thresholds (alarm = statistic >= threshold on a monitored session: t >= 16 and cumulative lots >= 30)
CAL worlds 0..1999, e0 = +0.10R, `numpy.quantile(M, 1 − alpha, method="higher")`. X3 uses the X1 threshold. Files:
`results/thresholds_A|B|C.csv` and `.json` (sha256 in `results/frozen_hashes.json`). The HOLDOUT run uses alpha 10%.

| Config | Analyst | X1 10% | X2 10% | X1 5% / 20% | X2 5% / 20% | CONFIRM rate X1 / X2 | per-series p90 X1 / X2 |
|---|---|---|---|---|---|---|---|
| A-CUS-F-k025 | A | 9.37105 | 9.28046 | 12.848 / 6.3834 | 12.537 / 6.3624 | 9.83% / 9.92% | 14% / 14% |
| A-CUS-F-k050 | A | 5.85307 | 5.85609 | 8.2975 / 4.007 | 8.1134 / 4.0375 | 9.92% / 10.00% | 16% / 16% |
| **A-CUS-S-k025** (family primary) | A | 5.90745 | 5.8718 | 7.1072 / 4.7445 | 6.9976 / 4.7043 | 9.91% / 9.90% | 15% / 15% |
| A-CUS-S-k050 | A | 3.85357 | 3.842 | 4.6621 / 3.0852 | 4.6078 / 3.0779 | 9.90% / 9.97% | 17% / 18% |
| A-PH-d025 (picked outside, bar a) | A | 5.64263 | 5.60506 | 6.6745 / 4.5975 | 6.5689 / 4.5558 | 9.81% / 9.86% | 14% / 13% |
| A-PH-d050 | A | 3.61465 | 3.58872 | 4.2879 / 2.9453 | 4.2232 / 2.9258 | 9.92% / 9.99% | 16% / 17% |
| B-BOC-l20-L10 | B | 0.772342 | 0.779568 | 0.85877 / 0.65642 | 0.85928 / 0.66877 | 9.96% / 10.00% | 18% / 18% |
| B-BOC-l20-L5 | B | 0.553858 | 0.567315 | 0.65882 / 0.44091 | 0.66311 / 0.45849 | 9.80% / 10.06% | 19% / 23% |
| **B-BOC-l60-L10** (family primary) | B | 0.469002 | 0.480974 | 0.61794 / 0.32785 | 0.62595 / 0.3422 | 9.98% / 9.92% | 17% / 18% |
| B-BOC-l60-L5 | B | 0.263761 | 0.283026 | 0.37264 / 0.1813 | 0.39008 / 0.19394 | 9.93% / 9.92% | 20% / 22% |
| B-SR-d05 | B | 6.45654 | 6.41098 | 8.0523 / 5.0867 | 7.8936 / 5.073 | 9.87% / 9.92% | 14% / 14% |
| B-SR-d10 | B | 6.98053 | 7.00118 | 9.4145 / 5.166 | 9.1719 / 5.188 | 9.95% / 9.91% | 16% / 15% |
| B-CUM (R units, old rulebook) | C | 32.0309 | 17.472 | 62.461 / 17.458 | 25.245 / 10.396 | 9.74% / 9.99% | 21% / 32% |
| B-FOOT (−day t, old rulebook) | C | 1.01434 | 0.898084 | 1.4945 / 0.42328 | 1.3963 / 0.25009 | 9.72% / 9.75% | 16% / 18% |
| **B-ROLL10** (baseline primary; picked baseline, bar a) | C | 1.93193 | 1.87409 | 2.2456 / 1.565 | 2.1886 / 1.5198 | 9.81% / 9.85% | 14% / 15% |
| B-ROLL20 | C | 1.5164 | 1.46254 | 1.9262 / 1.0761 | 1.857 / 1.0298 | 9.90% / 9.93% | 18% / 17% |
| B-ROLL5 | C | 2.13804 | 2.11985 | 2.3836 / 1.8594 | 2.3737 / 1.8249 | 10.03% / 9.82% | 12% / 13% |
| **B-ROLLZ10** (anchor) | C | 3.01104 | 3.00389 | 3.651 / 2.3871 | 3.5945 / 2.3839 | 9.88% / 9.91% | 15% / 15% |
| B-ROLLZ20 | C | 2.86245 | 2.83044 | 3.5737 / 2.1208 | 3.5156 / 2.1144 | 9.84% / 10.04% | 14% / 14% |
| B-ROLLZ5 | C | 3.0955 | 3.09611 | 3.675 / 2.5394 | 3.6689 / 2.5418 | 9.93% / 10.08% | 18% / 17% |

Detector definitions: PREREG section 4, as coded in `code/a_core.py`, `b_core.py`, `c_core.py` (hash-frozen). Analysts'
readings where PREREG was silent (sd floors 0.10 on running sd, probability clip in the self-starting score, tie rules)
are listed in each ANALYST file and are part of the frozen code.

## 4. What gets what on the HOLDOUT (PREREG 5-7, unchanged)
| Role | Configurations | On the HOLDOUT |
|---|---|---|
| Bar (b), Bonferroni over 2 (p <= 0.025 each) | **A-CUS-S-k025**, **B-BOC-l60-L10** | G, placebo p (1,000 whole-day permutations of idx 43..59), X1 (bar), X2, X3 |
| Comparison only | B-ROLL10, B-ROLLZ10 | G and p on X1, X2, X3; in no bar |
| Alarm lists only | the other 16 | counts by date, `ref_era`, `carry`, chance count; no forward statistic |
| Graveyard (separate, in no bar) | the four above, X1 (+X3 for the two outside primaries) | onset counts only |
12 forward statistics, 2 in a bar. alpha 10%, H = 10 calendar sessions, >= 3 active sessions ahead, <= 3 nearest
controls, one alarm per series per 10 calendar sessions, fire dates idx 43..55 (12-07..12-23), windows cut at idx 59.
Bar (a) pair: `results/select.csv` (B-ROLL10 vs A-PH-d025; picked from SELECT rows only; ties to the id that sorts first).

## 5. The single run: `code/holdout_once.py` (committed with this file; refuses to run if `results/holdout.json` exists)
0. Guards: every file in `results/frozen_hashes.json` is committed and unchanged (git + sha256).
1. `a_alarms.py --holdout-once`; `KQ07_UNLOCK_HOLDOUT=1 b_real.py`; `KQ07_ALLOW_HOLDOUT=1 c_alarms.py --block HOLDOUT`,
   each once. Check: every DEV-band onset equals the committed DEV alarm file (kept as `alarms_<X>_dev.csv`).
2. Placebo files for the scorer (see reading 1 below).
3. `KQ07_ALLOW_HOLDOUT=1 forward_test.py --block HOLDOUT --analyst A | B | C`, unchanged, once each.
4. `results/holdout.json` (grades of bar (a), bar (b), verdict, tables) and `results/alarms_holdout.csv`.
Grading is coded row by row from the PREREG section 6 table (`bar_a`, `grade_one`); when two primaries differ the order
is pass > partial > fail > infra. No re-run with another H, matching rule, alpha or threshold; anything looked at
afterwards is labelled POST HOC and cannot change a grade.

## 6. Integration readings and deviations (all decided before any idx >= 40 row is read)
1. **History onsets are copied into the placebo worlds.** The analysts' placebo files keep onsets at idx >= 43 only
   (PREREG 8), but the scorer applies the `repeat` rule and the "no recent onset" controls rule from whatever onsets it
   is given; the real alarm files carry the whole history. History through idx 42 is identical in every placebo world,
   so each analyst's real onsets at idx 33..42 are copied into all 1,000 worlds before scoring. Without this an onset
   in the ARENA band would silence a 12-07..12-16 alarm in the real record but not in the placebo worlds.
   `forward_test.py` itself is unchanged.
2. `b_real.py` writes `alarms_B_full.csv` / `perm_B_full.parquet` when unlocked; they are copied to the names the scorer
   reads (`alarms_B.csv`, `perm_B.parquet`). The DEV-only files are kept as `alarms_<X>_dev.csv`.
3. `select.csv` is written by the integrator from SELECT rows only; the analysts had already tabled EVAL for their own
   configurations (PREREG asked for the pick before EVAL was read). The SELECT and EVAL orders are the same, and bar (a)
   fails on both, so the order of reading cannot have helped the outside family.
4. Analysts cut at DEV by stage rule, so no HOLDOUT alarm existed before this commit (PREREG 8 had them in the analyst
   files). Code lives in `code/a_*.py`, `b_*.py`, `c_*.py`, not `code/analyst_<x>/`.
5. As-is points: B-ROLL10 "rolling-10 mean <= 0" fires on 89% of setups per 30 sessions = not matchable; 4 of the 6
   re-thresholds exist. At B-CUM's natural 32%: CUSUM RMD20 9.39, BOCPD 12.05, B-CUM 11.50. At B-FOOT's natural 5%:
   CUSUM 15.32, BOCPD 17.97, B-FOOT 18.50 (C's copies, confirmed against B's own run and A's curve).
6. Bar (b) rows that the PREREG table leaves open (e.g. >= 8 alarms, G between −0.10R and −0.03R, p <= 0.20) grade
   "partial" by its partial row; nothing outside the pass row can grade "pass".
7. Not in PREREG, POST HOC, in no bar: analyst items listed in ANALYST_A section 7, ANALYST_B section 7, ANALYST_C
   section 6; `code/int_freeze.py` cross-check tables. No configuration was added: the count stays 20.
