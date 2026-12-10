# BDI 2026-12-10 (Thursday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H, 2.5R × setups
backstop, the per-setup stop counts open R; Gen −20R, Graveyard −120R); burst brake 30 / 10 min; ROT-B5 from 12-09; **seat fill
(PR #309) from 12-10** (GEN-261020-10 → Testing A, GEN-261020-09 → Testing D, day 1 in both); Hunch v2 live (research only).
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals pulled ~17:30 ET (562 lots = nightly count;
realized R per account matches the nightly in all 10). $ per trade-R is ~$4–10 (400-slot notional cap); $ is journal pnl_adj and
is never converted at 0.125% of equity. Day type (09:50 SPY tag, mcf.report.c3score): **gap-down / 09:50 up**. 1-min SIP vs SPY's
09:30 bar: gap −0.94%, high +1.06% 09:41 (gap fully filled), +0.6% at 09:50, −0.83% 11:00, −1.57% 14:00, low ≈ −2.3% 15:58
(QQQ −2.6%, IWM −2.2%): a one-way down day after 09:50. Scripts = copies of research/bdi/1209 (date / inputs only) unless noted;
scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
Same method as 12-04..12-09 (1-min SIP, decision every 5 min 09:35–15:00, extreme within 90 min, ATR14, ADV ≥ $95M, top 25 per side).
- **Capture ALL 1/50 = 2% (+1.45R); TRADABLE 1/48 = 2% (+1.45R)** vs 12-09 14% / 16% (+1.92R). The one catch: Moody's `MCO`
  short 1.25 ATR (09:35→10:59) by Testing E `GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short` +1.45R.
- Misses: no setup signalled 30, wrong side only 11 (20 wrong-side lots in move windows, −4.11R), traded outside the move 6,
  blackout 2 (MTN, AVAV).
- **What was known at the decision point and the misses by group:**
  - **Inverse / vol ETFs long (11 of 25 top longs):** SH, SDS, SPXU, SPXS, SDOW, SPDN, DOG, VXX, VIXY, UVXY, ERY; decided
    09:40–09:45 (SPY at its gap-fill high), peaked 10:59–11:02 (0.8–0.9 ATR). Known then: SPY had filled a −0.94% gap in 11 minutes.
    The decision sits before the 09:50 anchor (owner rule: no entries in the first ~20 min); live caught 0 (VXX / UVXY traded
    outside the move). Index-state "gap fill then reject" is the same index-direction bet that failed twice this week (IDXLOW, PMTURN) — not re-tested.
  - **Sector gap-down continuation shorts (11 of 25 top shorts):** life insurers / brokers RGA, PRU, MET, MFC, EQH, CRBG, LPLA
    and energy CHRD, PR, SU, APA (1.1–1.8 ATR, decided 09:35–10:00, low 10:59–11:27). Known then: gapped down 0.9–1.8% with
    their peers, bounced at the open (fromOpen +0.2..+1.6% at the decision). No right-side lot; 4 wrong side only (PRU, MET, MFC,
    EQH longs, −4.79R). Precursor tested tonight as **SECGAP-REJECT-SHORT** (below): FAIL — a beta bet on the day falling.
  - Viking `VKTX` long 2.64 ATR (11:50→13:16, wrong side: Testing E short −1.35R) and `FWONK` / `TKO` spike-and-reverse
    (12:20–14:07, both sides, no setup) — news-type moves with nothing known beforehand.
- Precision vs the base rate: SECGAP class A (n 4,917, 2-year screen) avg −0.075R after costs; no precursor reached its bar.

## 0b Swing autopsy — Primary-candidates group (12-09 card, generated 05:04 ET 12-10, no hindsight)
swings.py → swings_out.txt, timeline_p.csv. 81 lots (32 long, 49 short), 5 of 10 members traded.
**Close +34.86R ($+37)**; trough −2.03R 10:48, peak +38.76R 15:54; range 40.80R (swing threshold 10.20R). Sign flip at 10:48.

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 10:48 (into trough) | −2.03 | −0.22* | −0.37* | −2.05* | +0.20* |
| **10:48 → 11:48 (build)** | **+36.08** | **+14.80** | +6.33 | −0.66 | +15.61 |
| 11:48 → 11:58 (snap-back) | −15.45 | −0.06 | −7.30 | 0.00 | −8.09 |
| 11:58 → 12:36 | +13.12 | — | — | — | — |
| **12:36 → 14:34 (long burst stopped)** | **−16.52** | −4.20 | −0.27 | −0.96 | **−11.08** |
| 14:34 → 15:59 (close slide) | +19.67 | +9.38 | +6.31 | 0.00 | +3.98 |
| 10:48 → 15:59 (whole up-swing) | +36.90 | +20.02 | +9.68 | −1.63 | +8.82 |
\* = the 10:43→10:48 window (−2.44R); 11:58→12:36 is listed by the zig-zag but not decomposed by the script (it decomposes the largest legs and the legs into / out of the trough).

- **Timeline (5-min, timeline_p.csv):** flat until 10:44 (SPY already −0.94% at 10:34 then bounced to −0.58%); 10:44–10:56
  `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` (Generated: Morning Failed-Breakdown Short, Testing A) shorts
  32 names into SPY's failed bounce — beta −29R per +1% SPY by 10:59, +15.1R as SPY fell to −1.15%. 11:00–11:41
  `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` (Generated: Midday Stretched Dip Buy,
  Testing D) buys 32 dips; the book's beta goes to −0.5R per +1% SPY by 11:44 (the longs cancel the shorts). Peak of the build
  +33.6R 11:49; 11:49–11:59 a 10-minute snap-back in the shorted industrials (XYL, SPG, STN, PPA, AMRZ) −15R with SPY only
  +0.14%. 13:00–13:41 SPY makes new lows (−1.85..−2.0%), 15 of GEN-261020-09's 22 stops fill (realized −8.7R by 14:04).
  14:04 `GEN-261029-06` (Testing G) adds 12 late shorts; beta back to −20R per +1% SPY; SPY's last bounce fails at 14:34 and the
  close slide lifts the shorts to +38.8R at 15:54; the 15:55 flatten books +51.28R on 49 lots.
- **Top 5 names of the up-swing (10:48→15:59):** AMRZ +4.67R, XYL +3.83R, HUBB +3.54R, PCAR +3.00R (all
  `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short`), MU +3.43R
  (`GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short`, Generated: Late-AM Pop Fade (SPY down),
  Testing E). Of the 12:36→14:34 give-back: POST −1.39R (GEN-261020-10), ADM −1.28R, TECK −1.20R, LYB −1.16R (GEN-261020-09),
  CBRL −1.21R (`GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short`, Generated: Late Quiet-Day Short).
- **Cause (one line):** market direction — a short burst entered at SPY's failed 10:44 bounce rode a one-way down day (54% of the
  up-swing is market, 26% the shorted groups lagging), while a counter-index long burst (GEN-261020-09) gave back −17.45R in the
  12:36→14:34 leg as SPY made new lows.
