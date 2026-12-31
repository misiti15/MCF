Educational only — not financial advice

# KQ-07 ANALYST B — BOCPD (4) and Shiryaev-Roberts (2): placebo calibration, planted drops, DEV alarms

Source of every number: **Live** (paper run 1 closed lots), R after **LR8** costs, per-session mean R of a setup,
**DEV sessions only (2026-10-06..12-01, idx 0..39, all before ARENA)**; Block S = redraws of those 40 sessions for 42 surviving arena setups.
Rule changes inside DEV (none is "decay"): −2R latch in testing 10-20 / off 10-23, cost filter 10-30, LR8 booked
11-12 (panel re-costed), half-size lots 11-17, EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23.
**Count: 6 of the 20 configurations scored here (13 of the 47 scored runs: 6 x {X1, X2} + X3 for the family
primary); 48 thresholds calibrated (36 + 6 EARLY + 6 reverse); + my copy of the anchor B-ROLLZ10. HOLDOUT: 0 runs.**
## 1. Failures first
1. **BOCPD is slower than a plain rolling mean, in every plant.** At a matched 10% false-alarm rate, on the −0.40R
   step (X1, EVAL worlds) the family primary B-BOC-l60-L10 needs **16.5** sessions (RMD20) against **14.5** for the
   anchor B-ROLLZ10: **2.0 sessions slower** (95% interval over series 1.75 to 2.20 slower). The other three BOCPD
   settings are 2.7 to 3.5 slower. At −0.60R the gap is 2.3 to 5.5 sessions. BOCPD catches 28% of −0.40R drops
   within 20 sessions; the rolling mean 53%.
2. **Shiryaev-Roberts is a tie with the rolling mean, not a lift.** B-SR-d10: 14.29 vs 14.49 = **0.20 sessions
   faster** (interval 0.17 to 0.23); B-SR-d05 0.18 slower. Bar (a) needs 2.0. At −0.60R: +0.36 (d10), −0.40 (d05).
3. **Nothing sees a −0.05 / −0.10 / −0.20R drop.** Detection within 20 sessions is 7-13% / 8-18% / 10-30%, against
   a 10% chance rate: below what this record length can show for any method (single-setup minimum detectable drop
   0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; −0.10R needs 302 sessions). Not evidence that small decay is absent.
4. **BOCPD's false alarms are uneven across setups** even though it passes the registered test (p90 <= 25%): one
   series alarms in 43% of no-change worlds (l20-L5), 33% for the primary; SR and the anchor top out at 16-18%.
   At the 20% alternate every BOCPD setting is "uneven" (p90 30-39%).
5. **Not done by me (left to the integration stage):** (i) HOLDOUT alarms and HOLDOUT placebo worlds — my stage is
   cut at 12-01; (ii) the anchor / world cross-check against A and C (I did not read their files); (iii) the
   re-threshold of B-BOC-l60-L10 to analyst C's three as-is rates (needs C's numbers; tool: `code/b_asis.py`);
   (iv) `results/select.csv` (the pick across 12 outside configurations).
6. **DEV real record is too thin to say anything:** 1-3 alarms per configuration, 1.2 expected by chance.
## 2. Deviations from PREREG (none changes a registered number)
- Code is `code/b_core.py`, `b_blockS.py`, `b_real.py`, `b_asis.py` (stage instruction), not `code/analyst_b/`.
- `alarms_B.csv` holds **DEV onsets only** (band = DEV). The stage forbids reading HOLDOUT outcomes; the loader cuts at
  idx 39 and asserts it. The same script writes `alarms_B_full.csv` and `/tmp/kq07/alarms/perm_B_full.parquet` when
  run with `KQ07_UNLOCK_HOLDOUT=1` (refused unless `thresholds_B.csv` exists). That path has never been run.
- Thresholds: `thresholds_B.csv` (PREREG columns) and `thresholds_B.json` (stage instruction; same values). The 20%
  alternate alarms are in `b_alarms_alpha20.csv`, not in `alarms_B.csv`, so no scorer counts them twice.
- EVAL tables are computed for all 6 configurations (the file formats ask for them); I picked nothing on SELECT.
- Readings where PREREG is silent: X2 worlds are centred on the series' X2 DEV mean; "matchable" at 5% / 20% = rate
  within 0.7-1.3 x alpha; r* takes the lowest r on ties; `near_cfg` = a `cfg_change` row among the alarm session and
  the 3 active sessions before it; a repeat window is anchored on the last non-repeat alarm; censored median delay
  codes "not detected by tau+19" as 21; Graveyard series run on X1 and X3 only (X2 is defined on the arena).
