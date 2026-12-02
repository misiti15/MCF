# STEADY-1201 / RULES: pre-registration of an honest 3-6 indicator rule-combination search

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change, no
orders. Alpaca used for GET market data only (5-minute bars 2026-11-05..11-27). No secrets.

Written and committed **before any scoring** (FIT search included). Code: `common.py`, `library.py` (the library and
the bracket, exactly as below), `daily_dv.py`, `universe.py`, `fetch_extra.py`, `build.py`, `search.py`, `score.py`.
Bars/features/outcomes may be built before this commit; no R is aggregated or looked at before it.

## Question (owner, "steady setup")
Is there a transparent rule that combines 3-6 indicators, trades often (≥ 3 trades/day), and is green on most days
after costs, in any market (SPY up / down / flat days), out of sample on two separate blocks?

Settled work this does not redo (cited): exploration 11-27 edgehunt (no positive per-lot edge after costs), turns_1130
(big-move predictors predict size, not direction; gross ≈ 0, costs 0.10-0.12R), ultimate_1119 (regime dependence),
solo_1130 (0/29 solo books viable), pileup_1130, lockin_1130, options_1201, and the MCF setup generator (GEN setups mostly
fail out of sample). Costs of about 0.10-0.13R per lot are the wall; this search tries to clear it with a wide stop.

## Data and splits
- 5-minute RTH bars built from the 1-minute caches (`data/cache_fresh` to 2024-09-13, `data/cache_hist` from
  2024-09-16 to 2026-11-04), plus 5-minute SIP bars fetched GET-only for 2026-11-05..11-27 (if the fetch fails, CHECK
  ends 2026-11-04 and this is disclosed). Symbol-days with < 60 of 78 bars are dropped; empty bars are filled flat.
- **FIT** 2024-10-01..10-31 + 2025-03-01..09-30 (search and selection only).
- **CHECK** 2025-10-01..2026-11-27. **T2** 2023-01-03..2024-09-13. Each scored once, finalists only.
- **Locked block 2024-11-01..2025-02-28 is never read**: dropped from every 1-minute file at read time, asserted absent.
  Lookbacks (daily ATR, relative volume) skip over it (stale but not leaked); the gap on 2025-03-03 is undefined.
- **Universe (point in time, monthly):** top 150 stocks by median daily dollar volume over the last 20 available
  non-locked sessions before the month (≥ 10 sessions, last close ≥ $10, ETFs / leveraged products excluded), pool =
  the cache serving that month (cache_fresh, 469 names, for months ≤ 2024-09; cache_hist, 1,226 names, from 2024-10),
  plus 20 fixed ETFs: SPY QQQ IWM DIA XLF XLK XLE XLV XLI XLY XLP XLU XLB SMH XBI KRE GLD TLT EEM HYG.
  Shorts only on names easy-to-borrow in `data/universe.csv` (current snapshot; ETFs allowed).

## Indicator library (30 conditions, 85 condition-thresholds per side; `library.py`)
Long definitions; the short version mirrors every directional quantity. A = ATR14 of 5-minute bars; DA = 14-session
daily ATR (prior sessions); everything is known at the close of signal bar k.

| id | family | condition (long) | thresholds |
|---|---|---|---|
| TR1 | trend | (close − session VWAP)/A ≥ θ | 0, 0.5, 1.0 |
| TR2 | trend | EMA20 slope over 3 bars / A ≥ θ | 0, 0.15, 0.3 |
| TR3 | trend | EMA9 > EMA20 (1) / EMA9 > EMA20 > EMA50 (2) | 1, 2 |
| TR4 | trend | (close − day open)/DA ≥ θ | 0, 0.25, 0.5 |
| TR5 | trend | (close − EMA20)/A ≥ θ | 0, 0.5 |
| MR1 | mean reversion | RSI(2) ≤ θ (short ≥ 100 − θ) | 10, 20, 30 |
| MR2 | mean reversion | RSI(5) ≤ θ | 25, 35, 45 |
| MR3 | mean reversion | (close − VWAP)/A ≤ θ (stretch below VWAP) | −1, −2, −3 |
| MR4 | mean reversion | Bollinger %B(20,2) ≤ θ (short ≥ 1 − θ) | 0, 0.1, 0.25 |
| MR5 | mean reversion | (day high − close)/DA ≥ θ (dip from the high; short: from the low) | 0.25, 0.5, 0.75 |
| BO1 | breakout | (day high − close)/A ≤ θ (at the highs) | 0.1, 0.3, 0.6 |
| BO2 | breakout | close above the prior n-bar high | n = 6, 12, 24 |
| VO1 | volume | cumulative day volume / 20-session mean at the same bar ≥ θ | 1.0, 1.5, 2.5 |
| VO2 | volume | bar volume / prior 20-bar mean ≥ θ | 1.5, 2.5, 4 |
| VO3 | volume | up-bar volume share of the last 6 bars ≥ θ (short: down-bar share) | 0.6, 0.75, 0.9 |
| VO4 | volume | cumulative relative volume ≤ θ (quiet) | 0.8, 1.0 |
| MK1 | market | (SPY − SPY VWAP)/SPY A ≥ θ (with the market) | 0, 0.5, 1.0 |
| MK2 | market | (QQQ − QQQ VWAP)/QQQ A ≥ θ | 0, 0.5, 1.0 |
| MK3 | market | (SPY − SPY VWAP)/SPY A ≤ θ (against the market) | 0, −0.5, −1.0 |
| MK4 | market | breadth: share of universe stocks above VWAP ≥ θ (short ≤ 1 − θ) | 0.5, 0.6, 0.7 |
| MK5 | market | relative strength: (stock − SPY return since open)/daily ATR% ≥ θ | 0, 0.25, 0.5 |
| MK6 | market | relative weakness (laggard) ≤ θ | 0, −0.25, −0.5 |
| TM1 | time | signal-bar close in window 1 09:40-10:30, 2 10:35-12:00, 3 12:05-14:00, 4 14:05-15:30 | 1, 2, 3, 4 |
| GP1 | gap | gap/DA ≥ θ (gap with the side) | 0.25, 0.5, 1.0 |
| GP2 | gap | gap/DA ≤ θ (gap against the side: fade) | −0.25, −0.5, −1.0 |
| GP3 | gap | abs(gap)/DA ≤ θ (no gap) | 0.25, 0.5 |
| SP1 | speed | 3-bar move / A ≥ θ (fast move with) | 1, 2, 3 |
| SP2 | speed | 3-bar move / A ≤ θ (fast move against: buy the flush) | −1, −2, −3 |
| SP3 | speed | bar range / A ≥ θ | 1.5, 2.5 |
| SP4 | speed | daily ATR % of price ≥ θ | 2%, 3% |

