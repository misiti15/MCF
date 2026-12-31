Educational only — not financial advice

# KQ-07 analyst C — rolling-average / existing-rule baselines and the forward-test machinery

Every number: **Live** (paper run 1 closed lots), R after costs on the one **LR8** basis, identical signals once, arena
series, **DEV sessions only (idx 0..39, 2026-10-06..12-01, all before ARENA 12-02)**. Block S numbers are redraws of
those 40 sessions for the 42 surviving setups. No HOLDOUT row was read (loader cuts and asserts idx <= 39).
Rule changes inside DEV, to be read next to every figure: per-setup −2R latch in testing 10-20 / off 10-23, cost filter
10-30, LR8 booked 11-12 (panel re-costed), half-size lots 11-17, EXIT100 11-19, FOOTRACE-EXIT 11-20, burst brake 11-23.
**Count: 8 of the 20 configurations scored here; 21 of the 47 scored runs** (8 x {X1, X2} + X3 for 2 + 3 as-is
points); **62 of the 146 thresholds** (48 + 6 re-thresholds, 2 of them not matchable, + 8 EARLY; +8 reverse).
Report-only: an alarm is a mark on a chart, never a verdict; no rule change is proposed.
## 1. Failures and limits first
1. **Small drops are invisible to every baseline.** Planted −0.05 / −0.10 / −0.20R: caught within 20 active sessions
   in 3-12% / 4-17% / 10-33% of worlds, against a 10% false-alarm rate. This is "below what this record length can
   show for any method" (single-setup minimum detectable drop 0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; −0.10R
   needs 302 sessions; sd 0.62R) — not a detector failure and not evidence that small decay is absent.
2. **Even the primary −0.40R drop is slow.** Best baseline: half the worlds need 12 active sessions (about 20
   calendar sessions), a quarter are not caught in 20. The live rule shapes are the slowest: cumulative-R 44% and
   FOOTRACE-EXIT shape 38% caught in 20.
3. **The fastest baseline is a LEVEL rule and its false-alarm rate is not a property of the tool.** B-ROLL10 (picked)
   holds 10% only for a setup whose true edge is +0.10R; at a true edge of 0 it fires on 27% of setups per 30 sessions,
   at −0.10R on 56% (B-FOOT 33% / 70%, B-CUM 21% / 37%). The rolling mean against the setup's own early level
   (B-ROLLZ) stays at 10% whatever the level, and is 1.6 sessions slower.
4. **Date transfer is poor for the level rules.** EARLY-half thresholds give 5.8% on LATE-half days for B-ROLL10,
   LATE-half thresholds 15.4% on EARLY days (factor 2.7; B-CUM 19.7% / 5.4%); B-ROLLZ 10-12% / 8.5-9.7%. LATE spans
   the 11-12 .. 11-23 rule changes; streams are redraws of as few as 6 values per series (34 series).
5. **On the real DEV record the level rules fire as often when the days are shuffled.** B-ROLL10: 8 alarms in
   range (7 scored), 6.4 expected under whole-day shuffles (5-95%: 3-10). The alarms say "this record is low", not
   "something changed on this date". B-ROLLZ5/10/20: 1 alarm each, 1.2 expected by chance (333 x 0.35%).
6. **R-DEV is in-sample and tiny** (thresholds set on redraws of the same sessions; worst records already moved out).
   G for B-ROLL10 X1 = −0.14R on 7 alarms / 7 dates, day t −2.0, placebo p 0.088: exploratory, in no bar, below the
   0.29R minimum detectable gap at 8 alarms. 42% of the fired setups' forward sessions were in the Graveyard.
7. **B-ROLL10 "as is" (rolling-10 mean <= 0) is not matchable**: fires on 89% of setups per 30 sessions at a true
   +0.10R edge; no outside detector re-thresholded to it (4 of 6 re-thresholds exist).
