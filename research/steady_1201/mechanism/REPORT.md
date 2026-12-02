# STEADY-1201 / mechanism leg: cost map + mechanism-driven high-frequency candidates

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change. No orders.
Alpaca was used for GET market data only: 1-minute SIP bars for 31 ETFs (11-05..11-27) and for SPY/QQQ/IWM (2018-01..2022-09).
No secrets were written. The locked block 2024-11-01..2025-02-28 is dropped in `common.load` and asserted absent everywhere.

- **Pre-registration:** `PREREG.md` (sha256 in `PREREG.sha256`), pushed as commit 4d6e745322 before any candidate was scored.
- **Configs:** 14 pre-registered and 0 post-hoc. Cumulative count ≈ 10,161 → **≈ 10,175**. COSTMAP is descriptive and not counted.
- **Clean passes: 0 of 14.** No candidate comes close on both splits.
- **Closest:** M4 opening-drive (D1.0, 60 m). It is positive on CHECK only (+0.042R, t 0.87). It is negative on T2 (−0.121R, t −3.19).

**Changes to the scripts after the PREREG commit (rules unchanged).** `mech.py`: half days now come from a hard-coded NYSE 13:00 early-close list. The volume test failed because SIP extended-hours bars carry volume. This was found before any score was read. `score.py`: added the gross in bp (a display field).

**Rule-change context.** These are bench simulations under today's cost rules (LIVE-L, LR8 2026 fee rates, 15:55 flatten) over
the whole window. No live ledger change (sizing, stops, filters, moves) touches these rows. No candidate here runs live.

## (A) Cost map: headline (full tables in COSTMAP.md)
- **Data:** 1,132 names (price ≥ $5, median daily dollar volume ≥ $20M), using FIT-window medians. Spreads are the
  decision-time quotes in the live journals (`spreads.py`, 47k quotes, 10-06..12-01).
- **LIVE-L has a floor in R that no stop width removes.** Its b term (volatility-scaled slippage) is:
  - market exit: 0.014 ($5-20), 0.020 ($20-50), 0.039 ($50-100), 0.049 ($100+);
  - stop exit: higher still.
- **Result: 0 names reach ≤ 0.04R under LIVE-L at any width up to 3 × ATR5.** SPY, QQQ and IWM can never get there under
  LIVE-L. Getting there would take a stop of about 380 bps ($20-50 names) to 590-925 bps ($5-20 names).
- **At 3 × ATR5, LIVE-L costs (time exit):**

| Vehicle | LIVE-L cost at 3 × ATR5 |
|---|---|
| Index ETFs | 0.18-0.25R |
| Sector ETFs | about 0.21R |
| Leveraged ETFs | about 0.09R (SOXL 0.061, TQQQ 0.089) |
| $5-50 high-volatility names | best 0.055-0.065R |
| Large caps | 0.13-0.15R |

- **Under LR8 + the quoted spread, index ETFs are much cheaper:** SPY 0.088, QQQ 0.070, IWM 0.060 at 3 × ATR5.
  - LIVE-L was fitted on stock fills, so it probably over-charges SPY/QQQ/IWM.
  - That changes no verdict: no index config is positive under LR8 + spread on both splits.
- **Edge needed per trade.** Random entries in FIT show σ ≈ 0.71R per trade at 3 × ATR5 (1.65R at 1 × ATR5).
  - The binding rule is "green days ≥ 60%". It needs a daily Sharpe of 0.253, about **4.0 annualised**.
  - With independent trades (ρ = 0):

| Trades/day | Net needed | Gross needed at 0.04R cost |
|---|---|---|
| 10 | +0.057R | ≈ 0.10R |
| 20 | +0.040R | ≈ 0.08R |
| 40 | +0.028R | ≈ 0.07R |

  - At ρ = 0.1 the gross needed is 0.10-0.12R. At ρ = 0.3 it is ≈ 0.14-0.15R, whatever the trade count.
  - A same-direction SPY/QQQ/IWM book has ρ ≈ 0.8, so it behaves like about 1 trade a day.
  - In bps at a ~300 bp stop, a gross of 0.10R ≈ **30 bp per trade**.
