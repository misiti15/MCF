Educational only — not financial advice

# KQ-07 HOLDOUT — scored once (change-point detection for setup decay)

Every number: **Live** (paper run 1 closed lots), R after **LR8** costs, arena setup x active session unless a row says
Graveyard. Block S = redraws of the 40 pre-ARENA sessions (2026-10-06..12-01) of 42 surviving setups. HOLDOUT = fire
dates 2026-12-07..12-23, forward windows to 12-30: **all after ARENA (2026-12-02: 1R halved to 0.125% of equity, −2R
per-setup stop on closed R, cost filter 0.15R; halt change 12-03); reference levels estimated before ARENA** for 49 of
the 50 monitored series. Half-day 12-24 and the thin year-end sessions 12-21..12-30 sit inside the forward windows.
Frozen at commit 9b68b1e8 (FROZEN.md) before any row of idx >= 40 was read; `code/holdout_once.py` ran once, all 7
steps without a resume. **Count: 20 configurations; 47 scored runs; 146 calibrated thresholds (+20 reverse transfer);
12 HOLDOUT forward statistics, 2 of them in a bar; 0 post hoc configurations.** Report-only: an alarm is a mark on a
chart, never a verdict on a setup; no rule change is proposed.

## Grades
| Bar | Estimator | Result | Grade |
|---|---|---|---|
| **(a) speed at a matched false-alarm rate** | Delta = RMD20(best baseline) − RMD20(best outside configuration), Block S, X1, 10% rate, −0.40R step at session 26, EVAL worlds, mean of per-series differences, 95% over series | **−0.44 active sessions (−0.68 to −0.22)**: B-ROLL10 12.90 vs A-PH-d025 13.34; the rolling mean is faster on 30 of 42 series | **FAIL** |
| **(b) alarms mean something** | G (fired setup minus <= 3 look-alikes, next 10 calendar sessions), X1, 10%, placebo p from 1,000 whole-day shuffles of 12-07..12-30, Bonferroni over 2 (p <= 0.025) | A-CUS-S-k025: **0 alarms**. B-BOC-l60-L10: **1 alarm**, G −0.142R, p 0.126. Needs >= 8 alarms on >= 4 dates | **INFRA** |
| **Verdict** | (a) fail, whatever (b) says | not earlier than rolling averages | **FAIL** |

## Failures and limits first
1. **No change-point detector beat the best rolling average.** At the same 10% false-alarm rate per 30 active
   sessions, the best of the 12 outside configurations (Page-Hinkley, d 0.25) is 0.44 sessions SLOWER than a plain
   rolling-10 mean on a planted −0.40R drop, and 0.61 slower (−0.89 to −0.34) at −0.60R. BOCPD is 3.6 sessions slower.
2. **Bar (b) could not be tested**: 0 and 1 alarms against 8 needed. About 0.9 chance alarms were expected per
   configuration (267 monitored setup-sessions x 0.35%); minimum detectable gap 0.29R at 8 alarms; 8 chance-level
   alarms need about 2,300 monitored setup-sessions, **about 110 more sessions**; a −0.10R gap needs about 66 alarms.
3. **The one BOCPD alarm is not a timing signal.** It fired on its setup's 16th active session (the first session it
   could alarm) and at least 95% of the shuffled worlds also hold an alarm (placebo alarm count 5%-95%: 1 to 2).
4. **Small drops are invisible to all 20 configurations** (−0.05 / −0.10 / −0.20R caught within 20 active sessions in
   3-13% / 4-18% / 10-33% of worlds): below what this record length can show for any method. Single-setup minimum
   detectable drop 0.39R at 20 sessions / 0.32R at 30 / 0.26R at 45; −0.10R needs 302 sessions (sd 0.62R). This is not a
   detector failure and not evidence that small decay is absent.
5. **The winning baseline is a level rule, so the comparison is not like for like.** B-ROLL10 holds 10% only at a true
   +0.10R edge (27% at 0, 56% at −0.10R); its date transfer is 5.8% / 15.4% (factor 2.7, outside the registered
   factor 2) against 9.7% / 10.2% for A-PH-d025. It marks "this record is low", not "something changed on this date".
6. Block S is survivors' noise from 40 pre-ARENA sessions; nothing here says what the false-alarm rate is under the
   ARENA rulebook. One summary-table bug was corrected after the run (section "Run notes"); no statistic was recomputed.

