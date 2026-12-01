# Long entry signals for a 3-7 day hold — what the underlying does (2026-12-01)

*Educational only — not financial advice. Research only: no order, no setup, exit, config, account or ledger change.
PREREG.md was committed (e4af67653c) before any outcome was computed. The locked block 2024-11-01..2025-02-28 was
never requested or read.*

## Failures first
- **None of the 10 pre-registered long signals is STRONG.** No config clears the pooled CHECK+T2 bar (week-clustered
  t >= 2.15 for N = 10); the best pooled t is +0.64.
- **9 of 10 fail even the weak test** (5-day net return above a random day on the same names in BOTH CHECK and T2).
  The classic dip buys (RSI(2) < 10 in an uptrend, 3 down days, RSI(2) with a confirmation day, regime filter) were
  positive in 2025-26 and flat-to-negative in 2023-24 — the same regime dependence ultimate_1119 found.
- Index dip days (C4, SPY/QQQ/IWM/DIA down >= 1% with VIXY not spiking) were good in EARLY and T2 and **negative in
  CHECK** (-0.63% vs base, n 81). Buying strong names on SPY dip days (C9) is negative in every split after 2022.
- Breakouts to a 20-day high on volume (C5) **lag** a random day in EARLY and T2 (-0.18% / -0.31%).
- Turn-of-month (C6) is +0.81% in CHECK but -0.32% in T2, and one week carries more than all of its pooled excess.
- Post-earnings drift was not testable (no local history of earnings dates); the gap-and-hold proxy (C7) has too few
  events (55 in CHECK+T2) and flips sign between splits.
- **C3 STRETCH2 is the only weak survivor** (+0.03% T2, +0.11% CHECK over base; t 0.47; EARLY -0.04%). That is a few
  hundredths of an ATR — far too small to pay for an option.

## Data and method (from PREREG)
Daily SIP bars, split+dividend adjusted, 2016-01..2026-11-30, 95 names (79 blue chips + SPY QQQ IWM DIA + 12 sector
ETFs incl. SMH; VIXY as a signal input). Signal on day t's close, **entry next open**, exit at the close of session
3 / 5 / 7 (entry session = 1), **10 bp round trip** on every trade. One event per name per 5 sessions.
**Excess** = event return minus the mean return of every eligible day of the same name in the same split (the
random-entry base rate). Splits: EARLY 2016-22, T2 2023-01..2024-09, FIT 2024-10 + 2025-03..09, CHECK
2025-10..2026-11-27. Configs tried: **10** (no tuning; FIT was not used to select anything).
Survivorship: today's blue chips applied to the past, so raw long returns are flattered; the excess column removes most
of that because the base rate carries the same bias.
Rule-change context: hypothetical trades on history; no MCF ledger rule (sizing, stops, filters, moves) applies.

## Ranking (pooled CHECK+T2 week-clustered t of 5-day net excess)
| # | Config | EARLY x5 (n) | T2 x5 (n) | FIT x5 (n) | CHECK x5 (n) | CHECK+T2 t | best-week share | breadth | verdict |
|---|---|---|---|---|---|---|---|---|---|
| C7 | GAPGO | +0.48% (142) | -0.55% (38) | -1.37% (9) | +2.27% (17) | +0.64 | 77% | n/a | FAIL |
| C2 | 3DOWN-50 | +0.02% (3452) | -0.07% (994) | -0.07% (326) | +0.34% (623) | +0.50 | 73% | 49% of 95 | FAIL |
| C3 | STRETCH2 | -0.04% (7187) | +0.03% (2113) | +0.24% (648) | +0.11% (1526) | +0.47 | 32% | 59% of 95 | SURVIVES (weak, not STRONG) |
| C1 | RSI2-200 | -0.09% (4193) | -0.02% (1294) | +0.75% (349) | +0.19% (918) | +0.43 | 65% | 54% of 95 | FAIL |
| C6 | TOM | +0.17% (7061) | -0.32% (1995) | +0.06% (570) | +0.81% (1235) | +0.38 | 130% | 64% of 95 | FAIL |
| C8 | RSI2-REG | -0.01% (3748) | -0.08% (1245) | +0.29% (316) | +0.20% (885) | +0.24 | 117% | 54% of 95 | FAIL |
| C10 | RSI2-CONF | -0.09% (1740) | -0.17% (472) | -0.28% (180) | +0.21% (341) | -0.05 | total <= 0 | 47% of 91 | FAIL |
| C4 | IDX-DIP | +0.42% (375) | +0.17% (126) | +0.72% (30) | -0.63% (81) | -0.55 | total <= 0 | 0% of 4 | FAIL |
| C9 | DIPDAY-STRONG | -0.02% (2968) | -0.21% (1210) | -0.06% (217) | -0.44% (747) | -1.04 | total <= 0 | 32% of 95 | FAIL |
| C5 | BRK20V | -0.18% (2304) | -0.31% (599) | +0.01% (164) | +0.00% (386) | -1.08 | total <= 0 | 42% of 93 | FAIL |

