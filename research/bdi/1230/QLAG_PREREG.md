# QLAG-1230 — quiet-name catch-up short on a down tape (BDI 2026-12-30, steps 0b + 2–4, COVERAGE) — PRE-REGISTRATION

Educational only — not financial advice. Research only: no config, setup, exit, seat, ledger or account change.
Written and pushed BEFORE any trade of this rule is scored. This is also swing lead **swing1230-L25** (one test for both).

## Why tonight
- Swing autopsy 12-30 (research/bdi/1230/swings_out.txt): the candidates group was 15 shorts / 3 longs on a day SPY fell
  0.95% from 09:50 to the close, and still closed −1.84R. Peak +2.99R at 11:15, then −5.16R to 15:50 while SPY fell a
  further 0.6%: market part only +1.50R (net beta just −3..−6R per +1% SPY), stock-specific −7.63R. The short book sat
  in names that did not carry the tape (MRNA, BJ, PSX, OMC, ZTS: fades of relative strength), so the down day did not pay.
- The same tape paid GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short (Testing E) +25.07R / 67 lots
  (52 of them 11:10–11:30). Live record 163 lots / 5 active days +58.2R, avg +0.357, w/o best day +0.345, w/o top 2
  +0.161, day t 2.11 (reps, not a verdict). It joins the candidates card for 12-31.
- Open question (COVERAGE: a setup that is positive on the down days where the card loses): is that setup's result a
  SELECTION edge (quiet, low-relative-volume names lag the index's fall and catch up), or only the DAY GATE (any short
  taken once SPY is below −0.5% in late morning)? The Setup Generator's quick screen (holdtr; 1 of 3,000 specs, 12-05)
  gave train +0.116R (t 0.85) / valid +0.122R (t 1.2); down / up sessions +0.272 / −0.546 — it cannot separate the two.
- Not a guarded area (rule 26): no new CWT / top-5 tune, no gate / filter / cap on a live setup, no day-type on/off
  switch of the lineup (the SPY gate is the parent's own entry layer, known at entry), no GEN output promoted without a
  mechanism — this test is the mechanism check. Prior results cited: L24 (shorts of weak names at the index low, 2-year
  screen t1s1: A −0.067 vs B −0.068, no separation; research/bdi/1208/idxlow_bt_out.txt); backlog ix-oe (SPY's
  rest-of-day slope on its move-to-T is positive, t 3.2+; index level only).

## Mechanism (named before the test; C3-MECH day-type-conditioned)
Slow diffusion of a market-wide move into low-attention names: by late morning on a falling tape the actively traded
names have already repriced, while names trading well below their usual volume (rvol_day <= 0.47) have not, and drift
down with the index over the following 1–2 hours. Falsifiable predictions: (1) the quiet-name short beats the
same-minute random short in the same universe (excess > 0), (2) it beats the busy-name mirror (rvol_day >= 1.0) on the
same gated bars, (3) it is positive after costs in each period. If (1) / (2) fail while the random gated short is
positive, the live result is the day gate (an index-continuation bet), not the selection.

## Data and engine (label: 2-year screen, open lab frames)
- research/history2y/data/frames + context (spy_fo), 5-min decision bars, months 2024-10 and 2025-03 .. 2026-12 (frames
  end 2026-12-03, i.e. before the parent's first live session 12-07: no overlap with its live record). The locked block
  2024-11-01..2025-02-28 is never read (`lib.load_month` on non-locked months only, asserted).
- Costs: `mcf.research.gates.prod_r` (production 1c + 1 bp per side, +2c on stops, time-of-day entry multiplier) on the
  lab t1s1 outcome (stop 1R = 0.25 × daily ATR, target 1R, else exit by 15:55) + 1.2 bp borrow. Engine = research/bdi/
  1223/pmdrift_bt.py (unchanged functions; no new simulator, ENG1-A). The parent's live exit is holdtr (no target, 1R
  trail after +1R): the lab frames carry no holdtr outcome, so t1s1 is a stated limit, not a tuned choice.
- Universe: adv20 >= $150M (the parent's floor), close >= $5, atr_d > 0, common stocks (data/universe.csv; ETF / trust /
  fund names out), easy-to-borrow only (C3-MECH), not SPY / QQQ / IWM.
- rvol_day = `mcf.research.arena.indicators.compute` (mean volumeRatio since 09:50, the live definition).

## Rule (ONE config: QLAG-S)
Decision bars tod 1030 .. 1200. Short at the FIRST bar per symbol-day where:
1. context spy_fo < −0.50 (SPY % from its open at that bar);
2. rvol_day <= 0.47 (the parent's value, not tuned).
The parent's third layer (bar volumeRatio >= 0.98) is dropped: it has no place in the mechanism. Exit t1s1, costs as above.

## Reported (pass items in bold)
n, sessions, **avg R**, win %, **day-clustered t**, **w/o best day**, **w/o top-2 days**, **best-day share**, **excess
vs the same-minute random short** (same universe, tod, costs) with its day-clustered t; periods P1 = 2024-10 +
2025-03..2025-10, P2 = 2025-11..2026-05, P3 = 2026-06..2026-12-03; SPY from the decision bar to the close (hindsight,
descriptive): down < −0.3%, up > +0.3%, else flat. Descriptive, COUNTED as configs: **M1** busy-name mirror (same gate,
rvol_day >= 1.0, first bar per symbol-day); **M2** the parent's exact layers (rvol_day <= 0.47 AND volumeRatio >= 0.98)
in t1s1 (engine cross-check); **G0** gate only (every universe name at its first gated bar).

## Configs counted
4 tonight (QLAG-S + M1 + M2 + G0). Lineage = the parent's Setup Generator run (3,000 specs, 2026-12-05) + 4 = 3,004 →
full bar `t_required(3004)` = 4.00; **BAR90 (testing entry) = 3.60**.

## Pass bar (fixed now)
PASS (→ DECISION, arena candidate) needs ALL: n >= 300 on >= 30 sessions; avg R > 0 overall AND in each of P1 / P2 /
P3; day t >= 3.60; excess vs random > 0 with t >= 2.0; QLAG-S avg − M1 avg > 0; w/o best day > 0 AND w/o top-2 days > 0;
best-day share < 50%.
DEBATABLE (arena note only): not PASS, avg > 0, >= 2 of 3 periods > 0, excess > 0 with t >= 1.0.
REALLY BAD (testing-admission rule, owner 11-19): avg <= −0.05 with t <= −2, or < −0.03 in every period.
MECHANISM verdict (separate from the pass): SELECTION if excess t >= 2.0 and QLAG-S − M1 >= +0.03R; GATE ONLY if G0
avg > 0 and excess t < 1.0; NEITHER if G0 avg <= 0 and excess t < 1.0; otherwise UNCLEAR.
Holdout: none is opened — a 2-year screen on the open frames (the same history the generator screened, so it cannot
validate the parent by itself); the locked block stays untouched.

## Forward tally (swing1230-L25, journal-only; research/bdi/1230/fwd_l25.py)
Gated minute = SPY (1-min close, % from its 09:30 open) < −0.50 between 10:30 and 12:00 ET. Per session with >= 1 gated
minute: A = live lots of GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short (the live instance of the
rule); others = every other short lot of the 9 non-Graveyard accounts entered on a gated minute. Row avgR = A avg −
others avg, n = A lots. Forward bar: >= 8 gated sessions with A lots, n >= 150, A avg > 0, A − others >= +0.10R with
day-clustered t >= 2.0. 12-30 is in-sample (source day) and does not count. Reaching the bar = a note for the owner; it
changes no rule.
