# BDI 2026-12-16 (Wednesday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it);
burst brake 30 / 10 min; from 12-15: GENMOVE-1214, ROT-B6, OPS-POLL-A1214, GEN-BATCH-10. No new rule change on 12-16.
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals as of the nightly loop (768 lots, matches it).
Group = top 10 of the docs/live/primary_candidates.json membership_log entry with `after` 2026-12-15 (the list in force on
12-16; card generated 12-15 17:11 ET; 9 shorts + 1 long). Day type (09:50 SPY tag, mcf.report.c3score): **gap-up / 09:50 down**.
SPY gap +0.48%, −0.26% from its open at 10:00, low −0.46% 11:10, high +1.03% 15:20, close +0.72% (1-min, % from the 09:30
open); QQQ low −1.01% 11:10, close +0.70%. Market Compass (nightly): DOWN 10:00 → mixed 12:00 → UP 13:45.
Scripts = copies of research/bdi/1215 (date / inputs only) unless noted; gdgu_bt.py and fwd_gdgu.py are new (harness =
1215 rsfade_bt.py). Scratch inputs removed. Compass 2.0 (running separately) and Workbench WB-TOP25-1216 not touched.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 3/50 = 6% (+1.61R); TRADABLE 3/44 = 7% (+1.61R); earnings blackout 0/6 (JBL, NDSN, HEI, ORCL, BB, ABVX)**
  vs 12-15 10% / 10% (+1.54R).
  Catches: TRMB long (Testing B BEG-GNG-gap-and-go-long +1.01R), MNST / MO long (Graveyard CWT14-failbrk-pdl-p10-lowvol-long-WB3
  +0.19 / +0.41R).
- Misses: no setup signalled 25, traded outside the move 8, wrong side only 8 (4 lots −2.96R), blackout 6.
  Moves small again (top long ORKA 1.95 ATR; top short NOC 2.37 ATR, the rest ≤ 1.62 ATR).
- **What was known at the decision point:**
  - **Gap-down names on a gap-up tape (10 of the top-25 longs: UNH, SBAC, ABBV, THC, GILD, HUM, PEG, MOH, DVA, REGN):**
    gapped −0.8..−3.2% while SPY gapped +0.48%; 8 of 10 decided 09:35–09:45, extremes ~10:40–11:05 (1.05–1.41 ATR). Mostly
    healthcare / REITs / utilities. Known at 09:50: own gap down, trading back above its own open. Tested tonight as
    GDGU-1216 (section 2–4): FAIL.
  - **Defense shorts (NOC 2.37 ATR from 14:00, KTOS, LHX, RTX, KRMN; HEI in blackout):** sector move, decided 09:35–09:45
    (NOC 14:00). Sector-direction persistence failed 3 times (SECDIR-K6 11-30, SECPERSIST 12-01, SECGAP 12-10) — not re-tested.
  - Wrong side: EXEL −1.28R, DHR −1.07R (shorts of names that rallied), SFM −0.96R.

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**Verified: close −5.24R ($−40) on 33 lots, 21 long / 12 short** (5 of 10 members traded: GEN-261022-02 Testing C −3.35R / 21,
GEN-261021-01 Testing E −2.03R / 7, GEN-261023-06 Testing E −2.19R / 2, GEN-261028-06 Testing D +2.59R / 2, GEN-261026-03
Testing F −0.25R / 1). Peak +1.32R 11:26, trough −7.11R 14:10; range 8.43R (threshold 2.11R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 11:26 (build) | +1.32 | — | — | — | (SPY −0.25% → −0.30%; 7 shorts open) |
| **11:26 → 14:10 (give-back)** | **−8.43** | **−7.64** | −0.08 | +0.20 | −0.91 |
| inside: 11:26 → 12:07 | −7.46 | −3.94 | −0.33 | −0.31 | −2.88 (BE, TRU, SSNC, UNM, SNDK) |
| inside: 13:02 → 14:10 | −3.64 | −3.82 | −0.10 | +0.34 | −0.06 |
| 14:10 → 15:11 | +5.33 | +3.26 | +0.25 | −1.23 | +3.05 |
| 15:11 → 15:59 | −3.46 | −0.01 | −0.98 | 0.00 | −2.46 (VKTX, ARMK, SOXS, INCY, ZBH — GEN-261022-02 longs) |

- **5-min timeline:** 7 shorts (GEN-261021-01 / GEN-261023-06 LAM) open into SPY's 11:10 low; from 11:26 SPY climbs −0.30% →
  +0.26% (12:07) → +0.98% (14:10): net beta only −2.7R per +1% SPY, but four stops (BE, TRU, SSNC, UNM) −4.6R. At 14:00
  GEN-261022-02 (Testing C, the only long member) buys 7 inverse ETFs (SDS / SPXU / SPXS / SOXS …) plus stock longs: net beta
  −16.4R per +1% SPY — a market short on a confirmed-UP Compass day; 14:10–15:11 +5.33R on a small SPY dip, then 15:11–15:59
  −3.46R as its stock longs (VKTX −1.43R, ARMK −0.87R) faded; flatten −5.24R.
- **Top 5 names into the give-back (11:26→14:10):** BE −1.37R and SNDK −0.98R (GEN-261023-06-…-LAM-SPYltm0p25-t1s05-short),
  TRU −1.15R, SSNC −1.10R, UNM −0.98R (GEN-261021-01-BearDiv-…-LAM-SPYltm0p25-t1s1-short); by setup GEN-261021-01 −4.00R,
  GEN-261023-06 −2.35R, GEN-261022-02 −2.05R.
- **Cause (one line):** market direction — a short-tilted book gave back 91% of its 11:26–14:10 leg (−7.64R of −8.43R) as SPY
  rose from its 11:10 low to +0.98%; the 14:00 inverse-ETF longs kept the book net short into the up afternoon.
- **What turned it:** the index — SPY's 11:10 low held and it trended up into 15:20; no stock news on the top names.
- **Swing types merged:** `swing-short-book-index-ride` (5th example, the give-back side on an up day). Inverse-ETF longs at 14:00 =
  the INV-CLOSE decision's evidence (open, 12-07). **Leads: 0 new from 0b** (turning it into a rule is a day-type switch —
  rule 26; Compass 2.0 covers it).
