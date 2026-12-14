# BDI 2026-12-14 (Monday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it);
burst brake 30 / 10 min; ROT-B5 from 12-09; seat fill + Hunch v2 from 12-10; OPS-POLL-A1210 from 12-11; **PR #312 Friday-review
moves effective today** (CWT14-failbrk-pdl-p10-lowvol-long-WB3 and orb20_a to the Graveyard, NS3V1-am-widestop-short and
GEN-261019-04 retired). All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals pulled ~22:15 ET
(634 lots = nightly count). Group = top 10 of the membership_log entry with the latest `after` < 12-14 (after 2026-12-11; the
card was generated 12-12 06:36 ET, asof 12-11; primary-candidates.yml had not run for 12-14). Day type (09:50 SPY tag,
mcf.report.c3score): **gap-up / 09:50 up**. SPY gap +0.32%, +0.57% from its open at 09:50 (high 09:48), −1.40% at the close;
QQQ +1.17% → −1.60%; SMH +1.59% → −2.58%; XLV −0.24% → +0.50% at 10:30; XLU +0.92% at 14:00 (all % from the 09:30 open).
Scripts = copies of research/bdi/1211 (date / inputs only) unless noted; rec.py and gufail_bt.py are new. Scratch inputs removed.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 3/50 = 6% (+1.88R); TRADABLE 3/48 = 6% (+1.88R)** vs 12-11 8% / 9% (+3.46R). Catches: JNJ long 1.24 ATR and
  BMY long 1.14 ATR (Gen GEN-261021-02 +1.08R / +0.51R), VKTX long 1.15 ATR (Testing G NS1-rsidip-rsi5pop-long +0.29R).
- Misses: no setup signalled 19, **wrong side only 17 (13 lots −5.83R)**, traded outside the move 9, blackout 2 (SNPS, FDS).
  Moves were small (top long 1.49 ATR INCY / PFG; top short BWET 2.67 ATR, the rest ≤ 1.18 ATR).
- **What was known at the decision point:**
  - **Defensives rotating in as tech led the gap-up reversal (15 of 25 top longs — health care, staples, utilities, REITs, insurers: INCY, PEP, BSX, JNJ, BMY, PEG, VLTO, PCG,
    EIX, UTHR, AIG, EGP, REXR, VTR, MCD):** all 15 decided 09:35–09:45, highs 09:53–11:14; XLV was already the weakest sector at
    09:50 (−0.24% vs SPY +0.57%) and flipped first. Mirror of 12-11 (utilities slid on an up tape). Sector-direction
    precursors failed 3 times (SECDIR-K6 11-30, SECPERSIST 12-01, SECGAP 12-10) and the tape-relative mirror RSHOD failed
    12-11 (−0.152R, day t −5.26) — not re-tested.
  - Wrong side: arena fades shorted the risers (BSX, U, VOYA, EXPE, AFRM, MET: 1 lot each, mostly stopped).
  - BWET short 2.67 ATR (tanker ETF, −3.65% gap, 10:35 → 12:01): no setup covers it.
- **Recurring precursor tonight = the index giving back a gap after the 09:50 anchor** (queue item mech-gapup-movehunt).
  Tested as GUFAIL-1214 (section 2–4): precision vs base rate = excess over random same-minute shorts +0.035R TRAIN / +0.078R
  VALID, but absolute avg +0.008R, day t −3.05 → FAIL (BAR90 1.35 not met).

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**Verified: close +3.00R ($+22) on 19 lots** (3 of 10 members: GEN-261029-06 Testing G +3.25R / 16, NM-RWR4-ns2-up3-qqqup-slopedn-short
Testing E +0.17R / 1, GEN-261205-16 Testing E −0.42R / 2). Trough −1.63R 14:34, peak +3.58R 15:53; range 5.22R (threshold 1.30R);
sign flip at 14:34 (and 14:59).

| Leg | R | Market | Setup-day fit (group) | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 14:10 | +0.82 | — | — | — | (NM-RWR4 target +0.17R ~10:20; first LATE shorts 14:04) |
| 14:10 → 14:34 (into trough) | −2.45 | +0.09 | −0.08 | −0.53 | **−1.93** |
| 14:34 → 14:53 | +2.84 | +0.57 | +0.06 | +0.40 | +1.81 |
| 14:53 → 15:00 | −2.78 | −0.78 | −0.53 | −0.07 | −1.41 |
| **15:00 → 15:59 (build)** | **+4.58** | **+4.03** | +0.48 | 0.00 | +0.07 |

