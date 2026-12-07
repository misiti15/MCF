# IGRS-1207 — pre-registration (BDI 2026-12-07, written before any 2-year number was looked at)

Educational only — not financial advice.

**Source (CAPTURE: gap days / opening drive):** Move Hunt 2026-12-07 (research/bdi/1207/NOTES.md 0a). SPY gapped −0.44%
(QQQ −1.17%). Of the 25 top short movers, 18 had their best decision point at 09:35–09:45 and bottomed 10:40–11:10; at least
9 of them had gapped UP against the index (ALL +2.74%, CINF +1.61%, ROP +1.46%, ACN +1.44%, CMCSA +1.27%, FNF +1.26%,
VTR +1.16%, CF +0.76%, GFL +0.63%) and no live setup caught any of them (no setup signalled / wrong side only / outside).
One day, correlated defensive names, hindsight: it only nominates the rule.

**Prior results in the lineage (flagged, not repeated):** mh-1105-gapup-vs-falling-tape-0950 (gap >= +0.8%, below open at
09:50, SPY <= −0.50% from OPEN: n 1,766 on 9 days, −0.046R, FAIL; excess over same-day shorts +0.18R); IGR1 (mirror long on
SPY gap-UP sessions, 8 configs, FAIL: a beta bet, positive only on down-close sessions); GUD1 (FAIL, beta). This test differs
in the day-type key: the SPY **opening gap** (known at 09:30, the C3-MECH day-type), not SPY's move from the open. The IGR1
lesson is built into the bar: it must be positive on SPY up-close AND down-close sessions, or it is only beta.

**Mechanism:** a name that gaps up against an index gap-down carries an overnight premium bought at the open by news /
relative-strength buyers; in a risk-off open with no index tailwind that premium is sold once the opening auction is done.
Confirmation = the name already trades below its own open at 09:50 (after the first 20 minutes, owner anchor 2026-11-14).
Falsified if it is no better than the same stock rule on non-gap-down sessions (control) or is negative on up-close days.

**Rule (frozen):**
- 2-year lab frames (research/history2y/data/frames, 5-min bars), open months via `lib.months()`; the locked block
  2024-11-01..2025-02-28 is never read (asserted).
- Universe: adv20 >= $95M (lab ETB proxy, shorts only in liquid easy-to-borrow-type names), atr_d > 0, not SPY/QQQ/IWM.
- Day type: SPY gap (its `gap` column on the session) <= −0.40%.
- Entry bar: tod 950 only (the first lab bar). Condition: gap >= +1.0% AND fromOpen < 0 (below its own open).
- Short, t1s1, `mcf.research.gates.lab_trades` (production + TOD costs), one per symbol-day.
- Control: the identical stock rule on sessions with SPY gap > −0.40%.
- Configs tried: 1 (no threshold, bar or geometry search).

**Splits:** TRAIN <= 2025-12-31, VALID 2026-01-01..2026-10-05, LATE > 2026-10-05.

**Pass bar (BAR90 Testing bar, RESEARCH_RULES 22, configs 1 -> t >= 1.35):** pooled n >= 100 and avg R after costs > 0,
day-clustered t >= 1.35, positive months >= 54%, avg R w/o best day > 0, best-day share < 50%, avg R > 0 on SPY up-close
AND down-close sessions, TRAIN and VALID avg R > 0, and avg R minus the control's avg R > 0 in TRAIN and in VALID.
A pass = a Testing-arena suggestion (FYI / DECISION per BDI rules); nothing changes live.

**Forward:** if it fails, no forward shadow (beta lesson); if it passes, a journal-free tally from the next Move Hunt runs.
