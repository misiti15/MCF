Educational only — not financial advice

# KH-04 Repeat movers — ANALYST A (WHO), DEV only

Written 2026-12-30 by independent analyst A. **Source of every number here: a bar study on 2-year history bars,
DEV 2025-04-07..2026-05-21 (280 sessions; rankers fitted on the first 100, scored on the last 175).** Not Live
trades, not a 2-year backtest. Only `universe_dev.parquet` and `controls_dev.parquet` were opened; the full and
holdout files were not. No other analyst's files were read. WHO cells carry no trade, so there is no cost line
(costs belong to the WHICH WAY trade forms of analyst B). Alpaca requests: 0.

Code: `code/analyst_a_who.py` (sha256 `4d223f95f15a…`). Tables: `analyst_a/` (`who_cells.csv` = every row below,
`who_results.json`, `recall_by_session.csv`, `rate_by_session.csv`, `ranker_coefs_dev_fit.csv`,
`da4_quintiles.csv`, `da10_side_table.csv`; the CSVs start with a `#` disclaimer line, read with `comment="#"`).

**Configurations scored by this analyst: 29 registered (6 gated A1-A6 + 22 descriptive DA1-DA11, DA14 + capture
C2) + 7 post-hoc looks = 36.** The MDE placebo (21 fits with a noise feature) is not a configuration.

## In plain words

1. **Repeats are real.** A name on the list in the last 5 sessions is on it again today 6.5% of the time against
   4.3% for any eligible name (1.5 times, day t 13.7). Yesterday's movers repeat 10.9% of the time (2.5 times).
2. **The lift survives equal-volatility matching, smaller.** Inside equal groups of 5-session range, opening
   20-minute range and ATR%, repeats still make the list 6.4% vs 5.1% (1.27 times, day t 7.2).
3. **But it adds nothing to the 09:50 ranker.** A 50-name list from the nine known facts finds 27.90% of the
   day's movers; adding catalogue history gives 27.87% (−0.03 points, day t −0.13). The opening 20-minute range
   alone finds 26.7%.
4. **No side memory.** A name whose last list move was up is today an up mover 4.13% and a down mover 4.13% of
   the time.
5. DEV reading: **"FAIL — absorbed: repeats are real, the 09:50 facts already carry them"**, unless the holdout
   says otherwise. The repeat rates themselves are the measurement worth keeping.

## 1. Failures and weak points first

- **P0-WHO (A1) fails its DEV bar: −0.03 points, day t −0.13** (bar t >= 2.61). It is negative without the best
  day and without the top 2 days. Second half of DEV-score is −0.17 points (post-hoc PH4).
- **A2, A3 and A4 also fail**: +0.23 (t 0.88), +0.08 (t 0.34), +0.29 points (t 1.21). None reaches +1.0 point,
  the registered size floor (A2: +1.5). A2's best day is 73% of its total.
- **The test was not short of power.** Registered placebo (ranker B plus one noise feature): sd of the daily
  recall@50 difference 0.29 points on the first seed, 0.68 as the median of 20 seeds, so MDE = 0.05-0.13 points.
  The real A1 difference has a larger daily sd (3.0 points), which gives a stricter MDE of 0.57 points. Both are
  below the +1.0 point size floor: a gain of the registered size would have been seen.
- **At a shorter list the history hurts**: recall@25 −0.37 points (t −1.57; post-hoc PH5).
- **A6 only just meets the size floor**: rate ratio 1.27 against the required 1.25.
- **The lift fades fast.** Names whose most recent appearance was 3, 4 or 5 sessions ago sit at +0.63, +0.41 and
  −0.07 points over base (t 1.98, 1.42, −0.29). Nearly all of the effect is lag 1 and lag 2.
- **Best-day share is not meaningful for paired recall differences near zero** (sum of days close to 0); it is
  shown as computed and marked n/m where the total is not positive.
