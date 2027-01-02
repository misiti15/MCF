Educational only — not financial advice

# BD&I Saturday deep run 2027-01-02 (week 2026-12-28..12-31, 4 full sessions; 01-01 holiday)

Research and reporting only. No setup, exit, risk, seat, config or workflow change, no PR, no orders; Alpaca was not
called (journals, status.json and poll marks were read from the data branches). The locked block
2024-11-01..2025-02-28 was never read. Week numbers are **Live** (paper journals run 1, R after costs on the LR8 basis
via `with_cost_r`); rework numbers are **2-year screen**. Not redone here, only cited: the green-week wave
(research/bdi/greenweek_0102/PLAN.md), the week review (research/week_review_1231/PROGRESS.md) and the open cards.

**Rule and config changes in or near the window (research/ledger.jsonl, effective dates):** ARENA-U2 12-02 and
HALT-SCALE 12-03 (one rulebook; −2R per-setup stop counting open R). Inside the week: ROT-B8 (3 setups to the
Graveyard) and GEN-WEEKLY-1227 (5 long picks into A / E) from 12-28; GY-MOVE-1228 (2 setups from C / A to the
Graveyard) and GEN-EXTRA-1228 (5 long picks into A / C / F) from 12-29; GEN-EXTRA-1229 (12 long picks into A / G / C /
B / E) from 12-30; ACCEL-LATESTART (alert only) 12-28. So 22 new long seats started during the week: per-account
lines mix old and new lineups. After the window: ROT-B9 (no moves), SEATFILL-1231 and WK02-WDCAP from 01-04, EARNFIX
(PR #354) from 01-05.

## 1. Discover workflow (task 1)
Run 53320274498 (workflow_dispatch 15:51Z; GitHub skipped the 10:17 ET cron again, third Saturday running)
**completed with success at 16:20:44Z** (29 min).
- **Mining:** 2,292 rules tried, 441 passed training, **216 replicated** → state/discovery (154 last week).
- **Bar cache refreshed:** "lab cache: 1226 symbols, 139 sessions 2026-06-15..2026-12-31 (locked block excluded)".
  All four sessions of the week are in.
- **Backlog re-tested:** 400 runnable entries, 66 scored, 334 skipped (333 have no lab module; 1 is the same
  `KeyError: 'rsis_3'` on `rw-vf2_rsis3_fast10`, now open for the third week: housekeeping).
- **Published:** mcf-data b25428b069 "discovery + backlog 2027-01-02".

## 2. Week scorecard (task 4): Testing H first
**Testing H (the former Primary): −27.6R on 139 trades** (avg −0.199, w/o best day −0.220, w/o top 2 −0.237), Alpaca
−$114 = **−0.9 account R**, 0 green days of 4 (−5.6 / −4.1 / −0.1 / −17.9). Best-day share: not defined (total below 0).
- H setups: RW3-gapdn-rsi5pop-flowsell-short-FD −15.7R (41 trades), GEN-261029-07 UpWick late short −6.2R (27),
  RW5-heat30 −4.6R (43), ULT-05 −2.4R (14); the rest within ±1.2R.
- Its avg w/o best day has now been negative four weeks running. Report only (no human-in-the-loop on losing days).
- C3-SCORE line: median day −6.26R (10 sessions) · green 30% (20) · worst −17.9R, 3 days ≤ −10R (20) · week −27.6R,
  w/o best day −27.5R · dashboard −27.6R vs account −1.1R on journal $ (the slot cap keeps each lot far below 1R of
  equity, so account R is small next to trade R).

**A–H: −208.7R on 1,018 trades** (avg −0.205, w/o best day −0.294, w/o top 2 −0.385, day t −1.57), 0 green days of 4:
−1.6 / −45.0 / −0.4 / **−161.8**. **Testing (all) = A–H + Setup Generator: −203.1R on 1,074 trades**, Alpaca −$1,157.
Last week A–H was −26.5R; the week before +74.0R.

| Account | Trades | Trade R | Alpaca $ | Account R | avg R | avg w/o best day | avg w/o top 2 | t of daily totals | Green days | 12-28 / 29 / 30 / 31 |
|---|---|---|---|---|---|---|---|---|---|---|
| **Testing H** | 139 | **−27.6** | −114 | −0.91 | −0.199 | −0.220 | −0.237 | −1.80 | 0 / 4 | −5.6 / −4.1 / −0.1 / −17.9 |
| Testing G | 43 | −18.9 | −100 | −0.80 | −0.440 | −0.605 | −0.638 | −1.48 | 0 | −0.1 / −2.4 / −2.2 / −14.2 |
| Testing A | 228 | **−61.6** | −350 | −2.80 | −0.270 | −0.276 | −0.529 | −1.77 | 0 | −0.9 / −16.6 / −4.6 / −39.5 |
| Testing B | 53 | −24.3 | −169 | −1.36 | −0.458 | −0.484 | −0.627 | −1.93 | 1 | +0.4 / −5.4 / −4.6 / −14.6 |
| Testing C | 88 | −27.7 | −206 | −1.65 | −0.315 | −0.399 | −0.400 | −1.32 | 1 | +1.0 / −2.3 / −4.1 / −22.3 |
| Testing D | 131 | −21.2 | −173 | −1.38 | −0.162 | −0.247 | −0.422 | −1.24 | 1 | +4.0 / −0.8 / −15.2 / −9.3 |
| Testing E | 127 | **+27.1** | +143 | +1.15 | +0.214 | +0.017 (1 day: 12-30 = 97%) | −0.123 | +1.00 | 3 | +4.9 / +0.3 / +26.3 / −4.4 |
| Testing F | 209 | **−54.6** | −223 | −1.79 | −0.261 | −0.322 | −0.401 | −1.45 | 1 | −5.3 / −13.6 / +4.0 / −39.7 |
| Setup Generator | 56 | +5.6 | +34 | +0.27 | +0.101 | +0.066 (1 day: 12-31 = 66%) | −0.008 | +1.35 | 3 | +2.1 / −1.3 / +1.1 / +3.7 |
| Graveyard (separate, never a verdict on MCF) | 472 | −119.1 | −368 | −1.47 | −0.252 | −0.316 | −0.378 | −2.21 | 0 | −3.2 / −19.1 / −66.6 / −30.1 |

Account R (UNIT1, display only) = Alpaca day P/L ÷ (risk % × $100k): $125 in A–H and Gen, $250 in the Graveyard.
Best-day share is shown only where the week's total is above 0. Four sessions: every one-big-day figure is noisy.
C3-SCORE lines for every account: out/scoreline_out.txt.

**What drove the week: one tape day and the short book.**
- 12-31 alone was −161.8R for A–H (78% of the week). Shorts: −148.7R on 823 trades (12-31: −132.6R). Longs: −54.5R
  on 251 trades (−29.9R on 12-30, −25.4R on 12-31). Of the 22 long picks seated 12-28..12-30, 5 have traded: 36 trades,
  −24.2R (GEN-261227-01 alone −17.1R). Reps only, far below any verdict bar.
- The gap-down short-fade family (RW3 / RW5 / RW7 / L3 gap-slope): −80.2R on 306 trades. Everything else: −122.9R on 768.
- Worst setups: RW7-gapdn-bounce-early-short-FD (F) **−54.0R** on 162 trades; GEN-261026-07 Flow3 PM holdtr short (A)
  −34.1R; GEN-261022-05 MACD PM holdtr short −21.6R (B) and its WB2 copy −20.0R (C) (the PAIR-COPY card's pair);
  GEN-261227-01 new long (A) −17.1R; RW3 (H) −15.7R.
- Best: GEN-261205-04 quiet-name down-tape short (E) **+27.3R** on 83 trades, 2 days (all of Testing E's week).
- RW7 is the subject of the open FRIDAY-DATE / WK-01 card; nothing is added to it here.

## 3. Weekly give-back review (task 5)
Method unchanged since 11-28 (week.py): the runner's per-poll mark-to-market (closed + open, after costs), intraday
peak vs close per account-day, the drop split into open winners lost, open losers, entries after the peak, same-symbol
twins and the last-hour tail. Files: out/giveback_week.csv, out/giveback_setups.csv, out/caps_week.csv,
giveback/concentration_out.txt.

**Peak vs close, A–H + Gen: 395R of peak-minus-close on 36 account-days.**
- **Real give-back (peak ≥ +5R): 11 account-days, 230.8R; 7 of the 11 closed red.** The other 164R sits on 25
  account-days that never got above +5R: losing days, not gains handed back. Testing H is in that group all four days
  (peaks +4.7 / +2.9 / +4.6 / +1.6 → closes −5.6 / −4.1 / −0.1 / −17.9).
- **What gave it back:** lots already open at the peak lost 248R across the week (open winners −200.3R, open losers
  −47.4R); entries after the peak lost 144.2R. On the 11 real days the book at the peak was **91–100% short** in 9
  cases, and the single biggest setup's open lots gave back 102.7R (45%).

| Account-day | Peak (time) → close | Open at the peak | Biggest setup at the peak | What happened |
|---|---|---|---|---|
| Testing A 12-30 | +35.5 (15:09) → −4.6 | 95 lots, 96% short, +47.2R open | GEN-261026-07 holdtr short: 58 lots, +21.0R | last 45 min: open winners −35.3R; it alone −22.3R |
| Testing E 12-30 | +51.8 (15:09) → +26.3 | 73 lots, 99% short, +57.3R open | GEN-261205-04 holdtr short: 65 lots, +48.1R | last 45 min −25.5R; still the week's best day |
| Testing F 12-31 | +6.8 (13:19) → −39.7 | 19 lots, all short | RW7: 16 lots | 45 entries after the peak −30.8R; open winners −12.2R |
| Testing A 12-31 | +5.4 (13:19) → −39.5 | 45 lots, all short | GEN-261026-07: 24 lots | open winners −28.7R, open losers −9.5R |
| Testing F 12-29 | +6.9 (13:45) → −13.6 | 31 lots, all short | RW7: 30 lots | 31 entries after the peak −8.8R; open winners −7.1R |
| Testing E 12-31 | +8.1 (12:44) → −4.4 | 16 lots, all short | GEN-261205-04: all 16, +14.5R | open winners −12.3R |
| F 12-28, C 12-30, Gen 12-30, F 12-30, C 12-28 | +5.1..+10.3 → −5.3..+4.0 | 6–33 lots | mixed | 4.1–12.2R each |

- **Timing:** 12-30 is one event seen in seven accounts: every curve peaked at 15:09–15:14 and fell into the 15:56
  flatten (A, E, C, B, Gen, F, H). 12-31 is the afternoon rally against a short book (peaks 12:44–14:00).
- **Twins:** the twin cap blocked **0** signals in A–H + Gen (3 in the Graveyard). Same-symbol same-side entries within
  3 minutes: 10 lots (9 in Testing H), tail −0.5R. Not a source.
- **−2R per-setup stop (corrected what-if, `mcf.report.c3score.whatif_corrected`; negative = the stop saved R):**
  it **saved about 97R this week** (closed trigger −40.9R, open trigger −56.5R; an upper bound, knock-on effects ignored).
  - Biggest saves: GEN-261026-07 in A −41.7R (97 blocked signals, 91 of them on 12-31), GEN-261029-06 in G −27.9R,
    RW7 in F −23.2R.
  - It cost R in one account: Testing E +20.9R (GEN-261205-20 long on 12-28 +16.1R, GEN-261205-04 on 12-31 +4.7R).
  - Since the open trigger went live (12-03..12-31): closed −37.6R, open −92.3R, **net about 130R saved**. Honest
    caveat from WK-09 (research/week_review_1231/wk09/LATCH_READOUT.md): that total is carried by 12-09; without that
    day the stop cost 58.3R, day t +0.44. It helped this week; it is not yet proven over the record.
- **Burst brake:** 50 blocks, +16.9R corrected (a cost), 49 of them on the week's winner in Testing E.
  **Lot cap:** 2 blocks, 0.0R. Halt / shock: 0.

### Proposals: 2 checks scored, 0 proposed (1 guardrail question)
Every lever that would have cut this week's hand-back is a closed lineage or on the rule-26 list: clock exits
(giveback_1119 O4: −481R on the check half), trails and targets on GEN hold / holdtr setups (GB-GENTRAIL: −0.049R per
trade, t −2.61, 21 of 25 setups worse), day locks (GB-NOLOCK), TRAIL-LATCH and BTB (closed 12-19), earlier exits on
gap-down short fades and live per-setup filters from short samples (STOP2). So nothing new was invented on one week.

| Check | Window | Result | Verdict |
|---|---|---|---|
| **T1 whole-book clock exit at 15:20**, forward re-read of the 12-26 check, unchanged (close − curve at 15:20, 9 accounts) | 12-07..12-31, 18 sessions, 162 account-days | Forward week: would have saved **61.8R, all of it on 12-30** (12-28 −12.0, 12-29 −1.4, 12-30 +61.8, 12-31 +13.4). Whole window +56.7R, session t +0.55, helps on 11 of 18 sessions; **w/o 12-30 it is −5.1R, w/o its top 2 −46.6R.** | **No.** One day carries it; it cuts winners as often as it saves (12-14 −31.7R, 12-15 −44.7R). Matches the O4 clock-exit FAIL. giveback/late_tail_out.txt |
| **T2 per-setup −2R stop counting open R** (already live, owner ARENA choice) | 12-03..12-31 | this week about 97R saved; net about 130R saved, carried by 12-09 | **Keep as is.** The only rule that cut this week's give-back without touching an exit. giveback/latch_weeks_out.txt |

**Guardrail question (not run, asked only): one setup's open-lot pile.** On the two largest hand-backs one setup held
58 and 65 open short lots at the peak (the ARENA limit is 100 open lots per setup) and those lots gave back 41.9R of
the 65.6R. A lower limit is a cap, so it is flagged, not tested:
- Prior results: W7-NOCAP (every structural cap cost L3-gap-slope-fromopen-FD −2.8 to −31.6R,
  research/crunch/w7_primaryday/RESULTS.md); GW2 (c) crowding cap 6 setups better / 14 worse, −8.8R over 20 sessions
  (research/bdi/greenweek_0102/pmshorts/results_live.json).
- The same 65-lot pile is what made Testing E's +26.3R day, so a cap would have cut the week's only winner too.
- The open **PILE-SHADOW** card (record-only log, scored after 15 sessions) already covers the measuring part.
  Card draft SAT-LOTS asks whether to look further; recommendation No.

**Reading:** the week's hand-back is hold-to-the-close shorts with large open gains meeting a late bounce (12-30) and
a rally afternoon (12-31). The allowed tools fired: the −2R stop removed about 97R of further entries. The honest gap
is a long side that pays on those afternoons, which is a research item (sections 4–5), not an exit rule.

## 4. Rule-18 rework round (task 2)
Pre-registered in rework/PREREG.md (sha256 in PREREG.sha256, pushed in commit 927d8f244 before any scoring).
Scripts rework/qlag2_bt.py and rework/pead_d2s_bt.py (engines unchanged from 12-30 and 12-26; no new simulator).
Engine: **2-year screen** (open lab frames 2024-10 + 2025-03..2026-11-25, production + time-of-day costs, +1.2 bp
borrow on shorts). Locked block not read (asserted).

| Config | n / sessions | avg R | w/o best day | w/o top 2 | day t (bar) | best-day share | periods | baseline | verdict |
|---|---|---|---|---|---|---|---|---|---|
| **QLAG2-S** quiet + has not fallen (fromOpen ≥ 0), SPY < −0.5% | 4,969 / 105 | +0.013 | −0.010 | −0.030 | +0.26 (3.60) | 176% | +0.012 / −0.049 / +0.079 | excess vs same-minute random short +0.026 (t 1.24) | fail; "debatable" on the letter only |
| QLAG2-F quiet + already fell (mirror) | 7,466 / 108 | −0.003 | −0.032 | −0.048 | −0.06 | – | +0.081 / −0.127 / +0.007 | excess +0.018 (t 1.24) | mirror |
| QLAG2-L has not fallen, any volume (mirror) | 26,825 / 108 | −0.086 | −0.097 | −0.108 | −2.19 | – | −0.124 / −0.110 / −0.009 | excess −0.011 (t −0.77) | mirror ("really bad" level) |
| **PEAD-D2S X8 beat** day 2 after a ≥ +8% reaction with a positive EPS surprise, 12:00–13:25 | 303 / 139 | **+0.095** | +0.082 | +0.069 | +1.37 (2.14) | 16% | TRAIN +0.166 / VALID +0.005 | random window bar +0.046 (pct 100%) | **near-miss** (fails day t and VALID is flat) |
| PEAD-D2S X4 beat | 625 / 188 | −0.008 | −0.019 | −0.031 | +0.21 | – | +0.082 / −0.113 | random −0.010 (pct 53%) | fail |
| PEAD-D2S X8 miss (mirror) | 33 / 27 | +0.064 | +0.006 | −0.027 | +0.40 | 92% | +0.135 / −0.020 | – | too thin to separate |

**Configs tried: 6. Finalists: 2 (QLAG2-S, PEAD-D2S X8 beat). Passed: 0.**

- **QLAG2: the lag ingredient is not the edge.** Requiring that the quiet name had not fallen yet adds +0.016R over
  quiet names that already fell. What matters is "quiet" itself: +0.099R over the same lag rule on any volume. The
  result is still decided by SPY after the gate (SPY down to the close +0.263, up −0.361).
  - It meets the pre-registered "debatable" wording (avg > 0, 2 of 3 periods, excess t ≥ 1), and its live relative
    GEN-261205-04 is positive, so the 11-19 admission route is formally open. **BDI does not recommend a seat:**
    w/o best day is negative, day t is 0.26 against a bar of 3.60, and the live relative already trades this idea in
    Testing E. Card draft SAT-QLAG2 (recommendation No). The 2-year frames are spent for this lineage (7 configs);
    the forward tally swing1230-L25 stays the test.
- **PEAD-D2S X8 beat improved again** (12-26 parent +0.061, t 0.76 → +0.095, t 1.37; best-day share 16%) and now
  beats the fixed no-look-ahead baseline (+0.046). But VALID is +0.005 and it is long beta (up days +0.284, flat
  +0.017, down −0.006). The parent is not live or top-10, so the admission rule does not apply. Backlog note only
  (mh-1209-earn-s4, lineage 17). A further round needs revenue / guidance surprise or analyst revisions, not timing.
- **Baseline fix delivered** (promised 12-26): the random control now draws a bar in the entry window on every flagged
  symbol-day, whether or not the rule fired. About half of the PEAD result is the day set, half the entry.
- **Rule-26 items flagged and not run:** EARN-ODD rework (closed by GW19: −0.039R, day t −1.91,
  greenweek_0102/r201audit/NOTES.md); afternoon-short sizing / crowding caps (GW2 (c): −8.8R, 6 better / 14 worse);
  day-type switches (Compass gate forward log: blocked lots −0.183R, session t −2.35, no control yet,
  week_review_1231/REVIEW.md); earlier exits on gap-down short fades (REVIEW.md: about −156R).

## 5. Light scan (task 3): proposals only
Three web searches (read-only). Two ideas added to research/backlog.jsonl as status `idea` (0 configs):
- **scout-0102-bbwin1-buyback-window-dip-long** (long, not tape-gated; aimed at the quiet-day gap in GW16).
  - Mechanism: companies running open-market buybacks buy after drops and below the day's VWAP, and stop in the
    blackout before earnings. So an intraday dip in such a name has a patient buyer in the open window only.
  - Test: the same dip-reclaim long in the open window vs the blackout window of the same names (mirror), 2 configs,
    using the earnings dates MCF already has. An EDGAR buyback flag only if that separates.
- **scout-0102-gammaeod1-stock-gamma-last-half-hour** (both sides, last 30 minutes).
  - Mechanism: option market makers hedge in the stock into the close: short gamma pushes with the day's move, long
    gamma against it (pinning). Stock-level version of the index effect already in the backlog (ix-oe, EODREV1).
  - Needs a data check first: MCF has no 2-year option positioning history. Only an expiry-Friday strike-pin proxy
    is testable today. Linked to this week's last-45-minute hand-back, as a setup idea, not an exit rule.
- **Not added:** January loser rebound (already in the backlog: cwt-c-c5-calendar, parked; TAXLOSS1's December window
  has passed for this year); stock-level option flow in the first 30 minutes (guild-1111-optflow-call-share, parked).

Sources:
- https://research.monash.edu/en/publications/daily-entry-and-exit-triggers-for-open-market-repurchases/
- https://papers.tinbergen.nl/21101.pdf
- https://mpra.ub.uni-muenchen.de/93204/1/MPRA_paper_93204.pdf
- https://www.aeaweb.org/conference/2025/program/paper/N7rsBN2N
- https://ou.edu/dam/price/Finance/CFS/paper/pdf/pearsonPoteshmanWhite.pdf
- https://www3.nd.edu/~zda/EOD.pdf
- https://www.lehigh.edu/~xuy219/research/ToY.pdf

## 6. Plan for next week (Mon 01-04 .. Fri 01-08, five full sessions)
1. **Friday 01-08 review is the first regular one since 12-18.** Whether the overdue lists (FOOTRACE-EXIT 4,
   RETIRE-R3 7, GY-LIFE 1, RW7 among them) apply from Monday or wait for Friday is the owner's open FRIDAY-DATE /
   WK-01 card. BDI adds no new ask. With no answer everything plays as it is.
2. **BBWIN1 step 1** (pre-register first; 2 configs; 2-year screen): open-window vs blackout-window dip long.
3. **Forward reads, unchanged rules:** T1 late-tail (week 2 of the forward read), swing1230-L25 for the QLAG family,
   the −2R stop corrected what-if by week.
4. **New long seats read-out** (backlog nightly-1230-gen-long-seat-downday-readout): 5 of the 22 long picks seated
   12-28..12-30 have traded (36 trades, −24.2R); report at 15 active days / 30 trades, no early verdict (rule 24).
5. **Earnings season prep:** the blackout calendar still needs a seed or second source before 01-11 (GW18); the busy
   season starts 01-25. Dispatching `earnings-data.yml` is not pre-approved.
6. **Housekeeping to route:** `rsis_3` KeyError in the backlog re-test (third week); discover cron skipped three
   Saturdays running (the open WK-D6 dispatch-chain card covers the cause).
7. **Scorecard watch (report only):** Testing H negative w/o its best day four weeks running; 12-31 was the worst A–H
   day since ARENA (−161.8R).

Configs this run: rework 6 + give-back checks 2 (no tuning) = **8**. Educational only — not financial advice.