- **What turned it:** at 10:48 the index's failed bounce (−0.58% → new lows); at 14:34 SPY's last bounce failing into the close.
  No stock news. The two seat-fill arrivals cancelled in dollars (+$197.65 vs −$197.29) while trade R reads +29.35R.
- **Swing type merged (no new lead):** `swing-counter-index-burst` (the 11-20 / 12-04 type: a same-window burst against the index
  that flips the book's beta) — example appended in hypotheses.jsonl. Its forward test already runs as swing1103-L6 (counter-index
  lots): **today counter n 209 −0.326R vs others +0.149R** (the rule's sign this time; running 22 sessions, n 9,093, −0.241R,
  t −1.31). Per-setup caps / entry caps are STOP2-guarded (rule 26; consultant pre-checks 12-07) and the PILE-SHADOW card is the
  owner's, so no lead is added. The night's one pre-registered 2-year backtest is the CAPTURE idea (SECGAP, below).

### Forward tallies (forward.csv; running numbers refreshed in hypotheses.jsonl by fwd_refresh.py)
- **L20 losing-sector late short cover:** 8 lots (GDX only losing sector at 15:00), −0.21R (38% better), Testing H 0 lots.
  Running 6 sessions, n 137, **+0.125R, t 1.62** (from +0.134 / 1.82) — still the best forward lead; bar = 20 sessions, day-t ≥ 1.5,
  positive w/o best day.
- L15 15:30 close of short losers ≤ −2%: **−15.61R on 73 lots (18 better)**, Testing H 6 lots −0.91R — no close rip today, the
  shorts kept falling (pooled tally in its own dict; needs ≥ 10 sessions).
