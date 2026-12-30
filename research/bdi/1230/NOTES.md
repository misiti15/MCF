# BDI 2026-12-30 (Wednesday, full session; next session 12-31)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R ×
setups backstop, per-setup stop counts open R); burst brake 30 / 10 min; ROT-B8 / GY-MOVE-1228 / ACCEL-K12 from 12-28;
GEN-EXTRA-1228 / -1229 seat fills 12-29 / 12-30. BDI did not run 12-28 / 12-29 (owner research pause 12-28 → 12-30
midday): the Move Hunt rows and the forward tallies of those two sessions are back-filled below. Not redone
(research/owner_inbox/2026-12-30.md): nightly loop, consultant (BRAKE-PILE-1230), forward logs; Setup Pulse 3 is
scheduled for 12-31.
All R after costs (journal pnl_adj / $ risk), live run 1; the 10 data branches were fetched after the close (EOD
commits 21:00 UTC) and their journals copied: 471 lots — matches the nightly loop (longs −101.7R, shorts +35.8R).
Group = top 10 of the membership_log entry with `after` 2026-12-29 (the 12-29 card, in force today; 8 shorts / 2
longs): **6 of 10 traded, 18 lots, −1.84R** (matches the consultant).
Day type (09:50 SPY tag, mcf.report.c3score): **flat-open / 09:50 flat**; SPY gap +0.02%, open → close −0.93%, low
−1.29% at 14:41 (QQQ −1.09%, IWM −1.61%). Scripts = copies of research/bdi/1223 (date / inputs only) unless noted;
swings.py = the candidate-group version of 1221; mh.py / mh_append.py take an optional date (back-fill); fetch_bf.py,
fwd_l25.py, qlag_bt.py are new. Scratch inputs (journal copies, bars) removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; mh_append.py → mh_append_out.txt; moves.csv 3,000 → 3,150)
- **Capture ALL 5/50 = 10% (+0.71R); TRADABLE (live blackout out) 5/50 = 10% (+0.71R); tradable and no calendar
  earnings 5/50 = 10%** — vs the last run (12-24) 4% / 4% (+4.31R). Outside the Graveyard **4/50** (ESTC long Testing C,
  BB long Testing B, RBRK long Testing F, XBI short Testing F +1.38R). R captured is small: three catches were ≤ +0.1R.
- **Back-fill (same method, mh_out_28.txt / mh_out_29.txt, mh_top_28.csv / mh_top_29.csv):** 12-28 **2/50 = 4%
  (+3.05R)**, all = tradable, both outside the Graveyard (EXE, HPQ); 12-29 **1/50 = 2% (+0.63R)**, all = tradable, 0
  outside the Graveyard; 5 wrong-side lots −5.82R. 34 / 29 of 50 moves decided before 09:50; median 0.72 / 0.74 ATR.
- Misses today: no setup signalled 30, traded outside the move 8, wrong side only 7 (9 wrong-side lots −7.33R: S / DT
  shorts −4.40R against the cyber rally, NRG longs −3.42R, CLS −1.40R), caught 5.
- **What was known at the decision point:** 40 of 50 decided before 09:50; median move 0.91 ATR (larger than the
  holiday tape). Two group moves made the list:
  - LONG, cybersecurity / software opening drive: 13 of 25 (ESTC 1.48 ATR, S, DT, CVLT, NTNX, RBRK, GEN, DDOG, SAIL,
    TENB + the group ETFs BUG / HACK / CIBR) — gap +1..+3% and green at 09:35–09:40, peak 10:22–11:06, then faded with
    the index.
  - SHORT, biotech morning slide: 12 of 25 (SYRE 1.19 ATR, COGT, ORKA, BBIO, VRTX, CGON, LQDA, JAZZ, PTGX, RPRX + XBI /
    IBB) — flat-to-up at 09:35–09:50, low 10:58–11:16 (XBI −0.94 pts vs SPY at 15:00).
  - The afternoon gave only small long bounces (SNAP, NCLH, PLTR, LFST from 14:30) off SPY's 14:41 low.
