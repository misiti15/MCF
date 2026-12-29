# SETUP PULSE 1229: results

**Educational only — not financial advice.** Research only. Nothing was switched on: no config, setup, exit, assignment
or trading change, no orders (Alpaca market-data GETs only), no PR. Pre-registration: `PREREG.md` (commit 629c9c2f44,
pushed before any scoring; sha256 in `PREREG.sha256`). **Configurations counted: 8** (6 variants + 2 sensitivity cells),
plus 5 fixed baselines. Owner approval for a study only (chat 2026-12-29), over the 12-28 research hold and rule 26.

## Verdict (plain words)
**The setup pulse does not work as a market gauge on what we have: FAIL, 0 of 6 pass-bar checks.** The variant the
rule picked on the first half (B-1000: "how many different short setups have fired by 10:00, against the usual
number") called the rest of the day right on 59% of 22 days in the first half, then **50% of 14 days in the second
half**. It trailed plain "which way has SPY gone since 09:50", the book made *less* with the pulse than against it
(−290R, day t −0.63), and once SPY-so-far is taken into account the pulse adds nothing (t −0.15).

- **Why the idea is fair but doesn't land:** our short setups firing early is mostly a picture of what has *already*
  happened to individual names (gap-downs, pops to fade), not of where SPY goes next. Busy shorts at 10:00 were followed
  by an up rest-of-day about as often as a down one. This is the same wall the two earlier Compass studies hit:
  "where the day stands" is readable, "where it goes after the reading" is close to a coin flip
  (`research/compass2_1216/RESULTS.md`: W60 right 52.6% vs always-long 52.1%; `research/compass_rd_1126/CONDITIONAL.md`:
  state at entry captures only 1/10–1/5 of the day-type gap, 4,762 configs, nothing cleared).
- **Good news inside it:** the pulse is *not* just "SPY is already falling" (correlation with SPY-so-far −0.04 to
  +0.14). It is separate information; it just has no predictive pull yet at this sample.
- **Two leads worth keeping (seen data, not passes):**
  1. The same reading built from the **Graveyard's** signals alone (the widest setup list we have) was right on 70% of
     20 second-half days, with-minus-against +2,571R (day t 1.64) — but one day is 60% of that, the first half had only
     6 calls, and it was a sensitivity cell, never eligible.
  2. Plain **SPY direction 09:50 → 10:30** was the best reading in the second half (65% right, +45 bp per day,
     with-minus-against +2,849R, t 1.59, best day 55%). Over two years the Compass work found this near 50%, so treat it
     as a feature of this falling stretch.
- **Sample: live era only, 52 scored sessions (26 to choose, 26 to score).** That is small. Nothing here is a verdict
  on the idea for good; it is a verdict on what ~11 weeks of our own signals can show.

## 1. Data
- **Source: Live.** `signals` rows of the 9 non-Graveyard journals, run kind `paper`, identical signals once
  (setup | symbol | minute): 84,792 signals in the 52 usable sessions = 30,311 fired + 54,481 blocked; 52,528 short-
  market, 32,264 long-market; 307 setups. Book R: 30,350 closed Live trades, LR8 basis, identical signals once.
- **Near-misses: not recorded anywhere** (journals hold full signals only; `polls/` is bar-fetch telemetry). So the
  "indicators getting ready to prime" part of the idea could not be measured; only full fires and blocked fires could.
- Sessions: 59 live (2026-10-06..12-29), 57 full days (11-27, 12-24 half days out), 5 warm-up (10-06..10-12),
  **CHOOSE 2026-10-13..11-17 (26), SCORE 2026-11-18..12-29 (26).** SPY: Alpaca SIP 1-min bars; W60 / V1-ANCHOR950
  recomputed with `research/compass2_1216` code (`c2_panel.py`, `c2_lib.py`). Locked block never requested.
- Session replay / 2-year screen: not used (lean pass; not attempted). Shadow / what-if rows excluded.

## 2. Every variant
A = short share of all signals vs its trailing 10-session median (above → DOWN). B = number of different short setups
fired vs its trailing median (≥ 1.25× → DOWN, ≤ 0.75× → UP, else no call). Truth = SPY from T to the 15:59 close.
"bp" = signed SPY bp captured per session (no call = 0). **W** = with-minus-against: R of the with-pulse side minus the
against-pulse side on entries after T (the switch minus its mirror image). "Removed-trade R" = total R of the trades a
"shorts off on UP / longs off on DOWN" switch would have removed (negative = those trades lost); it is NOT "R saved by
a rule" — any switch that removes part of a losing list shows a negative number here (REGSW warning).

| variant | CHOOSE: called (UP/DN), hit, bp, Δ vs always-long (t) | CHOOSE W (t) | SCORE: called (UP/DN), hit, bp, Δ vs always-long (t) | SCORE W (t) / per-session w/o top 2 | SCORE removed-trade R |
|---|---|---|---|---|---|
| A-1000 | 25 (13/12), 52.0%, −19.1, +3.6 (0.23) | −744R (−1.15) | 25 (8/17), **32.0%**, −41.3, −18.2 (−0.60) | −2,751R (−1.52) / −129.4 | +472.9 |
| **B-1000 (picked)** | 22 (8/14), 59.1%, **+12.4**, +35.0 (1.31) | −391R (−0.65) | 14 (9/5), **50.0%**, −13.9, +9.2 (0.41) | **−290R (−0.63)** / −25.3 | +87.1 |
| A-1030 | 25 (16/9), 48.0%, −5.8, +9.4 (0.66) | −86R (−0.14) | 26 (12/14), 42.3%, −7.7, +1.2 (0.03) | −976R (−0.52) / −82.5 | −327.2 |
| B-1030 | 18 (8/10), 61.1%, +5.1, +20.4 (1.28) | −288R (−0.52) | 12 (7/5), 41.7%, −14.4, −5.4 (−0.17) | −1,064R (−0.59) / −81.7 | −221.0 |
| A-1100 | 26 (16/10), 57.7%, +4.1, +23.5 (1.72) | +103R (0.21) | 26 (11/15), 46.2%, −3.0, +0.8 (0.02) | −814R (−0.47) / −72.0 | −340.2 |
| B-1100 | 16 (6/10), 43.8%, +1.8, +21.2 (1.45) | −186R (−0.57) | 9 (5/4), 44.4%, −6.8, −3.0 (−0.10) | −705R (−0.42) / −64.7 | −330.3 |

- **Pick (CHOOSE): B-1000**, the only rule-eligible leader (+12.4 bp vs always-long −22.7).
- **SCORE, every variant: hit rate ≤ 50%, bp captured negative, W negative.** Best-day share of W is not defined
  (sums are negative). For B-1000's Δ bp vs always-long on SCORE: best day = 153% of the sum, mean w/o top 2 = −19.2 bp.
- A-1000's 32% in SCORE means its *opposite* was right 68% (early short-heavy firing, then SPY up for the rest of the
  day: the dip-then-rally pattern from COMPASS2). In CHOOSE that opposite was right only 48%, so it is not a stable contrarian signal
  either.