- **Data caveats** (BUILD section 7): 2-year tier is survivor-biased; fund class and borrow flag are a December
  2026 snapshot (15% of rows unknown), so DA9 misses some leveraged funds; `hist_gap` rows (1.3%) were kept, and
  the three primaries are shown without them as post-hoc looks (no change).
- **Readings of PREREG I had to make** (none changes a threshold):
  - DA4 = the A5 difference (repeat rate minus the rate of all names) inside each quintile, weighted by repeats.
  - DA5 "matched names" = the builder's 90-minute control pairs (5 nearest no-history names).
  - DA6 percentiles were re-ranked inside the $95M universe.
  - DA9 removes flagged fund rows, refits both rankers, and counts the remaining catalogue names as the movers.
  - The MDE noise feature is an independent uniform draw per row (the same as a within-session shuffled percentile).
  - "Every primary without the shock sessions": the 5 shock sessions lie in DEV-fit, none in DEV-score, so A1 has
    no without-shock version on DEV; A5 / A6 without them are DA8.

## 2. Gated cells (DEV bar: day t >= 2.61, > 0 without the top 2 days, best-day share < 50%)

Values are per-session figures in percentage points, averaged over sessions. n = eligible name-sessions scored
(rankers; 7,946 movers on the 175 sessions) or repeat name-sessions (A5, A6).

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t | DEV bar |
|---|---|---|---|---|---|---|---|---|
| **A1 = P0-WHO** B+R vs B, recall@50 | 197,597 | 175 | **−0.03** | −0.09 | −0.14 | n/m | **−0.13** | no |
| A2 B+R vs B, recall@100 | 197,597 | 175 | +0.23 | +0.06 | +0.02 | 73% | 0.88 | no |
| A3 B+H+R vs B+H, recall@50 | 197,597 | 175 | +0.08 | −0.01 | −0.07 | 118% | 0.34 | no |
| A4 B+R vs B, recall@50, % label | 197,597 | 175 | +0.29 | +0.21 | +0.17 | 27% | 1.21 | no |
| **A5** raw repeat rate minus base | 51,414 | 280 | **+2.16** | +2.13 | +2.09 | 1.9% | **13.68** | **yes** |
| **A6** matched repeat rate | 49,371 | 280 | **+1.36** | +1.32 | +1.27 | 3.5% | **7.24** | **yes** |

Levels behind them:
- Recall@50: B 27.90%, B+R 27.87%, B+H 28.04%, B+H+R 28.12%; a random 50 names 4.48%.
- Recall@100: B 38.83%, B+R 39.06%.
- % label recall@50: B 54.95%, B+R 55.24%.
- A5: repeats 6.50% vs all eligible 4.34%, ratio 1.50 (size floor 1.25: met).
- A6: repeats 6.44% vs matched no-history names 5.09%, ratio 1.27 (met, narrowly); 4.0% of repeats sit outside
  a matchable cell.

**Cells that clear the DEV bar: A5 and A6. A1, A2, A3, A4 do not.**

## 3. Repeat rate by lag, count and side (descriptive, all 280 DEV sessions)