- **5-min timeline:** flat (+0.17R realized) until 14:04, when GEN-261029-06 (Generated: Late Quiet-Day Short, QQQ down) opens 7
  shorts with SPY −0.57% from open (net beta −6.0R per +1% SPY); 14:24 two targets (+0.84R) but open −1.80R; 14:34 trough −1.63R
  (10 shorts / 1 long open; SPY −0.70%); 14:49–14:54 +1.01R (12–13 shorts); 14:59 −0.78R (14 shorts, beta −11.5R); 15:14 +1.61R
  (SPY −0.98%); 15:34 +2.80R (realized +1.27R); 15:54 +3.03R; 15:55 flatten → +3.00R. Longs vs shorts: 2 long / 17 short lots
  (longs −0.42R, shorts +3.42R).
- **Top 5 names of the build (15:00→15:59):** ZG +1.41R, EXTR +0.98R, LAZ +0.94R, BTSG +0.86R, HLI +0.78R (all
  GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short); together +4.97R. Into the trough: PRCT −0.83R,
  LIFE −0.60R, HLI −0.59R, NOW −0.40R, BHF −0.20R (same setup), −2.62R.
- **Cause (one line):** market direction — a short-only late book (14 GEN-261029-06 shorts, beta −11.5R per +1% SPY) rode SPY's
  final slide (−0.70% → −1.40%, 88% of the build is market); the 14:10–15:00 chop was stock-specific noise in the same names.
- **What turned it:** the index — SPY's 14:34 and 15:00 bounce attempts failed and it made new lows into the close. No stock news.
- **Swing types merged:** new accumulating type `swing-short-book-index-ride` (12-09 give-back 67% market, 12-10 build 54% market,
  12-14 build 88% market). No new lead: a rule on it would be a day-type on/off switch (GUARDRAILS, rule 26). Leads 0 new.
- One-big-day check (whole Live record, rec.py → rec_out.txt; identical signals once): **GEN-261029-06** 371 trades / 16 sessions
  (Gen, G, D homes), +41.46R, avg +0.112, **w/o best day +0.059 (11-20 = 53% of total → `1 day`)**, w/o top 2 +0.036, day t 1.68,
  **shrunk +0.051**. Promotion hold on; no move suggested.

### Forward tallies (forward.csv; running numbers refreshed by fwd_refresh.py)
- **L23 blocked shorts ≥ +1 ATR above open: forward FAILED, closed.** Today 7 lots +2.36R (avg +0.337 vs rest +0.280; GY 2 lots
  +1.69R). Running 6 sessions, **n 45 (bar ≥ 40), avg +0.125R** — blocked shorts did better, the falsifying sign. Status updated.
- **L24 shorts at the index low since 09:50 (10:30–11:30):** today A n 5 −0.454 vs other shorts +0.334 (rule sign, −0.79). Running
  2 sessions, n 16, A − others −0.293R (bar: ≥ 8 sessions, n ≥ 150, ≤ −0.10R, day t ≤ −2.0) — **best-signed lead, far from its bar**.
