Educational only — not financial advice

# A11 amendments (pre-registration critic, 2026-12-26, before any hit, class or recall was computed). Tighten only; binding.
**Population and window**
1. **Class 0 WINDOW NEVER OPEN** (before class 1). 12-24 flattened at 12:55, last poll 12:54, so only bars closing <= 12:50 could be decided. 44 lab
   setup-days (window starts 13:00 or later) could not fire: own row, never "GATE OFF" or "PATTERN ABSENT". Drop all 12-24 bars with tod > 1250 (the packs hold
   13:00-15:59 after-hours prints; 64 more setups had their window cut). 11-27 after-hours bars stay in the warm-up, as Live's priors kept them.
2. **Denominator** of every bar = no-signal setup-days without class 0. Also give lab only, without the 85 IDX days, without 12-24, and to 12-22. The verdict is the worst of all and lab only.
3. Bars not polled still count: a trigger before the first poll or in a gap is MISSED. Seen in the poll logs: all nine accounts started 10:03-10:04 on 12-03 (closes
   9:50-10:00 lost), 9:53-9:55 on 12-17 and 12-18; explore1 had a 19-minute hole on 12-14 from 10:08.
**Definitions**
4. **Two layers.** MISSED = the window-limited mask is true on any decision bar of any tradable name, whatever Live would do next. Then trace with Live's rules: refire off acts only
   on the FIRST hit of a name (a lost first hit silences that name for the day); refire on uses refire_select; GEOM S drops a bar when stop_price / target_price is unusable
   (47 silent days). A "Live would stay quiet by rule" day is M4 with its code line. It stays in the MISSED count.
5. Build each setup with build_strategies / LabStrategy under its real name (side can depend on the name) from the frozen block merged with that day's frozen `exits` / `live`
   defaults (refire is absent in 674 blocks). Never import a module by path alone.
6. **NaN is not "off".** If a column the mask reads is NaN on a decision bar, that bar is NO DATA. GATE OFF needs finite gate inputs on every decision bar in the window; one NO DATA
   bar with the other conditions not proven false makes the day NOT TESTED. Same for a missing SPY / QQQ bar, disp_prev and breadth.
7. **Gate map first.** Before any class is counted, save `t1/gate_map.csv`: each condition of each module as market (reads only context columns or the date), clock, or stock (anything
   reading the name's own columns, also when mixed with SPY). Clock conditions are part of the window, never a gate. For index-ETF setups the ETF's own condition is stock; show them apart.
8. The live frame has no `symbol` or `date` column; 58 modules branch on them. Stacked masks must equal the per-name live-shaped frame on every bar for >= 100 names per module on >= 2
   sessions, comparing the separate conditions too ("no hits to compare" is not a pass). Also cut the frame at the decision bar for >= 50 name-bars: a mask that changes looks ahead; use the cut version.
**Universe and inputs**
9. Per account and day: its own universe file, its own earnings file (12-18..12-24 are the "alpaca-news" fallback: use as recorded, never rebuild), PTP list, and its OWN pins: only pinned lists of
   setups enabled that day (`pinned_symbols`), not pins.txt, which merges all accounts. A name pinned elsewhere must pass price / ATR% / volume here.
10. **Breadth is not in the frames.** Live breadth uses every polled name (~5,000 = priors minus earnings names plus context symbols), also those under the trading floors; the frame holds ~3,850.
   Compute it from the full pack. disp_prev: from pri/ after dropping that account's earnings names.
11. **build_frames.py check** (about 100 names on each of 12-02, 12-04, 12-07 against LabStrategy.generate and priors.py): priors equal, every column equal, no look-ahead. Two bugs, thin names only:
   (a) line 29 stops the warm-up after 4 sessions, Live takes the last 60 bars of up to 24 days: RSI / EMA / SMA50 / heat differ early in the day for names with warm < 60
   (10-18 a day above $5M ADV, 0-3 above $20M). Fix: for those names keep adding earlier sessions of `prev` (split-adjusted alike) until 60 bars, then rebuild only their rows.
   (b) lines 38-52: Live's opening volume ratio is `rvol().iloc[min(4, len-1)]`, i.e. at the name's FIFTH bar (whatever its minute), against `_profile` (needs >= 5 sessions with any bar; sessions with no bars
   are not zeros). The build uses 09:30-09:34 volume. Extended tier ($1-5M ADV) admission flipped for 3 of 67, 1 of 68 checked. Fix: recompute orv with `_profile` + `rvol` for all $1-5M names, add newly admitted ones.
   Only setups with min_adv under $5M are touched by (b): 177 lab setup-days, 60 silent. Until fixed, those days are "not tested for thin names" (NOT TESTED).
12. This clone's history starts 12-17; frozen files hold settings, not code. T2 must check (read only) that runner, lab, indicator and module files were unchanged since 12-02, or use the code of
   the day. Days on differing code that can't be rebuilt are NOT TESTED.
**A dead setup must not look quiet**
13. **Never-fired list.** Nine lab setups (90 setup-days) have no row on any day here. For each: is there a Live row before 12-02, did its module load in the live job (build_strategies skips a failed import with only
   a log line; e.g. numba, data files), and does the recompute find a trigger on any session? No proof of life = "alive not proven", listed by name, counted as NOT TESTED, not GATE OFF / PATTERN ABSENT.
   The five IDX setups (85 of 85 silent) get the same check.
14. Silent returns in `_step` that write no row: stale data, kill switch, late job (flatten only), lab bucket already done. T2 tests each per account-day (poll logs record polls even when entries are off).
15. **Journal loss.** For every MISSED day look for the same setup and name in that account's recorded quote log (`quotes/<day>` on its data branch; every journaled decision writes one). A quote without a journal row = lost row, a
   fault: counted as M5, own label.
**Causes and bars**
16. M3 can't be a catch-all. Tolerance = the 95th percentile, per column, of recompute minus Live's own inputs, or if those don't exist of final bars minus bars cut at the poll; saved before MISSED days are
   opened. M3 only if EVERY hit of the day is inside it; every hit needs a cause (M1-M4), else the day is M5. Report M5 also with all M3 moved into it.
17. MISSED of exactly 5% is a FAIL. PASS also needs: no setup MISSED on 3+ sessions, no account-session with 3+ MISSED setups, unless each is traced to a named cause; and no setup with M5 on 2+ sessions
   (one dead setup on all 17 days is only ~1% and would slip under the M5 bar). Any such cluster is reported by name as a fault whatever the total.
18. Calibration (a)-(c) also by context column, refire on / off, GEN vs other, and account. A stratum with >= 20 cases failing its bar makes its silent days "at least" only, and PASS is impossible. Strata with < 20: say "too few".
   GEN is 993 of the 1,608 silent days, so a pooled pass carried by busy L3 setups isn't enough. Calibrate on every journaled row, all statuses (12-24 cut as in 1).
19. Also report the reverse check: of setup + name + day hits the recompute finds on days Live WAS active, the share Live journaled, by cause. No bar, but a low share must be in the headline.
20. Clusters: bootstrap by session, and by setup family; use the wider upper limit. Give the worst session and worst account next to every pooled share.
21. Coded setups (96) use the class's own `eligible` + `generate` minute by minute with peers, ranks and pins as Live; a full-day call only if shown equal. No split for them: MISSED / not missed / NOT TESTED.
