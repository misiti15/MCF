# BDI 2026-12-31 (Thursday, full session, last of the week and year; Fri 01-01 holiday, next session Mon 01-04)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R ×
setups backstop, per-setup −2R stop counts open R); burst brake 30 / 10 min; ROT-B8 / GY-MOVE-1228 / ACCEL-K12 from
12-28; GEN-EXTRA seat fills 12-29 / 12-30. Not redone (research/owner_inbox/2026-12-31.md): nightly loop, consultant,
forward logs, Setup Pulse 3 (FAIL), the week review (research/week_review_1231).
All R after costs (journal pnl_adj / $ risk), live run 1; the 10 data branches were fetched after the close (EOD
commits 20:59–21:00 UTC) and their journals copied: 471 lots; Testing A–H −161.82R (332 lots) — matches the nightly
loop. Group = top 10 of the membership_log entry with `after` 2026-12-30 (the 12-30 card; 8 shorts / 2 longs):
**6 of 10 traded, 47 lots (all short), −8.06R** (matches the loop and the consultant).
Day type (09:50 SPY tag): **flat-open / 09:50 down**; SPY gap −0.18%, open → close −0.71%, low −1.31% at 12:53, then
+0.6% off the low (QQQ low −1.71% 12:43, close −0.90%; IWM low −1.48%, close −0.79%). Scripts = copies of
research/bdi/1230 (date / inputs only) unless noted; d2f_bt.py is new. Scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; mh_append.py → mh_append_out.txt; moves.csv 3,150 → 3,200)
- **Capture ALL 3/50 = 6% (+3.12R); TRADABLE (live blackout out) 3/50 = 6% (+3.12R); tradable and no calendar
  earnings 3/50 = 6%** — vs 12-30 10% / 10% (+0.71R). Fewer catches, more R. Outside the Graveyard 2/50 (GBTC +1.01R
  and FBTC +0.96R short, both Gen `GEN-261125-08-…-LAM-BRvwlt0p3-holdtr-short`); IBIT short +1.15R in the Graveyard.
