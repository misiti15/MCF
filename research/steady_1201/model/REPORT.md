# STEADY_1201 / model — a frozen multi-feature model for the "steady setup" (2026-12-02)

Educational only — not financial advice. Research only: no config, setup or trading change; Alpaca market-data GET only
(2026-11-05..11-27 bars); no secrets written. Pre-registered in `PREREG.md` (sha256 a207031a…dbc9, commit da8bb59)
before training; models + thresholds frozen in commit b1a418a (`FROZEN.sha256`) before any CHECK/T2 row was built;
a half-day data fix (below) committed before scoring. CHECK and T2 were scored **once**. The locked block
2024-11-01..2025-02-28 was never read (filtered at load and asserted in every script).

## Verdict: FAIL — 0 of 8 pre-registered configs pass; none is close
- Every config loses after costs on both CHECK and T2: **−0.04 to −0.24R per trade, day-clustered t −1.7 to −8.8.**
- Green days 31-45 % (bar 60 %), green weeks 16-46 % (bar 70 %), positive months 0-38 % (bar 75 %).
- **The picks have no gross edge.** Mean gross R of the chosen trades is −0.05 to +0.05R; LIVE-L cost is 0.08-0.23R.
  This is the same wall as turns_1130, solo_1130 and ultimate_1119.
- The model is not useless. In all 16 split-cells it beats the random-entry control's mean, by +0.011 to +0.104R. It clears the control's
  95th percentile in 13 of 16.
  That gain comes mostly from picking cheaper trades (wide-ATR names, where cost is a smaller share of R), not from
  calling direction. It is far too small to cross zero.
- The LR models on the wide bracket (BB) learned "go long with the tape": 77-88 % of picks are longs. They are slightly
  positive on SPY up days (+0.005 to +0.09R) and lose −0.21 to −0.31R on down days, the opposite of "any market".
  This repeats the regime dependence found in ultimate_1119.

**Configs: 8** (2 brackets × 2 model types × 2 thresholds). The cumulative count goes from about 10,161 to **about 10,169**.
One extra FIT-only scouting run (`explore_fit.py`, 32 validation cells, never CHECK/T2) is disclosed below; with it,
the cumulative count is about 10,201.

## Design (as registered)
- **Universe:** 164 symbols, the top 150 by FIT median dollar volume among names cached in both eras, plus SPY, QQQ,
  IWM, DIA and 10 sector ETFs. In T2, 161 names had usable data, and in FIT 160: BKNG, MELI, KLAC and SNPS have
  sparse minute bars and fail the 350-minute day rule.
- **Decisions:** every 5-minute close from 09:50 to 15:00, 63 per symbol per day. Rows: FIT 1.65M, CHECK 2.97M
  (289 days, 2025-10-01..2026-11-25), T2 4.00M (424 days, 2023-01-03..2024-09-13).
- **Features (30):** see PREREG. They cover RSI 2/5/14, VWAP distance and slope, EMA stretch and slopes, MACD,
  Bollinger %B, time-of-day volume, up-volume share, range position, gap, prior-day return, SPY/QQQ state, relative
  strength, time of day, ATR, a noise/spread proxy, and speed.
- **Brackets:**
  - BA: stop 1×ATR5, target 1.5R.
  - BB: stop max(2×ATR5, 0.5 %), target 1R.
  - Both have a 60-minute or 15:55 time stop and are scored net of LIVE-L costs.
  - Base net R of all rows: BA −0.23 to −0.32R; BB −0.13 to −0.16R.
- **Models:** HistGradientBoosting (on net R) and logistic regression (on net R > 0), one per bracket × direction.
  They were trained on 2024-10 + 2025-03..07, with 2025-08..09 as internal validation.
- **Threshold and trade rule:**
  - An absolute score threshold at the top 0.5 % or 0.1 % of pooled validation scores.
  - At most 2 new trades per decision bar and 20 per day.
  - One open trade per symbol.