8. **C's copies of the two outside primaries are C's own reading** (section 6); check against A / B before use.
## 2. Deviations from PREREG (none silent)
- Code is `code/c_*.py` + `code/forward_test.py`, not `code/analyst_c/`; thresholds also as `thresholds_C.json` (stage).
- **No idx >= 40 run by C** (stage rule): `alarms_C.csv` holds band = DEV only; bar (a) and bar (b) are not scored
  here. Integration runs once, after the thresholds are committed: `KQ07_ALLOW_HOLDOUT=1 python code/c_alarms.py
  --block HOLDOUT` (asserts the DEV alarms are unchanged), then `... python code/forward_test.py --block HOLDOUT
  --analyst <A|B|C>`. The HOLDOUT code path was exercised only on a made-up panel (`forward_test.py --selftest`).
- `results/select.csv` is not written by C: `c_select.csv` holds the baseline pick, written before EVAL worlds were built.
- Readings where PREREG was silent: sd floor 0.10 also on the running sd of B-ROLL; B-FOOT "best day" = highest
  total R' (first on ties); `near_cfg` includes the session of the change; `uneven` uses 25% at every alpha;
  dominant-session-out worlds keep the centring on the full DEV mean; "R-DEV without 11-25" leaves that day out of
  forward outcomes only; X2 outcomes of Graveyard rows are netted against the arena set; controls need >= 15 active
  sessions and >= 30 lots through d; Monte-Carlo se = sd of per-world means / sqrt(worlds); ">20" = not caught in 20.
- Placebo onsets only for B-ROLL10 / B-ROLLZ10. A's alarm file existed and was scored on R-DEV with the same script
  (PREREG 8): 1 alarm per series type, no information (`forward_RDEV_A.csv`); B's did not exist. `forward_test.py`
  reads placebo `fire_idx` as the position in the permuted calendar; A's and B's files must be checked for that.
## 3. Calibration (CAL worlds 0..1999) and false-alarm rate (CONFIRM worlds 2000..3999), alpha 10%, e0 = +0.10R
False-alarm rate = share of setups with >= 1 alarm in active sessions 16..45 of a no-change world. All 8 are
matchable (7-13%); none is uneven on X1. Anchor **B-ROLLZ10 X1: threshold 3.0110, CONFIRM 9.88%**;
`c_world_check.csv` equals the shared `world_check.csv` exactly (25 rows). Paired tables in section 4 are post hoc.
| X1 config | threshold | CONFIRM rate (MC se) | per-series p10 / p50 / p90 | rate at true edge 0 | at −0.10R | no 11-25 | no top 3 days |
|---|---|---|---|---|---|---|---|
| B-ROLL5 | 2.138 | 10.03% (0.12) | 7 / 10 / 12% | 25% | 49% | 9.8% | 9.9% |
| **B-ROLL10** | 1.932 | 9.81% (0.12) | 5 / 9 / 14% | 27% | 56% | 9.6% | 9.7% |
| B-ROLL20 | 1.516 | 9.90% (0.12) | 4 / 8 / 18% | 32% | 67% | 9.8% | 10.0% |
| B-ROLLZ5 | 3.095 | 9.93% (0.12) | 3 / 11 / 18% | 10% | 10% | 10.0% | 10.3% |
| **B-ROLLZ10** (anchor) | 3.011 | 9.88% (0.12) | 5 / 11 / 15% | 10% | 10% | 9.9% | 10.2% |
| B-ROLLZ20 | 2.862 | 9.84% (0.12) | 6 / 10 / 14% | 10% | 10% | 9.9% | 10.0% |
| B-CUM (R units) | 32.03R | 9.74% (0.10) | 0 / 2 / 21% | 21% | 37% | 5.7% | 5.8% |
| B-FOOT (−day t) | 1.014 | 9.72% (0.13) | 4 / 8 / 16% | 33% | 70% | 9.5% | 10.1% |

