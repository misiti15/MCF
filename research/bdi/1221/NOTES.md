# BDI 2026-12-21 (Monday, full session; low-range holiday lull)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it,
Graveyard −120R; the per-setup stop counts open R); burst brake 30 / 10 min. **New from session 12-21:** FRIDAY-1218
(8 FOOTRACE-EXIT moves, 6 RETIRE-R3), ROT-B7, ORIGVAR-1218, GEN-WEEKLY-1220, GEN-FILL-1221 (9 new Gen-seat setups) — today's
account totals are not like for like with last week's. Ops (nightly): trade run hand-dispatched 09:23, the 09:50 bar was live
everywhere; 14:57–15:06 relay hand-over left no hole. Not redone here (read from research/owner_inbox/2026-12-21.md):
nightly loop 25df648275, consultant eb3a3c18dc (CARD-SHAPE-1221 FAIL), forward logs 2a5891a052 (WT1 failed).
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals as of the EOD (334 lots: 146 long +2.61R /
188 short −35.30R — matches the nightly loop). Group = top 10 of the docs/live/primary_candidates.json membership_log entry
with `after` 2026-12-18 (card asof 12-18, the list in force on 12-21; 9 shorts + 1 long).
Day type (09:50 SPY tag, mcf.report.c3score): **gap-up / 09:50 flat**. SIP 1-min: SPY gap +0.54%, −0.17% from its open at
09:50, open→close +0.03% (09:50 → close +0.20%); QQQ −0.70% at 09:50 (low −1.04% at 10:08) → −0.27% close; IWM −0.10% → +0.05%.
XLP −0.82% and XLY −0.50% open→close, XLE +1.00%. Range: SPY 0.70% (usual 1.5–1.9%), volume 0.73× the 10-day average.
Scripts = copies of research/bdi/1218 (date / inputs only) unless noted; ibx_bt.py is new. Scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 1/50 = 2% (+0.26R); TRADABLE 1/48 = 2% (+0.26R); earnings blackout 0/2 (VYLR, PFE)** vs 12-18 10% / 10%
  (+1.09R). The earnings file for 12-21 is marked incomplete.
  Catch: SFM long 10:05→11:05 (Testing D `CWT14-failbrk-orl-p10-long-WB5` +0.26R).
- Misses: no setup signalled 27, wrong side only 13 (9 lots −4.62R), traded outside the move 7, blackout 2.
- **What was known at the decision point:** the moves were small (median 0.95 daily ATR vs 1.15 on 12-18 and 1.04 on 12-17)
  and early: **37 of 50 were decided before 09:50** (23 of the 25 short moves at the 09:35 bar), i.e. inside the opening
  swings the owner anchor keeps us out of. Short side = an early fade of consumer staples / retail (BJ, HAS, CPAY, ELF, BBY,
  TGT, MKC, CLX, MO, EBAY, STZ, BBWI, CELH; XLP −0.52% at 09:50, extremes 10:05–11:00) on a gap-up open while energy rose
  (URA, CCJ, OKLO short moves were reversals of early pops). Long side: health care / pharma (MEDP, TEVA, ZTS, DHR, A, ISRG,
  PFE) and a few gap names (U +3.8% gap, ASTS +15.5% gap — both traded on the wrong side or outside the move).
  Only 13 decisions were at or after 09:50 (9 long): CSGP (14:25 → 15:53, +1.48 ATR, no setup), U, SFM (caught), NNN,
  A, DIS, EXEL, ASTS short, BSY / ADSK afternoon shorts.
