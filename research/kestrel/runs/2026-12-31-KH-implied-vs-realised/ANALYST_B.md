Educational only — not financial advice

# KH-09 ANALYST B — WHO: does the 09:50 option-implied move help pick the day's movers? (DEV only)

Written 2026-12-31 about 17:15-17:35 ET by the lane-B analyst. **DEV files only** (`universe09_dev`, `outcomes09_dev`);
no `*_holdout` or un-suffixed file was opened; the holdout script was NOT run on the holdout.
**Source of every number: a bar study** (2-year history bars + Alpaca option bars, OPRA 1-minute trade bars; DEV-score
2025-09-09..2026-05-21, 175 sessions; rankers fitted on DEV-fit 2025-04-07..2025-08-29, 100 sessions). Not Live trades,
not a 2-year backtest, not Shadow, not Session replay. This lane counts movers caught (recall / precision): there
is no trade and so no cost line here. Prior carried: **options as an MCF overlay: 0 of 206 cells**
(`research/options_1206/REPORT.md`). Nothing here is a setup, gate, filter or sizing rule. Alpaca requests by this
analyst: 0. MarcoFlow: 0. Locked block 2024-11-01..2025-02-28 not read (asserted in code).

## 1. Failures and limits first

1. **The lane has no verdict whatever the holdout shows: INFRA floor failed** (builder count: 81 HOLDOUT sessions
   with at least 5 catalogue movers inside the optionable universe, floor 100). Everything below is description.
2. **The verdict cell fails on DEV anyway.** The optionable universe is a median 114 names (under 200), so by the
   rule fixed in PREREG the 50-name list is "too large" and B2 (a proportional list, median **5 names**) carries
   the verdict. **B2 = +1.65 recall points, day-clustered t +2.00, carry t +1.73**: under the +2.0 floor and under
   the DEV bar 2.72. W1 needs DEV t >= 2.72, so WHO would read FAIL even with a measurable holdout.
3. **On the whole universe the option fact adds nothing visible: +0.26 points of recall@50 (t +1.52)** — about 0.12
   extra movers a session out of 45 (DB4). Only 14.4% of the day's catalogue movers have a valid 09:50 straddle at
   all, so a fact that exists for 6.6 movers a session cannot move a 50-name list over 1,141 names much.
4. **Most of the 50-name lift was already known yesterday.** Yesterday's implied move gives +2.66 of the +3.95
   points at 50 names (68%, above the two-thirds line in PREREG: "a pre-open watchlist fact"). At the 5-name list
   the stale version is negative (−1.58, t −1.49).
5. B1's +3.95 points is real against noise (t +3.57; 20 noise placebos range −0.56..+0.30) but the list is 44% of
   the universe: a random 50 already catches 43% and each ranker about 80%. It is a statement about the bottom
   half of the optionable names, not about picking movers.
6. Thin fit: the optionable rankers were fitted on 11,099 rows with 859 movers (DEV-fit). `im_rel` is missing on
   17.8% of optionable rows and the stale facts on 35-39% (set to the neutral 0.5, as registered).
7. The catalogue has a mean 45.4 movers a session inside the eligible universe, not 50 (KH-04's catalogue; the rest
   fall outside E950).
8. Two choices PREREG did not spell out, fixed before scoring: when leveraged / inverse (DB9) or earnings (DB10)
   names are removed, the same weights are used, rows are dropped before ranking, option-fact percentiles are not
   recomputed, K(s) and the >= 5 movers rule are recomputed. K(s) rounds half up.

## 2. Capture: how many of the day's movers are optionable, and how many are flagged in advance

DEV-score, 175 sessions, 7,946 catalogue movers (45.4 a session). "Flagged" = inside the frozen 50-name 09:50 list
(KH-04 ranker B over all eligible names). Three buckets (my split; description, counted as post-hoc):

| bucket | movers a session | share of movers | flagged by the 50-name list, a session | % of the bucket flagged |
|---|---|---|---|---|
| 1. no weekly options | 24.5 | 54.1% | 6.82 | 27.8% |
| 2. weekly options, no valid 09:50 straddle | 14.3 | 31.5% | 2.86 | 20.0% |
| 3. valid 09:50 straddle (optionable universe) | 6.6 | 14.4% | 2.79 | 42.6% |
| all | 45.4 | 100% | 12.5 | 27.5% |