Exclusion groups (at most one per combo): {TR1, MR3}, {MK1, MK3}, {MK5, MK6}, {GP1, GP2, GP3}, {SP1, SP2},
{VO1, VO4}, {BO1, MR5}. A combo uses each condition at most once (one threshold).

## Bracket (one, fixed)
- Signal at the close of bar k (09:40..15:30); entry at the open of bar k+1.
- Stop width W = max(A, Wmin × entry), Wmin = max over exit kinds of LIVE-L `a`(price bucket) / 0.06 (the width at
  which the spread/fee term of LIVE-L is ≤ 0.06R): 20-50 $ 128 bp, 50-100 $ 82 bp, 100+ $ 97 bp, 10-20 $ 257 bp.
  The full LIVE-L cost (`a/w + b`, by exit kind, `research/primshorts_1126/cells_live.json`) is charged on every trade.
- Target 1R. Time stop 12 bars (60 min) at that bar's close; flat at the 15:55 close. Stop first inside a bar; a gap
  through the stop fills at the open; target fills at the target price.
- One open trade per symbol per rule: a new signal is taken only at or after the exit bar. No portfolio cap.

## Search (FIT only), budget 20,000 evaluations, seed 1201
1. Random stage: 12,000 unique combos (6,000 long, 6,000 short); size uniform on {3,4,5,6}; conditions uniform without
   replacement subject to the exclusion groups; threshold uniform.
2. Beam stage: 4 rounds × 1,000 new unique combos per side (8,000). Parents = current top 40 per side by the ranking key;
   a child = one random edit (change one threshold / swap one condition / add one if size < 6 / drop one if size > 3).
3. Ranking key: (eligible, FIT day-clustered t of net R per trade). Eligible = ≥ 30 trades, ≥ 3.0 trades per FIT
   session on average and FIT green-day rate ≥ 55% (green = day net R > 0; a session with no trade is not green).
4. Finalists: the top 20 eligible combos by FIT day-t, both sides pooled, skipping any whose FIT trade set has Jaccard
   ≥ 0.7 with an already chosen finalist. If fewer than 20 are eligible, fill with the best by FIT day-t among combos
   with ≥ 3 trades/session (labelled "filled").
5. Every evaluated combo counts as a config: 20,000. Cumulative about 10,161 → about 30,161 (+ the random controls are
   not configs).

## Multiple-testing correction
- **Search-wide (FIT):** White's Reality Check and Hansen's SPA (consistent) over all 20,000 combos, on each combo's
  daily net R series (sum per FIT session, 0 on no-trade sessions), studentised statistic √n·mean/sd, stationary
  bootstrap (mean block 5 sessions), B = 2,000, seed 1201. Reported p-values for "the best combo has no edge".
- **Deflated Sharpe ratio** of the best FIT combo (daily series) with N = 20,000 trials and the cross-trial variance of
  the Sharpe ratios.
- **Out of sample:** the 20 finalists are scored once on CHECK and T2; per block the one-sided day-t p-value is
  Bonferroni-corrected ×20, and the corrected z must be ≥ 2.5 (raw day-t ≥ about 3.42).

## Pass bar (a finalist must clear ALL, on BOTH CHECK and T2, LIVE-L costs)
1. After-cost R per trade > 0 with Bonferroni-20-corrected day-clustered z ≥ 2.5.
2. ≥ 60% green days (all sessions of the block; a no-trade session is not green).
3. ≥ 70% green weeks (ISO weeks).
4. Total R positive in ≥ 75% of calendar months.
5. Total R positive separately on SPY up (> +0.25% open→close), down (< −0.25%) and flat days.
6. One-big-day share (best day's R / total R) < 20%.
7. Beats random entries: 200 replicates that keep each trade's session, signal bar and side but draw a random eligible
   universe symbol (same bracket and costs); finalist mean R > 95th percentile of replicate means.
Also reported: trades/day, gross R, avg R without the best day, win rate, worst day, LR8 not computed (LIVE-L only).

## Self-checks to report
Lookahead (features use bars ≤ k; entry at k+1 open; daily stats from prior sessions), overlapping trades (one per
symbol per rule; same-day correlation handled by day clustering), survivorship (the cache pools were assembled later;
the point-in-time ranking does not undo that), data snooping (budget, Reality Check, Bonferroni on OOS), rule-change
context (none — a backtest of a new rule; live ledger changes do not apply).
