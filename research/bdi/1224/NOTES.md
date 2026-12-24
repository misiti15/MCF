# BDI 2026-12-24 (Thursday HALF DAY: close 13:00 ET, flatten 12:55; next session 12-28)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03; burst brake 30 / 10 min; FRIDAY-1218,
ROT-B7, ORIGVAR-1218 (from session 12-21); GEN-WEEKLY-1220, GEN-FILL-1221 (12-21); SEAT-MIN (12-22, audit only); LR1
half-day flatten 12:55 today. Not redone (research/owner_inbox/2026-12-24.md): nightly loop (clean close in all 10;
Testing A–H −27.90R, Testing H −8.96R; 208 of 296 lots = 70% ended at the 12:55 flatten, −31.1R; GEN-261029-01 burst
reversed −37.0R / 103 lots), consultant (CARD-QUIET-1224: the candidates were QUIET, not blocked).
All R after costs (journal pnl_adj / $ risk; HALFHOLD uses `mcf.costs.cost_r_lr8` over the whole record), live run 1;
the 10 data branches were fetched after the close (status commits 20:00 UTC) and their journals copied (296 lots —
matches the nightly loop: A–H −27.90R, H −8.96R). Group = top 10 of the membership_log entry with `after` 2026-12-23
(the 12-23 card, in force today; 8 shorts / 2 longs): **2 of 10 traded, −1.57R**.
Day type (09:50 SPY tag, mcf.report.c3score): **flat-open / 09:50 up**; SPY gap +0.30%, open→close +0.39% (1-min
SIP; +0.46% on the swings.py grid), high +0.50% at 12:27, a 0.14% dip 12:30–12:45. Scripts = copies of
research/bdi/1223 (date / inputs only) unless noted; half-day edits: mh.py (decisions 09:35–12:25, extreme ≤ 12:55),
acct.py (5-min grid to 13:00), swings.py (1-min grid to 12:59), fwd_refresh.py (L15 / L20 rule times not reached;
fwd_l15.py / fwd_l20.py not run). halfhold.py is new. Scratch inputs (journal copies, bars) removed after the run.

## 0a Move Hunt (lite-1m-halfday — mh.py → mh_out.txt, mh_top.csv; mh_append.py → mh_append_out.txt; 50 rows appended to moves/moves.csv, now 3,000)
- **Capture ALL 2/50 = 4% (+4.31R); TRADABLE (live blackout out) 2/50 = 4% (+4.31R)** (no top mover on the blackout list
  or the earnings calendar) vs 12-23 10% / 10% (+4.04R). Outside the Graveyard **1/50** (MP long: Testing B
  GEN-261220-01 +0.69R and SR-R10F +0.96R; Graveyard GEN-261020-07 +1.96R) vs 4/50 on 12-23; USAR long Graveyard only (+0.69R).
