# IDXLOW-1208 — pre-registration (BDI 2026-12-08, written before any 2-year number was looked at)

Educational only — not financial advice.

Two pre-registered tests on one frame, one configuration each (configs 2 in total, no threshold / geometry search):
**L24 (swing lead, short side)** and **IDXLOW-DIP-LONG (new tested idea, COVERAGE, long side)**.

**Source:** session 2026-12-08 (SPY +0.47% at 09:53, low −0.38% at 11:05 vs its open, close +0.30%; QQQ +0.61%).
- Swing autopsy (Primary-candidates group, 12-07 card): the 11:00 → 11:27 leg −6.35R came from GEN-261020-10 (Gen) shorting
  18 names 10:45–11:02 — into SPY's session low after a ~0.8% fall from its 09:50 level; SPY turned at 11:05 and the lots were
  stopped / bled (−2.13R on 18 lots for the day). Same swing type as `swing-burst-chase` (11-06) and L10.
- The day's winners did the mirror: 11:00 dip-buy longs GEN-261027-06 (Graveyard) +46.93R on 51 lots and GEN-261202-02 (Gen)
  +23.69R on 27 lots. On 12-07 (gap-down grind) the same two lost −15.45R / −7.88R (nightly-1207-entry-vs-spy-drift-0950).
One day, hindsight: it only nominates the rules.

**Prior results in the lineage (flagged, not repeated):** bdi1021-index-low-in-short-gate (no shorts AFTER the index low is in
and SPY is back above VWAP: 196 configs, FAIL — the gate removed better-than-average shorts; pure up-day beta); swing1117-L14
(bounce entries after SPY's 09:35–12:00 low <= −0.75%: FAIL, configs 1); swing1105-L9 (longs on SPY <= −1% at 10:00: FAIL, n days
2); swing1106-L10 (burst after QQQ −0.40% in 30 min, scalp target: FAIL); fb1 flush-chase shadow (stock at own LOD). These tests
differ in the state key: SPY **at** its running low since 09:50 (within 0.05%) after falling >= 0.40% from its 09:50 level, in
the 10:30–11:30 window — i.e. BEFORE any bounce, anchored after the first 20 minutes (owner anchor 2026-11-14). Not a day-type
switch: a per-bar index state, tested as research only.

**Mechanism:** a late-morning index flush that takes SPY to a fresh low well below its 09:50 level is where forced / momentum
selling exhausts; a stock that is also at its own low at that minute is sold by the late shorts and bought by the dip buyers.
Shorts there sell the flush (worse than the same stock trigger when the index is not at its low); longs there buy it.
Falsified if class A shorts are no worse than class B, or if the long side is only a beta bet (negative on down-close days)
or no better than the same stock trigger when the index is not at its low.

**Frozen rule (both tests):**
- 2-year lab frames (research/history2y/data/frames, 5-min bars, `context=True` for spy_fo), open months via `lib.months()`;
  the locked block 2024-11-01..2025-02-28 is never read (asserted); sessions >= 2026-12-08 excluded (discovery day).
- Universe: adv20 >= $95M, atr_d > 0, not SPY/QQQ/IWM.
- SPY state per (date, tod): a950 = spy_fo at tod 950; runmin = running min of spy_fo over tod 950..tod.
  **Q (index at its low)** = tod in [1030, 1130] AND spy_fo <= a950 − 0.40 AND spy_fo <= runmin + 0.05.
  **N (index not at its low)** = tod in [1030, 1130] AND spy_fo >= runmin + 0.15.
- Stock trigger (both sides): tod in [1030, 1130], fromOpen <= −0.50, dist_lod_atr <= 0.15 (at / near its own low).
- One trade per symbol-day per class (first qualifying bar), `mcf.research.gates.lab_trades`, t1s1, production + TOD costs.
- Splits: TRAIN <= 2025-12-31, VALID 2026-01-01..2026-10-05, LATE > 2026-10-05.

**L24 (short side): class A = trigger AND Q; class B = trigger AND N.** Claim: A shorts are worse than B shorts.
Backtest pass bar: n_A >= 300 on >= 30 sessions; avg R(A) < 0; avg R(A) − avg R(B) <= −0.05R pooled; excess <= 0 in TRAIN
and in VALID; day-clustered t of (A per-session mean − pooled B mean) <= −1.35; the worst session's share of A's negative R
< 50%. Forward pass bar (live journals, shadow tally every later session, judged on the 9 non-Graveyard accounts, Graveyard
reported apart): short lots entered 10:30–11:30 while SPY's 1-min close at the entry minute is <= its 09:50 level − 0.40% (of
the open) and <= its running low since 09:50 + 0.05%, vs the other shorts entered 10:30–11:30 on the same sessions:
>= 8 qualifying sessions, n >= 150, A − others <= −0.10R, day-clustered t <= −2.0. Reaching it = a DECISION (arena
suggestion: shadow block of shorts at the index low). Logged forward whether the backtest passes or not.

**IDXLOW-DIP-LONG (long side): class A = trigger AND Q, long; control = trigger AND N, long.**
Pass bar (BAR90 Testing bar, RESEARCH_RULES 22, configs 2 -> t >= 1.35): n >= 100 and avg R after costs > 0, day-clustered
t >= 1.35, positive months >= 54%, avg R w/o best day > 0, best-day share < 50%, avg R > 0 on SPY up-close AND down-close
sessions, TRAIN and VALID avg R > 0, avg R minus the control's avg R > 0 in TRAIN and in VALID. A pass = an arena
suggestion (it would be a new setup; testing admission rule applies); nothing changes live.
