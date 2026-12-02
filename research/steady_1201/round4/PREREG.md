# STEADY_1201 ROUND 4 — pre-registration (daily-rank, balanced long/short book)

Educational only — not financial advice. Research only: no config, setup, account or ledger change; Alpaca market-data
GET only; no secrets written. Written and committed **before** any CHECK or T2 row is built or read.
The locked block 2024-11-01..2025-02-28 is never requested, is filtered at load and asserted absent in every script.

## Design
- **Universe:** 300 stocks with 1-minute bars in both caches, not ETFs/leveraged, FIT median price ≥ $10, top 300 by
  FIT median dollar volume (`universe.py` → `out/universe.json`). Context: SPY QQQ IWM DIA, 11 SPDR sectors,
  VXX UVXY TLT GLD HYG UUP (missing bars fetched by `fetch.py`, GET only).
- **Sector map:** each stock → the SPDR sector ETF with the highest SPY-residual 15-minute return correlation on FIT
  days only (`sectormap.py`).
- **Decision times:** 10:00, 10:30, 11:30, 13:00, 14:30 ET (close of the 1-minute bar). Every day the universe is
  ranked at the config's decision time(s); K/2 longs and K/2 shorts are chosen **separately** (balanced by
  construction); one position per symbol per day; hold to ~15:55 (15:54 bar close) unless stopped.
- **Features (point-in-time, `build.py`):** prior-day (close location, range expansion, 1/2/5-day returns, prior
  intraday and overnight return, 5-day sums, gap vs ATR, distance to 20-day high/low, ATR%), intraday (return from
  open / prior close, 15/30-min return, VWAP distance, range position, day range, opening-range width/position,
  up-volume share, new-high/low flags, relative volume), same-time-of-day seasonality (1 and 10 prior sessions),
  sector (sector ETF return / 30-min / VWAP side, sector rank among 11, stock vs sector, stock vs peers in its mapped
  sector, stock vs SPY), breadth (share above VWAP, share up, mean 30-min return, dispersion, highs − lows),
  volatility (VXX/UVXY return from open, 30-min slope, level vs 20-day mean of prior closes), cross-asset (TLT GLD HYG
  UUP from open and 30-min), index state (SPY QQQ IWM), cross-sectional ranks.
- **Entry:**
  - **P (passive):** limit at the decision-bar close; filled only if a bar within the next 10 minutes trades
    THROUGH the limit by ≥ 1 tick; fill price = limit; otherwise no trade (not replaced).
  - **M (market):** next minute's open.
- **Stop:** 1.0 × prior ATR20% × price from the entry (gap-through fills at the bar open; a stop touched in the fill
  minute counts as hit). Exit otherwise at the 15:54 bar close (market exit).
- **Cost gate:** skip a candidate whose predicted cost (market exit, the config's cost model) > 0.05R.
- **Costs:**
  - Primary: **LIVE-L** (`mcf/costs.py` live calibration, `research/primshorts_1126/cells_live.json`). For P entries,
    **LIVE-P** = LIVE-L minus 75 % of the measured live entry slippage above the 1 bp cushion (see `common.py`
    docstring for the derivation). Adverse selection is in the simulated fills, not in the cost.
  - Secondary: **LR8 + spread** (LR8 2026 fees, entry 1 bp, exit 1 bp / stop 4 bp, half the median quoted spread on
    every market-taking side, 1.2 bp borrow on shorts).

## FIT iteration (disclosed; 754 configurations this round)
- 160 IC-scan cells, 225 monthly-IC cells, 225 single-feature books (sign from ≤ 2025-06, validated 2025-07..09), 12
  first-look books, 132 walk-forward model × book cells (`out/configs_fit.jsonl`).
- Walk-forward: validation months 2025-05..09, each predicted by a model trained on all earlier FIT sessions.
- **Every walk-forward cell lost after costs.** The best (R4D below) was −0.005R/trade, t −0.32. OOF rank IC was
  −0.011 to +0.004. FIT therefore predicts that every registered config will fail. They are registered so the
  owner sees real out-of-sample numbers for the best of what FIT produced, not because FIT says they pass.
- Cumulative configuration count: about 3,068,227 → **about 3,068,981**.

## Registered configs (5; models trained once on all FIT: 2024-10 and 2025-03..09; `final.py`, `out/models.pkl`)
| ID | Model (spec in `explore.py`) | K/day | Decision time(s) | Entry | FIT walk-forward R/trade, t, green days |
|---|---|---|---|---|---|
| R4A_hgb_all_10x5_P | HGB, all stock + context features, cross-sectionally demeaned target, pooled with time | 10 | all 5 | P | −0.024, −1.37, 39 % |
| R4B_hgb_all_1030_P | same model | 10 | 10:30 | P | −0.014, −0.70, 47 % |
| R4C_net_all_20x5_P | two HGB models on net R (long / short) | 20 | all 5 | P | −0.025, −2.51, 41 % |
| R4D_ridge_cons_1130_P | ridge per time on the 13 FIT-stable features, z-scored target | 10 | 11:30 | P | −0.005, −0.32, 50 % |
| R4E_hgb_stock_10x5_M | HGB, stock features only | 10 | all 5 | M (LIVE-L) | −0.022, −1.60, 37 % |

## Scoring (once, CHECK = 2025-10-01..2026-11-27 and T2 = 2023-01-03..2024-09-13, `python final.py score`)
- NYSE half days dropped. Days with no trade count as flat (0).
- **Strict pass (all, on BOTH splits):** R > 0 and day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks;
  ≥ 75 % positive months; mean R > 0 on SPY up, down and flat days (open→close ±0.3 %); best day < 20 % of total R;
  mean R above the 95th percentile of 100 random balanced books (same days, times, K, gate and fill rule).
- **SOLID (information only, never a pass):** R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks, annualised daily
  Sharpe ≥ 1.5.
- Reported for each: R/trade, t, gross, cost, green days/weeks/months, trades/day, long/short split and R, up/down/flat,
  best-day share, avg R w/o best day, LR8+spread R, control, per-criterion misses; deflated-Sharpe note.
- No config, threshold or feature changes after this commit.
