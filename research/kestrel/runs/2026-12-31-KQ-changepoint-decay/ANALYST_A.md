Educational only — not financial advice

# KQ-07 ANALYST A — CUSUM / Page-Hinkley family (Block S + DEV real record)

Source of every number: **Live**, R after **LR8** costs, arena setup x active session, **DEV only** (idx 0..39, 2026-10-06..12-01, all before ARENA 12-02; cut asserted in
`code/a_core.py load_dev`). No HOLDOUT row was read. Rule changes inside DEV (none is "decay"): −2R latch in testing 10-20 / off 10-23, cost filter 10-30, LR8 booked 11-12,
half-size lots 11-17, EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23. Report-only: an alarm is a mark on a chart, never a verdict (floor: 16th active session and 30
lots). **Count: 6 of the 20 configurations scored here (+ my copy of the anchor B-ROLLZ10); 13 of the 47 scored runs (6 x {X1, X2} + X3 for the primary, DEV part only); 36 + 6
EARLY-transfer thresholds of the 146 (+6 reverse); 0 forward statistics (PREREG: A computes none).**
## 1. Failures and limits first
1. **Small drops are invisible to every configuration.** Planted −0.05 / −0.10 / −0.20R: detected within 20 active sessions in 12% / 16-18% / 25-33% of worlds against a 10%
   false-alarm rate; median delay "more than 20". This is below what this record length can show for any method (single-setup minimum detectable drop 0.39R at 20 sessions /
   0.32R at 30 / 0.26R at 45; −0.10R needs 302 sessions) — not a detector failure, and not evidence that small decay is absent.
