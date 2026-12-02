# STEADY-1201 round 2: market-neutral residual setups (stock vs sector ETF × β)

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change, and no
orders. Alpaca was used for GET market data only (1-minute SIP bars, 2026-11-05..11-27). No secrets were written. The
locked block 2024-11-01..2025-02-28 is dropped in the loader and asserted absent in every table.

- **Pre-registration:** `PREREG.md` and `finalists.json` (sha256 in `PREREG.sha256`), pushed as commit 24e5faccc0
  before any CHECK or T2 number was computed. Each finalist was scored once (`score.py` → `out/results.json`,
  `out/score_log.txt`, `out/misses.md`).
- **Configs:** this round evaluated 3,058,020 on FIT. Cumulative ≈ 10,175 → **≈ 3,068,195**. No post-hoc configs were
  scored on CHECK or T2.
- **Clean passes: 0 of 7. Near tier: 0. "Positive" tier: 0.** Every finalist is negative on both CHECK and T2. All are
  below the random-entry control, and most are below the random-side control. The deflated Sharpe is 0.000.
- **Rule-change context:** these are bench simulations under today's cost rules (LIVE-L cells; LR8 2026 fee rates).
  - No live ledger change (sizing, stops, filters, timing, moves) touches these rows, because nothing here runs live.
  - The LR8 live cost model (effective 2026-11-12) falls inside CHECK. It is applied uniformly here as the secondary
    figure.

## Verdict against the pass bar (LIVE-L, both legs)

| ID | Rule (short) | CHECK: R/trade · t · green days · green weeks · trades/day | T2: R/trade · t · green days · green weeks · trades/day | Gross bps FIT → CHECK / T2 |
|---|---|---|---|---|
| N1 | X cont, \|R\|/σD ≥ 1 at 11:00/11:30, vol ≥ 1.2×, group A, breadth opposed, k3, to close | −0.137 · −2.54 · 40% · 41% · 2.3 | −0.203 · −5.24 · 35% · 26% · 2.2 | +73 → +5 / −10 |
| N2 | same, SPY-opposed | −0.110 · −2.19 · 42% · 40% · 2.5 | −0.234 · −6.33 · 33% · 18% · 2.2 | +72 → +6 / −11 |
| N3 | N2 with k6 | −0.081 · −2.87 · 41% · 37% · 2.4 | −0.139 · −6.81 · 32% · 20% · 2.2 | +82 → +5 / −10 |
| N4 | N2 at 10:30/11:00/11:30 | −0.137 · −2.53 · 44% · 37% · 2.7 | −0.229 · −5.95 · 35% · 22% · 2.4 | +68 → −4 / −9 |
| N5 | E cont, open-anchored z crosses 2.5, gap aligned, group A, breadth opposed, k1.5, T60 | −0.211 · −2.60 · 37% · 31% · 2.8 | −0.221 · −3.90 · 39% · 31% · 2.2 | +43 → +3 / +2 |
| N6 | E cont, 60-minute z crosses 2.5 (10:30-14:00), gap aligned, breadth opposed, R² < 0.4, k3, T90 | −0.156 · −4.13 · 35% · 30% · 2.5 | −0.198 · −5.24 · 34% · 26% · 2.0 | +44 → −5 / −2 |
| N7 | E rev, 60-minute z crosses 3.5 (10:30-14:00), vol ≥ 1.5×, low VIX regime, group A, k1.5, T60 | −0.258 · −4.14 · 34% · 17% · 3.5 | −0.272 · −6.24 · 33% · 21% · 3.2 | +30 → −13 / −1 |

- **Misses:** each finalist misses every criterion on both splits: R and t, green days, weeks and months, all three
  SPY day types, and both controls. Best-day share is n/a because the total is ≤ 0. The full per-criterion table is in
  `out/misses.md`.
- **LR8 + quoted spread** (secondary): CHECK −0.048 (N3) to −0.300R. It is negative everywhere.
- **Self-checks:** overlap violations = 0 for every finalist and split.

## What the data says (and does not)
1. **Two legs cost too much for a residual edge.**
   - A pair round trip under LIVE-L costs 22-53 bps of stock notional, about 0.13-0.20R at the stop widths tested.
   - The ETF leg is about half of that. LIVE-L's fixed term is 6-8 bps per leg, even for an ETF.
   - Netting the ETF legs across simultaneous trades in the book (`scan6`) removed little. Opposite-side entries on the
     same ETF in the same minute are rare.