## Bar (a) in full (Block S; positive = the change-point configuration is faster)
Pair picked once on SELECT worlds (`results/select.csv`): B-ROLL10 (12.92) among 8 baselines, A-PH-d025 (13.38) among
12 outside configurations; all 20 matchable (CONFIRM 9.7-10.0%) and none uneven on X1.
| Plant | RMD20 B-ROLL10 | RMD20 A-PH-d025 | Delta (95% over 42 series) | series where PH is faster |
|---|---|---|---|---|
| **step −0.40R @26 (bar)** | 12.90 | 13.34 | **−0.44 (−0.68, −0.22)** | 12 |
| step −0.60R @26 | 9.14 | 9.75 | −0.61 (−0.89, −0.34) | 11 |
| ramp to −0.40R | 15.98 | 15.78 | +0.20 (−0.03, +0.41) | 25 |
| step −0.40R late (@36) | 12.83 | 12.53 | +0.30 (+0.07, +0.52) | 27 |
| step −0.20 / −0.10 / −0.05R (below what the record can show) | 17.46 / 18.82 / 19.21 | 17.10 / 18.40 / 18.85 | +0.36 / +0.43 / +0.37 | 26 / 34 / 35 |
| step −0.40R, 11-25 out (`Delta_no1125`) | 12.96 | 13.27 | −0.31 (−0.63, +0.01) | 18 |
- Fail by the table: Delta < 1.0 with the interval below 0 at −0.40R and at −0.60R; no plant reaches 1.0.
- Like for like (change rule vs change rule; in no bar): A-PH-d025 is **+1.15 sessions** faster than the anchor
  B-ROLLZ10 (1.09 to 1.21, all 42 series), A-CUS-S-k025 +1.07, B-SR-d10 +0.20, B-BOC-l60-L10 −1.98. About 1 active
  session (1.7 calendar sessions), under the 2.0 the bar asked for. Frozen-reference CUSUM is no better than the anchor.
- As-is rule shapes: at the natural 32% rate of "−10R since session 16" CUSUM needs 9.4 sessions vs 11.5 for the rule
  (BOCPD 12.1); at the 5% rate of the FOOTRACE-EXIT shape CUSUM 15.3 vs 18.5 (BOCPD 18.0). "Rolling-10 mean <= 0" fires on
  89% of no-change setups per 30 sessions: not matchable. Measurement only; no rule change is proposed.

## Bar (b) and the comparison rows (HOLDOUT, Live, after ARENA; reference levels from before ARENA)
267 monitored setup-sessions on 50 series (15-26 per date); 0.93 chance alarms expected per configuration.
| Config | Series | Alarms scored (dates) | No outcome | G | Day t | Placebo p | G on X2 outcomes | G w/o carry | Chance alarms, mean (5-95%) |
|---|---|---|---|---|---|---|---|---|---|
| **A-CUS-S-k025** (bar) | X1 | **0** | 0 | — | — | 0.90 | — | — | 0.8 (0-1) |
| **B-BOC-l60-L10** (bar) | X1 | **1 (1)** | 0 | −0.142R | n/a | 0.126 | −0.322R | −0.142R | 1.2 (1-2) |
| B-ROLL10 (comparison) | X1 | 5 (4) | 1 | −0.041R | −0.5 | 0.233 | −0.036R | −0.034R | 4.4 (2-7) |
| B-ROLLZ10 (comparison) | X1 | 0 | 0 | — | — | 0.49 | — | — | 1.2 (0-2) |
| A-CUS-S-k025 | X2 | 1 (1) | 0 | −0.193R | n/a | 0.017 | −0.140R | −0.193R | 1.3 (0-3) |
| B-BOC-l60-L10 | X2 | 2 (2) | 0 | −0.007R | n/a | 0.64 | −0.153R | −0.007R | 2.0 (1-3) |
| B-ROLL10 | X2 | 2 (2) | 0 | −0.142R | n/a | 0.151 | −0.222R | −0.142R | 2.2 (1-4) |
| B-ROLLZ10 | X2 | 1 (1) | 0 | −0.193R | n/a | 0.013 | −0.140R | −0.193R | 0.8 (0-2) |
| A-CUS-S-k025 / B-BOC-l60-L10 | X3 | 0 / 1 | 0 | — / −0.142R | n/a | 0.81 / 0.124 | | | 0.3 / 1.3 |
| B-ROLL10 / B-ROLLZ10 | X3 | 7 (6) / 0 | 0 | +0.075R / — | +0.6 | 0.49 / 0.95 | | | 4.5 / 0.0 |
- Both bar rows have fewer than 8 alarms and fewer than 4 dates, and neither meets "partial" (needs >= 4 alarms): INFRA.
- The two X2 rows with p 0.013 / 0.017 are **one and the same alarm** (one setup, 12-23, 4 forward sessions in the thin
  year-end week). X2 is secondary and in no bar; one alarm among 12 forward statistics cannot support a claim.
