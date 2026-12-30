Educational only — not financial advice

# KH-04 Repeat movers — PRE-REGISTRATION

Run 2026-12-30 KH, lane H (Move Hunt), area KH-04. Written 2026-12-30 about 15:00 ET, committed and pushed BEFORE
any outcome is scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed. Prior work and data plan:
`DISPATCH.md` in this folder.

**In plain words.**
1. Each session has a list of its 50 biggest movers (25 up, 25 down, best 90-minute move from 09:50 on). If a name
   was on that list on one of the last 5 sessions, is it more likely to be on it again today, and does knowing
   that add anything to what we already see at 09:50 (how volatile the name is, yesterday's range, the opening
   20 minutes)?
2. If it moves again, which way: the same way as its last big move (unfinished repricing) or back (overshoot)?
3. 18 cells are fixed below; ONE is the primary test for WHO and ONE for WHICH WAY. They are scored on
   2025-04-07..2026-05-21; at most 4 cells are then scored ONCE on 2026-06-01..2026-12-23.
4. "Repeats are real but the volatility facts already carry them" and "no direction" are both valid results.
   Every earlier direction clue in this family died on the later block.

Looked at before this file: the session list and counts of the KH-03 build (`build/sessions.csv`), the column names
and date range of the earnings calendar and of the borrow / fund-class file, the header of the stored catalogue,
and the prior studies in DISPATCH.md. No repeat rate, no membership overlap between sessions and no forward
return was computed or read. Configurations scored so far: 0. Catalogue-history family before this run: 0.

## 1. Question, mechanism, prior

**Question.** Decision time 09:50:00 ET. (WHO) Is a name that was a catalogue mover on at least one of the prior 5
good sessions more likely to be one of today's 50 movers than the day's base rate, and does a ranker that knows
this find more of today's movers than the same ranker without it? (WHICH WAY) From the 09:51 open, is the
market-adjusted move over the next 90 minutes and to 15:55 in the direction of the name's most recent catalogue
move different from zero and from the same-side move of equal-volatility names with no catalogue history?

**Mechanism (each part can fail).**
- *Persistence (WHO).* News, repositioning and attention take several sessions to work through, and volatility
  clusters, so a name that just made a top-50 move is "in play" again. Prediction: repeat rate above base, highest
  at lag 1 and falling with lag, rising with the count of recent appearances, AND still there among names with an
  equal 5-session realised range and an equal opening 20 minutes.
  *What falsifies it:* (a) no raw lift; (b) the lift vanishes inside equal groups of 5-session realised range
  (then it is only a stale ATR14: moves are ranked in ATR units and ATR14 lags a volatility jump); (c) it vanishes
  when today's movers are ranked in % instead of ATR; (d) it vanishes once the name's own long-run membership rate
  is known (then it is "usual suspects", a name type, not a recent event); (e) the 09:50 facts already carry it
  (zero added recall).
- *Direction (WHICH WAY).* Two rival stories. Under-reaction: the first move was incomplete, so the next move
  continues. Overshoot: the first move went too far, so the next move reverses. Registered two-sided.
  *What falsifies both:* the signed move sits within noise of zero, equals the matched control, exists only
  unhedged (SQZR1: "SPY direction, not the jump"), or flips sign between DEV and HOLDOUT.
- *Condition known at decision time (C3-MECH):* prior sessions' catalogue lists (known at each prior close), prior
  daily bars, today's bars that start before 09:50. Today's membership is the target, never a feature. No
  day-type switch.