## All 8 configs, CHECK and T2 (`out/results.json`, `out/tables.md`)
| Config | Split | n | Trades/day | Net R/trade | t | Gross | Cost | Green days | Green weeks | Months + | Up | Down | Flat | Best-day share | Avg w/o best | Random p95 | Bars missed |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| BA_HGB_q0.005 | CHECK | 3844 | 13.3 | -0.176 | -7.0 | -0.001 | 0.176 | 33% | 16% | 0% | -0.144 | -0.199 | -0.185 | n/a (total<0) | -0.181 | -0.204 | 6/7 |
| BA_HGB_q0.005 | T2 | 5336 | 12.6 | -0.190 | -8.5 | 0.021 | 0.210 | 34% | 20% | 10% | -0.136 | -0.234 | -0.203 | n/a (total<0) | -0.193 | -0.269 | 6/7 |
| BA_HGB_q0.001 | CHECK | 1928 | 6.7 | -0.182 | -4.9 | 0.003 | 0.184 | 39% | 27% | 14% | -0.196 | -0.163 | -0.186 | n/a (total<0) | -0.190 | -0.190 | 6/7 |
| BA_HGB_q0.001 | T2 | 2611 | 6.2 | -0.240 | -7.2 | -0.013 | 0.227 | 33% | 25% | 10% | -0.199 | -0.294 | -0.238 | n/a (total<0) | -0.249 | -0.298 | 6/7 |
| BA_LR_q0.005 | CHECK | 5495 | 19.0 | -0.129 | -6.2 | -0.016 | 0.114 | 35% | 21% | 7% | -0.099 | -0.196 | -0.106 | n/a (total<0) | -0.133 | -0.161 | 6/7 |
| BA_LR_q0.005 | T2 | 7701 | 18.2 | -0.118 | -7.8 | 0.015 | 0.134 | 31% | 21% | 5% | -0.084 | -0.197 | -0.097 | n/a (total<0) | -0.121 | -0.186 | 6/7 |
| BA_LR_q0.001 | CHECK | 2886 | 10.0 | -0.125 | -4.4 | -0.016 | 0.110 | 38% | 25% | 14% | -0.140 | -0.175 | -0.076 | n/a (total<0) | -0.133 | -0.160 | 6/7 |
| BA_LR_q0.001 | T2 | 3121 | 7.4 | -0.097 | -4.3 | 0.027 | 0.124 | 40% | 36% | 24% | -0.092 | -0.116 | -0.087 | n/a (total<0) | -0.103 | -0.170 | 6/7 |
| BB_HGB_q0.005 | CHECK | 3277 | 11.3 | -0.119 | -5.5 | -0.001 | 0.118 | 36% | 23% | 7% | -0.140 | -0.109 | -0.105 | n/a (total<0) | -0.123 | -0.112 | 7/7 |
| BB_HGB_q0.005 | T2 | 4534 | 10.7 | -0.151 | -8.8 | -0.017 | 0.134 | 36% | 17% | 5% | -0.110 | -0.231 | -0.116 | n/a (total<0) | -0.153 | -0.163 | 6/7 |
| BB_HGB_q0.001 | CHECK | 1719 | 5.9 | -0.117 | -4.1 | 0.006 | 0.122 | 36% | 29% | 14% | -0.116 | -0.143 | -0.066 | n/a (total<0) | -0.123 | -0.110 | 7/7 |
| BB_HGB_q0.001 | T2 | 2168 | 5.1 | -0.141 | -5.1 | -0.002 | 0.139 | 41% | 35% | 10% | -0.122 | -0.232 | -0.014 | n/a (total<0) | -0.148 | -0.153 | 6/7 |
| BB_LR_q0.005 | CHECK | 4501 | 15.6 | -0.117 | -5.9 | -0.036 | 0.081 | 37% | 25% | 7% | 0.005 | -0.269 | -0.096 | n/a (total<0) | -0.121 | -0.124 | 6/7 |
| BB_LR_q0.005 | T2 | 5978 | 14.1 | -0.065 | -4.4 | 0.021 | 0.087 | 42% | 34% | 10% | 0.027 | -0.212 | -0.048 | n/a (total<0) | -0.068 | -0.125 | 6/7 |
| BB_LR_q0.001 | CHECK | 2199 | 7.6 | -0.133 | -4.4 | -0.050 | 0.083 | 41% | 34% | 7% | 0.027 | -0.310 | -0.086 | n/a (total<0) | -0.138 | -0.124 | 7/7 |
| BB_LR_q0.001 | T2 | 2505 | 5.9 | -0.039 | -1.7 | 0.046 | 0.085 | 45% | 46% | 38% | 0.092 | -0.241 | -0.004 | n/a (total<0) | -0.043 | -0.108 | 6/7 |