X2 (same-side net) thresholds: 2.120 / 1.874 / 1.463 / 3.096 / 3.004 / 2.830 / 17.47R / 0.898, CONFIRM 9.75-10.08%;
B-CUM is **uneven** on X2 (per-series p90 32%). Alternates 5% and 20%: `thresholds_C.csv` (CONFIRM 4.9-5.0% and
19.6-20.2%). B-CUM leans on 11-25: its rate drops to 5.7% without that day, and half the setups almost never reach 32R.
Date transfer (34 series, X1), EARLY threshold on LATE days / LATE threshold on EARLY days: B-ROLL5/10/20 7.5, 5.8,
5.4% / 13.2, 15.4, 15.6%; B-ROLLZ5/10/20 11.7, 11.0, 10.3% / 8.5, 9.1, 9.7%; B-CUM 19.7% / 5.4%; B-FOOT 8.0% / 12.0%.
## 4. Planted-change delay (EVAL worlds 6000..7999, X1, alpha 10%, e0 = +0.10R)
Cell = caught within 10 / 20 active sessions, RMD20 (mean delay capped at 20), median delay (quartiles). Worlds with
an alarm before the plant are dropped (0.9-8.9% per configuration). MC se of RMD20 <= 0.03 sessions.
| config | step −0.20 @26 | **step −0.40 @26** | step −0.60 @26 | step −0.40 @36 | ramp to −0.40 @26 |
|---|---|---|---|---|---|
| B-ROLL5 | 14/29%, 17.3, >20 | 41/67%, 13.0, 13 (7->20) | 70/90%, 8.7, 6 (5-12) | 42/68%, 12.8, 13 (6->20) | 17/56%, 15.9, 18 (12->20) |
| **B-ROLL10** | 13/31%, 17.5, >20 | **44/74%, 12.9, 12 (8->20)** | 76/94%, 9.1, 8 (6-10) | 44/75%, 12.8, 11 (8-20) | 13/63%, 16.0, 17 (13->20) |
| B-ROLL20 | 8/33%, 17.9, >20 | 23/81%, 14.3, 15 (11-19) | 47/96%, 11.1, 11 (8-14) | 24/81%, 14.2, 15 (11-19) | 8/59%, 17.0, 19 (15->20) |
| B-ROLLZ5 | 12/21%, 17.9, >20 | 29/45%, 15.0, >20 (9->20) | 52/69%, 11.5, 10 (5->20) | 28/43%, 15.2, >20 (9->20) | 14/37%, 17.0, >20 (14->20) |
| **B-ROLLZ10** | 14/25%, 17.6, >20 | 34/53%, 14.5, 18 (9->20) | 59/78%, 11.1, 9 (6-18) | 32/52%, 14.8, 19 (9->20) | 14/45%, 16.7, >20 (14->20) |
| B-ROLLZ20 | 12/29%, 17.6, >20 | 24/59%, 15.2, 18 (11->20) | 40/83%, 12.5, 12 (8-18) | 22/57%, 15.5, 18 (12->20) | 13/44%, 17.1, >20 (15->20) |
| B-CUM | 10/22%, 18.1, >20 | 21/44%, 16.0, >20 (13->20) | 34/67%, 13.7, 15 (8->20) | 18/40%, 16.5, >20 (14->20) | 10/33%, 17.6, >20 (17->20) |
| B-FOOT | 4/10%, 19.1, >20 | 12/38%, 17.2, >20 (16->20) | 28/71%, 14.3, 15 (10->20) | 7/25%, 18.4, >20 (20->20) | 4/21%, 18.8, >20 |

Steps −0.05 / −0.10R (below what this record length can show for any method): caught in 20 sessions 3-12% / 4-17%,
RMD20 18.8-19.7 / 18.5-19.6, median >20 for all 8. Full table, X2, 5% and 20%: `blockS_C.csv`.
- **Pick (SELECT worlds 4000..5999, −0.40R @26): B-ROLL10, RMD20 12.92**; then B-ROLL5 13.01, B-ROLL20 14.28,
  B-ROLLZ10 14.52, B-ROLLZ5 15.05, B-ROLLZ20 15.21, B-CUM 16.03, B-FOOT 17.23. EVAL repeats it: 12.90.