**Prior (must not be contradicted silently; numbers and files in DISPATCH.md part 2).** Yesterday's range alone:
9.8% of top movers in 50 names vs 4.7% random (MOVEHUNT_1127 K4, lift 2.09, day t 11.0), but only +0.09 weight
inside the 8-feature K6 (23.0%). OV-06: prior-day range / ATR 1.77x in ATR labels and 0.95x in % labels. Direction
the day after a big DAILY move: SQZR1 0 of 8, EC-DAY2 refuted, SECPERSIST −0.109R, H3 short −0.039R but +0.039R
better than a random short (t 2.42). **New here:** catalogue membership as the feature, lags 1-5 and counts, the
lift over known features, direction relative to the catalogue side.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars to 2026-10-05 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10` release assets) | all of DEV and the first 88 HOLDOUT sessions; survivor-biased tier |
| 1-min bars from 2026-10-06 | **Live session bars** (`bars-2026-10` .. `bars-2026-12`) | the last 53 HOLDOUT sessions; shown apart |
| Daily bars | built from the 1-min packs (09:30-15:59) | no `1day` pack is opened |
| Stored catalogue | `research/bdi/moves/moves.csv` (Live Move Hunt catalogue, 36 good sessions 2026-10-29..12-23) | cross-check only, read ONLY in the holdout pass (its dates are HOLDOUT dates) |
| Borrow flag, fund class | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` (1,226 names: `etb`, `kind`) | a December 2026 flag, not dated: caveat; names not in the file = class unknown, not easy to borrow |
| Earnings days | `research/earnings_cal_1222/earnings_calendar.csv` | covers 2026-04-29 on only: a descriptive cut in the holdout pass, NOT a model feature; calendar date (`event_ts_et`) is used, never its `reaction_date` pick |

Every number is a **bar study** on those tiers, not Live trades, not a 2-year backtest. No Alpaca request is
planned (0 so far). Footer check before reading any file: min(ts) >= 2025-03-01. `bars2y-2024-09` / `2024-10` are
not used. The locked block 2024-11-01..2025-02-28 is never read, also not for look-backs: every history starts
fresh at 2025-03-03. Packs have no quotes: no spread.

## 3. Sessions and split (by date only)

Good session = a pack session that is not in the fixed exclusion list (half-days 2025-07-03, 2025-11-28,
2025-12-24, 2026-11-27, 2026-12-24; short packs 2026-12-02, 2026-12-15) and passes the FULL test (SPY >= 385
one-minute bars and >= 2,000 symbols with a bar after 15:00). **"Prior session" and every lag count GOOD sessions
only**; excluded sessions are skipped in every trailing window.

| block | dates | good sessions | use |
|---|---|---|---|
| warm-up 1 | 2025-03-03..2025-03-28 | 20 | ATR14, ADV20, volume medians; no catalogue yet |
| warm-up 2 | 2025-03-31..2025-04-04 | 5 | first 5 catalogue sessions (feed the lags); never scored |
| **DEV** | 2025-04-07..2026-05-21 | 280 | all configurations |
| - DEV-fit | 2025-04-07..2025-08-29 | 100 | fits the rankers of section 6 |
| - inner purge | 2025-09-02..2025-09-08 | 5 | not scored by the rankers |
| - DEV-score | 2025-09-09..2026-05-21 | 175 | scores the rankers (cells A1-A4) |
| purge | 2026-05-22..2026-05-29 | 5 | never scored (its catalogue lists feed HOLDOUT lags) |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | scored ONCE |

Counts are from the KH-03 build's `sessions.csv` (458 packs, 451 good); the builder recounts and states any
difference. Sessions from 2026-12-28 are left to the forward re-scores of other areas. The HOLDOUT dates were
scored by KH-02 / KH-03 for other questions; no repeat-mover number has been read on them. Model-free cells
(A5, A6, all of B) use all 280 DEV sessions. The tariff-shock stretch 2025-04-02..04-11 puts 5 sessions in DEV
(04-07..04-11): every primary is also shown without them. Holdout outcome columns are written to separate files
nobody opens before the freeze.

## 4. Universe, catalogue, repeat flags (all fixed now)

