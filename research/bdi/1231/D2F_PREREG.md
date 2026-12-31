# D2F-1231 — day-2 short after a failed up-thrust (BDI 2026-12-31, steps 0a + 2–4, CAPTURE) — PRE-REGISTRATION

Educational only — not financial advice. Research only: no config, setup, exit, seat, ledger or account change.
Written and pushed BEFORE any trade of this rule is scored. Tonight's one pre-registered 2-year backtest.

## Why tonight (Move Hunt 12-31, research/bdi/1231/mh_top.csv)
- 12 of the day's 25 biggest SHORT moves were one group: cybersecurity / software (HACK, BUG, CIBR, CHKP, OKTA, ZS, CRWD,
  PANW, QLYS, CVLT, DDOG, IGV), decision 10:00, low 11:10–11:29, 1.0–1.1 ATR (3–4.6%). No live setup caught one
  (5 wrong-side or outside-the-move lots, −5.9R).
- The same names were the 12-30 LONG list (cyber opening drive, peak 10:22–11:06, then faded): on 12-30 their highs were
  +1.4..+2.0 daily ATR above the prior close and most closed in the lower half of that thrust (CRWD, ZS, OKTA, PANW,
  DDOG, HACK, CIBR). On 12-31 they opened flat-to-up, were +1.4..+1.6% above the open at 10:00 (SPY −0.2%), then fell.
- So the move was knowable as a state at the decision point: "yesterday thrust up hard and gave most of it back; this
  morning it is trying again below yesterday's high". That is a stock-specific short with no index condition — the
  owner's 12-22 goal (shorts that can win on SPY-up days by stock-specific weakness: "failed breakouts").
- 12-31 is the source day (in-sample); the lab frames end 2026-12-03, so it is not in the test.
- Not a guarded area (rule 26): a NEW setup idea with a named mechanism; no gate / filter / cap / exit change on a live
  setup, no day-type on/off switch, no CWT / top-5 tune, no GEN output. Nearest prior results (cited, different rules):
  upshort_1222 H2 PDH-FAIL (same-day failed breakout of yesterday's high; 0 of 18 configs passed, random short on
  SPY-up days ≈ −0.2R), H3 / A1–A3 prior-day DROP drift (+0.03..+0.08R over random, never positive), cwt-a-a3
  pdh-breakout-day2 (long, 72 configs, catalyst-free ≈ −0.13R), MH4 / SECDIR / SECPERSIST / SX1 / SX4 (group moves at
  the open, 6 fails). None conditions on a prior-day thrust that was given back.

## Mechanism (named before the test; C3-MECH)
Overhead supply after a failed thrust: a +1.5 ATR intraday thrust that gives back at least half by the close leaves
late buyers trapped above the close; the next morning's push back toward that high meets their selling, so a green
morning below yesterday's high tends to fail. Day-type condition (known by 09:50, a stock-day type, no index reading):
the session after a failed up-thrust. Falsifiable predictions: (1) the short beats the same-minute random short in the
same universe; (2) it beats the HELD-thrust mirror (same thrust, close kept ≥ 75% of it) — if held thrusts fade the same
way, the effect is "big gainers mean-revert", not trapped supply; (3) it beats the same names when they are red at the
decision bar (no retry); (4) it is not negative on SPY-up days by more than the random short is.

## Data and engine (label: 2-year screen, open lab frames)
- research/history2y/data frames (5-min decision bars, first bar 09:50) + `lib.daily()`; months 2024-10 and
  2025-03 .. 2026-12 (frames end 2026-12-03). The locked block 2024-11-01..2025-02-28 is never read (asserted). Prior-day
  features are computed inside each contiguous open block only (2024-10; 2025-03 onward): a symbol-day needs its own 16
  preceding sessions inside the block (so trades start ≈ 2024-10-23 and ≈ 2025-03-25).
- Costs: `mcf.research.gates.prod_r` (production costs, time-of-day entry multiplier) on the lab t1s1 outcome (stop
  1R = 0.25 × daily ATR, target 1R, else timed exit) + 1.2 bp borrow. Engine = research/bdi/1230/qlag_bt.py functions
  (same as research/bdi/1223/pmdrift_bt.py; no new simulator, ENG1-A).
- Universe: frame adv20 ≥ $95M (the live universe floor), close ≥ $5, atr_d > 0, common stocks (data/universe.csv; ETF /
  trust / fund names out), easy-to-borrow only (C3-MECH 3), not SPY / QQQ / IWM.

## Rule (ONE config: D2F-S)
Yesterday (session D−1, daily bars; pc = close of D−2; ATR14 = mean true range of the 14 sessions D−15..D−2):
1. thrust U = (high − pc) / ATR14 ≥ 1.5;
2. give-back G = (high − close) / (high − pc) ≥ 0.5.
Today (session D): short at the FIRST 5-min bar with tod 0950..1030 whose close is > today's open (frame fromOpen > 0)
AND < yesterday's high. One trade per symbol-day. Exit t1s1, costs as above. Thresholds are round numbers fixed here;
none was fitted (12-31's names were only used to see that the state exists).

## Reported (pass items in bold)
n, sessions, **avg R**, win %, **day-clustered t**, **w/o best day**, **w/o top-2 days**, **best-day share**, **excess vs
the same-minute random short** (same universe, tod, costs) with its day-clustered t; periods P1 = 2024-10 +
2025-03..2025-10, P2 = 2025-11..2026-05, P3 = 2026-06..2026-12-03; by SPY 09:50 → close (owner anchor: up > +0.3%,
down < −0.3%, else flat; reporting only) with **the SPY-up excess**; split by yesterday's gap ≥ +3% (news proxy) vs
not (a split of the same trades, not a config). Descriptive, COUNTED as configs: **M1** held-thrust mirror (U ≥ 1.5 and
G ≤ 0.25, same today rule); **M2** no-retry mirror (U ≥ 1.5 and G ≥ 0.5; first bar 0950..1030 with fromOpen ≤ 0).

## Configs counted
3 tonight (D2F-S + M1 + M2). Lineage = the up-day / stock-specific short family (upshort_1222 18 + r2 20 + r3 26 = 64)
+ 3 = 67 → full bar `t_required(67)` = 2.90; **BAR90 (testing entry) = 2.61**.

## Pass bar (fixed now)
PASS (→ DECISION, arena candidate) needs ALL: n ≥ 300 on ≥ 30 sessions; avg R > 0 overall AND in each of P1 / P2 / P3;
day t ≥ 2.61; excess vs random > 0 with t ≥ 2.0; D2F-S avg − M1 avg > 0; w/o best day > 0 AND w/o top-2 days > 0;
best-day share < 50%; SPY-up-day excess > 0.
DEBATABLE (arena note only): not PASS, avg > 0, ≥ 2 of 3 periods > 0, excess > 0 with t ≥ 1.0.
REALLY BAD (testing-admission rule, owner 11-19): avg ≤ −0.05 with t ≤ −2, or < −0.03 in every period.
UP-DAY tag (owner goal 12-22, separate from the pass): YES if the SPY-up-day avg R > 0 and stays > 0 without its best
up day; otherwise NO.
MECHANISM verdict (separate): TRAPPED SUPPLY if excess t ≥ 2.0 and D2F-S − M1 ≥ +0.03R and D2F-S − M2 ≥ +0.03R; MEAN
REVERSION ONLY if excess t ≥ 2.0 but D2F-S − M1 < +0.03R; NONE if excess t < 1.0; otherwise UNCLEAR.
Holdout: none is opened (a 2-year screen on the open frames); the locked block stays untouched.
