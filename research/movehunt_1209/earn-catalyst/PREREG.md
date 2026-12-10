# EARN / CATALYST move-hunt setups - PRE-REGISTRATION (written 2026-12-10 before any config below was scored)

*Educational only - not financial advice.* Research only: no setup, config or account change; nothing committed.

## Engine and data (fixed)
- Engine: **2-year screen** (E2 lab frames, 5-min bars, `mcf.research.gates.lab_trades`: entry at the decision-bar close,
  lab exits precomputed to 15:55, R = 0.25 x daily ATR, LR8-basis production costs with the time-of-day entry multiplier,
  one trade per symbol-day = first qualifying bar). Same logic as pack/scripts/score_rule.py; a batch wrapper
  (`run_grid.py`) loads the months once and runs every config + the RANDOM baseline (same symbol-days, a uniformly random
  in-window bar, same side/geom/costs). No new simulator (ENG1-A). Locked block 2024-11-01..2025-02-28 never read
  (lib.months() + asserts).
- Splits: FIT 149 sessions (2024-10, 2025-03..08); VALIDATE 294 (2025-09-01..2026-10-31) scored once per config, never
  used to pick; LIVE_OOS 23 (2026-11-02..12-03, frames end 12-03).
- Universe for every setup: `liquid` (adv20 >= $95M, price >= $5, ATR >= 1%), not `letf_or_inverse`. Shorts only
  `short_ok` (ETB >= 90% of live snapshots; optimistic for 2024-25). Entries >= 09:50; exits flat by 15:55 (lab).
- Stop / target: lab geometry **t1s1** = target +0.25 ATR, stop -0.25 ATR (R = 0.25 ATR), time stop = 15:55 flat.
  One alternate geometry per side (t1s05: target +0.25 ATR, stop -0.125 ATR) is run only on the FIT pick and counted.
- Max entries: 1 per symbol per day (harness); no day cap in scoring (live would cap at 10 per setup per session).
- Earnings flags: yfinance calendar (research/bdi/earnings/data/earnings_yf.parquet), event day = bmo/dmh report day or
  the session after an amc report. All four setups trade inside the live 4-day earnings blackout -> deployment needs the
  owner exception already approved in principle as C3-EARN / EARN-GO.
- Prior evidence (not re-tested without a new mechanism): ULT-28 EARN-GO (first with-gap HOLD bar from 09:50, FAIL,
  check -0.048R; random later bars on the same names +0.04..+0.09 -> lead 1 = later entry, not at a fresh extreme);
  CWT07/CWT08/CWT09 gap setups parked; er-react-gap daily GAPFADE best +0.24%/t 1.62. NOTE: ULT-28's check period
  (2025-10..2026-11) overlaps VALIDATE here, so VALIDATE is not fully virgin for the earnings with-gap family (S1).