Baselines on the same sessions (SCORE; CHOOSE in `variants.csv`):

| reading | 10:00 hit / bp / W (t) | 10:30 hit / bp / W (t) | 11:00 hit / bp / W (t) |
|---|---|---|---|
| always-long | 53.8% / −23.2 / +440R (0.23) | 57.7% / −8.9 / +553R (0.30) | 50.0% / −3.8 / +499R (0.29) |
| always-short | 46.2% / +23.2 / −440R | 42.3% / +8.9 / −553R | 50.0% / +3.8 / −499R |
| SPY momentum 09:50 → T | 46.2% / +14.5 / +1,090R (0.58) | **65.4% / +45.4 / +2,849R (1.59)** | 61.5% / +40.0 / +2,460R (1.49) |
| W60 gate side | 53.3% of 15 / +12.9 / +502R (1.40) | 62.5% of 16 / +11.6 / +296R (0.78) | 68.2% of 22 / +4.2 / −1,508R (−1.00) |
| V1-ANCHOR950 gate side | no reading before 10:15 | 58.3% of 12 / +21.9 / +416R (1.20) | 60.0% of 15 / +18.0 / +60R (0.20) |

SPY fell after 10:00 on average in both halves (about −23 bp per session), so "always-short" beats "always-long" on bp
while hitting less than half the days: a few big down days carry it. Two sessions carry much of the book R: 11-25
(short book −1,374R after 10:00) and 11-20 (long −444R / short +424R).

