# P2-A2 pre-registration: cross-setup trade management (pile-ups, crowding, index turns, give-back)
*Written 2026-12-10 BEFORE any FIT, VALIDATE or Live rule number was computed (only a FIT base descriptive by side /
hour / crowding quintile was looked at to size the grids). Educational only - not financial advice.*

## Prior results this must not repeat (no re-proposal without a new mechanism)
- Giveback programme (10-19, 11-19, 11-20): ~22,000 configs of time cuts, trails, partials, profit locks, breakeven stops,
  0 pass ("holding beats cutting"); lock-in shadows H1 -27.6R / L3 -77.3R; LEASH K11/K12 negative; TP1; B8; book-wide
  time stops (sw-w4-book-exits) and late profit lock (sat1024) failed.
- swing1118-L15 (stock-level EOD loser short cover, 15:30, <= -2% from open): backtest near-miss FAIL; swing1130-L20
  (losing-sector short cover 15:00): FAIL. L3 up-morning delay, L6 counter-index entries: FAIL.
- Guardrail STOP2 / rule 26: cross-setup entry caps (prior 0/31 per-setup conditions passed, research/crunch/w4_conditions).
  Owner 12-09 override is for research only.
- New mechanisms tested here: (a) exits/entries triggered by an INDEX-level intraday turn (SPY reversal off its running
  low/high after 09:50), the correlated-squeeze mechanism behind the 11-18 / 11-30 late give-backs and the 12-09 long
  pile-up - not stock-level, not sector-level, not a clock-time cut; (b) give-back locks applied ONLY to trades entered
  inside a same-direction crowd (correlated exposure), never book-wide; (c) crowding gates (only as a cap-like test, must
  pass the bar).

## Data / engines (never mixed in one number)
- **2-year backtest (5-min lab engine)**: shared pack signals (bench10 signal stage, witis4 snapshot 6d1a20cb) + the
  existing path simulator `mcf.research.generator.data.sim` (no new simulator: exit rules are expressed only through its
  own inputs - the path end index `dend` and the trail parameters `trr`/`tra`). BOOK-proxy rows only (`book_proxy_ok`).
  LR8 costs + 1.2 bp short borrow. FIT = 2024-10 + 2025-03..08 (grids chosen here only); VALIDATE = 2025-09-01..2026-10-31
  (verdict 1; exit rules re-simulated on VALIDATE only for the ONE frozen config per rule). Locked block never read.
- **Live** `LIVE_OOS_1102_1208`, `dup_first` lots (verdict 2 = contradiction check). Entry gates: lots removed.
  Exit rules: counterfactual on the ACTUAL Live lot (actual fill, actual exit) with the alternative exit marked on Alpaca
  5-min SIP bars (p2/live_work/bars5.parquet): alt R = r_lr8 + side*(alt_px - actual_exit)/|entry-stop| - (1c+1bp)/|entry-stop|
  (extra exit cost charged to the alternative, +2c more if the alternative exit is a stop). Labelled
  "Live + 5-min counterfactual exit". Rule changes inside the window: LR8 11-12, C3-NS5 11-19, foot race + burst brake
  11-20, ARENA 12-02, HALT-SCALE 12-03.
- SPY intraday state (both sources, same definition): spy_fo(t) = SPY 5-min close at bar-close time t / day open - 1 (%),
  t = 09:50..15:00 (BT: lab context `spy_fo`; Live: Alpaca SPY bars, open = first 09:30 bar open).
  bounce(t) = spy_fo(t) - min_{09:50<=u<=t} spy_fo(u); drop(t) = max_{09:50<=u<=t} spy_fo(u) - spy_fo(t).
  Short turn bar Ts(theta, T0) = first t >= T0 with bounce(t) >= theta; long turn bar Tl = first t >= T0 with drop(t) >= theta.
- Crowding proxy (both sources, same definition): number of study-set signals/lots (all 58 setups, same side) with
  decision time in the prior 60 minutes (BT: pack `studyset_same_dir_sigs_prev60m`; Live: rebuilt the same way from Live
  dup_first lots of the 58). Levels are not comparable across sources, so thresholds are PERCENTILES: BT threshold =
  FIT book-row percentile; Live threshold = the same percentile of the Live `pre_1102` window (before the OOS window).

## The 7 candidate rules (47 configurations, all counted and reported)
| id | rule | grid | configs |
|---|---|---|---|
| X1 | INDEX-TURN SHORT COVER: every short open at the short turn bar Ts (entered at a bar < Ts) is closed at the Ts bar close | theta in {0.4, 0.6, 0.8, 1.0}% x T0 in {11:00, 13:00} | 8 |
| X2 | INDEX-TURN LONG EXIT (mirror): every long open at Tl is closed at the Tl bar close | same grid | 8 |
| X3 | CROWD-ONLY GIVE-BACK LOCK: trades entered with crowding >= FIT p80 (per side) get a trail trr R behind the best close-to-extreme once +tra R (a tighter existing trail is kept; targets/stops unchanged) | (tra, trr) in {(1.0,0.5), (1.0,1.0), (1.5,0.5), (1.5,1.0)} | 4 |
| G1 | CROWDING ENTRY GATE: skip the entry when crowding >= FIT percentile p | p in {80, 90, 95} x scope {all, long setups, short setups} | 9 |
| G2 | NO SHORTS INTO AN INDEX TURN: skip a short entry at t >= T0 when bounce(t) >= theta | theta {0.4,0.6,0.8,1.0} x T0 {11:00,13:00} | 8 |
| G3 | NO LONGS INTO AN INDEX ROLL-OVER (mirror; the 12-09 11:00-12:00 long pile-up) | same grid on drop(t) | 8 |
| G4 | MIDDAY LONG CROWD WINDOW: skip long entries 11:00 <= t < 12:30 when crowding >= p | p in {80, 90} | 2 |
Total = 47. Nothing else is tried. Crowd-aware entry ordering is NOT testable here (the 5-min engine has no slot/book
model) and is reported as untested.

## Fit on FIT (per rule, pick ONE config)
Eligible: pooled avg R (affected setups) > base; pooled avg R w/o best day > base; >= 50% of affected setups improve avg R;
gates also need kept share >= 50% of in-scope rows. Pick the largest pooled avg R gain. No eligible config -> rule dropped
(reported). Chosen configs are frozen in `FROZEN.json` before any VALIDATE / Live rule number is computed.

## Definitions
- Affected setup: in scope, >= 30 book rows in the split (Live: >= 10 lots) and >= 5% of its rows removed (gates) or
  with a changed R (exits).
- Pooled = all rows of the affected setups (trade-weighted); setup-equal-weight mean change also reported.
- Every cell: n, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t (mcf.analytics.robust.day_t).

## Pass bar (same as A1)
1. VALIDATE: pooled rule avg R > base AND pooled rule avg R w/o best day > base (affected setups).
2. VALIDATE: >= 60% of affected setups improve avg R AND no affected setup worse by more than 0.05R avg R.
3. Live: NOT contradicted = NOT (rule pooled avg R < base AND the session-bootstrap (2,000 resamples of sessions, seed 7)
   95% interval of rule-minus-base avg R entirely below 0). Live per-setup improve/worse counts reported regardless.
All three = PASS -> Workbench copy spec per affected setup (<parent>-WB<n>, 1 change). Else FAIL. No re-fit after VALIDATE.
GEN setups are screen-contaminated on the backtest: finalists also reported on non-GEN setups alone (information only).