- **Most promising zone for round 2:**
  - Leveraged ETFs (SOXL/SOXS, TQQQ/SQQQ, TNA, TECL, LABD, GDXU) plus about 30-40 high-volatility $10-60 names (SMR, HIMS,
    IONQ, OKLO, RKLB, ASTS, …; `lcz_names.txt`).
  - Stop ≥ 3 × ATR5 (≈ 180-400 bp), time exits, ≥ 8 spreads.
  - Cost there is 0.055-0.09R under LIVE-L and 0.03-0.06R under LR8 + spread.
  - Frequency: 10-40 trades a day across about 40 names.
  - Because these names are high-beta and correlated (ρ ≥ 0.2), a directional book needs about 0.14R gross.
  - A **market-neutral** book (pairs, or residual vs sector ETF) pushes ρ toward 0 and needs about 0.07-0.10R per pair.
    It also pays two legs of cost.

## (B) Mechanism results (LIVE-L, the pass bar; every metric and every miss is in `out/misses.md`)
Columns: net R/trade · day-clustered t · green days · green weeks · positive months.

| Config | CHECK | T2 | Gross CHECK / T2 | Verdict |
|---|---|---|---|---|
| M1 LETF-EOD 15:00, all days | −0.258 · −7.2 · 29% · 20% · 7% | −0.227 · −8.3 · 29% · 17% · 10% | +0.025 / +0.019 | fail |
| M1 15:00, \|r\| ≥ 1σ | −0.187 · −2.8 · 38% · 40% · 21% | −0.229 · −4.7 · 39% · 35% · 24% | +0.090 / +0.011 | fail |
| M1 15:30, all days | −0.324 · −11.7 · 24% · 8% · 0% | −0.285 · −13.4 · 23% · 5% · 5% | −0.029 / −0.039 | fail |
| M1 15:30, ≥ 1σ | −0.260 · −5.5 · 32% · 28% · 21% | −0.305 · −8.2 · 27% · 24% · 5% | +0.022 / −0.073 | fail |
| M2a first → last half-hour | −0.314 · −9.4 · 27% · 13% · 0% | −0.259 · −10.7 · 27% · 16% · 0% | +0.001 / −0.004 | fail |
| M2b r1 and r12 agree | −0.319 · −7.2 · 31% · 16% · 0% | −0.311 · −9.4 · 26% · 11% · 0% | 0.000 / −0.055 | fail |
| M3 VWAP calm, Z 1.5 | −0.215 · −9.3 · 19% · 17% · 0% | −0.247 · −16.3 · 10% · 6% · 0% | +0.032 / −0.005 | fail |
| M3 VWAP calm, Z 2.5 | −0.234 · −5.6 · 34% · 30% · 14% | −0.289 · −12.2 · 16% · 6% · 0% | +0.019 / −0.038 | fail |
| M4 drive 09:50, D0.5, 60 m | −0.031 · −1.1 · 44% · 47% · 50% | −0.091 · −4.0 · 38% · 28% · 24% | +0.034 / −0.013 | fail |
| M4 D0.5, hold to close | +0.002 · 0.05 · 45% · 42% · 57% | −0.059 · −1.9 · 41% · 35% · 19% | +0.071 / +0.023 | fail |
| **M4 D1.0, 60 m** | **+0.042 · 0.87 · 55% · 53% · 64%** | −0.121 · −3.2 · 41% · 33% · 19% | +0.103 / −0.052 | fail (CHECK-only) |
| M4 D1.0, hold to close | +0.028 · 0.46 · 50% · 50% · 64% | −0.079 · −1.5 · 40% · 36% · 29% | +0.093 / −0.006 | fail |
| M5 $5-strike pin, all days | −0.288 · −8.3 · 36% · 12% · 7% | −0.194 · −5.0 · 48% · 28% · 19% | −0.033 / +0.028 | fail |
| M5 pin, monthly OPEX | −0.195 · −1.8 · 17% · 17% · 17% (n 20) | −0.082 · −0.5 · 59% · 59% · 59% (n 24) | +0.035 / +0.118 | fail (tiny n) |