## 3. Pass bar (SCORE, read once): B-1000
| check | result |
|---|---|
| Δ bp vs always-long > 0 with day t ≥ 1.5 | +9.2 bp, t 0.41: **no** |
| hit rate on called days ≥ 55% | 50.0% (7 of 14): **no** |
| above the SPY-momentum baseline | −13.9 vs +14.5 bp: **no** |
| W > 0 with day t ≥ 1.5 | −290R, t −0.63: **no** |
| W best-day share < 50% | not defined (W negative): **no** |
| confound: pulse keeps a negative coefficient, \|t\| ≥ 1.5, with SPY-so-far in | −2.1 bp per 1 sd, t −0.15: **no** |

## 4. Confound check ("already falling"), all 52 usable sessions
OLS of SPY T → close (bp) on SPY 09:50 → T and the reading (per 1 sd).

| variant | corr(reading, SPY-so-far) | reading alone: bp per sd (t) | with SPY-so-far in: bp per sd (t) | SPY-so-far t | call disagrees with momentum: hit (n) | agrees: hit (n) |
|---|---|---|---|---|---|---|
| A-1000 | −0.03 | +16.5 (1.12) | +17.1 (1.18) | 1.51 | 45.8% (24) | 38.5% (26) |
| B-1000 | −0.04 | −3.0 (−0.21) | −2.1 (−0.15) | 1.51 | 54.5% (22) | 57.1% (14) |
| A-1030 | 0.08 | +0.7 (0.06) | −2.2 (−0.19) | 2.99 | 34.6% (26) | 56.0% (25) |
| B-1030 | 0.14 | +3.8 (0.32) | −1.0 (−0.09) | 3.00 | 45.0% (20) | 70.0% (10) |
| A-1100 | 0.00 | −5.5 (−0.51) | −5.6 (−0.57) | 2.95 | 47.8% (23) | 55.2% (29) |
| B-1100 | 0.11 | +4.6 (0.43) | +1.3 (0.13) | 2.91 | 46.7% (15) | 40.0% (10) |

