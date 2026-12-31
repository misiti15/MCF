Educational only — not financial advice

# KQ-08 Mutual-information triage at 60 minutes — PRE-REGISTRATION

Run 2026-12-31-10 KQ, lane Q, area KQ-08. Written 2026-12-31, committed and pushed BEFORE anything is scored.
REPORT ONLY: nothing here changes a setup, exit, size, filter, config, rule or account; a top-ranked feature is a
registered follow-up row, never a setup, gate or filter (rule 26). Bar study (no trade simulator, ENG1-A).
Dedup and data inventory: `DISPATCH.md`. Outside methods: `SOURCES.md`. 0 outcomes read so far; the only numbers
computed are a synthetic simulation (`code/prereg_sim.py`, no MCF data), quoted in section 9.

**In plain words.** (1) We put about 55 things a trader could know at the decision time on ONE population and ask
of each: does it tell us how far the stock moves in the next hour (size), and which way (direction)? (2) The
yardstick is mutual information: it sees any shape (U-shapes, "only at 14:30"), where a rank correlation sees only
"more of X = more of Y". (3) Honest prior: direction is nil (four prior any-shape screens, DISPATCH 1b). So the
main product is the TOOL answer: does a ranking of features made on earlier dates still hold on later dates, and
does the MI ranking do that better, or find things the plain rank-correlation ranking misses? "MI adds nothing,
keep the cheap screen" and "no feature holds more than X nats of direction (we could see Y)" are both useful.

## 1. Questions, mechanism, prior

- **Q2 (primary, the tool).** Does a feature ranking by MI on earlier dates predict which features carry
  information on later dates, better or cheaper than a ranking by per-session |Spearman|? Anchored on the SIZE
  target, where real signal exists.
- **Q1 (secondary, bounded).** Does any feature, alone, by clock or by size state, carry DIRECTION information at
  60 minutes that beats a whole-session null, repeats out of sample, and is big enough to pay costs?
- **Mechanism that could let MI find what linear screens did not:** (a) non-monotone effects ("stretched either
  way reverts, the middle drifts": two halves cancel in a rank correlation); (b) clock interactions (continuation
  early, reversal late: cancels when pooled); (c) size-state interactions (a reading means something only in names
  expected to move). **Falsified if** no feature's direction score beats the null on the holdout, or MI-only
  finds do not repeat (T3). Prior: (a)-(c) were already covered by bands x clock windows (primitives, swarm_1207)
  with 0 passes; chance of a T1 pass is low, stated now.
- **Not asked:** "is size predictable" (KQ-01 says yes: positive control only); next-bar per-indicator verdicts
  (Indicator Explorer); multi-feature models (lane M); KQ-04's three quantities as rank tests (no KQ-04 output is
  read or used). Live lots (DISPATCH population P2) are NOT run here: selection inside each setup's trigger band
  and power >= 0.07 rank correlation only (KM-01); registered as a follow-up row instead.

## 2. Data, source labels, splits

Public bar packs (GitHub release assets via `gh api`, no Alpaca call): **2-year history bars** `bars2y-2025-03`
.. `bars2y-2026-10` (to 2026-10-05; survivor-biased tier) and **Live session bars** `bars-2026-10..12` (from
2026-10-06). Every holdout number is shown whole and per tier; never mixed without saying so.

| block | dates | full sessions | use |
|---|---|---|---|
| warm-up | 2025-03-03..04-21 | 35 | trailing features only |
| DEV-FIT | 2025-04-22..2025-12-31 | 173 | fit screens, bin maps |
| purge | 2026-01-02..01-08 | 5 | never fitted or scored |
| DEV-VAL | 2026-01-09..2026-06-30 | 118 | score DEV-FIT fits |
| purge | 2026-07-01..07-08 | 5 | never fitted or scored |
| **HOLDOUT** | 2026-07-09..2026-12-23 | **115** (62 2-year tier + 53 Live tier) | scored ONCE, one script |
| forward | 2026-12-28.. | not touched | frozen re-score row (>= 60 sessions) |