- Recurring precursor: the group move at the open is the "sector moves" + "opening drive 09:35–09:45" category. Not
  re-tested tonight — it has been tested 6 times and failed each time (MH4 open group move, 16 configs; COMBO1 lag-of-
  scan; bdi1130 SECDIR; bdi1201 SECPERSIST; mh-1209 SX1 / SX4), and the entry would sit before the system's 09:50
  anchor (C3-MECH 2, the 09:35 decision-frame harness, is still the queued item). The precursor tested tonight is on the
  short side of a down tape: QLAG-1230 (§2–4), precision measured as excess over the same-minute random short.

## 0b Swing autopsy — candidates group (swings.py → swings_out.txt, timeline_p.csv; betas 5-min 11-03..12-29)
**18 lots (15 short / 3 long), close −1.84R; 1-min peak +2.99R at 11:15, trough −2.17R at 15:50; range 5.16R (leg
threshold 1.29R).** 5-min timeline (timeline_p.csv): 10:49 +0.95R (2 shorts open, SPY −0.37%) → 11:19 +1.81R (12
shorts / 1 long, SPY −0.55%, net beta −6.6R per +1% SPY) → 12:19 +1.85R → 13:49 −0.13R (SPY −0.96%) → 14:49 −1.32R →
15:34 +0.84R → 15:49 −1.41R (SPY −0.84%). Realized R went +0.85 → −3.76 while open R stayed +1.3..+3.5.

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:56 → 11:15 | +3.20 | +1.24 | +0.72 | −1.18 | +2.42 |
| **11:15 → 15:50 (the swing)** | **−5.16** | **+1.50** | +1.16 | −0.18 | **−7.63** |
| inside it: 11:55 → 12:10 | −2.56 | +0.23 | −0.24 | +0.13 | −2.68 |
| inside it: 14:49 → 15:10 | +2.87 | +0.14 | +1.70 | −0.02 | +1.05 |
| 15:43 → 15:59 | −2.93 | −0.15 | −0.21 | 0.00 | −2.57 |

- Parts sum exactly (assert in swings.py). At 11:15: 11 shorts / 1 long open, net beta −5.8R per +1% SPY.
- Top 5 names in the swing (−6.71R; the other lots +1.55R): MRNA `GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short`
  −2.19R; BJ `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` −1.21R; SMMT
  `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` −1.17R; PSX
  `GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPrevle0p34-MID-BRoplt0p35-hold-short` −1.14R; OMC
  `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` −1.01R. By setup: GEN-261020-10 −2.53R, GEN-261023-06
  −2.19R, GEN-261028-06 −1.14R.
- **Cause (one line):** a short book that did not carry the tape — 15 shorts in names with little index beta (fades of
  relative strength: MRNA, BJ, PSX, OMC, IHG), so SPY's further 0.6% fall paid only +1.5R while the names themselves
  cost −7.6R; six full stops −6.88R, three of them (BJ, OMC, PSX) in the last 15 minutes on the bounce off the 14:41 low.
  What turned it: nothing — the first leg (+3.2R by 11:15) was the entry burst riding SPY's first slide; after that the
  stops came one by one (IHG 11:41, SMMT 12:05, MRNA 14:00, then 15:47–15:50).
- Swing type: merged into `swing-short-book-index-ride` as its counter-case (a short book rides the index only when
  its names carry beta; note_1230). patterns.csv `short_book_no_beta_downday`.