## 3. Self-test (`results/b_selftest.json`)
BOCPD hand calculation, z = (0, 3), hazard 1/20: P(r = 0, 1, 2) = 0.0500 / 0.0846 / 0.8654, matched to 1e-12. Toy −2.5 sd
step at session 26: 0.09 before, above 0.5 at 26, 0.99 within 7; upward step 0. SR hand: log R 1.5, 2.2014. No look-ahead.
## 4. Calibration — thresholds and placebo false-alarm rate (alpha 10%, per setup per 30 active sessions)
CAL worlds 0..1999, CONFIRM 2000..3999, 42 series. MC s.e. = sd of the per-world rate / sqrt(2000). All matchable.

| Config | Series | Threshold | CONFIRM rate (± MC s.e.) | per-series p10 / p50 / p90 (max) | uneven |
|---|---|---|---|---|---|
| B-BOC-l20-L5 | X1 / X2 | 0.5539 / 0.5673 | 9.80% ± 0.11 / 10.06% ± 0.11 | 2.9 / 6.9 / 18.9% (42.7) | no |
| B-BOC-l20-L10 | X1 / X2 | 0.7723 / 0.7796 | 9.96% ± 0.12 / 10.00% ± 0.12 | 4.6 / 7.8 / 18.2% (34.0) | no |
| B-BOC-l60-L5 | X1 / X2 | 0.2638 / 0.2830 | 9.93% ± 0.11 / 9.92% ± 0.11 | 2.4 / 7.4 / 20.3% (42.0) | no |
| **B-BOC-l60-L10** | X1 / X2 | **0.4690** / 0.4810 | **9.98% ± 0.12** / 9.92% ± 0.12 | 4.8 / 8.2 / 17.1% (33.2) | no |
| B-SR-d05 (log R) | X1 / X2 | 6.4565 / 6.4110 | 9.87% ± 0.12 / 9.92% ± 0.11 | 6.2 / 10.0 / 14.2% (15.9) | no |
| B-SR-d10 (log R) | X1 / X2 | 6.9805 / 7.0012 | 9.95% ± 0.12 / 9.91% ± 0.11 | 4.8 / 10.4 / 16.0% (18.2) | no |
| anchor B-ROLLZ10 (my copy) | X1 / X2 | 3.0110 / 3.0039 | 9.875% ± 0.12 / 9.91% ± 0.11 | 5.1 / 10.6 / 15.4% (17.4) | no |