**Eligible name E(s), per session** (known before the open): in that session's pack; >= 20 prior daily bars;
prior close >= $5; atr14 / prior close >= 1%; **adv20 >= $75M** (mean of the prior 20 sessions' dollar volume
summed from 1-minute bars 09:30-15:59). Why $75M: minute-summed dollar volume is 0.79 of the daily figure, so
$75M on this basis is the stored catalogue's $95M daily floor (KH-03 BUILD section 7: overlap 62.3% vs 57.7%).
The whole pack universe is used (ETFs and funds included, as in the stored catalogue).
atr14 = `mcf/features.py atr(daily, 14)` on prior daily bars.
- **Price-break screen.** A session where |ln(09:30 open / prior close)| >= ln 1.5 is a break session for that
  name: the name is not eligible on it and on the next 14 good sessions, and a membership on a break session does
  not set a flag. (Also removes real overnight moves of 50%+; counted and listed.)
- **Coverage at 09:50.** >= 15 one-minute bars starting 09:30..09:49 and one starting 09:45..09:49; else the
  name-session is out of E (counted).

**Catalogue CAT75 (primary; same definition as KH-02 / KH-03, `research/bdi/moves/moves.py` v1 from 09:50).**
Decision points every 5 minutes 09:50..15:00; decision price = last close before the decision minute; move = to the
best high (up) / low (down) of the next 90 minutes capped at the 15:54 bar, >= 5 bars in the window; in atr14
units; per name and side the best decision point; **top 25 up + top 25 down** among E(s). Built with
`research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py` (stages list / reduce / assemble,
extended to keep every eligible name's best up and down move). All of it lies at or after 09:50, so the same
list is today's target and, on prior sessions, the feature.
- **CAT95** (secondary): the same with adv20 >= $95M minute-built (the KH-03 registered floor).
- **CATFULL** (descriptive, prior sessions only): decision points from 09:35 (the stored catalogue's clock).
- **Target** y(i, s) = 1 if name i is in the top 25 up or the top 25 down of CAT75 on session s (a name on both
  sides counts once). **% label** (cell A4): the same with moves ranked in % of the decision price.
- **Overlap check** (names only, no outcome): share of the stored catalogue's names found in CAT75 on the common
  sessions. Below 55%: every "capture of the Live Move Hunt catalogue" sentence is INFRA and the results are
  worded "rebuilt catalogue" only.

**Repeat flags for name i on session s** (lag k = the k-th prior GOOD session; a name not eligible there is not
a member):
- `mem_k` (k = 1..5): member of CAT75 on lag k. `REP5` = any of them. `CNT5` = number of lags with a membership
  (0..5; both sides on one session count once).
- `lag_last` = the smallest k with a membership. `last_side` = the side on that session (both sides: the side
  with the larger move in ATR; flagged `both_day`).
- `pattern` (CNT5 >= 2): SAME = every appearance on one side; MIXED = otherwise; FLIP = the two most recent
  appearances on opposite sides.
- `H` = the name's long-run membership rate, sessions s−6 and earlier only: (k + 2) / (n + 50), k = member
  sessions among the n earlier good sessions on which it was eligible (shrunk to 4%; always defined).

**Known-facts baseline (features of ranker B; all known at 09:50:00).**
1. `atr_pct` = atr14 / prior close. 2. `ladv` = ln adv20. 3. `prng` = prior session's true range / atr14.
4. `rr5` = mean true range of the prior 5 sessions / atr14 (the stale-ATR control). 5. `pdv` = prior session's
dollar volume / adv20. 6. `gap` = |09:30 open − prior close| / atr14. 7. `or20` = (high − low of bars
09:30..09:49) / atr14. 8. `rvol20` = volume of bars 09:30..09:49 / the mean of the same window over the prior 20
sessions. 9. `fo20` = |last close before 09:50 − 09:30 open| / atr14.
Each is turned into its percentile rank among E(s) that session (0-1). Missing -> 0.5, counted.

## 5. WHICH WAY event, control, outcomes

- **Event** = a name in E(s) with REP5, side = `last_side`. Decision 09:50:00 on bars that start before 09:50.
  **Entry price P_e = the open of the name's first bar starting 09:51..09:55** (one-minute delay; none -> dropped
  and counted). SPY's entry = the open of its bar at the same minute.
- **Horizons.** 90 minutes: P_h = close of the last actual bar starting <= entry minute + 89. CLOSE: the last bar
  starting <= 15:54. (60 minutes: descriptive.) An exit needs a bar within the last 5 minutes of the window.
- **Market-adjusted signed move, ATR units (the B outcome):**
  `adj_h = side × [ln(P_h / P_e) − beta × ln(SPY_h / SPY_e)] × P_e / atr14`; raw = the same without the SPY term.
  beta = OLS slope of the name's daily close-to-close returns on SPY's over the prior 60 good sessions (>= 30,
  else 1.0), clipped to [−3, 4] (inverse funds keep a negative beta).
- **Matched control.** Names j in E(s) with CNT5 = 0, not i, a valid entry and exit, in the same per-session
  quintile of `rr5` and the same tercile of `atr_pct`; the 5 nearest by |or20_j − or20_i| (ties A-Z); fewer than
  5 -> all; none -> the event is dropped and counted (no widening). The control takes the EVENT's side:
  control value = mean of `side_i × adjusted move of j`. **Excess e_h = adj_h(event) − control value.**
  This removes whatever that side earned in equal-volatility names that morning (the SQZR1 / H3 lesson).
- **Unit and statistics.** One event = one name-session. Per-session mean of e_h, then the mean over sessions.
  Every row: n events, sessions, avg, avg w/o best day, avg w/o top 2 days, best-day share, day-clustered t
  (`mcf/analytics/robust.py day_t` on per-session means). WHO cells: the per-session value is the day's recall
  or rate difference; the same columns apply. Positive = continuation, negative = reversal.
- **Short-side flags.** `ssr` = the prior session's low <= 0.90 × the close before it (restriction carries into
  today) or today's low before the entry <= 0.90 × prior close. `etb` from `classes.csv`. A short counts only
  when etb and not ssr; all names are shown beside.

