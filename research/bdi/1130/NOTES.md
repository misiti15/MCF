# BDI daily 2026-11-30 (Monday): CAPTURE / COVERAGE

*Educational only — not financial advice. Live figures are **paper** results. **Configurations tried tonight by BDI: 2**
(swing1130-L20 = 1, SECDIR-1130 = 1); cumulative about 10,082 → **about 10,084**. Both were pre-registered and pushed
before scoring (f3a57d733a, 65d6f1349e). The locked block 2024-11-01..2025-02-28 was not read. Scratch under
scratchpad/s1130 (journals, 1-min / 5-min SIP bars, the MOVEHUNT_1127 build), deleted after. Tonight's other work is
cited, not redone: the nightly loop, the consultant check-in and the forward logs (owner inbox 2026-11-30),
research/turns_1130, lockin_1130, pileup_1130, vprimary_1130, solo_1130, arena_1130.*

**Rule changes in the window (ledger).** **Effective today:** 11-30 AV50 / ETF-STOP50 (Primary `NM-ETF-late-dip-di-long`
burst stop; it did not trigger, 2 NM lots) and the 11-27 Friday-review moves (GEN-261029-01 to the Graveyard, 3 Graveyard
retirements). Inside the 10-06..11-27 day-type window: 10-28 Primary sizing, 10-29 −2R latch, 11-12 LR8 costs, 11-16
ROT1, 11-17 TSZ1, 11-19 C3 Epoch 1, 11-20 stop rounding / FOOTRACE-EXIT, 11-21 cost-basis fix, 11-23 ST7 out of Primary
and BRAKE-BURST, 11-27 GYH V1+V3 / GEN seed / ROT-B3 (outside Primary). Per-day averages below mix these.

**Market: a quiet index day with a sector rotation.** SPY low −0.44% from its open at 10:33, +0.43% at 13:20, +0.47% at
15:50, then −0.43% in the last 9 minutes (month-end close) to −0.04% on the 1-min close (daily bar open→close +0.15%:
**quiet** by the ±0.25% rule); QQQ +0.33%, IWM −0.55%. Cyber / software led all day (CIBR +3.16%, IGV +1.81% at 13:20);
staples, health, biotech, utilities lagged (XLP −1.79 pts, XLU −1.05, XBI −0.87, KRE −0.90 vs SPY at 15:00) and then
bounced into 15:50 (XBI −0.58% → +0.19% from its open, XLV −0.47% → −0.17%).

## 0a Move Hunt (research/bdi/moves/moves_1130_out.txt; moves.csv +100 rows; precursors_1130_k05_out.txt)
moves.py unchanged, all 10 accounts (592 trades on 390 symbols), 1,267 liquid names, top 25 per side.

| Set | 11-30 | 11-27 (last session, half day) |
|---|---|---|
| All movers | **1/50 = 2%, +0.13R** | 1/50 = 2%, +0.96R |
| Tradable (blackout removed) | **1/50 = 2%, +0.13R** | 1/50 = 2%, +0.96R |

- **Catch:** Honeywell `HON` short (Graveyard Failed Prior-Day-Low Break Short, 0.05 ATR `CWT14-failbrk-pdl-p05-R2A-short`, +0.13R).
  Graveyard origin, so the catch counts here but not on the leaderboard. Long side 0 of 25.
- **What was known at the decision point:** **33 of 50 movers were decided 09:35–09:45**, before the ≥ 09:50 entry rule
  (shorts 20 of 25, 18 at 09:35). **The short side was a sector move:** 10 of 25 were health / biotech names (United
  Therapeutics `UTHR` 1.45 ATR, Viridian `VRDN`, BioMarin `BMRN`, BridgeBio `BBIO`, BioNTech `BNTX`, Incyte `INCY`, Bio-Rad
  `BIO`, AstraZeneca `AZN`, Biogen `BIIB`, Exelixis `EXEL`) as XBI / IBB fell about 1% by 10:00 while SPY was flat; the
  rest were defensives (ATO, WEC, CINF, KDP). **The long side had a cyber / software cluster at 10:00–10:20** (Palo Alto
  `PANW`, F5 `FFIV`, Zscaler `ZS`, Cloudflare `NET`, AppLovin `APP`, Guidewire `GWRE`) with CIBR, plus scattered names
  (Brookfield Infrastructure `BIP` 1.79 ATR at 14:40).