(per-series columns are X1.) Rates at 5% / 20% thresholds: 4.85-5.04% / 19.8-20.1% (all in `thresholds_B.csv`).
- **e0 sensitivity:** rate at e0 = 0 and −0.10 is identical to e0 = +0.10 to the last digit for all 7. Expected: every
  B statistic reads z (level removed by the setup's own first 15 sessions), so these are change rules, not level rules.
- **Dominant session out (X1, thresholds unchanged):** without 11-25 the rate is 9.9-10.1%; without 11-25, 10-15 and
  11-23 it is 10.0-10.5%. RMD20 at −0.40R moves by less than 0.1 session (primary 16.40 / 16.32; SR-d10 14.22 / 14.12;
  anchor 14.42 / 14.33). The single-setup clip takes the big days out before the detectors see them.
- **Date transfer (34 series, redraws of as few as 6 values per half; LATE spans the 11-12 / 11-17 / 11-19 / 11-20 /
  11-23 rule changes):** EARLY thresholds on LATE days / LATE on EARLY: BOC-l20-L5 12.5% / 8.0%; l20-L10 10.8% / 9.2%;
  l60-L5 12.9% / 7.4%; **l60-L10 11.0% / 9.0%**; SR-d05 10.3% / 9.6%; SR-d10 10.9% / 9.3%; anchor 11.0% / 9.1%. All
  inside 4-20% and within a factor 2. LATE noise is a little rougher than EARLY (about 1-3 points).
- **Where the false alarms fall (matters for fairness):** in sessions 16..25 BOCPD has already spent 3.8-4.3 of its 10
  points, the anchor 3.0, SR-d10 2.2, SR-d05 0.6. SR starts from zero at session 15 and keeps its budget for later: on
  the late plant (tau 36) SR-d05 is 0.51 sessions faster than the anchor, on the tau 26 plant 0.18 slower. A fixed
  30-session rate does not make the per-session hazards equal.
## 5. Planted drops — X1, alpha 10%, e0 = +0.10R, EVAL worlds 6000..7999 (SELECT within 0.10 of every figure)
RMD20 = mean of min(delay, 20) in active sessions (20 = never). PD20 = share caught within 20. Delay quartiles are
pooled over valid (series, world) pairs; ">20" = not caught by tau+19. Worlds dropped for an alarm before tau: 0.6-4.3%.

| Config | −0.05 | −0.10 | −0.20 | **−0.40 RMD20** | PD10 / PD20 | delay Q1 / median / Q3 | −0.60 RMD20 | PD20 | Q1 / med / Q3 | −0.40 late | ramp |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B-BOC-l20-L5 | 19.26 | 19.16 | 18.86 | 18.01 | 12 / 14% | >20 / >20 / >20 | 16.67 | 21% | >20 / >20 / >20 | 17.96 | 18.64 |
| B-BOC-l20-L10 | 19.29 | 19.14 | 18.71 | 17.15 | 18 / 21% | >20 / >20 / >20 | 14.68 | 37% | 6 / >20 / >20 | 17.07 | 18.24 |
| B-BOC-l60-L5 | 19.25 | 19.08 | 18.64 | 17.30 | 16 / 20% | >20 / >20 / >20 | 15.36 | 30% | 7 / >20 / >20 | 17.20 | 18.26 |
| **B-BOC-l60-L10** | 19.27 | 19.09 | 18.51 | **16.47** | 22 / 28% | 15 / >20 / >20 | 13.46 | 47% | 6 / >20 / >20 | 16.29 | 17.85 |
| B-SR-d05 | 18.91 | 18.55 | 17.56 | 14.67 | 28 / 60% | 10 / 17 / >20 | 11.53 | 83% | 7 / 11 / 17 | 14.24 | 16.68 |
| B-SR-d10 | 18.90 | 18.53 | 17.47 | **14.29** | 32 / 56% | 8 / 17 / >20 | 10.77 | 80% | 5 / 9 / 17 | 14.48 | 16.52 |
| anchor B-ROLLZ10 | 18.97 | 18.61 | 17.60 | 14.49 | 34 / 53% | 9 / 18 / >20 | 11.13 | 78% | 6 / 9 / 18 | 14.75 | 16.69 |

**Interim difference vs my anchor copy** (anchor RMD20 − configuration RMD20; positive = faster; mean over 42 series,
95% interval resampling series, seed 70901). NOT bar (a): its pair is picked across all analysts. The two L5 settings
are worse still (−3.52 and −2.81 at −0.40R; `b_diff_vs_anchor.csv`).

| Config | −0.40R | −0.60R | −0.40R late | ramp |
|---|---|---|---|---|
| B-BOC-l20-L10 | −2.66 (−2.96, −2.32) | −3.55 (−3.86, −3.21) | −2.32 | −1.56 |
| **B-BOC-l60-L10** | **−1.98 (−2.20, −1.75)** | −2.33 (−2.62, −2.02) | −1.54 | −1.16 |
| B-SR-d05 | −0.18 (−0.23, −0.13) | −0.40 (−0.45, −0.35) | +0.51 (0.45, 0.58) | +0.01 |
| B-SR-d10 | **+0.20 (0.17, 0.23)** | +0.36 (0.32, 0.40) | +0.28 (0.24, 0.31) | +0.16 |

- X2 (same-side net), −0.40R RMD20: primary 16.03, SR-d10 13.67, SR-d05 14.04, anchor 13.88 (same order). X1 at 5%:
  primary 17.95 / SR-d10 16.39 / anchor 16.38; at 20%: 14.23 / 11.77 / 12.22. Best of my six on SELECT: **B-SR-d10, 14.33**.
- Why BOCPD loses here (a reading, not a test): its run model must learn a new mean AND spread from 5-10 sessions of
  sd 0.6R, and its alarm budget is spent early (section 4). L 10 beats L 5 everywhere: it acts like a noisier rolling mean.
## 6. DEV real-record alarms (R-DEV: exploratory, IN-SAMPLE; no forward statistic computed by B)
Arena: 333 monitored setup-sessions on 40 series, so **about 1.2 chance alarms per configuration** (333 x 0.35%).
Alarms = onsets with `repeat` = 0, alpha 10%. "Placebo" = mean alarm count in 500 whole-day permutations of the 40
DEV sessions (5%-95% range), which is the fair chance count for these short records (post hoc, see section 7).

| Config | X1 alarms (setups) | fire dates | placebo mean (range) | X2 alarms | near_cfg |
|---|---|---|---|---|---|
| B-BOC-l20-L5 | 3 (3) | 11-11, 11-20, 11-27 | 1.0 (0-3) | 0 | 0 |
| B-BOC-l20-L10 | 2 (2) | 11-09, 11-20 | 1.1 (0-3) | 0 | 0 |
| B-BOC-l60-L5 | 2 (2) | 11-02, 11-20 | 1.1 (0-3) | 1 (11-05) | 0 |
| **B-BOC-l60-L10** | **2 (2)** + 1 repeat | 11-09, 11-20 | 1.2 (0-3) | 1 (11-09) | 0 |
| B-SR-d05 | 1 (1) | 11-12 | 0.3 (0-2) | 1 (11-11) | 1 / 1 |
| B-SR-d10 | 1 (1) | 11-09 | 0.7 (0-3) | 1 (11-06) | 0 |

- **Six different setups in total** across all 18 rows of `alarms_B.csv`; every count sits inside its placebo range.
  X3 (market-adjusted, primary only): 0 arena alarms. Graveyard (primary only, separate, in no bar; 96 monitored
  setup-sessions on 19 series): 1 alarm on X1 and the same one on X3 (11-16).
- **Dominant sessions:** no alarm on 11-25, 10-15 or 11-23 (share 0% for every configuration).
- **Ledger dates:** the only shared date is **2026-11-20** (all four BOCPD settings, one setup, its 16th active
  session = first day it could alarm; 11 ledger entries effective that day, FOOTRACE-EXIT; within one session of
  11-19 EXIT100). B-SR-d05 fires on 11-12 (17 ledger entries, LR8 booked) on a setup whose config had just changed
  (`near_cfg` = 1). 11-09 has 1 ledger entry, 11-02 has 2, 11-11 has 2, 11-27 (half-day) 3. With 1-3 alarms nothing
  can be said about clustering (`b_alarm_dates.csv`). 20% alternate: 1-6 X1 alarms each, most on 11-02 / 11-11 / 11-20.

Examples of the tool's behaviour for the primary on X1 (**not a verdict on any setup**; Live, LR8, record through the
fire date, all before ARENA; reference era `pre`; no config change under the id):