![excess by config](fig_excess_by_config.png)

## Move size and speed (CHECK+T2 pooled; base = random days on the same names)
| # | Config | r3 / r5 / r7 net % | median r5 % | +1 ATR before -1 ATR in 5d (base) | +2% before -1 ATR in 7d (base) | median 7d MFE % (base) | +1 ATR touched by day 1/2/3 (base) | model call 5d mean / median |
|---|---|---|---|---|---|---|---|---|
| C7 | GAPGO | -0.29 / +0.59 / +0.67 | -0.12 | 40% (45%) | 44% (53%) | 3.20 (2.87) | 22%/25%/29% (10%/26%/37%) | -14.6% / -32.9% |
| C2 | 3DOWN-50 | +0.08 / +0.29 / +0.43 | +0.12 | 46% (45%) | 50% (51%) | 2.64 (2.59) | 10%/27%/38% (10%/26%/37%) | +1.1% / -26.5% |
| C3 | STRETCH2 | +0.03 / +0.18 / +0.41 | +0.22 | 45% (45%) | 52% (51%) | 2.72 (2.59) | 11%/29%/39% (10%/26%/37%) | -1.2% / -24.1% |
| C1 | RSI2-200 | +0.13 / +0.28 / +0.39 | +0.27 | 47% (45%) | 52% (51%) | 2.72 (2.59) | 11%/29%/41% (10%/26%/37%) | -1.6% / -21.4% |
| C6 | TOM | +0.15 / +0.25 / +0.32 | +0.11 | 49% (45%) | 52% (51%) | 2.62 (2.59) | 9%/27%/42% (10%/26%/37%) | +2.8% / -26.6% |
| C8 | RSI2-REG | +0.09 / +0.25 / +0.32 | +0.21 | 46% (45%) | 51% (51%) | 2.68 (2.59) | 10%/28%/40% (10%/26%/37%) | -2.4% / -23.1% |
| C10 | RSI2-CONF | +0.14 / +0.16 / +0.24 | +0.07 | 47% (45%) | 50% (51%) | 2.60 (2.59) | 15%/32%/41% (10%/26%/37%) | -1.0% / -27.8% |
| C4 | IDX-DIP | +0.01 / -0.06 / +0.31 | -0.03 | 47% (45%) | 41% (35%) | 1.93 (1.64) | 11%/29%/43% (8%/26%/38%) | -0.9% / -26.8% |
| C9 | DIPDAY-STRONG | -0.19 / -0.09 / +0.25 | -0.14 | 42% (45%) | 47% (51%) | 2.55 (2.59) | 10%/28%/37% (10%/26%/37%) | -6.1% / -33.2% |
| C5 | BRK20V | -0.03 / +0.05 / +0.13 | -0.09 | 46% (45%) | 49% (51%) | 2.63 (2.59) | 17%/30%/40% (10%/26%/37%) | -6.1% / -31.8% |

Reading it: a signal day and a random day look almost the same. The +1 ATR touch rate within 5 sessions is 43-49%
everywhere (base 45%); the median 7-session best price (MFE) is ~2.6-2.7% for these names (base 2.6%), and it comes
late — **median MFE on session 4**, and only ~25-32% of events have touched +1 ATR by session 2. For a long call, the
move is neither bigger nor faster after any of these signals.