- **Five DEV blocks for the stability question:** the 291 scored DEV sessions in calendar order, D1-D4 = 58 each,
  D5 = 59; a block scored with the previous block's fit skips its first 5 sessions (purge). Exact dates are
  written to `sessions.csv` by the Builder before any outcome column exists.
- Session counts are the dispatcher's; the Builder's calendar K (KQ-01 rule: SPY >= 385 one-minute bars, first
  m = 0, last m >= 388, >= 2,000 symbols with a bar at m >= 330) is final. Excluded: half-days 2025-07-03, 11-28,
  12-24, 2026-11-27, 12-24 and short packs 2026-12-02, 12-15. `LAST_DAY = 2026-12-23` asserted on every load.
- **Never read:** the locked block 2024-11-01..2025-02-28; no pack before 2025-03-03; `1day` packs before
  2025-05-20 are not opened (donor `1day-2025-05-20`, rows >= 2025-03-03, as KQ-01). `bars2y-2024-09/10` not used.
- **Holdout is re-used, disclosed:** KQ-01 read the unsigned 60-min range there; KQ-04 (unscored today) will read
  the signed 60-min move for 3 quantities; primitives / setups2 mined bracket R to 2026-10-05; swarm_1207 scored
  60-min direction to 12-03. It is first-look for THIS statistic only. The Live tier (after every primitives
  date) is the cleanest part and is low power alone; a result in one tier only is not a pass.

## 3. Population, grid, outcomes

- **Decision times (5):** 09:50, 10:30, 11:30, 13:00, 14:30 ET (m_t = 20, 60, 120, 210, 300 minutes from 09:30);
  the decision is taken when the 5-minute bar ending at m_t − 1 has closed. Nothing before 09:50. The 09:50 and
  10:30 windows overlap 20 minutes (scored by session, so power cost only). A **cell** = one session x one time.
- **Universe (all known at the decision):** KQ-04 eligibility E1-E7 unchanged: full session; >= 21 daily bars;
  prior close and decision close >= $2.00; median 20-day dollar volume >= $5M; ATR14 / prior close >= 1%; first
  bar by 09:34 and >= half the minutes present; >= 15 valid of the previous 20 sessions; price-basis guard
  (|ln(open / prior close)| <= ln 1.5 today and over 14 sessions). About 2,350 names a cell, about 3.5M rows.
  Cells with < 200 eligible rows are dropped and listed.