- **Miss reasons (all set):** no setup signalled 27, traded outside the move 12, blackout 6 (none on the event day),
  skipped 3 (Casey's `CASY` short "size < 1 share after liquidity cap", VeriSign `VRSN` long "setup daily loss limit",
  Clear Secure `YOU` long spread 40 bps), wrong side 1 (NET, −1.08R).
- **Precursor scan (K 0.5 ATR, hindsight labels, one day):** in-play is the precursor again — 5-min ATR as a share of the
  daily ATR (vol_exp) q5 lift 2.75× long / 3.57× short (q1 0.22× / 0.03×), rvol q5 2.2×, range so far q5 1.9×. That is
  the "which names" half (turns_1130: speed / volume / stretch predict a big move, AUC 0.73–0.77, not its side; the K6
  ranker already does it). The side came from the sector, which is what SECDIR-1130 tests (step 3).

## 0b Swing autopsy: Primary (research/bdi/1130/swings.py → swings_out.txt, timeline_p.csv; method unchanged)
Copy of the 11-25 script with today's date; HYMC / LFTO 1-min bars from a separate SIP pull (below the $60M fetch floor).
- **Close:** **+2.08R after costs**, Alpaca −$169.20 (nightly), 37 lots (35 short). **Mark (1-min, no costs while open):
  trough −5.55R at 13:20, peak +9.17R at 14:59** (the monitor's −6.19R at 13:21 and +11.0R at 15:00 use the runner's
  own marks). Realised path never above +2.08R.

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| **11:29 → 13:20 (into the trough)** | **−7.39** | −3.57 | −0.85 | −0.67 | −2.30 |
| 13:20 → 13:36 (the turn) | +9.10 | +5.76 | +1.87 | −0.24 | +1.70 |
| 14:04 → 14:47 | +8.41 | +3.38 | +1.11 | +0.11 | +3.81 |
| **14:59 → 15:44 (the give-back)** | **−10.99** | −5.97 | −3.13 | 0.00 | −1.89 |
| 13:20 → 15:59 (trough → close) | +7.63 | +0.07 | +1.72 | −0.08 | +5.92 |

- **Timeline (5-min, open R / realised R / SPY % from its 09:30 open / longs-shorts / net beta R per +1% SPY):** 11:29
  +1.84 / 0 / −0.18% / 0-4 / −1.9 · 11:59 +0.09 / −1.14 / −0.08% / 0-7 (HYMC lots 1–4 in) · 12:24 −0.54 / −2.22 / +0.09%
  / 0-11 (L3 latched 12:16) · 12:59 −2.21 / −2.22 / +0.27% / 0-22 (the RW3 / RW5 burst, 15 lots on 8 shared names
  12:55–13:07) · 13:19 −2.86 / −2.31 / +0.36% / 0-26 / −19.3 · 13:34 +5.21 / −2.31 / +0.12% · 14:19 +8.43 / −3.42 /
  +0.12% / 2-30 / −23.7 · 14:59 +11.76 / −2.59 / +0.06% / 2-29 / −23.4 · 15:44 −0.58 / −1.24 / +0.32% · 15:54 +5.26 /
  −3.67 / +0.35%.
- **Top 5 names, trough leg (−6.53R of −7.39R):** Hycroft Mining `HYMC` (Gap-Down Recovery Fade `L3-gap-slope-fromopen-FD`)
  −3.85R; Verisk `VRSK` (Gap-Down Pop Fade `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD`) −1.06R; Netflix `NFLX` (RW5) −0.71R;
  Barrick `B` (Gap-Down Pop Fade, Heavy Selling `RW3-gapdn-rsi5pop-flowsell-short-FD`) −0.47R; American Tower `AMT` (RW5)
  −0.44R. By setup: L3 −3.70, RW5 −2.35, RW3 −1.34.
