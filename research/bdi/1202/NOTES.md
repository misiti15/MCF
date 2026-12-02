# BDI daily 2026-12-02 (Wednesday, ARENA day 1): CAPTURE / COVERAGE

*Educational only — not financial advice. Live figures are **paper** results; R = journal pnl_adj / $ risk (after costs,
LR8). **Configurations tried tonight by BDI: 2** (swing1202-L22 = 1, GUX-1202 = 1); cumulative about 10,157 → **about
10,159**. Both were pre-registered and pushed before scoring (cf72d95631). The locked block 2024-11-01..2025-02-28 was
not read. Descriptive work (Move Hunt, gap-up Move Hunt, candidates by day type, autopsy, patterns, forward tallies) counts
0 configs. Scratch under scratchpad/s1202 (journals, 1-min / 5-min SIP bars, frames), deleted after. Cited, not redone:
the nightly loop (c28b6a03d6) and the consultant check-in (1fd1c9f3de) in research/owner_inbox/2026-12-02.md.*

**ARENA NOTE (12-02).** No Primary or On Deck any more: Testing H (former Primary, mcf-data) and Testing G (former On
Deck, mcf-data-testing) are ordinary arena accounts. Setup-level "Primary" work below uses the **Primary-candidates group**
(top 10 of docs/live/primary_candidates.json, 12-01 membership, 17:18 ET build): their live run-1 lots in every
non-Graveyard account, identical signals once. Anything about a future real primary account needs the owner.

**Rule changes in the window (ledger).** **12-02 ARENA** (ARENA-U2: 1R = 0.125% of equity, −2R per-setup stop on closed
R, −20R account halt, 0.15R cost filter in every non-Graveyard account; ARENA-MAP 26 moves; ARENA-RETIRE Primary → H,
On Deck → G; TOP30; SHOCK-V; T1X2). **From 12-03 HALT-SCALE-1202** (no −20R halt in Testing A–H, the per-setup stop
counts open R, 2.5R × setups backstop; Gen keeps −20R, Graveyard −120R) — after every figure here. Inside the
10-06..12-01 day-type window: 10-28 Primary sizing, 10-29 −2R latch, 11-12 LR8 costs, 11-16 ROT1, 11-17 TSZ1, 11-19 C3
Epoch 1, 11-20 stop rounding / FOOTRACE-EXIT, 11-21 cost-basis fix, 11-23 ST7 out of Primary and BRAKE-BURST, 11-27 GYH
/ GEN seed / ROT-B3, 11-30 AV50 / ETF-STOP50. Per-day averages mix these; records spanning 12-02 must be read in R.

**Market: a quiet tech-down / small-cap-up rotation.** SPY +0.03% from its open on the 1-min close (daily bar +0.12%:
**quiet**); QQQ gapped −0.68% vs the prior close, low −0.68% from its open at 10:24 (1-min), closed −0.09% from its open;
IWM +0.57%. The arena shorted the QQQ recovery (nightly: shorts entered 11:00–12:59 −80.6R).

## 0a Move Hunt (research/bdi/moves/moves_1202_out.txt; moves.csv +100 rows; precursors_1202_k05_out.txt)
moves.py unchanged, all 10 accounts (740 trades on 347 symbols), 1,273 liquid names, top 25 per side.

| Set | 12-02 | 12-01 |
|---|---|---|
| All movers | **0/50 = 0%, +0.00R** (wrong side 5, −3.09R) | 3/50 = 6%, −0.83R |
| Tradable (blackout removed) | **1/50 = 2%, +1.88R** (wrong side 7, −5.25R) | 3/50 = 6%, −0.83R |