- Dominant session out (EVAL, −0.40R): B-ROLL10 12.96 without 11-25, 13.02 without the top 3 days; anchor
  14.42 / 14.33; B-CUM 16.48 / 16.41. Per-series values: `blockS_series_C.csv` (`world_set` = EVAL_no1125).
- X2 at 10%: B-ROLL10 12.09, B-ROLL5 12.36, B-CUM 13.52 (uneven), B-ROLLZ10 13.88.
- Paired over the 42 series (EVAL): B-ROLL10 is 1.59 sessions faster than the anchor B-ROLLZ10 (95% 1.39 to 1.81,
  41 of 42 series); B-CUM 1.53 slower (0.55 to 2.41); B-FOOT 2.76 slower (2.18 to 3.32). `c_paired.csv`.
## 5. The three as-is rule points (X1, natural rate per setup per 30 active sessions)
| Live rule shape | natural rate at true edge +0.10 / 0 / −0.10R | −0.40R step: caught in 10 / 20, RMD20 (EVAL) |
|---|---|---|
| B-ROLL10, rolling-10 mean <= 0 | 89.5% / 98.3% / 99.9% — not matchable | 97 / 100%, 4.6 (61% of worlds had already fired) |
| B-CUM, −10R since session 16 | 32.1% / 53.2% / 73.6% (per-series 2% to 62%) | 48 / 76%, 11.5 |
| B-FOOT, day t <= −1.5 with avg R and avg w/o best day <= 0 | 4.8% / 19.3% / 54.0% | 6 / 24%, 18.5 |
## 6. POST HOC and previews (not in PREREG, in no bar)
- **C's re-implementation of the outside primaries** (needed for the as-is comparison; code `c_core.cusum_selfstart`,
  `c_core.bocpd`): 10% thresholds 5.907 (A-CUS-S-k025, CONFIRM 9.91%) and 0.469 (B-BOC-l60-L10, 9.98%).
  At B-CUM's natural 32%: CUSUM RMD20 9.39 vs B-CUM 11.50 (CUSUM 2.1 sessions faster), BOCPD 12.05.
  At B-FOOT's natural 5%: CUSUM 15.32 vs B-FOOT 18.50 (3.2 faster), BOCPD 17.97.
- **Preview of bar (a) with those two copies only (10 of the 12 outside configurations are not in it):** EVAL RMD20
  B-ROLL10 12.90 vs CUSUM 13.42 → Delta = **−0.52** (95% −0.81 to −0.27: the baseline is faster); vs BOCPD 16.47 →
  −3.57. Against the anchor B-ROLLZ10 (a change rule like CUSUM) CUSUM is 1.07 sessions faster (0.99 to 1.14, all
  42 series). Reading: a sequential test beats a rolling mean of the SAME kind by about 1 session, and the bar (a)
  comparison is decided by whether a level rule calibrated at +0.10R counts as the fair baseline (failure 3).
## 7. Real DEV record (arena, alpha 10%, onsets with `repeat` = 0; 333 monitored setup-sessions on 40 series)
| config | X1 alarms (setups) | first .. last | on 11-25 / 10-15 / 11-23 | within ±1 of 11-12 / 11-17 / 11-19 | near_cfg | X2 alarms |
|---|---|---|---|---|---|---|
| B-ROLL5 | 8 (8) | 11-02 .. 12-01 | 0 | 1 | 0 | 3 |
| B-ROLL10 | 9 (9) | 11-02 .. 11-30 | 0 | 2 | 0 | 4 |
| B-ROLL20 | 7 (7) | 11-06 .. 11-30 | 0 | 3 | 1 | 2 |
| B-ROLLZ5 / 10 / 20 | 1 / 1 / 1 | 11-06, 11-09, 11-11 | 0 | 0 / 0 / 1 | 0 / 0 / 1 | 2 / 2 / 1 |
| B-CUM | 8 (8) | 11-05 .. 11-30 | 2 (both 11-25) | 2 | 0 | 5 |
| B-FOOT | 18 (18) | 10-29 .. 11-27 | 1 | 4 | 1 | 7 |