- L6 counter-index: counter n 209 −0.326 vs others +0.149 (counter − others −0.475). Running 22 sessions, n 9,093, −0.241R, t −1.31.
- L21 stack lots: 5 lots +0.633 vs others −0.014 (opposite sign again). Running n 98, −0.183R, t 0.08.
- L23 blocked shorts ≥ +1 ATR above open: 3 lots +2.10R (rest +0.426). Running n 35, +0.055, t 0.72.
- L24 shorts at SPY's running low 10:30–11:30: A n 11 +0.957 vs other shorts n 66 +1.025 (A − others −0.068).
- L22 (QQQ morning low −0.60%, TURN; A n 0), L3 (not qualifying), L1 (class B n 1), L2, L19: no signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; one day type today — gap-down / 09:50 up — so the day-type split = the long / short split)
- **Testing H**: $+27.21 (journal; Alpaca +$36.17), 45 trades, +2.34R (avg +0.052R); peak +3.59R 10:15 → +2.34R; best `L3-gap-slope-fromopen-FD` +9.82R (13), worst `CWT14-failbrk-pdl-p10-lowvol-long-WB3` −9.58R (10, 09:50–10:01 longs); long −11.01R / short +13.35R.
- **Testing G**: $−81.46, 38, −6.12R (−0.161R); peak +4.67R 10:35 → −6.12R; best `GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short` +3.73R (3), worst `NM-HL-T75-pm-long` −4.85R (11); long −6.96R / short +0.84R.
- **Testing A**: $+114.54, 102, +27.33R (+0.268R); peak +30.25R 15:55 → +27.33R; best `GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short` +48.51R (32), worst `NM-AR-AM-gapdown-capitulation-long` −16.65R (21); long −20.08R / short +47.41R.
- **Testing B**: $+21.07, 24, +4.64R (+0.193R); peak +5.40R 15:55 → +4.64R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` +2.21R (2), worst `SR-R10F-inplay-momentum-1100` −0.07R (1); long −0.07R / short +4.70R.
- **Testing C**: $+75.75, 33, +8.77R (+0.266R); peak +9.16R 15:55 → +8.77R; best `GEN-261027-04-VWAPatrge0-Gaplem2-FromOpenlem2-PM-SPYdn-t1s1-short` +3.28R (6), worst `ULT-22-wb4-wide-etf-long` −1.14R (4); long −0.46R / short +9.23R.
- **Testing D**: $−103.87, 49, −15.52R (−0.317R); peak +8.91R 12:00 → −15.52R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` +3.44R (7), worst `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` −19.16R (32); long −18.20R / short +2.68R.
- **Testing E**: $+142.18, 55, +22.06R (+0.401R); peak +23.05R 15:55 → +22.06R; best `GEN-261205-04-VolRatioge0p98-RVolDayle0p47-LAM-SPYltm0p5-holdtr-short` +13.82R (23), worst `GEN-261021-03-RSI5le34-Ret15mATRge0p12-DayRngVsPrevge1p2-LUNCH-SPYltm0p25-t05s1-short` −1.18R (1); long +0.87R / short +21.20R.
- **Testing F**: $+62.42, 24, +6.18R (+0.258R); peak +6.56R 15:55 → +6.18R; best `RW7-gapdn-bounce-early-short-FD` +4.08R (16), worst `GEN-261022-03-NewHOD-Ret15mATRge0p12-SMA20dge0p59-LATE-QQQdn-t05s1-short` −1.21R (1); long −0.79R / short +6.97R.
- **Gen**: $−236.14, 55, −52.58R (−0.956R); peak 0.00R → −52.58R (SHOCK-V V2 + −20R halt 10:04, automatic); all 55 lots `GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long` (09:50–10:01 longs); long −52.58R.
- **Graveyard**: $−174.60, 137, −12.68R (−0.093R); peak +15.97R 10:45 → −12.68R; best `GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short` +12.02R (14), worst `GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long` −16.84R (15); long −46.56R / short +33.88R.
- 9 non-Graveyard: 425 trades −2.91R (Testing A–H +49.67R, Gen −52.58R); longs −109.28R (177) / shorts +106.38R (248).
  Every Testing A–H account that finished green peaked at 15:55 (short books on a one-way day); D and G peaked 10:35–12:00 and
  slid on long lots.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates 81 lots: +34.86R (avg +0.430); MFE avg +1.18 / MAE −0.56; 31 reached +1R MFE and closed +1.95 vs MFE +2.32;
  14 never reached +0.25R (−12.25R). Exits: flattens 49 +51.28R, stops 28 −24.49R, targets 4 +8.07R.
  - GEN-261020-10 (A): 32 shorts, 26 reached +1R MFE, 0 never reached +0.25R, 29 flattened +52.03R, 3 stops −3.52R.
  - GEN-261020-09 (D): 32 longs, 3 reached +1R, 10 never reached +0.25R (−9.22R), 22 stops −17.47R.
  - One-big-day check (whole Live record; shrunk = n/(n+150)·avg + 150/(n+150)·(−0.10)): GEN-261020-10 227 tr / 11 days, avg
    +0.318, **w/o best day +0.121**, w/o top 2 +0.051, day t 2.18, today = 67% of its R (`1 day`), shrunk +0.152.
    GEN-261020-09 326 tr / 16 days, avg +0.185, **w/o best day −0.049**, day t 0.08, best day (11-13) 120% of R, shrunk +0.095 —
    leaves the card by rule (exbest_not_positive).
