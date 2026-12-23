# BDI 2026-12-23 (Wednesday, full session; up day — 12-24 is a 13:00 half day)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03 (no −20R halt in Testing A–H; 2.5R × setups
backstop; the per-setup stop counts open R); burst brake 30 / 10 min; FRIDAY-1218, ROT-B7, ORIGVAR-1218 (from session
12-21); GEN-WEEKLY-1220, GEN-FILL-1221 (12-21); SEAT-MIN (12-22, seat-fill audit only — no trading code changed).
Not redone here (research/owner_inbox/2026-12-23.md): nightly loop (clean close in all 10; A–H +40.22R / 204; Gen −3.31R /
55; Graveyard +26.88R / 190; longs 329 lots +116.8R / shorts 120 −53.0R), consultant (CARD-NONOV-1223).
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; the 10 data branches were fetched fresh after the
close (refs 20:59–21:00 UTC) before the journals were copied (449 lots — matches the nightly loop). Group = top 10 of
the docs/live/primary_candidates.json membership_log entry with `after` 2026-12-22 (the 12-22 card, in force on 12-23;
8 shorts + 2 longs): **1 of 10 traded, −1.09R** (GEN-261026-03, Testing F, CSGP short stopped; MFE +0.36R) — no
meaningful swing, so step 0b runs on Testing H instead.
Day type (09:50 SPY tag, mcf.report.c3score): **flat-open / 09:50 up**; SPY +0.81% vs prior close (gap −0.03%), low
−0.29% vs 09:50 at 11:00, +0.47% vs 09:50 at the close. Scripts = copies of research/bdi/1222 (date / inputs only) unless
noted; pmdrift_bt.py is new. Scratch inputs (journal copies, bars) removed after the run.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; mh_append.py → mh_append_out.txt; 50 rows appended to moves/moves.csv, now 2,950)
- **Capture ALL 5/50 = 10% (+4.04R); TRADABLE (live blackout out) 5/50 = 10% (+4.04R)** (no top mover was on the live
  blackout list or the earnings calendar) vs 12-22 10% / 10% (+9.06R). **Outside the Graveyard 4/50 = 8% vs 1/50 on
  12-22**: CDNA long (Testing H GEN-261028-05 LAM long +1.93R, Gen GEN-261204-02 +1.89R), FISV long (Testing G
  GEN-261023-07 LUNCH long +1.65R), MP long (Testing H ULT-05-withgap-cont-long +0.49R), USAR long (Testing C SR-R9D
  −1.10R, Testing D SR-R9F −1.08R: right side, bad entries); Graveyard KOD +0.27R.
- Misses: no setup signalled 24, traded outside the move 11, wrong side only 10, caught 5.
- **What was known at the decision point:** 29 of 50 decided before 09:50; median move 0.76 ATR (12-22 0.85). Long side
  = early buys (MOS, BIP, CASY, TLN, ANTO 09:35) and midday names (FTAI, USAR, MP 10:25; CDNA 10:20 after −11.6% from its
  open). **Short side: the two largest moves were LATE collapses of the day's biggest intraday gainers — MP (+5.5% from
  open at 14:35 → 2.24 ATR down by the close) and USAR (+16.3% at 14:40 → 1.80 ATR down)**; we were long USAR earlier
  (C / D SR-R9) and had no short; the rest were 09:35–10:00 fades (CDNA, FSLR, IEX, BRKR, A, AA, CLF, URA).
- **Recurring precursor tested vs base rate (costs in):** "pop then reverse" (|from-open| >= 3% against the coming move)
  = 73 of 700 top moves (10%) on 13 of 14 library days (12-04..12-23; 10 of the 73 decided >= 14:00). Base rate on two
  years (PMDRIFT-1223 mirror M2 below): shorting names >= +1 ATR from the open and above VWAP at 14:30–15:00 = −0.051R,
  excess vs a random same-minute short −0.003 (t −0.25). The late fades of 12-23 are real moves but not predictable from
  late strength alone. No new precursor setup.

## 0b Swing autopsy — Testing H (the group had 1 lot) (swings.py → swings_out.txt)
**24 lots (6 long, 18 short), close −6.95R ($−47); 1-min peak +2.61R at 11:54, trough −8.08R at 14:37; range 10.69R
(threshold 2.67R).** Setups: RW5-heat30-flowsell-rsi5pop-gapdn-short-FD 7 (−2.72R), RW3-gapdn-rsi5pop-flowsell-short-FD
6 (−1.96R), L3-gap-slope-fromopen-FD 5 (−4.86R) — all three latched; GEN-261028-05 LAM long 3 (+1.71R), ULT-14-snap-long 2
(+0.39R), ULT-05-withgap-cont-long 1 (+0.49R).

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 10:01 | −0.27 | −0.41 | 0.00 | +0.16 | −0.02 |
| 10:01 → 11:54 | +2.88 | +1.19 | −0.01 | −0.82 | +2.52 |
| **11:54 → 14:37 (the swing)** | **−10.69** | **−6.54** | −0.13 | −0.47 | **−3.55** |
| 14:37 → 15:59 | +1.13 | −3.33 | +1.56 | 0.00 | +2.90 |

