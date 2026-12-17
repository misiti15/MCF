# WMTU-1217 — pre-registration (BDI 2026-12-17, written before any two-year read)

Educational only — not financial advice.

**Source (COVERAGE).** Backlog `weak-morning-midday-turnup-long` (added 12-17 by the owner from WB-U-1217,
research/workbench/wb_universal_1217/RESULTS.md): GEN-261020-09's edge sits on days that start weak and then turn up;
a gate at entry cannot see the turn, and the universal copies all FAILED (3 copies, 162 configs). The consultant's
12-17 block: over the last 20 sessions the Primary-candidates group is one direction bet — SPY up from 09:50 → −81.5R
over 9 days, down/flat → +28.1R over 11 days. A setup that earns on "weak morning, then the index turns up" days
covers exactly the afternoon where the short-tilted group loses.

**Mechanism.** On a weak morning, liquid names sell off with the index (beta, not news). When the index confirms a
midday turn (QQQ back up at least 0.40 points from its morning low, breadth above half), the market-driven part of the
laggards' drop starts to unwind; names still below their own open and below VWAP have the most beta-driven slack left
to recover into the afternoon. Entry waits for the turn instead of guessing it at entry (what GEN-261020-09's gate
does). Anchor rule kept: the morning is read from 09:50 on, never the 09:30 print. **Falsified if** these longs do not
beat costs, do no better than random same-minute longs (excess ≤ 0), or do no better than the same stock rule at
12:30 on weak-morning sessions with NO turn (descriptive check: if no-turn days are as good, the turn is not the
mechanism). Parent reference (descriptive): GEN-261020-09 two-year down-day trades −143.1R / 1,642 = −0.087R.

**Differs from earlier tests (cited, not re-tested):** WB-U-1217 (removing GEN-261020-09's QQQ-down gate; FAIL);
IDXLOW-DIP-LONG 12-08 (dip longs at the index low, before any turn; FAIL, no separation — beta); PMTURN-LAGGARD-LONG
12-09 (PM turn laggard long; FAIL) — the closest prior: this rule differs in (a) a weak-MORNING precondition read
from 09:50, (b) a QQQ turn ≥ +0.40 points off the 09:50–11:30 low plus breadth > 0.5, (c) a midday 11:30–13:30 window
and (d) holdtr geometry. Its PMTURN failure is a prior AGAINST this idea and is stated up front. L22 (QQQ morning-low
reclaim; a short-side forward lead, falsifying sign so far) is the related swing lead.

**Guardrails checked (rule 26 / STOP2):** a new stand-alone long with its own trigger, not a day-type on/off switch,
gate or cap on a live setup; not GEN / CWT12 / CWT14; no Workbench tune, sizing or exit change. No borrow needed.

## Rule (one config; frozen)
- Engine: 2-year screen (Setup Generator panel builder `mcf.research.generator.data.build_month`, one month at a
  time to fit memory — same rows, costs and outcomes as `load`; 5-min lab frames, production + TOD costs, live
  earnings blackout removed). Locked block 2024-11..2025-02 never loaded (the builder refuses it; re-asserted).
- Session context per 5-min slot = the panel's `qqq_fo` (QQQ % from its open) and `breadth` (median over the slot's rows).
- Weak morning: `qqq_fo` at the 09:50 bar ≤ 0 AND the lowest `qqq_fo` over bars 09:50..11:30 ≤ −0.50.
- Turn trigger T: the FIRST bar with tod in 11:30..13:30 where `qqq_fo` − (lowest `qqq_fo` from 09:50 up to that bar)
  ≥ +0.40 AND `breadth` > 0.5. At most one T per session.
- Stock at T: adv20 ≥ $95M; not SPY / QQQ / IWM; `fromOpen_atr` ≤ −0.30 (still ≥ 0.3 daily ATR below its own open)
  AND `vwap_atr` < 0 (below its VWAP).
- Long at T's bar close, geometry `holdtr` (stop 1R = 0.25 daily ATR, 1R trailing stop once +1R, flat 15:55) — the
  panel's `r_long_holdtr`. One entry per symbol-day by construction.

## Pass bar (fixed now; all must hold — same bar as GDGU-1216 / RSFADE-1215 / GUFAIL-1214)
n ≥ 100 on ≥ 20 sessions; avg R > 0; day-clustered t ≥ 1.35 (BAR90, lineage N 1); TRAIN avg > 0 and VALID avg > 0;
excess vs random same-minute longs > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0; best-day
share of positive R < 50%; positive months ≥ 54%.
Near-miss (→ arena suggestion only, FYI): avg > 0, VALID > 0, excess > 0 in both, day t ≥ 1.0.
Also reported (descriptive, not part of the pass): no-turn check above; session regime up / flat / down; trigger time
11:30–12:25 vs 12:30–13:30; per-session list.

Forward shadow (journal-free, from 12-18 on): the same rule on Alpaca 1-min bars aggregated to 5-min (QQQ % from its
09:30 open, breadth = share of the liquid list above its VWAP), entry at T's close, holdtr on 1-min bars, cost 1c + 1 bp
per side; logged only on qualifying sessions. 12-17 (a gap-up trend day, no weak morning) is not a qualifying session.

Configs counted: 1. Finalists 1. Lineage: new family. PASS → backlog finalist + owner DECISION (testing-arena
admission); otherwise backlog `weak-morning-midday-turnup-long` updated (configs 1). No ledger entry, no live change.