2. **Even at −0.40R the tool is slow.** Best of my six: detected within 10 sessions in 38% of worlds, within 20 in 65-66%; median delay 14 active sessions (IQR 8 to "more than
   20"), about 24 calendar sessions.
3. **The edge over a rolling mean is about 1 session, not 2.** Against my own copy of the anchor (B-ROLLZ10) at the same 10% false-alarm rate, −0.40R step at session 26, EVAL
   worlds: A-PH-d025 **+1.15** active sessions (95% over series 1.09..1.21), A-CUS-S-k025 **+1.07** (0.99..1.14). That is under the 2.0 of bar (a) "pass" before the best of
   the 8 baselines is even picked (the anchor is only one of them; the bar's pair is picked by integration, not here). It reaches 2.0-2.2 only for the late plant (session 36).
4. **The frozen-reference CUSUM is no better than the rolling mean, k = 0.25 is worse** (−0.30 sessions, −0.35..−0.25): a level fixed from 15 sessions is too noisy a
   yardstick.
5. **Real DEV record: one setup, once.** All six configurations fire on the same setup in the same week (11-06..11-11); 1 counted alarm each against 0.4-0.8 expected by chance
   in whole-day-shuffled worlds. Nothing can be read from one alarm.
6. **HOLDOUT alarms were not produced** (stage rule; see Deviations 2). Block S calibrates and scores on redraws of the same 40 sessions and 42 surviving setups.
## 2. Calibration (no-change worlds, e0 = +0.10R, 42 series, monitored sessions 16..45)
Threshold = CAL quantile (worlds 0..1999); false-alarm rate (FAR) re-measured on CONFIRM (2000..3999), ± = Monte-Carlo standard error clustered by world. Per-series p10 / p90
= spread of the rate across the 42 setups.

| Config | X1 threshold | X1 FAR ± se | per-series p10 / p90 | X2 threshold | X2 FAR ± se | 5% thr / FAR (X1) | 20% thr / FAR (X1) |
|---|---|---|---|---|---|---|---|
| **A-CUS-S-k025** (primary) | 5.9075 | 9.91% ± 0.12 | 5.0 / 15.4% | 5.8718 | 9.90% ± 0.12 | 7.107 / 4.81% | 4.745 / 19.63% |
| A-CUS-S-k050 | 3.8536 | 9.90% ± 0.12 | 2.7 / 17.4% | 3.8420 | 9.97% ± 0.12 | 4.662 / 4.86% | 3.085 / 19.91% |
| A-CUS-F-k025 | 9.3710 | 9.83% ± 0.12 | 5.9 / 14.5% | 9.2805 | 9.92% ± 0.11 | 12.848 / 4.95% | 6.383 / 19.84% |
| A-CUS-F-k050 | 5.8531 | 9.92% ± 0.12 | 4.2 / 16.2% | 5.8561 | 10.00% ± 0.12 | 8.298 / 4.88% | 4.007 / 20.06% |
| A-PH-d025 | 5.6426 | 9.81% ± 0.12 | 6.1 / 13.6% | 5.6051 | 9.86% ± 0.11 | 6.675 / 4.87% | 4.598 / 19.55% |
| A-PH-d050 | 3.6146 | 9.92% ± 0.12 | 3.6 / 16.2% | 3.5887 | 9.99% ± 0.12 | 4.288 / 4.86% | 2.945 / 19.93% |
| B-ROLLZ10 (anchor, my copy) | **3.011043** | **9.875%** ± 0.12 | 5.1 / 15.4% | 3.0039 | 9.91% ± 0.11 | 3.651 / 4.86% | 2.387 / 19.92% |

- All 6 are **matchable** (CONFIRM 7-13%) and **not uneven** at 10% (largest per-series p90 = 18.0% on X2, limit 25%).
- e0 = 0 and e0 = −0.10R: rates identical to the last digit (9.91% etc.). These are change rules: a constant shift of the whole stream changes no statistic (also asserted in
  the self-test).
- Anchor cross-check values for the other analysts: threshold 3.011043, CONFIRM 9.875%; `results/world_check.csv`.
## 3. Detection of planted drops (EVAL worlds 6000..7999, X1, alpha 10%, e0 = +0.10R)
PD20 = share detected within 20 active sessions; RMD20 = mean delay capped at 20 (20 = never in the window); median and IQR in active sessions, ">20" = not within 20. Worlds
with an alarm before the plant are dropped (1-3% at session 26, 5-7% at 36). SELECT worlds give the same table within 0.06 sessions (empirical Monte-Carlo error).

| Plant (R per lot) | Measure | CUS-S-k025 | CUS-S-k050 | CUS-F-k025 | CUS-F-k050 | PH-d025 | PH-d050 | anchor ROLLZ10 |
|---|---|---|---|---|---|---|---|---|
| step −0.05 | PD20 / RMD20 | 12% / 18.9 | 11% / 19.0 | 12% / 18.9 | 11% / 19.0 | 13% / 18.9 | 11% / 19.0 | 10% / 19.0 |
| step −0.10 | PD20 / RMD20 | 18% / 18.4 | 14% / 18.6 | 16% / 18.6 | 14% / 18.6 | 18% / 18.4 | 15% / 18.6 | 14% / 18.6 |
| step −0.20 | PD20 / RMD20 | 32% / 17.1 | 25% / 17.5 | 28% / 17.6 | 25% / 17.6 | 33% / 17.1 | 26% / 17.5 | 25% / 17.6 |
| **step −0.40** | PD10 / PD20 | 38% / 65% | 35% / 53% | 28% / 57% | 31% / 54% | 38% / 66% | 36% / 55% | 34% / 53% |
| | RMD20 | **13.42** | 14.04 | 14.79 | 14.50 | **13.34** | 13.93 | 14.49 |
| | median (IQR) | 14 (8, >20) | 18 (7, >20) | 17 (10, >20) | 18 (9, >20) | 14 (8, >20) | 17 (7, >20) | 18 (9, >20) |
| step −0.60 | PD10 / PD20 | 64% / 87% | 60% / 78% | 49% / 81% | 55% / 79% | 64% / 88% | 62% / 79% | 59% / 78% |
| | RMD20, median (IQR) | 9.77, 8 (5, 14) | 10.16, 8 (5, 18) | 11.60, 11 (7, 17) | 10.94, 9 (5, 18) | 9.75, 8 (5, 13) | 10.04, 8 (5, 17) | 11.13, 9 (6, 18) |
| step −0.40 late (36) | PD20 / RMD20 | 70% / 12.71 | 59% / 13.49 | 57% / 14.73 | 52% / 14.72 | 72% / 12.53 | 61% / 13.24 | 52% / 14.75 |
| ramp to −0.40 | PD20 / RMD20 | 57% / 15.85 | 47% / 16.29 | 46% / 16.83 | 44% / 16.70 | 58% / 15.78 | 49% / 16.18 | 45% / 16.69 |

Paired difference against my anchor copy (anchor RMD20 − config RMD20, mean over 42 series, 95% interval by resampling series, seed 70901; positive = faster than the rolling
mean). **Not bar (a).**

| Plant | CUS-S-k025 | CUS-S-k050 | CUS-F-k025 | CUS-F-k050 | PH-d025 | PH-d050 |
|---|---|---|---|---|---|---|
| −0.40 @26 | +1.07 (0.99, 1.14) 42/0 | +0.45 (0.32, 0.57) | −0.30 (−0.35, −0.25) | −0.01 (−0.03, 0.02) | +1.15 (1.09, 1.21) 42/0 | +0.56 (0.46, 0.66) |
| −0.60 @26 | +1.36 (1.31, 1.41) | +0.97 (0.82, 1.10) | −0.47 (−0.51, −0.42) | +0.19 (0.13, 0.26) | +1.38 (1.32, 1.43) | +1.08 (0.97, 1.19) |
| −0.40 @36 | +2.04 (1.93, 2.15) | +1.26 (1.09, 1.43) | +0.02 (−0.05, 0.09) | +0.04 (0.00, 0.07) | +2.22 (2.13, 2.31) | +1.52 (1.37, 1.66) |
| ramp | +0.83 (0.77, 0.90) | +0.39 (0.30, 0.48) | −0.15 (−0.19, −0.10) | −0.01 (−0.03, 0.00) | +0.90 (0.85, 0.96) | +0.50 (0.43, 0.58) |
| −0.20 @26 | +0.46 (0.41, 0.51) | +0.09 | −0.02 | 0.00 | +0.50 (0.45, 0.55) | +0.15 |
| −0.40 @26, no 11-25 | +1.08 (0.99, 1.15) | +0.46 | −0.31 | 0.00 | +1.15 (1.09, 1.21) | +0.57 |
| −0.40 @26, X2 | +1.12 (1.04, 1.19) | +0.46 | −0.27 | +0.02 | +1.20 (1.14, 1.27) | +0.62 |

("42/0" = faster on 42 series, slower on 0.) At the alternates the gap is the same size: primary vs anchor RMD20 15.30 vs 16.38 at 5%, 11.19 vs 12.22 at 20%. The intervals are
tight because every series is redrawn 2,000 times from its own 15-35 DEV sessions; they say nothing about a different 40 days. In my family the lowest SELECT RMD20 at −0.40R /
session 26 is **A-PH-d025 (13.38)**, then A-CUS-S-k025 (13.45).
## 4. Robustness (X1, alpha 10%, CAL thresholds unchanged)
| Config | FAR, 11-25 out | FAR, top 3 out | RMD20 −0.40, 11-25 out | RMD20, top 3 out | EARLY thr -> LATE FAR | LATE thr -> EARLY FAR |
|---|---|---|---|---|---|---|
| A-CUS-S-k025 | 9.94% | 10.10% | 13.35 | 13.23 | 6.031 -> 10.09% ± 0.21 | 6.052 -> 9.91% ± 0.19 |
| A-CUS-S-k050 | 9.96% | 10.25% | 13.96 | 13.85 | 3.895 -> 11.02% | 4.019 -> 8.97% |
| A-CUS-F-k025 | 9.85% | 10.01% | 14.73 | 14.64 | 9.546 -> 10.56% | 9.825 -> 9.48% |
| A-CUS-F-k050 | 9.94% | 10.20% | 14.43 | 14.32 | 5.902 -> 10.98% | 6.219 -> 9.11% |
| A-PH-d025 | 9.83% | 9.98% | 13.27 | 13.16 | 5.768 -> 9.72% ± 0.20 | 5.727 -> 10.23% ± 0.19 |
| A-PH-d050 | 9.97% | 10.18% | 13.85 | 13.75 | 3.671 -> 10.56% | 3.736 -> 9.27% |
| anchor ROLLZ10 | 9.87% | 10.24% | 14.42 | 14.33 | 3.023 -> 11.02% | 3.114 -> 9.10% |

Taking out 11-25 (or 11-25, 10-15, 11-23) moves no rate by more than 0.35 points and no delay by more than 0.2 sessions: the clip and the per-setup scaling keep the dominant
sessions from driving these statistics. Transfer (34 series, streams redrawn from as few as 6 values per half; LATE spans the 11-12 / 11-17 / 11-19 / 11-20 / 11-23 rule
changes): all rates 9.0-11.0%, inside 4-20% and within a factor 2. This is still pre-ARENA noise only.

## 5. DEV real record (R-DEV: exploratory, IN-SAMPLE; counts only, no forward statistic)
333 monitored arena setup-sessions on 40 series. Flat arithmetic expects 1.17 chance onsets per configuration; whole-day-shuffled DEV worlds (500, seed 70850000 + p) give
0.40-0.82 (a sum that starts at zero at session 15 rarely crosses in its first monitored sessions, and the median series has only about 8 of them).

| Config | X1 counted onsets (date) | shuffled-world mean, 5-95% | X2 counted (date) | shuffled mean | alpha 20% X1 / X2 (exploratory) |
|---|---|---|---|---|---|
| A-CUS-S-k025 | 1 (11-11, `near_cfg`) | 0.54, 0-2 | 1 (11-09) | 0.45 | 1 / 2 |
| A-CUS-S-k050 | 1 (11-09) + 1 repeat | 0.79, 0-3 | 1 (11-06) | 0.66 | 1 / 2 |
| A-CUS-F-k025 | 1 (11-10) | 0.47, 0-2 | 1 (11-09) | 0.45 | 1 / 1 |
| A-CUS-F-k050 | 1 (11-09) | 0.82, 0-3 | 1 (11-06) | 0.69 | 1 / 2 |
| A-PH-d025 | 1 (11-11, `near_cfg`) | 0.45, 0-2 | 1 (11-09) + 1 repeat | 0.40 | 1 / 2 |
| A-PH-d050 | 1 (11-11, `near_cfg`) | 0.71, 0-3 | 1 (11-09) | 0.53 | 1 / 1 |
| primary on X3 | 0 | 0.48, 0-2 | | | 0 |

- **One setup carries every 10% onset: MF4-h40-open-flowsell-FD.** 33-51% of shuffled worlds show at least as many onsets, so the count is at chance level.
- Dates: 11-06 (0 ledger entries), 11-09 (1), 11-10 (0), 11-11 (2 entries; the same day this setup's config block changed under the same id, hence `near_cfg`; one session
  before LR8 was booked on 11-12). **None on a dominant session** (11-25, 10-15, 11-23: 0). None in the 11-17..11-23 cluster of rule changes.
- Alpha 20% on X2 adds single onsets on two more setups on 11-27 / 11-30. Graveyard series (primary only, 96 monitored setup-sessions, separate table): 0 onsets on X1 and X3.

Example of the tool's behaviour — **not a verdict** (Live, LR8, arena lots, DEV; rule changes as listed at the top):

| Setup (pool) | Window | n | sessions | avg R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days | note |
|---|---|---|---|---|---|---|---|---|---|
| MF4-h40-open-flowsell-FD (arena) | to the 11-11 onset | 163 | 23 | −0.293 | −0.340 | n/a (total <= 0) | −1.29 | −0.396 | config changed 11-11 |
| | all DEV arena lots (10-12..11-18) | 220 | 28 | −0.276 | −0.309 | n/a | −1.65 | −0.347 | no arena lot after 11-18 |
| L3-gap-slope-fromopen-FD (arena), 20% X2 only | all DEV | 479 | 32 | +0.060 | −0.008 | 111% (10-20) | −1.28 | −0.098 | config changed 10-14 |
| NM-ETF-late-dip-di-long (arena), 20% X2 only | all DEV | 55 | 19 | −0.067 | −0.137 | n/a | +1.50 | −0.178 | config changed 11-30 |

The one 10% onset came on a setup that was already negative from the start (day t −1.3 at the onset): the tool marked a further slide on a weak record, 5-7 sessions before its
last arena lot. One case; no conclusion.

## 6. Deviations from PREREG (all listed; none changes a registered number's definition unless said)
1. Code is `code/a_core.py`, `a_blockS.py`, `a_alarms.py` (stage instruction) instead of `code/analyst_a/`.
2. **No HOLDOUT / ARENA-band onsets and no HOLDOUT shuffled worlds** (stage rule: loader cut at DEV, no git, so the thresholds are frozen in files but not yet committed).
   `alarms_A.csv` holds DEV onsets only. `a_alarms.py --holdout-once` produces the rest from `thresholds_A.json` (it checks the engine's hash and refuses a second run); that
   path was exercised only on DEV rows with shifted band dates (`--dry-holdout-path`), never on idx >= 40.
3. Thresholds are written as `thresholds_A.json` (frozen values, series list, panel and code hashes) and as the registered `thresholds_A.csv`; extra columns `far_confirm_se`,
   `far_series_min/max`, `delay_q25/q75`.
4. Page-Hinkley: the running sd s_t has the same 0.10 floor as s0 (PREREG states no floor for it; division guard).
5. Self-starting score: the t probability is clipped to [1e-15, 1 − 1e-15] before the normal inverse (no infinities).
6. `median_delay_cens`: delays over 20 are set to 21 (= "not within 20"); the pooled row is the median over all valid (series, world) pairs, the per-series medians are in
   `blockS_series_A.csv`.
7. "Matchable" at the 5% / 20% alternates uses 0.7-1.3 x alpha (PREREG gives the band only for 10%). The "uneven" flag is 1 for five configurations at 20% only (p90 over 25%
   is expected at a 20% rate); it is 0 for all at 10%.
8. e0 sensitivity was measured on the CONFIRM worlds. `near_cfg` counts the change session itself (0..3 active sessions after). `alarms_A.csv` also carries alpha = 0.20 rows
   (filter `alpha == 0.10`) and would carry Graveyard rows (`pool`); my anchor copy's onsets are not listed (analyst C owns that configuration).
9. The 3 re-thresholds of the primary to the as-is rule rates need analyst C's rates, which I did not read: see `a_asis_curve.csv` below.

## 7. Not in PREREG (POST HOC, in no bar)
- `results/a_asis_curve.csv`: primary and anchor copy at 59 matched rates from 1% to 50% (threshold, CONFIRM rate, RMD20 / PD10 / PD20 on the −0.40R step). Operating points so
  the integration stage can read the primary at any as-is rate without a new run; e.g. at 2% RMD20 17.2 vs anchor 18.0, at 30% 9.7 vs 10.7, at 50% 7.5 vs 8.7.
- `results/a_delta_vs_anchor.csv`: the paired differences of section 3 (registered estimator form, but against my anchor copy, not the picked best baseline).
- Shuffled-world onset counts in `a_rdev_summary.json` (counts of onsets, no forward outcome).
- Monte-Carlo standard errors clustered by world. Nothing else was tried: no other parameter, window, clip, statistic or series.

## 8. Files
`code/a_core.py` (engine + self-test: hand calculations for the frozen CUSUM, self-starting score, Page-Hinkley and anchor; toy 1.0R step detected in > 80% within 10 sessions;
no look-ahead; lot floor), `code/a_blockS.py` (191 s on 3 cores), `code/a_alarms.py` (5 s). `results/`: `thresholds_A.json|csv`, `world_check.csv`, `blockS_A.csv`,
`blockS_series_A.csv` (3.1 MB), `robust_A.csv`, `alarms_A.csv`, `a_rdev_summary.json`, `a_examples.csv`, `a_delta_vs_anchor.csv`, `a_asis_curve.csv`, `a_blockS_meta.json`.
Scratch kept for the scoring stage: `/tmp/kq07/alarms/perm_A.parquet` (R-DEV shuffled-world onsets, 500 worlds).

