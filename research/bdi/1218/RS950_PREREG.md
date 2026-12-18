# RS950-1218 — pre-registration (BDI 2026-12-18, written before any two-year read)

Educational only — not financial advice.

**Source (COVERAGE; queue order).** research/queue.jsonl `park1-t4-rel-strength-0950` (PK1, owner "PK1 yes",
PARK1 2026-11-15: re-test the t4 relative-strength long anchored after 09:50, per the owner's 11-14 direction anchor).
It is the first pending, concrete, one-job item in the queue after the standing / infrastructure rows (LEASH-SHADOW,
RISK1, COMPASS-*, ROTA1, mech-* harness / universe / lane / tag rows). Why now: the candidate book is short-heavy —
on SPY-up days over the last 20 sessions it made −83.3R vs +52.3R on the other days (consultant 12-18), and 12-16,
12-17, 12-18 were three SPY-up-from-09:50 sessions in a row. A long that only fires while SPY is above its 09:50 level
is coverage for exactly those afternoons.

**Mechanism.** After the opening swings (09:30–09:50, owner anchor), a liquid stock that keeps out-running SPY — in its
own daily ATRs, measured from 09:50 — while SPY itself holds above its 09:50 level is being bought by someone with size
(the r/RealDayTrading "relative strength" read). In the late morning (10:30–11:30) that demand tends to persist into
the next hour. **Falsified if** these longs do not beat costs, or do no better than random same-minute longs
(excess ≤ 0 in TRAIN or VALID).

**Priors AGAINST (cited, not re-tested):** t4-rel-strength 10-06 (30 configs, all negative on train, open anchor;
late window c0.5 1R +0.187R t1.82 on VALID only); rw-t4_long_nomf (579 configs, VALID +0.308R, holdout look 1 FAILED:
test −0.032R, Apr–Jun −0.077R); bdi-rdt-r16-rel-strength (parked, long −0.113R). This lineage has used a holdout look,
so the bar is raised: day-clustered t ≥ 1.50 (not 1.35). This test differs in the anchor only (09:50, not 09:30) plus
the market filter read from 09:50; everything else is the t4 late-window c0.5 1R cell.

**Guardrails checked (rule 26 / STOP2):** a new stand-alone long with its own trigger, not a day-type on/off switch,
gate or cap on a live setup; not GEN / CWT12 / CWT14; no Workbench tune, sizing, exit or execution change. No borrow.

## Rule (one config; frozen)
- Engine: 2-year screen (Setup Generator panel builder `mcf.research.generator.data.build_month`, one month at a time —
  same rows, costs and outcomes as `load`; 5-min lab frames, production + TOD costs, live earnings blackout removed).
  Locked block 2024-11..2025-02 never loaded (the builder refuses it; re-asserted in the script).
- A_s(t) = `fromOpen_atr` of stock s at bar t (close − open in daily ATRs). SPY's own panel row gives A_SPY(t).
  move_s(t) = A_s(t) − A_s(09:50); RS(t) = move_s(t) − (A_SPY(t) − A_SPY(09:50)).
  RS30(t) = (A_s(t) − A_s(t−30 min)) − (A_SPY(t) − A_SPY(t−30 min)).
- Long at the close of the FIRST bar with tod in 10:30..11:25 (fills 10:30–11:30) where: RS ≥ +0.50; RS30 > 0;
  `vwap_atr` > 0 (above its VWAP); SPY above its 09:50 level (A_SPY(t) > A_SPY(09:50)); adv20 ≥ $95M; not SPY / QQQ /
  IWM. One entry per symbol-day; at most 10 per session (time order, ties by larger RS) — the t4 cap.
- Geometry `t1s1` (stop 1R = 0.25 daily ATR, target +1R, flat at the 15:55 bar) — the panel's `r_long_t1s1`.
- Dropped from t4 (not computable in the panel / not needed after the anchor change): the 1.2× cumulative-volume
  filter, the SPY 5-min EMA9>EMA21 filter (replaced by "SPY above its 09:50 level"), the daily-SMA20 trend filter.

## Pass bar (fixed now; all must hold — same bar as WMTU-1217 / GDGU-1216, day t raised for the lineage)
n ≥ 100 on ≥ 20 sessions; avg R > 0; day-clustered t ≥ 1.50; TRAIN avg > 0 and VALID avg > 0; excess vs random
same-minute longs (same geometry) > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0; best-day share
of positive R < 50%; positive months ≥ 54%.
Near-miss (→ arena suggestion only, FYI): avg > 0, VALID > 0, excess > 0 in both, day t ≥ 1.0.
Descriptive only (not part of the pass): split by the session's whole-day regime (hindsight label), by SPY move from
09:50 at entry (< +0.3% / ≥ +0.3%), and the same rule with the 09:30 anchor (the old t4 anchor) for comparison.

Configs counted: 1. Finalists 1. Lineage t4 (609 earlier configs, 1 holdout look used). PASS → backlog finalist +
owner DECISION (testing-arena admission); otherwise queue row PK1 → done (fail) and backlog `t4-rel-strength` notes
updated. No ledger entry, no live change.