- Parts sum exactly (assert in swings.py). At 11:54: 9 shorts / 3 longs open (net beta −9.8R per +1% SPY); 9 more shorts
  entered inside the leg (final avg −0.626R); 14 shorts / 4 longs open at 14:37 (−17.0R per +1%). Top names in the leg:
  BHYP (L3-fromopen) −2.29R, CHRW (RW5) −1.40R, SKUU (L3) −1.11R, IVV (RW3 / RW5) −1.02R each.
- **Cause (one line):** Testing H's gap-down short fades kept adding shorts as SPY ground up from its 11:00 low — 61% of
  the −10.7R give-back was the market, the rest the shorted names' own strength; the three short setups latched at −2R.
- Swing type merged into `swing-short-book-index-ride` (give-back side, 2nd straight day on Testing H).
- **Leads: 0 new.** The remedies are a day-type off switch or earlier exits on gap-down short fades — both GUARDED
  (rule 26; prior results: STOP2 evidence lines, MFX1 / L12 1 config failed on false flips, VALID day t −0.17).
- One-big-day check (rec.py → rec_out.txt; whole Live record, all accounts, identical signals once):
  - **L3-gap-slope-fromopen-FD** (H): 634 tr / 48 sessions, +21.82R, avg +0.034, **w/o best day −0.021** (10-20 = 154%,
    `1 day`), w/o top 2 −0.085, day t −1.56, shrunk +0.009.
  - **RW3-gapdn-rsi5pop-flowsell-short-FD** (H): 386 / 51, +25.79R, avg +0.067, w/o best day +0.004 (10-22 = 94%, `1 day`),
    w/o top 2 −0.043, day t −0.08, shrunk +0.020.
  - **RW5-heat30-flowsell-rsi5pop-gapdn-short-FD** (H): 371 / 51, +22.19R, avg +0.060, w/o best day +0.007 (10-22 = 89%,
    `1 day`), w/o top 2 −0.022, day t +0.20, shrunk +0.014.
  - GEN-261026-03 (candidate, F): 59 / 16, +19.19R, avg +0.325, w/o best day +0.108 (12-11 = 71%, `1 day`), w/o top 2
    −0.014, day t −0.34, shrunk +0.020.
  - GEN-261029-01-…-hold-long-WB1 (B, +30.18R today): 201 / 6, +10.55R, w/o best day −0.132 (today = 286%), w/o top 2
    −0.357, day t −0.62. Graveyard parent (+63.35R today): 618 / 16, −8.29R, w/o best day −0.132, day t −1.00.
  - GEN-261220-03-…-PM-QQQgt0p6-t1s05-long (G, +20.47R): 18 / 1 session — first active day, no verdict.
  - GEN-261023-07 LUNCH long (G, +6.77R): 304 / 19, +81.46R, w/o best day −0.037 (11-25 = 112%), w/o top 2 −0.225, day t −0.59.
  - RW7-gapdn-bounce-early-short-FD (F, −8.84R): 1,405 / 50, −49.81R, w/o best day −0.067, w/o top 2 −0.093, day t −1.93.
  - SR-R9F-inplay-momentum-vote (D, −4.80R): 56 / 16, −10.85R, w/o best day −0.263, day t −0.62.
  - GEN-261202-03 LUNCH long (Gen, −3.82R / 41): 226 / 7, −44.92R, w/o best day −0.274, day t −1.38.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L24 shorts at the index low:** no A-state minute (SPY low since 09:50 −0.02% at 10:21); other 10:30–11:30 shorts n 9
  −0.384. Running unchanged **3 sessions, n 38, −0.530R, day t −2.29** (bar >= 8 sessions, n >= 150, <= −0.10R, t <= −2.0)
  — still the best-signed lead.
