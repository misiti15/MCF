Educational only — not financial advice.

# GW9 gapup — pre-registration (written 2027-01-02 ~01:40 ET, committed and pushed BEFORE any VALID / LATE scoring)

Queue `mech-gapup-movehunt` (C3-MECH study 1). Prior work cited, not repeated: the Live gap-up Move Hunt of 12-02
(research/bdi/1202/gapup_mh_out.txt, 9 sessions), GUD1 (research/bdi/1119/gud1_bt_out.txt, FAIL, −0.042R, 1 config),
GUX-1202 (research/bdi/1202/gux_bt_out.txt, FAIL, VALID −0.038R, 1 config), IGR1 0/8, reddit-1105 gap-up-holds 4 configs
−0.075..−0.086R, live ULT-05-withgap-cont-long −17.5R on 539, movehunt_1127 / movehunt_1209 (side of a mover is a coin flip;
0 of 20 setups after costs), Kestrel B6 big event gaps FAIL on 2,850 trades.

## What has been looked at before this file (idea formation; TRAIN only)
- live_mh.py → live_mh_out.txt: Live catalogue 10-29..12-31 by SPY open type (descriptive; outside TRAIN and VALID).
- build.py + `desc.py TRAIN` → desc_train_out.txt: 2-year history bars, sessions ≤ 2025-12-31 only (234 sessions, 60 SPY
  gap-up). Cells scanned there: 3 decision bars × (18 gap×SPY-state + 30 gap×fromOpen cells) × 2 sides = **288 cells**
  (+ 180 control cells). These count as configurations tried for this study. VALID (2026-01-01..10-05) and LATE
  (2026-10-06..12-03) rows of the panel / catalogue have NOT been printed or scored.

## Data / engine
2-year lab frames (research/history2y, 5-min bars 09:50–15:00, 1,226-name minute-history universe — not the full ~3,000),
engine **E2 2-year screen**: lab geometry t1s1 (target 1 × / stop 1 × 0.25 ATR), production costs with the time-of-day entry
multiplier (`mcf.research.gates.prod_r`), one trade per symbol-day. No new simulator. Locked block 2024-11-01..2025-02-28
never read (lib.months(), asserted). Universe: adv20 ≥ $95M, close ≥ $5, atr_d > 0, no index / leveraged / inverse /
volatility ETPs (the GUX-1202 EXCL list). SPY gap = the `gap` column of SPY's 09:50 row (open vs prior close).
Splits: TRAIN ≤ 2025-12-31; VALID 2026-01-01..2026-10-05; LATE 2026-10-06..2026-12-03 (reported only; overlaps Live).

## Candidates (2 configurations, fixed)
**GUF1 — Gap-Up Day Big-Gapper Fade Short.** Mechanism tag (C3-MECH): day type known at 09:30 (SPY gap ≥ +0.30%). On an
index gap-up, a stock's own large gap is partly crowd / beta demand that arrives at the open; once the first 20 minutes
have passed with the stock still above its open, that demand is spent and the gap gets sold. Falsified if the identical
rule on other sessions does as well, if it does not beat same-bar random shorts, or if it loses after costs.
- Day: SPY gap ≥ +0.30. Stock: gap > +4.0% (and ≤ 50%). Entry: the FIRST 5-min bar with tod 09:50–10:30 where
  fromOpen ≥ +0.25%. Side short, t1s1. One trade per symbol-day.
- TRAIN evidence that motivated it (per-trade, after costs): short +0.08..+0.28R at 09:50, +0.18..+0.25R at 10:00,
  +0.06..+0.25R at 10:30 in the fromOpen ≥ 0.25 cells; longs −0.16..−0.43R; the same cells on other sessions short
  ≈ −0.22R. Warning noted now: the TRAIN day-clustered t of these cells is ≈ 0 (few sessions carry it).
- Reported also (not a pass condition): the easy-to-borrow subset (data/universe.csv snapshot, not point-in-time).
  Earnings-blackout names cannot be removed (no point-in-time earnings calendar on the 2-year frames) — disclosed.

**GUP1 — Gap-Up Day Shallow-Pullback Long.** Mechanism tag: day type known at 09:30 (SPY gap ≥ +0.30%). TRAIN catalogue:
70% of the long movers on gap-up sessions had gapped up with the index, but only 40% were above their open and 30%
above VWAP at the decision bar — they pulled back first. A shallow first-20-minute pullback in a with-index gapper is
profit-taking that late buyers absorb; a deep one (≤ −1%) is a failed gap. GUX-1202 waited for a VWAP reclaim and paid
for the confirmation; GUP1 buys the shallow pullback itself at the first decision bar.
- Day: SPY gap ≥ +0.30. Stock: gap +0.3% .. +4.0%. Entry: the 09:50 bar only, with fromOpen in [−1.0%, −0.25%]. Side long,
  t1s1. One trade per symbol-day.
- TRAIN evidence: long +0.047R (gap 0.3..1.5, n 1,685, day t 0.27) and +0.060R (gap 1.5..4, n 279, day t 1.19).

**Controls for both:** (a) CTRL = the identical rule on sessions with SPY gap < +0.30%; (b) RANDOM = the mean R of ALL
liquid names on the same session, same bar, same side (the expected value of a random entry at that minute); the
candidate's excess over it is tested with a paired day-clustered t.

## Bar and pass rule
Configurations scored on VALID: 2 here + lineage 14 (GUD1 1, IGR1 8, reddit-1105 4, GUX 1) = 16 → t_required(16) = **2.36**.
(With the 288 TRAIN cells counted as tries it would be 3.38; both are reported.)
**PASS (all, per candidate):** VALID avg R > 0 after costs with day-clustered t ≥ 2.36; TRAIN avg R > 0; VALID avg R
w/o best day > 0 and w/o top 2 days > 0; best day < 50% of VALID total R; VALID candidate − CTRL ≥ +0.03R per trade;
VALID excess over RANDOM > 0 with paired day t ≥ 2.0; ≥ 30 VALID sessions with trades.
**PROMISING:** VALID avg R > 0, w/o best day > 0, beats CTRL and RANDOM, but t below the bar. Else **FAIL**.
Every candidate line shows: n, sessions, avg R, avg R w/o best day, best-day share, day-clustered t (mean of per-session
mean R, mcf/analytics/robust.py), avg R w/o top 2 days, gross R, and a cost sensitivity at 6.5 bp round trip
(Kestrel "LR8-strict", reported only).

## Capture rate (reported, not a pass condition)
2-year catalogue = top 25 movers per side per session (decision 09:50..14:30, best decision bar per symbol, move = max
favourable excursion over the next 90 min capped at 15:00, in daily-ATR units). A candidate "catches" a move when it has
a trade on that symbol in the move's direction entered between decision − 30 min and the extreme (as moves.py).
Reported on gap-up sessions: 2-year (all names; no blackout calendar, so no tradable-only cut there) and on the Live
catalogue's gap-up sessions that the frames cover (11-02..12-03), 'all' and 'tradable' sets, next to the live book's
capture from live_mh_out.txt.

## Routing
Research only. A pass is a PROPOSAL (arena admission suggestion for the owner / nightly, after hours); nothing is
changed by this study. Not a guarded category: the gap-up day type is part of a NEW setup's own trigger; no switch on
any existing setup (rule 26 day-type switches — prior: research/bdi/1119 GUD1, P2 "0 of 67 setups positive on gap-up
days in both halves").