The pulse is nearly uncorrelated with SPY-so-far, so it is not a re-labelled index move. But it carries no forward
information of its own: no reading reaches |t| 1.5 alone or with SPY-so-far in, and the signs are mixed. The idea's sign
(more short activity → lower SPY after) shows up in 2 of 6 alone and 4 of 6 with SPY-so-far in, all far inside noise.
(B's `ln rS` uses +0.5 in numerator and denominator so the two zero-signal mornings stay finite.)

## 5. Per-setup effect of the hypothetical switch (B-1000, entries after 10:00; remedies rule)
Switch = shorts off on UP calls, longs off on DOWN calls. Effect = minus the R of the removed trades (positive = the
setup's record would have been better). All 52 sessions unless marked. `setups.csv` has every column.

| group | better / worse | R gained / given up | CHOOSE better / worse (R) | SCORE better / worse (R) |
|---|---|---|---|---|
| top 10 long setups | 8 / 2 | +153.3 / −10.6 | 6 / 2 (+133.1 / −9.5) | 2 / 1 (+20.2 / −1.1) |
| top 10 short setups | 1 / 9 | +6.6 / −135.8 | 2 / 8 (+23.7 / −102.1) | 2 / 6 (+12.7 / −63.4) |
| all 295 setups | 165 / 98 | +1,266.5 / −562.9 | 118 / 51 (+1,060.8 / −270.1) | 94 / 87 (+286.6 / −373.7) |

- **Longs:** the "gain" is almost all first-half, and it comes from switching off longs that lose on average anyway
  (CWT14-failbrk-pdl family avg −0.09 to −0.18R; CWT13-vwapstretch-z05-long +42.2R effect, avg −0.13R). The one top long
  with a positive record, **GEN-261020-09 (+76.3R after 10:00), gets worse (−6.9R)**: the same "our best longs buy dips
  on DOWN reads" finding as COMPASS2.
- **Shorts:** 9 of the top 10 get worse. "Shorts off when the short setups are quiet" removes good short trades:
  L3-gap-slope-fromopen-FD −47.8R, RW3 −22.6R, GEN-261026-07 −12.9R, RW5 −10.3R, GEN-261029-06 −9.7R,
  GEN-261022-05 −6.2R (+17.1R first half, −23.3R second half).
- **Second half, whole book:** 94 better / 87 worse, net −87R. The first-half net (+791R) is the REGSW effect (removing
  part of a losing list), not the reading: the mirror-image switch did better (W −391R).

## 6. Sensitivity cells (B-1000; reported only, never eligible)
| cell | agrees with main call | CHOOSE called / hit / W (t) | SCORE called / hit / Δ bp vs long (t) / W (t), best-day share |
|---|---|---|---|
| fired-only (blocked signals left out) | 62% | 23 / 56.5% / +80R (0.13) | 21 / 57.1% / +25.9 (0.99) / +1,401R (0.76), 111% |
| Graveyard's signals alone | 35% | 6 / 66.7% / +332R (1.43) | 20 / **70.0%** / +44.5 (1.84) / **+2,571R (1.64)**, 60% |

The Graveyard cell is the optimistic lead: a much wider setup list (46.9k of the 136k signal rows) gives a steadier
breadth count. Against it: only 6 calls in CHOOSE (the Graveyard filled up during that half), one session is 60% of the
R, and it is 1 of 2 look-after-the-fact cells. It has not passed anything.

## 7. Fair next step
1. **No switch, no field test, no forward shadow earned** under the pre-registered rule. Longs and shorts keep playing
   as they are.
2. **Cheapest way to keep the idea alive (owner's call; nothing started):** freeze ONE reading now — B-1000 on the
   Graveyard's signals — and log it nightly from the journals (journal-only, after the close, beside the frozen Compass
   gate and the V1-ANCHOR950 shadow). Score once at 20 forward sessions with the section-3 bar. Only a pass plus the
   owner's yes would lead to a testing-account field test (rule 26 stays in force).
3. **What would actually test the owner's "priming" idea:** a near-miss log. Today the journals record a setup only when
   every layer is true. If the runtime also logged, per poll, how many setups were one layer short (journal-only, no
   trading path), the "indicators lining up before the fire" gauge could be measured for real. That is a runtime logging
   change: backlog + owner decision, not tonight.
4. The stronger lever on "good days" remains the one COMPASS2 named: the long side of the book itself (which longs earn),
   not a day-type switch.

## Limits
- 52 sessions, one falling stretch; day t values near ±1.5 here are weak evidence either way.
- The setup list grew inside the window (accounts added 10-19, 11-05, 11-12), so the trailing-median yardstick lags:
  B read "DOWN" on 14 of the first 22 called days partly because more short setups existed than two weeks earlier.
- Two mornings (10-26, 12-03) had zero signals by 10:00 and B read them as "UP: none triggering". That may be a late
  start rather than a quiet market; both were up days, which flatters B slightly.
- Blocked signals include account-state blocks (halt, −2R latch, burst brake); they were still counted as fires.

## Rule-change context inside the windows (research/ledger.jsonl)
CHOOSE 10-13..11-17: 10-23 latch semantics / stop off in T1/T2/Gen; 10-28 Primary size; 10-29 Primary −2R latch; 10-30
T1/T2 cost filter; 11-12 LR8 cost basis + caps (earlier rows re-costed to LR8 here); 11-17 TSZ1 half-size Testing lots,
Workbench copies. SCORE 11-18..12-29: 11-19 NS5 / C3 epochs; 11-20 testing admissions, FOOTRACE-EXIT, GY foot race;
11-23 BRAKE-BURST, watchdog act, ST7 out of Primary; 11-27 GYH, ROT-B3; 11-30 ETF stop50; **12-02 ARENA** (U2 rules everywhere: 1R =
0.125% of equity, −2R per-setup stop, −20R halt, SHOCK-V; TOP30 priority). No ledger entry is dated after 12-02. Book R
before and after 12-02 is not like-for-like in size or stops; the SPY measures are unaffected.

## Files
`PREREG.md`, `PREREG.sha256`, `sp_extract.py`, `sp_fetch.py`, `sp_score.py`, `results.json`, `variants.csv` (every
variant and baseline, CHOOSE / SCORE / ALL), `days.csv` (per session: features, calls, SPY, book R), `setups.csv`.
Journal copies, bars and parquet were kept in scratch and deleted. No chart was made (lean pass).

Educational only — not financial advice.