- L22 (QQQ morning-low reclaim): no turn (QQQ morning low +0.33%); running 3 / 134 / +0.142 / t 1.40.
- L3: not qualifying (SPY +0.36%, IWM +0.17% at 10:00); running 8 / 629 / −0.070 / t 0.43.
- L6 counter-index: counter shorts n 54 −0.495 vs others n 395 +0.229 (−0.724) → running 31 sessions, n 10,414, −0.231, t −1.35.
- L15 15:30 close of short losers <= −2%: −0.34R on 7 lots (2 better; Testing H −0.15R on 1).
- L20 (losing sector XLP −0.81 pts vs SPY at 15:00): +0.25R on 1 lot → running 14 / 233 / −0.016 / t −0.88.
- L21 stack lots: 3 lots −0.951 vs others +0.155 (32nd pct of null; all Testing H L3-fromopen SKUU / BHYP) → running 15 / 159 / −0.138 / t −0.59.
- L1 no NS5 longs; L2 / L19 no trigger; WMTU log (closed FAIL 12-17): not a weak morning.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market)
- **Testing H**: $−46.79, 24 trades, −6.95R (avg −0.290R); peak +2.59R 11:55; best `GEN-261028-05-…-LAM-QQQgt0p6-holdtr-long` +1.71R (3), worst `L3-gap-slope-fromopen-FD` −4.86R (5, latched); long +2.59R / short −9.55R.
- **Testing G**: $+159.68, 35, +28.61R (+0.817R); peak +32.09R 15:55; best `GEN-261220-03-UpWick-…-PM-QQQgt0p6-t1s05-long` +20.47R (18, first active day), worst `ST7-rsi50dn-long-pm-t1s1-FD-WB1` +0.15R (1); long +28.32R / short +0.30R.
- **Testing A**: $+13.41, 5, +2.83R (+0.565R); peak +3.22R 15:55; best `GEN-261028-04-ORBfailUp-…-LATE-holdtr-long` +1.23R (1), worst `ST7-rsi50dn-long-pm-t1s1-FD` +0.42R (1); all long.
- **Testing B**: $+267.66, 68, +34.35R (+0.505R); peak +38.00R 15:55; best `GEN-261029-01-…-LAM-QQQgt0p3-hold-long-WB1` +30.18R (52), worst `BEG-GNG-gap-and-go-long` −1.02R (1); long +32.98R / short +1.36R.
- **Testing C**: $−58.01, 7, −2.67R (−0.381R); peak +1.44R 11:45; best `GEN-261205-14-…-AM-BRvwgt0p6-t1s1-short` +1.40R (2), worst `SR-R9D-inplay-sectorstrength-1130` −3.33R (3, latched); long −3.33R / short +0.66R.
- **Testing D**: $−123.99, 29, −4.11R (−0.142R); peak +2.84R 11:55; best `GEN-261221-07-ORBfailUp-…-PM-QQQgt0p3-holdtr-long` +2.34R (6), worst `SR-R9F-inplay-momentum-vote` −4.80R (7, latched); long −1.88R / short −2.23R.
- **Testing E**: $+7.79, 18, +0.70R (+0.039R); peak +4.44R 15:40; best `GEN-261205-20-ORBfailUp-…-LAM-holdtr-long` +2.77R (3), worst `GEN-261023-09-ORBfailDn-…-LATE-holdtr-short` −4.26R (10); long +5.03R / short −4.33R.
- **Testing F**: $−78.23, 18, −12.54R (−0.697R); never green (peak +0.01R 10:20); best `GEN-261026-03-NewLOD-…-LUNCH-holdtr-short` −1.09R (1, candidate), worst `RW7-gapdn-bounce-early-short-FD` −8.84R (14, latched); all short.
- **Gen**: $−8.66, 55, −3.31R (−0.060R); peak +6.10R 14:10; best `GEN-261204-02-VWAPxUp-…-LAM-holdtr-long` +1.89R (1), worst `GEN-261202-03-VWAPxDn-…-LUNCH-SPYgt0p25-hold-long` −3.82R (41); all long.
- **Graveyard**: $+171.15, 190, +26.88R (+0.141R); peak +35.97R 15:55; best `GEN-261029-01-ORBfailUp-…-LAM-QQQgt0p3-hold-long` +63.35R (75), worst `RW1-gapdn-bounce-flowsell-short-FD-WB3` −5.63R (6); long +53.58R / short −26.70R.
- 9 non-Graveyard: 259 trades +36.90R; longs +63.23R (192) / shorts −26.32R (67). Testing A–H +40.22R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates: 1 lot (F GEN-261026-03 CSGP short, stop −1.09R, MFE +0.36 / MAE −1.06).
- Pile-ups: F RW7-FD 14 −8.84R (8 stops −9.06R; 8 never reached +0.25R, −6.14R); GY RW1-…-FD-WB3 6 −5.63R (none reached
  +0.25R); H L3-fromopen 5 −4.86R (none reached +0.25R); D SR-R9F 7 −4.80R.
- Contenders: G GEN-261220-03 18 lots +20.47R (12 reached +1R MFE; closed +1.37 vs MFE +1.50); B GEN-261029-01-WB1 52
  +30.18R (50 flattens +32.47R; 27 reached +1R, closed +1.19 vs MFE +1.42); GY parent 75 +63.35R (72 flattens).
