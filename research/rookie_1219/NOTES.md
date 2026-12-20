# Rookie cards: today's setups vs every setup ever at the same age (2026-12-19)

*Educational only — not financial advice.*

**Question (owner 12-19):** which setups running now look better at their age than any setup in MCF's history did at the
same age, and did earlier "stars" that looked this good fade?

**Data:** Live only (journal run 1), all 10 accounts (Testing A–H incl. keys `primary`/`testing`, Setup Generator,
Graveyard), 2026-10-06..2026-12-18, identical signals counted once, R = LR8 after costs (`cost_r_lr8`; journals not
rewritten). 294 setups, 46,192 trades. A setup's record follows it across accounts; `-WB<n>` / `-FD` copies are their own
setups. **Age = active days** (sessions with ≥ 1 closed trade). No simulator, no Shadow, no replay, no locked block.
"Current" = enabled in a testing account in today's config (incl. the Friday 12-18 review effective 12-21): 159 setups
with live trades. Graveyard-only, retired and archived setups are in the history pool (no survivorship cut).

**Card at each age:** total R, avg R, avg R w/o best day, w/o top 2 days, best-day share, day-clustered t
(`mcf.analytics.robust.day_t`), C3 shrunk score. **Age percentile** = rank vs every setup that ever reached that age,
of the average of three percentiles (total R, avg R w/o best day, day t). Pools shrink with age (294 at 1, 135 at 14,
61 at 25, 30 at 29), so ages > 29 are compared at 29 and called veterans. Configurations tried: 1 composite + 8 single
metrics × 4 ages for predictiveness; 4 regression ages; 1 calendar snapshot (11-18).

## Answer in one line
Yes, several current setups have cards in the top 2% of MCF history at their age — but **so far a great card has not
carried forward**: the next-window result of top-10% cards (−0.08 to −0.19R/trade) is no better than the bottom half
(−0.08 to −0.12R). Treat today's best rookies as "worth more reps", not as proven.

## 1. Top 10 current rookies (age 5–29 active days)
| setup | account | age | trades | total R | avg R | w/o best day | w/o top 2 | best-day share | day t | shrunk | age pct (pool) | expected avg R next: data slope / optimistic |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GEN-261020-10-BBpctge0p81-ORBfailDn-AM-BRvwlt0p3-hold-short | Testing A | 12 | 260 | +80.1 | +0.308 | +0.139 | +0.081 | 60% **1 day** | 2.26 | +0.159 | 100.0 (157) | −0.114 / −0.018 |
| GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | Testing G | 17 | 395 | +47.7 | +0.121 | +0.072 | +0.054 | 46% | 1.81 | +0.060 | 100.0 (112) | −0.128 / −0.102 |
| GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short | Testing A | 14 | 356 | +101.6 | +0.285 | +0.026 | −0.011 | 93% **1 day** | 0.98 | +0.171 | 100.0 (135) | −0.114 / −0.023 |
| GEN-261028-06-RSI5le13-VWAPatrlem0p15-DayRngVsPrevle0p34-MID-BRoplt0p35-hold-short | Testing D | 8 | 35 | +16.7 | +0.477 | +0.201 | +0.053 | 66% **1 day** | 1.62 | +0.009 | 99.5 (195) | −0.103 / −0.067 |
| GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short | Testing F | 25 | 267 | +23.0 | +0.086 | +0.046 | +0.003 | 51% **1 day** | 0.32 | +0.019 | 98.4 (61) | −0.145 / −0.131 |
| ST3-rsi5up-short-pm-t1s1-FD | Testing H | 18 | 50 | +6.0 | +0.120 | +0.071 | +0.024 | 47% | 1.20 | −0.045 | 98.0 (101) | −0.128 / −0.102 |
| GEN-261205-16-VWAPxDn-Ret15mlem0p19-SMA50dlem1p7-LATE-BRvwlt0p5-t1s1-long | Testing E | 5 | 27 | +6.6 | +0.245 | +0.303 | +0.142 | 59% **1 day** | 1.78 | −0.047 | 97.9 (235) | −0.103 / −0.081 |
| GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | Testing D | 19 | 354 | +72.7 | +0.205 | +0.001 | −0.107 | 100% **1 day** | 0.37 | +0.115 | 97.9 (94) | −0.128 / −0.093 |
| GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short | Testing E | 14 | 39 | +28.1 | +0.720 | +0.346 | +0.086 | 54% **1 day** | 0.65 | +0.069 | 97.8 (135) | −0.114 / +0.066 |
| NM-RWR4-ns2-up3-qqqup-slopedn-short | Testing E | 12 | 45 | +9.0 | +0.199 | +0.182 | +0.020 | 57% **1 day** | 1.56 | −0.031 | 97.8 (157) | −0.114 / −0.041 |