- One-big-day check (whole Live record, rec.py → rec_out.txt; identical signals once):
  - **GEN-261021-01** (E): 50 tr / 13 sessions, +10.45R, avg +0.209, w/o best day +0.145 (12-04 = 45%), w/o top 2 +0.051,
    day t −0.20, shrunk −0.023.
  - **GEN-261022-02** (C): 53 tr / 6 sessions, +0.17R, avg +0.003, **w/o best day −0.119 (12-08 > 100%, `1 day`)**, w/o top 2
    −0.199, day t 0.62, shrunk −0.073.
  - ULT-05-withgap-cont-long (H, latched ~10:35): 626 tr / 15 sessions, −21.32R, avg −0.034, w/o best day −0.057, day t −0.10.

### Forward tallies (forward.csv; running numbers refreshed by fwd_refresh.py)
- **L24 shorts at the index low (10:30–11:30):** no A-state minute today (SPY's low since 09:50 was only −0.21% below its 09:50
  level); other 10:30–11:30 shorts n 81 −0.419. Running unchanged **3 sessions, n 38, −0.530R, day t −2.29** (bar: ≥ 8
  sessions, n ≥ 150, ≤ −0.10R, day t ≤ −2.0) — still the best-signed lead.
- L22 (QQQ morning low reclaim, TURN day): A n 9 +0.408 vs rest-of-day shorts −0.315 (+0.723, the falsifying sign). Running
  3 sessions, n 134, +0.142, t 1.40.
