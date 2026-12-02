# STEADY-1201 round 3: pre-registration (frozen before any CHECK / T2 / B-HOLD number is computed)

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change; no
orders. Alpaca GET only (1-minute SIP bars; news API). No secrets written. Locked block 2024-11-01..2025-02-28 is never
requested, dropped in the loader and asserted absent in every table.

## Data and coverage
- **A:** 8 leveraged pairs, signal on the underlying: SEMI SOXL/SOXS (SMH), NDX TQQQ/SQQQ (QQQ), RUT TNA/TZA (IWM),
  TECH TECL/TECS (XLK), BIO LABU/LABD (XBI), FIN FAS/FAZ (XLF), GOLD NUGT/DUST (GDX), SPX SPXL/SPXS (SPY). Every
  vehicle has bars on all 963 sessions (T2 438, FIT 170, CHECK 292 + EARLY context). Direction is expressed by BUYING the
  bull or the bear fund (no shorting). Breadth = share of 11-15 large components above their own session VWAP (SOX, NDX,
  XLK, XLF lists; the other four use the union of those lists).
- **B: news coverage is the binding constraint.** The account's Alpaca news history starts **2026-04-29** (probed with
  `start`/`end` queries back to 2022: nothing earlier is returned). So there is **no news in T2 (2023-24) or in FIT**.
  Honest split used for B: **B-FIT 2026-04-29..07-31** (63 sessions, iteration) and **B-HOLD 2026-08-01..11-27**
  (83 sessions, scored once). B-HOLD lies inside CHECK; family A never used those months for fitting. **B therefore
  cannot meet the two-split pass bar by construction** (no T2); it is scored and reported as single-holdout evidence.
  Coverage: 4,129 headlines 07:00-11:00 ET on the 80-name monthly point-in-time universe (groups A+B of
  `../neutral/out/universe_monthly.csv`), 3,240 first-per-stock-day events on 126 names; source field `fiscal.ai`.

## Configs tried (all on FIT / B-FIT; every one logged in `out/configs_fit.jsonl`)
**32 configs** this round (A01-A20, B01-B12; definitions in `sigs.py`). Cumulative ≈ 3,068,195 → **≈ 3,068,227**.
No config was evaluated on CHECK, T2 or B-HOLD before this file was committed. Walk-forward inside FIT: per-fold mean net R
(A folds: 2024-10+2025-03 / 04-05 / 06-07 / 08-09; B folds: 04-05 / 06 / 07).

**Honest FIT read-out before scoring:** no config is positive in ≥ 3 of 4 FIT folds; the best A configs (the opening-drive
family) earn their FIT result in fold F2 (2025-04-05, the tariff-shock months); every FIT t-stat is ≤ 1.03. The finalists
below are frozen because they are the best of the round, not because they clear an internal bar — so the expectation is
low and is stated here in advance.

## Finalists (frozen; `finalists.json`)
Trades: first signal per family (A) or per stock (B) per session, entry at the OPEN of the decision minute, stop =
k × ATR5 (vehicle's own 14 × 5-minute ATR known at entry) checked on 1-minute lows/highs, time exit, 15:55 flatten
(12:55 on half days). 1R = stop distance.

| ID | Rule | Times | Hold | k | FIT net R · t · green days · folds + |
|---|---|---|---|---|---|
| A20 | underlying drive 09:30→09:50 ≥ 0.5 σ20 **and** VWAP side **and** breadth (> 60% / < 40%) **and** VXX 30-min slope agree | 09:50 | to close | 5 | +0.084 · 0.64 · 53% · 1/4 |
| A16 | drive ≥ 0.5 σ + VWAP + breadth agree | 09:50 | to close | 5 | +0.056 · 0.54 · 53% · 1/4 |
| A11 | opening drive D0.5 (fresh prereg of round-1 M4 on LETFs) | 09:50 | to close | 5 | +0.033 · 0.42 · 55% · 2/4 |
| A10 | opening drive D1.0 | 09:50 | to close | 5 | +0.043 · 0.27 · 46% · 2/4 |
| A09 | opening drive D1.0 (exact M4 analog, 60 m) | 09:50 | 60 m | 5 | −0.054 · −0.52 · 32% · 1/4 |
| A17 | 5/15/60-min EMA slopes agree + VWAP + ORB30 break + breadth + VXX slope agree | 11:00 | to close | 5 | −0.010 · −0.15 · 51% · 2/4 |
| B12 | pre-market news; W = 15 min after 09:30: reaction ≥ 1 σ20 vs prior close, relative volume ≥ 2×, VWAP side and window close-location agree → with the reaction | 09:45 | 180 m | 5 | +0.077 · 1.03 · 50% · 2/3 |
| B10 | B12 rules | 09:45 | 120 m | 5 | +0.053 · 0.78 · 54% · 2/3 |
| B09 | any 07:00-11:00 news; W = 15 min after max(09:30, headline); same four indicators | ≤ 11:15 | 180 m | 5 | +0.038 · 0.54 · 50% · 2/3 |

## Scoring (once; `score.py` → `out/results.json`, `out/score_log.txt`, `out/misses.md`)
- Costs: **LIVE-L primary** (`../mechanism/common.py` livel_cost, cells of mcf/costs.py live calibration); LR8 and LR8 +
  median quoted spread secondary.
- **Strict pass, on both CHECK and T2 (A) — B can only be scored on B-HOLD:** day-clustered t ≥ 2.5; green days ≥ 60%;
  green weeks ≥ 70%; positive months ≥ 75%; positive net R on SPY up (≥ +0.25%), flat and down (≤ −0.25%) days;
  best-day share < 20%; mean > 95th percentile of the random-side control (same entries, coin-flip side, 500 draws).
- **SOLID (information only, never a pass), both splits:** net R > 0 with t ≥ 2; green days ≥ 55%; green weeks ≥ 60%;
  annualised daily Sharpe ≥ 1.5.
- Self-checks: overlap (one position per family / stock per session), lookahead (features from bars closed before the
  decision minute; σ20 from prior sessions; universe from the prior 60 sessions), survivorship, deflated Sharpe at
  N = 32 and N = 3,068,227.