- L15 15:30 close of short losers ≤ −2%: −20.32R on 58 lots (12 better; Testing H 7 lots −3.59R) — one-way slide into the close.
- L20 losing-sector late short cover: −10.76R on 22 lots (9% better). Running 8 sessions, n 166, +0.016R, t −0.50.
- L6 counter-index: counter n 154 −0.159 vs others +0.010 (rule's opposite sign). Running 24 sessions, n 9,380, −0.232R, t −1.16.
- L21 stack lots: 7 lots −0.219 vs others −0.019 (null 31st pct). Running n 114, −0.149R, t 0.12.
- L22 (QQQ morning low +0.60%, no turn), L19 / L2 (no trigger), L3 (not qualifying), L1 (class B only n 2): no signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; one day type today — gap-up / 09:50 up, closed down — so the day-type split = the long / short split)
- **Testing H**: $+93.07, 53 trades, +6.86R (avg +0.130R); peak +8.35R 15:55 → +6.86R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` +8.11R (15), worst `GEN-261028-05-…-LAM-QQQgt0p6-holdtr-long` −4.46R (8); long −4.93R / short +11.80R.
- **Testing G**: $−0.37, 38, −2.32R (−0.061R); peak 0.00R 09:35 → −2.32R; best `GEN-261029-06-…-LATE-QQQltm0p3-t1s1-short` +3.25R (16), worst `ST7-rsi50dn-long-pm-t1s1-FD-WB1` −3.43R (3); long −7.91R / short +5.59R.
- **Testing A**: $+47.15, 48, +2.55R (+0.053R); peak +4.14R 15:55 → +2.55R; best `NM-MF3-qqqdn-gapdn-FD` +5.24R (9), worst `ST7-rsi50dn-long-pm-t1s1-FD` −3.42R (3); long −5.63R / short +8.19R.
- **Testing B**: $−90.47, 54, −5.94R (−0.110R); peak +2.16R 11:00 → −5.94R; best `GEN-261022-05-…-PM-BRoplt0p35-holdtr-short` +9.24R (19), worst `GEN-261029-01-ORBfailUp-…-QQQgt0p3-hold-long-WB1` −13.92R (20); long −16.40R / short +10.46R.
- **Testing C**: $+16.99, 36, −0.18R (−0.005R); peak +0.66R 15:55 → −0.18R; best `RW6-ns2-up3-short-FD` +4.18R (9), worst `L3-gap-slope-rsi5hi-FD-WB5` −2.13R (2); long −2.76R / short +2.58R.
- **Testing D**: $+34.86, 30, +5.45R (+0.182R); peak +6.50R 15:55 → +5.45R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` +8.29R (15), worst `SR-R9F-inplay-momentum-vote` −2.86R (3); long −3.30R / short +8.75R.
- **Testing E**: $+16.72, 23, +0.72R (+0.031R); peak +1.57R 15:45 → +0.72R; best `GEN-261205-04-…-LAM-SPYltm0p5-holdtr-short` +2.62R (3), worst `GEN-261205-17-…-LAM-SPYgt0p25-hold-long` −2.23R (2); long −1.68R / short +2.40R.
- **Testing F**: $+146.66, 60, +15.74R (+0.262R); peak +17.11R 15:55 → +15.74R; best `RW7-gapdn-bounce-early-short-FD` +18.31R (38), worst `GEN-261021-05-…-LAM-BRvwlt0p3-t1s05-long` −2.74R (2); long −3.48R / short +19.22R.
- **Gen**: $−136.71, 75, −32.33R (−0.431R); peak +5.81R 10:35 → −32.33R (−20R halt ~12:20, automatic, 4th session running); best `GEN-261125-09-NewLOD-…-MID-SPYdn-t1s1-short` +0.33R (1), worst `GEN-261125-04-…-LUNCH-QQQgt0p3-hold-long` −19.68R (26); long −32.66R / short +0.33R.
- **Graveyard**: $+38.01, 217, −10.16R (−0.047R); peak +10.41R 11:45 → −10.16R; best `GEN-261027-07-RSI14le35-FromOpenge2-AM-BRvwlt0p5-t1s1-short` +19.22R (23), worst `GEN-261029-01-ORBfailUp-…-QQQgt0p3-hold-long` −34.90R (41); long −54.77R / short +44.61R.
- 9 non-Graveyard: 417 trades −9.43R; longs −78.75R (171) / shorts +69.32R (246).
- Records of today's big winners (rec_out.txt): RW7-gapdn-bounce-early-short-FD whole record 1,293 tr / 43 sessions −19.58R, w/o best
  day −0.048, day t −1.14, shrunk −0.024 (today +18.31R does not change the RW7-REEVAL picture); RW5-…-FD 325 tr +34.07R, w/o best
  day +0.049 (best day 58%, `1 day`), day t 0.53, shrunk +0.040; RW5-…-FD-WB4 92 tr, w/o best day +0.059 (today = 65%, `1 day`),
  day t 0.31, shrunk −0.009; GEN-261022-05 283 tr +116.06R but w/o best day −0.028 (11-20 = 104%, `1 day`), shrunk +0.233.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 19 lots +3.00R (avg +0.158); MFE avg +0.55 / MAE −0.42; 1 reached +1R MFE (closed +1.23 vs +1.24); 3 never reached
  +0.25R (−2.46R). Exits: targets 7 +5.58R, flattens 10 −0.40R, stops 2 −2.18R. No same-symbol stacking inside the group.