- 45.9% of the day's movers have weekly options; **14.4% have a usable 09:50 straddle price**.
- Precision of the frozen list: 24.9% of its 50 names are movers; 27.8% of its optionable names; 20.3% of its
  weekly-but-no-straddle names; 26.4% of its names without weekly options.
- Inside the optionable universe (6.6 movers a session over all 175 sessions): the nine-fact list of 5 catches
  1.92 a session, with the implied move 2.05; at 50 names 5.11 and 5.35.

## 3. Registered cells (DEV-score; weights from DEV-fit)

**MDE line (printed first, from the noise placebo DB7, 131 sessions):** 50-name list 0.55 points (session sd 2.51);
proportional list 0.90 points (session sd 4.14). DEV t bar 2.72 (day-clustered; carry t must clear it too).
Sessions: 175 scored, **131 with >= 5 movers in the optionable universe** (44 left out), 1,024 mover name-sessions.
"new / base" = mean recall % of the two rankers. Difference in points of the session's optionable movers.

| cell | n movers | sessions | new | base | mean diff | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|
| **B1** recall@50, nine facts + implied move − nine facts ("list too large") | 1,024 | 131 | 82.41 | 78.46 | **+3.95** | +3.46 | +3.18 | 13% | +3.57 | +3.92 |
| **B2** proportional list (median 5 names) = verdict cell | 1,024 | 131 | 31.44 | 29.78 | **+1.65** | +1.51 | +1.37 | 9% | +2.00 | +1.73 |
| DB1a `im_atr` alone − nine facts, @50 | 1,024 | 131 | 79.87 | 78.46 | +1.41 | +0.95 | +0.57 | 33% | +0.89 | +0.95 |
| DB1a `im_atr` alone − nine facts, @K | 1,024 | 131 | 21.10 | 29.78 | −8.69 | −9.14 | −9.43 | n/a | −5.17 | −4.46 |
| DB1b `im_rel` alone − nine facts, @50 | 1,024 | 131 | 53.57 | 78.46 | −24.89 | −25.47 | −25.98 | n/a | −10.66 | −8.69 |
| DB1b `im_rel` alone − nine facts, @K | 1,024 | 131 | 12.49 | 29.78 | −17.30 | −17.74 | −18.13 | n/a | −9.33 | −7.40 |
| DB3 stale (yesterday's implied move) − nine facts, @50 | 1,024 | 131 | 81.13 | 78.46 | +2.66 | +2.38 | +2.14 | 11% | +3.33 | +3.75 |
| DB3 stale, @K | 1,024 | 131 | 28.20 | 29.78 | −1.58 | −1.75 | −1.92 | n/a | −1.49 | −1.36 |
| DB4 whole universe, recall@50 of all movers: + implied move − (nine facts + has-straddle mark) | 7,946 | 175 | 28.25 | 28.00 | +0.26 | +0.22 | +0.18 | 15% | +1.52 | +1.39 |
| DB6 inside the frozen list ∩ optionable: P(mover) for `im_atr` >= 0.582 − below | 1,637 | 157 | 39.73 | 15.80 | +26.90 | +26.44 | +25.96 | 2% | +9.69 | +9.70 |
| DB9 B1 without leveraged / inverse funds (901 rows out) | 994 | 129 | 84.08 | 79.52 | +4.55 | +4.12 | +3.84 | 10% | +4.18 | +3.97 |
| DB9 B2 without leveraged / inverse funds | 994 | 129 | 31.92 | 29.93 | +1.99 | +1.85 | +1.71 | 8% | +2.59 | +2.56 |

DB7 noise placebo (nine facts + the session's `im_atr` values shuffled among its names, 20 seeds): mean of seed
means −0.11 at 50 (range −0.56..+0.30, largest |t| in `results/analyst_B_dev.json`), −0.09 at K (range −0.72..+0.48).
B2's +1.65 is above every noise seed but under its own bars. DB8 (bar tier) and DB10 (earnings) are holdout only.

**DB5 levels** (131 sessions, 1,024 movers; precision = movers / names listed):

| ranker | recall@50 | precision@50 | recall@K (5) | precision@K |
|---|---|---|---|---|
| nine facts (refitted on optionable rows) | 78.46% | 12.20% | 29.78% | 41.02% |
| nine facts + implied move | 82.41% | 12.79% | 31.44% | 43.78% |
| `im_atr` ranked alone | 79.87% | 12.40% | 21.10% | 29.99% |
| `im_rel` ranked alone | 53.57% | 8.43% | 12.49% | 17.82% |
| nine facts + yesterday's implied move | 81.13% | 12.61% | 28.20% | 38.56% |
| random list (expected) | 43.17% | 6.66% | 4.74% | 6.66% |

Coefficients (percentile-rank units, DEV-fit): nine facts alone: `or20` +2.56, `rvol20` +1.88, `ladv` −1.05, `gap`
+0.69, `pdv` +0.68. With the implied move: **`im_atr` +2.41** (the largest weight), `or20` +2.00, `rvol20` +1.62,
`ladv` −0.57, `gap` +0.42, `im_rel` −0.51. Whole universe: `im_atr` +2.32 and the has-straddle mark falls from +0.34
to −0.01. Noise coefficient over 20 seeds: mean +0.04, sd 0.14. Refit on all 280 DEV sessions (holdout weights):
`im_atr` +2.51, `im_rel` −0.60.

## 4. Post-hoc (exploratory, counted, cannot be a finalist)

| cell | n | sessions | new | base | mean | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|
| recall@10, + implied move − nine facts | 1,024 | 131 | 45.51 | 43.02 | +2.49 | +2.29 | +2.11 | 9% | +2.57 | +2.27 |
| recall@25 | 1,024 | 131 | 64.65 | 63.39 | +1.26 | +0.88 | +0.63 | 30% | +1.40 | +1.36 |
| nine facts + `im_atr` only, @K | 1,024 | 131 | 30.46 | 29.78 | +0.68 | +0.49 | +0.34 | 28% | +0.78 | +0.61 |
| nine facts + `im_rel` only, @K | 1,024 | 131 | 29.88 | 29.78 | +0.10 | −0.06 | −0.21 | 159% | +0.15 | +0.13 |
| ranking quality (AUC x 100), + implied move − nine facts | 1,024 | 131 | 80.80 | 78.25 | +2.54 | +2.41 | +2.28 | 6% | +6.38 | +6.49 |
| AUC x 100 of `im_atr` alone, minus 50 | 1,024 | 131 | 77.84 | 50 | +27.84 | +27.67 | +27.51 | 1% | +29.64 | +25.09 |
| AUC x 100 of `im_rel` alone, minus 50 | 1,024 | 131 | 62.68 | 50 | +12.68 | +12.50 | +12.32 | 2% | +13.09 | +10.69 |
| B2 on every session with >= 1 optionable mover | 1,148 | 173 | 32.38 | 31.32 | +1.06 | +0.48 | +0.19 | 55% | +0.81 | +1.00 |
| level: optionable movers inside the frozen all-universe 50-name list, % | 1,024 | 131 | | | 42.65 | 42.21 | 41.76 | 2% | | |
| DB4 side row: has-straddle mark alone, whole universe @50 | 7,946 | 175 | 28.00 | 27.90 | +0.10 | +0.05 | +0.01 | 51% | +0.57 | +0.54 |
| the 3-bucket capture table (section 2) | 7,946 | 175 | | | | | | | | |

## 5. Configurations counted

- **Registered, lane B: 12.** Scored on DEV: 10 (B1, B2, DB1 x 2, DB3, DB4, DB5, DB6, DB7, DB9). Holdout only: 2
  (DB8, DB10). DB1, DB3, DB7 and DB9 are shown at both list sizes: 5 extra readings of registered configurations.
- **Post-hoc: 11** (section 4), labelled, none can be a finalist.
- Gated cells clearing the DEV bar 2.72 on both t: **B1 only, and it is the "list too large" cell**. The verdict
  cell B2 does not. With the 11 post-hoc rows the bar for the run would be about 2.84 (sqrt(2 ln 57)); B1 still
  clears it, B2 still does not.

## 6. What DEV says about the mechanism (M3)

- **The implied move in ATR units is a strong who-moves fact by itself among optionable names**: ranked alone it
  orders movers as well as all nine bar facts together (AUC 77.8 against 78.3; post-hoc) and it takes the largest
  weight when added. Inside the frozen list, names priced above 0.58 ATR to the close are movers 39.7% of the
  time against 15.8% below (DB6, t +9.7, flat across days). Caveat: the catalogue ranks moves in ATR units and
  `im_atr` is in ATR units, and the split is not controlled for list rank; it is description.
- **It mostly repeats what the bars say at the top.** The names the options price highest are the ones with the
  big opening range and volume, so the top 5 hardly changes (+1.65 points = about 0.13 extra movers a session);
  the gain sits lower in the ranking (+2.5 AUC points, t +6.4, post-hoc).
- **Mostly a yesterday fact.** 68% of the 50-name lift comes from yesterday's implied move; `im_rel` (today
  against the name's own usual) carries almost nothing (+0.10 at K; negative weight). That reads as "which names
  the option market treats as movers this week" (events, news weeks), not as a 09:50 reading of today.
- **Coverage is the binding limit for Move Hunt**: 54% of movers have no weekly options and another 31.5% have
  them but no usable 09:50 print.
- Leveraged / inverse funds are not the source: without them the numbers are slightly higher (B2 +1.99, t +2.59).

## 7. What could salvage the idea (optimistic, but none is tested here)

1. **Use yesterday's close-of-day implied move as a pre-open watchlist fact.** It needs no 09:45-09:49 print, so
   it could cover bucket 2 (31.5% of movers, where the frozen list is weakest: 20% flagged) as well as bucket 3:
   up to 46% of movers instead of 14%. A new pre-registration (daily option closes or an end-of-day chain
   snapshot; one pull a day instead of thousands of minute-bar requests).
2. **Use it as a second opinion inside the list, not as a ranker**: the DB6 split (39.7% against 15.8%) is large
   and stable; a pre-registered test would control for list rank and for the ATR unit and ask whether Move Hunt
   capture per flagged name rises. Measurement only; not a gate on existing setups (guardrail, rule 26).
3. **Longer-dated or quote-based implied volatility** (30-day at-the-money from quotes) would widen coverage to
   monthly-only names; PREREG excluded it because scaling a 30-day straddle to 6 hours is mostly model, but for
   a ranking fact (not a size-of-move fact) the scaling matters less.
4. More sessions: the >= 5 movers rule leaves 131 DEV / 81 HOLDOUT sessions; a lower floor (>= 3) or a pooled
   statistic was not registered and would need a new pre-registration.

## 8. Freeze and files

- `code/holdout_B.py` (sha256 `ac804db913f7`): the frozen scorer; fits nothing; reads `results/frozen_B.json`.
- `results/frozen_B.json` (sha256 `6737e7decef4`; weights sha256 `17a8408ddafb`): rules, the DB6 median 0.5819,
  20 noise seeds, weights `dev_fit` (100 sessions) and `all280` (all 280 DEV sessions, 32,036 optionable rows,
  2,038 movers: the holdout weights PREREG asks for).
- `code/analyst_b.py`: the DEV run (fits, DEV-score cells through the same `score_block`, post-hoc, freeze file).
- `results/analyst_B_dev.json`, `results/analyst_B_dev.log`, `results/analyst_B_dev_per_session.csv`.
- End-to-end test on DEV files (`--dev-test`): `results/holdout_B_devtest/` reproduces every registered row, the
  levels, the placebo and the per-session file exactly (largest difference 0). The holdout-only branches (bar
  tier, earnings) were exercised on DEV rows (one tier, no calendar: they return the B1 / B2 numbers).

Holdout command (ONE run, holdout agent only, after the freeze commit):
```
/home/user/kh09-scratch/venv/bin/python research/kestrel/runs/2026-12-31-KH-implied-vs-realised/code/holdout_B.py --data /home/user/kh09-scratch --frozen research/kestrel/runs/2026-12-31-KH-implied-vs-realised/results/frozen_B.json --out research/kestrel/runs/2026-12-31-KH-implied-vs-realised/holdout
```
It prints B1, B2, DB1, DB3, DB4, DB5, DB6, DB7, DB8 (by bar tier), DB9, DB10, the capture table and the INFRA
count, and writes `holdout_B.json`, `holdout_B_rows.csv`, `holdout_B_per_session.csv`.
