# MH sector / index family: pre-registration (written 2026-12-10 BEFORE any rule was scored)

*Educational only - not financial advice.* Agent: Move Hunt swarm, family "sector / index leadership and dispersion".
Nothing here changes a setup, exit, config or account. Source: 2-year screen (E2 lab frames, 5-min bars,
mcf.research.gates.lab_trades, LR8-basis production costs with the time-of-day entry multiplier, one trade per
symbol-day). Locked block 2024-11-01..2025-02-28 never read. No new simulator: the runner (run_sx.py) is a batch wrapper
around the pack's score_rule.py logic (same lab_trades call, same RANDOM baseline: same symbol-days, a uniformly random
in-window bar, same side / geometry / costs).

## Prior work checked (do not re-test without a new mechanism)
- RS vs SPY (t4 / rw-t4_long_nomf, 579 configs): holdout failed. ex30-XS2 leader on red tape: TRAIN -0.167 / VALID -0.126.
- Sympathy laggard catch-up vs SPY (ex30-PR1): -0.039 / -0.052. MH4 open group move (residual peer groups, 09:40-09:50
  entries): parked; laggards had a positive DAY-MATCHED excess (+0.075..+0.157R) hidden by market direction.
- Leader/laggard spread (bdi1028): negative. Residual 5-min spread fade/momentum (sw-w2-rv-stock-etf, 324 configs): all negative.
- Inverse-buy substitution for skipped shorts (inv-1120): FAIL live -20.6R; not re-tested here.
- New in this study, and why it is not a re-test: (1) the DIRECTION comes from an abnormal move of the name's own
  industry ETF (sector-flow day), not from SPY or a residual spread; (2) the peer ETF is data-driven (residual daily
  correlation, 32 industry/sector ETFs, FIT only) instead of the 11-SPDR map (which put 352 names in XLB);
  (3) the leveraged-fund setup uses the documented end-of-day rebalancing flow; (4) the lone-mover setup requires a
  QUIET sector plus volume, i.e. a stock-specific repricing, not relative strength vs the index.

## Shared definitions (all at the decision-bar close, all point-in-time)
- `atrpct` = atr_d / close x 100 (daily ATR in % of price). `nm` = fromOpen / atrpct (the name's move from the open in its own daily ATRs).
- `em` = the peer ETF's fromOpen / its atrpct at the SAME bar; `sm` = SPY's, same bar. Peer ETF, `peer_corr`, `peer_beta`
  from peermap.csv (build_peermap.py: best residual-vs-SPY daily correlation among 32 ETFs, FIT sessions; 44 late listings use their first 120 open sessions).
- Universe: `tradable` (liquid floor adv20 >= $95M, price >= $5, ATR >= 1%; outside the earnings +-4-day window; no leveraged / inverse / vol fund),
  except SX3 (funds only). Shorts only `short_ok` (ETB >= 90% of live snapshots; optimistic for 2024-25).
- Stop / target: lab geometries, 1R = 0.25 x daily ATR: t1s1 (target +1R, stop -1R) and t1s05 (target +1R, stop -0.5R: the 2:1 version, chosen because a big-move hunt wants the larger reward per unit risk; the lab has no wider target). Time stop: flat 15:55 (precomputed in the frames).
- Max entries per day: 10 per config (first qualifying bar per symbol-day; earliest bars first, ties broken by signal strength).
- Splits: FIT 149 sessions (2024-10 + 2025-03..08), VALIDATE 294 (2025-09-01..2026-10-31), LIVE_OOS 23 (11-02..12-03, frames end 12-03).

## SX1 SECTOR-SURGE LEADER (both sides) - 16 configs
Mechanism: on a day when one industry ETF moves far beyond the market (sector news, commodity move, rotation flow),
the flow comes in through ETF creations and sector funds and is worked over hours; the members already moving more than
the ETF are the ones the flow / news hits hardest and they carry the biggest moves. Knowable at the decision time: the
ETF move, SPY move and the name's lead are all observable at the bar close.
- Window 09:50-11:30. Long: tradable, peer_corr >= 0.4, em >= E, em - sm >= 0.25, nm >= em + L, vwapDistPct > 0, volumeRatio >= 1.2.
- Short: mirror (em <= -E, em - sm <= -0.25, nm <= em - L, vwapDistPct < 0), short_ok.
- Grid: E {0.5, 0.75} x L {0.25, 0.5} x geom {t1s1, t1s05} x side {long, short}.

## SX2 SECTOR CATCH-UP LAGGARD (both sides) - 16 configs
Mechanism: index / sector basket arbitrage and pairs desks push high-beta members that have not yet followed a strong
industry move; the laggard closes part of the gap. Knowable: ETF move, the name's historical beta and its lag.
- Window 10:00-12:00. Long: tradable, peer_corr >= 0.5, peer_beta >= 0.8, em >= E, em - sm >= 0.25, nm <= em - G, nm >= -0.25, rsi5 >= 50.
- Short: mirror (em <= -E, em - sm <= -0.25, nm >= em + G, nm <= 0.25, rsi5 <= 50), short_ok.
- Grid: E {0.5, 0.75} x G {0.5, 0.75} x geom {t1s1, t1s05} x side.

## SX3 LEVERAGED-FUND TREND RIDE (long only, no borrow) - 12 configs
Mechanism: leveraged and inverse funds must rebalance in the direction of the day's move near the close (flow ~ L(L-1) x
AUM x return), which extends trend days in the underlying into 15:00-16:00; the fund itself carries the move at 2-3x, and
buying an inverse fund expresses a down move with no borrow. Knowable: the fund's own move from the open.
- Universe: liquid, pclass in {lev_long, inv_broad, inv_sector, inv_single, inv_name}. Long: nm >= M, vwapDistPct > 0, dist_hod_atr <= 0.25.
- Grid: M {0.5, 0.75, 1.0} x window {A 10:30-13:55, B 14:00-14:55} x geom {t1s1, t1s05}.

