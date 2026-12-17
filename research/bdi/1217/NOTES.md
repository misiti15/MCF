# BDI 2026-12-17 (Thursday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; Gen keeps it);
burst brake 30 / 10 min; from 12-15: GENMOVE-1214, ROT-B6, OPS-POLL-A1214, GEN-BATCH-10. No new rule change on 12-17.
Ops note (nightly): polls started 09:53, the 09:50 bar was missed — today's entries are late by design, not a setup change.
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals as of the EOD reports (990 lots, 748 long
+52.51R / 242 short −123.92R — matches the nightly loop). Group = top 10 of the docs/live/primary_candidates.json
membership_log entry with `after` 2026-12-16 (list in force on 12-17; read from the default branch, card generated 12-16).
Day type (09:50 SPY tag, mcf.report.c3score): **gap-up / 09:50 up**. SIP 1-min: SPY 12-16 close 696.15 → open 704.91
(gap +1.26%), 09:50 710.09 (+0.73% from open), never traded below its open, close 719.14 (+2.01% from open, +3.30% vs
12-16). The nightly quoted gap +0.69% / +1.43% at 09:50 / close +2.72% from its own source; same shape (trend-up day).
QQQ +2.45% open→close, IWM +1.72%. Scripts = copies of research/bdi/1216 (date / inputs only) unless noted;
wmtu_bt.py and fwd_wmtu.py are new. Scratch inputs removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 4/50 = 8% (+5.45R); TRADABLE 4/43 = 9% (+5.45R); earnings blackout 0/7 (KMX, JBL, CTAS, FDS, NDSN …)**
  vs 12-16 6% / 7% (+1.61R).
  Catches: CARR long 10:35→12:04 (Testing A / C / D / H, Gen, GY; +8.24R from 9 setups — GEN-261125-05 +4.62R in Gen / Testing A, GEN-261204-05 +2.06R, GEN-261021-09 +1.51R, CWT05 flush longs), MRNA long (Gen GEN-POD1022-03, Testing D SR-R9F; −1.86R —
  right direction, still lost), CARR short 10:10→10:35 (Testing D GEN-261029-09, −1.08R), TRMB short (Testing B
  GEN-261205-24, +0.15R).
- Misses: no setup signalled 18, traded outside the move 10, wrong side only 11 (17 lots −12.86R in all; MRNA shorts 5 lots
  −5.65R, LYV −2.66R), blackout 7.
- **What was known at the decision point:** an index trend day spreads the move across the whole tape — the top long
  moves were small (after KMX 3.56 ATR in blackout and H 2.54 ATR: MRNA 2.13, the rest ≤ 1.37 ATR). 23 of the top-25 longs
  were decided 09:35–09:50, extremes mostly 10:15–11:15: the opening drive (C3-MECH category, entries still ≥ 09:50 —
  and today the first poll was 09:53). Healthcare again in the list (DVA, CNC, UNH, ELV) — 2nd day of the 12-16 rotation.
  Shorts: SYY 2.71 ATR (09:35, +11% gap faded — before the anchor), MRNA 13:15 after its +18.7% gap.
