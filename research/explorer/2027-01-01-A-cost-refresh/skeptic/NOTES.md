Educational only — not financial advice

# A22 cost refresh — adversarial skeptic (2027-01-01)

Research only. Every number is **Live (paper, run 1)**, 10 journals, costs in. FIT = 10-14..11-25 (31 sessions, 32,111
trades), GAP = 11-27..12-01 (3 sessions), TEST = 12-02..12-31 (21 sessions, 12,065 trades). E = frozen LIVE-L predicted
cost minus realised cost, R per trade, realised clipped at the frozen A1 bounds (-0.379R / +0.608R). E < 0 = backtests
charge too little. Ranges are 90%, session-clustered, A3 draws (seed 20270101); 21 sessions make them somewhat too narrow.
Rule changes inside the windows: 11-20 stop-price rounding, 11-23 burst brake, 12-02 ARENA (1R halved, one rulebook, seat
moves), 12-03 halt scale, 12-20 one-pool judging. **All 21 checks below are [added]: counted, no verdict.** No setup's R
record is cited (cost numbers only), so no avg-R-without-best-day table applies.

## One-line verdict
**PROMISING by the scoring rule** (pooled E -0.0137R, four stop cells MISS), valid only if the coordinator records a
waiver of the strict parity gate; without that waiver the PREREG letter says INFRA. Honest caveat: the numbers are right,
but about half of the miss is which setups traded and how trades ended, not dearer fills, and nothing here supports
replacing the cells.

## What I could not break
- **The arithmetic.** 10 TEST trades (4 stops, 3 market exits, 3 targets) rebuilt by hand from live.parquet, exitbars.parquet
  and cells_live.json match the scored table to 6 decimals (spotcheck.csv). No bug found.
- **The pooled number.** -0.0137R stays between -0.012R and -0.016R without any one session, between -0.011R and -0.016R
  without any one account, and between -0.011R and -0.014R for clips from 0.5 / 99.5 to 10 / 90. With the setup as the
  cluster (244 setups) the range is -0.019..-0.009. Session mean -0.014R, account mean -0.011R (9 of 10 accounts negative).
- **The stop cells as a cell-model error.** Stop E is -0.046R; negative in all 10 accounts (-0.024R to -0.072R), in 43 of
  the 51 setups with 20+ stops, -0.043R without the 5 busiest setups, setup-clustered range -0.055..-0.037. It is a shift
  of the whole distribution: the median stop trade moved from -0.003R to -0.038R.
- **The parity miss cannot move anything.** Scored with cells rebuilt on today's FIT pack instead of the frozen file,
  pooled E is -0.0137R (same range) and the four MISS cells are identical to 4 decimals. Only $5-10 stop moves
  (-0.032R to -0.030R, information only).
- **Not ARENA, not the holidays.** The stop gap was already -0.029R in the GAP week, before 12-02, and the Graveyard,
  outside ARENA, shows the same stop E (-0.045R). Quoted half-spread at entry is unchanged (5.16 to 5.23 bps).

## What bends or breaks

**1. "TEST E is pure drift since 11-25" is wrong as worded: about half is setup mix.**
The frozen cells have E = 0 on FIT only for FIT's own setup mix. On the setups that traded in both windows:

| cut | setups | share of TEST | FIT E at TEST setup weights | TEST E | change inside the same setups |
|---|---|---|---|---|---|
| all exits | 72 | 64% | -0.0065R | -0.0123R | **-0.006R (-0.012..+0.001)** |
| stop exits | 36 | 50% | -0.0236R | -0.0520R | **-0.028R (-0.041..-0.017)** |

So the setups that traded in December were already under-charged in the fit window. Inside the same setups the pooled
change is -0.006R with a range that includes zero, and the stop change is -0.028R, just under the 0.03R line.
Per-setup error is large even in-sample: 8 of the 51 FIT setups with 200+ trades sit beyond +/-0.03R (chance alone: under 1),
and 13 of 40 on stops (chance alone: about 2). LIVE-L is a pooled model; for one setup it is good to about +/-0.025R, refresh or not.

**2. "Stops cost 0.046R more" mixes three different things; only about a fifth is a nameable lasting cost.**
Stop trades, FIT to TEST, unclipped R per stop (timeline_stops.csv, entry_leg_by_kind.csv):

| part | FIT | TEST | change | what it is |
|---|---|---|---|---|
| price move between decision and fill | -0.049 | -0.023 | **+0.027** (+0.013..+0.042) | not a fill cost: see below |
| quoted half-spread at entry | 0.046 | 0.049 | +0.004 | crossing the spread |
| stop rounding rule (11-20) | 0.001 | 0.009 | **+0.008** | 0.50c per share, mechanical, lasting |
| stop fill beyond the broker stop | 0.044 | 0.060 | +0.016 | followed wider spreads, then faded |
| LR8 charges and fees | 0.068 | 0.066 | -0.002 | modelled, per share |

