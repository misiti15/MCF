# Move Hunt swarm - SHORT-SIDE BIG MOVES IN EASY-TO-BORROW NAMES + VOLATILITY: pre-registration

*Educational only - not financial advice.* Written 2026-12-10 BEFORE any rule below was scored on outcomes. The only
look at the data before this file: gate FREQUENCIES at the 09:50 bar on FIT (no outcome column read): VXX fromOpen
q90 +1.41% / q95 +1.95%; crowded-minus-all fromOpen spread q05 -0.74% / q10 -0.64%; gap-fill-failure ~2.2 names/day
at 09:50; distribution-day names ~13/day (prev_rvol >= 1.5) / ~2/day (>= 2.5); ETB-tradable atr_pct_d q70 3.5%.
Also found (no outcomes): the only vol ETPs in the liquid universe are VXX and UVXY, and neither is easy to borrow
(ETB in 10% / 16% of the 50 live snapshots; UVIX 0%), so a vol-ETP SHORT cannot be traded -> vol ETPs are used only as
a day-type GATE (setup SE-4).

Engine for every money number: **2-year screen** (E2 lab frames, 5-min bars, mcf.research.gates.lab_trades: entry at
the decision-bar close, lab exits precomputed in the frames, flat 15:55, LR8-basis production costs with the
time-of-day multiplier, one trade per symbol-day). No new simulator (ENG1-A). Same frame/context/day-flag join as
pack scripts/score_rule.py. Locked block 2024-11-01..2025-02-28 never read (lib.months()). Splits fixed by the pack:
FIT 149 sessions, VALIDATE 294 (never used to choose), LIVE_OOS 23 (2026-11-02..12-03, frames end 12-03); Live
catalogue (pack live_capture.csv, primary_set, short side, 10-29..12-09) for the capture check where frames exist.

## Prior work checked (no re-test without a new mechanism)
- Gap fades at/near the open fail (W6 P1 gap fades -0.157/-0.187R; mh-1104/1105 gap-up-vs-falling-tape: relative edge
  on crash mornings only, VALID -0.184; LV3 gap-up half-fill short TRAIN +0.040 / VALID -0.157; TM3 gap-up power-hour
  short -0.17/-0.09; BEG-04 quiet gap fade parked; papers-1119: overnight gaps do not revert). **SE-1 is not a fade:**
  it waits until the gap has FULLY failed (price below the prior close = every gap buyer under water) and trades with
  the established intraday direction ("opening moves follow the day's direction").
- PR2 decoupled quiet-tape breakdown short (TRAIN -0.123 / VALID -0.094): a breakdown with NO cause. SE-2 requires a
  cause (unfinished heavy-volume distribution from the prior day).
- Momentum-crash guards in long-hold momentum (sat1010-rw-mom-crashguard) were a daily guard, not an intraday short.
  SE-3 is new: intraday de-grossing read from the crowded basket's own tape.
- Vol-ETP beta tag (swing1103-L1) was a long-side filter; untestable on lab (8 trades). SE-4 uses VXX only as a gate.
- Open-drive swarm (OD-A) already runs OR breaks with the SPY tape on wide-OR names both sides; SE-4 differs by the
  vol-shock day gate and the high-ATR universe; overlap will be measured and reported.

