Educational only — not financial advice

# A11 pre-registration: what is a no-signal day? (Explorer-A, 2026-12-26)

**Question.** A1 found that most silent setup-days had no row in the journal at all. Was there really nothing to trade, or did the system
miss a trigger without writing it down? The second would be a fault and would reopen A1.

**Known before writing (not blind).** 12-02..12-24 has 3,010 testing setup-days; 1,608 have no signal row and no trade (1,363 up to 12-22, the
number in the topic). 1,512 of the 1,608 are `type: lab` setups, 96 are coded setups; the five IDX setups are silent on 85 of 85 days. A2's
Session replay matched 99.2% of Live signals on five sessions; accel_1222 put lost decision bars at 0.7%. Runner code read: lab setups are
evaluated once per completed 5-minute bucket, only when a poll sees that bucket's last minute or the first bar after it. No trigger has been recomputed and no class counted.

## Population and data
- **Live** journal rows (paper, run 1): `../2026-12-24-A-seat-use/data/` setup_sessions / signals_arena. 17 sessions 2026-12-02..12-24, Testing A-H and the
  Setup Generator, Graveyard out, inferred seats out. 12-24 is a half day (13:00 close): headline also without it, and for the 1,363 to 12-22.
- Setup settings = the frozen `setups/<date>.json` each account used that day. Code = trading branch head 31f8c704.
- **Offline trigger recompute** (its label everywhere; not Live, not Session replay): recorded 1-minute bars -> the 5-minute lab frame as
  LabStrategy.generate builds it (`build/build_frames.py`), then the setup's own mask(). 12-02 and 12-15 use a full raw refetch, because the
  published packs stop at 12:02 and 10:43. Universe = that morning's universe.csv, price / ATR% / volume floors, extended-tier opening-volume rule, PTP list, earnings
  blackout, setup min_adv, prefilter, symbols list, window. Context columns (spy_fo, qqq_fo, breadth, breadth_open, qqq_vwap, disp_prev) by the live functions.
- No R, no P/L and no what-if appears in this study. No locked block, no orders.

## Classes for a no-signal lab setup-day (one each, in this order)
1. **MISSED**: the full trigger was true on at least one tradable name and decision bar inside the window, yet nothing was journaled.
2. **GATE OFF**: the setup has a market or calendar condition (SPY / QQQ move, breadth, day of week...) and it was false on every decision bar in the window.
3. **NEVER TOGETHER**: the market condition was true on some bar and the stock conditions were true on some name and bar, but never at the same bar.
4. **PATTERN ABSENT**: market condition true on some bar (or the setup has none), and no tradable name met the stock conditions on any bar.
5. NOT TESTED: module can't be recomputed. Reported, never dropped.
- Modules with a CONDS list are split condition by condition. Others: split by reading the module's own code; the split must reproduce mask() exactly
  (100% of rows on all 17 sessions), else the day is only MISSED / not missed and is labelled "not split".
- The 96 coded setup-days get their own table: the setup's own signal function on the full day's recorded bars. Counted in the headline.

## Why was it missed? (trace of every MISSED day, from the poll logs)
- M1 the name's bar was not there or late when the runner looked; M2 no poll landed on the minute that decides the bucket (slow or absent polls); M3 on the edge:
  recomputed value within the rebuild error of a threshold (rebuild error = the spread measured on signals Live did journal, not chosen by hand);
  M4 a known quiet drop in the runner code (name the line); **M5 unexplained** = a possible fault.

## Bars
- **Calibration first.** On lab setup-days where Live did journal signals: (a) the recompute finds >= 95% of setup-days, (b) >= 95% of
  setup + name + day signals, (c) >= 90% of setup-days with exactly ONE journaled name (the hard case, closest to a missed day). If any fails,
  the MISSED count is only "at least / at most", and PASS is impossible.
- **PASS (silence is real, A1 stands):** MISSED of any cause <= 5% of no-signal setup-days, 95% session-clustered upper limit <= 5%, and M5 <= 1%.
- **FAIL (reopens A1):** MISSED >= 5%, or M5 >= 2%. Anything between, or calibration failed: **PROMISING** (say what is missing).
- A NOT TESTED share above 5% also rules out PASS.
- False alarms are possible in one direction only by design (a rebuilt value differs from Live's); the count of MISSED before any explaining is what the bar uses.

## Tracks
T1 recompute, calibration, classes. T2 trace of MISSED. T3 anatomy: share of each class by family, session and gate type; for GATE OFF how far
the market was from the gate; for the rest which single condition blocked most (leave-one-out); how many silent days are shared by many setups at once. T4 the coded setups.
Verifiers with their own code for T1+T2, T3 and T4, then one skeptic over everything. Planned configurations: T1 1, T3 3, T4 1 = 5. Extras are labelled [added] and counted.

## Not allowed (rule 26)
No looser gate or threshold, no day-type on/off switch, no early verdict, no bench or trim suggestion (low-activity setups keep their seats), no speed
project. "GATE OFF" says how the setup is built, not that the gate is wrong. Setups whose gate never opened stay in testing.
Rule changes in the window to show: ARENA 12-02, HALT-SCALE-1202 from 12-03, lineup changes 12-07, 12-09, 12-15, 12-17, 12-21.
