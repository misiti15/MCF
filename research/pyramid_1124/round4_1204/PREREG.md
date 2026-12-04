Educational only — not financial advice

# Pyramid round 4 (2026-12-04 night) — pre-registration (written and pushed BEFORE any candidate is scored)

Research only: no config, setup, account, order or ledger change. Locked block 2024-11-01..2025-02-28 never read.

## 0. What is NOT re-tested (and why)
- SPY-close gates from midday breadth (breadth_1125 Part A 0/12; breadthgate_1127 0/6; daytype_1127; compassidx_1126):
  no new data angle except the vol-ETP tape, which lane A' below tests in 2 configs only.
- Hedge books of Primary shorts + gated longs (breadth_1125 Part B PYR4, longbook_1127 0/8, idxhedge_1127 0/12,
  hedgeb_1126): lane C is folded into lane D (a long that fires BY CONSTRUCTION on the shorts' bad days) as a book test.
- Earnings reaction-day intraday (ultimate_1119 round 4 ULT-28..35: all FAIL; blackout conflict), K6 mover list +
  direction (SECDIR-1130, GAPNEWS-1127), opening-drive / 09:35 entries (OPENDRIVE, E), rotation longs (L1, ROTLAG1),
  buy-the-flush longs (L2), GEN siblings (GENSIBS 0/56), Workbench copies of top-30 parents (WB-TOP30-1204 today).

## 1. Engine, windows, costs (all lanes)
- Engine: the lab-label engine of the 2-year screen (mcf.research.setup_lab labels on research/history2y 5-minute frames;
  R = 0.25 x daily ATR; target/stop first touch on 5-minute bars; timed exit 15:55). Entry = decision-bar close.
  The 1-minute caches of earlier rounds are gone in this container; this is the engine every lane uses tonight (r4lib.py).
- Costs: LIVE-L (primshorts_1126 cells_live.json, per price bucket x exit kind) is the verdict basis; LR8 and gross shown.
  Shorts + 1.2 bp of entry notional borrow, easy-to-borrow only (shortable + ETB in >= 90% of the 6 mcf-data-borrow
  snapshots 11-04..12-04; today's list applied backward = survivorship caveat). Price >= $5 at entry.
- Windows: FIT = 2024-10 + 2025-03..2025-09; CHECK = 2025-10-01..2026-12-03; T2 = 2023-01-03..2024-09-13 (bars rebuilt
  tonight, GET-only SIP, the 484-name retained list of every earlier T2 + UVXY/VXX/TLT/GLD). Entries >= 09:50, last
  entry bar <= 15:00, flat 15:55.
- Statistics per window: n, sessions, trades/session, avg R, win%, break-even win%, day-clustered t, avg R w/o best day,
  w/o top-2 days, best-day share, green-day %; random-entry control (same date and bar, random eligible symbol with the
  same side filters, 50 draws -> percentile of the candidate's avg R).

## 2. Ranking / tier rule (consultant steer 12-04 adopted; fixed now)
A config is a FINALIST if FIT avg R > 0 and FIT avg R w/o best day > 0 (LIVE-L). Finalists are ranked by
(a) CHECK and T2 avg R w/o best day and w/o top-2 days > 0, (b) best-day share < 50% (CHECK and T2), (c) day t >= 1.5
(CHECK and T2 each), (d) avg R > 0 on CHECK and T2 with LIVE-L and LR8, (e) symbol-day overlap with the Primary-short
proxy book <= 50%, (f) shorts ETB.
- TIER A: all of (a)-(f), random-control percentile >= 95 on CHECK and T2, >= 0.3 trades/session over T1, and pooled
  CHECK+T2 day t >= 2.0.
- TIER B: avg R > 0 and w/o best day > 0 on CHECK and T2, best-day share < 50% in both — but day t or volume short.
- Else FAIL. Lane B seeds are in-sample on T1 (generator / swarm searched the open history): for B1-B9 the deciding
  out-of-sample window is T2 (+ live after their creation); FIT/CHECK are reported as in-sample.

## 3. Lanes and configs (16 counted)

### Lane B — live-seeded mechanism families (9 configs)
Mechanism BD (C3-MECH "failed new extreme in a hostile tape"): a new high of day printed on thin relative volume with
RSI divergence while the index is falling = no buyers behind the push -> fade. Mirror for longs: a new low on thin
volume with bullish divergence while the index is rising = no sellers -> buy.
- B1 BD seed = GEN-261021-01 exactly: short, bars_since_hod <= 0, bear_div == 1, rvol_day <= 0.47, spy_fo < -0.25,
  window 10:30-12:00, adv20 >= $95M, t1s1, first hit.
- B2 BD early: B1 with window 10:00-11:00.
- B3 BD wide: B1 with rvol_day <= 0.60 and window 10:00-12:00.
- B4 BD mirror long: bars_since_lod <= 0, bull_div == 1, rvol_day <= 0.47, spy_fo > +0.25, 10:30-12:00, adv >= $95M, t1s1.
- B5 BD mirror long wide: B4 with rvol_day <= 0.60 and window 10:00-12:00.
Mechanism NM1 (C3-MECH "failed relief bounce after a large bad-news gap"): a name gapped down hard, trapped dip buyers
lift it above VWAP in the first hour, then it loses VWAP again after 10:30 while still below its open and with a
rising 5-minute SMA20 (the bounce) -> the trapped longs exit.
- B6 NM1 seed = NM1-cwt09-g10-vwaploss-short exactly: CWT a7(gap 10, trig 1) & fromOpen < 0 & sma20_slope_pct > 0,
  window 10:30-15:00, adv >= $1M, t1s1, first hit (head rows 09:35-09:45 from headtail / the T2 1-minute cache).
- B7 NM1 gap <= -7%.  - B8 NM1 gap <= -5% with adv >= $20M.  - B9 NM1 seed with window 10:30-12:00.
(No gap-up mirror: GUX-1202, the gap-up VWAP-reclaim long, already failed.)

### Lane D (+C) — SQZFLIP: long the squeeze after a stop cluster in the gap-down short family (5 configs)
Backlog nightly-1125-squeeze-stopcluster-flip-long (status idea, 1 config so far). Mechanism (C3-MECH "forced short
covering"): when many gap-down shorts are stopped within minutes, the tape has turned and the stopped names keep
running as shorts cover.
- Family proxy = the Primary short trio on the same engine: L3-gap-slope-fromopen-FD (refire, cooldown 1 bar, gap
  prefilter), RW3-gapdn-rsi5pop-flowsell-short-FD and RW5-heat30-flowsell-rsi5pop-gapdn-short-FD (adv >= $95M, first
  hit); ETB names only; each trade's stop = entry + 0.25 ATR; stop time = the first later 5-minute bar whose high >= stop
  before a low <= entry - 1R.
- Trigger T(K) = first bar close in [10:30, 14:30] with >= K distinct symbols stopped in the last 10 minutes (that bar
  + the previous one).
- D1 arm A K=10: buy each family symbol at the close of its stop-out bar at or after T (one lot per symbol-day,
  entry bar <= 15:00), t1s1 (deviation from the backlog's hold/t2s1: the label engine has t1s1 / t05s1 / t1s05 only).
- D2 arm A K=15.  - D3 arm A K=10, trigger window [10:30, 12:30] only (consultant: decide early).
- D4 arm B K=10: buy SPY at T, t1s1 (0.25 ATR; deviation from the backlog's 0.5 ATR).  - D5 arm B K=15.
Controls (not counted): the same names bought at the 12:00 bar on trigger days (day-matched baseline, as the backlog
asks) and the random-entry control. Book test (lane C): daily R of the family proxy alone vs family + D-arm (1R per
lot): avg day, worst-5 days, days <= -10R, correlation, R on the family's 10 worst days, per window.

### Lane A' — vol-ETP tape gate at the decision bar (2 configs)
New data angle only (no midday breadth re-run): UVXY's move from the 09:50 bar close to the decision bar.
- A1 long gate: allow a long only if UVXY's 09:50->decision return <= 0. A2 short gate: allow a short only if >= 0.
Applied to every lane-B/D candidate of the matching side; scored as the change in avg R and day t vs ungated, against
a random skip of the same fraction (50 draws). Passes only if it improves CHECK and T2 beyond the 95th random pct.

## 4. Counting
16 configs (9 + 5 + 2). Cumulative before tonight ≈ 10,175 (steady_1201 mechanism leg) + INDEX 1204 90 + WB-TOP30 1204
1,597 ≈ 11,862 -> ≈ 11,878. Lineage bar sqrt(2 ln N) ≈ 4.3 is reported next to every t; TIER A here is the BRIEF's
deploy-to-Testing bar, not a claim of significance at that bar.