The best-day share is undefined because every config's total R is negative, so bar 5 counts as missed. Random p95 is
the 95th percentile of 200 random books: the same bar and direction in a random universe symbol.

Validation (FIT, in-sample for the threshold) had already warned of this: the best cell was BB_LR_q0.001 at
+0.038R/trade, t 0.6, 55 % green days (`train_out.txt`).

## Best config and the 5 closest near-misses, with every pass-bar metric
Ranked by the average of CHECK and T2 net R/trade. The shortfalls are measured against the bar.

| # | Config | Split | R/trade (bar > 0) | t (bar ≥ 2.5) | Green days (60 %) | Green weeks (70 %) | Months + (75 %) | Up / Down / Flat | Best-day share (< 20 %) | vs random p95 | Bars missed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | BB_LR_q0.001 | CHECK | −0.133 | −4.4 (short by 6.9) | 41 % (−19 pt) | 34 % (−36 pt) | 7 % (−68 pt) | +0.027 / **−0.310** / −0.086 | n/a, total < 0 | −0.009 (loses) | 7/7 |
| | | T2 | −0.039 | −1.7 (short by 4.2) | 45 % (−15 pt) | 46 % (−24 pt) | 38 % (−37 pt) | +0.092 / **−0.241** / −0.004 | n/a | +0.068 | 6/7 |
| 2 | BB_LR_q0.005 | CHECK | −0.117 | −5.9 (8.4) | 37 % (−23) | 25 % (−45) | 7 % (−68) | +0.005 / −0.269 / −0.096 | n/a | +0.007 | 6/7 |
| | | T2 | −0.065 | −4.4 (6.9) | 42 % (−19) | 34 % (−36) | 10 % (−65) | +0.027 / −0.212 / −0.048 | n/a | +0.059 | 6/7 |
| 3 | BA_LR_q0.001 | CHECK | −0.125 | −4.4 (6.9) | 38 % (−22) | 25 % (−45) | 14 % (−61) | −0.140 / −0.175 / −0.076 | n/a | +0.035 | 6/7 |
| | | T2 | −0.097 | −4.3 (6.8) | 40 % (−20) | 36 % (−34) | 24 % (−51) | −0.092 / −0.116 / −0.087 | n/a | +0.073 | 6/7 |
| 4 | BA_LR_q0.005 | CHECK | −0.129 | −6.2 (8.7) | 35 % (−25) | 21 % (−49) | 7 % (−68) | −0.099 / −0.196 / −0.106 | n/a | +0.031 | 6/7 |
| | | T2 | −0.118 | −7.8 (10.3) | 31 % (−29) | 21 % (−49) | 5 % (−70) | −0.084 / −0.197 / −0.097 | n/a | +0.068 | 6/7 |
| 5 | BB_HGB_q0.001 | CHECK | −0.117 | −4.1 (6.6) | 36 % (−24) | 29 % (−41) | 14 % (−61) | −0.116 / −0.143 / −0.066 | n/a | −0.007 (loses) | 7/7 |
| | | T2 | −0.141 | −5.1 (7.6) | 41 % (−19) | 35 % (−35) | 10 % (−65) | −0.122 / −0.232 / −0.014 | n/a | +0.012 | 6/7 |

**Best config, BB_LR_q0.001:**