- Misses: no setup signalled 27, traded outside the move 12, wrong side only 8 (11 wrong-side lots −10.86R), caught 3.
- **What was known at the decision point:** 22 of 50 decided before 09:50; median move 0.89 ATR.
  - SHORT, cybersecurity / software slide: 12 of 25 (CVLT 1.11 ATR, HACK, DDOG, BUG, CHKP, OKTA, ZS, CIBR, CRWD, PANW,
    IGV, QLYS) — decision 10:00 (DDOG 11:15), low 11:10–11:29, 3–4.6%. These were yesterday's LONG list: on 12-30 their
    highs were +1.4..+2.0 ATR above the prior close and most closed in the lower half of that thrust; today they were
    +1.4..+1.6% above the open at 10:00 with SPY −0.2%, then fell. No live setup caught one (5 lots wrong side / outside
    the move, −5.9R).
  - SHORT, bitcoin ETFs after a +5% gap: BITX, GBTC, BITO, FBTC, IBIT — decision 09:40, low 11:07 (3 of the 3 catches).
  - SHORT, food distribution: PFGC 1.39 ATR (the day's largest), USFD — from 09:35–09:40.
  - LONG: no group; the afternoon bounce off SPY's 12:53 low gave only SLS, BWXT, CVNA, COMP, GTLB, IONS (0.58–0.72 ATR).
- Recurring precursor tested tonight: the cyber list as a state ("failed thrust yesterday, green retry this morning")
  → D2F-1231, §2–4: FAIL. Group moves at the open stay untested tonight (6 prior fails; the 09:35–09:45 harness is
  WK-10A in the weekend list — not duplicated).

## 0b Swing autopsy — candidates group (swings.py → swings_out.txt, timeline_p.csv; betas 5-min 11-03..12-30)
**47 lots (all short), close −8.06R; 1-min peak +21.31R at 12:50, trough −12.02R at 15:40; range 33.32R (leg
threshold 8.33R).** 5-min timeline: 10:49 −0.57R (13 shorts, SPY −0.71%) → 11:04 −1.25R (33 shorts) → 11:34 +8.51R →
12:19 +16.73R (SPY −1.13%) → 12:49 +20.45R (37 shorts, SPY −1.28%, net beta −36R per +1% SPY; **realized only
+0.30R**) → 13:34 +8.22R → 14:49 +5.65R → 15:19 −5.97R → 15:34 −10.13R → close −8.06R (SPY −0.73%).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 10:58 → 12:50 | +25.49 | +20.18 | +2.41 | +0.17 | +2.73 |
| **12:50 → 15:40 (the swing)** | **−33.32** | **−20.79** | −0.98 | −0.48 | **−11.07** |
| inside it: 12:50 → 12:59 | −10.55 | −7.68 | −1.91 | −0.33 | −0.63 |
| inside it: 13:16 → 15:59 | −27.66 | −17.67 | −1.07 | −0.24 | −8.68 |
| 15:40 → 15:59 | +3.96 | +0.84 | +0.91 | 0.00 | +2.21 |

- Parts sum exactly (assert in swings.py). Top 5 names in the swing (−8.84R; the other lots −24.48R): TGTX
  `GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short` −2.31R; FLEX
  `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` −1.80R; TGTX (GEN-261020-10) −1.74R; SHAK (GEN-261020-10)
  −1.52R; NFLX (GEN-261020-10) −1.47R. By setup: GEN-261020-10 −15.19R, GEN-261205-04 −13.56R, GEN-261205-08 −1.62R,
  GEN-261205-23 −1.56R.
- **Cause (one line):** an all-short book of 37–42 lots rode SPY down to its 12:53 low (+21R, almost all of it still
  open) and gave the whole ride back as SPY bounced 0.55 points — 62% of the swing is market beta (−20.8R), the rest is
  the names bouncing harder than the index (−11.1R); 23 stops −16.21R. What turned it: the index low at 12:50–12:53;
  nothing setup-specific (bad entries −0.48R).
- Swing type: **merged into `swing-short-book-index-ride`** (10th example, the largest give-back; note_1231). **No new
  lead**: every remedy is a guarded area and is cited, not re-tested — earlier exit / profit lock on short fades (STOP2,
  rule 26; the week review's 15:00-exit check would have cost about 156R in the 16 sessions before this week), a
  day-type or index-turn off switch (rule 26, PROT-28), entry caps (rule 26, PROT-23). The entry side ("shorts into the
  turn") was tested as L14 (11-17), L22 (12-02) and L24 (12-08), all FAIL, and is backlog
  `nightly-1030-late-short-extended-index`. Tonight's one pre-registered backtest went to the Move Hunt idea (§2–4).
- One-big-day check (rec.py → rec_out.txt; whole Live record, all accounts, identical signals once):
  - **GEN-261020-10-…-AM-BRvwlt0p3-hold-short** (A, −12.86R / 16): 286 lots / 14 sessions, +69.09R, avg +0.242, **w/o
    best day +0.081** (12-10 = 70%, `1 day`), w/o top 2 +0.022, day t +1.76, shrunk +0.124.
  - **GEN-261205-04-…-LAM-SPYltm0p5-holdtr-short** (E, +2.20R / 16): 179 / 6, +60.42R, avg +0.338, w/o best day +0.316
    (12-30 = 42%), w/o top 2 +0.156, day t +2.20, shrunk +0.138 — 6 active days: reps, not a verdict.
  - GEN-261028-06 MID short (D, +1.65R / 6): 42 / 10, +17.41R, w/o best day +0.175 (65%, `1 day`), w/o top 2 +0.059,
    day t +1.00, shrunk +0.013. GEN-261023-06 LAM short (E, +1.51R / 1): 41 / 16, w/o best day +0.341 (54%, `1 day`),
    w/o top 2 +0.100, day t +0.69, shrunk +0.071. GEN-261205-08 LUNCH short (A, −0.41R / 5): 35 / 5, w/o best day
    +0.043 (94%, `1 day`), w/o top 2 −0.130, day t +0.42. GEN-261205-23 PM short (E, −0.15R / 3): 36 / 7, w/o best
    day +0.088 (74%, `1 day`), w/o top 2 −0.018, day t +0.15.
  - Worst outside the card: RW7-gapdn-bounce-early-short-FD (F, −39.58R / 62): 1,568 / 55, −104.08R, w/o best day
    −0.095, day t −2.28. GEN-261026-07 PM short (A, −18.70R / 30): 462 / 17, +69.64R, **w/o best day −0.065** (11-20 =
    135%, `1 day`), day t +0.18. GEN-261022-05 PM short (B, −12.90R / 15): 340 / 16, +103.28R, **w/o best day −0.075**
    (11-20 = 117%, `1 day`), day t −0.15; its copy -WB2 (C, −12.84R / 15): 33 / 3, −19.99R (reps). GEN-261029-06 LATE
    short (G, −7.41R / 10): 467 / 22, w/o best day +0.014, day t +0.23.
  - Best outside the card: GEN-261202-02 MID long (Gen, +3.37R / 13): 130 / 9, +8.71R, w/o best day −0.145 (272%,
    `1 day`). GEN-261125-08 LAM short (Gen, +2.55R / 3): 22 / 6, +10.23R, w/o best day +0.249 (56%, `1 day`), w/o top 2
    +0.128, day t +1.21, shrunk −0.028.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L25 quiet-name short on a down tape — first counted session:** 88 gated minutes; A (GEN-261205-04) 16 lots +0.137
  vs other gated shorts 48 lots −0.228 → **A − others +0.365R**. Running 1 session, n 16 (bar ≥ 8 gated sessions,
  n ≥ 150, ≥ +0.10R, day t ≥ 2.0).
- L24 shorts at the index low: A n 10 +0.395 vs other 10:30–11:30 shorts n 45 −0.257 (+0.652, again the opposite sign
  to the lead) → running 5 sessions, n 118, −0.042R, day t −0.58 (was 4 / 108 / −0.106 / −1.58).
- L22: TURN day (QQQ morning low −0.96%) but no class-A short (other 11:00–12:59 shorts n 42 −0.198; rest of day n 246
  −0.505) → unchanged 3 / 134 / +0.142 / t 1.40 — still the best forward lead by t.
- L6 counter-index: counter n 128 −0.226 vs others n 343 −0.464 (+0.238 today: the counter lots were the better ones)
  → running 36 sessions, n 10,752, −0.233, t −1.96 (the tally is the counter lots' own avg R).
- L15 15:30 close of short losers ≤ −2%: +0.23R / 21 (10 better; Testing H −0.25R on 4) → pooled −31.69R / 538 lots,
  37% of sessions better (bar: pooled > 0 and ≥ 60%). L20: no losing sector at 15:00 (17 / 287 / +0.049 / t −0.51).
- L21 no stack lots (17 / 168 / −0.144 / t −0.95); L1 no class-A lots; L2 / L3 / L19 no trigger; WMTU log: weak
  morning, no turn by 13:30.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; day type flat-open / 09:50 down, SPY −0.71% open → close)
- **Testing H**: $−82.50, 58 trades, −17.87R (avg −0.308R); peak +1.20R 14:45; best `CWT05-flush-m05-v5-long` +0.53R (1), worst `RW3-gapdn-rsi5pop-flowsell-short-FD` −6.30R (13); long −1.37R / short −16.51R.
- **Testing G**: $−66.76, 17, −14.16R (−0.833R); peak +0.76R 11:10; best `ST7-rsi50dn-long-pm-t1s1-FD-WB1` −1.06R (1), worst `GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short` −7.41R (10); long −5.46R / short −8.70R.
- **Testing A**: $−210.53, 68, −39.52R (−0.581R); peak +5.33R 13:15; best `GEN-261228-02-RSI7le20-SMA20slopege0p29-LATE-QQQdn-hold-long` +0.25R (2), worst `GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short` −18.70R (30); long −1.92R / short −37.59R.
- **Testing B**: $−96.46, 21, −14.65R (−0.698R); peak +0.14R 10:45; best `SR-R10F-inplay-momentum-1100` −0.01R (1), worst `GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short` −12.90R (15); long −1.35R / short −13.30R.
- **Testing C**: $−152.39, 38, −22.29R (−0.587R); never green; best `GEN-261221-08-Flow3ge1-MACDhlem0p078-RSI14le28-LAM-SPYltm0p5-t1s1-short` +0.04R (6), worst `GEN-261022-05-…-PM-BRoplt0p35-holdtr-short-WB2` −12.84R (15); long −2.82R / short −19.47R.
- **Testing D**: $−69.29, 35, −9.31R (−0.266R); never green; best `GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPrevle0p34-MID-BRoplt0p35-hold-short` +1.65R (6), worst `GEN-261220-02-BBpctle0p092-SMA20slopege0p29-AM-BRvwlt0p3-hold-long` −4.28R (4); long −6.43R / short −2.87R.
- **Testing E**: $−31.32, 27, −4.36R (−0.161R); peak +8.07R 12:50; best `GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short` +2.20R (16), worst `GEN-261227-02-ORBfailUp-UpWickge0p44-FromOpenATRlem0p2-OPEN-BRoplt0p5-hold-long` −6.83R (6); long −7.92R / short +3.56R.
- **Testing F**: $−191.43, 68, −39.66R (−0.583R); peak +6.89R 12:45; best `BEG-ORB-orb15-inplay-stopOR` +1.85R (2), worst `RW7-gapdn-bounce-early-short-FD` −39.58R (62); long 0.00R / short −39.66R.
- **Gen**: $+15.16, 27, **+3.73R** (+0.138R); peak +4.52R 15:40; best `GEN-261202-02-BarRngATRge0p088-BarsSinceLODle8-SMA50dlem1p7-MID-BRoplt0p35-holdtr-long` +3.37R (13), worst `GEN-261204-01-UpWickge0p44-PDHdistlem0p11-ORLdistlem0p065-LAM-BRoplt0p35-hold-long` −2.96R (3); long +1.83R / short +1.90R.
- **Graveyard**: $−118.16, 112, −30.05R (−0.268R); peak +1.69R 10:55; best `GEN-261022-04-RSI2le0-Eff6ge0p83-SMA20dge0p59-OPEN-BRvwlt0p5-t1s1-short` +2.78R (3), worst `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` −8.73R (12); long −8.82R / short −21.24R.
- 9 non-Graveyard: 359 trades −158.08R; longs −25.44R (71) / shorts −132.63R (288).

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates: 47 lots −8.06R (avg −0.171); MFE avg +0.80 / MAE −0.56. Exits: 23 stops −16.21R, 22 flattens +5.98R, 2
  targets +2.17R. 12 lots reached +1R MFE and closed +0.45 on average (MFE +1.50): the give-back. 6 never reached
  +0.25R (−5.91R). GEN-261020-10: 16 lots, 10 stops −11.39R, only 1 reached +1R. GEN-261205-04: 8 of 16 reached +1R
  and closed +0.37 (MFE +1.58) — its trail kept the day green.
- Shorts by entry time (9 non-GY): before 12:30 76 lots −10.0R; **13:00–14:30 198 lots −116.0R** (avg −0.59): F RW7-FD
  43 −31.3R, A GEN-261026-07 30 −18.7R, B GEN-261022-05 13 −11.8R and its copy in C 13 −11.8R, H RW3-FD 13 −6.3R —
  fade shorts sold into the bounce off the low. Longs 10:00–11:00: 31 lots −26.2R (into the slide).
- Pile-ups: F RW7-FD 62 −39.58R (31 stops; 36 never reached +0.25R); A GEN-261026-07 30 −18.70R (20 never +0.25R).
- Same underlying + side stacked across setups / accounts (9 non-GY): 144 lots −80.21R (avg −0.557 vs all −0.440);
  DIS short 5 −5.86R, AXON short 5 −5.11R, TGTX short 4 −4.83R (two candidate setups).
- Patterns: short_book_index_giveback, late_short_into_index_turn, cross_account_stack, missed_day2_group_reversal.

## 2–4 Idea tested (CAPTURE: the cyber slide as a knowable state): D2F-1231 — day-2 short after a failed up-thrust
Pre-registered (D2F_PREREG.md + sha256, pushed af90657d2f / merge b1659c3296 before scoring); d2f_bt.py →
d2f_bt_out.txt, d2f_trades.csv.gz. Mechanism named first (trapped supply after a failed thrust; stock-day type, no
index condition — the owner's 12-22 goal of shorts that can work on SPY-up days). **Engine: 2-year screen**, open lab
frames 2024-10-23..2026-11-25 (locked block never read), lab t1s1 with production + time-of-day costs + 1.2 bp borrow
(qlag_bt.py functions; no new simulator). Universe adv20 ≥ $95M, common, easy-to-borrow. **Configs 3** (rule + 2
descriptive mirrors); lineage 67 with the up-day short family → full bar 2.90, **BAR90 2.61**. Not a guarded area
(new setup with a mechanism; nothing on a live setup).
- **D2F-S (yesterday's high ≥ 1.5 ATR above the prior close, ≥ half given back by the close; short the first
  09:50–10:30 bar that is green and below yesterday's high): n 1,302 / 335 sessions, avg −0.135R, win 48%, day t
  −3.99; w/o best day −0.145, w/o top 2 −0.151 (best-day share not defined, total ≤ 0); excess vs the same-minute
  random short −0.035 (t −1.13).** P1 −0.170 / P2 −0.086 / P3 −0.146.
- By SPY 09:50 → close (reporting): **up −0.302** (89 sessions; random short −0.289, excess −0.013), flat −0.094,
  down −0.024 (excess −0.138, t −2.33). News-proxy split: yesterday's gap ≥ +3% −0.099, below −0.162.
- Mirrors: **M1** held thrust −0.110 (n 3,843, t −2.28) → D2F-S − M1 = −0.025; **M2** no retry (red at the decision
  bar) −0.078 (n 1,359) → D2F-S − M2 = −0.057.
- **Verdict: FAIL as pre-registered, REALLY BAD** (avg ≤ −0.05 with t ≤ −2; every period < −0.03). UP-DAY tag NO.
  **Mechanism NONE**: the green retry is the worst of the three states — after a failed thrust, a morning push tends to
  keep going, so 12-31's cyber slide was the exception, not a pattern. Not admissible under the 11-19 testing rule.
- Backlog: `bdi-1231-d2f-failed-thrust-day2-short` (parked, configs 3, result in its notes).
- Finalists 1 (D2F-S) + 2 descriptive; configs 3; no holdout opened.

## 5 Decision
None. D2F failed its bar and is not a near-miss; no forward lead reached its bar. Arena suggestions: none.

**Weekly KPI (12-28..12-31, 4 sessions; BDI ran 12-30 and 12-31, research pause 12-28 → 12-30 midday):** ideas tested 2
(QLAG-1230, 4 configs; D2F-1231, 3 configs) / passed research 0 / passed live 0. Capture all = tradable: 12-28 4%,
12-29 2%, 12-30 10%, 12-31 6% (R captured +3.05 / +0.63 / +0.71 / +3.12).

Today's win: Gen finished green (+3.73R) and GEN-261205-04 stayed green (+2.20R) on the worst A–H day since ARENA; its
first counted forward session beat the other gated shorts by +0.37R per lot (L25); and a plausible-looking setup from
the day's biggest group move was shown to be clearly negative in 3 configs before it cost a seat. Caveat: one forward
session and 6 active days are reps, not evidence.