## SX4 LONE MOVER IN A QUIET SECTOR (both sides) - 16 configs
Mechanism: a name moving hard on volume while its own industry ETF is flat is being repriced on stock-specific
information (news, guidance, analyst, contract); institutions work such orders over hours (slow diffusion), so the
move continues. The quiet sector separates it from beta / sector moves (which mean-revert with the sector).
- Window 09:50-11:00. Long: tradable, peer_corr >= 0.3, |em| <= 0.3, nm - peer_beta x em >= K, volumeRatio >= V, vwapDistPct > 0, dist_hod_atr <= 0.25.
- Short: mirror (residual <= -K, vwapDistPct < 0, dist_lod_atr <= 0.25), short_ok.
- Grid: K {1.0, 1.5} x V {1.5, 2.5} x geom {t1s1, t1s05} x side.

Total configurations: 60 (counted; every one is reported). Try-count bar t_required(60) = sqrt(2 ln 60) = 2.86.

## What is measured, per config
(a) Selection: precision = share of fired symbol-days that are top-25 movers on the rule's side (h90 and rod), vs the base
rate (FIT 3.18% / VALIDATE 2.64% / LIVE_OOS 2.46%); capture = share of all top-25 moves (per side per session, h90 and rod)
the rule is in on the right side with entry at or before the move's extreme bar.
(b) avg R after costs FIT / VALIDATE / LIVE_OOS: n, sessions, avg R, w/o best day, best-day share, w/o top-2, day t.
(c) vs RANDOM (same symbol-days, random in-window bar). (d) Live: LIVE_OOS split of the frames + the live catalogue
(live_capture.csv primary_set, dates <= 12-03): extra live moves the rule would have been in (right side, entry <= the live extreme time) that were not caught.

## Finalist choice (FIT only) and pass bars (fixed now)
- Finalist per setup = the config with the best FIT avg R among configs with FIT n >= 100 (VALIDATE never used to choose). All configs reported.
- SELECTION PASS: FIT precision >= 2x base AND VALIDATE precision >= 1.5x base (h90 or rod, right side).
- EDGE PASS: VALIDATE avg R > 0, VALIDATE avg R w/o best day > 0, VALIDATE day t >= 2.86, FIT avg R > 0, rule beats RANDOM on FIT and VALIDATE.
- Admission (research/ultimate_1119/top10/PLAN.md), T1 proxies: T1 combined = FIT+VALIDATE, T1 check = VALIDATE.
  Tier A needs T1 comb avg R >= -0.0383, check >= -0.0464, w/o best day >= -0.0674 / -0.0781, total R/session >= -0.4862 / -0.5218,
  T2 avg R >= -0.1048 with >= 20 trades on T2. T2 (2023-24 cache_fresh) is NOT in this container -> Tier A is at best
  "MET on T1, T2 not scorable". REALLY BAD: T1 comb avg R <= -0.05 with day t <= -2.0, or avg R < -0.03 on FIT and VALIDATE (T2 missing: flagged).