## 6. Cells (counted)

**Rankers (cells A1-A4).** Plain logistic regression of y on the listed features, one row per eligible
name-session, L2 with C = 1.0, no search, no interaction terms, no re-weighting. **B** = the 9 baseline features.
**B+R** = B + mem_1..mem_5 + CNT5 / 5. **B+H** = B + percentile rank of H. **B+H+R** = all. On DEV: fitted on
DEV-fit, scored on DEV-score. For the HOLDOUT: refitted on all 280 DEV sessions, coefficients written and hashed
at the freeze. recall@K = today's movers among the K highest-scored eligible names / today's movers (ties A-Z).
Cell value = the per-session PAIRED difference in recall, in percentage points.

**Gated grid: 18 cells (6 WHO + 12 WHICH WAY).**

| # | test | definition | outcome (per session) | side |
|---|---|---|---|---|
| **A1 = P0-WHO** | added lift | B+R vs B, target CAT75 | recall@50(B+R) − recall@50(B) | one-sided > 0 |
| A2 | added lift, wider list | B+R vs B | recall@100 difference | > 0 |
| A3 | recent, not usual suspects | B+H+R vs B+H | recall@50 difference | > 0 |
| A4 | % label | B+R vs B, both refitted on the %-ranked target | recall@50 difference | > 0 |
| A5 | raw repeat rate | P(y \| REP5) − P(y \| all of E(s)), all DEV | points (ratio shown beside) | > 0 |
| A6 | matched repeat rate | within cells of rr5 quintile × or20 quintile × atr_pct tercile: P(y \| REP5) − P(y \| CNT5 = 0), weighted by repeat names per cell (cells with >= 1 repeat and >= 3 others) | points | > 0 |
| **B1 = P0-WAY** | all repeats | REP5, 90 minutes | excess e_90 | two-sided |
| B2 | all repeats | REP5, CLOSE | e_close | two-sided |
| B3 | yesterday | lag_last = 1, 90 minutes | e_90 | two-sided |
| B4 | yesterday | lag_last = 1, CLOSE | e_close | two-sided |
| B5 | older | lag_last = 2..5, 90 minutes | e_90 | two-sided |
| B6 | prior up move | last_side up, 90 minutes | e_90 | two-sided |
| B7 | prior down move | last_side down, 90 minutes | e_90 | two-sided |
| B8 | yesterday up | lag_last = 1 and up, 90 minutes | e_90 | two-sided |
| B9 | yesterday down | lag_last = 1 and down, 90 minutes | e_90 | two-sided |
| B10 | same side each time | CNT5 >= 2 and SAME, 90 minutes | e_90 | two-sided |
| B11 | both sides | CNT5 >= 2 and MIXED, 90 minutes | e_90 | two-sided |
| B12 | early move agrees | REP5 and sign(last close before 09:50 − 09:30 open) = last_side, 90 minutes | e_90 | two-sided |