| | CHECK | T2 |
|---|---|---|
| Trades per calendar day | 7.6 (2,199 trades) | 5.9 (2,505 trades) |
| Win rate | 44 % | 50 % |
| Net R per day | −1.01 | −0.23 |
| Gross / cost per trade | −0.050 / 0.083R | +0.046 / 0.085R |
| Longs | 88 % | 84 % |
| Green months | 1 of 14 (2026-08) | 8 of 21 |
| Random book's green days, same days | 35 % | 38 % |

The one CHECK green month was 2026-08. The model's green-day rate is only about 6-7 points above the random book's.

## What the model learned (feature importance, `frozen.json`)
- **HGB** (drop in validation rank-correlation when a feature is permuted):
  - **atr5_bps** dominates the BA models (0.18-0.20). The model mainly learns where the cost in R is low.
  - Next come **qqq_day**, **spy_vwap** and **spy_day**, which describe market state.
  - Each single-stock technical feature adds < 0.002.
- **LR** (standardised coefficients): the largest are **spy_day** (+ for longs, − for shorts), **qqq_day** (opposite
  sign), **noise_bps**, **atr5_bps**, **range_pos**, **vwap_dist**, **ema50_slope**, **prev_ret** and **rsi5**.
- In words: trade with the day's tape, in volatile-enough names, and lean slightly against short-term stretch.
- These are the same three families as turns_1130: speed and stretch, volume, and market state.
- None of them carries enough out-of-sample direction to pay 0.08R or more of cost.

## FIT-only scouting for round 2 (`explore_fit.py` → `out/explore_fit_out.txt`; not a test, no CHECK/T2)
- The run added universe **breadth** at the same bar (share above VWAP, share up on the day, mean 15-minute speed,
  mean RSI2) to an LR on BB.
- In the validation top 0.1 %:
  - The net-target long goes from +0.042 to +0.048R, and the short from −0.047 to +0.018R.
  - Each cell has about 414 trades over 26-37 days, which is noise-level.
  - The top-0.1 % gross ceiling of any variant is about +0.07 to +0.14R. That is the same size as the cost.
- **Conclusion:** more features of the same kind will not cross the cost wall by themselves. Round 2 must also cut
  cost per R, or find a different kind of information.

## Round-2 plan (owner request 2026-12-01) — designed to be honest

**A. New indicators, none of them in round 1**
1. **Sector / peer state.**
   - Map each stock to its SPDR sector ETF, or, with no external data, to peer clusters from FIT-only return
     correlation.
   - Features: the stock's return minus its sector's (day and 30 minutes), the sector ETF's VWAP distance and
     slope, and the sector's rank among the 11.
2. **Breadth** across the 164 names and a wider 400-name list: share above VWAP, advancers minus decliners, share at
   new day highs or lows, and the mean and dispersion of 15-minute speed. Also the change in each over 30 minutes.
3. **Volatility state:**
   - VXX and UVXY level versus their 20-day mean, intraday slope, and the VXX-to-SPY return divergence.
   - VXX/UVXY are in cache_hist only. T2 needs a fetch.
4. **Cross-asset:** TLT, GLD and HYG/LQD intraday return and VWAP side, and the dollar via UUP. UUP, HYG and IEF
   are in neither cache, so they need a fetch. TLT and GLD need T2 fetches.
5. **Prior-day and multi-day:**
   - Yesterday's close location in its range, range expansion (yesterday's range / ATR20).
   - Daily RSI2/5, a 5-day return z-score, distance to the 20-day high or low, and an earnings-day flag (if a
     calendar is available).
6. **Opening range:** the 15- and 30-minute OR width / ATR, price position versus the OR, minutes since an OR break,
   and the 09:30-09:45 volume pace.
7. **Time-of-day interactions:** a separate model per session block (09:50-10:30, 10:30-14:00, 14:00-15:00), or
   tod × volume and tod × stretch terms for the LR.
