# BDI 2026-12-11 (Friday, full session)

Educational only — not financial advice.

Rules in effect in the window: ARENA (from 12-02); HALT-SCALE-1202 from 12-03; burst brake 30 / 10 min; ROT-B5 from 12-09;
seat fill (PR #309) + Hunch v2 from 12-10; **OPS-POLL-A1210 from 12-11** (shadow-lane poll fix, PR #311; no setup / exit change).
All R after costs (journal pnl_adj / $ risk, LR8 basis), live run 1; 10 journals pulled ~17:30 ET (703 lots). Group = top 10 of
docs/live/primary_candidates.json as generated 06:15 ET 12-11 (asof 12-10; the list in force today; GEN-261020-09 off,
GEN-261023-02 on). Day type (09:50 SPY tag, mcf.report.c3score): **flat-open / 09:50 flat**. SPY gap −0.09%, +1.08% at 11:33,
+0.35% close; QQQ +1.06%; IWM +0.83% at 11:30 → −0.25%; **XLU −0.81% at 09:50 → −3.10% close** (utilities rout on an up tape).
Scripts = copies of research/bdi/1210 (date / inputs only) unless noted; fetch_bars.py = copy of 1202. Scratch inputs removed.

## 0a Move Hunt (lite-1m — mh.py → mh_out.txt, mh_top.csv; 50 rows appended to moves/moves.csv)
- **Capture ALL 4/50 = 8% (+3.46R); TRADABLE 4/47 = 9% (+3.46R)** vs 12-10 2% / 2% (+1.45R). Catches: RCL short 1.02 ATR
  (Testing G GEN-261026-05 +2.32R), EQH long 1.02 ATR (Gen GEN-261125-05 +1.14R, D CWT14-failbrk-orl-p10-long-WB5 +0.31R,
  E GEN-261205-17 +0.22R), EIX short (Graveyard +0.58R), MOS long (Graveyard −1.12R).
- Misses: no setup signalled 28, wrong side only 8 (5 lots −0.90R), traded outside the move 7, blackout 3 (GME, PL).
  Moves were small today (top long 1.68 ATR SE, top short 2.66 ATR BWET tankers).
- **What was known at the decision point:**
  - **Utilities / defensives short (8 of 25 top shorts: CNP, EIX, NI, SRE, XLU, AEP, PCG, LNT, 1.0–1.45 ATR):** 6 decided 09:35,
    lows 10:08–11:04; XLU already −0.81% vs SPY +0.11% at 09:50. Pre-anchor decisions (owner: no entries in the first ~20 min).
    Live caught the later leg only through GEN-261026-03 (Testing F, 12:25+, outside the top-move windows, +13.66R).
    Sector-direction precursors already failed 3 times (SECDIR-K6 11-30, SECPERSIST 12-01, SECGAP 12-10) — not re-tested.
  - **Airlines gap-up drive (ALK +5.56% gap, UAL +5.61%, JETS):** 09:35→10:46, 1.0–1.3 ATR; energy shorts (BP, TTE, DK, BWET) the
    same morning — an oil-driven cross-asset move; decided at 09:35–09:50 (opening drive window, before the anchor).
  - SE long 1.68 ATR (gap −2.09%, already +2.54% from open at 09:35: a gap reversal; 1 wrong-side short lot, +0.95R). Gap-reclaim
    longs were tested (GUD1 11-19, r05 gap fill) and failed — not re-tested.
- **Recurring precursor tonight = relative weakness against an up tape** (the family of GEN-261026-03). Precision vs base rate on
  the 2-year screen: parent TRAIN +0.024R / VALID +0.010R (≈ base rate; generator header), live record far better (below). Its
  mirror is tonight's tested idea (section 2–4).

## 0b Swing autopsy — Primary-candidates group (swings.py → swings_out.txt, timeline_p.csv)
**Verified: close +14.54R ($+29) on 11 lots** (3 of 10 members: GEN-261026-03 Testing F +13.66R / 8, NM-RWN3-ns3-spyup-early-short
Testing B +0.67R / 2, GEN-261205-16 Testing E +0.22R / 1). Trough −0.45R 10:30, peak +15.10R 15:55; range 15.55R (threshold 3.89R);
sign flip at 10:30.

| Leg | R | Market | Setup-day fit (group) | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 10:30 (into trough) | −0.45 | −0.42 | +0.00 | −0.01 | −0.03 |
| **10:30 → 15:59 (build)** | **+14.99** | +0.51 | **+9.43** | +0.81 | +4.24 |

- **Timeline:** 10:05 NM-RWN3 shorts APP into SPY's rise (stopped 10:54, −1.06R); 10:33 VST short hits target +1.73R. 12:25–13:06
  GEN-261026-03 shorts 8 utilities / insurers making new lows while breadth and QQQ were up (DTE, AEE, PNW, EG, NEE, TRV, ETR, RCL);
  XLU slides −1.47% (12:25) → −2.16% (15:00) → −3.10% (15:59); 3 trailed-stop exits +2.84R, 5 flattened +10.82R. 14:47 GEN-261205-16
  RKLX long +0.22R.
- **Top 5 names of the build:** DTE +4.08R, AEE +2.54R, NEE +2.50R, EG +2.34R (all GEN-261026-03), VST +1.73R (NM-RWN3); together +13.19R.
- **Cause (one line):** setup-day fit — 63% of the build is the utilities group falling against a rising tape (sector rotation),
  only 3% market beta; the shorts were relative-weakness, not index, bets.
- **What turned it:** the 10:30 trough was the NM-RWN3 APP stop; from 12:25 the utilities slide carried the book. No stock news found.
- **Swing type (new, accumulating, positive):** `swing-sector-rotation-fit` in swings/hypotheses.jsonl. No new lead: a per-setup
  sector-confirm filter on GEN-261026-03 would be a live per-setup filter from a short sample (STOP2 / rule 26). Its coverage
  counterpart is tonight's backtest.
- One-big-day check (whole Live record, consultant 12-11 numbers): GEN-261026-03 58 tr / 11 days, avg R w/o best day +0.262,
  w/o top 2 +0.167, day t 1.74, shrunk +0.057; **today = its best day, 51% of R → `1 day` tag**; 11 active days (< 15).

### Forward tallies (forward.csv; running numbers refreshed by fwd_refresh.py)
- **L20 losing-sector late short cover:** 7 lots −3.78R (43% better; losing sectors GDX/KRE/XBI/XLE/XLU; Testing F utility shorts
  −2.80R kept falling to the close; Testing H 1 lot +0.72R). Running 7 sessions, n 144, **+0.093R, t 0.06** (from t 1.62) — no
  longer the best lead.
- **L23 blocked shorts ≥ +1 ATR above open:** 3 lots +1.33R (avg +0.444 vs rest +0.168; GY 10 lots +0.063). Running 5 sessions,
  n 38, **+0.086R, t 1.15 — best forward lead tonight** (bar: 20 sessions, day t ≥ 1.5, w/o best day > 0).
- L15 15:30 close of short losers ≤ −2%: −5.11R on 13 lots (6 better; Testing H 2 lots −0.27R). Pooled tally kept in its own dict.
- L6 counter-index: counter n 133 +0.351 vs others −0.490 (counter − others +0.841, the rule's opposite sign). Running 23 sessions,
  n 9,226, −0.233R, t −1.07.
- L21 stack lots: 9 lots +0.276 vs others −0.271 (opposite sign again). Running n 107, −0.145R, t 0.29.
- L22 (QQQ morning low −0.21%, no turn), L24 (no A-state), L19 (no trigger), L1 (no NS5 longs), L2, L3 (not qualifying): no signals.

## 0 Per account (acct.py → acct_out.txt; peak = 5-min marked-to-market; one day type today — flat-open / 09:50 flat — so the day-type split = the long / short split)
- **Testing H**: $+0.08, 45 trades, +1.62R (avg +0.036R); peak +3.53R 11:05 → +1.62R; best `L3-gap-slope-fromopen-FD` +3.75R (7), worst `CWT14-failbrk-pdl-p10-lowvol-long-WB3` −3.40R (13); long −6.60R / short +8.22R.
- **Testing G**: $−46.11, 16, −6.88R (−0.430R); peak 0.00R → −6.88R; best `ETFDISP-late-dip-hidisp-long` +0.41R (1), worst `GEN-261023-07-…-LUNCH-BRvwgt0p7-hold-long` −3.33R (4); long −4.58R / short −2.30R.
- **Testing A**: $+5.87, 18, +1.79R (+0.100R); peak +5.66R 15:30 → +1.79R; best `GEN-261028-01-…-LATE-SPYgt0p5-holdtr-long` +3.47R (9), worst `GEN-261028-04-…-LATE-BRvwgt0p5-holdtr-long` −1.36R (2); long +2.60R / short −0.81R.
- **Testing B**: $−93.94, 55, −12.84R (−0.233R); peak +3.26R 10:45 → −12.84R; best `BEG-GNG-gap-and-go-long` +2.48R (2), worst `GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long-WB1` −11.94R (22); long −14.86R / short +2.02R.
- **Testing C**: $−22.55, 22, −1.79R (−0.081R); peak 0.00R → −1.79R; best `ST6-volspikeup-short-mid-t1s1-FD` +2.69R (2), worst `orb20_a-WB3` −2.29R (2); long +0.53R / short −2.32R.
- **Testing D**: $−125.96, 68, −9.54R (−0.140R); peak +5.29R 12:10 → −9.54R; best `NS4-pm-vwap-reclaim-oversold-short` +5.80R (5), worst `GEN-261027-10-…-LUNCH-BRopgt0p65-holdtr-long` −11.82R (40); long −15.34R / short +5.80R.
- **Testing E**: $−187.89, 43, −29.27R (−0.681R); peak +2.71R 11:50 → −29.27R; best `GEN-261205-16-…-LATE-BRvwlt0p5-t1s1-long` +0.22R (1), worst `GEN-261205-17-Ret5mge0p21-FromPCATRlem0p96-LAM-SPYgt0p25-hold-long` −15.59R (20); long −27.54R / short −1.73R.
- **Testing F**: $+43.36, 21, +13.57R (+0.646R); peak +14.15R 15:55 → +13.57R; best `GEN-261026-03-NewLOD-…-LUNCH-BRopgt0p5-holdtr-short` +13.66R (8), worst `RW7-gapdn-bounce-early-short-FD` −3.61R (3); long 0.00R / short +13.57R.
- **Gen**: $−535.71, 194, −82.13R (−0.423R); peak +30.37R 12:10 → −82.13R (−20R halt ~12:00–12:51, automatic); best `GEN-261204-02-…-holdtr-long` −1.26R (16), worst `GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long` −38.43R (65); long −79.51R / short −2.62R.
- **Graveyard**: $−561.51, 221, −107.23R (−0.485R); peak +2.53R 10:00 → −107.23R; best `GEN-261029-08-…-AM-SPYgt0p5-hold-short` +7.99R (11), worst `GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long` −24.67R (36); long −106.30R / short −0.93R.
- 9 non-Graveyard: 482 trades −125.47R; longs −145.30R (369) / shorts +19.83R (113). By entry time (9 non-GY): longs 09:50–11:30
  158 lots −53.16R, **11:30–12:40 177 lots −87.48R** (SPY topped 11:33), 12:40 on 34 lots −4.66R; shorts +19.83R.

## 1 Trades (trades1.py → trades1_out.txt; patterns.csv +3 rows)
- Candidates 11 lots +14.54R (avg +1.322); MFE avg +1.80 / MAE −0.39; 8 reached +1R MFE, closed +1.88 vs MFE +2.30. Exits:
  flattens 6 +11.03R, stops 4 +1.78R (3 trailed), target 1 +1.73R.
- Pile-ups: Gen GEN-261202-03 65 SPY-up-gated lunch longs −38.43R (32 stops −35.91R; 22 never reached +0.25R); GY GEN-261020-07
  36 longs −24.67R; GY GEN-261029-03 27 −21.76R; GY GEN-261029-01 39 −21.19R (its Testing B WB1 copy 22 longs −11.94R).
- Stacking (9 non-GY): 192 lots −59.10R (avg −0.308 vs all −0.260); worst APP short 5 −3.78R, FANG long 4 −3.65R, NTNX long −3.50R,
  ETR long 3 −3.41R (utility longs while Testing F shorted the group).
- Patterns: sector_rotation_relative_weakness_short (group), index_gate_long_pile_at_index_high (Gen + D/E/B), missed_sector_slide_preanchor (Move Hunt).
  The index-gate long pile is a per-setup cap / early-kill question — STOP2 / GUARDRAILS (rule 26; consultant pre-checks 12-07),
  PILE-SHADOW is the owner's card: noted, not re-tested.

## 2–4 New idea tested (COVERAGE; mechanism = the stock against the tape, not the index or its group): RSHOD-WEAKTAPE-LONG — FAIL
Pre-registered (RSHOD_PREREG.md + sha256, pushed in ca6dfcfdb8 before scoring); rshod_bt.py → rshod_bt_out.txt. Exact mirror of
GEN-261026-03 (long the first 11:30–14:00 bar making a new HOD on buying flow, fromOpen ≥ +0.78 ATR, while breadth_open < 0.5;
holdtr). Engine: 2-year screen (Setup Generator panel; production + TOD costs; live earnings blackout removed; locked block never read).
**Configs 1** (new family, not in the generator registry; lineage N 1 → BAR90 day t ≥ 1.35). Prior results cited: IDXLOW (12-08),
PMTURN (12-09), SECGAP (12-10) all reduced to the day's direction; GUD1 / r05 gap-reclaim longs failed.
- **n 1,683 on 252 sessions, avg −0.152R, day t −5.26**; TRAIN −0.233 / VALID −0.098; w/o best day −0.166 (best-day share 8%);
  w/o top-2 days −0.177; positive months 4/22 (18%); excess vs random TRAIN −0.031.
- Coverage read: SPY up sessions +0.124 (n 98) — the right sign but tiny — flat +0.008, down −0.297 (n 918): the trigger fires
  mostly on falling days and loses there. Daily-R correlation with the parent −0.05; on the parent's 144 losing days the mirror
  made +17.04R vs the parent's −363.11R (screen).
- Parent on the same harness: +0.007R (t 0.15; up −0.089 / down +0.528) — its live record (w/o best day +0.262) is much better
  than its screen; the mirror does not inherit that.
- Verdict: FAIL on every main gate. Backlog `bdi-1211-rshod-weaktape-long` (parked, configs 1). Finalists 1, configs 1. No forward
  shadow, no arena suggestion (not "debatable": avg ≤ −0.05 with t ≤ −2 = "really bad" under the 11-19 admission rule).
- Lesson: four nights, four direction sources (index, group, gap cluster, tape-relative mirror) — none beats costs on the 2-year
  screen. What did pass live today (GEN-261026-03's utilities shorts) is a live record the screen under-rates; more value is in
  getting live reps for such setups than in mirroring them.

## 5 Decision
None needed. Nothing passed; no gates / caps on proven setups proposed (STOP2 / GUARDRAILS).

## Weekly KPI (BDI, week 12-07..12-11; 5 sessions)

| Ideas tested | Passed research | Passed live |
|---|---|---|
| 5 (IGRS-1207, IDXLOW-DIP-LONG 1208 + L24 = 2 configs, PMTURN-1209, SECGAP-1210, RSHOD-1211; 6 configs) | 0 | 0 |

Forward leads at week end: 11 running; best L23 (blocked shorts ≥ +1 ATR above open) n 38, +0.086R, t 1.15 (5 sessions); L20 fell
from t 1.62 to 0.06 after today's −3.78R. Capture 12-11: 8% all / 9% tradable (12-10: 2% / 2%).

Educational only — not financial advice.