## Setups (mechanism, rule, grid). Side = long / short mirror. gapheld = gap + fromOpen on the gap side.
### S1 EC-WITHGAP-PB - earnings reaction drift, joined on a pullback after the opening hour
Mechanism: an earnings surprise is a real information shock; institutions rebalance over hours (VWAP/participation
algos, analyst revisions during the morning), so the reaction drifts in the gap direction through the day. The first
opening-hour extreme is crowded and is often the morning high/low (ULT-28), so the knowable edge is to join the drift
after 10:30 on a pullback while the gap still holds and price stays on the gap side of VWAP.
Rule (long): earn_event and gap >= G and 1030 <= tod <= 1225 and gap + fromOpen > 0 and vwapDistPct > 0 and
dist_hod_atr >= D. Short mirror (gap <= -G, gap+fromOpen < 0, vwapDistPct < 0, dist_lod_atr >= D).
Grid: G {3, 5} x D {0.25, 0.5} x side = 8 (t1s1) + 2 geom = 10.
### S2 EC-GAPFAIL - rejected earnings reaction, fade toward the prior close
Mechanism: when the market rejects the reaction (price gives back >= F% from the open and loses VWAP), the gap's buyers
(sellers) are trapped; their exits plus the prior-close magnet extend the move against the gap. Knowable at decision time
from fromOpen and VWAP side.
Rule (short of a gap-up): earn_event and gap >= G and 1000 <= tod <= 1255 and fromOpen <= -F and vwapDistPct < 0.
Long of a gap-down mirror (gap <= -G, fromOpen >= F, vwapDistPct > 0).
Grid: G {3, 5} x F {1, 2} x side = 8 + 2 geom = 10.
### S3 EC-RANGE-EXP - late-morning new session extreme on an event day
Mechanism: the opening auction absorbs the overnight order imbalance; a NEW session extreme made after T means fresh,
one-sided flow is still arriving (second leg / price discovery of the news), not the opening crowd.
Rule (long): earn_event and T <= tod <= 1355 and dist_hod_atr <= 0.02 and vwapDistPct > 0 and A.
Short mirror (dist_lod_atr <= 0.02, vwapDistPct < 0). A = any gap, or with-gap (gap >= 2 for long, <= -2 for short).
Grid: T {1030, 1130} x A {any, with-gap} x side = 8 + 2 geom = 10.
### S4 EC-DAY2 - post-reaction day (day 2) continuation, the live blackout names
Mechanism: day 2 after a big earnings reaction carries the post-earnings drift (analyst revisions and fund repositioning
are published after the reaction day); a day-2 open that agrees with the reaction confirms continuing demand/supply.
These are the names the live 4-day blackout excludes (454 of 1,350 live misses are blackout).
Rule (long): prev_earn_event (prior session was the event day) and not earn_event and ret_1d >= X and fromOpen > 0 and
vwapDistPct > 0 and E. Short mirror (ret_1d <= -X, fromOpen < 0, vwapDistPct < 0).
E = "early" 0950 <= tod <= 1025, or "pullback" 1030 <= tod <= 1225 and dist_hod_atr >= 0.25 (short: dist_lod_atr >= 0.25).
Grid: X {4, 8} x E {early, pullback} x side = 8 + 2 geom = 10.

## Selection (FIT only)
Per setup and side: pick the t1s1 config with the highest FIT avg R w/o best day among configs with FIT n >= 60
(else highest n). Then the t1s05 geometry on that pick only. All configs are reported (VALIDATE / LIVE_OOS shown for
every config, but only the pick's VALIDATE counts toward the verdict).

## Pass bars (binding)
- **MOVE-HUNT PASS (per setup-side pick):** FIT avg R > 0; VALIDATE avg R > 0 and avg R w/o best day > 0 with
  VALIDATE n >= 100; VALIDATE day-clustered t >= 1.5; beats RANDOM (same symbol-days) on FIT and VALIDATE; precision
  (share of trades in a top-25 rest-of-day move of that side, entry before the extreme) >= 3x the base rate on VALIDATE.
- **Top-10 standard (research/ultimate_1119/top10/PLAN.md), T1-only approximation** (T1 combined = FIT+VALIDATE here,
  check = VALIDATE; T2 not in this pack -> Tier A can at most be "MET on T1, T2 not scored"):
  T1 comb avg R >= -0.0383, VAL >= -0.0464; w/o best day >= -0.0674 / -0.0781; total R/session >= -0.4862 / -0.5218.
- **REALLY BAD:** T1 comb avg R <= -0.05 with day t <= -2.0, or avg R < -0.03 on both FIT and VALIDATE (T2 absent).
- Otherwise DEBATABLE; "derived" only if a promising parent exists (none of the 4 has a live promising parent; ULT-28 /
  EARN-GO is a failed backtest, not a live parent) -> debatable alone does NOT meet the admission rule's second leg.

## Capture metrics (pre-registered)
- Move catalogue: pack big_moves.csv.gz, rank <= 25 per side per session, horizon rod (h90 also shown).
- A trade is "in the move" if (date, symbol, side) is in that catalogue and entry tod < extreme time.
- Precision = in-move trades / trades, vs base rate (FIT 3.18%, VAL 2.64%, LIVE 2.46%) and vs the earn_event base.
- Capture = in-move moves / all top-25 moves (both sides) in the split.
- Live capture lift: (date, symbol, side) matches to pack/live_capture.csv primary_set moves 11-02..12-03 with entry
  time < live extreme, counted as moves the rule would have added (already-caught ones not double counted).

Configurations pre-registered: 40 (4 setups x 10). Plus the pack smoke test (1) already run by the pack agent.