**Descriptive rows (no gate, cannot become finalists): 40.**
WHO (24): DA1 rate and lift by lag 1..5 / DA2 by CNT5 = 0, 1, 2, 3+ / DA3 recall: share of today's 50 that are
REP5 (and lag-1) names, with the list size / DA4 the A5 difference inside quintiles of each of the 8 baseline
features other than rr5 (8 rows) / DA5 size: today's best 90-minute move from 09:50, either side, in ATR and in
%, repeats vs matched names / DA6 A1 and A5 on CAT95 / DA7 A5 with prior membership from CATFULL / DA8 A5, A6
without 2025-04-07..04-11 / DA9 A1, A5, A6 without leveraged and inverse funds / DA10 side table: P(up mover
today) and P(down mover today) by last_side / DA11 B+H vs B and the coefficient table of all four rankers /
DA12 holdout pass only: by bar tier and for names inside vs outside an earnings window (calendar date = this or
the prior session; sessions from 2026-05-13) / DA13 holdout pass only: the raw repeat rate on the stored
catalogue / DA14 single-feature recall@50: CNT5, H, rr5, or20 alone (4 rows).
WHICH WAY (16): DB1 continuation share (adj > 0) vs 50% and vs the control, 90 minutes and CLOSE / DB2 60
minutes / DB3 raw and SPY-hedged moves without the control / DB4 which side made today's best 90-minute move,
relative to last_side, repeats vs matched / DB5 by lag 1..5 / DB6 by CNT5 = 1, 2, 3+ / DB7 FLIP names / DB8
ordinary-move control: names with CNT5 = 0, side = the larger of their own best up / down 90-minute move on the
event's lag session (the same side rule without a catalogue-size move) / DB9 entry at the 09:55 open / DB10
without 2025-04-07..04-11 / DB11 without leveraged and inverse funds / DB12 on CAT95 / DB13 by LR8-strict cost
tier (<= 10 bp, > 10 bp) / DB14 long vs short with the ssr and etb cuts / DB15 by the prior move's rank (1-10 vs
11-25) / DB16 early move disagrees (the complement of B12).

**Trade forms (2)** — engine label "KH-04 bar-return event study with costs"; not the MCF backtest engine, not
Live. One trade per event of the cell at P_e; **1R = 0.25 × atr14** (PROT-27 standard, as KH-02 / KH-03); stop at
1R on 1-minute highs / lows from the entry bar (stop first; gap through -> the bar open; stop fill costed
max($0.02, 4 bp) more); no target; time exit at 90 minutes. **T-CONT** trades `last_side`; **T-REV** the
opposite. Costs with every number, in bp and R: LR8 (`mcf.costs` formulas as in `build_kh03.py lr8_parts`) and
**LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp**; the gate uses LR8-strict. Long and short always apart. Run on B1
on DEV; at the holdout only for the frozen cells, in the direction fixed at the freeze.

**Capture (2).** C1 recall: of each session's 50 catalogue moves, the share on REP5 names, and the share on REP5
names whose frozen trade direction equals the move's side (chance = the same for the matched controls). C2
precision: share of the top-50 names of B+R that are movers, vs B and vs the base rate.

**Total configurations: 18 gated + 40 descriptive + 2 trade + 2 capture = 62.** Anything added later is
labelled "exploratory, post-hoc", counted, and cannot be a finalist. No cell is added, re-windowed or
re-thresholded to cross a bar.