## C3-MECH easy-to-borrow short universe flag (built here)
`etb_universe.csv`: symbol, etb_rate, etb_snaps, etb_ok = etb_rate >= 0.90 AND etb_snaps >= 10 (the pack's short_ok
plus a minimum-snapshot guard). Every setup here trades ONLY etb_ok names (the harness's short_ok AND etb_snaps >= 10).
Caveat kept everywhere: not point-in-time (snapshots 10-07..12-09), optimistic for 2024-25.

## Common rules (all four setups, SHORT only)
- Universe: pack `liquid` AND `tradable` (outside earnings +-4 days, no leveraged/inverse/vol fund) AND etb_ok,
  unless a setup says otherwise. Decision window starts 09:50 (bar close) at the earliest. Flat by 15:55 (engine).
- Entry: the decision-bar close; one trade per symbol-day per config (first qualifying bar).
- Stop/target: lab geometry, R = 0.25 x daily ATR: t1s1 (+1R/-1R), t05s1 (+0.5R/-1R), t1s05 (+1R/-0.5R); else flat 15:55.
- Max entries per day: 10 per config (earliest bar first, ties by larger or_range_atr). Uncapped n reported too.
- Every number: n, sessions, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t; RANDOM
  baseline = same symbol-days, a random bar in the config's window (etb_ok), same geometry/costs (harness method).
- Move-hunt metrics: precision = share of fired symbol-days that are top-25 SHORT movers (h90 or rod) of the session,
  vs the base rate of the setup's own universe (tradable & etb_ok); capture = share of the session's top-25 short movers
  (rod OR h90; all, and the tradable & etb_ok subset) that the setup ENTERS before the move's extreme time.
- Live capture lift: on Live catalogue days with frames (10-29..12-03 -> 11-02..12-03), short-side primary_set moves the
  setup would have entered (same symbol-day, entry bar <= the move's extreme time) that the live book did NOT catch.

## Setups and grids (12 configs each, 48 total; + 0 extra)
### SE-1 GAPFAIL - full gap-fill failure short
Mechanism: a gap up of G% is a bet placed before the open by pre-market and opening buyers. Once the price trades
back BELOW the prior close the whole gap has failed: every buyer since the prior close is under water, their stops sit
just below the prior close / open, and the market has publicly rejected the overnight catalyst. The liquidation of
those positions and the repricing of the failed news is the move; it is knowable at the bar the prior close is lost.
Rule (each bar 09:50..12:00): gap >= G; price below the prior close ((1+gap/100)(1+fromOpen/100) < 1); below VWAP.
Grid: G in {1.5, 3.0} x U in {tradable, liquid non-leveraged incl. earnings days (earnings window allowed)} x geom 3.

### SE-2 DIST2 - second-day distribution breakdown
Mechanism: a heavy-volume (prev_rvol >= V) down day (ret_1d <= -1.5%) that CLOSED in its bottom 30% (prev_close_loc
<= 0.3) leaves an unfinished seller: big holders liquidating over several sessions. When today's price breaks below
yesterday's low, the remaining seller plus the stops under that low meet thin bids. Knowable at the break bar.
Rule (each bar 09:50..E): prior-day gates above; price below the prior-day low (dist_pdl_atr < 0); below VWAP; the
name weaker than its sector at 09:50 (rel_sector_fo < 0).
Grid: V in {1.5, 2.5} x E in {1100, 1300} x geom 3.

### SE-3 MOMUNWIND - crowded-momentum de-grossing day
Mechanism: momentum winners are crowded, often levered positions. On de-grossing days the holders sell the whole
crowded basket at once (momentum crash). The basket's own underperformance versus the market at the decision bar
reveals a de-grossing day; such flows are worked through the session, so the weakest crowded names keep falling.
Crowded = ret_20d >= the session's 90th percentile of the liquid universe (prior-close data, known pre-open).
Day signal at the bar: median fromOpen(crowded) - median fromOpen(all liquid) <= -K (computed per bar, cross-section).
Rule (each bar 09:50..E): crowded name, etb_ok/tradable, fromOpen <= -1.0%, below VWAP, day signal on.
Grid: K in {0.5, 1.0} x E in {1100, 1300} x geom 3.

### SE-4 VOLSHOCK - vol-shock morning, high-beta breakdown
Mechanism: a jump in VIX futures (VXX up V% from its open at the bar) with SPY down means risk is being cut by
volatility-targeting / risk-parity funds and short-gamma dealers, who sell more as prices fall. The highest-ATR names
fall the most in such flows. A name at a new session low below VWAP on such a bar is where the flow hits.
Rule (each bar 09:50..E): VXX fromOpen >= V AND spy_fo <= -0.3; name atr_pct_d >= 3.5 (FIT q70 of tradable ETB);
fromOpen <= -1.0; within 0.05 ATR of the session low (dist_lod_atr <= 0.05); below VWAP.
Grid: V in {1.0, 2.0} x E in {1100, 1300} x geom 3.

## Selection and pass bars (binding)
- Per setup, the FINALIST is the config with the best FIT capped avg R (FIT only; ties -> more FIT trades). VALIDATE
  and LIVE_OOS are looked at once for the finalist; all 48 configs reported.
- **Move-hunt PASS** (finalist): FIT precision >= 3x its universe base rate AND VALIDATE precision >= 2x; VALIDATE avg R
  > 0; VALIDATE avg R w/o best day > 0; VALIDATE beats RANDOM by >= 0.03R; VALIDATE day t >= 1.5; best-day share < 50%;
  FIT and VALIDATE >= 100 trades each.
- **Top-10 standard (research/ultimate_1119/top10/PLAN.md), T1 analogue in this engine** (labelled: the 2-year screen,
  not bench10; T2 not available here -> Tier A at best "T1-only"): FIT+VALIDATE combined avg R >= -0.0383, VALIDATE
  avg R >= -0.0464, w/o best day >= -0.0674 (combined) / -0.0781 (VALIDATE). MET-T1 if all hold.
- **REALLY BAD:** combined avg R <= -0.05 with day t <= -2.0, OR avg R < -0.03 on FIT AND VALIDATE (T2 missing ->
  the fallback leg of PLAN.md). Otherwise DEBATABLE.
- Mechanism falsified if the finalist is not better than RANDOM on VALIDATE.
