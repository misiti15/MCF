# GDGU-1216 — pre-registration (BDI 2026-12-16, written before any two-year read)

Educational only — not financial advice.

**Source (COVERAGE + CAPTURE, tonight's Move Hunt).** 12-16: SPY gapped +0.48%, sat −0.3..−0.4% from its open at
09:50, dipped to its 11:10 low and closed up. The day's biggest long moves were large, liquid names that had gapped
DOWN against the gapped-up index and were bought back (8 of 10 decided 09:35–09:45): UNH (gap −3.2%), SBAC (−1.65%), ABBV
(−1.15%), THC (−1.12%), GILD (−1.06%), HUM (−1.02%), PEG (−0.96%), MOH (−0.94%), DVA (−0.91%), REGN (−0.81%) — 10 of
the top-25 long moves, each 1.05–1.41 daily ATR within ~20–90 min, none caught (8 "no setup signalled", UNH / MOH "traded outside the move").
The candidates group lost on this up day (−5.24R), and the owner wants setups that are positive on up days.

**Mechanism.** A stock that gaps DOWN on a morning when the index gaps UP has an own-name dislocation (a downgrade,
sector rotation, overnight selling) that is out of step with the tape. If buyers already push it back above its own
open by 09:50 (the gap is being bought, not extended), the gap-down was a liquidity dip, not news-driven repricing, and
the stock tends to close part of the gap toward its prior close while the index tape is supportive. **Falsified if**
these longs do not beat costs, do no better than random same-minute longs (excess ≤ 0), or do no better than the same
rule on sessions when SPY did NOT gap up (reported descriptively; if the gap-up subset is not better, the "out of step
with the tape" part is wrong).

**Differs from parked / failed tests (cited, not re-tested):** GUFAIL-1214 (gap-up sessions, SHORT names already below
their open; +0.008R, day t −3.05 — the short side of a similar population lost, which is evidence for, not against,
this long); RSFADE-1215 (short a stock's strength on a falling tape; −0.032R, day t −1.67); RSHOD-1211 (long new HOD on
a weak tape, lunch; −0.152R); BEG-04 quiet gap fade (parked; gap-up fades, no index condition); RW3 / RW5 / RW7
gap-down families are SHORTS of gap-down names (live). None buys a gap-down name that is already above its own open
on a gap-up tape at the 09:50 anchor.

**Guardrails checked (CLAUDE.md rule 26 / STOP2):** not a day-type on/off switch, gate or cap on a live setup (the SPY
gap is part of this new setup's own trigger, as in RSFADE / GUFAIL); not a GEN / CWT12 / CWT14 variant; not a sizing or
exit tune; no Workbench tune. Entry at the 09:50 anchor (owner rule: never at 09:30). A new stand-alone long (no borrow
needed).

## Rule (one config; frozen)
- Engine: 2-year screen (Setup Generator panel, `mcf.research.generator.data.load`, workers 1; 5-min lab frames,
  production + TOD costs, live earnings blackout removed). Locked block 2024-11..2025-02 never loaded (loader asserts it;
  re-asserted in the script).
- Session: SPY `gap` ≥ +0.25 (SPY opened at least 0.25% above its prior close; from SPY's own panel row).
- Stock: adv20 ≥ $95M; not SPY / QQQ / IWM; `gap` ≤ −0.75 (opened at least 0.75% below its prior close).
- Bar: the 09:50 bar only (`tod` == 950, the panel's first row = decision at the 09:50 anchor); `fromOpen_atr` > 0
  (above its own open at 09:50) AND `from_pc_atr` < 0 (still below the prior close: gap not yet filled).
- Long, geometry `holdtr` (stop 1R = 0.25 daily ATR, trail 1R behind once +1R, flat 15:55) — the panel's
  `r_long_holdtr`. One entry per symbol-day by construction.

## Pass bar (fixed now; all must hold — same bar as RSFADE-1215 / GUFAIL-1214)
n ≥ 100 on ≥ 20 sessions; avg R > 0; day-clustered t ≥ 1.35 (BAR90, lineage N 1); TRAIN avg > 0 and VALID avg > 0;
excess vs random same-minute longs > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0; best-day
share of positive R < 50%; positive months ≥ 54%.
Near-miss (→ arena suggestion only, FYI, never a gate): avg > 0, VALID > 0, excess > 0 in both, day t ≥ 1.0.
Also reported (descriptive, not part of the pass): the same stock rule on sessions with SPY gap < +0.25 (mechanism
check), session regime up / flat / down split, stock gap −0.75..−2% vs ≤ −2%, per-session list.

Forward shadow (journal-free, from 12-17 on): the same rule on Alpaca 1-min bars (09:30-09:50 own open, prior daily
close, daily ATR14; SPY gap ≥ +0.25%), entry at the 09:50 close, holdtr on 1-min bars, LR8-style cost 1c + 1 bp × 1.4
per side; running n / avg R / day t vs the pass bar. Today's (12-16, the source day, in-sample) row is logged as
in_sample and never counted.

Configs counted: 1. Finalists 1. Lineage: new family. PASS → backlog finalist + owner DECISION (testing-arena
admission); otherwise backlog parked. No ledger entry, no live change.
