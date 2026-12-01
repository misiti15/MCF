# BDI daily 2026-12-01 (Tuesday): CAPTURE / COVERAGE — last session before ARENA

*Educational only — not financial advice. Live figures are **paper** results. **Configurations tried tonight by BDI: 2**
(swing1201-L21 = 1, SECPERSIST-1201 = 1); cumulative about 10,155 → **about 10,157** (chain from the NOTES: 9,985 +
PILEUP 97 = 10,082, + ARENA 21, + BDI-1130 2, + scout-1130 6, + OPTIONS-1201 44 ≈ 10,155; studies that report no single
number, e.g. SOLO / BOARDQ inside the Board work, may be double-counted or missing, so "about"). Both were pre-registered
and pushed before scoring (74fd2436a9). The locked block 2024-11-01..2025-02-28 was not read. The STACK-NULL
pre-registration (the consultant's action, research/stacknull_1201/PREREG.md, 2 configs) is written and pushed tonight
but **not scored** (12-02..12-15, frozen). Scratch under scratchpad/s1201 (journals, 1-min / 5-min SIP bars, frames),
deleted after. Cited, not redone: the nightly loop, the consultant check-in and the forward logs (owner inbox 2026-12-01),
research/options_1201, pileup_1130, boardq_1130, solo_1130, vprimary_1130, turns_1130, lockin_1130.*

**Rule changes in the window (ledger).** **In effect today:** 11-30 AV50 / ETF-STOP50 (NM-ETF did not fill) and the
11-27 Friday-review moves. **From 12-02 (after every figure here):** ARENA-U2 rulebook (−2R closed per-setup stop, −20R
halt, 0.15R cost filter, 1R = 0.125% of equity in every non-Graveyard account), SHOCK-V, ARENA-MAP (26 moves),
ARENA-RETIRE (Primary → Testing H, On Deck → Testing G), TOP30 priority, T1X2 (SOXX sell) and the Board shadows.
Inside the 10-06..11-30 day-type window: 10-28 Primary sizing, 10-29 −2R latch, 11-12 LR8 costs, 11-16 ROT1, 11-17
TSZ1, 11-19 C3 Epoch 1, 11-20 stop rounding / FOOTRACE-EXIT, 11-21 cost-basis fix, 11-23 ST7 out of Primary and
BRAKE-BURST, 11-27 GYH / GEN seed / ROT-B3, 11-30 AV50. Per-day averages below mix these.

**Market: a gap-up grind led by tech.** SPY gapped +0.47%, set its low −0.27% from its open at 10:14, then ground up
to +0.57% at 15:49 and closed +0.44% from its open on the 1-min close (daily bar +0.48%: **up** day by the ±0.25%
rule; +0.96% vs the prior close). QQQ +1.33% from its open (low −0.21% at 09:37), IWM +0.25% (low −0.87% at 10:14).
At 15:00 health care was the day's loser (XLV −1.94 pts vs SPY, XLRE −1.54, KRE −1.32, XLP −1.17, XLF −0.87, GDX −0.89).

## 0a Move Hunt (research/bdi/moves/moves_1201_out.txt; moves.csv +100 rows; precursors_1201_k05_out.txt)
moves.py unchanged, all 10 accounts (789 trades on 507 symbols), 1,273 liquid names, top 25 per side.

| Set | 12-01 | 11-30 |
|---|---|---|
| All movers | **3/50 = 6%, −0.83R** | 1/50 = 2%, +0.13R |
| Tradable (blackout removed) | **3/50 = 6%, −0.83R** | 1/50 = 2%, +0.13R |

- **Catches:** Summit Therapeutics `SMMT` long (Testing C Bull Flag `CWT12-flag-s1-long`, −1.02R; the move was +15%,
  1.74 ATR, and the lot stopped), General Motors `GM` long (Testing D `CWT14-failbrk-orl-p10-long-WB5` +0.09R, GY
  orl-p05 −0.01R), Watsco `WSO` short (GY `CWT14-failbrk-pdl-p05-R2A-short` +0.11R; Testing F RW7 also shorted it
  later, −1.18R). Wrong-direction trades on movers: 11 (−9.38R), e.g. Interactive Brokers `IBKR` 3 longs into a 1.45
  ATR drop, Lennox `LII` 3 longs (the short was skipped "opposite side held").
- **What was known at the decision point:** 24 of 50 movers were decided 09:35–09:45, before the ≥ 09:50 entry rule
  (longs 9, shorts 15). **The short side was a sector move for the second day running:** 13 of 25 were health-care /
  life-science names (Cardinal Health `CAH` 1.93 ATR, United Therapeutics `UTHR`, IQVIA `IQV`, ICON `ICLR`, Medpace
  `MEDP`, Zimmer `ZBH`, Charles River `CRL`, Repligen `RGEN`, West Pharma `WST`, Thermo Fisher `TMO`, Zoetis `ZTS`,
  McKesson `MCK`, Danaher `DHR`), 10 decided by 09:45. **The long side had two clusters:** truckers / rails (Old
  Dominion `ODFL`, Saia `SAIA`, CSX, J.B. Hunt `JBHT`, XPO) at 10:00–10:20 and cruise lines (Norwegian `NCLH`,
  Carnival `CCL`, Royal Caribbean `RCL`) at 09:35, plus software (Datadog `DDOG`, Manhattan `MANH`, Procore `PCOR`).
- **Miss reasons (all set):** no setup signalled 23, traded outside the move 11, skipped 7 (burst brake 2: CSX, RCL;
  spread 2: IQV, ICLR; opposite side held 1: LII; missed-trigger 1: CHRD; target passed at quote 1: MCK), wrong side
  only 4, blackout 2 (Copart `CPRT`, event day).
- **Precursor scan (K 0.5 ATR, hindsight labels, one day):** in-play again — vol_exp q5 lift 3.62× long / 2.57× short
  (q1 0.13×), atrPct q5 2.24× / 1.45×, rvol q5 1.50× / 1.58×. Same "which names, not which side" read as turns_1130;
  the side again came from the sector, which is what SECPERSIST tests (step 3).

## 0b Swing autopsy: Primary (research/bdi/1201/swings.py → swings_out.txt, timeline_p.csv; method unchanged)
Copy of the 11-30 script with today's date; REF / MWH / LFTO / AMZZ 1-min bars from a separate SIP pull (below the $60M
fetch floor).
- **Close:** **−8.17R after costs**, Alpaca −$89.17 (nightly), 32 lots, **all short**. **Mark (1-min, no costs while
  open): never above 0R; trough −10.96R at 14:03** (the monitor's −12.42R at 14:21 uses the runner's marks after costs).
  Realised-path peak +1.29R at 12:00 (acct.py). Path checked against the monitor: 0R 10:21 → −2.24R 11:21 → −1.25R 12:21
  → −5.60R 13:21 → −12.42R 14:21 → −7.63R 15:21 → −8.17R close (matches the inbox).

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 10:56 (the RW3 burst) | −4.71 | −2.45 | −1.24 | −1.27 | +0.25 |
| **12:58 → 14:03 (into the trough)** | **−9.17** | −1.53 | −0.60 | −0.68 | **−6.36** |
| **09:50 → 14:03 (open → trough)** | **−10.96** | −2.75 | +0.41 | −1.43 | **−7.20** |
| 14:03 → 15:59 (trough → close) | +2.80 | +0.86 | +0.02 | −0.16 | +2.08 |