- Misses: no setup signalled 41, wrong side only 4 (ANF, SBIT, MSTZ, AXON: −2.13R net), traded outside the move 3, caught 2.
- **What was known at the decision point:** 35 of 50 decided before 09:50 (the system's anchor); median move 0.74 ATR
  (a small, holiday tape; 12-23 0.76). Long side = early continuation of names already green or gapped up at 09:35
  (TPR gap +1.5%, MGNI +1.2%, GNRC +1.6%, GLXY +1.5%; LVS, CHDN, HLT, WYNN) peaking 10:38–11:05, then flat. Short side =
  midday fades of names +2–3.5% from the open (RELY 10:10, CHYM, BB, KBR 10:40, UHS / H 11:25) — the same
  pop-then-fade family tested on 12-23 (PMDRIFT M2: −0.051R, excess −0.003, t −0.25) and the exhaustion-short family.
- Recurring precursor: none new. "Decided before 09:50" (35 of 50) is the C3-MECH 2 harness item (09:35 frame, queued),
  not a precursor that can be tested at the 09:50 anchor tonight; no precursor test run.

## 0b Swing autopsy
**Candidates group: 2 lots, −1.57R — no swing.** NM-RWN3-ns3-spyup-early-short (Testing B) HOOD short 10:05, stopped
10:11 (−1.06R, MFE +0.09R); GEN-261026-03 (Testing F) ROST short 12:41, flattened 12:55 (−0.51R). Range 1.57R, below
any swing bar; nothing to split. So, as on 12-22 / 12-23, the method runs on Testing H (swings.py → swings_out.txt,
timeline_p.csv).
**Testing H: 20 lots (14 long, 6 short), close −8.96R ($−29; tiny $ risk per lot); 1-min peak +2.97R at 12:10, trough
−8.96R at 12:55; range 11.92R (threshold 2.98R).**

| Leg | R | Market | Setup-day fit | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 10:48 | −2.28 | (below the leg threshold; not split) | | | |
| 10:48 → 11:32 | +4.84 | +1.75 | +0.08 | −0.06 | +3.08 |
| 11:32 → 11:40 | −3.50 | −3.22 | +0.16 | −0.13 | −0.31 |
| 11:40 → 12:10 | +3.91 | +2.64 | +0.04 | +0.07 | +1.16 |
| **12:10 → 12:55 (the swing)** | **−11.92** | **−2.40** | −0.56 | −0.02 | **−8.94** |

- Parts sum exactly (assert in swings.py). At 12:10: 7 longs / 5 shorts open, net beta +23.4R per +1% SPY.
- Top 5 names in the leg (−9.78R of −11.92R): MP (L3-gap-slope-fromopen-FD, 3 shorts) −3.91R; STT −1.83R, IGM −1.44R,
  IWY −1.34R, QCOM −1.26R (all GEN-261029-05-BearDiv-…-AM-t05s05-long). By setup: GEN-261029-05 −7.23R, L3-fromopen −3.91R.
- **Cause (one line):** two things in the last 45 minutes — MP squeezed +2.4% (12:25–12:43) through three L3 gap-down
  short stops, and SPY's 0.14% dip at 12:30–12:45 stopped the tight (t05s05, ~$1.5 risk) index-ETF longs of
  GEN-261029-05 before the close; 75% stock-specific, 20% market. What turned it: no reversal — the leg ended at the flatten.
- Swing type: new one-off `late_stop_cluster_halfday` (patterns.csv); not merged into a lead.
- **Leads: 0 new.** The candidate group had no swing; Testing H's leg is two unrelated stop clusters (one name squeeze +
  tight stops on a small dip). Remedies would be stop width (top-5 execution tunes / earlier exits on gap-down fades:
  GUARDED, rule 26; prior: L3 leash K11/K12 ΔK11 −17.52R, ΔK12 −23.63R over 28 forward sessions, nightly 12-24) or the
  half-day item, which is tested in §2–4 tonight. No 2-year backtest for a lead (no lead).
- One-big-day check (rec.py → rec_out.txt; whole Live record, all accounts, identical signals once):
  - **GEN-261029-05-BearDiv-…-AM-t05s05-long** (H, −6.16R today): 16 tr / 4 sessions, −5.45R, avg −0.341, w/o best day −0.431, day t −0.12 — too few reps for a verdict.
  - **L3-gap-slope-fromopen-FD** (H): 637 / 49, +18.74R, avg +0.029, **w/o best day −0.027** (10-20 = 179%, `1 day`), w/o top 2 −0.091, day t −1.76, shrunk +0.005.
  - **GEN-261029-01-…-hold-long-WB1** (B, −11.20R today): 228 / 7, −0.65R, w/o best day −0.175 (12-23), w/o top 2 −0.370, day t −0.91. Graveyard parent: 694 / 17, −34.08R, w/o best day −0.157, day t −1.16.
  - **GEN-261022-07-…-AM-t1s1-short** (F, +4.17R today): 115 / 18, −5.55R, avg −0.048, w/o best day −0.244 (11-02 +16.13R), day t −1.00.
  - NM-RWN3-ns3-spyup-early-short (candidate, B): 30 / 12, +7.25R, w/o best day +0.050 (11-06 = 83%, `1 day`), w/o top 2 −0.105, day t +0.25, shrunk −0.043.
  - GEN-261026-03 (candidate, F): 60 / 17, +18.68R, w/o best day +0.097 (12-11 = 73%, `1 day`), w/o top 2 −0.025, day t −0.47, shrunk +0.018.
  - GEN-261202-03 LUNCH long (Gen, −4.51R / 21): 247 / 8, −49.42R, w/o best day −0.268, day t −1.68.
  - ULT-05-withgap-cont-long (H / E): 678 / 21, −22.33R, w/o best day −0.054, day t +0.23.

### Forward tallies (forward.csv; running numbers via fwd_refresh.py)
- **L24 shorts at the index low:** no A-state minute (SPY never below its 09:50 level); other 10:30–11:30 shorts n 10
  +0.257. Running unchanged **3 sessions, n 38, −0.530R, day t −2.29** (bar >= 8 sessions, n >= 150) — still the best-signed lead.
