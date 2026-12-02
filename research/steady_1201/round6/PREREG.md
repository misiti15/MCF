# STEADY_1201 ROUND 6 — order flow from Alpaca SIP trades + quotes: PRE-REGISTRATION

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (stock trades, quotes, daily bars). No secrets written. Locked block
2024-11-01..2025-02-28 never requested (asserted in `tick.fetch_day` and at every load).

Written and committed **before** any CHECK or T2 panel is built or scored. CHECK / T2 raw ticks are being fetched
and reduced to 1-minute rows in scratch while this is written; nothing from them has been read into a feature,
model or table.

## Data
- Feed: Alpaca SIP. Availability probe: trades and NBBO quotes exist for AAPL on 2016-01-05, 2018-06-05,
  2020-03-02 and 2023-01-04, so every split is covered (`REPORT.md` has the coverage counts).
- Days: fixed random sample, seed 6, 40 full sessions per split (`out/days.json`; half days excluded):
  FIT 2024-10 + 2025-03..09 (40 of 169), CHECK 2025-10-01..2026-11-27 (40 of 288), T2 2023-01..2024-09 (40 of 435).
- Universe (`out/universe.json`), point-in-time per split: non-ETF names in the local 1-minute cache for the ~60
  sessions before the split start, median price >= $20, top 80 by median dollar volume, then the 30 with the
  tightest median quoted spread from a quote probe on 5 pre-split sessions; plus SPY and QQQ.
- Raw ticks -> 390 one-minute rows per symbol-day in memory (`tick.py`), raw discarded.

## Cost (`r6lib.py`)
Quoted spread paid at the real quotes (long buys the ask of the execution quote and sells the bid of the exit quote;
short the reverse) **plus** LIVE-L's non-spread part: LIVE-L = a/w + b with a = spread/fees part (dropped — the spread
is paid explicitly), b x w kept (volatility-scaled slippage), plus LR8's explicit non-spread items: 1 bp entry
cushion, max(1 bp, $0.01) market exit, SEC/TAF/CAT fees, 1.2 bp borrow on shorts. w = R unit = max(10 bps,
2 x sigma_h). Secondary column "spread + LR8" drops the b x w term.

## Timing (lookahead)
Decision at the close of minute m (09:45..14:55 ET) from events inside minutes <= m only; entry at the NBBO
prevailing 1 s after the start of minute m+1; exit at the NBBO prevailing 1 s after the start of minute m+1+h.
Trade signs use the quote strictly before each trade. No trade print of the entry minute is used.

## Frozen configurations (`final.py`, parameters in `out/frozen.json`, fitted on ALL FIT months)
| id | family | features | hold | entry rule |
|---|---|---|---|---|
| R6A | pooled ridge, drift-free target | flow7: ofi1, ofi5, ofi15, tsi5, qimb, micro, spy_ofi5 | 30 min | \|pred\| >= FIT q99.5, long+short |
| R6B | pooled ridge | flowret9: flow7 + ret5, ret15 | 60 min | \|pred\| >= FIT q98, long+short |
| R6C | SPY + QQQ on their own flow | own9: ofi1/5/15, tsi1/5, qimb, micro, ret5, ret15 | 60 min | \|pred\| >= FIT q90, long+short |
| R6D | balanced cross-sectional ridge | flowret9 minus spy_ofi5, z-scored across stocks | 60 min | every 15 min: top 3 long, bottom 3 short |
| R6E | raw quote-imbalance rule (no model) | qimb | 5 min | long qimb >= +0.6, short <= -0.6 |

One open position per symbol at a time. Each config scored ONCE on CHECK and ONCE on T2.

## FIT evidence behind the choice (honest: none of these is positive)
- Internal walk-forward (expanding by month, 33 out-of-sample FIT days): best cell R6A-like, +0.019R/trade,
  t 0.24, 173 trades — noise. Every other cell negative (`out/explore2_fit.csv`, `out/configs_fit.jsonl`).
- FIT in-sample with the frozen fits: R6A −0.082R (t −2.3), R6B −0.070R, R6C −0.076R, R6D −0.100R, R6E −0.259R.
- FIT diagnostic: quote imbalance is the one strong predictor (daily rank IC 0.027, t 13 at 1 minute) but the
  sign-aligned top-vs-bottom-decile gross edge is 0.27 bps at 1 minute and 0.22 bps at 5 minutes against
  2.3 bps of quoted spread paid and 3.8-7.6 bps of non-spread cost.
- Expected outcome: all five fail. They are registered so the out-of-sample record is complete, and to measure
  whether the gross edge (key diagnostic) holds outside FIT.

## Pass bars (both splits)
- Strict: t >= 2.5 on daily R sums with R > 0, green days >= 60 %, green weeks >= 70 %, positive months >= 75 %,
  R > 0 on SPY up, down and flat days (open->close +-0.3 %), best-day share < 20 %, beats the random-direction
  control p95 (same entries, random sides, 200 draws).
- SOLID (information): R > 0, t >= 2, green days >= 55 %, green weeks >= 60 %.
- Deflated Sharpe (Bailey & Lopez de Prado) with N = cumulative trials.

## Pre-registered diagnostic (each split)
Gross edge by hold 1/2/5/15/30/60 min of (i) the qimb top-vs-bottom decile and (ii) R6A's top 2 % |pred|,
sign-aligned, next to the spread paid and the non-spread cost (holds 1-2 are diagnostic only; MCF cannot execute
them).

## Configurations tried
FIT this round: 123 strategy cells (`out/configs_fit.jsonl`: 69 from the stopped first pass, 54 from pass 2) +
90 diagnostic IC cells + 36 conditional cells + 5 frozen = 254. Cumulative: about 3,068,981 -> **about 3,069,235**.
