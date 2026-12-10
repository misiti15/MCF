# P2-A1 pre-registration: cross-setup day-type / market-state entry conditions
*Written 2026-12-10 BEFORE any FIT, VALIDATE or Live gated number was computed. Educational only - not financial advice.*

## Data / engines (never mixed in one number)
- 2-year backtest (5-min lab engine), shared pack `p2/pack/bt_trades.csv.gz`, BOOK-proxy rows only (`book_proxy_ok`), LR8 costs.
  FIT = 2024-10 + 2025-03..2025-08 (thresholds/variants chosen here only); VALIDATE = 2025-09-01..2026-10-31 (verdict 1).
  Locked block 2024-11-01..2025-02-28 is not in the pack and is never read.
- Live, `LIVE_OOS_1102_1208`, `dup_first` lots (verdict 2, contradiction check only). Rule changes inside it: LR8 11-12,
  C3-NS5 11-19, foot race + burst brake 11-20, ARENA 12-02, HALT-SCALE 12-03 (ROT-B5 12-09 is outside the window).
- 57 backtestable study-set setups (orb20_a not backtestable). GEN setups are screen-contaminated on the backtest: every
  finalist is also reported on non-GEN setups alone (information, not a pass criterion).

## The 12 candidate rules (entry gates = SKIP the trade when the condition holds; s = side, +1 long / -1 short)
All features are known at the decision bar (all entries are >= 09:50). Each rule has variants (direction / threshold) and
3 scopes (ALL study-set setups, LONG setups only, SHORT setups only). Grids are fixed here; nothing else is tried.
| id | rule | variants (skip when ...) | n configs (x3 scopes) |
|---|---|---|---|
| R1 | 09:50 drift tag vs side | AGAINST: tag `0950 down` & long, `0950 up` & short; WITH: the reverse | 2 x3 = 6 |
| R2 | SPY gap tag vs side | AGAINST: `gap-down` & long, `gap-up` & short; WITH: reverse | 2 x3 = 6 |
| R3 | SPY trend after 09:50 | s*spy_from0950_pct < -k (against) or > +k (with), k in {0.2, 0.4, 0.6} | 6 x3 = 18 |
| R4 | QQQ trend after 09:50 | s*qqq_from0950_pct < -k or > +k, k in {0.3, 0.5, 0.8} | 6 x3 = 18 |
| R5 | SPY 09:30-09:50 range | spy_or_range_pct > {0.6, 0.8, 1.0} or < {0.2, 0.3, 0.4} | 6 x3 = 18 |
| R6 | SPY gap size | abs(spy_gap_pct) > {0.5, 0.75, 1.0} | 3 x3 = 9 |
| R7 | volatility regime (SPY rv20 proxy) | spy_rv20 > {20, 25, 30} or < {10, 12, 14} | 6 x3 = 18 |
| R8 | breadth vs side | s*(fr_breadth-0.5) < -b or > +b, b in {0.1, 0.2, 0.3}; NaN breadth = KEEP (not gated) | 6 x3 = 18 |
| R9 | stock 09:30-09:50 range | or_range_atr > {1.0, 1.5, 2.0} (NaN = keep) | 3 x3 = 9 |
| R10 | tech-lead / leveraged-ETF proxy (QQQ minus SPY from 09:30) | s*(qqq_from0930-spy_from0930) < -k or > +k, k in {0.2, 0.4, 0.6} | 6 x3 = 18 |
| R11 | big SPY move from open (trend day) | abs(spy_from0930_pct) > {1.0, 1.5, 2.0} | 3 x3 = 9 |
| R12 | SPY from open vs side | s*spy_from0930_pct < -k or > +k, k in {0.3, 0.6, 1.0} | 6 x3 = 18 |
Total configurations = 55 variants x 3 scopes = **165** (all counted and reported).
(No leveraged/inverse ETF bars are in the pack; R10 uses QQQ-vs-SPY as the stated proxy.)

## Fit on FIT (per rule, pick ONE scope+variant)
Eligible config on FIT: kept share of scope rows >= 50%; pooled gated avg R > pooled base avg R; pooled gated avg R w/o best
day > base avg R w/o best day; >= 50% of affected setups improve avg R. Among eligible configs pick the largest pooled
avg R gain. A rule with no eligible config is dropped (reported). The chosen config per rule = finalist; frozen in
`FROZEN.json` before VALIDATE / Live are scored.

## Definitions
- Affected setup = setup in scope with >= 30 book rows in that split and >= 5% of its rows removed by the gate.
- Pooled = all book rows of the affected setups (trade-weighted); also reported: setup-equal-weight mean change.
- Stats for every cell: n, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t (mcf.analytics.robust.day_t).

## Pass bar (verdict) for a finalist
1. VALIDATE (2-year backtest): pooled gated avg R > base AND pooled gated avg R w/o best day > base, over affected setups.
2. VALIDATE: >= 60% of affected setups improve avg R AND no affected setup's avg R gets worse by more than 0.05R.
3. Live (LIVE_OOS dedup, affected = study-set setups in scope with >= 10 lots and >= 5% removed): NOT contradicted, i.e. NOT
   (gated pooled avg R < base AND the session-bootstrap (2,000 resamples of sessions, seed 7) 95% interval of
   gated-minus-base avg R lies entirely below 0). Live per-setup improve/worse counts are reported regardless.
All three = PASS -> propose a Workbench copy spec per affected setup (<parent>-WB<n>, 1 change = the gate).
Anything else = FAIL (reported in full). No re-fitting after VALIDATE is read.

## FROZEN on FIT (2026-12-10T05:08:24Z, before any VALIDATE / Live gated number): see FROZEN.json; R6 and R12 had no eligible config (dropped). 10 finalists, all LONG-scope. fit_all_configs.csv holds all 165 configs.
