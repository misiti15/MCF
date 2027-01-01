Educational only — not financial advice

# KH-10 News before 09:50 as a "who is in play" tag — PRE-REGISTRATION

Run 2026-12-31-20 KH, lane H (Move Hunt), area KH-10. Written 2027-01-01 (holiday, market closed), committed and
pushed BEFORE any outcome is scored. RESEARCH ONLY: no setup, exit, config, rule or account is changed. Prior
work, dedup and data plan: `DISPATCH.md` in this folder. Templates and code to reuse:
`../2026-12-31-KH-down-moves-up-days/` (KH-06), `../2026-12-30-KH-repeat-movers/` (KH-04),
`../2026-12-28-KH-midsession-news/` (KH-02).

**In plain words.**
1. Each session has 50 biggest movers after 09:50 (25 up, 25 down). At 09:50 a frozen score built from nine price
   and volume facts ranks every liquid name; its top 50 holds about a quarter of them.
2. New fact: the company had a news headline between yesterday's close and 09:50. Does adding it put more of the
   50 movers into a 50-name list?
3. Among names with the same gap, the same 09:30-09:50 range and the same early volume, do the ones with a
   headline become movers more often?
4. Which headlines carry it (overnight, pre-market, the 09:30 batch; results or other news), how many names are
   flagged, and is anything left once results headlines are taken out?
5. **69 configurations** are fixed below: 4 gated cells (one primary per lane + the re-order form), 65 descriptive.
   Only 43 sessions exist, so a small true lift can only be read as PROMISING. "No lift" is a valid result.

**Configurations scored so far = 0.** Looked at before this file: KH-02 / KH-04 / KH-06 PREREG, BUILD, NOTES,
HOLDOUT and skeptic files (their published numbers, listed under "Disclosure" in section 3), KH-06
`build/sessions.csv` (session list), KH-04 `frozen/ranker_coefs.json` (the baseline weights), the asset names of
release `bars-2026-12`. No list, recall, precision or headline share has been computed by this run. Alpaca
requests so far: 0. MarcoFlow: 0.

## 1. Question, mechanism, prior

**Question.** Decision time 09:50:00 ET. (A, WHO) Does "nine-fact score + headline" hold more of the session's 50
catalogue movers in a 50-name list than the nine-fact score alone? (B, MATCHED) Inside equal gap x opening-range
x early-volume groups, is a headline name more often a mover than a no-headline name? (C, ANATOMY / USE) Which
headline times and kinds carry it, how wide is the tag, and what is left without results headlines? Direction is
not asked. No trade is built.

**Mechanism (each part can fail).**
- *M1, a reason to trade.* A company headline since the prior close means somebody has a reason to trade the name
  today: the news is read, positions are adjusted, attention stays on the name past the open. Names with a reason
  make bigger moves later in the day than names without one.
- *M0, the rival (the honest prior).* By 09:50 the market has already voted: the gap, the 09:30-09:50 range and
  the early volume carry the whole reaction, and the headline says nothing the tape does not already show.
  KH-06's lesson: own earnings marks movers strongly (+7.80 points against controls) and still adds +0.00 points
  of recall@50.
- *M2, the boring reading.* Some names have a headline every day (large, widely covered names). Then the flag is
  a name trait, not today's catalyst. Checked by the shifted-day placebo and the "fresh" fact.
- **M1 is falsified** if A1 is under +1.0 point or fails its bar (section 8), or if the matched lift B1 is inside
  its placebos. **M2 is the reading** if the flag shifted by 5 sessions does at least half as well.
- *Condition known at decision time (C3-MECH):* bars that START at or before 09:49; prior sessions' daily bars;
  news items with `created_at` in [prior session close, 09:50:00 ET) on sessions whose whole window was ingested
  live. No day-type condition is used or proposed.

