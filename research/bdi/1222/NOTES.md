# BDI 2026-12-22 (Tuesday, full session; gap-down open that turned up after 12:30)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it,
Graveyard −120R; the per-setup stop counts open R); burst brake 30 / 10 min; FRIDAY-1218, ROT-B7, ORIGVAR-1218 (from
session 12-21); GEN-WEEKLY-1220, GEN-FILL-1221 (9 new Gen-seat setups from 12-21); **SEAT-MIN from 12-22** (seat-fill
audit counts only setups with >= 10 signals — no trading code changed). Account totals are not like for like with the
week before 12-21. Not redone here (read from research/owner_inbox/2026-12-22.md): nightly loop (clean close, A–H
−34.42R, Gen −9.64R, Graveyard −7.34R; shorts 383 lots −66.2R / longs 168 +14.8R), consultant (BURST-1222: GEN-261029-06's
same-minute bursts are its edge, +0.176R vs +0.015R), today's research (upshort r1–r3 64 configs 0 viable; GEN-POOL-1222
200 screened, 6 of 111 shorts positive on up days; backlog re-run 0 of 30; earnings calendar research/earnings_cal_1222;
Workbench queue 0 of 4).
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals fetched fresh after the close (551 lots:
168 long +14.81R / 383 short −66.21R — matches the nightly loop). Group = top 10 of the docs/live/primary_candidates.json
membership_log entry with `after` 2026-12-21 (the list in force on 12-22; 9 shorts + 1 long): **0 of 10 traded (0.00R)**,
so there is no candidate swing to autopsy; step 0b runs on the Testing H account instead.
Day type (09:50 SPY tag, mcf.report.c3score): **gap-down / 09:50 down**. SIP 1-min: SPY gap −0.35%, −0.28% from its open at
10:00, low −0.55% at 12:29, high +0.04% at 15:57, open→close −0.01%; QQQ low −0.86% 12:29 → close 0.00%; IWM low −0.84%
→ −0.53%. Scripts = copies of research/bdi/1221 (date / inputs only) unless noted; swings.py targets Testing H; mh_append.py
and nngf_bt.py are new. Scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; mh_append.py → mh_append_out.txt; 50 rows appended to moves/moves.csv)
- **Capture ALL 5/50 = 10% (+9.06R); TRADABLE (live blackout out) 5/49 = 10%; tradable AND no calendar earnings 5/47 = 11%**
  vs 12-21 2% / 2% (+0.26R). **Caveat: 4 of the 5 catches are Graveyard setups** (CDNS +3.66R, RDDT +1.43R, NYT +0.96R,
  BJ −1.16R); outside the Graveyard only MP (long 09:35 → 10:18, +7.0% gap: Testing B BEG-GNG-gap-and-go-long +1.51R,
  Testing C orb20_a-WB3 +1.16R, Testing F BEG-ORB-orb15 +0.33R) = 1/50 (2%).
- Misses: no setup signalled 35, wrong side only 5 (6 lots, +5.90R — MP shorts after the pop +4.17R, EOG / AR shorts),
  traded outside the move 4, blackout 1 (COP, live list).
- **Earnings tags (new calendar, research/earnings_cal_1222/earnings_calendar.csv):** PAYX is a calendar EARN move on
  BOTH sides (reaction 12-22: short 09:35 → 10:06 1.42 ATR, then long 10:05 → 11:31 1.04 ATR) — and it was NOT on the
  live blackout list (earnings/2026-12-22.json, marked incomplete), so it counted as tradable; no setup signalled. ADP
  short (09:35, 0.77 ATR) is a same-industry sympathy move (not tagged: no own event). COP is on the live list but has no
  calendar event in 12-17..12-22. MOH's calendar row is a date notice (not an event). Column `earnings_dates` in the
  appended rows carries the calendar reaction date.