- Pile-ups: Gen `GEN-261021-02` 55 opening longs −52.58R (46 stops −52.89R); GY `GEN-261022-01` 15 longs −16.84R (all stopped);
  A `NM-AR-AM-gapdown-capitulation-long` 21 longs 10:50–10:53 −16.65R. Winners: E `GEN-261205-04` 23 shorts +13.82R (13 flattened
  +19.95R); GY `GEN-261027-08` 14 shorts +12.02R.
- Stacking (9 non-GY, same underlying + side, overlapping, other setup/account): 117 lots +29.30R (avg +0.250 vs all −0.007);
  worst HSY short 3 −3.40R, INTU short 2 −2.21R, HPQ short 2 −2.20R.
- Patterns: opposite_bursts_one_way_day (group), opening_burst_into_gap_fill_top (Gen), trend_day_flatten_carry (hold shorts),
  missed_sector_gapdown_continuation (Move Hunt).

## 2–4 New idea tested (CAPTURE; sector moves + gap-down days; ETB shorts): SECGAP-REJECT-SHORT — FAIL
Pre-registered (SECGAP_PREREG.md + sha256, commit 1c757223d4, pushed before scoring); secgap_bt.py → secgap_bt_out.txt. 2-year
screen (lab frames, 5-min, `lab_trades` t1s1, production + TOD costs), locked block never read (lib.months / lib.daily), sessions
< 12-10, point-in-time monthly sector map (L20 method), ETB-only (movehunt_1209 etb_universe, not point-in-time), earnings ±4 days
out. **Configs 1** (lineage N 4: SX1, SX2, SX4 + this → BAR90 t ≥ 1.50). Prior results cited: SX1 / SX2 / SX4 (REFUTED 12-09),
gap fades at the open (fail), RW7 live cousin.
- Class A (≥ 3 peers also gapped down vs SPY): **n 4,917 on 383 sessions, avg −0.075R, day t −5.87**, w/o best day −0.086,
  w/o top-2 days −0.095, best-day share 5%, positive months 4/21 (19%).
- SPY up-close −0.316 (n 2,270) / down-close +0.132 (n 2,647) — a bet on the day falling; TRAIN −0.092 / VALID −0.078 / LATE −0.045.
- A minus the lone-gap control +0.161 TRAIN / +0.077 VALID, but the control is tiny (n 81, −0.160): relative gap-downs almost
  never come alone, so "sector cluster" barely selects. Only GDX (+0.098, n 465) and XLI (+0.033) positive by sector.
- Verdict: FAIL on every gate; today's insurer / energy slide was the day's direction. Backlog `bdi-1210-secgap-reject-short`
  (parked, configs 1). Finalists 1, configs 1. No forward shadow, no arena suggestion.
- Lesson (third night running): IDXLOW (12-08), PMTURN (12-09) and SECGAP (12-10) all reduce to the day's direction — consistent with
  MOVEHUNT_1209 ("who moves is knowable at 09:50, which way is not"). The next CAPTURE idea needs a direction source that is not
  the index or the group (e.g. the C3-EARN earnings reaction once the owner rules on the blackout; the OD-D lead).

## 5 Decision
None needed. (Nothing passed; no gates / caps on proven setups proposed — STOP2 / GUARDRAILS; GEN-261020-09 leaves the card by rule.)

## Weekly KPI (BDI, week 12-07..; 4 sessions so far)

| Ideas tested | Passed research | Passed live |
|---|---|---|
| 4 (IGRS-1207, IDXLOW-DIP-LONG 1208 + L24 = 2 configs, PMTURN-1209, SECGAP-1210; 5 configs) | 0 | 0 |

Educational only — not financial advice.