**Prior.** Gain of 0 to +1 point of recall@50 (the tag covers about 26% of names; precision 1.6x base before any
matching). Lane B is expected to keep a small positive matched lift; lane C is expected to show that results
headlines carry most of it.

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| 1-min bars, scored sessions 2026-10-20..2026-12-23 | **Live session bars** (`bars-2026-10` .. `bars-2026-12` release packs) | every scored number |
| 1-min bars 2025-03-03..2026-10-19 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10`) to 2026-10-05, then Live session bars | warm-up (ATR14, ADV20, 20-session norms) and the one tree baseline fit (DA2); never scored here |
| Baseline weights | KH-04 `frozen/ranker_coefs.json`, block `holdout.main.B` (sha256 starts `96fc00cb3c4a2aae`) | logistic, nine facts, fitted on 280 sessions 2025-04-07..2026-05-21 (2-year history bars): **before the first live-ingested session; never refitted for the primary cells** |
| News | Alpaca news (`created_at`), pulled with `../2026-12-28-KH-midsession-news/code/build_news.py` for 2026-10-01..2026-12-24, GET only, outside 09:25-16:05 ET, at most 130 requests a minute, counted | **live-ingested only**: an item stamped before 2026-10-18 21:00 ET is never attached; single-source feed, half-hourly sweep grid (99% of stamps) |
| Results-headline mark | regexes of `research/earnings_cal_1222/build_calendar.py` (`REPORT`, `PERIOD`, `NOT_EVENT`) applied to the items in the window | decision-time clean: no full-day volume pick, no 45-day clustering (KH-06 leak finding) |
| Headline kinds | `CLASSES` of `../2026-12-28-KH-midsession-news/code/build_events.py` (EARN, MNA, OFFER, FDA, LEGAL, ANALYST, DEAL, OTHER; first match) | unchanged |
| Class flags | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | December 2026 snapshot, undated; flag only |
| Half-spreads | `../2026-12-30-KH-repeat-movers/skeptic_costs/04_half_spread_table_holdout.csv` (`hs_x`) | 11:21 sample, understates 09:51; description only |

Every number is a **bar study on Live session bars with live-ingested news stamps**. Not Live trades, not a
2-year backtest, not a Session replay. No R appears (no trade form), so no cost line is needed; if any skeptic
adds a trade number it carries LR8 (`mcf.costs`) and the engine label "KH-04 bar-return event study with costs".
No new simulator. The locked block 2024-11-01..2025-02-28 is never read: the builder asserts min(ts) >=
2025-03-01 on every file and opens no `bars2y-2024-*` pack. Sessions after 2026-12-23 are not opened (reserved
forward block of KH-11 / KH-14 / KH-17 / KH-21 / KH-22 / KQ-17 / KM-09 / KM-11 / KM-17): the builder asserts
max(session) <= 2026-12-23.

## 3. Sessions and split (by date only)

Good session = KH-05 / KH-06's definition (SPY >= 385 bars; >= 2,000 symbols with a bar after 15:00; fixed
exclusions 2026-11-27, 2026-12-02, 2026-12-15, 2026-12-24). Live-ingested session = good session whose whole
news window lies after 2026-10-18 21:00 ET. 2026-10-19 is NOT one (its window starts Friday 2026-10-16 16:00) and
is never scored.

| block | dates | good sessions | use |
|---|---|---|---|
| pre-live | 2025-03-03..2026-10-19 | — | warm-up; the baseline weights and the tree baseline come from 2025-04-07..2026-05-21 only |
| **DEV** | 2026-10-20..2026-11-10 | **16** | fits the one headline weight (and every DEV-fitted descriptive form); analysts work here |
| purge | 2026-11-11..2026-11-13 | 3 | never scored |
| **HOLDOUT** | 2026-11-16..2026-12-23 | **24** | scored ONCE from one script after the freeze |
| reserved | from 2026-12-28 | 4 packs exist | not opened |

**Why this split.**
- Date order only; the later block is the test. The DEV side fits ONE number for the primary cell (the headline
  weight), so 16 sessions (about 18,600 name-sessions, about 750 movers, about 4,900 headline rows) are enough;
  the other 24 go to the test, where the session count is the binding limit.
- Purge 3 sessions: nothing fitted spans sessions, but news stories and mover lists run over days (yesterday's
  list repeats at about 11%, KH-04; the repeat flags reach back 5 sessions with most weight on lags 1-3). Three
  sessions cut the strongest carry; the carry t (Newey-West, 3 session lags) is printed beside every day t.
- **Season caveat, stated now:** DEV is the peak of the Q3 results season (late October to 10 November); the
  HOLDOUT is mostly off-season. The headline weight is fitted where results headlines are most common and tested
  where they are rarer. This is a real shift between blocks; it is reported (share of results headlines per
  block) and is the reason C1 (other-than-results headlines) is a gated cell.

**Disclosure: what has already been seen on these sessions.**
- KH-06 printed the raw anatomy row of this exact fact (F3 = any item in [prior close, 09:50)) on 44 sessions
  that contain ALL of this DEV and HOLDOUT: 41.6% of down-movers / 41.0% of up-movers / 30.5% of matched controls
  (matched on opening range, ATR %, liquidity), precision 3.4% vs 2.12%, and "not carried by the 09:30 batch".
- KH-04 printed the nine-fact score's recall@50 level on its holdout, which contains these sessions; KH-02 printed
  the early-news share (30.9% vs 24.9%).
- Therefore the **levels** row and any "movers have headlines more often" sentence are NOT fresh. Fresh, never
  computed on any block: the added recall (A1, A2), the matched precision with gap and early volume in the match
  and its placebos (B1), the results / other split (C1) and every anatomy row of lane C.
- The HOLDOUT is "unread for these cells", not virgin. Because lanes B and C sit next to the row already seen,
  their best verdict is PROMISING (section 8).

**Power (estimates; each analyst prints the measured line before any cell mean).** With 24 sessions and the
Bonferroni bar (t 2.40, section 8), MDE at 80% power = (2.40 + 0.86) x sd / sqrt(24) = **0.67 x sd** of the
per-session paired difference. For a one-feature change of a 50-name list the sd is expected at 2-4 points of
recall@50: **MDE about 1.3-2.7 points.** The size floor (+1.0 point) is below that: a true +1.0 lift will most
likely miss the bar and be read as PROMISING or "no reading". At the uncorrected 5% level (t 1.71) the MDE is
0.52 x sd = 1.0-2.1 points.

## 4. Universe, target, baseline (all fixed now)

**Eligible name E(s)** = KH-04's E(s) / KH-06's E950(s), unchanged (in the pack; >= 20 prior daily bars; prior
close >= $5; atr14 / prior close >= 1%; adv20 >= $75M minute-built; price-break screen; >= 15 bars starting
09:30..09:49 and one starting 09:45..09:49). Funds included as in the stored catalogue. Flags carried, never
filters: `common`, `class_known`, `lev_inv`, `etb`, `hist_gap`.

**Target (direction-free)** = KH-04's CAT75 membership, unchanged: decision points every 5 minutes 09:50..15:30;
decision price = the close of the last bar starting before the decision minute; move = to the best high / low of
bars starting in the next 90 minutes (capped at the 15:54 bar, >= 5 bars), in atr14 units; per name and side the
best decision point; **y = 1 if the name is in the top 25 up or the top 25 down among E(s)** (a name on both
counts once). `y_pct` = the same lists ranked in % of the decision price (stale-ATR check). Every label price
except the decision reference comes from bars starting at or after 09:50.

**Baseline score s9** = the frozen logit of KH-04 `holdout.main.B` on the nine per-session percentile facts
(`atr_pct`, `ladv`, `prng`, `rr5`, `pdv`, `gap` = |09:30 open − prior close| / atr14, `or20` = 09:30..09:49
range / atr14, `rvol20` = 09:30..09:49 volume / its prior-20-session mean, `fo20`); missing -> 0.5, counted.
Nothing about s9 is refitted. recall@K = movers among the K highest-scored eligible names / movers that session
(ties A-Z). **A cell's value = the per-session PAIRED difference in recall, in percentage points** (2 points =
about one more mover in the list).

## 5. The headline facts (8, fixed; window ends 09:50:00 ET exclusive)

Window start W0(s) = the close of the prior TRADING session (16:00 ET; 13:00 after a half-day: for 2026-11-30 the
window starts 2026-11-27 13:00). An item counts for a name if the name is in the item's `symbols` and
`W0 <= created_at < 09:50:00 ET` of session s. Stamps are used as given (no shift).

| # | fact | definition | role |
|---|---|---|---|
| H1 | `hl_any` | >= 1 item in [W0, 09:50) | **primary** (= KH-06's F3 at 09:50) |
| H2 | `hl_strict` | >= 1 item in [W0, 09:30:00) (the 09:30 batch left out) | leak-robust form |
| H3 | `hl_on` | >= 1 item in [W0, 04:00) | time split: overnight |
| H4 | `hl_pm` | >= 1 item in [04:00, 09:30) | time split: pre-market |
| H5 | `hl_open` | >= 1 item in [09:30, 09:50) | time split: first 20 minutes (in practice the 09:30 batch) |
| H6 | `hl_n` | items in [W0, 09:50), capped: 0 / 1 / 2 / 3+ | count |
| H7 | `hl_res` / `hl_other` | `hl_res` = >= 1 item in the window that is a results headline (section 2); `hl_other` = `hl_any` and not `hl_res` | results against other news |
| H8 | `hl_fresh` | `hl_any` and no item of the name in the windows of the prior 5 good sessions (all live-ingested: defined from 2026-10-27) | today's news against a name that is always in the news |

The time flags are not exclusive. No sentiment, polarity or language model; no headline text feature other than
the two fixed regex sets. Nothing else is added later.

## 6. Lane definitions

### Lane A — ADDED RECALL (2 gated + 21 descriptive = 23)

**Augmented score S1.** On the 16 DEV sessions fit a plain logistic regression of y on [s9, `hl_any`] with an
intercept (L2, C = 1.0, KH-04's `fit_lr`, no search): S1 = b x s9 + c x `hl_any`. The baseline arm stays s9; any
recalibration a + b x s9 ranks exactly as s9, so the baseline is not handicapped by the refit. One fitted number
matters: the ratio c / b. It is written and hashed at the freeze.

| # | cell | per-session value | gate |
|---|---|---|---|
| **A1 = P0-WHO** | added recall | recall@50(S1) − recall@50(s9), HOLDOUT | one-sided > 0; floor **+1.0 point** |
| A2 | re-order inside the list (no fitted number) | take the top 100 by s9; headline names (`hl_any`) first, each group in s9 order; keep 50; recall@50 of that list − recall@50(s9) | one-sided > 0; floor +1.0 point |

Descriptive (no gate; none can become a finalist):
- DA1 (1) weak-baseline guard: both arms REFITTED on DEV: nine facts + `hl_any` against nine facts, recall@50.
- DA2 (1) stronger learner: KH-04's one fixed tree setting (300 trees, rate 0.05, 15 leaves, min leaf 200) fitted
  on the nine facts over 2025-04-07..2026-05-21; its score t9 replaces s9 in the A1 form (weight refitted on DEV).
- DA3 (1) interaction: S1 plus `hl_any` x s9 (does the headline matter more for quiet or for busy names).
- DA4 (4) A1 and A2 at recall@25 and recall@100 (A2 from the top 50 / top 200 by s9).
- DA5 (8) the A1 form with `hl_any` replaced by: `hl_strict`, `hl_on`, `hl_pm`, `hl_open`, `hl_n` (0-3),
  `hl_res`, `hl_other`, `hl_fresh` (each weight fitted on DEV; `hl_fresh` on DEV sessions from 2026-10-27).
- DA6 (1) % label: A1 against `y_pct`.
- DA7 (1) common stocks: A1 with recall counted over movers that are `common` (lists unchanged).
- DA8 (1) **shifted-day placebo**: the A1 form with the name's `hl_any` of 5 good sessions EARLIER (defined from
  2026-10-27; weight refitted on DEV).
- DA9 (1) next-session carry: today's S1 top 50 on the NEXT session's movers minus s9's top 50 the same way.
- DA10 (1) levels: recall@50 and precision@50 of s9, S1, random (50 / eligible); names swapped per session.
- DA11 (1) the extreme re-order: all headline names first in s9 order (A2 without the top-100 limit).
DEV values of A1 and of every DEV-fitted row are computed leave-one-session-out (the weight fitted on the other
15 sessions), so a DEV sign is not an in-sample echo. The within-session shuffle of `hl_any` (20 seeds) gives the
noise sd for the MDE line; it is a control, not a configuration.

### Lane B — MATCHED PRECISION (1 gated + 21 descriptive = 22)

**Unit** = a headline name-session (`hl_any` = 1). **Matched control** = same-session eligible names with
`hl_any` = 0 in the same per-session **quintile of `or20` x tercile of `gap` x tercile of `rvol20`** (45 groups);
the 5 nearest by s9 (ties A-Z); fewer than 5 -> all; none -> the unit is dropped and counted (KH-04
`match_controls`, bins changed as stated).

| # | cell | per-session value | gate |
|---|---|---|---|
| **B1 = P0-MATCH** | matched precision | P(y \| headline names) − mean P(y \| their matched controls), HOLDOUT, in points; beside it the ratio of the two rates | one-sided > 0; floor **+1.0 point NET of placebo PB1** and ratio >= 1.20 |

Descriptive:
- PB1 (1) control-against-control: each unit's first control against its other controls (what the matcher alone
  produces). PB2 (1) shifted-day placebo: units = names with `hl_any` 5 good sessions earlier, same matching.
- DB1 (11) B1 inside each matching bin: the 5 `or20` quintiles, the 3 `gap` terciles, the 3 `rvol20` terciles
  (where does a headline matter: quiet openers or busy ones).
- DB2 (1) B1 with a `ladv` tercile added to the match (large names have more news). DB3 (1) unmatched:
  P(y | `hl_any`) − P(y | no headline), with the base rate. DB4 (2) B1 for units inside / outside s9's top 50.
- DB5 (1) B1 with `hl_strict`. DB6 (1) B1 against `y_pct`. DB7 (1) B1 on `common` names only.
- DB8 (1) the row KH-06 already saw, two-sided: share of movers with `hl_any` − share of their KH-06-matched
  controls (reproduction check: DEV + HOLDOUT + 2026-10-19 must land near KH-06's +11 points; not fresh).

### Lane C — ANATOMY AND USABILITY (1 gated + 23 descriptive = 24)

| # | cell | per-session value | gate |
|---|---|---|---|
| **C1 = P0-KIND** | more than an earnings tag | the B1 form with units = `hl_other` names (no results headline in the window), HOLDOUT | one-sided > 0; floor **+0.5 point NET of PB1** |

Descriptive (all in the B1 form unless stated):
- DC1 (3) by time: `hl_on`, `hl_pm`, `hl_open`. DC2 (3) by count: exactly 1, exactly 2, 3+ items.
- DC3 (1) `hl_res`. DC4 (2) `hl_fresh` and its complement (`hl_any`, not fresh).
- DC5 (8) by kind of the name's first item in the window: EARN, MNA, OFFER, FDA, LEGAL, ANALYST, DEAL, OTHER
  (a kind with fewer than 200 HOLDOUT units is printed as "thin", no t).
- U1 (1) width: headline names a session (count and share of E(s)), by block; share with `hl_res`.
- U2 (1) overlap with the earnings mark: share of flagged movers that carry `hl_res`; movers found by `hl_other`
  only. **KH-29 fence:** no precision of earnings names at list lengths 5-15; no short list is built.
- U3 (1) where the flagged movers sit: inside s9's top 50, ranks 51-100, beyond 100 (movers the price facts miss).
- U4 (1) the swap table of A1: names S1 brings into the top 50 against names it pushes out: count a session and
  hit rate of each group.
- U5 (1) cost profile of swapped-in against swapped-out names: price, `atr_pct`, `hs_x` half-spread (11:21 table).
- U6 (1) spread gate: share of swapped-in and swapped-out names that pass the live spread gate (spread <= 30 bp
  and <= 25% of a quarter-ATR stop) at 09:51. No per-name quote sample is stored in git: the costs skeptic may
  pull one (section 10); otherwise this row is reported **"not done"**.

**Total: 23 + 22 + 24 = 69 configurations** (4 gated: A1, A2, B1, C1; 65 descriptive, of which 3 placebos).
Anything added later is labelled "exploratory, post-hoc", counted, and cannot be a finalist. Nothing is
re-windowed or re-thresholded.

## 7. Statistics (every row of every lane)

n (name-sessions or units), sessions, mean of per-session values, **w/o best day, w/o top 2 days, best-day share,
day-clustered t** (`mcf/analytics/robust.py day_t`, t of the per-session mean) and beside it **carry t**
(Newey-West, 3 session lags). No per-row t anywhere. Levels beside every difference. The best day is named.
Block (DEV / HOLDOUT) on every row; the two are never pooled in a gated number.

## 8. Pass bars and verdicts

**t bars (day t AND carry t must clear the bar wherever one is applied).**
- **HOLDOUT gated bar: 2.40** = Student t, 23 degrees of freedom, one-sided 5% Bonferroni over the 4 gated cells
  (1.25% each). All 4 are ALWAYS scored; there is no finalist selection.
- **Lead bar: 1.71** = one-sided 5%, uncorrected, 23 degrees of freedom (can give PROMISING only).
- Any descriptive holdout row: a surprise needs |t| >= 3.2 and is a lead for a new pre-registration, never a
  result. DEV rows are never "marked" (16 sessions; DEV bar for the record: sqrt(2 ln 70) = 2.92).

**Lane A — only A1 can produce the WHO verdict.**
- W1. HOLDOUT A1 >= +1.0 point with day t and carry t >= 2.40.
- W2. HOLDOUT A1 > 0 without the best day and without the top 2 days; best-day share < 50%.
- W3. DEV: the fitted headline weight c > 0, and A1 (leave-one-session-out) > 0.
- W4. Not a weak baseline: DA1 > 0 and DA2 > 0 on the HOLDOUT.
- W5. Today's news, not a newsy name: the shifted-day placebo DA8 gains less than half of A1 on the HOLDOUT.
- W6. Not the 09:30 batch: the `hl_strict` row of DA5 is > 0 and at least half of A1 on the HOLDOUT.

| WHO verdict | rule |
|---|---|
| **PASS** | W1-W6 all hold. Output = a backlog PROPOSAL only (the headline flag as a who-moves feature for Move Hunt / Kestrel-M, who only), worded "PASS on 24 sessions", with a forward re-score on sessions from 2026-12-28 as the required next step |
| **PROMISING** | W2 and W3 hold, HOLDOUT A1 >= +1.0 point, and EITHER t in [1.71, 2.40) OR W1 holds and one of W4-W6 fails (worded by what failed: "weak baseline", "newsy names", "09:30 batch"). A named forward re-score is required |
| **FAIL** | anything else. If A1 > 0 with t >= 2.40 but under +1.0 point: "FAIL — real but too small for a 50-name list". If |A1| < 1.0 with t under 1.71: "FAIL — no lift over the price facts (effects above the printed MDE are ruled out)" |

A2 is reported with the W1-W2 wording as a second reading ("re-order form holds / does not hold"); it cannot
change the WHO verdict.

**Lane B — only B1. Best verdict PROMISING (section 3).**
- Y1. HOLDOUT (B1 − PB1) >= +1.0 point, ratio >= 1.20, day t and carry t of B1 >= 2.40. Y2. > 0 without the best
  day and the top 2 days; best-day share < 50%. Y3. DEV B1 > 0. Y4. PB2 (shifted day) under half of B1.
  Y5. DB5 (`hl_strict`) > 0.
- **PROMISING** = Y1-Y5. **FAIL** = anything else; if Y1-Y3 hold and Y4 fails: "FAIL — a newsy-name trait, not
  today's catalyst".

**Lane C — only C1. Best verdict PROMISING.**
- Z1. HOLDOUT (C1 − PB1) >= +0.5 point with day t and carry t of C1 >= 2.40. Z2. > 0 without the best day and the
  top 2 days; best-day share < 50%. Z3. DEV C1 > 0.
- **PROMISING** = Z1-Z3. **FAIL** = anything else; if lane B is PROMISING and C1 fails: "FAIL — the headline tag
  is the earnings tag" (then KH-29 is the open question, not a wider news tag).
- U1-U6 and DC1-DC5 are reported in full whatever the verdict, failures first.

**Run verdict** = the three lane verdicts side by side, lane A first; the headline is lane A. Lanes are never
averaged. Use of any result as a filter or gate on existing setups, a watchlist switch or a sizing tilt is
rule-26 ask-first and is not proposed.

**INFRA (no verdict for the lane concerned; checked on COUNTS before any score).**
- All lanes: fewer than **35** live-ingested good sessions in total, fewer than 14 DEV or fewer than 20 HOLDOUT;
  any of the 43 sessions without a full Live session pack; median E(s) under 800; any scored session with fewer
  than 40 target names; a baseline file whose sha256 does not start `96fc00cb3c4a2aae`; E(s) row counts that
  differ from KH-06's BUILD on the same sessions by more than 0.5%; any feature that changes when bars starting
  at or after 09:50, or later sessions, are removed.
- News: the pull cannot run outside market hours, returns an error month, or yields `hl_any` name-sessions on
  2026-10-20..2026-12-23 outside +/- 3% of KH-06's count on the same sessions (13,570 on 44 sessions including
  2026-10-19; the builder prints its own count for both spans); any attached item stamped at or after 09:50:00 or
  before 2026-10-18 21:00 ET; fewer than 100 headline names on more than 3 sessions. Back-filled sessions are
  never a substitute.
- Lane B / C: more than 20% of units without a matched control; C1 with fewer than 1,500 HOLDOUT units.
- `hl_fresh`, DA8, PB2: fewer than 10 DEV sessions from 2026-10-27 (then those rows are INFRA and W5 / Y4 count
  as not met: best verdict PROMISING).

## 9. Builder, analysts, freeze

**Builder** (`code/build_kh10.py`, importing `build_kh06.py` / `build_kh05.py` / `build_kh04.py` and KH-02's
`build_news.py`; `code/check_build10.py`; scratch `/home/user/kh10-scratch`, under 4 GB, raw packs deleted after
each reduce). Prints COUNTS only. Files:

| file (scratch unless stated) | content | who may open it before the freeze |
|---|---|---|
| `universe10_dev.parquet` | one row per E(s) name-session, 16 DEV sessions: ids, flags, nine facts (raw + percentile), s9, t9, matching bins, H1-H8, kind of first item, item count, first / last stamp, shifted-day flag, y, y_pct, up / down membership, next-session y | analysts A, B, C |
| `movers10_dev.parquet` | the 25 + 25 lists per DEV session | analysts |
| `news10_dev.parquet` | raw items stamped before 2026-11-10 16:00 ET (id, created_at, updated_at, symbols, headline, url, source) | analysts |
| `universe10_purge.parquet` | the 3 purge sessions | nobody (kept for the shifted-day flag only) |
| `locked/universe10_holdout.parquet`, `locked/movers10_holdout.parquet`, `locked/news10_holdout.parquet` | the 24 HOLDOUT sessions | **only `code/holdout.py`, after the freeze** |
| `prelive_fit.parquet` | nine facts + y for 2025-04-07..2026-05-21 | builder only (fits t9; reproduces s9's published weights as a check) |
| repo `build/sessions.csv`, `build/build_counts.json`, `build/check_build.json`, `BUILD.md` | counts, checks, hashes | all |

Checks: INFRA counts; the 09:49 / 09:50 seam test (packs cut on >= 10 sessions: every feature identical) and the
later-sessions test; every attached news stamp inside [W0, 09:50) and after the back-fill cut; label prices only
from bars starting at or after 09:50; locked-block and max-session assertions; s9 equal to KH-04's frozen weights
applied to the percentile facts (row-for-row against KH-06's universe where sessions overlap, by count and by a
hashed sample); Alpaca requests counted, pull time window stated, keys in no file or log.

**Analysts open only `*_dev` files before the freeze.** A = lane A (`ANALYST_A.md`); B = lane B and the matcher
(`ANALYST_B.md`); C = lane C on DEV + an independent rebuild of the DEV A1 (within 0.3 point) (`ANALYST_C.md`).
Each prints its MDE line first (shuffle sd and real sd, 16 DEV and 24 HOLDOUT sessions, both t bars). Failures
first.

**Freeze** (`code/freeze_holdout.py`): writes and hashes every DEV-fitted weight (`frozen/coefs.json`: S1, DA1,
DA2, DA3, the 8 DA5 forms, DA8) and the sha256 of `code/holdout.py`; writes FROZEN.md; commit + push; THEN one
holdout run -> `HOLDOUT.md` + `holdout/*.csv`. No crash-fix re-run changes a number: a crash before any cell is
printed may be fixed and disclosed; after the first cell is printed the run is final. Then three skeptics and
`NOTES.md`.

## 10. Leak checklist for the skeptics

**Leak skeptic.**
1. Stamp truth: is a `created_at` of 09:30:xx visible before 09:50? (KH-02 measured 19-73 s on 9 pre-market
   items.) Re-read A1 / B1 with `hl_strict`; count rows whose only item is in the 09:30 batch.
2. Back-fill: any attached item with `created_at` before 2026-10-18 21:00 ET, or an id inside the back-fill block
   122,197,089..122,438,048; confirm 2026-10-19 is in no scored file.
3. `updated_at` against `created_at`: an item edited after 09:50 whose symbols or headline changed.
4. The pull was made on 2027-01-01: items deleted or re-tagged since the session (the feed as it is now against
   the feed as it was). Compare item ids with KH-06's `news_all` hashes / counts for the overlapping months if the
   file can be rebuilt; state the residual risk.
5. The 09:49 / 09:50 seam for the nine facts; label prices before 09:50; the half-day window start on 2026-11-30.
6. The results regex and the kind classes read only the headline text of items inside the window (no later item,
   no full-day volume, no 45-day clustering).
7. HOLDOUT files opened before the freeze (file access times, script hashes); the weight c fitted on DEV only.
8. Locked block; sessions after 2026-12-23; `classes.csv` as a look-ahead survivor filter (flag only).
9. Symbol mapping: multi-symbol items, ticker changes, a fund tagged with its holdings' news.

**Statistics skeptic.**
1. Rebuild A1, B1, C1 from the builder files. 2. Weak baseline: DA1, DA2, and s9 refitted on 2-year history bars
to 2026-10-16. 3. One-day and one-week carry (results weeks; 2026-11-19..11-25; index-clone days). 4. The 4-test
bar against every row printed; t with 23 degrees of freedom; day t against carry t. 5. Matching fairness: gap,
`or20`, `rvol20`, s9, `ladv`, price of units against controls after matching; unmatched share; PB1 size.
6. Season shift: share of `hl_res` by block; would the DEV-fitted weight differ on the HOLDOUT (description
only, no refit into a result). 7. Is the tag a size / coverage proxy (`ladv`, `common`, analyst-note names)?
8. Does recall@50 move because of 1-2 swapped names a session (U4), and is that inside the shuffle noise?

**Costs / usability skeptic.**
1. U5 / U6: are the names the headline brings into the list the wide-spread ones (KH-05 / KH-06: hits sit in
names that fail the live gate)? A paced GET-only quote sample at 09:51 on swapped-in and swapped-out names is
allowed to this skeptic only: outside market hours, at most 60 requests a minute, at most 800 requests, counted
and disclosed; if it cannot run, U6 stays "not done". 2. Movers gained in units of the name's own spread.
3. Short-sale restriction and borrow flags of the swapped-in down-movers (flags only). 4. No trade form is built;
if one number of R is quoted for scale it carries LR8 and the engine label.

## 11. Deviations from the dispatcher's brief, stated before any score

1. **43 sessions, not 48-50.** 2026-10-19 is dropped (part of its window is back-filled); 2026-12-28..12-31 are
   not opened (reserved forward block; KH-17 / KH-21 gate on the baseline's recall there).
2. **The baseline is not refitted for the primary cells**; the refit and the tree are descriptive guards (W4).
3. **Lanes B and C cannot PASS** (their neighbour row was already seen on these sessions).
4. **The t bar uses Student t with 23 degrees of freedom** (2.40), not the normal 2.24, because of the session
   count.
5. **Lane C's spread-gate row depends on a skeptic's quote sample**; no stored sample exists in git.

## 12. What this study will NOT do

No direction, no trade form, no setup card unless lane A passes (and then a proposal only). No mid-session news
(KH-02 / KH-11 / KH-12), no first-seen logger (KH-13), no earnings short list (KH-29), no repeat flags (KH-04 /
KH-17), no learner search (KH-21), no pre-market volume (needs bars this study does not pull), no sentiment
model. No filter, gate, switch or sizing use. No read of the locked block or of sessions after 2026-12-23. No
second look at the holdout. No change to any setup, config, ledger, backlog, inbox, registry or account by this
stage.

## Amendment 1 (2026-12-31, before any score; 0 of 69 configurations scored; HOLDOUT unopened)

Written after the data build (`BUILD.md`, commit `ad01d4f9`) and before any analyst, freeze or holdout script
exists. **What was known when this was written: build COUNTS only** (sessions, rows, names per list, headline
name-sessions, file hashes, seam checks). No recall, precision, mover rate, lift or any other outcome by any
feature has been computed or read by anyone in this run, on DEV or on the HOLDOUT. The amendment corrects two
drafting errors in this file; it does not respond to a result, and it is not a data gap.

**(a) INFRA floor on target names (section 8, "All lanes").**
- Old wording: "any scored session with fewer than 40 target names".
- New wording: **"either list (up 25 / down 25) incomplete in a scored session"**, i.e. fewer than 25 names on
  the up list or fewer than 25 on the down list.
- Reason: counts only. The target is two lists of 25; a name can be on both and then counts once in `y`
  (section 4), so the number of DISTINCT names runs from 25 to 50 with both lists full. The old number measured
  the overlap of the two lists, not the completeness of the data. The case that showed it: DEV 2026-10-30 has
  25 up + 25 down with 11 names on both = 39 distinct names. Both lists are complete on all 43 sessions.
- 2026-10-30 stays in DEV. No session is added or dropped.

**(b) The gated target (section 4, "Target").**
- Section 4 named the target two ways: "KH-04's CAT75 membership, unchanged" and "decision points every 5
  minutes 09:50..15:30". KH-04's catalogue has decision points 09:50..15:00; 15:30 is KH-06's form.
- Ruling: **the gated target is KH-04's label `y` (decision points to 15:00)**, the label the frozen s9
  baseline was fitted on. All 4 gated cells (A1, A2, B1, C1) and all 65 descriptive configurations are scored
  on `y`. `y_pct` stays KH-04's % label (DA6, DB6).
- **`y1530`** (KH-06's lists, decision points to 15:30) is a **descriptive side check only**: the freeze may
  print the gated cells once more on `y1530` beside the `y` values, labelled "side check, y1530". It adds no
  gated cell, is not one of the 69 configurations, cannot change a verdict and cannot become a finalist. The two
  labels differ on 9 of 50,658 name-sessions (2 DEV, 2 purge, 5 HOLDOUT): a count of rows, no outcome.

**(c) Nothing else changes.** Same split (DEV 16 / purge 3 / HOLDOUT 24, same dates), same 69 configurations
(4 gated, 65 descriptive), same bars, same news pull rules, same facts H1-H8, same matcher, same statistics,
same t bars, floors and verdict rules, same leak checklist. Every other INFRA floor of section 8 stands as
written.

**Configurations scored so far = 0 of 69.** The scratch build is rebuilt from the committed
`code/build_kh10.py` after this amendment is pushed; `code/check_build10.py` changes only in the amended floor
check.