## 7. Pass bars, freeze, verdicts

**Bar for N tests:** |day-clustered t| >= max(1.5, sqrt(2 ln N)). The 12 WHICH WAY cells are two-sided and count
twice: N = 6 + 2 × 12 = 30.
- **DEV: t >= 2.61** (A cells, positive) / **|t| >= 2.61** (B cells), AND the same sign without the top 2 days,
  AND best-day share < 50%, AND the cell floors below.
- **Freeze.** P0-WHO and P0-WAY are ALWAYS scored on the holdout. Plus at most one more DEV-passing cell per test
  (the highest |t|). So k <= 4, **HOLDOUT bar t >= 1.67**, in the direction fixed on DEV (for a B cell: the sign
  of its DEV mean, written at the freeze). Ranker coefficients, finalists, directions, the holdout script and
  its hash are committed and pushed before the single holdout run; descriptive rows, trade forms and capture run
  in that same pass for the frozen cells only.

**WHO — a cell passes on the holdout only if ALL hold:**
1. value > 0 with day t >= 1.67;
2. > 0 without the best day and without the top 2 days;
3. > 0 on DEV(-score) too, and > 0 on both bar tiers of the holdout;
4. size: recall@50 gain >= +1.0 point (half a mover a session more in a 50-name list; A2: +1.5 points; A5 / A6
   need rate ratio >= 1.25);
5. not a units or composition effect: A6 (matched) > 0 with t >= 1.5, A4 (% label) > 0, and DA9 (without
   leveraged / inverse funds) > 0 on the holdout.
- **PASS:** P0-WHO or the WHO finalist meets 1-5. Output = a backlog PROPOSAL only (a feature for Move Hunt
  rankers / Kestrel-M: KM-14), with this evidence. If A3 fails, the passing sentence says "usual suspects (a name
  type), not a recent event".
- **PROMISING:** 1-3 hold but 4 or 5 fails. A named next step is required.
- **FAIL:** otherwise. If A5 and A6 pass their DEV bar while A1 does not, it is reported as "FAIL — absorbed:
  repeats are real, the 09:50 facts already carry them", with the raw rates as the measurement.

**WHICH WAY — a cell passes on the holdout only if ALL hold:**
1. DEV |t| >= 1.5 (P0-WAY) or the DEV bar (finalist), and holdout excess with the DEV sign at t >= 1.67;
2. the same sign without the best day and without the top 2 days; best-day share < 50%;
3. the same sign on both bar tiers of the holdout; the event's own adjusted move (no control) has that sign with
   t >= 1.5, and the raw move has that sign;
4. it beats the ordinary-move control (DB8) and holds at the 09:55 entry (DB9) with the same sign;
5. tradable: the frozen trade form's avg R after LR8-strict > 0 and > 0 without the best day on at least one side
   (shorts only etb and not ssr).
- **PASS:** P0-WAY or the WAY finalist meets 1-5. Output = a backlog PROPOSAL with the mechanism (continuation or
  reversal) and this evidence. Any use as a gate on proven setups or a sizing tilt is rule-26 ask-first and is
  not proposed here.
- **PROMISING:** 1-4 hold but 5 fails (a real lean, smaller than costs), or 1-3 and 5 hold and one part of 4
  fails. A named next step is required.
- **FAIL:** otherwise ("a repeat mover moves again, in no particular direction"). Still report what can be
  salvaged (lag, side, pattern, cost tier, capture).

**Run verdict** = the two verdicts side by side, WHO first; neither is averaged into the other.

**INFRA (no verdict for the test concerned):**
- fewer than 250 scored DEV sessions, fewer than 150 DEV-score sessions or fewer than 120 HOLDOUT sessions;
- median REP5 list below 40 names a session, or median E(s) below 800 names;
- P0-WAY: fewer than 10,000 DEV or 5,000 HOLDOUT events; any other gated B cell: fewer than 2,000 DEV events on
  150 sessions (that cell only);
- more than 10% of REP5 names dropped for a missing entry / exit bar, or more than 20% without a matched control
  (B) or outside a matchable cell (A6);