- 8 of 10 are one-big-day records (best day ≥ 50% of total R). Only GEN-261029-06 and ST3-rsi5up are not; GEN-261029-06
  is the steadiest card here (395 trades, w/o top 2 days +0.054, day t 1.81).
- None meets the 30-trade / 15-day bar with day t ≥ 2; GEN-261020-10 has day t 2.26 but only 12 days.
- "Expected avg R next": pool's next-window mean + slope × (setup avg − pool avg), using the regression at the largest
  age ≤ the setup's age. *Data slope* = point estimate floored at 0 (the estimates are ≤ 0); *optimistic* = upper end of
  the 95% CI. Both say: expect the pool average (≈ −0.10 to −0.15R) unless more days prove otherwise.
- Veterans (> 29 days, compared at 29): RW3-gapdn-rsi5pop (pct 100), RW5-heat30 (96.8), RW7-gapdn-bounce (90.3) — all now
  ≈ flat w/o best day (+0.001, +0.009, −0.063). Full list: current_cards.csv.
- Rule changes inside these windows: LR8 cost basis 11-12 (re-costed here, one basis); BRAKE-BURST 11-23; **ARENA-U2
  12-02** (one rulebook, uniform 1R = 0.125%, −2R per-setup daily stop everywhere — truncates some later days);
  **HALT-SCALE 12-03** (stop counts open R, fixed −20R halt off in testing, catastrophe backstop); 12-15 / 12-17 account
  moves (GENMOVE-1214, ROT-B6, GEN-BATCH-10, ST1-REVIVE, WBDEPLOY-1216) and reporting-only BAR-LEVELS-30-15 /
  MARKS-DROP3 12-17. Trade R is unaffected by sizing; the −2R stop affects days after 12-02. Every top-10 window except
  GEN-261205-16 (started 12-07, all post-ARENA) straddles 12-02.

## 2. Faded stars and regression to the mean
**Does early avg R predict the next window?** (slope of next-X-days avg R on first-X-days avg R, one point per setup,
bootstrap 95% CI; regression_to_mean.csv)

| age X | setups | slope | 95% CI | Spearman | next-window mean | next window > 0 |
|---|---|---|---|---|---|---|
| 5 | 155 | −0.09 | −0.26..+0.06 | −0.10 | −0.103 | 36% |
| 10 | 126 | −0.01 | −0.23..+0.20 | +0.08 | −0.114 | 29% |
| 15 | 83 | −0.20 | −0.48..+0.10 | −0.11 | −0.128 | 27% |
| 20 | 60 | −0.33 | −0.80..+0.07 | −0.20 | −0.145 | 23% |

**Regression factor ≈ 0** (CI tops +0.06..+0.20): with this sample, roughly all of an early edge washes out in the next
window. No single card metric does better (metric_predictiveness.csv: Spearman −0.20..+0.24, none significant).

**Top-10% cards, next window** (card_predicts_next_window.csv): −0.123R (age 5), −0.125 (10), −0.190 (15), −0.083 (20)
vs bottom half −0.079, −0.123, −0.124, −0.102. Share positive: 38/40/29/38% vs 36/23/17/23%.

**Base rate — stayed positive w/o best day by age 2X** (faded_stars_base_rate.csv; setups that stopped before 2X are
judged on their final record, still-running ones are not yet scored):
- Top decile at age 10 (18 setups): 2 of 7 scored (29%) — all setups at age 20: 6 of 84 (7%). 11 still too young.
- Top decile at 15 (13): 2 of 5 (40%) — all setups at 30: 3 of 26 (12%). 8 still too young.
- Top decile at 20 (9): 0 of 6 — all setups at 40: 0 of 6.
The cumulative figure looks better for stars partly because it includes the early record itself; the clean
next-window figures above show no carry-over.