- **The biggest part is entry timing, not execution.** Trades that later stop out were, in the fit window, filled 5 bps
  *better* than the decision close, because price was already moving against them. In December that was 2.5 bps. Over all
  trades the same move is +0.006R (-0.001..+0.012). The gap between the entry leg of target trades and stop trades shrank
  from 0.081R to 0.039R. 58% of the rise on stops is fewer quick stop-outs (under 15 minutes: 18.1% to 9.7% of stops).
  A backtest makes its own quick stop-outs at its own rate, so this part belongs to how December trades ended.
- **The rounding rule is real but small.** Floor / ceil away from price costs 0.50c per stop against round-to-nearest,
  which is +0.0106R per TEST stop. 21% of FIT stops were already under it, so 0.008R is missing from the frozen cells.
  T2's "+0.018R step on 11-20" is too large: stop E in 11-20..11-25 was only -0.006R.
- **The rest of the stop fill followed the spread.** Median quoted spread on stop trades was 5.0c in the fit, 7.0c in
  12-02..12-16 and 4.1c in 12-17..12-31; fill beyond the broker stop was 2c, 3c, 2c. The ratio stayed at about 0.43.

**3. "The pooled size alone would pass" sits on the line.**
-0.0137R against a 0.015R limit. It is -0.0163R without 12-02 (the one strongly positive day, ARENA's first), -0.0153R
unclipped, -0.0189R in the Graveyard. The pooled class also depends on exit mix: with TEST's per-kind errors the limit is
crossed once stops are more than 30% of trades, and 35 of the 51 larger FIT setups have a stop share above that.

**4. A pooled error of this size is ordinary between neighbouring months.**
Placebo inside FIT: the same formula fitted on 11 sessions and scored on the next 10, rolled 11 times (placebo_fit_windows.csv).
- Pooled E ran from -0.003R to +0.018R; first 16 sessions scored on the last 15 gives +0.012R.
- Mean absolute cell error ran 0.012R to 0.023R (median 0.013R); TEST under the frozen cells is 0.018R.
- Stop E ran from -0.017R to +0.036R. December's -0.046R is outside that, so the stop cells are the only unusual thing.
One month cannot tell a December effect from a lasting change. The candidate cells make the point from the other side:
scored back on FIT they over-charge by +0.017R pooled and +0.047R on stops, on GAP by +0.006R and +0.016R. A December
refit is as wrong for October-November as the frozen cells are for December.

**5. The refit is "better" by the letter, but one number does the same job.**
Scored on 12-17..12-31, fitted on 12-02..12-16 (holdout_alternatives.csv; my frozen and refit rows equal T3's):

| model | numbers learnt | mean abs error, 13 cells | fall | 11 price x kind cells | fall | cells beyond 0.03R |
|---|---|---|---|---|---|---|
| frozen | 0 | 0.0156R | | 0.0166R | | 3 |
| T3 refit | 36 | 0.0093R | 40% | 0.0078R | 53% | 1 (over-charging) |
| frozen + 0.047R on stops | 1 | 0.0102R | 34% | 0.0079R | 52% | 0 |
| frozen + one shift per exit kind | 3 | 0.0094R | 40% | 0.0057R | 65% | 0 |
| half frozen, half refit | 36 | 0.0093R | 40% | 0.0064R | 62% | 0 |

- The whole gain is the stop level. The 36 refitted coefficients add nothing over one shift, and leave one stop cell
  over-charged by 0.034R.
- With the halves swapped the result holds: refit falls 64%, the one-number version 71%.
- The refit's holdout score (0.008-0.009R) beats all 11 placebo windows (best 0.012R). Expect a December refit to score
  nearer 0.013R later, which is about the 25% bar, not 40%.

**6. What this refresh does not tell us.**
- It is a paper-cost model. 0.048R of the 0.122R realised cost in TEST is the fixed LR8 charge, fees and borrow, which are
  formulas and cannot drift. Only the other 0.075R is observed, and it is a paper fill against model prices.
- 36% of TEST stop fills (31% in FIT) are at a price worse than any print in the exit-minute SIP bar: paper fills follow
  the quote. Nothing here says what real-money stops, queues or size would cost (A5 said the same).
- Stop exits exclude trailed stops (8.9% of December stops, 2.6% in the fit), as the tracks already say.

## Claim by claim
| claim | status | how to word it |
|---|---|---|
| Pooled E -0.0137R (range -0.0187..-0.0083), under-charging | SURVIVES | Keep. Add: a gap of this size is ordinary between neighbouring months (placebo -0.003R..+0.018R). |
| Verdict PROMISING, four stop cells MISS | SURVIVES | By the scoring rule, with the parity waiver recorded. $20-50 stop is -0.0298R without its largest setup: borderline. |
| "Pooled size alone would pass" | WEAKENED | "On the line": -0.0163R without 12-02, -0.0153R unclipped; crossed at a 30% stop share. |
| "FIT E is zero, so TEST E is drift since 11-25" | REFUTED | "About half is setup mix": inside the same setups -0.006R pooled (range includes zero), -0.028R on stops. |
| "Stops are under-charged by 0.046R, about 4 bps per stop-out" | WEAKENED | True as a cell error. Of the cost rise, 0.027R is entry timing, 0.008R the rounding rule, 0.016R a spread-linked stop fill that faded. |
| T2: "stop slip stepped up on 11-20, about +0.018R" | WEAKENED | The rule costs 0.50c = 0.011R per stop; 0.008R is not yet in the cells. |
| "ARENA size is not the cause" | SURVIVES | Stronger: the stop gap opened in the GAP week, before ARENA. |
| "Holiday weeks are not the source; no trend" | SURVIVES | Add: one month cannot separate December from a lasting change. |
| T3: "the refit is better (40% fall)" | WEAKENED | "Met by the letter; one stop number does as well (34-52%); 36 coefficients are not supported." |
| Candidate cells file as a later replacement | WEAKENED | Keep it only as a file to score on January trades. It over-charges FIT trades by +0.017R. |
| T4: "add +0.045R per stop exit, or +0.015R flat" | WEAKENED | A stress band for reading backtests, not a correction. The lasting part is about +0.01R per stop. |
| "LIVE-L is still better than LR8-research" | SURVIVES | Not attacked here; two verifiers reproduced -0.051R. |

## What can be used, next step
- **Keep the frozen cells.** They are still the better model and the pooled error is inside normal month-to-month noise.
- **Read thin backtest margins with a stress band:** up to 0.015R per trade, or 0.045R per stop exit, as "what December
  looked like". Do not book it as a correction.
- **One lasting, nameable item:** the 11-20 rounding rule, about 0.5c per stop exit. It could be charged exactly where it
  happens (stop fill price in the backtest or one line in the cost model). That is a backlog idea, not adopted here.
- **The cheap decisive test:** score the frozen cells and the unvalidated candidate on January Live trades. It gives
  the candidate its first out-of-sample score and separates December from a lasting change.
- **If a refit is ever pre-registered:** fit at least two months after 11-20, pin the exit bars, and add a term a backtest
  knows (quick stop-out or holding time) so entry timing stops leaking into the stop cells.

## Caveats on my own checks
- The setup comparison covers 64% of TEST trades (50% of stops); setups new in December cannot be compared.
- The placebo windows overlap and use 11-session fits, which are noisier than the 31-session frozen fit.
- The half-spread split uses the quote logged at the signal and the decision-bar close, not the mid; it is approximate.
- "Entry timing" rests on exit kind and holding time, which are outcomes: it describes where the gap sits, not a cause.
- The decision-to-fill move is not a stable setup trait either (18 shared setups, correlation 0.22 between windows).
- Chance counts for per-setup errors assume independent trades, so they understate noise somewhat.

## Configurations tried: 21, all [added], no verdict
1. Hand rebuild of 10 TEST trades from the raw pack
2. Leave-one-session-out, pooled and stops
3. Leave-one-account-out, pooled and stops
4. Equal weights by session and by account
5. Five clip levels and medians
6. Stop E and its parts by period, with the rounding rule taken out
7. Entry leg by exit kind and by holding time
8. Same-setup comparison, three cuts
9. Per-setup error spread inside FIT
10. Setup as the bootstrap cluster
11. Placebo: 11 rolling fit / score windows inside FIT, plus a 16 / 15 split
12. Holdout alternatives: four simpler models beside the refit
13. Holdout with the halves swapped
14. Cost split: half-spread, decision-to-fill move, exit leg, assumed vs observed
15. Decision-to-fill move by setup
16. Candidate cells scored back on FIT and GAP
17. Paper-fill diagnostics
18. Exit mix needed to change the pooled class
19. TEST scored with cells rebuilt on today's FIT pack
20. Holding-time mix of the stop entry leg
21. The four MISS cells: without an account, without the largest setup, by account group

Files: checks.py, checks.json, spotcheck.csv, timeline_stops.csv, weeks_kind.csv, entry_leg_by_kind.csv,
placebo_fit_windows.csv, holdout_alternatives.csv, miss_cells.csv.