- Precursors: the defensive-rotation theme recurs (12-07, 12-14, 12-21) but the sector lineage is spent (SECDIR-K6,
  SECPERSIST, SECGAP-1210 failed) and the opening drive held into 09:50 failed (mh-1209-od-b, 24 + 314 swarm configs). No new
  precursor test from the Move Hunt; tonight's idea (IBX-1221 below) targets the quiet-tape side instead.

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**13 lots, 2 of 10 members traded, all shorts; close −4.85R ($−36).** 8 members (index-down-gated shorts and the one long)
did not fire. GEN-261026-03 (Testing F, LUNCH new-low short) SYY 13:51 → stop −1.13R; GEN-261029-06 (Testing G, LATE short,
QQQltm0p3 gate) **12 shorts 14:01–14:27**: 3 stops −3.28R (FLY, MDA, WGS), 6 flattens at 15:55 −2.60R, 3 targets +2.15R →
−3.72R, latched on open R. Peak 0.00R (no position before 13:51), trough −4.85R at the close; range 4.85R (threshold 1.21R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| **09:50 → 14:44 (the swing)** | **−4.84** | +0.04 | −0.54 | **−2.00** | **−2.35** |
| 14:44 → 15:37 | +2.64 | −1.07 | +0.25 | 0.00 | +3.46 |
| 15:37 → 15:59 | −2.65 | −0.17 | +0.16 | 0.00 | −2.65 |

- Timeline (5-min, timeline_p.csv): flat 0 until 13:50; −1.46R at 14:19 (9 shorts open, net beta −7.7R per +1% SPY);
  −4.32R at 14:49 (12 open); −2.27R at 15:19; −3.09R at 15:49. Longs 0 all day. SPY −0.13..−0.17% from its open and QQQ
  −0.55..−0.63% throughout 13:30–15:37: **the index did not move** — the QQQ-below-open gate was met by the morning dip.
- Top names (swing leg): SYY (GEN-261026-03) −1.13R; MDA −0.69R, LRN −0.62R, FLY −0.55R, PRGS −0.48R (all GEN-261029-06).
- **Cause (one line):** a same-setup burst on a flat tape — GEN-261029-06's 12 LATE shorts in 26 min, entered as QQQ sat
  flat 0.6% below its open, were bad fills and stock-specific noise (−4.35R of the −4.84R leg; market +0.04R).
- What turned it: nothing index-driven — LRN / SEDG / CNXC / SWKS / PRGS dipped 14:44–15:37 (+3.77R from those five), then
  LRN / PRAX / SWKS / CRUS lifted into the 15:55 flatten (−3.12R).
- Swing type merged into `swing-burst-chase` (near-type: no index move into the burst; 12-04 GEN-261026-07 was the other
  near-type). **Leads: 0 new** — a burst cap or gate on one setup is a per-setup filter from a short sample / entry cap
  (STOP2, rule 26), and the 30 / 10-min burst brake already exists. QQQ-reclaim shape is already logged as L22.
- One-big-day check (rec.py → rec_out.txt; whole Live record, all accounts, identical signals once):
  - **GEN-261029-06** (G): 407 tr / 18 sessions, +45.79R, avg +0.113, w/o best day +0.065 (11-20 = 48%), w/o top 2 +0.046,
    day t +1.53, shrunk +0.055 (left tonight's card for NM-RWN5; consultant flagged it as the only C3-BAR2 shape).
  - **GEN-261026-03** (F): 58 tr / 15 sessions, +20.28R, avg +0.350, w/o best day +0.132 (12-11 = 67%, `1 day`), w/o top 2
    +0.011, day t −0.06, shrunk +0.025.
  - CWT14-failbrk-orl-p10-long-WB5 (D, +8.74R today): 448 tr / 21 sessions, +7.06R, avg +0.016, **w/o best day −0.004 (today
    = 124%, `1 day`)**, w/o top 2 −0.029, day t −1.23, shrunk −0.013.
  - GEN-261020-09 MID long (D, +2.12R): 365 tr / 20 sessions, +76.39R, w/o best day +0.013 (11-13 = 95%, `1 day`), day t +0.43.
  - GEN-261205-03 OPEN BearDiv short (E, −5.32R): 27 tr / 5 sessions, −6.00R, w/o best day −0.503, day t −1.48.
  - RW7-gapdn-bounce-early-short-FD (F, −3.63R; RW7-REEVAL open): 1,356 tr / 48 sessions, −27.86R, w/o best day −0.052, day t −1.66.
  - ST1-ordn-long-pm-t05s1-FD (G, +2.29R): 123 tr / 38 sessions, −11.95R, w/o best day −0.150, day t −1.22.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L24 shorts at the index low:** no A-state minute (SPY's low since 09:50 −0.40% from open at 12:17, after the window);
  other 10:30–11:30 shorts n 34 −0.132 (GY n 53 −0.209). Running unchanged **3 sessions, n 38, −0.530R, day t −2.29**
  (bar ≥ 8 sessions, n ≥ 150, ≤ −0.10R, t ≤ −2.0) — still the best-signed lead.
- L22 (QQQ morning-low reclaim): TURN (QQQ low −0.93%) but 0 A lots; running 3 sessions, n 134, +0.142, t 1.40 (wrong sign).
- L3: not qualifying (SPY −0.24%, IWM −0.25% at 10:00); running 8 sessions, n 629, −0.070, t 0.43.
- L6 counter-index: counter shorts n 23 +0.093 vs others −0.112 (counter minus others +0.205, the wrong sign) → running
  29 sessions, n 10,298, −0.234, t −1.40.
- L15 15:30 close of short losers ≤ −2%: −1.64R on 23 lots (10 better; Testing H +0.24R on 2).
- L20 (losing sectors IGV / SMH at 15:00): delta +1.60R on 18 lots (67% better; Testing H +0.19R) → running 12 sessions,
  n 224, −0.020, t −1.19.
- L21 stack lots: 4 lots +0.471 vs others −0.030 (0th pct of null) → running 13 sessions, n 151, −0.112, t 0.25.
- L1 class B only (n 4 +0.272); L2 / L19 no trigger. WMTU (closed FAIL 12-17, log kept): **first qualifying weak morning**
  (QQQ −0.70% at 09:50, low −0.93%; T 12:45) — 162 longs after T avg −0.059R, the failing sign again.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; gap-up / 09:50 flat day)
- **Testing H**: $−16.76, 29 trades, −3.86R (avg −0.133R); peak +0.55R 12:00; best `ST3-rsi5up-short-pm-t1s1-FD` +0.17R (1), worst `RW3-gapdn-rsi5pop-flowsell-short-FD` −2.20R (8, latched); long −1.10R (ULT-05 13 time stops) / short −2.76R.
- **Testing G**: $+37.06, 29, −1.02R (−0.035R); peak +4.49R 12:50; best `ST1-ordn-long-pm-t05s1-FD` +2.29R (10), worst `GEN-261029-06-…-LATE-QQQltm0p3-t1s1-short` −3.72R (12, latched); long +0.91R / short −1.93R.
- **Testing A**: $−13.70, 11, −1.94R (−0.177R); peak +2.34R 12:20; best `NM-MF3-qqqdn-gapdn-FD` +1.45R (4), worst `GEN-261205-19-…-MID-SPYltm0p25-t1s1-short` −1.35R (2); long −2.04R / short +0.10R.
- **Testing B**: $+23.89, 25, +2.45R (+0.098R); peak +6.07R 14:55; best `GEN-261221-13-…-AM-SPYdn-t1s1-short` +1.39R (1; new today), worst `L3-gap-slope-rsi5hi-FD-WB4` −1.12R (1); long +0.57R / short +1.88R.
- **Testing C**: $+6.84, 17, +0.05R (+0.003R); peak +1.69R 15:50; best `RW6-ns2-up3-short-FD` +1.25R (3), worst `GEN-261205-14-…-AM-BRvwgt0p6-t1s1-short` −2.55R (5, latched); long +0.58R / short −0.52R.
- **Testing D**: $+190.98, 52, **+11.75R** (+0.226R); peak +12.33R 15:55; best `CWT14-failbrk-orl-p10-long-WB5` +8.74R (30; 24 targets), worst `MF3-open-flowsell-rsi5hi-WB2` −0.86R (4); long +11.32R / short +0.43R.
- **Testing E**: $−8.78, 18, −5.70R (−0.316R); peak 0.00R (never green); best `GEN-261205-20-…-LAM-BRopgt0p5-holdtr-long` +0.46R (4), worst `GEN-261205-03-BearDiv-…-OPEN-BRvwlt0p3-hold-short` −5.32R (6, latched); long −0.38R / short −5.32R.
- **Testing F**: $−44.00, 30, −6.11R (−0.204R); peak 0.00R (never green); best `RW6-ns2-up3-short-FD-WB2` +1.28R (3), worst `RW7-gapdn-bounce-early-short-FD` −3.63R (6, latched; 50 blocked, corrected what-if saved −14.2R); long −2.48R / short −3.63R.
- **Gen**: $−2.77, 6, −0.08R (−0.013R); peak +3.43R 14:45; best `GEN-261021-04-NewHOD-…-LAM-QQQltm0p6-hold-short` +0.88R (1), worst `GEN-261204-02-VWAPxUp-…-LAM-BRopgt0p5-holdtr-long` −0.71R (2); long −0.71R / short +0.63R.
- **Graveyard**: $−48.11, 117, −28.22R (−0.241R); peak +16.63R 12:10 → close −28.22R; best `GEN-261022-01-ORBfailUp-…-AM-SPYdn-hold-long` +1.57R (8), worst `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` −4.30R (8); long −4.06R / short −24.16R.
- 9 non-Graveyard: 217 trades −4.46R; longs +6.67R (116) / shorts −11.13R (101). Testing A–H −4.38R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 13 lots −4.85R; MFE avg +0.33 / MAE −0.64; 0 reached +1R; 5 never +0.25R (−5.15R); exits flatten 6 −2.60R,
  stop 4 −4.40R, target 3 +2.15R.
- Contenders: Testing D CWT14-WB5 30 lots +8.74R (24 targets +7.91R, MFE +0.35 / MAE −0.29 — a quiet-tape scalp book);
  GEN-261020-09 11 lots +2.12R (3 reached +1R, closed +1.22 vs MFE +1.64). Testing G ST1-FD 10 lots +2.29R (7 targets).
- Pile-ups: Testing E GEN-261205-03 OPEN BearDiv 6 shorts −5.32R (4 stops); GY RW5-heat30-RQa-1230 8 −4.30R, MF1-945 3 −3.90R
  (1 lot reached +1.53R MFE then closed −1.29R).
- Stacking (9 non-GY, same underlying + side, overlapping): 59 lots +0.65R (avg +0.011 vs all −0.021); worst EVRG short 3
  −3.35R, ANT short 3 −3.18R, WELL short 2 −2.58R; vol ETF longs VXX / UVXY 6 lots −1.50R.
- Patterns: late_short_burst_on_flat_tape (group), shorts_on_low_range_lull (all), missed_early_defensive_fade_before_0950
  (Move Hunt).

## 2–4 New idea tested (COVERAGE quiet days + CAPTURE late-morning moves): IBX-1221 narrow first hour → range extension
Source: backlog `wi-ib-narrow-extension` (idea, configs 0; web-ideas sweep 10-07). Why tonight: a 0.70%-range lull on
which the short-heavy candidate book lost and the Move Hunt caught 2%; the queue's concrete rows are done, guarded (RISK1)
or infrastructure / owner items. Pre-registered (IBX_PREREG.md + sha256, pushed in 40f81c2452 before scoring);
ibx_bt.py → ibx_bt_out.txt. Rule: first-hour range (09:30–10:30, `dist_hod_atr` + `dist_lod_atr` at the 10:30 bar)
≤ 0.40 daily ATR; trade the FIRST close ≥ 0.05 ATR beyond it, 10:35–13:00, on the VWAP side (shorts only in ETB names),
adv20 ≥ $95M, ≤ 10 per session, t1s1. Engine: 2-year screen (Setup Generator panel, month by month; production + TOD costs;
earnings blackout removed); locked block never loaded. **Configs 1**; lineage = ORB family (~1,950 configs) → day t bar
3.50. Priors AGAINST cited: t2-orb15, orb5, t1-orb-exits, bdi-tg-orb20-a, bdi-rdt-r01-orb30 / r18 / r19, cwt-a-a4,
mh-1209-od-b. One run, no fixes.
- **n 4,641 on 465 sessions, avg −0.080R, day t −3.75**; TRAIN −0.120 (n 2,321) / VALID −0.041 (n 2,320); excess vs random
  same-minute same-side trades −0.016 / +0.035; w/o best day −0.082 (best 2026-10-26 +9.8R = 1%); w/o top-2 −0.085;
  positive months 5/23 (22%).
- Sides (descriptive): long n 2,622 −0.095 (day t −4.16); short n 2,019 −0.061 (t −1.72; excess +0.040 / +0.023 but
  below costs).
- Regime (whole-day label = hindsight): up −0.007 (long +0.142 / short −0.306), flat **−0.167**, down −0.067 (long −0.306 /
  short +0.152) — it only works when the day trends the same way, i.e. it is an index bet.
- **Quiet sessions (SPY's own first hour ≤ 0.40 ATR): −0.102 (n 2,120 / 212 sessions) vs −0.062 on the others** — the
  mechanism fails exactly where it was aimed. holdtr on the same entries −0.112.
- Verdict: FAIL on every line; avg ≤ −0.05 with t ≤ −2 = "really bad" under the 11-19 admission rule → no arena suggestion.
  Backlog `wi-ib-narrow-extension` → parked (configs 1); hypotheses.jsonl `bdi1221-IBX` closed. No forward log.
- Finalists 1, configs 1.
- Lesson: on a quiet tape a balanced first hour stays balanced — the first break of a narrow range fails (−0.10R after
  costs), and the earlier quiet-tape FADES failed too (ex30-XS4 −0.04..−0.12, ex30-TM2 −0.09..−0.12). On lull days neither
  continuation nor reversion clears costs inside the small ranges; the quiet-day coverage gap is a "trade less" problem,
  which belongs to the existing rules (−2R stop, burst brake), not a new setup.

## 5 Decision
None needed. No lead reached its bar (L24 still 3 of 8 sessions); no gates / caps on live setups (STOP2 / GUARDRAILS);
no day-type switch for the lull (rule 26; prior QDAY result parked, qr1-1104-opening-range-trend-day-flag).

Today's win: Testing D +11.75R ($+191) — CWT14-failbrk-orl-p10-long-WB5 +8.74R on 30 trades (24 targets) and GEN-261020-09
+2.12R on a 0.70%-range tape — and the −2R per-setup stop saved R overall (corrected what-if −10.4R in Testing A–H, −14.2R in
Testing F alone; nightly). Caveat: CWT14-WB5's whole record is flat without today (w/o best day −0.004).

Educational only — not financial advice.