- 53 X1 alarms on 21 setups; chance at a true +0.10R edge is about 1.2 per configuration. 3 of 53 (6%) fall on a
  dominant session (10% of monitored setup-sessions); 13 (25%) within ±1 session of 11-12 / 11-17 / 11-19 (42% of
  them): **no clustering on ledger dates or dominant days**. First series monitored 10-29. `c_alarm_dates.csv`.
- X3 (market-adjusted): B-ROLL10 15 alarms, B-ROLLZ10 0. Alpha 20% (exploratory): B-ROLL10 13, B-ROLLZ10 3, B-FOOT 29.
  Graveyard (separate, in no bar, DEV): B-ROLL10 8 alarms on 8 series between 11-11 and 11-27; B-ROLLZ10 none.
**R-DEV forward statistic (exploratory, IN-SAMPLE; fire dates <= 11-23, windows cut at 12-01, 500 whole-day shuffles):**
| config / series | alarms scored (dates) | G (fired − look-alikes) | day t | placebo p | G on X2 outcomes | without 11-25 | chance alarms |
|---|---|---|---|---|---|---|---|
| B-ROLL10 X1 | 7 (7) + 1 no outcome | −0.140R | −2.0 | 0.088 | −0.137R | −0.144R | 6.2 |
| B-ROLL10 X2 | 2 (2) + 1 no outcome | −0.044R | 0 | 0.311 | −0.115R | −0.087R | 1.8 |
| B-ROLL10 X3 | 12 (9) | −0.029R | −0.2 | 0.186 | −0.003R | −0.034R | 10.5 |
| B-ROLLZ10 X1 / X2 / X3 | 1 / 1 / 0 | −0.058R / −0.058R / — | 0 | 0.10 / 0.11 / 0.78 | — | — | 0.5 / 0.4 / 0.5 |

The one alarm without an outcome had moved to the Graveyard and was idle there (window also cut by the block end),
which biases G towards zero. No `near_cfg` alarm among the X1 scored ones. All references are `pre`.
**Examples of the tool's behaviour — NOT a verdict** (Live, LR8, arena, DEV 10-06..12-01 only, before ARENA):
| setup (B-ROLL10 alarm date) | n | sessions | avg R | w/o best day | best-day share | day t | w/o top 2 | cfg changes |
|---|---|---|---|---|---|---|---|---|
| CWT14-failbrk-pdl-p10-long (11-06) | 870 | 28 | −0.152 | −0.174 | n/a (total <= 0) | −2.45 | −0.193 | 0 |
| L3-gap-slope-fromopen-FD (11-30) | 479 | 32 | +0.060 | −0.008 | 111% | −1.28 | −0.098 | 1 |
| MF4-h40-open-flowsell-FD (11-09, also B-ROLLZ10) | 220 | 28 | −0.276 | −0.309 | n/a | −1.65 | −0.347 | 1 |
| NS5-sma50-flush-oversold-long-FD (11-03) | 46 | 16 | −0.399 | −0.480 | n/a | −2.21 | −0.546 | 1 |

4 of 9 shown; all 9 (8 with a negative DEV average: the rule marks records that are low) in `c_setup_examples.csv`.
## 8. Files and hand-over
Code: `c_core.py` (DEV-cut loader, worlds, detectors, self-test with hand calculations), `c_blockS.py`, `c_alarms.py`,
`c_examples.py`, `forward_test.py` (self-test: hand-calculated G, controls, repeat rule, both blocks on a made-up
panel). Results: `thresholds_C.csv|json`, `robust_C.csv`, `blockS_C.csv`, `blockS_series_C.csv` (3.1 MB), `c_*.csv`,
`alarms_C.csv`, `forward_RDEV_C|A.csv|json`. Scratch kept: `/tmp/kq07/alarms/perm_C.parquet` (rebuilt by
`c_alarms.py`). Runtime: Block S 4.3 min on 3 processes, the rest about 1 min. Nothing committed (stage rule).