- **Lead: 1 new, swing1230-L25 = QLAG-1230** (pre-registered with exact thresholds in swings/hypotheses.jsonl and
  QLAG_PREREG.md, pushed 520616f931 before scoring): on a down tape, do shorts in quiet names (the selection of the
  day's best setup, GEN-261205-04) beat a random short on the same gated bars? The one pre-registered 2-year backtest is
  §2–4: **FAIL**. Forward tally added (fwd_l25.py).
- One-big-day check (rec.py → rec_out.txt; whole Live record, all accounts, identical signals once):
  - **GEN-261020-10-…-AM-BRvwlt0p3-hold-short** (A, −0.90R / 10 today): 270 lots / 13 sessions, +81.95R, avg +0.304,
    **w/o best day +0.141** (12-10 = 59%, `1 day`), w/o top 2 +0.080, day t +2.22, shrunk +0.159.
  - **GEN-261023-06-…-LAM-SPYltm0p25-t1s05-short** (E, −1.07R / 1): 40 / 15, +27.07R, w/o best day +0.310 (11-18 = 57%,
    `1 day`), w/o top 2 +0.033, day t +0.53, shrunk +0.064.
  - **GEN-261028-06-…-MID-BRoplt0p35-hold-short** (D, −1.14R / 1): 36 / 9, +15.76R, w/o best day +0.155 (11-05 = 72%,
    `1 day`), w/o top 2 −0.010, day t +0.89, shrunk +0.004.
  - GEN-261020-09-…-MID-QQQltm0p3-holdtr-long (D, +0.74R / 3): 381 / 22, +80.04R, w/o best day +0.024 (11-13 = 91%,
    `1 day`), w/o top 2 −0.069, day t +0.54, shrunk +0.122.
  - NM-RWN3-ns3-spyup-early-short (B, +0.85R / 1): 31 / 13, +8.11R, w/o best day +0.082 (11-06 = 75%, `1 day`), w/o top
    2 −0.041, day t +0.53, shrunk −0.038. GEN-261205-23 (E, −0.33R / 2): 33 / 6, +7.86R, w/o best day +0.109 (72%,
    `1 day`), w/o top 2 −0.012, day t +0.18.
  - **GEN-261205-04-…-LAM-SPYltm0p5-holdtr-short** (E, +25.07R / 67): 163 / 5, +58.22R, avg +0.357, w/o best day
    +0.345 (today = 43%), w/o top 2 +0.161, day t +2.11, shrunk +0.138 — 5 active days: reps, not a verdict.
  - GEN-261205-08 LUNCH short (A, +8.76R / 21): 30 / 4, +9.77R, w/o best day +0.111 (today = 90%, `1 day`), w/o top 2
    −0.165, day t +0.46. GEN-261125-08 LAM short (Gen, +5.76R / 4): 19 / 5, w/o best day +0.128 (today = 75%, `1 day`).
  - GEN-261220-02 AM long (D, −10.02R / 10): first session. GEN-261227-01 OPEN long (A, −9.40R / 14): 19 / 2, −14.91R —
    both too few reps for a verdict. GEN-261022-05 PM short (B, −5.45R / 14): 325 / 15, +116.18R, **w/o best day −0.022**
    (11-20 = 104%, `1 day`), w/o top 2 −0.069, day t +0.25. CWT14-failbrk-orl-p10-long-WB5 (D, −5.46R / 8): 529 / 27,
    −1.67R, w/o best day −0.021, day t −1.50. GY GEN-261020-08 OPEN long (−36.71R / 28): 109 / 20, −80.99R, day t −3.25.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py; 12-28 / 12-29 rows back-filled, *_out_28 / _29.txt)
- **L25 (new) quiet-name short on a down tape:** 12-30 is the source day (in-sample, not counted): 51 gated minutes;
  parent 67 lots +0.374 vs other gated shorts 23 lots +0.391 — no separation on day 0. Running 0 sessions (bar ≥ 8
  gated sessions, n ≥ 150, A − others ≥ +0.10R, day t ≥ 2.0).
- **L24 shorts at the index low:** 12-28 / 12-29 no A-state minute; **12-30 the opposite sign: A n 70 +0.444 vs other
  10:30–11:30 shorts n 19 +0.319 (A − others +0.124; 52 of the A lots are GEN-261205-04).** Running **4 sessions, n
  108, −0.106R, day t −1.58** (was 3 / 38 / −0.530 / −2.29; bar ≥ 8 sessions, n ≥ 150, ≤ −0.10R, t ≤ −2.0).
- L6 counter-index: 12-28 counter n 24 (−0.309 vs others), 12-29 n 6 (+0.115), **12-30 n 116 −0.352 vs others n 355
  −0.071 (−0.281; the long bursts into the slide)** → running 35 sessions, n 10,624, −0.233, t −1.85.