- L6 counter-index: counter n 149 +0.427 vs others −0.073 (+0.500, falsifying sign). Running 26 sessions, n 9,735, −0.222R, t −1.02.
- L15 15:30 close of short losers ≤ −2%: +0.36R on 7 lots (5 better; Testing H 2 lots +0.33R).
- L21 stack lots: 9 lots +0.192 vs others +0.007 (null 55th pct). Running n 127, −0.118R, t 0.32.
- L20 (no losing sector), L19 / L2 (no trigger), L3 (not qualifying), L1 (class B only n 8): no signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; gap-up / 09:50 down day)
- **Testing H**: $−133.22, 53 trades, −7.70R (avg −0.145R); peak +1.14R 10:25; best `L3-gap-slope-fromopen-FD` +5.03R (11), worst `ULT-05-withgap-cont-long` −7.57R (21; −2R open-R latch ~10:35, 91 blocked signals corrected +66.7R per the nightly); long −7.83R / short +0.14R.
- **Testing G**: $+150.92, 79, +30.21R (+0.382R); peak +42.01R 15:20; best `GEN-261023-07-…-LUNCH-BRvwgt0p7-hold-long` +31.37R (75; record a one-day record per the consultant), worst `NM-HL-T75-pm-long` −1.69R (2); long +30.46R / short −0.25R.
- **Testing A**: $−189.31, 53, −25.13R (−0.474R); peak +0.00R 09:35; best `ST7-rsi50dn-long-pm-t1s1-FD` +1.63R (2), worst `GEN-261205-19-…-MID-SPYltm0p25-t1s1-short` −11.10R (12; 2-session record −0.30R); long −10.17R / short −14.96R.
- **Testing B**: $−21.48, 41, −10.31R (−0.252R); peak +0.64R 11:35; best `ST7Q-rsi50dn-qqqbelowvwap-long-t1s1-FD` +1.63R (2), worst `GEN-261205-21-…-LATE-BRopgt0p65-t05s1-long` −5.40R (20); long −2.77R / short −7.55R.
- **Testing C**: $−45.41, 78, −7.03R (−0.090R); peak +0.81R 10:20; best `GEN-261023-02-…-PM-BRopgt0p65-hold-long` +1.85R (18), worst `ST6-volspikeup-short-mid-t1s1-FD` −4.28R (4); long +0.07R / short −7.10R.
- **Testing D**: $+109.13, 49, +18.16R (+0.371R); peak +21.38R 15:35; best `GEN-261020-09-…-MID-QQQltm0p3-holdtr-long` +17.83R (14), worst `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` −4.29R (8); long +20.98R / short −2.82R.
- **Testing E**: $−27.32, 93, −2.86R (−0.031R); peak +0.31R 10:20; best `GEN-261026-09-…-LATE-BRvwgt0p6-t05s05-long` +10.10R (11; record 19 tr, today 133%, `1 day`), worst `GEN-261023-09-ORBfailDn-…-LATE-BRvwgt0p7-holdtr-short` −7.85R (32); long +10.53R / short −13.39R.
- **Testing F**: $−30.35, 21, −6.04R (−0.287R); peak +0.30R 10:40; best `GEN-261023-10-…-LUNCH-BRvwlt0p4-hold-long` +1.06R (1), worst `RW7-gapdn-bounce-early-short-FD` −4.52R (10); long +1.98R / short −8.02R.
- **Gen**: $+93.71, 108, +16.30R (+0.151R); peak +36.39R 14:10; no halt (after 5 halted sessions); best `GEN-261204-01-UpWick…-LAM-BRoplt0p35-hold-long` +21.57R (7; record 11 tr / 3 sessions, today 99%, `1 day`), worst `GEN-261125-07-…-LUNCH-QQQltm0p6-holdtr-short` −5.65R (6); long +24.76R / short −8.46R.
- **Graveyard**: $+221.77, 193, +12.74R (+0.066R); peak +16.40R 15:55; best `GEN-261019-06-VWAPxUp-…-PM-SPYgt0p5-holdtr-long` +10.21R (39), worst `GEN-261027-08-ORBfailDn-…-LUNCH-QQQltm0p6-hold-short` −5.89R (7); long +24.53R / short −11.78R.
- 9 non-Graveyard: 575 trades +5.60R; longs +68.01R (391) / shorts −62.41R (184).

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 33 lots −5.24R (avg −0.159); MFE avg +0.40 / MAE −0.56; only 2 reached +1R MFE (closed +1.29 vs +1.47); 14 never
  reached +0.25R (−8.22R). Exits: stops 10 −10.40R, targets 11 +4.38R, flattens 12 +0.78R. GEN-261022-02: 21 lots, 0 reached +1R.
- Give-back: Testing G GEN-261023-07 32 lots reached +1R MFE, closed +1.34 vs MFE +1.77 (account peak +42.01R 15:20 → +30.21R);
  Testing D GEN-261020-09 12 lots closed +1.50 vs +1.95.