- B-ROLL10's 5 scored alarms sit at the chance count of the shuffled worlds (4.4) and its G is inside the placebo range
  (5%-95%: −0.15R to +0.23R). By `ref_era`: pre 2 alarms +0.011R, straddle 3 alarms −0.093R. 36% of the fired setups'
  forward sessions were in the Graveyard. The one alarm without an outcome had moved to the Graveyard and was idle
  there, which biases G towards zero.

## Alarm lists, all 20 configurations (X1, 10%, one alarm per series per 10 calendar sessions; no forward statistic for 16)
| Family | HOLDOUT alarms per configuration | Chance | ARENA band 12-02..12-04 (in no bar) |
|---|---|---|---|
| CUSUM / Page-Hinkley (6) | 0, 0, 0, 0, 0, 1 (A-CUS-F-k050, 12-23) | 0.93 flat; shuffled worlds 0.6-0.9 | 0 |
| BOCPD (4) / Shiryaev-Roberts (2) | 1 (l60-L10), 1 (l20-L10), 0, 0 / 0, 0 | shuffled worlds 0.2-1.2 / 0.6-0.7 | 2 (both L5 settings, 12-04) |
| Rolling mean vs early level (3) | ROLLZ5 1, ROLLZ10 0, ROLLZ20 1 | 0.93 flat | 0 |
| Rolling mean, level (3) | ROLL5 5, ROLL10 6, ROLL20 4 | ROLL10 shuffled worlds 4.8 (2-7) | 3, 1, 2 onsets |
| B-CUM / B-FOOT (threshold from the old rulebook) | 1 / 13 (11 straddle, 4 carry) | 0.93 flat at a true +0.10R edge | 1 / 2 |
- **The 12 outside configurations raised 3 alarms in total; their shuffled worlds average 8.4.** Change rules were
  quiet through ARENA and after it: fewer alarms than chance, so nothing to read as "edges stopping".
- The level rules fire far above 0.93 because that rate assumes a true +0.10R edge; most monitored records are below
  it. B-FOOT's 13 alarms measure records that are low under a threshold set before the −2R per-setup stop.
- By date (all 20, X1): 12-02 4, 12-03 1, 12-04 5 (ARENA band, a known rulebook change, never "decay"); HOLDOUT 34
  alarms on 13 dates, 1-5 per date; busiest 12-09 (1 ledger entry) and 12-18 (0 entries), 5 each; days with 4-7 ledger
  entries (12-07, 12-15, 12-17, 12-21) hold 1, 4, 3, 1. No clustering on ledger dates.
- Graveyard (separate, in no bar; the four configurations): 2 HOLDOUT onsets (B-ROLL10 1, B-ROLLZ10 1), outside primaries 0.