- L20 losing-sector short cover at 15:00: 12-28 −0.66R / 5 (XBI), 12-29 +0.67R / 4 (GDX), **12-30 +17.83R / 45 (84%
  better; SMH −1.31, XBI −0.94 pts vs SPY; the shorts gave it back into the close)** → running 17 sessions, n 287,
  +0.049R per lot (+14.19R), day t −0.51 (bar 20 sessions, t ≥ 1.5).
- L15 15:30 close of short losers ≤ −2%: 12-28 −1.38R / 7, 12-29 −0.99R / 19, **12-30 +10.59R / 48 (39 better; Testing
  H −0.13R on 1)**; forward.csv pooled 17 sessions, 517 lots, −31.92R, 35% of sessions better (bar: pooled > 0 and
  ≥ 60% of sessions).
- L21 stack lots: 12-28 6 lots +0.048 vs others +0.001 (44th pct of null); 12-29 / 12-30 none → 17 / 168 / −0.144 / t −0.95.
- L22: 12-30 was a TURN day (QQQ morning low −0.63%) but no class-A short (other 11:00–12:59 shorts n 112 +0.332) →
  running 3 / 134 / +0.142 / t 1.40. L3: not qualifying on all three days → 9 / 641 / −0.069 / t 0.43.
- L1 no class-A lots (5 / 91 / −0.420 / t −0.92); L2 / L19 no trigger; WMTU log (closed FAIL): not a weak morning.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; one day type today: flat-open / 09:50 flat, SPY −0.93% open → close)
- **Testing H**: $−6.73, 14 trades, −0.07R (avg −0.005R); peak +3.74R 15:10 vs close −0.07R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` +0.72R (1), worst `GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short` −0.55R (4); long −0.01R / short −0.06R.
- **Testing G**: $−15.18, 5, −2.18R (−0.435R); never green; best `GEN-261029-06-…-LATE-QQQltm0p3-t1s1-short` −0.38R (3), worst `ST7-rsi50dn-long-pm-t1s1-FD-WB1` −1.16R (1); long −1.16R / short −1.01R.
- **Testing A**: $−92.07, 114, −4.60R (−0.040R); peak +32.00R 15:10 vs close −4.60R; best `GEN-261205-08-RSI5ge96-DayRngVsPrevge1p9-LUNCH-BRoplt0p35-hold-short` +8.76R (21), worst `GEN-261227-01-MACDhge0p078-Slope6lem0p018-OPEN-BRvwlt0p4-hold-long` −9.40R (14); long −10.85R / short +6.25R.
- **Testing B**: $−47.08, 19, −4.60R (−0.242R); peak +1.71R 14:40; best `NM-RWN3-ns3-spyup-early-short` +0.85R (1), worst `GEN-261022-05-…-PM-BRoplt0p35-holdtr-short` −5.45R (14); long 0.00R / short −4.60R.
- **Testing C**: $−43.40, 28, −4.10R (−0.146R); peak +6.31R 14:40; best `NM-RWR3-ns3-qqqup-early-short` +1.12R (1), worst `GEN-261022-05-…-PM-BRoplt0p35-holdtr-short-WB2` −4.25R (13); long −0.29R / short −3.81R.
- **Testing D**: $−127.49, 23, −15.16R (−0.659R); never green (peak +0.02R 10:10); best `GEN-261020-09-…-MID-QQQltm0p3-holdtr-long` +0.74R (3), worst `GEN-261220-02-BBpctle0p092-SMA20slopege0p29-AM-BRvwlt0p3-hold-long` −10.02R (10, first session); long −14.73R / short −0.42R.
- **Testing E**: $+108.95, 79, **+26.31R** (+0.333R); peak +49.69R 15:10 vs close +26.31R; best `GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short` +25.07R (67), worst `GEN-261023-06-…-LAM-SPYltm0p25-t1s05-short` −1.07R (1); long −0.69R / short +26.99R.
- **Testing F**: $+41.28, 27, **+3.99R** (+0.148R); peak +10.06R 15:10; best `BEG-ORB-orb15-inplay-stopOR` +1.71R (2), worst `RW7-gapdn-bounce-early-short-FD` −0.70R (21); long +1.71R / short +2.28R.
- **Gen**: $+0.54, 18, +1.08R (+0.060R); peak +8.03R 15:10; best `GEN-261125-08-MACDhlem0p12-BarRngATRge0p18-ADX7ge57-LAM-BRvwlt0p3-holdtr-short` +5.76R (4), worst `GEN-261202-02-…-MID-BRoplt0p35-holdtr-long` −2.82R (5); long −3.88R / short +4.96R.
- **Graveyard**: $−223.50, 144, −66.63R (−0.463R); never green; best `GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long` +3.91R (10), worst `GEN-261020-08-FlowShiftlem0p41-Compress6le0p077-OPEN-QQQup-t05s05-long` −36.71R (28); long −71.83R / short +5.20R.
- 9 non-Graveyard: 327 trades +0.68R; longs −29.91R (63) / shorts +30.59R (264). Every short book peaked at 15:10 and
  gave back into the close (A −36.6R, E −23.4R, F −6.1R, Gen −7.0R from the peak) as SPY bounced 0.36% off its low.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates: 18 lots −1.84R (avg −0.102); MFE avg +0.73 / MAE −0.59. Exits: 11 flattens +4.18R, 6 stops −6.88R, 1
  target +0.85R. 6 lots reached +1R MFE and closed +0.41 on average (MFE +1.39): give-back in MRNA (MFE +1.30R → stop
  −1.07R), PSX in Testing A (+1.25R → −0.05R), ISRG (+2.11R → +1.06R). 5 lots never reached +0.25R (−4.81R). Loss type:
  full stops on shorts entered 10:51–11:16 in names that held up; nothing about entry price (bad entries −0.18R).
- Same-symbol stacking: PSX short twice inside the group (A GEN-261020-10 10:51, D GEN-261028-06 11:16: −0.05R and
  −1.14R). 9 non-Graveyard accounts, same underlying + side, overlapping, other setup / account: 117 lots −7.07R (avg
  −0.060 vs all +0.002); worst SPCX short 4 −4.28R, DAL short 3 −3.30R, DXCM short 3 −3.03R, AXTI short 4 −2.61R.
- Pile-ups: GY GEN-261020-08 OPEN long 28 −36.71R (24 stops; 22 never reached +0.25R); GY GEN-261027-06 MID 19 −17.51R;
  GY GEN-261022-01 AM long 19 −15.37R; D GEN-261220-02 AM long 10 −10.02R (9 stops). Longs entered 10:00–11:00 in the 9
  non-Graveyard accounts: 39 lots −24.9R.
- Contenders: E GEN-261205-04 67 +25.07R (57 flattens +28.85R, 10 stops −3.78R; 31 reached +1R, closed +0.90 vs MFE
  +1.36); A GEN-261205-08 21 +8.76R (20 flattens); Gen GEN-261125-08 4 +5.76R (trailed stops +4.26R).
- Shorts by entry time (9 non-GY): 11:00–11:30 71 lots +30.3R, 11:30–12:00 29 +7.3R; from 12:30 on 137 lots −18.7R —
  the down move paid the shorts taken before noon, not the afternoon ones.
- Patterns: short_book_no_beta_downday (candidates), cross_account_stack (PSX), counter_tape_burst (long bursts),
  missed_sector_open_drive (Move Hunt).

## 2–4 Idea tested (COVERAGE: a short that is positive on the down days where the card loses): QLAG-1230
Why tonight: the card lost on a down day while GEN-261205-04 (quiet names, SPY below −0.5% in late morning) made
+25R and joins the card for 12-31 on 5 active days. Queue order checked (research/queue.jsonl): the open items ahead
are shadows / sizing / compass / rotation and C3-MECH 1–5; C3-MECH 1 (SPY gap-up sessions) does not apply to a
flat-open day, C3-MECH 2 is a harness spec, C3-MECH 3 (easy-to-borrow universe) is applied inside this test. Not a
rule-26 guarded area: the test is the mechanism check of a GEN setup (no gate / filter / cap on a live setup, no
day-type switch of the lineup, no tune). Prior results cited in the pre-registration: L24 (shorts of weak names at the
index low: A −0.067 vs B −0.068), ix-oe (index continuation, index level only).
Pre-registered (QLAG_PREREG.md + sha256, pushed 520616f931 / merge 44f5036d22 before scoring); qlag_bt.py →
qlag_bt_out.txt, qlag_trades.csv.gz. **Engine: 2-year screen**, open lab frames 2024-10 + 2025-03..2026-12-03 (locked
block never read), lab t1s1 with production + time-of-day costs + 1.2 bp borrow (pmdrift_bt.py functions; the parent's
live exit is holdtr — a stated limit). Universe: adv20 ≥ $150M, common, easy-to-borrow. **Configs 4** (rule + 3
descriptive); lineage 3,004 with the parent's generator run → full bar 4.00, **BAR90 3.60**. rvol_day cross-checked
against the live definition (max difference 0.0000 in every month).
- **QLAG-S (first 10:30–12:00 bar with SPY < −0.5% from its open and rvol_day ≤ 0.47, short): n 10,964 / 108 sessions,
  avg −0.002R, win 52%, day t −0.03; w/o best day −0.023, w/o top 2 −0.038 (best day 2025-04-10; share not defined,
  total ≤ 0); excess vs the same-minute random short +0.018 (t 1.66).** P1 +0.051 (w/o best day −0.002) / P2 −0.096 /
  P3 +0.032 (w/o best day −0.019).
- By SPY from the decision bar to the close (hindsight): **down +0.297** (33 sessions, t 4.30), flat +0.021 (54), **up
  −0.465** (37 sessions, t −8.46). After the gate SPY kept falling on only **50%** of the 108 sessions (mean −0.10%): the
  gate does not predict the rest of the day.
- Mirrors: **M1** busy names (rvol_day ≥ 1.0) −0.070 (t −1.38) → QLAG-S − M1 = **+0.069R**; **G0** gate only (every
  name) −0.074 (t −1.85); **M2** the parent's exact layers in t1s1: n 3,367 / 103 sessions, **+0.077, day t 1.20, w/o
  best day +0.036, w/o top 2 +0.004** (best day 55%, `1 day`), excess +0.034 (t 1.84) — in line with the generator's
  own quick screen (+0.12, t 1.2).
- **Verdict: FAIL as pre-registered** (avg ≤ 0, day t −0.03 vs 3.60; not DEBATABLE; not "really bad"). **Mechanism
  UNCLEAR**: quiet names are a little better than random and clearly better than busy names (+0.02 / +0.07R per
  trade), but that is far too small next to the ±0.3–0.5R swing from where SPY goes after the gate — which is a coin
  flip. Shorting everything on the gate loses (−0.074).
- What it means for the live setup (FYI, no change proposed): GEN-261205-04's +0.357R over 5 active days is mostly
  "4 of its 5 days kept falling after the gate"; on two years that happens half the time, and its layers in t1s1 are
  worth about +0.08R per trade with no day-t support (1.20). Read it as reps, not as an edge yet — exactly the
  consultant's stance (its one red day so far: 12-07, −8.06R / 26 on its debut).
- Backlog: new `bdi-1230-qlag-quiet-name-downtape-short` (parked, configs 4, result in its notes; forward only via L25).
- Finalists 1 (QLAG-S) + 3 descriptive; configs 4; no holdout opened.

## 5 Decision
None. QLAG failed its bar; no forward lead reached its bar. Arena suggestions: none (QLAG is not a near-miss; its
parent already runs in Testing E and needs reps, not changes).

Today's win: Testing E +26.31R and Testing F +3.99R finished green on a day longs lost −101.7R across the book, the
Move Hunt caught 5 of 50 (4 outside the Graveyard, up from 4% / 2% on 12-28 / 12-29), and one question about
tomorrow's new card member got a two-year answer (selection worth ≈ +0.02–0.07R; the rest is the tape). Caveat:
GEN-261205-04 has 5 active days.