- Pile-up: Testing A GEN-261205-19 MID shorts 12 lots −11.10R (11 stops) as SPY rose off 11:10; Testing E GEN-261023-09
  ORBfailDn LATE shorts 32 lots −7.85R (7 stops; its 14:00 burst braked per the nightly). Gates on these = STOP2 / rule 26 — noted, not tested.
- Stacking (9 non-GY, same underlying + side, overlapping): 234 lots +12.21R (avg +0.052 vs all +0.010); worst WCN short 5
  −5.63R, **SOXS long 6 −4.94R and MSTZ long 3 −3.25R (inverse ETFs stacked long on an up day)**, AAOI short 5 −4.86R.
- Patterns: short_book_give_back_on_up_day_plus_inverse_etf_longs (group), midday_short_stopouts_on_rally (A),
  gap_down_on_gap_up_tape_reversal_uncaught (Move Hunt).

## 2–4 New idea tested (COVERAGE + CAPTURE, tonight's Move Hunt): GDGU-1216 — FAIL
Queue order: `mech-gapup-movehunt` was run 12-14 (GUFAIL-1214); `mech-0935-harness` / `mech-etb-universe` are infrastructure;
`scout-1205-premkt-rvol-inplay-950` needs pre-market bars (not built). Pre-registered (GDGU_PREREG.md + sha256, pushed in
3df199c880 before scoring); gdgu_bt.py → gdgu_bt_out.txt. On SPY gap-up sessions (gap ≥ +0.25%), buy adv20 ≥ $95M names that
gapped ≤ −0.75% and at the 09:50 bar are above their own open but below the prior close; long holdtr. Engine: 2-year screen
(Setup Generator panel, workers 1; production + TOD costs; earnings blackout removed; locked block never read). **Configs 1**
(new family; lineage N 1 → BAR90 day t ≥ 1.35). Prior results cited: GUFAIL-1214, RSFADE-1215, RSHOD-1211, BEG-04. One run, no fixes.
- **n 4,544 on 148 of 148 gap-up sessions, avg −0.156R, day t −4.26**; TRAIN −0.245 (n 1,560) / VALID −0.109 (n 2,984); excess
  vs random same-minute longs −0.117 / −0.033; w/o best day −0.176 (2026-08-03 +87.4R = 12%); w/o top-2 −0.197; positive months
  6/23 (26%). Regime up −0.097 / flat −0.210 / down −0.150; stock gap −0.75..−2% −0.182 vs ≤ −2% −0.094.
- Mechanism check (descriptive, same stock rule on non-gap-up sessions): n 26,451, avg −0.059, day t −4.80 — the gap-up tape made
  it worse, not better: "out of step with the tape" is falsified.
- Verdict: FAIL on every line; "really bad" under the 11-19 admission rule (avg ≤ −0.05 and t ≤ −2) → no arena suggestion.
  Backlog `bdi-1216-gdgu-gapdown-on-gapup-tape-long` (parked, configs 1). Forward shadow (fwd_gdgu.py) logged only the in-sample
  source day (12-16 n 176, avg +0.586 — the one day it looked like a capture) and is closed.
- Finalists 1, configs 1.
- Lesson: today's gap-down reversals were a one-day sector rotation (healthcare / REITs / staples bid as the market climbed);
  over two years, a gap-down name already above its open at 09:50 does worse than a random long at the same minute. Seven nights,
  seven condition sources; the reliable winners in the arena tonight were the GEN long setups (GEN-261023-07, GEN-261020-09,
  GEN-261204-01) whose records are still carried by one day — Compass 2.0 is scoring two of them as on/off cases.

## 5 Decision
None needed. Nothing passed; L24 is still the best-signed lead (3 of 8 sessions). No gates / caps on proven setups proposed
(STOP2 / GUARDRAILS); no day-type switch proposed (Compass 2.0 covers it).

## Week to date (BDI, week 12-14..)
| Ideas tested | Passed research | Passed live |
|---|---|---|
| 3 (GUFAIL-1214, RSFADE-1215, GDGU-1216; 1 config each) | 0 | 0 |

Today's win: on the up day the arena's long side delivered — longs +68.0R across the 9 non-Graveyard accounts, Testing G
+30.21R (GEN-261023-07 +31.37R) and Testing D +18.16R (GEN-261020-09 +17.83R) — and Gen ended its run of 5 halted sessions
with +16.30R.

Educational only — not financial advice.
