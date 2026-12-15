# BDI 2026-12-15 (Tuesday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it);
burst brake 30 / 10 min; **new from 12-15: GENMOVE-1214 (GEN-261022-02 / GEN-261023-02 Gen → Testing C), ROT-B6, OPS-POLL-A1214
(PR #315), GEN-BATCH-10 (10 Gen setups into Testing A / F / C)**. All R after costs (journal pnl_adj / $ risk, LR8 basis), live
run 1; 10 journals pulled ~22:20 UTC (575 lots = nightly count). Group = top 10 of the docs/live/primary_candidates.json
membership_log entry with `after` 2026-12-14 (the list in force on 12-15; the card on the code branch was regenerated 12-15
17:11 ET). Day type (09:50 SPY tag, mcf.report.c3score): **gap-up / 09:50 down**. SPY gap +0.53%, −0.28% from its open at
09:50, −1.07% at 11:00, bounce to −0.64% 11:25, −1.03% at 15:00, −1.80% at the close (all % from the 09:30 open). XLE +1.31% at
09:50 → +0.03% 11:00 → −1.06%; XLY −0.50% → −1.88% → −2.81%; XLU +0.81% → −0.71%.
Scripts = copies of research/bdi/1214 (date / inputs only) unless noted; rsfade_bt.py is new (harness = 1214 gufail_bt.py).
Scratch inputs removed.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 5/50 = 10% (+1.54R); TRADABLE 5/49 = 10% (+1.54R); earnings blackout 0/1 (BB)** vs 12-14 6% / 6% (+1.88R).
  Catches: PBF / PSX / VLO short (Testing A GEN-261205-19 +0.84 / +0.50 / +0.54R), DINO short (Testing E GEN-261205-04 +0.70R),
  RACE long (Testing F GEN-261023-10 −1.04R — right side, stopped before the move).
- Misses: no setup signalled 24, wrong side only 11 (8 lots −7.57R on all 50), traded outside the move 9, blackout 1.
  Moves were small again (top long UHS 1.39 ATR; top short CYTK 1.91 ATR, the rest ≤ 1.61 ATR).
- **What was known at the decision point:**
  - **Refiners popped on a falling tape (5 of the top-12 shorts: PBF, MPC, DINO, PSX, VLO):** +2.4..+3.7% from open at 09:55
    while SPY was already below its open; XLE the strongest sector at 09:50 (+1.31%). All fell 1.0–1.3 ATR by ~11:24. Known at
    09:55: the stock's strength against the tape. Tested tonight as RSFADE-1215 (section 2–4): FAIL.
  - **Travel / leisure slid with the weakest sector (TXRH, H, HLT, MAR, BKNG, DIS, AXP, ALLY, EXPD):** decided 09:35–09:45,
    lows ~11:00; XLY was the weakest sector after XLV at 09:50 (−0.50%). Sector-direction persistence failed 3 times
    (SECDIR-K6 11-30, SECPERSIST 12-01, SECGAP 12-10) — not re-tested.
  - Longs: the 11:00–11:25 index bounce lifted names already −2..−4% from open (INTU, CSCO, RGEN, SPHR, ERY) and defensives
    (TSN, DTM, EIX); no setup signalled. Wrong side: ESTC (−1.14R).

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**Verified: close +17.72R ($+113) on 62 lots, all short** (5 of 10 members: GEN-261029-06 Testing G +8.05R / 24, GEN-261020-10
Testing A +7.97R / 33, RW5-…-FD-WB4 Testing D +1.09R / 1, GEN-261023-06 Testing E +0.95R / 2, GEN-261021-01 Testing E −0.34R / 2).
Trough −10.96R 11:24, peak +18.48R 15:51; range 29.44R (threshold 7.36R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 11:01 | +3.17 | — | — | — | (SPY −0.31% → −1.04%; GEN-261020-10 23 shorts 10:45–11:02) |
| **11:01 → 11:24 (into trough)** | **−14.13** | **−11.36** | −0.61 | −0.12 | −2.04 |
| **11:24 → 15:59 (build)** | **+28.68** | **+28.05** | +8.33 | +1.25 | −8.95 |
| inside: 12:41 → 13:07 | −16.98 | −12.67 | −0.50 | 0.00 | −3.81 (crypto names FBTC / BTC / IREN) |

- **5-min timeline:** flat until 10:45; GEN-261020-10 (Generated: AM Upper-Band Fade) opens 23 shorts 10:45–11:02 into SPY's 11:00
  low (−1.04%); 11:01–11:24 bounce (SPY → −0.64%): 9 stopped (−10.39R), latch at 11:21, trough −10.96R; 11:24–12:41 +16.7R as
  SPY made new lows; 12:41–13:07 −17.0R (SPY −1.27% → −0.77%, crypto names bounced); 14:01–14:16 GEN-261029-06 adds 24 LATE shorts
  (net beta −43R per +1% SPY), its open-R −2R latch ~14:20; 15:00 → 15:59 SPY −1.03% → −1.80% → +18.48R 15:51; flatten +17.72R.
- **Top 5 names into the trough (11:01→11:24):** HNGE −0.94R, CRWV −0.89R, META −0.83R, PCOR −0.83R, CCEP (all
  GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short). **Build:** TXT +3.01R, BNTX +2.86R, ELF +2.29R, CLX +2.16R, META
  (same setup); by setup GEN-261020-10 +19.03R, GEN-261029-06 +8.05R.
- **Cause (one line):** market direction — an all-short book (net beta −27R per +1% SPY) lost 80% of its trough leg to SPY's
  11:00–11:24 bounce and made 98% of its build from SPY's slide to −1.80%; the stock-specific part was small and negative.
- **What turned it:** the index — SPY's 11:24 bounce failed and it made new lows into 12:41 and again 15:00–15:59. No stock news.
- **Swing types merged:** `swing-short-book-index-ride` (4th example: 12-09, 12-10, 12-14, 12-15). The 10:45–11:02 burst into the
  index low is the L24 shape (logged 12-08) → forward tally updated, no new lead. **Leads 0 new; no new backtest from 0b.**
- One-big-day check (whole Live record, rec.py → rec_out.txt; identical signals once):
  - **GEN-261020-10** (A): 260 tr / 12 sessions, +82.85R, avg +0.319, **w/o best day +0.151 (12-10 = 59%, `1 day`)**, w/o top 2
    +0.088, **day t +2.30, shrunk +0.165**. Caveat (consultant): trend-day carried.
  - **GEN-261029-06** (G): 395 tr / 17 sessions, +49.51R, avg +0.125, **w/o best day +0.078 (11-20 = 44%)**, w/o top 2 +0.060,
    **day t +1.97, shrunk +0.063**. Promotion hold on; no move suggested.

### Forward tallies (forward.csv; running numbers refreshed by fwd_refresh.py)
- **L24 shorts at the index low since 09:50 (10:30–11:30):** today A n 22 −0.245 vs other shorts n 113 +0.458 (A − others
  −0.703, rule sign; GEN-261020-10 11 A lots −3.91R). Running **3 sessions, n 38, A − others −0.530R, day t −2.29** (bar: ≥ 8
  sessions, n ≥ 150, ≤ −0.10R, day t ≤ −2.0) — **best-signed lead; sessions and n still short of the bar**.
- L22 (QQQ morning low reclaim, TURN day): A n 49 +0.793 vs rest-of-day shorts +0.346 (+0.447, the falsifying sign; 29 of 49 =
  GEN-261205-04). Running 2 sessions, n 125, +0.101.
- L15 15:30 close of short losers ≤ −2%: −19.64R on 48 lots (7 better; Testing H 1 lot −0.64R) — one-way slide into the close.
- L20 losing-sector late short cover: −9.69R on 12 lots (17% better). Running 9 sessions, n 178, −0.040R, t −1.09.
- L6 counter-index: counter n 206 −0.276 vs others +0.367. Running 25 sessions, n 9,586, −0.233R, t −1.31.
- L21 stack lots: 4 lots +0.065 vs others +0.218 (null 83rd pct). Running n 118, −0.142R, t 0.17.
- L23 closed 12-14 (forward FAIL; today 1 blocked lot +0.27R, not added). L19 / L2 (no trigger), L3 (not qualifying), L1
  (class B only n 2): no signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; gap-up / 09:50 down day)
- **Testing H**: $+25.34, 22 trades, +6.80R (avg +0.309R); peak +7.40R 15:55; best `GEN-261029-07-…-LATE-SPYltm0p5-t05s1-short` +3.42R (11), worst `NM-ETF-late-dip-di-long` −0.22R (2); long −0.22R / short +7.02R.
- **Testing G**: $+69.64, 31, +9.10R (+0.294R); peak +10.07R 15:55; best `GEN-261029-06-…-LATE-QQQltm0p3-t1s1-short` +8.05R (24, open-R latch ~14:20), worst `ULT-HV1-etf-late-pop-fade-short-X` −0.26R (1); long +1.06R / short +8.05R.
- **Testing A**: $+105.66, 83, +31.36R (+0.378R); peak +33.92R 15:55; best `GEN-261205-19-…-MID-SPYltm0p25-t1s1-short` +10.80R (19, first session, GEN-BATCH-10), worst `RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230` −1.02R (1); long +0.10R / short +31.26R.
- **Testing B**: $+55.45, 37, +11.24R (+0.304R); peak +12.91R 15:55; best `GEN-261022-05-…-PM-BRoplt0p35-holdtr-short` +8.80R (22), worst `ULT-09-failed-vwap-reclaim-short` −0.94R (7); long +1.00R / short +10.24R.
- **Testing C**: $−51.26, 19, −2.31R (−0.121R); peak +0.98R 10:10; best `RW6-ns2-up3-short-FD` +1.29R (4), worst `ULT-22-wb4-wide-etf-long` −1.63R (7); long −3.64R / short +1.33R.
- **Testing D**: $−23.11, 37, −0.25R (−0.007R); peak +0.94R 11:25; best `GEN-261028-06-…-MID-BRoplt0p35-hold-short` +4.67R (10), worst `GEN-261020-09-…-MID-QQQltm0p3-holdtr-long` −6.60R (12); long −7.60R / short +7.35R.
- **Testing E**: $+197.06, 75, +35.28R (+0.470R); peak +37.34R 15:55; best `GEN-261205-04-…-LAM-SPYltm0p5-holdtr-short` +24.76R (44; whole record 96 tr / 4 sessions, today = 75%, `1 day`), worst `LD8-spy-dip030-breadthturn-spxl-holdtr-long` −1.07R (1); long +1.19R / short +34.08R.
- **Testing F**: $+88.34, 67, +24.70R (+0.369R); peak +26.09R 15:55; best `GEN-261019-10-…-PM-BRoplt0p5-t1s1-short` +11.76R (22; record 264 tr / 24 sessions, w/o best day +0.065, best 43%, day t 0.79, shrunk +0.030), worst `GEN-261023-10-…-LUNCH-BRvwlt0p4-hold-long` −3.95R (6); long −3.95R / short +28.65R.
- **Gen**: $−116.10, 43, −26.37R (−0.613R); peak +0.32R 10:25; −20R halt ~12:20 (automatic, 5th session running); best `GEN-261125-08-…-LAM-BRvwlt0p3-holdtr-short` +2.46R (3), worst `GEN-261202-02-…-MID-BRoplt0p35-holdtr-long` −20.84R (33; record 90 tr, w/o best day −0.578); long −26.43R / short +0.06R.
- **Graveyard**: $−56.32, 161, −11.00R (−0.068R); peak +16.94R 11:30; best `GEN-261022-01-ORBfailUp-…-AM-SPYdn-hold-long` +6.91R (11), worst `GEN-261027-06-ORBfailUp-…-MID-BRoplt0p35-holdtr-long` −10.43R (40); long −18.41R / short +7.40R.
- 9 non-Graveyard: 414 trades +89.54R; longs −38.48R (94) / shorts +128.03R (320).

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 62 lots +17.72R (avg +0.286); MFE avg +0.81 / MAE −0.58; 15 reached +1R MFE (closed +1.46 vs MFE +1.80 — modest
  give-back); 10 never reached +0.25R (−7.03R). Exits: flattens 42 +23.35R, stops 12 −13.91R (9 = GEN-261020-10 in the 11:00
  bounce), targets 8 +8.28R. No same-symbol stacking inside the group.
- Give-back: Testing E GEN-261205-04 26 lots reached +1R MFE, closed +1.38 vs MFE +1.97 (holdtr trail). Gen GEN-261202-02 4 lots
  reached +1R and closed +0.43.
- Pile-up: Gen GEN-261202-02 dip longs (23-lot burst at 11:01 into the index low) −20.84R, 24 stops; Graveyard GEN-261027-06
  ORBfailUp longs 40 lots −10.43R (30 stops); Testing D GEN-261020-09 QQQ-gated longs 12 lots −6.60R. Gates on these are a
  GUARDRAILS / STOP2 item (rule 26) — noted, not re-tested.
- Stacking (9 non-GY, same underlying + side, overlapping): 135 lots +42.73R (avg +0.316 vs all +0.216) — stacking paid (shorts);
  worst ARTY short 4 −4.22R, U short 3 −3.14R, UTHR long 3 −2.68R. Leveraged / inverse ETFs: none stacked today.
- Patterns: index_bounce_stopout_then_trend_ride (group), dip_long_burst_on_trend_down_day (Gen), sector_pop_fade_and_weak_sector_slide (Move Hunt).

## 2–4 New idea tested (CAPTURE, tonight's Move Hunt): RSFADE-1215 — FAIL
Queue order: `mech-gapup-movehunt` was run 12-14 (GUFAIL-1214); `mech-0935-harness` / `mech-etb-universe` are infrastructure,
not setups — the ETB universe is used here. Pre-registered (RSFADE_PREREG.md + sha256, pushed in ddd14a27c5 before scoring);
rsfade_bt.py → rsfade_bt_out.txt. While SPY is ≥ 0.30% below its open, short ETB names (adv20 ≥ $95M) up ≥ 0.6 daily ATR from
their open whose high of day is ≥ 15 min old and whose last 5-min bar closed down; 10:00–11:30, first per symbol-day, holdtr.
Engine: 2-year screen (Setup Generator panel; production + TOD costs; live earnings blackout removed; locked block never read).
**Configs 1** (new family; lineage N 1 → BAR90 day t ≥ 1.35). Prior results cited: RSHOD-1211, GUFAIL-1214, SECDIR-K6 /
SECPERSIST / SECGAP, bdi-rdt-r16-rel-strength. One run, no fixes.
- **n 2,819 on 152 of 466 sessions, avg −0.032R, day t −1.67**; TRAIN −0.055 (n 1,036) / VALID −0.019 (n 1,783); excess vs random
  same-minute shorts −0.017 / +0.001; **w/o best day −0.064** (2025-03-10 +83.4R = 12% of positive R); w/o top-2 −0.097;
  positive months 10/22 (45%).
- Read: down-close sessions +0.224 (n 1,273), flat −0.076, up −0.491 — like GUFAIL, a bet that the index keeps falling; no edge
  over random shorts at the same minute. RSHOD's loss on the long side does not turn into a short-side edge after costs.
- Verdict: FAIL on avg R, day t, TRAIN, VALID, excess, months. Backlog `bdi-1215-rsfade-weaktape-strength-short` (parked,
  configs 1). Not "really bad" under the 11-19 admission rule, but no promising parent → no arena suggestion, no forward shadow.
- Finalists 1, configs 1.
- Lesson: six nights, six direction sources (index, group, gap cluster, tape-relative long, index gap-fail, tape-relative fade) —
  each sorts R by the session's close direction and none beats random same-minute entries after costs. Next CAPTURE work should
  look at stock-own triggers (news / volume shocks) rather than another tape-relative condition.

## 5 Decision
None needed. Nothing passed; L24 is the best-signed lead but at 3 of 8 sessions. No gates / caps on proven setups proposed
(STOP2 / GUARDRAILS).

## Week to date (BDI, week 12-14..)
| Ideas tested | Passed research | Passed live |
|---|---|---|
| 2 (GUFAIL-1214, RSFADE-1215; 1 config each) | 0 | 0 |

Today's win: the Primary-candidates group closed green for the 5th session in a row (+17.72R on 62 all-short trades) and came
back from −10.96R at 11:24; the 9 non-Graveyard accounts' shorts made +128.0R.

Educational only — not financial advice.