- No new precursor tested from the Move Hunt (the opening-drive harness `mech-0935-harness` is infrastructure, still queued).

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**Tiny today: 3 lots.** Only GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short (Testing F)
traded: SPOT, RL, IT shorts 12:47–12:57, all stopped (its −2R latch closed the day). **Close −3.34R ($−18)**; peak +0.05R
12:47, trough −3.34R 15:36; range 3.38R (threshold 0.85R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 12:47 | +0.05 | 0.00 | 0.00 | +0.05 | 0.00 |
| **12:47 → 15:36 (the swing)** | **−3.38** | −0.25 | +0.21 | −0.43 | **−2.91** |
| inside: 12:47 → 13:33 | −2.35 | −0.32 | +0.14 | −0.43 | −1.74 |
| inside: 13:33 → 14:06 | +1.03 | +0.31 | +0.16 | 0.00 | +0.56 |
| inside: 14:06 → 15:59 | −2.07 | −0.25 | −0.09 | 0.00 | −1.73 |

- 5-min timeline: no group lot open until 12:47 (SPY +1.54% from open); three shorts in 10 minutes with net beta only
  −1.4R per +1% SPY; SPY ground up +1.54% → +1.89% into the close.
- Top names into the swing: IT −1.14R, SPOT −1.13R, RL −1.11R (all GEN-261026-03, Testing F).
- **Cause (one line):** setup-day mismatch carried by the names — lunch new-low shorts on a trend-up day; each name kept
  rising with the tape (stock-specific −2.91R of −3.38R; the market part is small only because three lots carry little beta).
- What turned it: nothing turned it — no reversal; SPY never dipped below its open.
- Swing type merged into `swing-short-book-index-ride` (6th example, tiny). **Leads: 0 new** — a rule here would be a
  day-type switch or a per-setup filter from a short sample (rule 26 / STOP2).
- One-big-day check (rec.py → rec_out.txt; whole Live record, identical signals once):
  - **GEN-261026-03** (F): 56 tr / 13 sessions, +22.61R, avg +0.404, w/o best day +0.187 (12-11 = 60%), w/o top 2 +0.068,
    day t +0.63, shrunk +0.037.
  - GEN-261023-07 LUNCH long (G, −8.61R today): 285 tr / 17 sessions, avg +0.270, **w/o best day −0.058 (11-25 = 118%, `1 day`)**,
    w/o top 2 −0.279, day t −0.64, shrunk +0.143.
  - GEN-261205-07 OPEN long (C, +19.36R): first session — 34 tr, 100% of its record (`1 day`), no verdict.
  - GEN-261029-01-…-WB1 (B, +14.33R): 118 tr / 4 sessions, −26.78R, w/o best day −0.642, day t −1.81.
  - GEN-261125-05 (Gen, −11.24R): 173 tr / 4 sessions, avg +0.044, w/o best day −0.302 (12-03 = 433%).
  - RW7-gapdn-bounce-early-short-FD (F, −7.94R): 1,347 tr / 46 sessions, avg −0.015, w/o best day −0.047, day t −1.22.
  - GEN-261027-03-…-WB1 (E, −6.80R): 14 tr / 2 sessions, −10.10R.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L24 shorts at the index low:** no A-state minute (SPY's low since 09:50 was +0.66% from open, 09:54); other 10:30–11:30
  shorts n 47 −0.387 (GY n 63 −0.820). Running unchanged **3 sessions, n 38, −0.530R, day t −2.29** (bar ≥ 8 sessions,
  n ≥ 150, ≤ −0.10R, t ≤ −2.0) — still the best-signed lead.
- L22 (QQQ morning-low reclaim): no turn (QQQ never below +0.94%); running 3 sessions, n 134, +0.142, t 1.40.
- L3 qualifying (SPY +0.84%, IWM +0.79% at 10:00; cut 12:15): after − before +1.83 (n 46; before n 45 −0.824) →
  running 7 sessions, n 579, −0.127, t 0.18.
- L6 counter-index: counter shorts n 242 −0.512 vs others +0.070 (−0.582, the predicted sign) → running 27 sessions,
  n 9,977, −0.229, t −1.27.
- L15 15:30 close of short losers ≤ −2%: −0.80R on 4 lots (1 better; Testing H 0 lots).
- L20 (no losing sector): delta +3.23R on 23 lots (65% better) → running 10 sessions, n 201, −0.019, t −0.94.
- L21 stack lots: 5 lots −0.415 vs others −0.034 (97th pct of null) → running 11 sessions, n 132, −0.130, t −0.00.
- L19 / L2 no trigger; L1 class B only n 2.
- New: WMTU forward log (fwd_wmtu.py) — 12-17 not a weak morning.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; gap-up / 09:50 up day)
- **Testing H**: $−35.56, 34 trades, −5.13R (avg −0.151R); peak +2.57R 10:55; best `ULT-05-withgap-cont-long` +0.58R (17), worst `GEN-261028-05-…-LAM-QQQgt0p6-holdtr-long` −2.50R (3, inverse-ETF longs); long −1.59R / short −3.53R.
- **Testing G**: $−58.89, 33, −13.24R (−0.401R); peak +0.81R 10:55; best `ST1-ordn-long-pm-t05s1-FD` +0.58R (1), worst `GEN-261023-07-…-LUNCH-BRvwgt0p7-hold-long` −8.61R (24); long −9.99R / short −3.25R.
- **Testing A**: $−116.14, 54, −6.12R (−0.113R); peak +4.13R 15:15; best `GEN-261205-22-…-LUNCH-SPYgt0p5-hold-long` +2.55R (26), worst `GEN-261028-01-…-LATE-SPYgt0p5-holdtr-long` −6.54R (10; 8 inverse-ETF longs −5.87R); long −2.94R / short −3.18R.
- **Testing B**: $+123.71, 122, +11.91R (+0.098R); peak +20.70R 15:20; best `GEN-261029-01-…-LAM-QQQgt0p3-hold-long-WB1` +14.33R (54; record still −26.78R), worst `GEN-261027-03-…-LAM-SPYgt0p5-hold-long-WB2` −4.43R (9); long +15.08R / short −3.17R.
- **Testing C**: $+77.98, 78, +16.20R (+0.208R); peak +24.41R 15:15; best `GEN-261205-07-RSIslopelem14-OPEN-SPYgt0p5-hold-long` +19.36R (34; first session), worst `MF3-open-flowsell-rsi5hi` −4.70R (4); long +17.73R / short −1.53R.
- **Testing D**: $−181.35, 56, −5.39R (−0.096R); peak +2.97R 12:05; best `CWT14-failbrk-orl-p10-long-WB5` +1.31R (19), worst `GEN-261027-01-…-LATE-BRvwgt0p5-t05s1-long-WB5` −1.96R (3); long −2.69R / short −2.71R. ($ vs R gap: larger-$-risk lots lost.)
- **Testing E**: $−139.34, 53, −14.01R (−0.264R); peak +0.61R 10:35; best `GEN-261023-09-ORBfailDn-…-LATE-…-holdtr-short` +1.12R (14), worst `GEN-261027-03-…-hold-long-WB1` −6.80R (10; 6 inverse-ETF longs −6.47R); long −14.00R / short −0.00R.
- **Testing F**: $−82.31, 38, −16.06R (−0.423R); peak +2.71R 10:45; best `RW6-ns2-up3-short-FD-WB2` +1.50R (5), worst `RW7-gapdn-bounce-early-short-FD` −7.94R (20); long −1.80R / short −14.26R.
- **Gen**: $−46.46, 139, +9.51R (+0.068R); peak +22.72R 15:30; best `GEN-261204-05-ORBfailUp-VWAPxUp-…-MID-SPYgt0p25-hold-long` +8.54R (37), worst `GEN-261125-05-…-LAM-SPYgt0p5-holdtr-long` −11.24R (25; 11 inverse-ETF longs −11.81R); long +10.10R / short −0.59R.
- **Graveyard**: $−93.95, 383, −49.08R (−0.128R); peak +3.08R 10:05; best `GEN-261029-01-ORBfailUp-…-LAM-QQQgt0p3-hold-long` +34.83R (76), worst `MF4-h40-open-flowsell` −29.72R (30); long +42.62R / short −91.69R.
- 9 non-Graveyard: 607 trades −22.33R; longs +9.90R (485) / shorts −32.23R (122). Testing A–H −31.84R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 3 lots −3.34R; MFE avg +0.17 / MAE −1.02; 3 stops.
- Contenders: Testing C GEN-261205-07 34 lots, 23 reached +1R MFE (closed +1.11 vs MFE +2.09; 27 flattens +27.19R);
  Graveyard GEN-261029-01 76 lots +34.83R (41 reached +1R).
- Pile-ups: Graveyard MF4-h40-open-flowsell 30 lots −29.72R (26 stops, 25 never +0.25R); all-account 10:00-hour shorts
  149 lots −107.85R (GY −80.88R) — matches the nightly.
- **Inverse / vol ETF longs on a trend-up day:** 68 lots −46.0R (9 non-GY 51 lots −34.75R; GY 17 lots −11.27R), entries
  10:22–15:04 from 22 setups (MSTZ, SOXS 8 each; TZA, SPXS 6; SDS, SQQQ, QID, SPXU 5). 2nd up day running (12-16:
  GEN-261022-02's 7 inverse longs). Evidence for the open INV-CLOSE decision (12-07); no new BDI lead.
- Stacking (9 non-GY, same underlying + side, overlapping): 259 lots −25.64R (avg −0.099 vs all −0.037); worst MRNA long
  8 −7.28R, ROP short 5 −5.53R, TZA / SDS / SPXS long −4.75 / −4.45 / −4.41R.
- Patterns: lunch_newlod_shorts_on_trend_up_day (group), inverse_etf_longs_on_trend_up_day (all), morning_shorts_into_gap_up_trend (GY).

## 2–4 New idea tested (COVERAGE): WMTU-1217 weak-morning midday turn-up long — FAIL
Source: backlog `weak-morning-midday-turnup-long` (owner-added 12-17 from WB-U-1217) + the consultant's 12-17 split
(group: SPY up from 09:50 −81.5R / 9 days vs down/flat +28.1R / 11 days). Queue order: `mech-gapup-movehunt` was run 12-14;
`mech-0935-harness` / `mech-etb-universe` are infrastructure. Pre-registered (WMTU_PREREG.md + sha256, pushed in 740dbe46d0
before scoring); wmtu_bt.py → wmtu_bt_out.txt. Weak morning = QQQ ≤ 0 from its open at 09:50 and ≤ −0.50% at some 5-min
close 09:50–11:30; T = first 11:30–13:30 bar with QQQ ≥ +0.40 points off its running low and breadth > 0.5; long adv20 ≥
$95M names still ≤ −0.30 ATR below their own open and below VWAP at T; holdtr. Engine: 2-year screen (Setup Generator panel
rows built month by month — the full panel would not fit beside tonight's replay jobs; same rows / costs / outcomes as
`load`); production + TOD costs; earnings blackout removed; locked block never loaded. **Configs 1** (new family; lineage
N 1 → BAR90 day t ≥ 1.35). Priors cited: PMTURN-LAGGARD-LONG 12-09 (FAIL), IDXLOW-DIP-LONG 12-08 (FAIL), WB-U-1217 (FAIL).
- **n 9,270 on 73 sessions (of 124 weak mornings, 73 turned), avg −0.188R, day t −1.85**; TRAIN −0.093 (n 3,871) / VALID
  −0.256 (n 5,399); excess vs random same-minute longs −0.024 / −0.016; w/o best day −0.217 (2025-03-04 +216.4R = 19%);
  w/o top-2 −0.238; positive months 6/21 (29%).
- Regime (descriptive, whole-day label = hindsight): up +0.127 (n 1,909) / flat −0.183 / down −0.345. Trigger 11:30–12:25
  −0.207 (n 7,999) vs 12:30–13:30 −0.064 (n 1,271).
- Mechanism check: same stock rule at 12:30 on weak mornings WITHOUT a turn: n 14,629, avg −0.259, day t −3.65. The turn
  adds ~+0.07R but both lose; below GEN-261020-09's own two-year down-day trades (−0.087).
- Verdict: FAIL on every line; < −0.03 on every test = "really bad" under the 11-19 admission rule → no arena suggestion.
  Backlog `weak-morning-midday-turnup-long` → parked (configs 1). Forward log fwd_wmtu.py kept (12-17 not a weak morning).
- Finalists 1, configs 1.
- Lesson: a midday QQQ bounce off a weak morning does not tell you the afternoon closes up; the laggards only paid on days
  that really did close up (the regime split), which is the same hindsight GEN-261020-09's gate guesses at. The coverage
  gap (up-from-09:50 days) is still open; Compass 2.0 is the route that reads the day, not a new setup trigger.

## 5 Decision
None needed. Nothing passed; L24 still the best-signed forward lead (3 of 8 sessions). No gates / caps on live setups
(STOP2 / GUARDRAILS); no day-type switch (Compass 2.0 covers it); inverse-ETF evidence goes to the existing INV-CLOSE card.

## Week to date (BDI, week 12-14..)
| Ideas tested | Passed research | Passed live |
|---|---|---|
| 4 (GUFAIL-1214, RSFADE-1215, GDGU-1216, WMTU-1217; 1 config each) | 0 | 0 |

Today's win: capture rose to 8% / 9% (from 6% / 7%) with +5.45R on the caught moves, and the up-day long books
delivered where they existed — Testing C +16.20R (GEN-261205-07 +19.36R in its first session), Testing B +11.91R, Gen +9.51R.

Educational only — not financial advice.
