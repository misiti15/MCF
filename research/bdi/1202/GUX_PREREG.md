# GUX-1202 pre-registration: Gap-Up Day Gap-Holder VWAP Reclaim Long

Written and pushed **before** any scoring (BDI daily 2026-12-02, ~17:35 ET). Educational only — not financial advice.

- **Source:** queue `mech-gapup-movehunt` (C3-MECH study 1, owner priority 1). Descriptive part tonight:
  research/bdi/1202/gapup_mh.py → gapup_mh_out.txt (Move Hunt catalogue 10-29..12-02, 9 SPY gap-up sessions, 450
  movers): on gap-up sessions 66% of the long movers had gapped up with the index (vs 44-51% on other sessions), the
  +1.5..+8% gappers moved most (1.30-1.38 ATR), 66% were decided by 09:45, and only 38% were already moving up at the
  decision bar (they pulled back first). COVERAGE: the Primary-candidates group is weakest on gap-up sessions
  (cand_daytype_out.txt: 45% green vs 75-100% on other opens; gap-up + up close +1.33R per session).
- **Mechanism tag (C3-MECH):** day type known at 09:30 = SPY gap-up open (≥ +0.30%). Reason: on an index gap-up the
  names that also gapped up on their own demand get bought on the first pullback by late buyers; a pullback below VWAP
  that is reclaimed while the gap still holds marks that demand returning. **Falsified** if the same rule on non-gap-up
  sessions does as well (the day type does not carry it) or if it loses after costs.
- **Rule (1 config):** lab frames research/history2y/data/frames (5-min, 09:50-15:00), months from lib.months() (locked
  block 2024-11-01..2025-02-28 never read; asserted).
  - Day: SPY's `gap` ≥ +0.30 (SPY row of the frames).
  - Stock: adv20 ≥ $95M, close ≥ $5, not SPY / QQQ / IWM / DIA and not a leveraged / inverse / volatility ETP
    (patterns.py LEV list), gap +1.5% .. +8.0%.
  - Entry: the FIRST 5-min bar with tod 09:55-11:00 where `vwapDistPct` > 0 and the same symbol-day's previous bar
    `vwapDistPct` ≤ 0 (VWAP reclaim), the gap still at least half held ((1 + gap/100)(1 + fromOpen/100) − 1 ≥ gap/200),
    and SPY's fromOpen (context `spy_fo`) ≥ −0.10% at that bar. Long only (no borrow needed). One trade per symbol-day.
  - Exit / R: lab geometry t1s1, production costs with the time-of-day entry multiplier (`mcf.research.gates.prod_r`,
    as gates.lab_trades / SECPERSIST-1201).
  - Control CTRL: the identical rule on sessions with SPY gap < +0.30%.
- **Splits:** TRAIN ≤ 2025-12-31; VALID 2026-01-01..2026-10-05; LATE 2026-10-06..2026-11-04 (reported only).
- **Lineage / bar:** gap-up day-type longs GUD1 1 + IGR1 8 + reddit-1105 gap-up-holds 4 + this 1 = 14 → t_required(14) = 2.30.
- **PASS (all):** VALID avg R > 0 with day-clustered t ≥ 2.30; TRAIN avg R > 0; VALID avg w/o best day > 0; VALID best
  day < 50% of total R; VALID GUX − CTRL ≥ +0.03R per trade; ≥ 30 VALID sessions with trades.
- **Routing if it passes:** an arena suggestion (testing account, after hours), never a live change from this run.
  Prior results cited (guardrails / consultant): GUD1 (FAIL, gap-down reclaim long on gap-up days), IGR1 (FAIL 0/8),
  reddit-1105-gapup-holds-prior-close (4 configs, all −0.075..−0.086R), swarm1017-arena-mid-long-gapup-pullback (parked,
  regime fail), live ULT-05-withgap-cont-long (−17.5R on 539). Not a guarded category (no CWT12/14 variant, no gate on a
  proven setup, no day-type switch on a live setup: the day type is part of a NEW setup's entry).
