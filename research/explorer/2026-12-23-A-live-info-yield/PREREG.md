# PREREG — A1 live-information yield (Explorer-A, written 2026-12-23 ~10:55 ET)

Educational only — not financial advice. Research only; nothing is applied. Source: **Live** (paper, run 1), LR8 R after costs.

**Question.** Which accounts / setup families turn seat-sessions into active days fastest, and can seat *placement*
(which account, which family mix) raise active days per seat without crowding?

## Seen before writing
- accel_1222 (all of its report), incl. 58% silent (61.7% ARENA), family-mean rho 0.59, GEN screen day-rate rho 0.77/0.58
  (post-hoc), lost decision bars 0.7%, winners per seat-session equal by source.
- While checking the rebuild: totals only (46,526 trades to 12-21; 176 seated / 67 active per ARENA session), only 7
  setups changed testing account inside ARENA, no setup sits in two testing accounts on one day; one account's (Testing D)
  skip-reason counts. **No** per-account, per-family or placement activity figure had been computed.

## Data and definitions
- data/ built by build.py: 55 sessions 2026-10-06..12-22 (12-22 is new; accel never saw it). 12-23 is not used.
- Testing accounts = primary(H), testing(G), testing2(A), explore1(B), livelab(C), testingd/e/f, gen. Graveyard is excluded
  everywhere except where named.
- seat-session = setup enabled in an account on a date. active = it closed >= 1 Live trade that date. rate = active / seated.
- Windows: PRE = 10-06..12-01 (old rules); ARENA-A = 12-02..12-11 (8 sessions); HOLD = 12-14..12-22 (7 sessions). 12-02 is
  the ARENA rule change (1R = 0.125%, -2R per-setup stop, 400 slots), so PRE->ARENA mixes drift with that change.
- Skip buckets. PLACEMENT-FIXABLE (depend on who shares the account): already_in_symbol, opposite_side, twin, lot_cap,
  slots, buying_power, halted/halt/shock. NOT FIXABLE by placement: spread, cost_filter, not_shortable, liquidity_cap,
  setup_daily_loss, burst_brake (per setup), max_positions_setup, passed, quote, rejected, other.

## Tracks (one primary configuration each; any extra is labelled [added] and counted)
- **T1 silence waterfall (ARENA).** Each silent testing seat-session is: no signal / signals all blocked by NOT-FIXABLE only /
  at least one PLACEMENT-FIXABLE block / other (submitted, not filled). The placement ceiling = share of silent
  seat-sessions with >= 1 placement-fixable block, i.e. the most active days that any re-seating could recover.
- **T2 account effect.** (a) ARENA, expected rate from setup-level history elsewhere is thin (7 movers), so: account rate minus the rate
  expected from its family x side mix (expectation leave-account-out), with session-cluster bootstrap CI and a permutation of
  setups across accounts (1,000 draws, seed 1223) for the spread across accounts. (b) Movers over the whole window
  between testing accounts: within-setup change in rate, date fixed effects. (c) Variance shares of `active`:
  setup / date / account.
- **T3 placement counterfactual.** Using ARENA signals: re-seat setups over the 9 accounts (same seat counts per account)
  to minimise same-symbol conflicts, learned on ARENA-A, scored on HOLD: active seat-sessions recovered and
  conflict blocks, vs the actual seating and vs 200 random seatings. Also the crowding slope: does a setup's blocked share rise with seats in
  its account?
- **T4 family mix and seat order.** Does a family's (truth `family_of`; GEN split by window x side) rate on PRE predict its ARENA rate,
  and ARENA-A predict HOLD? Spearman + seat-weighted MAE vs the global mean, families with >= 10 seat-sessions in both windows.
  Then PROJECTION: active days and reps-gate arrivals per week from 40 added seats under the current mix vs the best 3 families
  chosen on ARENA-A and valued at their HOLD rate.
- **T5 is an active day really new information?** Within-family vs between-family correlation of daily mean R on common active days;
  share of trades that duplicate another testing setup's symbol+side within 10 minutes the same day; effective
  independent active days per seat-session by family (active days / design effect). Re-rank families on it.

## Bar
A placement or mix lever is **PASS** only if, on HOLD, it gives >= +5% (relative) active seat-sessions, the session-clustered 95% CI
excludes 0, the placement-fixable blocked share of signals does not rise by > 1 point, and the independent verifier reproduces it.
Right sign but missing the CI or size = **PROMISING**. Otherwise **FAIL**. T1's ceiling below 5% closes account placement regardless of T3.
No R-based selection and no kill/bench suggestion comes out of this study (rule 26; playing-time rule: low-activity setups keep their seats).
Any cited setup record shows avg R, w/o best day, best-day share and day t.
Planned configurations: T1 1, T2 3, T3 2, T4 2 + 1 projection, T5 3 = 12.