**Faded stars named** (faded_stars.csv): MF2-open-rsimidhi-flowsell-FD (+36.7R, w/o best +0.279 at 10 days → −0.467
next 10 → retired, −48.1R); MF4-h40-open-flowsell-FD (→ retired, −50.4R); L3-gap-slope-lowdist-FD (top 4% at 20 → retired,
−123.5R); RW1-gapdn-bounce (top 2% at 20 → retired, −53.4R); RW3 / RW5 (Primary core: top 2% at 20 with ≈ +40R → next
20 days −0.14 / −0.20R → now ≈ flat); NM-ETF-late-dip-di-long (pct 100 at 10 → −0.25R next 10).

**"Looked that good a month ago" (record to 11-18, month_ago_1118_cards.csv):** 12 setups were top-10% at their age on
11-18. Since 11-19: combined −215.7R (L3-gap-slope-lowdist −148.7R, L3-gap-slope-fromopen −57.2R), 3 of 12 positive
(NM1-cwt09 +1.9R, GEN-261026-03 +10.1R, RW5 +0.3R). Now: 10 still testing, 1 Graveyard (RW6G1), 1 retired (L3-lowdist).

## 3. GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short
- Age 14 active days (first trade 10-30), 39 trades, +28.1R, avg +0.720, w/o best day +0.346, **w/o top 2 days +0.086**,
  best-day share 54% (**1 day**), day t 0.65, shrunk +0.069. **Age percentile 97.8** (pool 135) — **#9 of 102** current
  rookies with ≥ 5 days; top-decile since its 9th day.
- Two sessions carry it: 11-18 (+15.3R on 2 trades) and 11-23 (+11.1R on 17 trades) = 26.4 of 28.1R; the other 12 days
  are +1.7R on 20 trades. It was bottom-10% at age 5 (−3.8R) before 11-18. Low frequency (≈ 2.8 trades/active day).
- **Similar past cards at age 14** (top-10% or 10 nearest on avg R, w/o best, day t, total R;
  gen261023_06_comparables.csv): 7 with ≥ 5 later days averaged **−0.16R/trade afterwards; 1 of 7 stayed positive**
  (CWT09-gapdn-vwaploss +0.014). Closest card: **MF2-open-rsimidhi-flowsell-FD** (age 14: +40.5R, avg +0.643, w/o best
  +0.311, best share 69%) → next 12 days −88.6R → retired. Others: MF4-h40 (→ retired), GEN-261022-08 (→ −30.5R,
  Graveyard), NM-ETF-late-dip (−8.7R), RW3 / RW5 (≈ flat since).
- Plain read: an exciting card, but the same shape (few big days, low day t) as the stars that faded. It has 39 trades
  and reaches the 15-active-day reps bar with its next active day; the data's best guess for its next stretch is the pool
  average (−0.11R), with +0.07R/trade as the optimistic end. Watch w/o top 2 days and day t, not total R.

## Caveats
- One quarter of live data; 2X windows exist for few setups at ages 15–20. Market regime differs by calendar date and
  setups of the same age traded in different weeks (Oct cohort vs Dec cohort).
- The age pool at ages 25+ is mostly the October cohort, so later-age percentiles compare against fewer, older setups.
- Consistent with research/factory_1218/shadow_seq (split-half reliability ≈ 0, day-clustered SE ≈ 0.61/√days vs a
  between-setup spread τ ≈ 0.11R): about 60 active days are needed before avg R ranks setups reliably.

## Files
NOTES.md; top10_rookies.csv; current_cards.csv (all 159 current setups); cards_by_age.csv.gz (every setup × age);
regression_to_mean.csv, reg_points_X*.csv; card_predicts_next_window.csv; metric_predictiveness.csv; faded_stars.csv,
faded_stars_base_rate.csv; month_ago_1118_cards.csv; gen261023_06_comparables.csv; rookie_bands.png (cumulative avg R
and total R vs age over the 10/50/90% bands); early_vs_next.png; scripts/ (load.py, status.py, ana.py, ana2.py, ana3.py,
charts.py; run in that order).