- L22: no turn (QQQ morning low +0.41%); running 3 / 134 / +0.142 / t 1.40.
- L3: qualifying (SPY +0.29%, IWM +0.25% at 10:00), cut 11:05, 12 lots before / 0 after → running 9 / 641 / −0.069 / t 0.43.
- L6 counter-index: counter n 64 vs others n 232 (−0.062) → running 32 sessions, n 10,478, −0.232, t −1.52.
- L21 stack lots: 3 lots −0.837 vs others −0.247 (45th pct of null; Testing H L3 MP ×2, Testing C HOOD) → running 16 / 162 / −0.151 / t −0.97.
- L15 (15:30) and L20 (15:00): half day, rule time not reached (rows n 0). L1 no NS5 longs; L2 / L19 no trigger; WMTU not a weak morning.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; one day type today: flat-open / 09:50 up)
- **Testing H**: $−29.49, 20 trades, −8.96R (avg −0.448R); peak +2.97R 12:10 vs close −8.96R; best `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD` +0.35R (3), worst `GEN-261029-05-…-AM-t05s05-long` −6.16R (6); long −6.23R / short −2.72R.
- **Testing G**: $−36.04, 6, −2.59R (−0.432R); peak +0.32R 10:25; best `GEN-261026-08-…-OPEN-SPYup-holdtr-short` −0.35R (2), worst `GEN-261220-05-…-MID-hold-long` −1.37R (2); long −2.24R / short −0.35R.
- **Testing A**: $−2.26, 1, −0.39R; never green; only `ST7-rsi50dn-long-pm-t1s1-FD` −0.39R (1).
- **Testing B**: $−69.86, 31, −10.80R (−0.348R); peak +0.37R 11:30; best `SR-R10F-inplay-momentum-1100` +0.96R (1), worst `GEN-261029-01-…-LAM-QQQgt0p3-hold-long-WB1` −11.20R (27); long −9.54R / short −1.25R.
- **Testing C**: $−33.77, 11, −4.14R (−0.376R); never green; best `GEN-261205-14-…-AM-BRvwgt0p6-t1s1-short` +0.09R (3), worst `ST5-pdbrkup-short-mid-t05s1-FD` −1.78R (3); long −0.18R / short −3.96R.
- **Testing D**: $−38.64, 19, −2.82R (−0.148R); never green; best `GEN-261027-10-…-LUNCH-holdtr-long` +0.93R (2), worst `GEN-261221-02-…-OPEN-hold-long` −2.15R (2); long −2.71R / short −0.11R.
- **Testing E**: $−8.73, 6, −0.00R; peak +0.90R 12:45; best `GEN-261205-17-…-LAM-SPYgt0p25-hold-long` +0.28R (2), worst `GEN-261205-20-…-LAM-holdtr-long` −0.29R (4); all long.
- **Testing F**: $+21.50, 12, **+1.80R** (+0.150R); peak +3.33R 12:45; best `GEN-261022-07-…-AM-BRopgt0p5-t1s1-short` +4.17R (6; 5 targets), worst `BEG-ORB-orb15-inplay-stopOR` −1.37R (2); long −1.57R / short +3.36R.
- **Gen**: $−65.37, 37, −9.26R (−0.250R); peak +1.00R 12:10; best `GEN-261021-09-…-AM-BRvwgt0p7-t1s1-long` +0.49R (1), worst `GEN-261202-03-…-LUNCH-SPYgt0p25-hold-long` −4.51R (21); long −8.23R / short −1.03R.
- **Graveyard**: $−140.70, 153, −54.91R (−0.359R); peak +0.45R 10:00; best `GEN-261029-04-…-LUNCH-SPYgt0p25-hold-long` +2.18R (4), worst `GEN-261029-01-…-LAM-QQQgt0p3-hold-long` −25.79R (76); long −37.95R / short −16.96R.
- 9 non-Graveyard: 143 trades −37.16R; longs −31.09R (113) / shorts −6.07R (30). Testing A–H −27.90R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +4 rows)
- Candidates: 2 lots −1.57R, both never reached +0.25R MFE (stop −1.06R, flatten −0.51R).
- Pile-ups: GY GEN-261029-01 76 −25.79R (69 flattens −18.11R; 32 never reached +0.25R, −18.99R); GY GEN-261020-08 OPEN
  20 −13.80R (11 stops); GY MF1-945-flowsell-vwapup 9 stops −13.00R; B GEN-261029-01-WB1 27 −11.20R (23 flattens −6.85R; 14 never +0.25R).