Base rate P(in today's list | eligible) = 4.34%. "avg" = rate minus base, in points.

| row | n | sessions | rate | avg vs base | w/o best day | w/o top 2 | best-day share | day t | ratio |
|---|---|---|---|---|---|---|---|---|---|
| DA1 member at lag 1 | 12,232 | 280 | 10.89% | +6.55 | +6.40 | +6.26 | 2.7% | 14.41 | 2.51 |
| DA1 member at lag 2 | 12,042 | 280 | 7.72% | +3.38 | +3.23 | +3.15 | 4.9% | 9.26 | 1.78 |
| DA1 member at lag 3 | 11,915 | 280 | 6.35% | +2.01 | +1.93 | +1.85 | 4.4% | 6.16 | 1.46 |
| DA1 member at lag 4 | 11,849 | 280 | 6.08% | +1.74 | +1.62 | +1.52 | 7.7% | 4.99 | 1.40 |
| DA1 member at lag 5 | 11,847 | 280 | 5.36% | +1.02 | +0.95 | +0.89 | 7.4% | 3.72 | 1.24 |
| DA1 most recent = lag 2 | 10,738 | 280 | 6.31% | +1.97 | +1.89 | +1.82 | 4.4% | 6.43 | 1.46 |
| DA1 most recent = lag 3 | 9,983 | 280 | 4.96% | +0.63 | +0.51 | +0.43 | 18.6% | 1.98 | 1.15 |
| DA1 most recent = lag 4 | 9,450 | 280 | 4.75% | +0.41 | +0.32 | +0.25 | 22.1% | 1.42 | 1.10 |
| DA1 most recent = lag 5 | 9,011 | 280 | 4.26% | −0.07 | −0.15 | −0.23 | n/m | −0.29 | 0.98 |
| DA2 count 0 | 244,949 | 280 | 3.88% | −0.46 | −0.46 | −0.46 | n/m | −13.58 | 0.90 |
| DA2 count 1 | 44,286 | 280 | 5.78% | +1.44 | +1.42 | +1.40 | 1.9% | 10.65 | 1.33 |
| DA2 count 2 | 6,001 | 280 | 9.01% | +4.67 | +4.50 | +4.39 | 4.0% | 9.38 | 2.08 |
| DA2 count 3+ | 1,127 | 253 | 17.0% | +12.69 | +12.36 | +12.02 | 3.0% | 7.47 | 3.9 |

("Member at lag k" includes names that also appeared more recently; "most recent = lag k" does not. Lag 1 is the
same in both.)

**Recall and list size (DA3).**
- The repeat list is 185 names a session (median; 17.6% of the eligible names) and holds **26.3%** of the day's
  movers: +8.7 points over its share of the universe (w/o best day +8.5, w/o top 2 +8.4, best-day share 1.9%,
  day t 13.7; 280 sessions).
- Yesterday's list alone is 44 names (4.2%) and holds **10.6%** of the day's movers: +6.4 points (w/o best day
  +6.2, w/o top 2 +6.1, best-day share 2.8%, day t 14.2).
- For scale: 50 names picked at 09:50 by the opening 20-minute range alone hold 26.7%.

**Side (DA10).** No side memory at all.

| group | n | P(up mover today) | P(down mover today) | same minus opposite | w/o best day | w/o top 2 | day t |
|---|---|---|---|---|---|---|---|
| last list move up | 24,907 | 4.13% | 4.13% | +0.01 | −0.04 | −0.07 | 0.04 |
| last list move down | 26,507 | 3.22% | 3.20% | −0.01 | −0.04 | −0.07 | −0.08 |
| no history | 244,949 | 2.13% | 2.14% | | | | |

(280 sessions each; best-day share n/m, totals near zero.) Names whose last move was up repeat more often
(8.3% either side) than names whose last move was down (6.4%), but in neither case toward a side.

## 4. Does it survive what we already know? (descriptive)

**Inside quintiles of each baseline fact (DA4; 51,414 repeats, 280 sessions; raw A5 = +2.16).**

| inside quintiles of | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|
| ATR % | +1.99 | +1.95 | +1.92 | 2.1% | 13.37 |
| dollar volume | +2.15 | +2.12 | +2.08 | 1.9% | 13.72 |
| yesterday's range | +1.57 | +1.54 | +1.51 | 2.3% | 11.13 |
| yesterday's dollar volume | +1.11 | +1.08 | +1.05 | 3.3% | 7.38 |
| opening gap | +2.08 | +2.04 | +2.02 | 2.0% | 13.87 |
| opening 20-minute range | +1.58 | +1.54 | +1.51 | 2.7% | 10.17 |
| opening 20-minute volume | +1.51 | +1.47 | +1.44 | 2.7% | 10.03 |
| opening 20-minute move | +1.91 | +1.88 | +1.84 | 2.2% | 12.30 |

No single fact removes the lift; yesterday's dollar volume takes the most (half). The lift is largest in the top
quintile of every fact (e.g. top gap quintile: repeats 12.9% vs 8.6%), per-quintile rows in `da4_quintiles.csv`.

**Why the ranker still gains nothing (DA11, DA14, C2; 175 DEV-score sessions, 197,597 name-sessions).**

| row | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|
| DA14 count alone, recall@50 minus random (8.28% vs 4.48%) | +3.80 | +3.57 | +3.43 | 6.6% | 7.55 |
| DA14 long-run rate H alone (6.94%) | +2.46 | +2.39 | +2.31 | 3.5% | 6.65 |
| DA14 5-session range alone (7.32%) | +2.84 | +2.61 | +2.43 | 8.8% | 5.71 |
| DA14 opening 20-minute range alone (26.69%) | +22.21 | +21.95 | +21.72 | 1.8% | 20.63 |
| DA14 opening 20-minute range alone minus ranker B | −1.21 | −1.30 | −1.38 | n/m | −2.31 |
| DA11 B+H vs B, recall@50 | +0.14 | +0.09 | +0.05 | 34% | 0.62 |
| DA11 B+H vs B, recall@100 | +0.13 | +0.07 | +0.02 | 44% | 0.55 |
| DA11 B+H+R vs B, recall@50 | +0.22 | +0.11 | +0.04 | 51% | 0.72 |
| C2 precision@50, B+R minus B (24.93% vs 24.95%) | −0.02 | −0.08 | −0.13 | n/m | −0.11 |
| C2 precision@50, B+R minus base rate (4.07%) | +20.86 | +20.68 | +20.50 | 1.4% | 25.40 |

- The history flag is worth about the same as the 5-session range on its own (8.3% vs 7.3% recall@50) and a
  third of what the opening 20 minutes give.
- Coefficients (fit on 100 sessions, inputs 0-1): opening range 2.27, opening volume 1.50, gap 0.80, yesterday's
  volume 0.56; the five lag flags 0.13-0.31 each plus 0.24 on the count; H 0.64. When the flags enter, the
  5-session range coefficient goes from +0.19 to −0.08: the flags and the stale-ATR control carry the same
  information. Full table: `analyst_a/ranker_coefs_dev_fit.csv`.
- A 50-name list holds 12.47 movers a session with B and 12.46 with B+R (of 45.4).

**Other registered cuts.**

| row | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|
| DA5 today's best 90-minute move, repeats minus matched, ATR (0.599 vs 0.579) | 51,385 | 280 | +0.020 | +0.019 | +0.019 | 3.8% | 8.77 |
| DA5 the same in % of price (2.46% vs 2.25%) | 51,385 | 280 | +0.20 | +0.20 | +0.20 | 2.4% | 13.74 |
| DA6 A1 on the $95M catalogue (27.95% -> 28.14%) | 174,848 | 175 | +0.19 | +0.10 | +0.04 | 46% | 0.78 |
| DA6 A5 on the $95M catalogue (ratio 1.5) | 51,118 | 280 | +2.26 | +2.22 | +2.19 | 1.9% | 14.01 |
| DA7 A5, prior membership on the 09:35 clock | 51,506 | 280 | +1.95 | +1.92 | +1.89 | 1.9% | 12.43 |
| DA8 A5 without 2025-04-07..04-11 | 50,491 | 275 | +2.08 | +2.05 | +2.01 | 2.1% | 13.51 |
| DA8 A6 without 2025-04-07..04-11 | 48,517 | 275 | +1.29 | +1.25 | +1.21 | 3.6% | 7.01 |
| DA9 A1 without leveraged / inverse funds (28.83% -> 28.96%) | 190,331 | 175 | +0.13 | +0.07 | +0.02 | 46% | 0.53 |
| DA9 A5 without leveraged / inverse funds | 49,151 | 280 | +2.07 | +2.04 | +2.01 | 1.9% | 14.04 |
| DA9 A6 without leveraged / inverse funds | 46,956 | 280 | +1.26 | +1.22 | +1.18 | 3.3% | 6.98 |

Repeats move a little more than their matched twins (3% more in ATR, 9% more in % of price): real, small.

## 5. Post-hoc looks (exploratory, counted, cannot be finalists)

| look | n | sessions | avg | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|
| PH1 A1 without `hist_gap` rows | 194,624 | 175 | −0.05 | −0.11 | −0.16 | n/m | −0.20 |
| PH2 A5 without `hist_gap` rows | 51,143 | 280 | +2.12 | +2.09 | +2.05 | 2.0% | 13.45 |
| PH3 A6 without `hist_gap` rows | 49,021 | 280 | +1.33 | +1.29 | +1.24 | 3.7% | 7.02 |
| PH4 A1, first half of DEV-score (2025-09-09..2026-01-14) | | 87 | +0.11 | −0.01 | −0.11 | 109% | 0.33 |
| PH4 A1, second half (2026-01-15..2026-05-21) | | 88 | −0.17 | −0.25 | −0.33 | n/m | −0.56 |
| PH5 B+R vs B, recall@25 | 197,597 | 175 | −0.37 | −0.43 | −0.47 | n/m | −1.57 |
| PH5 B+R vs B, recall@200 | 197,597 | 175 | +0.09 | +0.02 | −0.05 | 79% | 0.43 |
| PH7 A5, first half of DEV (2025-04-07..2025-10-27) | | 140 | +2.39 | +2.32 | +2.26 | 3.5% | 10.08 |
| PH7 A5, second half (2025-10-28..2026-05-21) | | 140 | +1.93 | +1.86 | +1.81 | 4.4% | 9.30 |

PH6 concentration: 1,542 names carried a repeat flag at least once; the 20 most-flagged names hold 3.9% of all
flags and the 20 names with the most repeat hits hold 10.5% of the hits (VXX, UVIX, UVXY, QBTS, GME, RGTI, RKLB,
VIXY, ...). Not a handful of usual suspects, though volatility funds lead the list. Stocks are 76% of flags
against 71% of the universe; plain funds 3.3% against 8.1%.

## 6. What this says about the mechanism (PREREG section 1)

- (a) raw lift: **present** (A5).
- (b) stale ATR: **not the whole story** — the lift survives inside 5-session-range groups (A6 +1.36, t 7.2), but
  a third of the raw lift goes.
- (c) % label: the added lift is not there in either unit (A4 +0.29, t 1.2).
- (d) usual suspects: H alone has less recall than the count (6.9% vs 8.3%), and A3 is zero like A1, so the
  question is moot for the ranker.
- (e) **the 09:50 facts carry it: yes.** Zero added recall at 50, 100 and 200 names.

## 7. Recommendation for the freeze (WHO)

1. **P0-WHO = A1** is scored on the holdout as registered. Expected reading: no added lift. DEV direction fixed
   as "> 0" by the registration; DEV value −0.03 points.
2. **WHO finalist = A5** (raw repeat rate), the DEV-passing cell with the highest day t (13.68 against A6's
   7.24). ONE finalist only. A6, A4 and DA9 run in the same holdout pass anyway because the WHO pass rule 5 needs
   them.
3. If the holdout matches DEV, the verdict is **"FAIL — absorbed: repeats are real, the 09:50 facts already carry
   them"**, with the rates above as the measurement.
4. **What can be salvaged (optimistic, honest):**
   - Yesterday's list is a ready-made watchlist known at the prior close: 44 names holding 10.6% of today's
     movers, 2.5 times the base rate. It needs no 09:50 data, so its use is before the open (which names to
     subscribe to or pre-load), not as a ranker input at 09:50, where it adds nothing.
   - A count of 3 or more appearances in 5 sessions marks names with a 17% chance of making the list (n 1,127:
     thin, a handful a session).
   - There is no side information in the repeat flag; any direction work belongs to analyst B's cells.
5. Not recommended: more ranker variants with catalogue history (lag weights, counts, sides). Four forms and
   three list sizes gave −0.4 to +0.3 points; further forms would be a search.