- **What was known at the decision point:** 30 of 50 decided before 09:50 (16 long, 14 short); median move 0.85 ATR
  (12-21 0.95). Long side = an energy / natural-gas drive at the open (EXE, EQT, RRC, AR, EOG, COP, CNQ, OVV; uranium
  CCJ / URA at 09:55) with extremes by 10:20–10:58; short side = software / design-tools (CDNS −2.4% gap, SNPS), payroll
  (PAYX, ADP) and a few names that popped then faded (HIMS +4.5% from open → short 10:25, RDDT, URA, CCJ, MP — the
  reversal of the morning pop, i.e. our wrong-side lots were right). After 09:50: SN short 13:30 → 14:52 (2.44 ATR, the
  day's largest, no setup), PURR long 14:45, SBIT / MSTZ (crypto inverse ETFs) shorts into the close (bitcoin rallied).
- Precursors: the sector-drive-at-the-open theme (energy) recurs, but the sector lineage is spent (SECDIR-K6,
  SECPERSIST, SECGAP-1210) and the opening drive held into 09:50 failed (mh-1209-od-b). No new precursor test.

## 0b Swing autopsy — Testing H (the group did not trade) (swings.py → swings_out.txt, timeline_p.csv)
**43 lots (8 long, 35 short), close −7.24R ($−33); 5-min peak +8.34R at 15:20 (1-min +8.45R 15:19), trough −7.24R at the
close; range 15.69R (threshold 3.92R).** Setups: RW3-gapdn-rsi5pop-flowsell-short-FD 15 (+0.56R: 4 targets +3.41, 11
flattens −2.85), RW5-heat30-flowsell-rsi5pop-gapdn-short-FD 11 (−3.33R, latched), L3-gap-slope-fromopen-FD 9 (−3.50R, all
flattens, latched), ULT-05-withgap-cont-long 7 (−1.36R, time stops), NM-ETF-late-dip-di-long 1 (+0.39R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 12:56 → 14:06 (short build into SPY's turn) | −7.85 | −5.50 | −0.50 | −0.78 | −1.07 |
| 14:06 → 15:19 | +15.27 | +6.95 | +2.34 | −0.02 | +6.01 |
| **15:19 → 15:56 (the swing, peak → close)** | **−15.69** | **−9.32** | +1.63 | 0.00 | **−8.00** |
| · of which 15:48 → 15:59 | −10.57 | −3.93 | +1.02 | 0.00 | −7.66 |

- Parts sum exactly (assert in swings.py; check column in swings_out.txt).
- Timeline: 28 shorts open at 14:06, 33 at 15:19 (net beta −50.1R per +1% SPY); no entry after 15:19. SPY −0.24% → −0.01%
  from its open 15:19 → close. 29 of 43 lots were flattened at 15:55 for −9.38R; stock-specific −8.00R in the last 37 min
  includes those flatten fills and costs (MCHP −3.18R, P −2.77R, VSAT −1.25R — L3-fromopen; RDDT −1.51R RW5; IWB −0.73R RW3).
- **Cause (one line):** an all-short gap-down book held into a closing rally — 33 open shorts (net beta −50R per +1% SPY)
  gave back +8.3R and went −7.2R in the last 40 minutes as SPY climbed back to its open; 59% market, the rest the
  shorted names' own late squeeze and the 15:55 flatten fills.
- Swing type merged into `swing-short-book-index-ride` (give-back side; 7th example, first on Testing H).
- **Leads: 0 new.** The remedies would be an earlier exit / profit lock on gap-down short fades = STOP2 "earlier exits on
  gap-down short fades" (rule 26, evidence lines there), or a day-type switch (rule 26); the midday-flip exit (L12,
  MFX1, 1 config) failed on false flips (VALID day t −0.17). L15 (late cover of loser shorts) already tallies the
  closest shape: today +3.48R on 48 lots, Testing H only +0.14R on 7 — today's give-back was in names NOT down 2%.
- One-big-day check (rec.py → rec_out.txt; whole Live record, all accounts, identical signals once):
  - **RW3-gapdn-rsi5pop-flowsell-short-FD** (H): 380 tr / 50 sessions, +27.75R, avg +0.073, w/o best day +0.010 (10-22 = 88%,
    `1 day`), w/o top 2 −0.038, day t 0.00, shrunk +0.024.
  - **RW5-heat30-flowsell-rsi5pop-gapdn-short-FD** (H): 364 / 50, +24.91R, avg +0.068, w/o best day +0.016 (10-22 = 79%,
    `1 day`), w/o top 2 −0.014, day t +0.30, shrunk +0.019.
  - **L3-gap-slope-fromopen-FD** (H): 629 / 47, +26.68R, avg +0.042, **w/o best day −0.013** (10-20 = 126%, `1 day`),
    w/o top 2 −0.076, day t −1.37, shrunk +0.015.
  - RW7-gapdn-bounce-early-short-FD (F, −13.11R today; RW7-REEVAL open): 1,391 / 49, −40.96R, avg −0.029, w/o best day
    −0.061, w/o top 2 −0.088, day t −1.77, shrunk −0.036.
  - GEN-261029-06 LATE short (G, −7.78R / 38): 445 / 19, +38.01R, avg +0.085, w/o best day +0.040 (11-20 = 58%, `1 day`),
    w/o top 2 +0.019, day t +1.30, shrunk +0.039.
  - GEN-261205-14 AM short (C, +6.07R / 12): 25 / 4, −1.90R, w/o best day −0.613 (today is its best day), day t −0.96.
  - GEN-261027-04 PM short (C, −6.99R): 118 / 14, −1.58R, w/o best day −0.082, day t −1.00.
  - GEN-261125-09 MID short (Gen, −9.02R): 32 / 7, −15.43R, avg −0.482, w/o best day −0.508, day t −3.05 (nightly: new
    FOOTRACE-EXIT watch).
  - GEN-261202-02 MID long (Gen, +4.62R): 109 / 6, +8.65R, w/o best day −0.183 (12-08 = 274%), day t +0.63.
  - GEN-261020-09 MID long (D, +2.90R): 378 / 21, +79.29R, w/o best day +0.022 (11-13 = 92%, `1 day`), w/o top 2 −0.072,
    day t +0.48.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L24 shorts at the index low:** no A-state minute (SPY low since 09:50 −0.57% at 12:30, after the window); other
  10:30–11:30 shorts n 38 −0.043 (GY n 51 −0.032). Running unchanged **3 sessions, n 38, −0.530R, day t −2.29** (bar >= 8
  sessions, n >= 150, <= −0.10R, t <= −2.0) — still the best-signed lead.
- L22 (QQQ morning-low reclaim): TURN (QQQ low −0.63%) but 0 A lots (other 11:00–12:59 shorts n 61 −0.235); running 3 / 134 /
  +0.142 / t 1.40.
- L3: not qualifying (SPY −0.24%, IWM −0.44% at 10:00); running 8 / 629 / −0.070 / t 0.43.
- L6 counter-index: counter shorts n 62 +0.440 vs others n 489 −0.161 (counter minus others +0.601) → running 30 sessions,
  n 10,360, −0.230, t −1.13.
- L15 15:30 close of short losers <= −2%: **+3.48R on 48 lots** (24 better; Testing H +0.14R on 7).
- L20 (losing sector XBI −1.00 pts vs SPY at 15:00): delta +0.60R on 8 lots (50% better; Testing H −0.66R) → running 13 / 232 /
  −0.017 / t −1.12.
- L21 stack lots: 5 lots −0.443 vs others −0.139 (63rd pct of null; all Testing H L3-fromopen) → running 14 / 156 / −0.122 / t −0.06.
- L1 no NS5 longs; L2 / L19 no trigger; WMTU (closed FAIL 12-17, log kept): weak morning (QQQ −0.47% at 09:50, low −0.82%)
  but no turn by 13:30.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market)
- **Testing H**: $−32.57, 43 trades, −7.24R (avg −0.168R); peak +8.34R 15:20; best `RW3-gapdn-rsi5pop-flowsell-short-FD` +0.56R (15), worst `L3-gap-slope-fromopen-FD` −3.50R (9, latched); long −0.97R / short −6.27R.
- **Testing G**: $−47.12, 53, −10.29R (−0.194R); peak +1.80R 14:50; best `ST1-ordn-long-pm-t05s1-FD` +0.69R (1), worst `GEN-261029-06-…-LATE-QQQltm0p3-t1s1-short` −7.78R (38; 25 entries 14:00–14:02); long −2.98R / short −7.31R.
- **Testing A**: $−10.98, 16, −3.15R (−0.197R); peak +1.54R 12:05; best `GEN-261205-19-…-MID-SPYltm0p25-t1s1-short` +1.80R (3), worst `NM-MF3-qqqdn-gapdn-FD` −2.59R (8); long −1.65R / short −1.51R.
- **Testing B**: $+24.35, 14, +1.16R (+0.083R); peak +1.93R 10:30; best `GEN-261221-13-…-AM-SPYdn-t1s1-short` +2.34R (2), worst `GEN-261220-01-…-AM-BRvwgt0p6-t1s1-long` −2.17R (2); long −2.16R / short +3.32R.
- **Testing C**: $+31.86, 28, +0.79R (+0.028R); peak +9.26R 12:40; best `GEN-261205-14-…-AM-BRvwgt0p6-t1s1-short` +6.07R (12; 9 targets), worst `GEN-261027-04-…-PM-SPYdn-t1s1-short` −6.99R (12, latched); long +1.71R / short −0.92R.
- **Testing D**: $−14.31, 54, −3.11R (−0.058R); never green (peak 0.00R); best `GEN-261020-09-…-MID-QQQltm0p3-holdtr-long` +2.90R (13), worst `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` −2.85R (10); long −0.18R / short −2.93R.
- **Testing E**: $+22.25, 20, +1.75R (+0.088R); peak +1.98R 15:55; best `GEN-261021-01-BearDiv-…-LAM-SPYltm0p25-t1s1-short` +1.34R (3), worst `GEN-261205-20-ORBfailUp-…-LAM-BRopgt0p5-holdtr-long` −0.62R (3); long +0.41R / short +1.34R.
- **Testing F**: $−102.93, 48, −14.33R (−0.298R); peak +8.18R 12:25; best `GEN-261205-18-…-AM-QQQltm0p3-t1s1-short` +1.26R (1), worst `RW7-gapdn-bounce-early-short-FD` −13.11R (35, latched; 6 targets, 11 stops, 18 flattens); long +0.33R / short −14.66R.
- **Gen**: $−83.01, 29, −9.64R (−0.332R); never green; best `GEN-261202-02-…-MID-BRoplt0p35-holdtr-long` +4.62R (5), worst `GEN-261125-09-NewLOD-…-MID-SPYdn-t1s1-short` −9.02R (15); long −0.48R / short −9.15R.
- **Graveyard**: $−48.75, 246, −7.34R (−0.030R); peak +16.89R 12:25; best `GEN-261027-06-ORBfailUp-…-MID-BRoplt0p35-holdtr-long` +28.56R (31), worst `GEN-261027-08-ORBfailDn-…-LUNCH-QQQltm0p6-hold-short` −19.22R (22); long +20.77R / short −28.11R.
- 9 non-Graveyard: 305 trades −44.06R; longs −5.96R (104) / shorts −38.10R (201). Testing A–H −34.42R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates: 0 lots.
- Pile-ups: Testing F RW7-FD 35 lots −13.11R (MFE +0.45 / MAE −0.66; 10 never reached +0.25R, −7.72R); Gen GEN-261125-09
  15 −9.02R (8 stops −8.68R); GY GEN-261027-08 22 −19.22R (11 never +0.25R), MF1-945 10 −7.89R.
- Contenders: Testing C GEN-261205-14 12 lots +6.07R (9 targets +7.08R, MFE +0.76 / MAE −0.30); Gen GEN-261202-02 5 +4.62R
  (all flattens, 2 reached +1R); GY GEN-261027-06 31 +28.56R (20 reached +1R; closed +1.34 vs MFE +1.52).
- Stacking (9 non-GY, same underlying + side, overlapping, other setup / account): 110 lots −17.35R (avg −0.158 vs all
  −0.144); worst OEF short 5 −3.77R, RDDT short 3 −3.24R, IWB short 4 −2.68R, IWV short 4 −2.65R (Testing H RW3 + RW5 on
  index ETFs, same bet stacked).
- Patterns: late_giveback_into_close_rally (Testing H), shorts_into_midday_turn_up (all), missed_early_sector_drive_before_0950
  (Move Hunt).

## 2–4 New idea tested (COVERAGE: a short that can win on SPY-up days): NNGF-1222 no-news gap-up fade
Why tonight: the owner's 12-22 goal (shorts fine, even 100%, if profitable on up days); the three upshort rounds today
shorted WEAKNESS (64 configs, none viable). This one shorts STRENGTH without a reason: mechanism = moves without news
reverse, moves with news drift (Chan 2003), using the new earnings calendar / news table. Pre-registered (NNGF_PREREG.md +
sha256, pushed in 4c900fae01 before scoring); nngf_bt.py → nngf_bt_out.txt, nngf_trades.csv. Rule: 09:50 bar only, gap >= +3%
and >= 2.5 pts above SPY's gap, at/below its open and below VWAP, no news and no earnings that session; t1s1; adv20 >= $95M
ETB common stocks. Engine: 2-year screen on the open lab frames (prod_r + 1.2 bp borrow, same-minute random short) for
2026-05-01..12-03 (the news table's span); locked block never loaded. **Configs 1**; lineage = opening-fade family
(`bdi-fade-opening-swing`, 864 configs) → day t bar 3.68. Not a guarded area (new setup's entry rule; no SPY direction read).
- **n 1,107 on 120 sessions, avg −0.184R, day t −1.61**; w/o best day −0.238, w/o top 2 −0.279; excess vs random −0.029
  (t −0.31); H1 (05–08) +0.011 / H2 (09–12) −0.440.
- **SPY-up days (09:50 → close > +0.3%): n 548 / 31 sessions, −0.453 (w/o best up day −0.613)**; flat +0.110 (w/o top 2
  −0.002); down −0.026.
- Descriptive: WITH-news mirror −0.107 (up days −0.325) — no-news gaps were worse, the opposite of the mechanism;
  news filter off −0.149; t05s1 −0.109. Look-ahead caveat: the news bucket runs to 16:00 that day (disclosed in the PREREG).
- Verdict: FAIL on every line (not "really bad" by the letter: t −1.61 and H1 +0.011). Backlog
  `bdi-1222-nngf-nonews-gapup-fade-short` parked (configs 1, parent `bdi-fade-opening-swing`); hypotheses.jsonl
  `bdi1222-NNGF` closed; no forward log.
- Finalists 1, configs 1. Up-day short line today in total: 64 (upshort r1–r3) + 1 = 65 configs, 0 viable.
- Lesson: on SPY-up days strength without a reason is bought, not faded — the up-day hole (random short −0.26R) hits
  strength shorts (−0.45R) as hard as the weakness shorts of rounds 1–3. Two directions of stock-specific shorting now
  fail on up days; what remains positive live on up days are rare, day-gated shorts with 1–6 up sessions each
  (upshort_1222 table), which only more live reps can judge.

## 5 Decision
None needed. No lead reached its bar (L24 still 3 of 8 sessions); the Testing H give-back's remedies are guarded (STOP2,
rule 26); NNGF failed. PAYX missing from the live blackout list is noted for the nightly / ops (the 12-22 file is marked
incomplete; the earnings-calendar proposals P1–P3 already cover the data source) — no new owner decision.

Today's win: Testing C GEN-261205-14 AM short +6.07R (9 of 12 targets) and Testing B +1.16R / Testing E +1.75R on a day
shorts lost −66R overall; the −2R per-setup stop saved R in Testing A–H (corrected what-if −4.0R; F −3.4R, nightly).
Caveat: GEN-261205-14's whole record is −1.90R on 25 trades, today is its best day.

Educational only — not financial advice.
