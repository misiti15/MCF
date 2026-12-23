# genfreqfwd: PRE-REGISTRATION (written 2026-12-23 ~02:30 UTC, before any frozen value was computed and before any post-12-21 outcome was read)

Educational only — not financial advice. Research only. Nothing is applied: no seat, queue, rotation, weight, rule or
config change. Any queue-order use of this predictor is an owner decision. Low-rate candidates keep a guaranteed path
to a seat (playing-time rule); nothing is benched or killed.

## What I had seen before writing this
- r2/activerate results (post-hoc, within GEN): screen day-rate ranks Live active rate at Spearman 0.77 by setup and
  0.58 out of time, slope ~1, level too low by ~0.09; verifier stress tests 0.48-0.71 by era. That finding is the
  hypothesis tested here. It is post-hoc; this file turns it into a prospective test.
- r2/activerate/gen_screen.csv (160 GEN picks with frozen run-file screen stats), the column list and first 2 rows of
  research/gen_pool_1222/pool.csv (research branch e96b16b3d4, file commit 961df57b0b), the 12-22 seat roster
  (setups/2026-12-22.json on the mcf-data* branches: 143 GEN seated, 0 setups that were never seated before).
- I have NOT computed the level offset, the per_day -> day-rate mapping or the baseline table below, and I have
  NOT read any journal row dated after 2026-12-21 (the downloaded journals contain a partial 12-22; it is filtered out).

## Gap found before writing (stated so the predictor change is not hidden)
pool.csv does not store the screen's days-with-signal (`all.days` is computed in pool.py but not written), so the
exact screen day-rate cannot be formed for the 200 pool candidates. Re-running the screen needs the 31M-row panel
and the rebuilt 1-minute cache (OOM history, disk ~7 GB free): not done. Pool rows therefore use a MAPPED day-rate
from `per_day` (screen trades per session), defined below and fitted only on the 160 gen_screen rows. Pool-sourced
rows are flagged `dr_src = mapped_per_day` and reported as a separate subgroup. GEN setups from future generator runs
(run files store `all.days`) use the exact day-rate (`dr_src = run_file_days`).

## Frozen quantities (computed by freeze.py right after this file is hashed; values appended in FROZEN.md)
All use Live run 1 data dated <= 2026-12-21 only (truth/setup_sessions.csv), labels as in r2/activerate:
seat-session = (setup, date) seated in ANY account (Graveyard included); active = traded (any account) that date;
rate = active dates / seated dates.
1. OFFSET = median over GEN setups in gen_screen.csv with >= 5 seated dates in 2026-12-02..12-21 (ARENA era, the era
   the forward test runs in) of (ARENA-window rate - screen_day_rate). The mean is reported, not used.
2. MAP: OLS of logit(screen_day_rate) on ln(screen_per_day) over the 160 gen_screen rows (day-rate clipped to
   [0.005, 0.995]). Reported: in-sample and 5-fold CV Spearman / MAE of mapped vs exact day-rate.
3. Baseline B_fs ("family x side mean" for GEN): seat-weighted ARENA-window (12-02..12-21) Live rate of all GEN setups
   with the same spec window (OPEN/AM/LAM/MID/LUNCH/PM/LATE) and side, shrunk to the all-GEN ARENA rate with k = 20
   seat-sessions: (A + 20*g) / (S + 20). Frozen as a table; every ledger row carries its B_fs value.

## Predictions (one frozen row per candidate; schema genfreq/v1; sha256 per row as in r2/predledger writer.canon)
- P_rate = clip(dr + OFFSET, 0.01, 0.99), dr = exact screen day-rate (run file) or MAP(per_day) for pool rows.
- P_tpad = screen trades per signal day = all.n / all.days (exact) or per_day / MAP(per_day) (pool rows). No offset.
- Carried, not predictions: side, window, geom, family (= GEN:<window>:<side>), parent (group stem), spec key,
  name suffix (setup_name without the GEN-<date>-<nn>- prefix, used to match a seated GEN setup to its row), B_fs.
Cohorts: POOL = 200 gen_pool_1222 candidates; UNSEATED = gen_screen picks never seated by 12-22 (if any);
EXIST = the 143 GEN setups seated on 12-22 (secondary only: their own past live rate is known, and active rate is a
stable trait, so a forward test on them is not a clean test and NEVER counts toward the firm bar).
Future GEN picks from new generator runs get a row from the nightly step at generation time (NIGHTLY.md), with the
same frozen OFFSET / MAP / B_fs.

## Out-of-time status (plain)
Until a ledger hash is published somewhere dated (a commit or a brief/Decision Desk line), nothing here is
out-of-time evidence. A setup is scored only if a row for it was hashed AND the hash published BEFORE its first
scored seat-session. Its label window starts at the first session after the later of (its first seat, the
publication date P). Setups seated without a prior published row are excluded and counted.

## Primary scored set and label (all Live run 1)
GEN setups first seated on or after 2026-12-22 whose row was published before the label window starts, with >= 7
seat-sessions in their label window. Label window = the setup's first 20 seat-sessions after window start (capped
so young and old setups are measured alike), truncated at the evaluation date. Silent setups are scored (rate 0).
Setups that leave their seats with < 7 seat-sessions are reported (count, predicted rate) and scored in a sensitivity
with >= 3 seat-sessions, so the scored set is not selected on forward activity.