| Setup (pool) | Fired | n | Sessions | Avg R | w/o best day | Best-day share | Day t | w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| intraday_momentum (arena) | 11-09 | 49 | 19 | −0.429 | −0.460 | n/a (total R < 0) | −2.34 | −0.475 |
| NM-ETF-late-dip-di-long (arena) | 11-20 | 45 | 16 | −0.134 | −0.179 | n/a (total R < 0) | +1.55 | −0.226 |
| CWT09-gapdn-bounce-g5-lowerhalf-short (Graveyard) | 11-16 | 145 | 16 | −0.030 | −0.111 | n/a (total R < 0) | +0.59 | −0.200 |
## 7. Tried outside PREREG (POST HOC, in no bar)
The interim "vs my anchor copy" table (registered estimator, not the registered pair); per-series max / min rate, MC
errors and where in the window false alarms fall; the full-DEV threshold on each half (9.6-10.8% EARLY, 10.8-12.5%
LATE, `b_robust_detail.csv`); placebo alarm counts in R-DEV worlds (PREREG asks for them on HOLDOUT worlds only);
`code/b_asis.py`, run once at 10% to check it reproduces 16.47 / 14.49 (no other rate tried). No detector parameter,
prior, hazard, L, clip or alarm rule was varied beyond the 6 registered settings.
## 8. Files and what the next stage needs
- Code: `code/b_core.py` (loader cut + assert, worlds, detectors, self-test), `b_blockS.py` (10 min, 3 cores),
  `b_real.py`, `b_asis.py`; run from the worktree root with `PYTHONDONTWRITEBYTECODE=1`.
- Results: `thresholds_B.csv` / `.json` (frozen), `blockS_B.csv`, `blockS_series_B.csv` (with my anchor-copy rows and
  `EVAL_no1125` / `EVAL_no3`), `robust_B.csv`, `alarms_B.csv` (DEV), `b_alarms_alpha20.csv`, `b_anchor.json`,
  `b_world_check.csv` (layout of A's `world_check.csv`), and `b_*` detail files. Scratch for the forward test:
  `/tmp/kq07/alarms/perm_B.parquet` (R-DEV worlds 1..500, all onsets, extra column `src_idx`).
- Anchor check values: B-ROLLZ10 X1 CAL threshold **3.011043**, CONFIRM rate **9.875%**.
- For bar (a): the best outside candidate from B is **B-SR-d10** (SELECT RMD20 14.33, EVAL 14.29, `far_no1125`
  9.98%, `rmd20_no1125` 14.22, transfer 10.9% / 9.3%); against my anchor copy it is +0.20 sessions, far below 2.0.
- HOLDOUT: `KQ07_UNLOCK_HOLDOUT=1 python3 .../code/b_real.py` once, after the thresholds commit (never run by B);
  B-BOC-l60-L10 is the only B configuration that gets a forward statistic.