- Contenders: F GEN-261022-07 6 +4.17R (5 targets +4.71R); GY GEN-261029-04 4 +2.18R; GY GEN-261022-08 15 +1.80R (14 flattens +2.93R).
- Stacking (9 non-GY, same underlying + side, overlapping, other setup / account): 34 lots −10.52R (avg −0.309 vs all
  −0.260); worst MP short 4 −4.11R (Testing H L3-fromopen ×3 + Gen GEN-261020-04 12:06), HOOD short 6 −4.05R (10:05 B NM-RWN3 + C ST5 + C NM-RWR3 all stopped, then C ST5 / ST6 again).
- Patterns: quiet_card_sat_out (candidates), halfday_flatten_bleed (all), late_stop_cluster_halfday (Testing H),
  missed_pre0950_grind (Move Hunt).

## 2–4 Idea tested (CAPTURE: R the book gives back on early-close sessions): HALFHOLD-1224
Why tonight: 70% of today's lots ended at the 12:55 flatten (−31.1R) — the second early close in a row like it (11-27:
53%, −65.7R). First test of backlog `nightly-1127-halfday-hold-to-close` (idea since 11-27, 0 configs). research/queue.jsonl
order checked: the open items ahead are shadows / sizing / compass / rotation and C3-MECH 1–5; C3-MECH 1 (SPY gap-up
sessions) does not apply to today's flat-open tag and C3-MECH 2 is a harness spec, not a test. Not a rule-26 guarded
area (calendar trigger known before the open — not a market day-type switch, cap, sizing tilt or exit tune).
Pre-registered (HALFHOLD_PREREG.md + sha256, pushed in c5822bf9fa before scoring); halfhold.py → halfhold_out.txt.
Live only: 10 journals, run 1, 47,822 deduplicated lots / 57 sessions (10-06..12-24), LR8 basis. **Configs 3** (A skip,
B half size descriptive, T full-day mechanism check). LONG-HOLD = median full-day hold > 120 min (≥ 10 full-day lots,
classified with data before each half day).
- **A (skip LONG-HOLD entries on early-close days): 448 lots, −133.77R, avg −0.299** — 11-27 217 lots −65.46R (−0.302),
  12-24 231 lots −68.31R (−0.296); 79–84% of them flattened vs 38% of other lots. **Bar 1 PASS.**
- Same setups on full days: −0.017 (before 11-27) / −0.055 (before 12-24); half-day minus full-day **−0.271R** per lot. **Bar 2 PASS.**
- Breadth (Remedies rule): 26 setups improve (+141.13R saved) / 8 worse (−7.36R lost, largest +1.80R GY GEN-261022-08);
  largest saving GEN-261029-01 (Graveyard + Gen) −29.16R / 84; without it avg −0.287. By account: GY −45.59, Testing A
  −31.87 (NS3V1-am-widestop-short −24.14R on 11-27), E −17.78, Gen −13.75, B −11.43, F −5.36, H −4.64, G −3.89, C −0.18, D +0.71. **Bar 3 PASS.**
- B (half size, descriptive): +66.89R.
- **T (full days, the mechanism): late-entered lots (≤ 175 min to the 15:55 flatten) of the same long-hold setups did
  BETTER than their own earlier lots — within-setup excess +0.113R, day t +1.82** (1,288 late lots / 52 sessions vs
  4,366 early; 23 setups; 16 better / 7 worse; w/o worst day +0.139). **Bar 4 FAIL — opposite sign.**
- **Verdict: FAIL as pre-registered (not a near-miss: T has the wrong sign).** The half-day damage is real and broad on
  both early closes (−0.30R per lot, 26 of 34 setups), but "less time to resolve" is not the mechanism — on full days
  less time left is, if anything, better (the late-day drift kept in open trades, as in PMDRIFT-1223 / saturday1024).
  What remains is a calendar effect on 2 sessions (quiet holiday tapes), which can only be judged on the next early
  closes. Backlog `nightly-1127-halfday-hold-to-close` → parked (configs 3, result in its notes): re-score arm A with the
  frozen classification at the next early close. No 2-year backtest: lab 5-min frames carry rows to 15:00 on
  early-close days (after-hours prints), so a lab replay of half days is not valid — stated as a limit.
- Finalists 1 (arm A) + 1 descriptive + 1 mechanism check; configs 3.

## 5 Decision
None. HALFHOLD failed its pre-registered bar; no lead reached its bar (L24 3 of 8 sessions). Arena suggestion (FYI
only): none — a half-day calendar rule has 2 sessions of evidence and a failed mechanism check.

Today's win: Testing F finished green (+1.80R, the only green account) on GEN-261022-07's AM short — 5 targets of 6,
+4.17R — and the Move Hunt's MP long was caught by Testing B (+1.65R). Caveat: GEN-261022-07's record is −5.55R / 115,
w/o best day −0.244.