## Firm bar (single evaluation, no finalist swapping)
Evaluated ONCE, at the first date on the scoring calendar where the primary set has >= 30 setups in >= 20 parent
groups, or at 2027-03-31, whichever comes first. Earlier calendar reads are INTERIM, descriptive, and cannot declare
success. If n < 20 at 2027-03-31: "insufficient, not firm". Each setup is counted once (distinct setups, so the
cluster rule holds); copies (-WBn, -FD, NM-) share a parent group; CIs = 2,000 parent-group bootstrap resamples,
seed 20261223.
F1. Spearman(P_rate, rate) >= 0.40 AND 95% CI lower bound > 0.
F2. Calibration: OLS slope of rate on P_rate, 95% CI contains 1.
F3. MAE(P_rate) - MAE(B_fs) < 0 with paired 95% CI upper bound < 0.
F4. Stated (no threshold): rare (rate < 0.15) predicted >= 0.40, and frequent (rate >= 0.40) predicted < 0.15,
    counts and shares; plus mean bias (P - rate) and 5-bin calibration table.
All of F1-F3 -> FIRM (for this pre-seat active-rate forecast only). Otherwise NOT FIRM, reported plainly.

## Secondary (reported, never part of the bar)
S1. P_tpad vs Live trades per active day (>= 3 active days): Spearman and MAE on log scale, bias.
S2. Quality neutrality: halves split at the median P_rate of the scored set.
    (a) mean per-setup forward Live avg R per trade (LR8 after costs; setups with >= 10 trades; all forward trades to
        the evaluation date), high minus low, parent-group bootstrap CI; trade-weighted version too.
    (b) forward-BAD share (avg R <= 0 and avg R w/o best day <= 0, >= 10 trades), high minus low, CI; not-BAD share by
        the truth verdict rule where reps (15 active / 30 trades) are met.
    "Neutral" = CI includes 0; whether the CI lies inside +-0.05R is also stated.
S3. Realised reps arrivals (15 active and 30 trades, Live) per GEN seat-week (5 seat-sessions), high vs low half.
    Observational only: queue order was not changed, so this is not a policy effect.
S4. Subgroups: dr_src (mapped vs exact), side, cohort EXIST forward rates (descriptive).
S5. Block view: setups grouped by the scoring-calendar block of their window start (distinct setups per block);
    sign of Spearman per block.

## Scoring calendar (data through that date; the 12-21 predledger anchors are kept)
2026-12-31, 2027-01-11, 2027-01-21, 2027-02-01, 2027-02-10, 2027-02-22, 2027-03-03, 2027-03-12, 2027-03-23, 2027-03-31.
The r2/predledger 12-21 ledger (sha256 d36f5a71...6519) keeps its own pre-registration (r2/predledger/PREREG.md).

## Configurations
Primary predictor 1 (P_rate), baseline 1 (B_fs), secondary 1 (P_tpad). OFFSET, MAP and B_fs each have one
pre-specified estimator (no alternatives tried). Total configs = 3.

## Rules
Costs in (LR8). Sources labelled (Live run 1; the screen is the "2-year screen"). Locked block never read (no panel is
read here). No orders, no repo writes, no config. Guardrail rule 26: this is a forecast of activity, not a kill or
bench rule; nothing here proposes one.

---
## Addendum A1 (2026-12-23 ~03:10 UTC; written after freeze.py ran, BEFORE any forward outcome exists or was read)
The original text above is hashed in PREREG.sha256 (7da4b673...). These points do not change the firm bar.
1. Frozen values (freeze.py, FROZEN.json): OFFSET = +0.0339 (median of 116 GEN setups, ARENA window; mean +0.040,
   IQR -0.043..+0.130). B_fs table: 14 window x side cells, 0.257-0.415, all-GEN ARENA rate 0.348.
2. MAP is WEAK: logit(dr) = -1.194 + 0.299 ln(per_day); mapped vs exact day-rate on the 160 gen_screen rows:
   Spearman 0.36 in sample, 0.33 5-fold CV, MAE 0.11. Pool-sourced predictions are therefore compressed
   (P_rate 0.27-0.50, SD 0.06 vs SD 0.14-0.19 for exact rows). Expectation stated now: if most new seats come from the
   pool, the primary set may fail F1/F2 because of the mapped rows, not because screen frequency is useless. The bar is
   NOT changed; the dr_src subgroups are reported (S4) and the exact subgroup on its own cannot be declared firm.
3. Scorer matching: a seated GEN setup matches a frozen row by an order-independent name key (the generator writes the
   same conditions in a different order in names vs sorted run-file conds: 60 of 160 differ). A copy (NM-, -WBn, -FD) of
   a GEN setup matches its parent's frozen row (as in r2/activerate, copies inherit the parent's screen stats) and
   shares the parent group; flagged is_copy.
4. "Previously seated" list = inputs/seated_by_1221.txt (326 setups seated in any account 10-06..12-21, from truth),
   sha256 367cbf46...4c6ab9d2b689d9bdaa0fac98eeff149dc0d34475.
5. Cohort sizes: POOL 200, UNSEATED 17, EXIST 129 (14 of the 143 GEN seated on 12-22 have no run-file screen row:
   3 GEN-POD1022 and copies; they get no row).
6. Disclosure: at the start of this track I ran one `git fetch origin claude/intraday-trading-system-witis4` in
   /home/user/MCF, which updated that remote-tracking ref (no working-tree or branch change). Everything else was read
   with git show / git archive into scratch.
