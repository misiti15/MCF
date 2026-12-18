# BDI 2026-12-18 (Friday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it);
burst brake 30 / 10 min; from 12-15: GENMOVE-1214, ROT-B6, OPS-POLL-A1214, GEN-BATCH-10; from 12-17: ST1-REVIVE,
WBDEPLOY-1216, MARKS-DROP3, BAR-LEVELS 30/15 (report only). **Nothing new effective 12-18.** Tonight's Friday review
(FOOTRACE-EXIT 8, RETIRE-R3 6; PR #327) takes effect from 12-21 — next week's account totals are not like for like.
Ops note (nightly): trade run dispatched 09:49:50, first polls 09:53–09:54 — the 09:50 bar was missed again (2nd day).
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals as of the EOD reports (838 lots, 510 long
+59.40R / 328 short −145.65R — matches the nightly loop). Group = top 10 of the docs/live/primary_candidates.json
membership_log entry with `after` 2026-12-17 (list in force on 12-18; card generated 12-17 20:05 ET; 9 shorts + 1 long).
Day type (09:50 SPY tag, mcf.report.c3score): **gap-down / 09:50 up**. SIP 1-min: SPY gap −0.30%, low −0.21% from open
at 09:33, +0.19% at 10:00, high +1.57% 12:26, close +1.43% from open (09:50 → close +1.21%, the 3rd SPY-up-from-09:50
session in a row after 12-16 / 12-17). QQQ +1.86% open→close, IWM +0.93%. Scripts = copies of research/bdi/1217 (date /
inputs only) unless noted; rs950_bt.py is new. Scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 5/50 = 10% (+1.09R); TRADABLE 5/48 = 10% (+1.09R); earnings blackout 0/2 (KMX, PG)** vs 12-17 8% / 9%
  (+5.45R). The earnings file for 12-18 is marked incomplete (DRI, +6.6% gap, was not on it).
  Catches: DRI long 09:50→11:10 (Testing H `ULT-05-withgap-cont-long` +1.40R), KOD short (Testing F GEN-261022-07 +1.22R),
  CHRW short (Testing F GEN-261022-07 +0.74R), PODD short (Testing F GEN-261026-03 −1.20R — right direction, stopped before
  the move), WDC short (Graveyard GEN-261023-03 −1.07R).
- Misses: no setup signalled 18, wrong side only 18 (21 lots −23.50R in all), traded outside the move 7, blackout 2.
- **What was known at the decision point:** 22 of the 25 top long moves were decided by 09:50 and 20 of them peaked
  10:25–11:10 — the opening drive off a gap-down open (C3-MECH category; entries still ≥ 09:50, and today the first poll was
  09:53). 11 of the 25 longs were still BELOW their open at the decision (DIS, AAPL, HAS, DRI, USFD, MMM, ICE …): the
  day's long moves were weak-open names reversing with the index, not leaders. Short side: 8 of the 25 "short moves"
  were inverse / hedge ETFs (SH, SDS, SPXS, AAPD, AMZD, DOG, SPDN, SKYD) falling as the index rose — met only by
  wrong-side inverse longs (wrong-side short-move lots 16, −17.88R). Real stock shorts: PRAX, BB (after +17.9%), NVO.
- No new precursor tested from the Move Hunt (the opening-drive harness `mech-0935-harness` is infrastructure, queued).

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**Tiny again: 2 lots, 2 of 10 members traded; close −1.75R ($−10).** 8 members are index-down-gated shorts (SPYltm /
QQQltm / BRvwlt / BRoplt) that did not fire on an up-from-09:50 day — working as designed. NM-RWR4-ns2-up3-qqqup-slopedn-short
(Testing E) COIN short 10:45 → flattened 15:55 (MFE +0.55R, closed −0.55R); GEN-261026-03 (Testing F, LUNCH new-low
short) PODD 13:52 → stop 14:28 (−1.20R, never +0.25R). Peak +0.50R 12:28, trough −1.75R 15:55; range 2.25R (threshold 0.56R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 11:00 | −0.43 | −0.31 | 0.00 | +0.10 | −0.22 |
| 11:00 → 12:28 | +0.93 | −0.56 | 0.00 | 0.00 | +1.49 |
| **12:28 → 15:55 (the swing)** | **−2.25** | +0.20 | +0.13 | +0.10 | **−2.68** |

- Net beta −1.2R per +1% SPY (two lots). SPY flat 12:28 → close (+1.53% → +1.43%), so the market part of the swing is
  small; COIN gave back +0.93R → −0.55R on its own, PODD's lunch new-low short reversed straight into its stop.
- **Cause (one line):** stock-specific — two lone shorts on the 3rd SPY-up session in a row, both names bounced with no
  index help (−2.68R of the −2.25R swing); the rest of the short-gated book correctly sat out.
- What turned it: COIN's midday high (12:28) — no index event.
- Swing type merged into `swing-short-book-index-ride` (7th example, tiny). **Leads: 0 new** — a rule here would be a
  per-setup filter from a 2-lot sample or a day-type switch (rule 26 / STOP2).
- One-big-day check (rec.py → rec_out.txt; whole Live record, identical signals once):
  - **GEN-261026-03** (F): 57 tr / 14 sessions, +21.41R, avg +0.376, w/o best day +0.158 (12-11 = 64%, `1 day`), w/o top 2
    +0.038, day t +0.25, shrunk +0.031.
  - **NM-RWR4-ns2-up3-qqqup-slopedn-short** (E): 45 tr / 12 sessions, +9.08R, avg +0.202, w/o best day +0.187 (11-12 = 57%,
    `1 day`), w/o top 2 +0.026, day t +1.59, shrunk −0.030.
  - GEN-261205-17 LAM long (E, +20.07R today): 42 tr / 5 sessions, −1.36R, w/o best day −0.650 (today), day t −0.05.
  - GEN-261125-05 LAM long (Gen, +15.37R): 199 tr / 5 sessions, +22.90R, w/o best day −0.089 (12-03 = 142%).
  - GEN-261029-01-…-WB1 (B, +7.15R): 149 tr / 5 sessions, −19.63R, w/o best day −0.357.
  - CWT14-failbrk-orl-p10-long-WB5 (D, +6.88R): 418 tr / 20 sessions, −1.68R, avg −0.004, w/o best day −0.029, day t −1.46.
  - RW3-gapdn-rsi5pop-flowsell-short-FD (H, −6.44R): 357 tr / 48 sessions, +29.39R, avg +0.082, w/o best day +0.015 (10-22 = 83%).
  - MF3-open-flowsell-rsi5hi (C, −8.22R; retired tonight by RETIRE-R3): 176 tr / 34 sessions, avg −0.058, w/o best day −0.095.
  - GEN-261205-07 OPEN long (C): 42 tr / 2 sessions, +15.46R (12-17 = 125%); −3.90R today; no verdict.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L24 shorts at the index low:** no A-state minute (SPY's low since 09:50 +0.08% from open at 10:07); other 10:30–11:30
  shorts n 83 −0.380 (GY n 65 −0.488). Running unchanged **3 sessions, n 38, −0.530R, day t −2.29** (bar ≥ 8 sessions,
  n ≥ 150, ≤ −0.10R, t ≤ −2.0) — still the best-signed lead.
- L22 (QQQ morning-low reclaim): no turn (QQQ low +0.13%); running 3 sessions, n 134, +0.142, t 1.40.
- L3 qualifying (SPY +0.16%, IWM +0.57% at 10:00; cut 10:35): after − before +0.587 (n 50; before n 6 −1.162, after n 44
  −0.576) → running 8 sessions, n 629, −0.070, t 0.43.
- L6 counter-index: counter shorts n 298, −0.456 vs others (+0.059) — the predicted sign → running 28 sessions, n 10,275,
  −0.234, t −1.46.
- L15 15:30 close of short losers ≤ −2%: −0.40R on 2 lots (0 better; Testing H 0 lots).
- L20 (no losing sector): delta −2.23R on 5 lots (Graveyard only; 0% better) → running 11 sessions, n 206, −0.030, t −1.28.
- L21 stack lots: 15 lots −0.107 vs others −0.016 (20th pct of null) → running 12 sessions, n 147, −0.127, t −0.08.
- L19 / L2 no trigger; L1 no NS5 longs; WMTU not a weak morning (QQQ +0.48% at 09:50).

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; gap-down / 09:50 up day)
- **Testing H**: $−62.60, 39 trades, −12.32R (avg −0.316R); peak +1.75R 10:40; best `GEN-261021-10-MACDhge0p079-VWAPbarslem7-OPEN-QQQup-t1s05-long` +1.48R (1), worst `RW3-gapdn-rsi5pop-flowsell-short-FD` −6.44R (8); long +2.62R / short −14.93R (RW3 / L3-fromopen / RW5 gap-down shorts all latched).
- **Testing G**: $−3.57, 14, −2.95R (−0.211R); peak +0.95R 15:20; best `ST1-ordn-long-pm-t05s1-FD` +0.34R (2), worst `GEN-261023-07-…-LUNCH-BRvwgt0p7-hold-long` −2.40R (6); long −1.78R / short −1.17R.
- **Testing A**: $−6.09, 32, −5.38R (−0.168R); peak +0.49R 11:00; best `GEN-261028-01-…-LATE-SPYgt0p5-holdtr-long` +2.70R (7), worst `RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230` −6.45R (8; to the Graveyard tonight); long +0.18R / short −5.56R.
- **Testing B**: $−53.78, 83, −3.84R (−0.046R); peak +0.58R 10:05; best `GEN-261029-01-…-LAM-QQQgt0p3-hold-long-WB1` +7.15R (31; record −19.63R), worst `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` −3.94R (9); long +5.62R / short −9.46R.
- **Testing C**: $−166.42, 57, −23.44R (−0.411R); peak +0.18R 10:05; best `ULT-22-wb4-wide-etf-long` +0.62R (2), worst `MF3-open-flowsell-rsi5hi` −8.22R (7; retired tonight); long −3.99R / short −19.45R.
- **Testing D**: $+73.07, 56, +5.05R (+0.090R); peak +8.56R 14:05; best `CWT14-failbrk-orl-p10-long-WB5` +6.88R (28), worst `GEN-261027-10-…-LUNCH-BRopgt0p65-holdtr-long` −2.39R (21); long +2.84R / short +2.21R.
- **Testing E**: $+421.21, 28, +34.43R (+1.230R); peak +35.72R 15:55; best `GEN-261205-17-Ret5mge0p21-FromPCATRlem0p96-LAM-SPYgt0p25-hold-long` +20.07R (9), worst `GEN-261027-03-…-hold-long-WB1` −1.78R (5); long +34.98R / short −0.55R.
- **Testing F**: $−132.08, 39, −13.83R (−0.355R); peak +0.00R 09:35 (never green); best `NS4-pm-vwap-reclaim-oversold-short-FD` +1.79R (3), worst `GEN-261205-06-…-MID-BRopgt0p5-t05s1-long` −5.34R (8); long −5.34R / short −8.49R.
- **Gen**: $+241.73, 121, +13.17R (+0.109R); peak +26.76R 14:00; best `GEN-261125-05-…-LAM-SPYgt0p5-holdtr-long` +15.37R (26), worst `GEN-261202-03-…-LUNCH-SPYgt0p25-hold-long` −6.97R (38); long +13.17R / short 0.
- **Graveyard**: $−298.14, 369, −77.15R (−0.209R); peak +0.00R 09:35; best `GEN-261020-07-…-AM-BRvwgt0p7-hold-long` +25.87R (30), worst `L3-gap-slope-fromopen-FD-WB4` −18.50R (41; retired tonight); long +11.10R / short −88.25R.
- 9 non-Graveyard: 469 trades −9.10R; longs +48.30R (308) / shorts −57.40R (161). Testing A–H −22.27R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 2 lots −1.75R; MFE avg +0.38 / MAE −0.72; 1 stop, 1 flatten.
- Contenders: Testing E GEN-261205-17 9 lots +20.07R (8 reached +1R, closed +2.64 vs MFE +2.83 — kept almost all);
  Gen GEN-261125-05 26 lots +15.37R (15 reached +1R; 19 flattens +12.76R).
- Pile-ups: Graveyard L3-gap-slope-fromopen-FD-WB4 41 lots −18.50R, MF1-945-flowsell-vwapup 11 lots −15.82R (11 stops);
  all-account shorts entered 10:00–11:59 283 lots −137.27R; longs 10:00-hour +81.63R (141) but 12:00-hour −23.58R (75).
- Inverse / vol ETF longs: 51 lots −24.64R (9 non-GY 25 lots −7.77R), 20 setups — 3rd up day running; evidence for the
  open INV-CLOSE card (INV-1214 forward tally FAIL). No new BDI lead.
- Stacking (9 non-GY, same underlying + side, overlapping): 215 lots +38.15R (avg +0.177 vs all −0.019) — stacking paid
  today (long stacks on the up day); worst IFF short 5 −5.52R, MSTR short 6 −4.48R, APD short 4 −4.42R.
- Patterns: shorts_on_gapdown_turnup_day (group), morning_shorts_into_gapdown_turnup (all), inverse_etf_longs_on_trend_up_day (all).

## 2–4 New idea tested (COVERAGE): RS950-1218 relative-strength long anchored after 09:50 — FAIL
Source: research/queue.jsonl `park1-t4-rel-strength-0950` (PK1; owner "PK1 yes" 11-15: re-test the t4 RS long anchored
after 09:50) — the first pending one-job research row in queue order (the rows above it are standing / infrastructure:
LEASH-SHADOW, RISK1, COMPASS-*, ROTA1, mech-* harness / universe / lane / tag). COVERAGE: a long that fires only while SPY
holds above its 09:50 level is aimed at the up-from-09:50 sessions where the short-heavy candidate book loses (−83.3R vs
+52.3R over the last 20 sessions, consultant 12-18). Pre-registered (RS950_PREREG.md + sha256, pushed in e3406e5901 before
scoring); rs950_bt.py → rs950_bt_out.txt. Rule: RS = stock move since 09:50 in daily ATRs minus SPY's move since 09:50 in
its ATRs ≥ +0.50, last-30-min RS > 0, above VWAP, SPY above its 09:50 level, adv20 ≥ $95M; first bar 10:30–11:25 per
symbol-day, ≤ 10 per session; t1s1. Engine: 2-year screen (Setup Generator panel rows built month by month; production +
TOD costs; earnings blackout removed); locked block never loaded. **Configs 1** (t4 lineage: 609 earlier configs + 1
holdout look → day t bar raised to 1.50). Priors AGAINST, cited: t4-rel-strength (30 configs, train all negative),
rw-t4_long_nomf (holdout FAILED), bdi-rdt-r16-rel-strength (parked, −0.113R).
- **n 2,847 on 328 sessions, avg −0.089R, day t −2.47**; TRAIN −0.084 (n 1,428) / VALID −0.094 (n 1,419); excess vs random
  same-minute longs +0.010 / −0.009; w/o best day −0.093 (best 2026-11-25 +9.8R = 2%); w/o top-2 −0.096; positive months
  8/23 (35%).
- Regime (descriptive, whole-day label = hindsight): up +0.011 (n 1,151) / flat −0.057 / down −0.297. SPY since 09:50 at
  entry < +0.3 ATR −0.091 (n 2,525) vs ≥ +0.3 ATR −0.076 (n 322).
- Comparison (descriptive): the old 09:30 anchor −0.091R (n 3,076, day t −3.53). The 09:50 anchor changes nothing.
- Verdict: FAIL on every line; avg ≤ −0.05 with t ≤ −2 = "really bad" under the 11-19 admission rule → no arena
  suggestion. Queue PK1 → done; backlog `t4-rel-strength` → parked (configs +1). No forward log (nothing to watch).
- Finalists 1, configs 1.
- Lesson: late-morning relative strength vs SPY does not carry an hour after costs, from either anchor; even on days
  that closed up (hindsight) it only broke even. The longs that paid on 12-16..12-18 were early (10:00-hour longs
  +81.6R today vs 12:00-hour −23.6R) and in names that opened weak, not leaders — the opening-drive / C3-MECH harness
  is still the route for CAPTURE, and Compass 2.0 for reading the day.

## 5 Decision
None needed. Nothing passed; no lead; L24 still the best-signed forward lead (3 of 8 sessions). No gates / caps on live
setups (STOP2 / GUARDRAILS); no day-type switch (Compass 2.0 / COMPASS-GATE-15 forward log cover it); inverse-ETF evidence
goes to the existing INV-CLOSE card.

## Week (BDI, 12-14..12-18)
| Ideas tested | Passed research | Passed live |
|---|---|---|
| 5 (GUFAIL-1214, RSFADE-1215, GDGU-1216, WMTU-1217, RS950-1218; 1 config each) | 0 | 0 |

Weekly note: 5 pre-registered one-config tests, all FAIL, three of them "really bad"; 0 passed research, 0 passed live.
Capture this week (all / tradable): 12-14 6% / 6%, 12-15 10% / 10%, 12-16 6% / 7%, 12-17 8% / 9%, 12-18 10% / 10% — avg 8% / 8%, from a low base.
L24 is the only forward lead with the right sign at strength (t −2.29) but has 3 of the 8 sessions it needs.

Today's win: capture rose to 10% / 10% (2nd straight daily rise), and the long books carried the up-turn — Testing E
+34.43R (GEN-261205-17 +20.07R on 9 trades, kept +2.64R of +2.83R MFE), Gen +13.17R, Testing D +5.05R; arena longs
+48.30R on 308 trades.

Educational only — not financial advice.