- **Timeline (5-min, open R / realised R / SPY % from its open / shorts / net beta R per +1% SPY):** 10:49 −1.28 / 0 /
  +0.30% / 7 / −6.4 (RW3 burst 10:40–10:55, after SPY's 10:14 low) · 11:49 −3.14 / −0.39 / +0.41% / 17 / −14.8 ·
  12:19 −1.30 / −0.01 / +0.24% / 12 · 13:04 −3.90 / −1.25 / +0.37% / 17 (REF ×3, MWH ×2 in) · 13:34 −2.15 / −5.12 /
  +0.33% (REF 3 lots stopped 13:30) · 14:04 −4.65 / −6.21 / +0.48% / 18 / −12.1 · 14:34 −0.67 / −4.13 / +0.40% (LFTO ×3
  targets) · 15:49 −2.42 / −6.32 / +0.57% / 7.
- **Top 5 names, trough leg 12:58→14:03 (−8.00R of −9.17R):** `REF` (Gap-Down Recovery Fade
  `L3-gap-slope-fromopen-FD`) −3.70R; `MWH` (L3) −1.96R; Omnicom `OMC` (RW5 −0.81R, RW3 −0.81R, the shared lot);
  United Airlines `UAL` (RW3) −0.73R. By setup: L3 −5.49, RW3 −2.79, RW5 −0.88. 6 entries inside the leg.
- **First leg 09:50→10:56 (−4.71R):** 12 RW3 / RW5 entries, all short, final avg −0.546R; top names `IGV` −0.87R,
  Hilton `HLT` −0.79R, Dynatrace `DT` −0.57R, `UAL` −0.56R, Trimble `TRMB` −0.55R (all RW3). The burst came after SPY's
  10:14 low had been reclaimed.
- **Cause (one line):** this was **not** mainly market beta: from 09:50 to the 14:03 trough the market part was only
  25% (−2.75R) on an all-short book in a +0.5% grind; **66% was stock-specific (−7.20R), led by the L3 REF / MWH
  3-lot same-name stacks (−5.62R)**, with the RW3 10:40–10:55 burst into a reclaimed index low adding −4.71R early.
- **What turned it:** the 14:03→14:36 bounce (+6.26R): LFTO 3 L3 targets (+2.55R), UAL / J RW3 targets; the lot cap
  had blocked 9 REF / MWH re-fires (what-if −7.76R, nightly), the −2R latches stopped all three short setups by 14:20.
- **Lead: swing1201-L21, within-setup same-name stack lots vs a matched random null** (hypotheses.jsonl, pushed before
  the run in 74fd2436a9; it is the two-year lab leg of the consultant's STACK-NULL config SN-A, so it coordinates
  rather than duplicates; lineage 16, bar 2.35). STOP2 item 1 flagged: within-setup, not a cross-setup cap.
  **Backtest (research/bdi/1201/l21_bt.py → l21_bt_out.txt, bt_lab1104, 1,165,576 lab lots, 95 setups, 1 config):
  FAIL, opposite sign.** Stack lots (4.2%) average **−0.009R vs −0.072R** for the other lots. Dropping them is worse
  than dropping the same number of random lots of the same setup-day: TRAIN SV −693.4R (t −2.56), **VALID SV −424.9R
  (t −3.08, 0th percentile of the null)**; LATE (10-06..11-04) flips: stack −0.238R vs −0.072R, SV +10.5R (t 0.28, 59%
  of days > 0, best day 176% of it). VALID families 1 better (MF +11.4R) / 3 worse (RW −39.3, NS −73.9, L −319.6);
  setups 2 better (+21.9R) / 5 worse (−442.4R; L3 −200.5, L3-rsi5hi −119.1, NS3-FD −68.4). **Caveat:** the lab lists
  are uncapped (74% of L3's lab lots are stacks; live caps 3 lots per name) and RW3 / RW5 have no lab stacks, so the
  lab says "a later lot in the same move is not a worse trade on average", not that live 2–3-lot stacks are fine.
  **Forward shadow** (fwd_l21.py, journal-only, every session; STACK-NULL is the frozen score): day 0 in-sample, 9
  non-Graveyard accounts, 13 stack lots −0.279R vs −0.156R for the rest, drop-stack +3.62R vs random +2.19R (68th
  percentile), SV +1.44R. Primary's 7 stack lots −1.41R (REF / MWH lots 2–3 −5.02R, TENB / LFTO +2.61R).
- **Merges:** REF and MWH are the 5th and 6th instances of `swing-same-name-restack` in 7 sessions; test = STACK-NULL
  (12-02..12-15). The RW3 burst after the index low is the short-side mirror of nightly-1201-burst-brake-index-turn
  (evidence added there, no new lead). OMC (RW3 + RW5 shared stop, −2.18R) is gb-1019 / STACK-NULL config SN-B.
- **Forward tallies:** L1 no NS5 longs; L2 no trigger; L3 not qualifying (SPY +0.35%, IWM −0.12% at 10:00); **L6**
  counter n 165 −0.151R vs others n 624 −0.108R (−0.043; running 16 sessions: −0.061 per session, t −0.48, 7 of 16
  positive); L15 −0.33R on 9 lots (Primary 0 lots in −2% names); L19 no trigger (15 family symbols stopped, never 10 in
  10 minutes); **L20 first out-of-sample day +2.79R on 33 lots (73% better; Primary +0.53R on 3)**, sectors GDX / KRE /
  XLF / XLP / XLRE / XLV (map now from SIP daily bars, the history file ends 11-04; fwd_l20.py notes it); L21 day 0 above.
- **Lead count:** 36 rows in hypotheses.jsonl (19 swing L-leads + accumulating types); 1 L-lead added (L21, failed).
  Best forward lead still **L13** (LATCH-CLOSE, with the owner).

## 0 Per-account lines (12-01; research/bdi/1201/acct.py → acct_out.txt)
R = journal R after costs; $ = Alpaca day P/L (nightly). Peak = realised running peak (exit order). Day-type columns =
avg R per traded session 10-06..11-30 by SPY open→close (up / quiet / down; sessions). Today is an **up** day.

| Account | $ | Trades | Avg R | Total R (L / S) | Peak (time) | Best setup | Worst setup | Up / Quiet / Down per day |
|---|---|---|---|---|---|---|---|---|
| Primary (→ H) | −$89 | 32 | −0.255 | −8.17 (0 / −8.17) | +1.29 (12:00) | L3-gap-slope-fromopen-FD −1.58 (14) | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD −3.30 (5) | −11.45 (13) / −4.18 (13) / +4.74 (13) |
| On Deck (→ G) | −$29 | 22 | −0.073 | −1.60 (+0.82 / −2.42) | +0.78 (14:12) | orb20_a +0.18 (2) | L3-gap-slope-rsi5hi-FD −0.71 (4) | −48.06 / −14.29 / −10.58 |
| Testing A | −$172 | 52 | −0.424 | −22.06 (−11.61 / −10.45) | +0.58 (10:14) | GEN-261020-08-…-OPEN-QQQup-t05s05-long +0.09 (1) | GEN-261029-04-…-LUNCH-SPYgt0p25-hold-long −7.46 (9) | −31.80 / −14.47 / −31.77 |
| Testing B | −$7 | 16 | −0.081 | −1.30 (+1.99 / −3.29) | +0.99 (10:14) | GEN-261028-05-…-LAM-QQQgt0p6-holdtr-long +3.01 (4) | RW5-heat30-…-gapdn-short-FD-RQa-1230 −3.15 (5) | −24.34 / +1.65 / +3.19 |
| Testing C | −$35 | 41 | −0.234 | −9.58 (−2.10 / −7.48) | +0.85 (10:14) | RW6-ns2-up3-short-FD +1.75 (6) | RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 −3.66 (12) | −27.80 / −2.77 / −19.38 |
| Testing D | −$16 | 45 | −0.116 | −5.22 (−0.60 / −4.62) | +2.53 (11:24) | GEN-261029-10-…-OPEN-BRvwgt0p5-t1s1-short +0.75 (2) | RW5-heat30-…-gapdn-short-FD-WB4 −2.49 (6) | +0.34 / +2.27 / −3.37 |
| Testing E | −$58 | 46 | −0.063 | −2.88 (−4.31 / +1.43) | +1.22 (10:14) | GEN-261026-03-NewLOD-…-LUNCH-BRopgt0p5-holdtr-short-WB1 +1.71 (1) | ULT-05-withgap-cont-long −2.77 (34) | −27.89 / −8.73 / −1.64 |
| Testing F | −$24 | 41 | −0.203 | −8.32 (−2.64 / −5.68) | +0.72 (12:09) | L3-gap-slope-fromopen-FD-RQa-1230 +0.90 (4) | RW7-gapdn-bounce-early-short-FD −3.84 (19) | −80.68 / −10.87 / +1.25 |
| Gen | +$22 | 115 | −0.056 | −6.46 (−4.84 / −1.62) | +0.14 (11:16) | GEN-POD1022-01-thrasher-breadth-thrust-stocks-holdtr-long +10.62 (30) | GEN-261125-04-…-LUNCH-QQQgt0p3-hold-long −10.44 (68) | −24.33 / −22.32 / −28.85 |
| Graveyard | +$77 | 379 | −0.071 | −26.74 (−16.26 / −10.49) | +9.99 (10:53) | GEN-261022-01-ORBfailUp-…-AM-SPYdn-hold-long +15.96 (30) | CWT14-failbrk-orl-p05-long −19.66 (159) | −38.09 / −26.82 / −84.03 |

- Figures match the nightly (Primary −8.17R, RW3 −3.29R, RW5 −3.30R, L3 −1.58R; all accounts −92.3R on 789 lots).
  Primary's worst / best by R are RW5 −3.30R and L3 −1.58R (L3 is +$83 because its lots carry ~$56 per R vs ~$31–36
  for RW, nightly). Day-type session counts are per account (traded sessions only).
- **COVERAGE:** Primary's up-day average was −11.45R over 13 sessions; today's −8.17R is above it (14 up days now,
  −11.22R average). No Primary or On Deck long traded today; the only positive account lines in $ were Gen and the
  Graveyard, both on long bursts entered after SPY's 10:14 low (thrasher +10.6R, ORBfailUp AM +16.0R).
- **Today's win:** capture tripled to **6% (3/50)** from 2%, and the stack problem got a proper test: the lab says a
  later lot in a move is not a worse trade on average (L21), so the live REF / MWH damage goes to the matched-null
  STACK-NULL study (pre-registered tonight) instead of another blanket cap; the existing lot cap blocked 9 more REF /
  MWH re-fires (what-if −7.76R, nightly), so Primary closed 3.3R better than its up-day average.

## 1 Patterns (research/bdi/patterns.csv +166 loser rows; research/bdi/1201/patterns.py → patterns_out.txt)
Accounts Primary, On Deck, Testing A–F (295 trades). Classifier unchanged.
- **Small MFE then failed −46.9R (48 lots)** and **never worked −39.1R (53)** lead, then late hold −15.0R (29), gave back
  gains −14.5R (22), wrong side after a big swing −6.0R (10), stopped then reversed −4.4R (4).
- Primary: small MFE −7.9R, never worked −7.4R (REF / MWH stops), gave back −2.3R, late hold −1.2R.
- **Stacking (8 accounts):** lot 2+ 25 trades −0.148R vs lot 1 270 trades −0.205R — not worse today in aggregate;
  the losers were REF / MWH (Primary lots 2–3 −5.02R; Testing A WB4 REF lots 2–3 −2.59R), the winners LFTO / TENB.
- **Leveraged / inverse by underlying:** small (MSTR / NVDA / VIX ETPs in E, SOXS / SOXL / QLD ±0.3R). No inverse ETF
  in Primary today.
- Exposure: short-market positions 168 −0.242R vs long-market 127 −0.145R (an up day; both negative).

## 2 Recurring patterns → rules
- Same-name restack (6 instances in 7 sessions): one hypothesis; tests = STACK-NULL (live, frozen, 12-02..12-15) and
  L21 (lab, failed with the opposite sign). No new rule from BDI until STACK-NULL is scored.
- Same-side burst after the index has turned against it (12-01 RW3 shorts after SPY's low; 11-30 orl-p05 longs into the
  dip): evidence for nightly-1201-burst-brake-index-turn (both directions); no separate BDI lead.
- Sector-move days (11-18 managed care, 11-30 biotech / cyber, 12-01 health care / life sciences): SECDIR (sector lead
  as a side for big movers) lost to costs; SECPERSIST (day-2 sector moves) is tonight's test (step 3).

## 3–4 Tested idea: SECPERSIST-1201, day-2 sector follow-through (CAPTURE: sector moves; rework of SECDIR-1130)
Pre-registration research/bdi/1201/SECPERSIST_PREREG.md (pushed in 74fd2436a9 before scoring); research/bdi/1201/
secpersist_bt.py → secpersist_bt_out.txt. Engine: 2-year lab frames (E2 screen), production costs with the 09:50 entry
multiplier (`gates.prod_r`, as `lab_trades`), t1s1, one trade per symbol-day; lineage 16, bar 2.35. TRAIN starts 2025-04
(the 60-session map needs history before the month, and the locked gap empties 2024-10 / 2025-03; disclosed).
- Rule: at 09:50, sectors whose ETF lagged (led) SPY by ≥ 0.75 pts yesterday AND lags (leads) by ≥ 0.30 pts from the
  open now; their mapped in-play members (top 5 by vol_exp, own fromOpen on the sector's side) traded with the sector.
- **SECPERSIST:** TRAIN n 1,632 **−0.093R** (t −2.17); **VALID n 2,659 −0.109R** (t −3.46, 169 days, gross −0.062,
  w/o best −0.115); LATE n 305 −0.151R. VALID long n 1,414 −0.022R (gross +0.021); **short n 1,245 −0.207R** (gross
  −0.156, t −4.85).
- **ONE-DAY control (one-day sector moves):** TRAIN −0.129R, VALID −0.060R (long −0.073, short −0.046), LATE −0.118R.
  **SECPERSIST − ONE-DAY on VALID −0.049R per trade** (the bar was +0.05): day-2 persistence is worse, not better.
- By ETF (VALID): only IGV +0.076 (n 290) and XLK +0.014 positive; worst XLY −0.310, XLU −0.294, KRE −0.290.
- **FAIL on every gate.** The mechanism is falsified for shorts: a sector already down two days does not keep falling
  after 09:50 — its in-play laggards bounce (gross −0.156R per short). **Salvage (post-hoc, not tested, not a
  candidate):** the mirror, a day-2 laggard-sector bounce long, would be about +0.16R gross per trade before costs on
  VALID; it would need its own pre-registration with a control (and it overlaps the dip-buy families of longs1020 /
  MH4, which failed). Backlog `bdi1201-secpersist-day2-sector`, parked, with that note. 12-01's health-care shorts
  (day 2 of the 11-30 biotech slide) are, on this read, the exception rather than the rule.

## 5 Decision
None. Neither test passed; no Testing suggestion. Open owner cards not repeated. STACK-NULL is pre-registered for the
consultant's 12-16 read; nothing changes in any account.

## Weekly KPI (BDI, week 11-30..; 2 sessions so far)

| Ideas tested | Passed research | Passed live |
|---|---|---|
| 4 (L20, SECDIR-1130, L21, SECPERSIST-1201; 4 configs) | 0 | 0 |

Educational only — not financial advice.