8. **Cost-aware entry:**
   - The biggest lever. LIVE-L charges 0.08-0.23R at these widths.
   - A passive limit entry (join the bid for longs, the offer for shorts) for up to N minutes after the signal,
     scored with a conservative fill rule: fill only if price trades through the limit by 1 tick. Missed fills are
     logged and their outcomes kept, so the adverse selection of unfilled trades is visible.
   - Also: holds wider than 60 minutes (to 15:55) with stops of 0.75-1.0 %, so the a/width part of cost shrinks.
   - Gate each trade on predicted cost < 0.05R.

**B. Data needed**
- 1-minute bars, fetched by GET, for VXX, UVXY, TLT, GLD, HYG, LQD, UUP, IEF and XLRE over 2023-01..2024-09
  (T2 era). The hist cache covers only some of them.
- A sector map (static file, or derived from FIT correlation).
- Optionally an earnings calendar.
- Disk: about 0.2 GB of new raw bars. Stay under 1.2 GB by writing scores only for CHECK/T2, as this round did.

**C. Split design that keeps round 2 honest**
1. **Iterate freely on FIT only.** Use a rolling time split inside FIT (train 2024-10 + 2025-03..06, validate
   07, then train to 07 and validate 08-09). Choose features, brackets, entry rule and threshold there, and log
   every variant tried (count them).
2. **Freeze** with a committed PREREG and model hashes. Pre-register at most 4-6 configs.
3. **CHECK = confirmation only**, scored once with the round-1 pass bar unchanged.
4. **T2 = a second untouched period**, scored once in the same run, with the same bar.
5. **Forward paper log as the final judge.** Only a CHECK+T2 pass goes to a shadow log: a GET-only scanner that
   records signals and hypothetical fills at live quotes for 20+ sessions, with no orders. It must keep ≥ 60 % green
   days and positive R after measured costs before any account sees it. The locked block stays locked.

## Self-check
- **Lookahead:**
  - All features use bars up to and including the decision bar.
  - SPY/QQQ features are taken at the same slot.
  - The label walk starts at the next minute.
  - The threshold is an absolute FIT-validation quantile, not a same-day rank.
  - The day type (SPY open→close) is used only to split results.
  - Daily ATR and the volume norm use prior days only.
- **Overlapping labels:** one open trade per symbol. The t-stats are day-clustered. Labels never cross a day, so
  there is no train/validation leak across the split.
- **Survivorship:**
  - The universe is chosen on FIT liquidity among names cached in both eras. That flatters T2, and T2 still loses.
  - The 4 dropped high-priced names are a data-quality exclusion, not a performance one.
- **Multiple testing:** 8 configs. The registered t bar of 2.5 (Bonferroni ≈ 2.73) is moot, because every t is
  negative.
- **Data fixes, disclosed:**
  - The caches carry post-13:00 prints on NYSE early-close days, so the 350-minute rule did not drop them. The 7
    known early-close days are dropped at scoring (3 in CHECK, 3 in T2). The fix was committed before scoring.
  - FIT training kept 2025-07-03, a minor effect.
- **Costs:** LIVE-L (live calibration 2026-10-06..11-25) is applied uniformly to every period. Real 2023 spreads may
  have differed.
- **Rule-change context (rule 2026-11-02):** this is a backtest on market data. No MCF ledger rule (sizing, stops,
  filters, moves) touches these numbers. The only shared assumption is the LIVE-L cost model, which is fixed across
  all periods.

## Files
- `PREREG.md` / `PREREG.sha256`
- `universe.py` → `universe.json`
- `fetch_extra.py`
- `build.py` (features, labels, frozen scoring)
- `models.py`
- `train.py` → `models.pkl`, `frozen.json`, `train_out.txt`, `FROZEN.sha256`
- `common.py` (costs, trade rule, control, statistics)
- `score.py` → `out/results.json`, `out/trades.csv.gz`, `out/score_out.txt`
- `tables.py` → `out/tables.md`
- `explore_fit.py` → `out/explore_fit_out.txt`
- Scratch data (1-minute fetch, feature and score parquet files) was deleted after the run.

Educational only — not financial advice.