Read-outs (optimistic where the data allows, honest about size):
- **M1 (LETF-EOD).** At 15:00 the direction is real but small.
  - Gross is positive in EARLY, T2 and CHECK (+0.02..+0.04R, about 1-3 bp).
  - The random-side control puts it at the 90-99th percentile (EARLY 99, T2 93, CHECK 90).
  - But the cost is about 2.6 bp even under LR8 + spread, so it never clears costs.
  - Starting at 15:30 is negative. That fits the literature, which finds the flow has shrunk relative to volume
    (Ivanov & Lenkey).
- **M2 (Gao et al.).** The predictor is dead: gross ≈ 0 in every split from 2018 on. This confirms the exploration's
  finding.
- **M3 (VWAP reversion on calm days).** Gross ≈ 0. The calm-day filter does not create reversion in index ETFs.
- **M4 (opening drive).** This is the only family with a gross of 20-40 bp per trade at a low cost (0.06R).
  - It is a 2025-26 (CHECK/FIT) momentum-name effect.
  - In T2 the same rule loses, and in EARLY it is negative on thin data. So it depends on the regime, which fails the
    "any market" requirement.
- **M5 (pinning).** No consistent pull toward the $5 strikes. Without historical OI, the $5 grid is a weak proxy.

## Further mechanism ideas for round 2 (structural cause; data each needs)
1. **Market-neutral residual reversion inside sectors.** Trade a stock's 30-120 min residual vs its sector ETF
   (XLK/SMH/XBI/KRE …), or a pair of close peers.
   - *Cause:* temporary liquidity demand on one name. Arbitrageurs trading the ETF against its holdings pull it back.
   - *Why it fits:* it is market-neutral, so ρ across trades is low. That is the only way the green-day math works at
     moderate gross.
   - *Data:* the existing 1-minute caches. Cost both legs (about 2× LIVE-L).
2. **ETF → holdings lead-lag (creation/redemption arbitrage).** SPY/QQQ/XLK/SMH moves lead their top holdings (and the
   reverse) by 1-5 minutes.
   - *Data:* 1-minute bars, which are too coarse. Alpaca's historical trades endpoint gives second-level timing (GET),
     but only for a few names.
3. **MOC imbalance flow (15:50 publication).**
   - *Cause:* forced closing-auction demand.
   - *Data:* NYSE/Nasdaq imbalance feeds (NOII). Not in Alpaca, so a paid feed is needed. A weak proxy is the closing
     auction print vs the 15:50 price.
4. **Gamma-regime switch.** When dealers' net gamma is positive, intraday moves mean-revert. When it is negative, they
   trend (Baltussen et al. 2021).
   - *Use:* switch M1/M3 on the sign of gamma, instead of running them unconditionally.
   - *Data:* daily SPX/SPY open-interest history by strike (CBOE/ORATS; Alpaca has no OI history). It could be logged
     forward from Alpaca snapshots starting now.
5. **Index-rebalance and quarter-end flows** (Russell reconstitution, S&P adds, month-end pension rebalancing).
   - *Cause:* known, forced, dated flow.
   - *Fit:* low frequency (a few days a year), so it can only be a supplement to a daily book.
   - *Data:* index-change lists, plus the existing bars. MEREB1 (scout_1127) is already the month-end shadow.

## Files
`PREREG.md`, `fetch_bars.py`, `spreads.py` → `spreads_by_symbol.csv`, `costmap.py` → `out/costmap_symbols.csv` /
`out/costmap_random_draws.csv.gz`, `breakeven.py` → `COSTMAP.md`, `lcz.py` → `lcz_names.txt`, `mech.py` →
`out/trades_M*.parquet` (gitignored; regenerate with `mech.py`), `score.py` → `out/results.json`, `out_score_*.txt`, `misses.py` → `out/misses.md`.