- **The catch:** General Motors `GM` short (tradable #20, 0.86 ATR, 13:15→14:29) by Testing F's Generated New-Low Lunch
  Short `GEN-261026-03-NewLOD-...-LUNCH-BRopgt0p5-holdtr-short` +1.88R — a Primary candidate (#3).
- **Moves were small** (top long `GTLB` 2.04 ATR, blackout) and **early: 27 of 50 decided 09:35–09:45**, before the
  ≥ 09:50 entry rule (longs 20 of 25, shorts 7 of 25).
- **What was known at the decision point:**
  - **Earnings (EARN-GO category): 11 of 50 movers were in the blackout, 8 of them on the event day** (GitLab `GTLB` both
    sides, Box `BOX` both sides, Okta `OKTA`, BMO, Macy's `M`, American Eagle `AEO`; Hormel `HRL`, Dollar General `DG`
    and `TTAN` report 12-03).
    C3-EARN (approved 11-18) is still not built; nothing in the arena can trade these.
  - **Rotation longs:** the long list was broad non-tech, decided 09:35–09:45 as QQQ fell and IWM rose — RingCentral
    `RNG`, Liquidia `LQDA`, Hasbro `HAS`, Neurocrine `NBIX`, Royalty Pharma `RPRX`, Wells Fargo `WFC`, SharkNinja `SN`,
    Restaurant Brands `QSR`, Manhattan `MANH`, Paycom `PAYC`, Jazz `JAZZ`, Brinker `EAT`. No setup signalled on 12 of them.
  - **Sector move, short side:** steel — Nucor `NUE` (1.43 ATR, wrong side only: one long), Cleveland-Cliffs `CLF`,
    Steel Dynamics `STLD`, Reliance `RS`, all decided 10:05–10:10, none traded short.
  - Late single-name shorts: LifeStance `LFST` 3.53 ATR from 14:00, Celsius `CELH` 1.94 ATR from 13:45 (2 longs, wrong side).
- **Miss reasons (all set):** no setup signalled 22, blackout 11, traded outside the move 8, skipped 6 (spread 4 —
  `HNGE`, `QNT`, `CACI`, `GDDY`; liquidity-cap size < 1 share `ARGX` long; spread 48% of stop `ARGX` short), wrong side 3.
- **Precursor scan (K 0.5 ATR, hindsight labels, one day):** in-play again — vol_exp q5 lift **3.12× long / 2.85× short**
  (q1 0.01× / 0.14×), atrPct q5 2.43× / 2.25×, rvol q5 2.18× / 2.25×. "Which names" is known; the side came from the
  rotation (non-tech long, steel short) and from earnings.

### mech-gapup-movehunt (queue, C3-MECH study 1, owner priority 1) — descriptive part done tonight
research/bdi/1202/gapup_mh.py → gapup_mh_out.txt (moves.csv 10-29..12-02: 9 SPY gap-up sessions ≥ +0.30%, 7 gap-down,
6 flat; 0 configs). On gap-up sessions movers are **smaller** (1.22 ATR vs 1.39–1.54), **earlier** (70% decided by
09:45; shorts 75%), 34% blackout, and live capture is 5% (21 of 450). Long movers had **gapped up with the index** 66% of
the time (44–51% on other opens) and the +1.5..+8% gappers moved most (1.30–1.38 ATR); only 38% were already moving up at
the decision bar (they pulled back first). Gap-up miss reasons: blackout 154, no setup 129, outside the move 79, skipped
39, wrong side 28. That fed GUX-1202 (step 3).

## 0b Swing autopsy: Primary-candidates group (research/bdi/1202/swings.py → swings_out.txt, timeline_p.csv)
Copy of the 12-01 script; the only change is the input: the 10 members' lots in the 9 non-Graveyard accounts, identical
signals (setup, symbol, side, entry minute) once, combined marked-to-market R (1-min, no costs while open; realised =
pnl_adj). Betas 5-min 11-03..12-01.
- **Close: +11.59R after costs (19 lots, 18 winners), $ +85** — matches the consultant. Lots: Testing D
  `CWT14-failbrk-orl-p10-long-WB5` 8 (+1.18R), Gen `GEN-261023-02-...-PM-BRopgt0p65-hold-long` 5 (+3.81R), Testing E
  `NM-RWR4-ns2-up3-qqqup-slopedn-short` 4 (+3.48R), Testing F `GEN-261026-03-...-LUNCH-...-short` 2 (+3.12R). 6 of 10 did
  not trade. **Mark:** trough **−1.29R at 09:56**, peak **+12.12R at 15:52**; range 13.41R.

| Leg | R | Market | Setup-day mismatch | Bad entries | Stock-specific |
|---|---|---|---|---|---|
| 09:50 → 09:56 (into the trough) | −0.81 | −0.34 | +0.00 | +0.10 | −0.56 |
| **09:56 → 15:59 (the day's swing)** | **+12.87** | +0.91 | +0.12 | +0.18 | **+11.65** |

- **Top 5 names, 09:56→15:59 (+7.75R of +12.87R):** GM (`GEN-261026-03`) +1.88R; Skyworks `SWKS` (`GEN-261023-02`)
  +1.77R; Cerebras `CBRS` (NM-RWR4) +1.57R; CoreWeave `CRWV` (NM-RWR4) +1.29R; Tempus `TEM` (NM-RWR4) +1.25R. By setup:
  NM-RWR4 +4.77, GEN-261023-02 +3.81, GEN-261026-03 +3.12, CWT14-orl-p10-WB5 +1.18.
- **Timeline (5-min: total R / SPY % / QQQ % / longs / shorts):** 09:54 −0.31 / +0.27 / +0.25 / 0 / 3 · 10:19 +3.48
  (all 4 NM-RWR4 shorts at target before QQQ's 10:24 low) · 11:29 +2.27 (3 longs open into the QQQ dip) · 12:29 +3.47 ·
  13:09 +6.12 · 14:49 +8.18 · 15:49 +11.97 / +0.20 / +0.19 / 7 / 1 · close +11.59 (flatten −0.5R).
- **Cause (one line):** the swing was **91% stock-specific (+11.65R of +12.87R)**; the market part was +0.91R. The group
  was **aligned with the index turn**: its shorts (NM-RWR4 09:51–09:54) were done by 10:19, before QQQ's low; its longs
  (CWT14-orl-p10 from 10:19, GEN-261023-02 from 13:01) entered after it. The arena did the opposite (shorts 11:00–12:59
  −80.6R).
- **What turned it:** NM-RWR4's four semis / AI shorts went from −0.98R (09:54–09:56) to +3.48R realised by 10:14 as QQQ
  fell; from 12:24 the afternoon longs ground up with SPY's +0.34% high (12:56) and held into the close (+6.2R 12:19→15:54).
  Giveback (consultant): 5.05R of MFE on 19 lots, 2.47R of it on GEN-261023-02's five flattened afternoon lots.
- **Duplicate check:** this swing is a green, stock-specific swing; it does **not** duplicate the nightly's gap-down
  no-progress exit idea. Note: that idea (and the consultant's action to test it) is in a **guarded category** —
  RESEARCH_RULES rule 26, STOP2 item 3, earlier-exit tunes on gap-down short fades (three earlier-exit classes −0.025 to
  −0.030R per trade, 14 of 15 paired comparisons worse; research/crunch/w5_workbench/RESULTS.md, WB2-GDX-NOTE). BDI did
  not run it; it needs the owner's yes first (note added to the backlog card).
- **Lead: swing1202-L22, shorts after a QQQ morning-low reclaim** (L22_PREREG.md + hypotheses.jsonl, pushed in cf72d95631
  before the run; lineage L2 + L7 + L12 + L14 + this = 5, bar 1.79). **Backtest (l22_bt.py → l22_bt_out.txt; bt_lab1104,
  145,892 lab shorts 11:00–12:55, 37 setups, 127 TURN days, class A 14.3%; 1 config): FAIL, opposite sign.** TRAIN agrees
  (A excess −0.108R, t −1.02; skip-A +1,071.6R, w/o best day +442.0R), but **VALID flips: excess +0.045R (t +0.57), skip-A
  −460.7R, w/o best day −983.2R, 31% of days better**; LATE +0.447R on 4 days. VALID families: only NS better (+23.7R);
  CWT −165.3R, RW −145.8R, exhaustion −76.2R worse. VALID setups (≥ 20 A lots): skipping A **improves 12 (+127.1R) and
  worsens 20 (−583.8R)** — worst exhaustion_short-FD −76.2R, CWT14-pdh-p05-lowvol −74.0R, L3-rsi5hi −69.2R; best
  L3-lowdist +51.5R. Read: in 2026 a QQQ low reclaim at midday often fails, so midday shorts were *better* than usual;
  12-02's −80.6R is not a stable index-turn effect. (Any live use would have been a day condition on live setups = rule 26.)
  **Forward shadow** (fwd_l22.py): day 0 did **not** qualify under the frozen rule (lowest 5-min close −0.47% > −0.50%;
  the 1-min low was −0.68%); 9-account shorts 11:00–12:59 n 218 −0.316R vs rest of day n 135 −0.065R.
- **Forward tallies (forward.csv):** L1 no NS5 longs; L2 no trigger; **L3 qualifying** (SPY +0.27%, IWM +0.63% at 10:00;
  cut 11:20: before n 11 −0.710R, after n 27 −0.133R); **L6** counter n 146 +0.057R vs others n 594 −0.167R (counter
  better by +0.225 today; running ≈ −0.04 per session over 15 parsed out-of-sample sessions, t −0.33, 8 positive); L15
  −2.65R on 9 lots (Testing H 1 lot −0.91R); L19 no trigger (26 family symbols stopped, never 10 in 10 min); **L20** −0.92R
  on 9 lots (XLB / XLC; 3-session total +11.24R on 65 lots); **L21** first out-of-sample day: 75 stack lots −0.245R vs
  −0.179R, drop-stack +18.41R vs null +12.76R (93rd pct), SV +5.65R (Graveyard −1.39R); L22 day 0 above.
- **Lead count:** 37 rows in hypotheses.jsonl (20 swing L-leads + accumulating types); 1 L-lead added (L22, failed).
  Best forward lead still **L13** (LATCH-CLOSE, with the owner; HALT-SCALE-1202's open-R latch from 12-03 is related).

## 0 Per-account lines (12-02; research/bdi/1202/acct.py → acct_out.txt)
R = journal R after costs; $ = Alpaca day P/L (nightly). Peak = realised running peak (exit order). Day-type columns =
avg R per traded session 10-06..12-01 by SPY open→close (up / quiet / down; sessions). Today is a **quiet** day.

| Account | $ | Trades | Avg R | Total R (L / S) | Peak (time) | Best setup | Worst setup | Up / Quiet / Down per day |
|---|---|---|---|---|---|---|---|---|
| Testing H (ex-Primary) | −$94 | 79 | −0.126 | −9.95 (+1.92 / −11.87) | +3.38 (12:05) | CWT14-failbrk-pdl-p10-lowvol-long-WB3 +1.17 (7) | L3-gap-slope-fromopen-FD −9.32 (53) | −11.22 (14) / −4.18 (13) / +4.74 (13) |
| Testing G (ex-On Deck) | −$165 | 43 | −0.184 | −7.89 (+2.82 / −10.72) | −0.97 (10:19) | NS1-rsidip-rsi5pop-long +2.49 (5) | RW1-gapdn-bounce-flowsell-short-FD −6.12 (12) | −44.74 / −14.29 / −10.58 |
| Testing A | −$114 | 42 | −0.253 | −10.64 (−2.64 / −8.00) | −0.86 (10:19) | NM-AR-AM-gapdown-capitulation-long −0.47 (1) | MF4-h40-open-flowsell −2.80 (5) | −31.06 / −14.47 / −31.77 |
| Testing B | −$65 | 23 | −0.202 | −4.65 (+1.36 / −6.01) | +0.86 (12:10) | LD1-ns1-breadthup-t05s1-long +1.62 (4) | L3-gap-slope-rsi5hi-FD-WB4 −4.30 (14) | −21.46 / +1.65 / +3.19 |
| Testing C | −$95 | 57 | −0.042 | −2.39 (−1.96 / −0.44) | +8.99 (10:39) | RW6-ns2-up3-short-FD +4.36 (23) | SR-R9D-inplay-sectorstrength-1130 −2.40 (3) | −25.53 / −2.77 / −19.38 |
| Testing D | −$186 | 84 | −0.148 | −12.43 (−2.17 / −10.25) | +3.46 (12:40) | GEN-261027-10-…-LUNCH-BRopgt0p65-holdtr-long +1.90 (28) | L3-gap-slope-fromopen-FD-RQa-1230 −5.61 (28) | −0.77 / +2.27 / −3.37 |
| Testing E | −$303 | 67 | −0.318 | −21.29 (−5.54 / −15.75) | +3.48 (10:16) | NM-RWR4-ns2-up3-qqqup-slopedn-short +3.48 (4) | RW7-gapdn-bounce-early-short-FD-WB3 −18.18 (32) | −22.89 / −8.73 / −1.64 |
| Testing F | −$208 | 39 | −0.343 | −13.38 (0.00 / −13.38) | −1.06 (11:10) | GEN-261026-03-…-LUNCH-BRopgt0p5-holdtr-short +3.12 (2) | RW7-gapdn-bounce-early-short-FD −17.26 (33) | −66.21 / −10.87 / +1.25 |
| Gen | −$8 | 28 | −0.177 | −4.95 (−3.72 / −1.23) | +0.86 (11:49) | GEN-261023-02-…-PM-BRopgt0p65-hold-long +3.81 (5) | GEN-261125-04-…-LUNCH-QQQgt0p3-hold-long −7.63 (13) | −22.84 / −22.32 / −28.85 |
| Graveyard | +$105 | 278 | −0.012 | −3.41 (+10.24 / −13.65) | +2.73 (15:56) | GEN-261022-01-ORBfailUp-…-AM-SPYdn-hold-long +16.57 (35) | GEN-261020-07-…-AM-BRvwgt0p7-hold-long −8.20 (13) | −37.06 / −26.82 / −84.03 |

- Figures match the nightly (all 10 accounts −91.0R on 740 lots). Day-type session counts are per account (traded
  sessions only; Testing B–F have few sessions under the current names). Testing H's quiet-day average was −4.18R over 13
  sessions; today's −9.95R is worse, all of it L3-fromopen (−9.32R; entries 11:00–13:59 −13.9R, nightly).
- **COVERAGE (candidates by day type, cand_daytype.py → cand_daytype_out.txt; hindsight membership, booked R, 25 sessions
  10-06..12-02):** down closes +22.59R per session (70% green), quiet +2.98 (67%), up +5.64 (67%); by SPY open **gap-up
  sessions are the weak spot: +7.86R per session, 45% green (11 sessions); gap-up + up close +1.33R per session (5)**;
  gap-down +19.00 (75%), flat open +9.35 (100%). Worst days 10-30 −10.72R (gap-down, down), 10-29 −8.89R, 11-19 −5.12R
  (gap-up reversal). Today (gap-down, quiet) +11.59R.
- **Today's win:** the candidate group was **green (+11.59R, 18 of 19 winners) on a day all 10 accounts were red
  (−91.0R)**, because its entries sat on the right side of the index turn — and its one Move Hunt catch (GM short,
  +1.88R) was the arena's only tradable capture. The gap-up Move Hunt (queue priority 1, pending since 11-19) is done.

## 1 Patterns (research/bdi/patterns.csv +287 loser rows; research/bdi/1202/patterns.py → patterns_out.txt)
Accounts Testing A–H (434 trades; labels testing_h / testing_g replace primary / ondeck from 12-02). Classifier unchanged.
- **Never worked −54.8R (63 lots)** leads (Testing E −21.0, F −15.6: the RW7 semis burst), then **wrong side after a big
  swing −47.9R (87)** — shorts in names already ≥ 3% up from their open (Testing H −15.8, D −11.0, C −6.7, G −6.1), late
  hold −26.8R (99), small MFE then failed −21.9R (24), gave back gains −4.3R (12), stopped then reversed −2.4R (2).
- **Stacking:** lot 2+ 80 trades −0.234R vs lot 1 354 trades −0.181R (worse today; L21 forward SV +5.65R, above).
- **Leveraged / inverse by underlying:** small — SOXX ETPs ±0.3R across B / C / E / F / G, GDX −0.56R, MU −0.77R.
- **Exposure:** short-market 352 trades −0.217R vs long-market 82 −0.076R (quiet day, QQQ recovering from 10:24).
- **Candidates (19 lots):** 10 targets, 8 flattens, 1 stop (AMZN −0.38R); MFE 16.6R, kept 11.6R (giveback 5.05R).
- **Top contenders today, all one-day records:** Testing C `RW6-ns2-up3-short-FD` +4.36R (23) — whole record 69 tr
  +0.036R, **w/o best day −0.040R (today = 174% of total, `1 day`)**; Testing G `NS1-rsidip-rsi5pop-long` +2.49R (5) —
  22 tr +0.068R, w/o best −0.059R (167%, `1 day`); Testing D `GEN-261027-10-...-LUNCH-...-holdtr-long` +1.90R (28) —
  175 tr +0.257R, w/o best −0.165R (best day 11-25, 128%, `1 day`). None is a candidate on this evidence.

## 2 Recurring patterns → rules
- Shorts into an index recovery (12-01 RW3 after SPY's low; 12-02 RW7 / L3 after QQQ's low): L22 tested tonight on two
  years and **failed with the opposite sign in 2026**, so BDI proposes no index-turn rule; the nightly's
  burst-brake-index-turn and midday-index-turn ideas keep their evidence, with L22's lab result attached as a counter-point.
- Same-name restack: STACK-NULL (frozen, 12-02..12-15) is the score; L21 forward day 1 agrees with the hypothesis (SV +5.65R).
- Earnings movers (8 event-day movers today, 154 blackout movers on 9 gap-up sessions): the C3-EARN build is the remedy
  and is stalled; BDI flags it again, no new idea.

## 3–4 Tested idea: GUX-1202 Gap-Up Day Gap-Holder VWAP Reclaim Long (CAPTURE gap-up days + COVERAGE) — FAIL (configs 1)
Pre-registration research/bdi/1202/GUX_PREREG.md (pushed in cf72d95631 before scoring); research/bdi/1202/gux_bt.py →
gux_bt_out.txt; backlog `mech-1202-gux-gapup-gapholder-vwap-reclaim-long` (parked). Engine: 2-year lab frames (E2),
production costs with the 09:55–11:00 entry multiplier (`gates.prod_r`), t1s1, one trade per symbol-day; lineage 14
(GUD1 1 + IGR1 8 + reddit-1105 4 + this), bar 2.30. Prior results cited: GUD1 FAIL, IGR1 0/8, reddit-1105 gap-up-holds
4 configs all −0.075..−0.086R, live ULT-05-withgap-cont-long −17.5R on 539.
- **Rule:** SPY gap ≥ +0.30%; liquid (ADV ≥ $95M, ≥ $5, no index / leveraged / vol ETPs) names gapped +1.5..+8%; first
  5-min VWAP reclaim 09:55–11:00 with the gap at least half held and SPY ≥ −0.10% from its open; long. Control = the
  identical rule on non-gap-up sessions.
- **Mechanism tag:** day type known at 09:30 (index gap-up); own-demand gappers get bought on the first pullback.

| Group | Split | n | Sessions | Avg R (after costs) | Day-t | Gross | w/o best day | Green days |
|---|---|---|---|---|---|---|---|---|
| GUX | TRAIN | 3,848 | 48 | **−0.120** | −1.05 | −0.086 | −0.155 | 44% |
| GUX | VALID | 4,229 | 49 | **−0.038** | −0.70 | −0.008 | −0.064 | 37% |
| GUX | LATE | 606 | 6 | +0.134 | +1.56 | +0.167 | +0.020 (best day 92%) | 67% |
| CTRL | TRAIN | 2,123 | 144 | −0.093 | −2.13 | −0.051 | −0.106 | 40% |
| CTRL | VALID | 3,519 | 112 | −0.094 | −2.04 | −0.059 | −0.109 | 42% |

- **FAIL** on avg R (both splits negative), t, w/o-best-day and best-day share. The only gate met: **GUX − CTRL on VALID
  +0.055R** (≥ +0.03), so the gap-up day does carry ~5 bp of the effect — not enough to cover costs. VALID by stock gap:
  1.5–3% −0.063R (n 2,915), 3–5% +0.020R (934), 5–8% +0.005R (380); by entry time all four buckets negative.
- **Salvage (post-hoc, not tested, not a candidate):** the 3–8% gappers are about flat after costs on gap-up days; any
  re-test needs its own pre-registration and the C3-EARN calendar (many big gappers are earnings names).
- **Near-miss?** No — negative after costs on TRAIN and VALID, so no arena suggestion.

## 5 Decision
None. Neither test passed (L22 FAIL opposite sign; GUX-1202 FAIL); no arena suggestion. The consultant's no-progress
exit test is a guarded category (rule 26 STOP2 item 3) — flagged, not run. Group figures with the one-big-day check:
candidates week (11-30..12-02) +18.95R on 105, w/o best day +0.086R per trade (12-02 = 61%, `1 day`); all-time (25
sessions) +287.55R on 1,260, avg +0.228R, w/o best day +0.152R (best 11-20, 41%).

## Weekly KPI (BDI, week 11-30..; 3 sessions so far)

| Ideas tested | Passed research | Passed live |
|---|---|---|
| 6 (L20, SECDIR-1130, L21, SECPERSIST-1201, L22, GUX-1202; 6 configs) | 0 | 0 |

Educational only — not financial advice.