## Base rates for SPY / QQQ / IWM (every eligible day; useful for option pricing)
| Name | Split | n days | r5 mean / median % | share r5 > 0 | +1% before -1 ATR (5d) | +2% before -1 ATR (5d) | median 7d MFE / MAE % | ATR % | model call 5d mean / median |
|---|---|---|---|---|---|---|---|---|---|
| SPY | EARLY | 1562 | +0.01 / +0.24 | 55% | 49% | 24% | 1.45 / -1.11 | 1.09 | +2.6% / -12.0% |
| SPY | T2 | 438 | +0.24 / +0.37 | 60% | 51% | 25% | 1.57 / -0.97 | 1.02 | +8.8% / -5.0% |
| SPY | CHECK | 286 | -0.12 / -0.00 | 50% | 38% | 16% | 1.14 / -1.44 | 1.05 | -10.7% / -22.7% |
| QQQ | EARLY | 1562 | +0.08 / +0.36 | 56% | 58% | 37% | 2.00 / -1.61 | 1.48 | +2.1% / -11.9% |
| QQQ | T2 | 438 | +0.45 / +0.47 | 58% | 61% | 40% | 2.18 / -1.46 | 1.46 | +11.0% / -11.2% |
| QQQ | CHECK | 286 | -0.14 / -0.14 | 47% | 54% | 31% | 1.65 / -2.18 | 1.62 | -6.4% / -30.0% |
| IWM | EARLY | 1562 | -0.07 / +0.02 | 50% | 57% | 36% | 2.00 / -1.85 | 1.65 | -5.2% / -25.9% |
| IWM | T2 | 438 | +0.05 / -0.07 | 49% | 64% | 43% | 2.24 / -1.89 | 1.77 | -3.1% / -28.7% |
| IWM | CHECK | 286 | -0.09 / -0.24 | 45% | 50% | 30% | 1.60 / -2.29 | 1.62 | -13.0% / -33.0% |

![SPY call break-even](fig_spy_call_breakeven.png)

A 10-session at-the-money SPY call (model: Black-Scholes, IV = 1.15 x 20-day realised vol, 2% spread) held 5 sessions
needs about **+0.65%** from the entry open to break even; SPY got there on 42% of days (2023-01..2026-11, locked block
excluded). Real implied vol is usually above realised vol, especially right after selloffs, so the real hurdle is
higher than this model — i.e. these model call figures flatter dip-buying.

## Entry time (information only)
Buying at the signal day's close (a proxy for 15:45) instead of the next open added about +0.05 to +0.2% to the 5-day
return for most configs (e.g. C1 CHECK +0.46% vs +0.30%; C6 CHECK +1.02% vs +0.82%) — the known overnight drift, not
a signal effect; the base rate gains the same.

## Concentration and per-year
Per-year 5-day excess (results.json `by_year_x5_pct`) swings sign from year to year for every config; e.g. C1:
2018 -0.91%, 2021 +0.33%, 2022 -0.89%, 2025 +0.61%. 2026-W21 is the best week for C1, C2, C7, C8 and C10.

## What this means for the options question
- On these names, **direction over 3-7 days after a simple long signal is not predictable beyond the market's own
  drift.** A call bought on one of these signals behaves like a call bought on a random day: model 5-day mean between
  -15% and +3%, median about -21% to -33% (premium decay), positive 29-40% of the time.
- What the data does give option pricing: the typical size and timing of the move (tables above). For a 3-7 day long
  call, the underlying's median best price within 7 sessions is ~1.5% (SPY), ~2% (QQQ/IWM), ~2.6% (blue chips), reached
  around session 4.
- turns_1130 found that speed / stretch / volume predict a BIG move but not its direction. That points to
  direction-neutral structures (e.g. long straddles after a fast stretch) as the next test, not long calls — a separate
  pre-registered study.

## Files
PREREG.md, fetch.py (read-only daily bars GET), score.py (all metrics), plots.py (two charts), out/results.json,
out/events.csv.gz (every event), out/score_out.txt. Reproduce: `python research/options_1201/edge_37day/fetch.py
<daily.parquet>` then `score.py <daily.parquet> research/options_1201/edge_37day/out` and `plots.py <daily.parquet>`.

*Educational only — not financial advice.*