- any file with min(ts) before 2025-03-01; any feature that changes when later sessions are removed.

**Minimum detectable effect (filled BEFORE any event mean is printed).** WHICH WAY: sd of the per-session mean
from a control-vs-control placebo (for each event, its first matched control scored against the other four, same
side); MDE (80% power, one-sided 5%) = 2.49 × sd / sqrt(sessions), in ATR and R, next to the median LR8-strict
cost in R. If MDE > the cost, the run says "underpowered for a tradable lean". WHO: sd of the per-session recall
difference between ranker B and B refitted with one shuffled-within-session noise feature added; MDE the same way.

## 8. Who does what on DEV (holdout files stay closed)

- **Builder:** sessions, daily features, CAT75 / CAT95 / CATFULL, flags, baseline features, entry / exit prices,
  matched controls, counts (no outcome needed), the overlap check, the look-ahead test (truncate later sessions,
  features unchanged), BUILD.md. Holdout outcome columns go to separate files.
- **Analyst A (WHO):** A1-A6, DA1-DA11, DA14, capture C2, the WHO MDE line first.
- **Analyst B (WHICH WAY):** B1-B12, DB1-DB16 (not DA12 / DA13), T-CONT, T-REV, capture C1, the MDE line first.
- **Analyst C:** independent re-implementation of A5, A1 and B1 from the raw packs (own code; A5 within 0.1 point,
  A1 within 0.3 point, B1 within 0.002 ATR and n within 1%, else stop and reconcile before any freeze).
- **Skeptic pass (separate; its numbers win), checklist:**
  1. Look-ahead: atr14 / adv20 / rr5 / rvol20 / beta / H use prior good sessions only; flags use lists closed
     before today; no bar starting at or after 09:50 in any feature; entry never before 09:51.
  2. Locked block: min(ts) of every file; no 2024 tag opened; warm-up starts 2025-03-03.
  3. Stale ATR: is A5 gone inside rr5 quintiles (A6, DA4)? Is A1 > 0 on the % label (A4)?
  4. Usual suspects: A3 and DA11; top 20 names' share of all repeat memberships.
  5. Mechanical overlap: can one event (a multi-day halt, a deal, a split) sit in both a flag and the target?
     Price-break screen counts; names with a membership on 4-5 of 5 lags.
  6. Leveraged / inverse funds and their mirrors (an up move in one = a down move in its twin): DA9, DB11.
  7. Control fairness: rr5 / atr_pct / or20 of events vs controls after matching; unmatched share; does the
     control's own side-neutral mean differ from zero?
  8. Hedge error: beta for inverse funds and for names with < 30 daily bars; B1 with beta = 1 for all.
  9. One-day / one-name carry: top 2 days, the 5 shock sessions, the top 5 names' share of the B1 sum.
  10. Costs: LR8 vs LR8-strict by price bucket; stop fills on 1-minute bars; ssr and etb shares on the short side;
      the borrow flag is undated.
  11. Survivorship: names eligible in the first 60 scored sessions and absent from the packs of the last 60,
      checked against the round-9 symbol list (13,210 incl. delisted) where it can be found; say what is missing.
      Repeat movers that were later delisted or acquired are the names at risk.
  12. Catalogue identity: overlap with the stored list; everything said as "rebuilt catalogue" where below 55%.
  13. Multiple testing: 62 configurations, bar from N = 30, one holdout run, nothing re-thresholded.
  14. Tiers: DEV is 2-year history bars only; the holdout's two tiers apart.

## 9. What this study will NOT do

No entry or decision before 09:50. No feature from today's catalogue. No read of the locked block. No new trade
simulator beyond the labelled bar-return event study. No gate on proven setups, sizing tilt or day-type switch
(rule 26). No drift into Explorer B30 (day after a loud opening gap) or a movers-snapshot product. No stop / exit
tune, no second look at the holdout, no Alpaca bulk pull, no change to any setup, config, ledger or backlog by
this stage. A PASS only proposes a backlog card.