- Pile-ups (second session in a row, same shape): QQQ > +0.3%-gated ORBfailUp / LUNCH longs while QQQ was already below its 09:50
  price — Graveyard GEN-261029-01 41 lots −34.90R (31 stops), its Testing B copy -WB1 20 lots −13.92R, Gen GEN-261125-04 26 lots
  −19.68R (5 reached +1R MFE and closed +0.05 on average: give-back). The measurement is the nightly backlog row
  nightly-1214-upgate-below-0950-anchor; a gate on these setups is a GUARDRAILS / STOP2 item (rule 26) — noted, not re-tested.
- Stacking (9 non-GY, same underlying + side, overlapping): 159 lots +13.86R (avg +0.087 vs all −0.023) — stacking paid today
  (short side); worst MP short 7 lots −6.83R, CCEP long 4 −4.91R, ANT short 10 −4.81R (L3-fromopen 3 lots −3.15R in H).
- Patterns: late_market_slide_fit_short (group), index_gate_long_pile_after_0950_peak (GY / B / Gen), missed_defensive_rotation_on_gapup_fade (Move Hunt).

## 2–4 New idea tested (CAPTURE gap-up days; queue item mech-gapup-movehunt, priority 1): GUFAIL-1214 — FAIL
Pre-registered (GUFAIL_PREREG.md + sha256, pushed in 5b8a4b0d21 before scoring); gufail_bt.py → gufail_bt_out.txt. On SPY gap-up
sessions (gap ≥ +0.25%), once SPY is ≥ 0.30% below its 09:50 level and below its open, short ETB names (adv20 ≥ $95M) that gapped
≥ +1.0%, are ≥ 0.5 ATR below their own open and below VWAP; 10:30–14:00, first per symbol-day, holdtr. Engine: 2-year screen
(Setup Generator panel; production + TOD costs; live earnings blackout removed; locked block never read). **Configs 1** (new
family; lineage N 1 → BAR90 day t ≥ 1.35). Prior results cited: GUD1 11-19, mh-1105, IGRS-1207, SE-1 1209, ex30-TM3 (all failed).
Runs: run 1 stopped on a missing column (`vwapDistPct` is not a panel column → `vwap_atr` < 0, the same "below VWAP" sign; no
result seen); run 2 indexed TRAIN/VALID by day instead of row (everything read TRAIN); run 3 = the result below (same trades).
- **n 4,815 on 56 of 148 gap-up sessions, avg +0.008R, day t −3.05**; TRAIN +0.113 (n 2,657) / **VALID −0.121** (n 2,158);
  excess vs random same-minute shorts +0.035 / +0.078; **w/o best day −0.099** (2025-04-08 +450R = 31% of positive R); w/o top-2
  −0.206; positive months 8/22 (36%).
- Read: sessions closing down +0.176 (n 2,926), flat −0.192, up −0.543 — it is a bet that the index keeps falling, paid by the
  2025-04-08 and 2025-11-20 crash days; 10:30–11:30 entries +0.045 vs 11:30–14:00 −0.037. The relative edge over other shorts
  is real but small; absolute R does not clear costs outside crash days.
- Verdict: FAIL on day t, VALID, w/o best day, months. Backlog `bdi-1214-gufail-gapup-fail-short` (parked, configs 1). Not
  "really bad" under the 11-19 admission rule (avg > 0), but it has no promising parent → no arena suggestion, no forward shadow.
- Finalists 1, configs 1. Harness note: research/bdi/1211/rshod_bt.py has the same day-vs-row split indexing in its "excess vs
  random" line (it printed TRAIN = all, VALID nan); its TRAIN / VALID avg R came from `evaluate()` and are right; verdict unchanged.
- Lesson: five nights, five direction sources (index, group, gap cluster, tape-relative mirror, index gap-fail) — none clears costs
  on the 2-year screen once the crash days are set aside. Day-type conditioning alone has not produced a setup.

## 5 Decision
None needed. Nothing passed; L23 closed (forward FAIL). No gates / caps on proven setups proposed (STOP2 / GUARDRAILS).

## Week to date (BDI, week 12-14..)
| Ideas tested | Passed research | Passed live |
|---|---|---|
| 1 (GUFAIL-1214; 1 config) | 0 | 0 |

Today's win: the Primary-candidates group closed green for the 4th session in a row (+3.00R on 19 trades; GEN-261029-06 late shorts
+3.25R on 16), and the arena's shorts made +69.3R (9 non-GY) on a day the index gave back its gap.

Educational only — not financial advice.