- **Top 5 names, give-back leg (−4.46R of −10.99R):** Consumer Staples SPDR `XLP` (RW5) −1.17R; Chipotle `CMG` (RW3) −1.02R;
  Global Payments `GPN` (RW3) −0.78R; Direxion Daily Biotech Bear 3x `LABD` (`NM-ETF-late-dip-di-long`) −0.77R; Netflix `NFLX` (RW5) −0.73R.
  By setup: RW5 −5.37, RW3 −4.41, NM-ETF −0.82, L3 −0.38. No entries inside the leg.
- **Cause (one line):** into the trough, **market beta (48%) plus the HYMC same-name restack** (four L3 shorts, all
  stopped); the late give-back was **market (54%) plus the losing sectors' bounce (28%)** on a −23R-per-1% all-short book.
- **What turned it:** SPY topped at +0.43% at 13:20 and fell to +0.07% by 13:36; the RW3 / RW5 burst entered at SPY's high
  (12:55–13:07) paid at once (+5.75R RW5, +3.16R RW3 in 16 minutes). The −2R latch had stopped L3 at 12:16 (9 HYMC
  re-signals blocked, what-if −8.1R, nightly 6c). The RW lots then carried the book to +9.17R by 14:59.
- **Lead:** **swing1130-L20, losing-sector late short cover** (hypotheses.jsonl, pre-registered before the run; L15's
  mechanism at sector level and 15:00, lineage L15 + L20 = 2): at 15:00 close every open short whose point-in-time sector
  ETF is ≤ −0.75 pts vs SPY from the open. Pass bar fixed: VALID day-t ≥ 2.0, TRAIN > 0, VALID w/o best day > 0, ≥ 60%
  of families better, beats the mirror per lot. **Backtest (research/bdi/1130/l20_bt.py → l20_bt_out.txt, bt_lab1104,
  140,342 short lots open at 15:00, 15.5% in a losing sector, 1 config): FAIL.** TRAIN −204.2R (−0.033 per lot, t −0.54);
  VALID +199.1R (+0.014, **t 0.46**, w/o best day −29.1R); LATE +218.7R (+0.138, t 2.30; 22 sessions, not a gate);
  families 4 better / 4 worse; setups 18 better (+376.4R) / 17 worse (−169.0R); only the mirror gate passes (+0.014 vs
  −0.018 per lot). Primary's family on VALID: L3 −39.3R (424 lots), RW3 +17.5R (284), RW5 +1.6R (299). By ETF the sign
  depends on the sector (SMH +256.4R, XLK +98.5R, IGV +90.3R vs GDX −106.6R, XLB −91.5R, XLV −33.5R): no general
  losing-sector reversal. **Forward shadow** (fwd_l20.py, journal-only, every later session): day 0 in-sample +9.37R on
  23 lots (65% better; Primary +1.46R on 3), sectors KRE / XBI / XLP / XLU.
- **Merges:** the HYMC stack is the 4th instance of `swing-same-name-restack` in 6 sessions (PLMR / UNH 11-23, PTLO 11-24,
  PANW 11-27); its test is L3REFIRE-1127 and the remedy sits with the owner's L3-OUT / LATCH-OPEN cards, so no duplicate
  lead. The RW burst at SPY's high is a counter-index entry (L6 forward, below).
- **Forward tallies:** L1 no NS5 longs; L2 no trigger; L3 not qualifying (SPY −0.14%, IWM −0.47% at 10:00); **L6**
  counter n 58 +0.173R vs others n 534 −0.155R (+0.327; running 15 sessions: counter minus others −0.062 per session,
  t −0.46, 7 of 15 positive); L15 +0.54R on 20 lots (Primary −1.28R on 5), 6 of 10 out-of-sample sessions, 3 of 6 > 0,
  pooled −46.09R; L19 no trigger (9 family symbols stopped, below 10); L20 day 0 above. L13 LATCH-CLOSE not re-tallied.
- **Lead count:** 35 rows in hypotheses.jsonl (18 swing L-leads + accumulating types); 1 L-lead added (L20, failed).
  Best forward lead still **L13** (LATCH-CLOSE, +302.7R over 7 sessions to 11-20, `1 day` 69%; with the owner).

## 0 Per-account lines (11-30; research/bdi/1130/acct.py → acct_out.txt)
R = journal R after costs; $ = Alpaca day P/L (nightly). Peak = realised running peak (exit order). Day-type columns = avg
R per traded session 10-06..11-27 by SPY open→close (up / quiet / down; sessions). Today is a **quiet** day.

