# GAPFILL-1204 — pre-registration (BDI 2026-12-04, written before any 2-year number was looked at)

Educational only — not financial advice.

**Source (CAPTURE):** Move Hunt 2026-12-04 (research/bdi/1204/NOTES.md 0a). 4 of the top 11 short movers were names that
gapped down >= 4%, rallied back to yesterday's close in the afternoon, then fell >= 1.25 daily ATR into the close
(QNT 13:50, IONQ / RGTI / QBTS 14:25). No live setup caught them (all "traded outside the move"). Today's decision rows
(non-blackout, 13:30-15:00): rows meeting the rule below fell >= 1.0 ATR within 90 min 36.6% of the time vs a 0.27%
base rate — ONE day, 5 correlated names, hindsight labels: it only nominates the rule.

**Mechanism:** a gap-down that fully refills to the prior close in the afternoon meets overhead supply from yesterday's
holders getting out at break-even, and late-day gap-fill rallies have no follow-through buyers before the close.
Falsified if these shorts are no better than the same window's other short entries.

**Rule (frozen):**
- 2-year lab frames (research/history2y/data/frames, 5-min bars), open months only via `lib.months()`; the locked block
  2024-11-01..2025-02-28 is never read (asserted).
- Universe: adv20 >= $95M, atr_d > 0.
- Window: tod 1330..1500 inclusive (5-min frame bars).
- Condition: gap <= -3.0 (% vs prior close) AND price vs prior close = (1 + gap/100)(1 + fromOpen/100) - 1 >= -0.5%.
- Short, first qualifying bar per symbol-day, geometry t1s1, `mcf.research.gates.lab_trades` (production + TOD costs).
- Configs tried: 1 (no threshold, window or geometry search).

**Splits:** TRAIN <= 2025-12-31, VALID 2026-01-01..2026-10-05, LATE > 2026-10-05 (as L22).

**Pass bar (BAR90 Testing bar, RESEARCH_RULES 22, configs 1 -> t >= 1.35):** all open months pooled: n >= 100 and
avg R after costs > 0, day-clustered t >= 1.35, positive months >= 54%, avg R w/o best day > 0, best-day share < 50%,
avg R > 0 on SPY up sessions AND down sessions, VALID avg R > 0, and excess over random = avg R minus the avg R of every
other short entry (first per symbol-day, same universe and window, t1s1) > 0. A pass is a Testing-arena suggestion
(debatable/derived rule not needed: own benchmark); owner decision only for a move beyond testing.

**Forward:** shadow-only tally from 2026-12-07 (journal-free: rows from the next Move Hunt runs), descriptive until
>= 40 qualifying signals.