- Stacking (9 non-GY, same underlying + side, overlapping, other setup / account): 80 lots +12.03R (avg +0.150 vs all
  +0.142); worst VV short 4 −4.43R, IVV short 2 −2.29R (Testing H RW3 + RW5 on index ETFs again), USAR long 2 −2.18R (C + D SR-R9).
- Patterns: afternoon_grind_giveback (Testing H), winner_pm_long_burst_up_day (B / G / GY), missed_late_pop_fade (Move
  Hunt), never_worked (F RW7-FD).

## 2–4 New idea tested (CAPTURE / COVERAGE: late-day strength on up and quiet afternoons): PMDRIFT-1223
Why tonight: the Move Hunt's two biggest short moves were late fades of the day's biggest gainers while the day's best
setups were afternoon longs on strong names — so: after 14:30, does late strength continue or fade? First test of
backlog `sat1024-pm-drift-continuation` (idea since 10-24, 0 configs; research/queue.jsonl order checked: the open items
ahead are shadows / sizing / compass / rotation work, and C3-MECH 1 (Move Hunt on SPY gap-up sessions) does not apply
to a flat-open day). Distinct from Explorer-B B1 (up-day short edge:
done, FAIL) and B2 (day-gated longs): this rule never reads SPY's direction and is long. Mechanism (named before the
test): late continuation of the day's strong names from institutional VWAP / MOC order completion, dealer gamma hedging
(Baltussen et al. 2021) and short covering; counter-evidence named: EODREV1 (11-18), the exhaustion-short family, 12-23's
MP / USAR. Pre-registered (PMDRIFT_PREREG.md + sha256, pushed in 16075ef580 before scoring); pmdrift_bt.py →
pmdrift_bt_out.txt, pmdrift_trades.csv.gz. Rule: first 14:30–15:00 5-min bar with day move >= +1.0 daily ATR from the
open and above VWAP, long, lab t1s1; adv20 >= $95M common stocks. Engine: 2-year screen on the open lab frames (2024-10
+ 2025-03..2026-12-03; locked block never loaded), prod_r t1s1 with time-of-day entry costs. **Configs 3** (rule + 2
descriptive mirrors); lineage 73 (EODREV1 1 + beginner_1120 69 + 3) → day-t bar 2.93. Not a guarded area.
- **n 16,800 on 461 sessions, avg −0.119R, win 45%, day t −3.08**; w/o best day −0.125, w/o top 2 −0.132 (best-day share
  n/a: total negative); **excess vs the same-minute random long −0.008 (t −0.66)**.
- Periods: P1 −0.141 / P2 −0.112 / P3 −0.098 (all < −0.03 → "really bad").
- Day types (09:50 → close, hindsight): **up −0.080 (n 7,554 / 135; w/o best up day −0.094)**, flat −0.136, down −0.188.
  Known at entry (SPY 09:50 → decision bar): up −0.111, flat −0.140, down −0.090.
- Entry bar: 14:30 carried 13,314 of 16,800 (−0.121); no later bar was positive.
- Mirrors (descriptive, counted): M1 short of names <= −1 ATR below VWAP (ETB) −0.107 (up days −0.244); **M2 fade of
  the same strong names (ETB) −0.051, excess −0.003 (t −0.25)**; M2 on SPY-down days +0.013 (w/o best day −0.001).
- **Verdict: FAIL on every line ("really bad")**. Backlog `sat1024-pm-drift-continuation` parked (configs 3, result in
  its notes); hypotheses.jsonl `bdi1223-PMDRIFT` closed; no forward log.
- Finalists 1 (+2 descriptive mirrors), configs 3.
- Lesson: after 14:30 a big day move predicts neither continuation nor a fade compared with random names — the strong
  names drift like everyone else. The loss is structural: a 0.25-ATR t1s1 bracket opened in the last 85 minutes loses
  ~0.11R to costs and the time exit for every name. Today's afternoon long winners (GEN-261029-01, GEN-261220-03) were
  entered before 14:30 and held to the flatten; the late-day drift is worth keeping in open trades (the saturday1024
  late-lock evidence), not worth a new 14:30+ entry. Up-day coverage stays with live, rare, pre-14:30 long setups that
  only more live reps can judge.

## 5 Decision
None needed. No lead reached its bar (L24 still 3 of 8 sessions); the Testing H give-back's remedies are guarded (rule
26); PMDRIFT failed.

Today's win: Testing B +34.35R and Testing G +28.61R — Testing A–H +40.22R on an up day — and the Move Hunt caught 4 of
50 top moves outside the Graveyard (8%, up from 1 of 50 on 12-22). Caveat: B's day is one burst of
GEN-261029-01-WB1 (record +10.55R / 201, today = 286%) and G's is GEN-261220-03's first active day.

Educational only — not financial advice.