| Account | $ | Trades | Avg R | Total R (L / S) | Peak (time) | Best setup | Worst setup | Up / Quiet / Down per day |
|---|---|---|---|---|---|---|---|---|
| Primary | −$169 | 37 | +0.056 | +2.08 (−1.06 / +3.13) | +2.08 (15:56) | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD +3.45 (17) | L3-gap-slope-fromopen-FD −3.35 (5) | −11.45 (13) / −4.70 (12) / +4.74 (13) |
| On Deck | +$15 | 16 | −0.079 | −1.26 (+1.63 / −2.89) | +0.21 (11:03) | NS1-rsidip-rsi5pop-long +0.93 (3) | L3-gap-slope-rsi5hi-FD −2.03 (2) | −48.06 / −15.74 / −10.58 |
| Testing A | −$30 | 50 | −0.155 | −7.76 (−5.16 / −2.59) | +0.04 (11:25) | GEN-261028-04-ORBfailUp-…-LATE-…-holdtr-long +1.72 (2) | GEN-261023-07-…-LUNCH-BRvwgt0p7-hold-long −6.31 (26) | −31.80 / −15.21 / −31.77 |
| Testing B | +$43 | 15 | +0.060 | +0.91 (+2.30 / −1.40) | +2.51 (12:10) | LD1-ns1-breadthup-t05s1-long +0.97 (3) | GEN-261026-08-…-OPEN-SPYup-holdtr-short −1.96 (5) | −24.34 / +2.40 / +3.19 |
| Testing C | −$59 | 21 | −0.208 | −4.38 (+1.43 / −5.80) | +0.31 (11:18) | LD7-ns1-idxturn-holdtr-long +1.26 (3) | GEN-261022-04-…-OPEN-BRvwlt0p5-t1s1-short −5.45 (8) | −27.80 / −1.17 / −19.38 |
| Testing D | +$49 | 65 | +0.035 | +2.27 (+6.56 / −4.29) | +8.53 (12:55) | CWT14-failbrk-orl-p10-long-WB5 +7.38 (53) | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 −2.37 (3) | +0.34 / — / −3.37 |
| Testing E | −$133 | 49 | −0.178 | −8.73 (−4.39 / −4.34) | −0.07 (11:35) | NM-ETF-late-dip-di-long-WB4 +0.14 (1) | ULT-05-withgap-cont-long −3.03 (37) | −27.89 / — / −1.64 |
| Testing F | −$105 | 68 | −0.160 | −10.87 (+1.27 / −12.14) | +0.27 (10:45) | NS4-pm-vwap-reclaim-oversold-short-FD +2.02 (1) | RW7-gapdn-bounce-early-short-FD −5.35 (26) | −80.68 / — / +1.25 |
| Gen | −$23 | 35 | −0.220 | −7.71 (−6.53 / −1.19) | −1.19 (11:40) | GEN-261125-09-NewLOD-…-MID-SPYdn-t1s1-short −1.19 (1) | GEN-261125-10-ORBfailUp-…-PM-QQQgt0p3-holdtr-long −5.25 (8) | −24.33 / −24.40 / −28.85 |
| Graveyard | −$21 | 236 | −0.157 | −37.06 (−21.43 / −15.64) | +1.98 (10:21) | GEN-261022-01-ORBfailUp-…-AM-SPYdn-hold-long +7.63 (20) | CWT14-failbrk-orl-p05-long −19.73 (36) | −38.09 / −25.12 / −84.03 |

- Primary is green in R but red in dollars: RW lots carry about $15–45 per R (notional-capped), L3 / NM lots about $85–100
  (nightly). Peak vs close in the table is the realised path; the mark peaked at +9.17R (14:59).
- **COVERAGE:** Primary's quiet-day average was −4.70R over 12 sessions; today's +2.08R is above it. Up days remain the gap
  (−11.45R over 13).
- **Today's win:** Primary closed green in R (+2.08R after costs) after a −5.55R trough, the RW pair turning the book when
  SPY topped at 13:20 and the −2R latch stopping the HYMC restack at 4 lots (~8R saved). Research step: the sector lead is
  the first direction signal on the K6 big-mover list that beats its own anti-control (paired +0.07R CHECK / +0.10R T2
  per trade, gross turns positive), though it does not clear costs (SECDIR-1130, step 3).