## Setups behind the HOLDOUT alarms of the four configurations — examples of the tool, NOT a verdict
Record = Live, LR8, arena lots through the fire date; **every record spans ARENA 12-02** (1R halved, −2R stop), so the
level before and since is shown and must not be read as decay. Day t = t of per-session mean R. Best-day share "n/a" =
total R <= 0. Forward = mean of per-session mean R over the next 10 calendar sessions (active sessions).
| Setup | Alarm (config) | n | Sessions | Avg R | w/o best day | Best-day share | Day t | w/o top 2 days | Avg R before / since ARENA (sessions) | Forward (sessions) vs look-alikes |
|---|---|---|---|---|---|---|---|---|---|---|
| RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 | 12-09 (ROLL10, carry) | 94 | 16 | −0.128 | −0.169 | n/a | −1.48 | −0.212 | −0.110 (10) / −0.159 (6) | −0.115 (10; 3 in Graveyard) vs −0.054 |
| GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long | 12-11 (BOC-l60-L10) | 62 | 16 | −0.023 | −0.129 | n/a | −0.71 | −0.183 | +0.098 (12) / −0.437 (4) | −0.151 (7) vs −0.008 |
| same setup | 12-18 (ROLL10) | 104 | 19 | +0.010 | −0.056 | 521% (12-16), `1 day` | −0.90 | −0.144 | +0.098 (12) / −0.066 (7) | −0.151 (4) vs −0.060 |
| orb20_a | 12-11 (ROLL10) | 59 | 30 | −0.170 | −0.273 | n/a | −1.55 | −0.355 | −0.101 (25) / −0.777 (5) | +0.008 (7, all in Graveyard) vs −0.208 |
| GEN-261023-10-MACDhge0p12-VWAPcrossesle0-EMAdiffge0p16-LUNCH-BRvwlt0p4-hold-long | 12-15 (ROLL10) | 36 | 16 | −0.412 | −0.521 | n/a | −2.32 | −0.562 | −0.541 (10) / −0.233 (6) | no outcome (2 sessions; moved to Graveyard, idle) |
| GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | 12-18 (ROLL10) | 108 | 16 | −0.096 | −0.312 | n/a | −1.04 | −0.423 | −0.037 (10) / −0.209 (6) | −0.254 (3) vs −0.095 |
| RW7-gapdn-bounce-early-short-FD | 12-23 (ROLL10; also CUSUM and ROLLZ10 on X2) | 1,405 | 50 | −0.048 | −0.080 | n/a | −2.16 | −0.107 | −0.046 (34) / −0.054 (16) | −0.164 (4) vs +0.029 |
No config changed under these ids before the alarms. All seven rows were already negative on avg R w/o best day
at the alarm: the rolling rule marks records that are low. Samples of 36-108 lots are thin; nothing here is a call on a setup.

## Run notes (integration)
- Cross-check before the freeze: the three analysts' worlds are identical (difference 0.0), the anchor B-ROLLZ10 has
  threshold 3.011043 and CONFIRM 9.875% in all three codes, and C's copies of the two outside primaries equal the
  owners' (`results/crosscheck.json`). DEV-band onsets were unchanged by the full-record run (30 / 18 / 289 rows).
- Integration reading 1 (FROZEN 6.1, fixed before the run): real onsets at idx 33..42 were copied into every placebo
  world so the `repeat` and control rules treat both alike (A 0, B 9, C 38 onsets). `forward_test.py` unchanged.
- **Correction after the run (`code/holdout_fix.py`, no statistic recomputed, no grade affected):** the summary table
  showed "placebo alarms 0.0" for B-CUM, B-FOOT, B-ROLL5 and B-ROLL20; no placebo worlds exist for those four (the zeros
  were the copied history onsets). The fields are null in `results/holdout.json`.
- Nothing was looked at with another H, alpha, control rule or threshold. No POST HOC analysis was run on the HOLDOUT.
- Files: `results/holdout.json`, `alarms_holdout.csv` (all onsets from 12-02 on, every configuration, 10% and the 20%
  alternate, labelled), `forward_HOLDOUT_A|B|C.json`, `alarms_<X>.csv` (full record) and `alarms_<X>_dev.csv`,
  `holdout_steps.json`. Scratch kept for the next stage: `/tmp/kq07/alarms/perm_<A|B|C>.parquet` (+ `_raw`).

## What this does and does not say
- It says: on Live records this short, sequential change-point tests are **about 1 active session faster than a
  rolling mean of the same kind and no faster than the best rolling average**, on a planted −0.40R drop in redrawn
  pre-ARENA sessions of 42 surviving setups, at a matched 10% false-alarm rate per 30 active sessions. Even the best
  tool needs a median 12-14 active sessions (20-24 calendar sessions) to see a −0.40R drop.
- It does not say that setups do not decay, that small decay is absent, or that an alarm is uninformative: the real
  record had too few alarms to test (needs about 110 more sessions). Salvage worth a later look, as measurement only:
  CUSUM at the natural rates of the existing rule shapes was 2-3 sessions faster than those shapes in Block S.