- **Entry print:** `p1` = OPEN of the first actual 1-minute bar with m_t <= m <= m_t + 4 (never the decision
  bar's close; none -> no outcome). **Exit print:** `pe` = last actual close with m <= m_t + 59.
- **Signed move:** `r = ln(pe / p1)`; `r_adj = r − beta x r_SPY` (SPY over the same minutes; beta per symbol from
  PRIOR sessions only: slope of 5-minute returns on SPY over the previous 20 sessions, shrunk halfway to its prior
  = nominal leverage for known leveraged / inverse funds, else 1.0, bounded −4..+4: the `mcf/analytics/madj.py`
  convention); `y = r_adj − median(r_adj over the cell)`, in 1R units (1R = 0.25 x ATR14 / p1), capped at +-20.
- **DIR target (primary for direction):** `side = sign(y)` (ties dropped; 50 / 50 inside every cell by build).
- **SIZE target (positive control and tool anchor):** third of `|y|` inside the cell (3 equal-count classes).
- Chain rule shown for every feature: I(X; y) = I(X; size) + I(X; side | size). MI with the signed move is never
  reported as direction evidence.
- **Size state (conditioning, known at 09:50):** third of `or20` (09:30-09:49 high − low over ATR14) in the cell.
- **Controls, built with the panel.** NEGATIVE: `neg_shuf` (`fromOpen` shuffled inside its cell, seed 1) and
  `neg_noise` (standard normal, seed 2) must sit inside the null. FUTURE: `fut30` = ln(close at m_t + 29 / p1),
  built from the outcome window, must rank 1st of all on DIR and SIZE. PLANTED (DEV only, 9): noise features tied
  to the real `side` by construction, three shapes (monotone shift; U-shape = wider spread on up rows; monotone at
  14:30 only) x three sizes (0.0002, 0.0005, 0.002 nats on DIR, checked by a row-level table). `fut30` and the
  planted columns live in the outcome files only.

## 4. Features (49 single + 6 pairs = 55 candidates; + 12 controls)

All use 5-minute bars complete by m_t − 1 and daily bars dated before the session. Formulas = the code-branch
functions, imported read-only (`mcf/research/heat.py heat_frame`, `mcf/research/setup_lab.py extra_features`,
`research/primitives/primitives/scan.py derive`), called per symbol on continuous bars with the prior 60
five-minute bars carried in (the live frame). Parity check: rebuilt deciles on 2026-06-30..08-25 against
`metric_map.json` (feature quantiles, no outcomes).

**A. METRIC_MAP (29 continuous + 3 flags = 32).** `fromOpen` (% from 09:30 open), `vwapDistPct`, `gap` (signed %),
`volumeRatio` (bar volume / 20-bar mean), `volumeSurge` (5-bar / prior 15-bar mean volume), `rsi` (14), `rsi5`,
`rsiSlope` (rsi − rsi 3 bars ago), `momentum` (0.6 x 4-bar + 0.4 x 9-bar % change), `sma20_dist_pct`,
`sma50_dist_pct`, `sma20_slope_pct`, `macdPct`, `emaDiff` (EMA9 vs EMA21 %), `buyPressure` (19-bar signed-volume
share), `flow3`, `flow9prev`, `flowFlip` (flow3 − flow9prev), `dist_pdh_atr`, `dist_pdl_atr`, `dist_hod_atr`,
`dist_lod_atr`, `dayRangePos`, `dist_round_atr`, `upper_wick`, `lower_wick`, `pricePosition` (place in 20-bar
range), `atrPct` (14-bar true range %), `heat`; flags `vwapReclaim` (−1 / 0 / 1), `bear_div`, `bull_div`.

**B. The nine 09:50 facts (KH-04, unsigned; 9).** `atr_pct` (ATR14 / prior close), `ladv` (ln 20-day dollar
volume), `prng` (prior session true range / ATR14), `rr5` (mean true range of prior 5 sessions / ATR14), `pdv`
(prior session dollar volume / adv20), `gap_abs` (|open − prior close| / ATR14), `or20`, `rvol20` (09:30-09:49
volume / its 20-session mean), `fo20` (|09:49 close − open| / ATR14). Fixed for the session at every time.

**C. Range / state facts at the decision (KQ-01 / KQ-04 columns; 8).** `wr_mean20` (the name's mean 60-min range
at this same time over the prior 20 sessions / p0), `rv_today` (sum of squared 5-min returns so far), `rv_d`
(same, whole prior session), `rng_sofar` (day high − low so far / ATR14), `rvol_sofar` (volume so far / its
20-session mean to the same minute), `ret15` (last 15-minute return / ATR14, signed), `zero1_so` (share of
minutes so far with high = low), `lprice` (ln p0).

**Pairs, scored as 2-D tables (5 x 5 quintiles; 6).** `fromOpen` x `vwapDistPct`; `gap` x `fromOpen`; `rsi5` x
`volumeRatio`; `dayRangePos` x `rvol_sofar`; `fromOpen` x `rng_sofar`; `momentum` x `flow3`.

The clock and the size state are conditioning variables, not candidates. Missing values: own bin if >= 1% of a
feature's rows, else those rows are dropped for that feature (counts in BUILD). Tie share per feature in BUILD.
Nothing may be added after this commit without a "post hoc" label.

## 5. Screens (fitted the same way on every block) and the null

A **screen score** is one number per (feature, target, form) from one block. Forms: **F0** all rows; **F1** by
clock (5 tables, summed); **F2** by size state (3 tables, summed).

| id | screen | settings | forms |
|---|---|---|---|
| **MI-XS** (primary) | binned MI, Miller-Madow corrected, nats | feature = decile INSIDE its cell (cross-section rank: the copula form, no fitted cut, matches the cell-demeaned target); 10 x 2 (DIR), 10 x 3 (SIZE); flags by level | F0, F1, F2 + chain-rule term I(X; side | realised size third), descriptive |
| MI-ABS | same, absolute levels | decile cuts per clock fitted on the fitting block (keeps "RSI above 80" as a level) | F0 |
| KSG5, KSG10 | Kraskov kNN (k = 5, 10), Chebyshev, normal scores; Ross form for DIR | cross-check ONLY: 200 rows a cell drawn by seed; features with > 5% ties skipped; subsample-drift check by session (Holmes-Nemenman) | F0; blocks DEV-FIT, ALL-DEV, HOLDOUT |
| **SPEAR** (the baseline) | per-cell Spearman of feature vs y (DIR) or |y| (SIZE): |mean| over sessions | MCF's information-coefficient screen | F0, F1, F2 |
| SPEARFOLD | SPEAR on |feature − cell median| | the cheap fix for U-shapes: MI must beat this too | F0 |
| PEARS | per-cell Pearson, 1 / 99% winsorised | | F0 |
| TREE | gain importance, one LightGBM per block and target (200 trees, depth 4, rate 0.05, all 49 singles) | "small-tree" any-shape baseline | F0 |

Distance correlation is not run (quadratic cost; TREE stands in). CPU-seconds per feature per 1M rows are logged
for every screen (the "cheaper" half of Q2).

**Out-of-sample usefulness (one value per session, so every robustness column exists).** With a bin map learned on
the fitting block, g(bin) = log-odds of up (DIR) or expected size class (SIZE):
- **H (shape score, primary):** per later session, mean over rows of g(bin) x side (SIZE: g x centred class).
  Day t of H = `U_H`. Sees any shape; positive only if the SAME shape repeats.
- **G (information gain, nats):** per-session mean log-loss improvement over the base rate. Reported beside H as
  the size of the effect. Simulation (section 9): G's day t is half of H's for the same effect, so H is the test.
- **U_S:** day t of the per-session Spearman signed by the fitting block (the baseline's own yardstick).
Every H / G / U_S row carries: mean, w/o best session, w/o top 2, best-session share, day-clustered t, pooled
session-clustered t, n rows, n sessions, window.

**Estimation choice: pooled tables, session-level inference.** A 10 x 2 table per cell (2,350 rows) is too noisy
to estimate MI per session, so tables are pooled over a block; all inference is by session: day t of H, and
- **N-PERM (the bar):** every session's outcome panel is moved to another session >= 20 sessions away, matched by
  symbol and time (unmatched rows dropped, share logged). Keeps the cross-section of each hour, each name's slow
  traits and the feature panel intact; breaks only "today's feature, today's move". 200 draws on DEV, 500 on the
  holdout; the family maximum of each draw gives the family-wise 95% line.
- N-SHIFT (cross-check): all circular shifts of the session order by >= 20 (251 on DEV, 75 on the holdout).
- N-CELL (diagnostic only, 30 draws): rows shuffled inside each cell. Keeps the session mix (KNOWLEDGE section 7),
  so it is never a bar.

## 6. Pre-declared tests and pass bars

**Gate 0, INFRA (DEV only, before any holdout file is opened).** Builder checks (parity, look-ahead perturbation,
<= 5% eligible rows lost) and, on DEV-FIT -> DEV-VAL with MI-XS: (i) `fut30` ranks 1st on both targets; (ii) both
negative controls inside the N-PERM 95% band, |U_H| < 2; (iii) planted 0.002-nat features in the top 5 on DIR in
all three shapes and planted 0.0005 with U_H >= 2.5; the 14:30-only plant must be found in form F1; (iv) SIZE
positive control: at least 4 of `or20`, `rvol_sofar`, `rv_today`, `atrPct`, `volumeRatio` in the top 15 of 55 with
U_H >= 4.33. Any failure = INFRA: fix the pipeline (disclosed) or stop; the holdout stays closed.

**T1, direction (HOLDOUT; family = 55 candidates x 3 forms on DIR = 165 rows).** A row passes when:
- (a) `U_H` (map frozen on ALL-DEV) >= **3.94** = max(sqrt(2 ln 2,321 holdout rows), Bonferroni 3.43 for 165) AND
  above the N-PERM family-wise 95% line, AND H > 0 without its top 2 sessions, best-session share < 50%, same
  sign in both tiers. Benjamini-Hochberg at 10% over the 165 rows is printed beside it.
- (b) **Simplest frozen trade form** is positive: side per bin = sign of the ALL-DEV g; trade only the 20% of
  bins (cells of the form) with the largest |g|; enter at `p1`, exit at `pe`, no stop, 1R = 0.25 x ATR14;
  short rows under the short-sale restriction proxy (10% under the prior close, that day or the day before)
  dropped; borrow not modelled (said so). Per-session mean R after **LR8-strict** (2 x (1 cent + 1 bp) + 1.4 bp)
  > 0 with day t >= 2.5 and > 0 without the best 2 sessions; shown beside it: LR8 (`mcf.costs` live model, market
  exit), "at the quote" (21 bp round trip at 09:50, 12 bp at the other times), raw and market-adjusted R, long
  and short apart, and a blind trade of the untraded bins.
- T1 result = number of rows passing (a), and (a)+(b). Expected: 0.

**T2, the tool (HOLDOUT, SIZE target, form F0; DIR printed beside it with no bar).** Screen scores from ALL-DEV;
usefulness on the holdout; yardstick U* = max(U_H, U_S) per feature so neither screen owns it.
- (i) MI-XS works: Spearman rank correlation across the 55 candidates between score and U_H >= **0.60**, and
  >= **6 of 10** of its top 10 among the holdout's top 10 by U_H (chance about 1.8).
- (ii) MI-XS beats the baseline: its rank correlation with U* minus SPEAR's (49 singles) >= **+0.10**, and > 0
  in >= 95% of 1,000 holdout-session bootstrap draws. The same difference is printed against SPEARFOLD and TREE.
- Stability on DEV (descriptive, 4 steps D1->D2 .. D4->D5 and DEV-FIT -> DEV-VAL): self rank correlation of each
  screen's ranking between consecutive blocks, and score vs next-block U*; mean and range over steps.
- Cost: CPU-seconds per screen. If (i) holds and (ii) fails, the cheaper screen wins by rule.

**T3, non-monotone finds (flag on ALL-DEV, repeat on HOLDOUT; both targets, forms F0 and F1).** MI-only find =
MI-XS score above ALL 200 N-PERM draws while SPEAR and SPEARFOLD both have |day t| < 1.5. It **repeats** when its
holdout U_H >= 2.5 and H > 0 without the top 2 sessions. T3 passes with >= **3** repeating finds AND >= 50% of all
MI-only finds repeating. The bin-by-bin shape of every find is printed (only the shape says if it is tradable).

**Verdict (fixed now).**
| verdict | condition |
|---|---|
| INFRA | Gate 0 fails and cannot be fixed without touching outcomes; or > 5% of sessions unbuildable |
| PASS-DIRECTION | >= 1 row passes T1 (a) and (b) |
| PASS-TOOL | T2 (i) AND (T2 (ii) OR T3) |
| PROMISING | T1 (a) passes at the Bonferroni 3.43 line but not (b) or not 3.94 (real but untradable / soft); or T2 (i) with a positive (ii) difference whose bootstrap share is 80-95%; or exactly 2 repeating T3 finds |
| FAIL | none of the above. Written as: "no feature above X nats of direction (design could see Y)" and "keep the per-session rank-correlation screen: MI adds nothing" (or "no screen is stable" if T2 (i) fails for both) |
A PASS of either kind adds registry rows only (a frozen forward re-score on sessions from 2026-12-28 once >= 60
exist is added whatever the verdict). Near-misses are reported with their w/o-top-10-sessions value.

## 7. Configurations (every statistic row; null draws are not configurations)

| group | per block | blocks / steps | DEV | HOLDOUT |
|---|---|---|---|---|
| MI-XS (55 x 2 targets x 3 forms + 55 chain-rule) | 385 | 7 DEV (D1-D5, DEV-FIT, ALL-DEV) + 1 | 2,695 | 385 |
| MI-ABS (55 x 2) | 110 | 7 + 1 | 770 | 110 |
| SPEAR (49 x 2 x 3) | 294 | 7 + 1 | 2,058 | 294 |
| SPEARFOLD (46 x 2), PEARS (49 x 2), TREE (49 x 2) | 288 | 7 + 1 | 2,016 | 288 |
| KSG5, KSG10 (<= 46 x 2 x 2) | 184 | 2 + 1 | 368 | 184 |
| usefulness U_H (330) + U_S (294) | 624 | 5 DEV steps + 1 | 3,120 | 624 |
| per-tier rows of the T1 family (165 x 2) | 330 | holdout | 0 | 330 |
| T2 summaries (8 screens x 2 targets x 3 statistics) | 48 | 5 + 1 | 240 | 48 |
| T3 flags (55 x 2 x 2) | 220 | ALL-DEV | 220 | 0 (repeats = U_H rows) |
| controls (12 x 2 x 8 on DEV; 3 x 2 x 8 on holdout) | | | 192 | 48 |
| trade forms (cap 10) | | | 10 | 10 |
| **total 14,010** | | | **11,689** | **2,321** |

Bars: any DEV statement t >= **4.33** (sqrt(2 ln 11,689)); holdout **3.94** (sqrt(2 ln 2,321); Bonferroni for the
165-row T1 family is 3.43, used only for PROMISING). The analysts may run fewer rows, never more without a "post
hoc" label; the final count is restated in NOTES.

## 8. Roles and order

| step | who | may read | output |
|---|---|---|---|
| 1 Builder | no scoring | bars; writes outcomes without summarising them | `panel_dev.parquet` (features + DEV outcomes), `panel_hold_x.parquet` (features only), `panel_hold_y.parquet` (outcomes, `fut30`; opened only at step 5, loader needs `KQ08_HOLDOUT=1`), `sessions.csv`, BUILD.md (parity, look-ahead, ties, row counts, 60-min move sd in R per clock) |
| 2 Analyst A | DEV only | KSG pipeline + subsample-drift + agreement with binned MI | ANALYST_A.md |
| 2 Analyst B | DEV only | binned + conditional MI, H / G, N-PERM / N-SHIFT, Gate 0, written from scratch (no shared code with A or C) | ANALYST_B.md |
| 2 Analyst C | DEV only | SPEAR / SPEARFOLD / PEARS / TREE, DEV stability steps, what MI adds, timing | ANALYST_C.md |
| 3 Skeptics, before the holdout | DEV only | leak (`p1` print, future bars, plant / control placement, beta and trailing windows), statistics (null calibration: share of N-PERM draws with day t >= 2, clustering, counts), costs (three cost levels, restriction, price basis) | SKEPTIC_*.md |
| 4 Freeze | — | resolves A / B / C disagreements (B's numbers win for MI, C's for baselines), fixes the ALL-DEV bin maps, flags, trade bins and the final minimum detectable effect from DEV | FREEZE.json + FREEZE.md, committed before step 5 |
| 5 Holdout | ONE script, run once | everything in section 6, both tiers | HOLDOUT.md |
| 6 Skeptics again, then NOTES | | their numbers win where they disagree | NOTES.md, REGISTRY / KNOWLEDGE lines |

## 9. What the design can see (synthetic simulation, `code/prereg_sim.py`; no MCF data)

- Binned 10 x 2 MI under independence, 1M rows: Miller-Madow mean −0.0000001, sd 0.0000021 nats (theory
  0.0000021): the row-level floor is 100x below the effects sought. Rows are not independent, so this is NOT the
  bar; the session null is.
- KSG under independence: sd 0.0058 (k = 5) / 0.0038 (k = 10) nats at 10,000 rows, 0.0023 / 0.0025 at 50,000;
  about 0.0005 at 1M by square-root scaling. Above the 0.0002-0.0004 nats of every direction glimpse MCF has
  had: KSG stays a cross-check (the dispatcher's "0.01 at 10,000" was about 2x too high).
- Session-clustered worlds (291 DEV + 115 holdout sessions; the feature's per-session slope wobbles with sd tau):
  at an average rank correlation of 0.03 and tau 0.05 the median day t is 6.0 for H, 2.9 for G, 6.0 for
  |Spearman| (monotone) and 5.9 / 2.9 / 0.7 for a U-shape. H keeps full power on any shape; G loses half;
  Spearman is blind to the U. With no effect, 0 of 400 worlds reached t 3.3 on any of the three.
- **Minimum detectable effect (80% power at the 3.94 bar, 115 sessions):** rank-correlation equivalent about
  **0.025** if tau = 0.05 and **0.05** if tau = 0.10, i.e. about **0.0002 / 0.0008 nats** of direction on all
  rows. Tau is unknown until DEV: the Freeze step restates it from DEV sessions (`detectable_edge`,
  `mcf/analytics/madj.py`), without the holdout.
- **In money (approximate; the Builder measures the move sd per clock):** a rank correlation rho puts about
  1.75 x rho x sd in the top tenth. With a 60-min move sd near 0.8R at 09:50 and 0.36R at 13:00, rho 0.025 =
  0.035R / 0.016R per trade (about 3 / 1.4 bp) against 0.09R LR8-strict and 0.21R / 0.12R at the quote. The
  design sees effects 3-6x smaller than the cheapest cost; break-even needs rho of about 0.06 (09:50,
  LR8-strict) to 0.19 (13:00, at the quote). So a T1 (a) pass without (b) is the likely shape of any find.
- T2: with 55 features a rank correlation has a standard error of about 0.14; 0.60 is far from chance, and the
  +0.10 difference rests on the session bootstrap, not on this figure.

## 10. Deviations from the dispatch and known limits

- About 55 candidates, not about 80: family B of the dispatch (the rest of the 86-item arena library) is left
  out to keep the count inside the 30-60 target; registered as a follow-up if the tool passes.
- Divisor: 1R = 0.25 x ATR14 (the side target needs no divisor; the size target is ranked inside its cell), not
  the fitted expected range: no fitted quantity sits inside a label.
- Market adjustment = beta x SPY, then the cell median (the dispatch had the median only).
- P2 (Live lots) not run. KSG on three blocks only. Distance correlation not run.
- Limits: re-used holdout; survivor-biased 2-year tier; the packs are a trailing 1%-ATR screen (quiet names
  absent); borrow and spread gates not modelled; XS deciles drop market-wide level information by design (MI-ABS
  is the check); correlated features (the four RSI / range-position copies) are shown with their mutual rank
  correlations, and "top 10" overlap is also given after collapsing copies above 0.9.