## 1 Patterns (research/bdi/patterns.csv +162 loser rows; research/bdi/1130/patterns.py → patterns_out.txt)
Accounts Primary, On Deck, Testing A–F (321 trades). Classifier unchanged.
- **Never worked −45.0R (66 lots)** leads, then small-MFE-then-failed −17.0R (21), late hold −15.4R (43), gave back gains
  −11.3R (19), wrong side after a big swing −5.9R (13).
- Primary: never worked −5.6R (the 4 HYMC stops), gave back −2.0R, late hold −1.2R, small MFE −1.1R.
- **Stacking:** lot 2+ 19 trades **−0.593R** vs lot 1 302 trades −0.055R (11-27: −0.206 vs −0.159). HYMC lots 2–4 are
  most of it (`swing-same-name-restack`).
- **Leveraged / inverse by underlying:** Primary LABD (XBI inverse, long = short biotech) −1.13R on the day biotech bounced
  late; SOXS (SOXX inverse) small across 6 accounts (+0.03..+0.14R each). Same-symbol pairs RW3 + RW5 (8 names held by both)
  made money today (+4.4R burst, nightly).
- Exposure: short-market positions 169 −0.184R vs long-market 152 +0.022R.

## 2 Recurring patterns → rules
- Same-name restack (4 in 6 sessions): one hypothesis; L3REFIRE-1127 tests it; remedy with the owner (L3-OUT / LATCH-OPEN).
- Late give-back on an all-short book: L15 (stock-level, 15:30) and now L20 (sector-level, 15:00) both fail on 2 years;
  book-level lock-ins are LOCKIN-1130 (nothing beats trading less). No further exit variant from BDI on this swing type
  unless the owner asks (guarded: lock-in / hedge category).
- Sector-move days (11-18 managed care, 11-30 biotech / cyber): the group itself (mh-1102, 16 configs) and its laggards
  (MH4, 16) failed; tonight the sector lead as a side signal for big movers (SECDIR) also fails after costs.

## 3–4 Tested idea: SECDIR-1130 K6 mover list traded with the sector lead (CAPTURE: sector moves) — FAIL
Pre-registration research/bdi/1130/SECDIR_PREREG.md (pushed before scoring); research/bdi/1130/secdir_bt.py →
secdir_bt_out.txt. MOVEHUNT_1127 build / K6 / trade code unchanged by import (K6 refit = the frozen coefficients exactly);
1-min caches (cache_hist FIT / CHECK, cache_fresh T2); LIVE-L costs (LR8 reported); ETB-only shorts; lineage 15, bar 2.33.
- Rule: K6 top-20 at 09:50 whose point-in-time sector ETF leads / lags SPY by ≥ 0.30 pts from the open (42% of list rows);
  trade in the sector's side (S1 continuation if it matches the name's 09:50 direction, else S2 fade), stop / 15:55.
- **SECDIR:** FIT n 926 −0.099R; **CHECK n 2,684 −0.056R** (t −1.99, gross +0.021, w/o best −0.063); **T2 n 3,336
  −0.058R** (t −1.97, gross +0.034). Long / short and S1 / S2 legs all negative (−0.047..−0.065).
- **ANTI control (same symbol-days, against the sector):** CHECK −0.125R, T2 −0.152R. **Paired SECDIR − ANTI:** FIT +0.016
  (t 1.57), CHECK +0.071 (t 0.84), T2 +0.097 (t 2.27).
- 0 of 4 gates pass. **Salvage:** the sector lead carries real side information for names about to move big (gross from
  about −0.01 to +0.02–0.03R per trade), but costs (about 0.08R LIVE-L) take it. Usable only as one input next to other
  side signals, not alone. Backlog `bdi1130-secdir-k6-sector-lead`, parked.

## 5 Decision
None. Neither test passed; no Testing suggestion. Open owner cards not repeated.

## Weekly KPI (BDI, week 11-30..; 1 session so far)

| Ideas tested | Passed research | Passed live |
|---|---|---|
| 2 (L20, SECDIR-1130; 2 configs) | 0 | 0 |

Educational only — not financial advice.