2. **The unconditional residual signal has a gross of about zero.**
   - FIT, reversion or continuation at 15/30/60-minute and open-anchored z of 2.5-3.5, with 30-90 minute holds: −3 to
     +3 bps (`scan1`).
   - Day-scale residual (since the open, in units of daily σ) held to the close: −2 to +2 bps unconditionally. Large
     moves (|R|/σD ≥ 2.5) continue by +20-40 bps in FIT (`scan3`/`scan4`), still below the 29-41 bps pair cost.
   - Overnight-gap reversal (tug-of-war): +4-8 bps (`scan5`).
3. **Every 30-80 bp gross found by filtering on FIT was a selection effect.**
   - The best structures, high-volatility names whose residual runs against the market on rising volume, gave +43 to
     +82 bps gross in FIT. They fell to −13..+6 bps on CHECK and T2.
   - Their FIT neighbourhood was already fragile: dropping any one filter turned it negative (`out/scan7_neighbourhood_fit.csv`).
   - At about 3 million configs, the in-sample t-stats of 2.0-2.4 were what chance alone produces.
4. **The pass bar was out of reach even in-sample.** The best FIT green-day rate was 59% (N3). 60% green days needs a
   daily Sharpe of about 0.25 (about 4 annualised). The FIT optimum reached about 0.23 daily before deflation.

## Self-check
- **Lookahead.** All of these come only from data before the session (or before the month):
  - universe: the prior 60 sessions;
  - hedge ETF: R² over the prior 40 sessions;
  - β, σ1 and σD: the prior 20 sessions;
  - volume profile: the prior 20 sessions;
  - realised-vol regime: the prior 20 and 250 sessions.

  Intraday features use only minutes ≤ t. The fill is at the open of t+1. The SPY day type (close-to-close) is used
  only for scoring.
- **Optimistic choices** (all would make results *better*, and they still fail):
  - Exits are monitored on minute closes, not intrabar.
  - The ETF borrow cost is ignored.
- **Overlap:** one position per stock at a time, verified (0 violations). Different stocks on the same ETF can be open
  together; their hedges simply add up.
- **Survivorship.** The symbol pool is the 2026-built cache:
  - 469 names have T2 bars, so T2 universes are drawn from names that survived to 2026.
  - That bias favours the long side of momentum names, so it cannot explain a uniform failure.
- **Multiple testing.** Deflated Sharpe uses N = 3.07M raw trials: FIT DSR ≤ 0.0015, CHECK and T2 0.000. The configs
  are heavily correlated, so the effective N is far smaller. But the out-of-sample signs settle it either way.

## Round-3 suggestion
- **Market-neutral minute-scale residuals are closed.** Their gross is about 0 out of sample, against a two-leg cost of
  at least 22 bps. No filter set survives.
- **What remains open:**
  1. **One leg, cheapest vehicle, longer intraday hold.**
     - Run signals on leveraged ETFs (cost 0.06-0.09R at 3 × ATR5), where the gross in bps per trade is largest
       relative to the cost.
     - Pre-register **≤ 20 configs**, so a real 0.1R edge cannot be lost among 3M lookalikes.
  2. **News-timestamped residual drift.**
     - FIT's best pattern (residual continuation against the market on volume) looks like news diffusion.
     - Test it only on stock-days with an Alpaca news headline (GET news API) before the signal, with a small fixed
       grid.
  3. **Passive (limit) entries on the stock leg.**
     - The LIVE-L target cells have a much lower fixed cost.
     - This needs quote data to model fill probability honestly.
- **Owner-level point:** the bar of 60% green days and 70% green weeks implies an annualised Sharpe of about 4. No family
  tested in rounds 1-2 gets near that after costs. Round 3 could also report how close each candidate comes to a
  Sharpe-2 tier, alongside the full bar.

## Files
| Area | Files |
|---|---|
| Data and inputs | `ncommon.py`, `mats.py`, `build_daily.py`, `univ.py` → `out/universe_monthly.csv`, `fetch_tail.py`, `prep.py` |
| Event tables | `gen_events.py` (family E, gitignored), `gen_fixed.py` (family X) |
| Library | `evlib.py` (costs, netting, statistics) |
| FIT scans and searches | `scan1-7.py`, `search.py`, `search2.py` → `out/search*_count_*.json`, `out/search2_top_*.csv` |
| Scoring | `score.py` → `out/results.json`, `misses.py` → `out/misses.md` |

Bulky intermediate tables (minute matrices, event parquet) stayed in scratch and are regenerated by the scripts.
