# STEADY-1201 round 3: leveraged-ETF single-leg setups (A) and news-timed drift (B)

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change; no
orders. Alpaca GET only (1-minute SIP bars, news API). No secrets written. Locked block 2024-11-01..2025-02-28 never
requested, dropped in the loader and asserted absent in every table.

- **Pre-registration:** `PREREG.md` + `finalists.json` (sha256 of PREREG, finalists, `sigs.py`, `ev3.py`, `score.py` in
  `PREREG.sha256`), pushed as commit **714e7226b9** before any CHECK / T2 / B-HOLD number existed. Hashes re-verified
  before the single scoring run (`out/score_log.txt`).
- **Configs:** 32 this round, all on FIT (A) or B-FIT (B), each logged in `out/configs_fit.jsonl`; 9 finalists scored
  once; 0 post-hoc configs. Cumulative ≈ 3,068,195 → **≈ 3,068,227**.
- **Verdict: strict pass 0 / 9. SOLID 0 / 9.** Nothing here is a steady setup.
- **Rule-change context:** bench simulations under today's cost rules for the whole window (LIVE-L primary; LR8 2026 fee
  rates, which went live 2026-11-12 inside CHECK / B-HOLD, applied uniformly as the secondary). No live ledger change
  (sizing, stops, filters, timing fixes, moves) touches these rows; nothing here runs live.

## Data facts that shaped the round
- **News history for this account begins 2026-04-29.** Probes back to 2022 return nothing earlier, so **T2 (2023-24) and
  FIT have zero news coverage**. B was split B-FIT 2026-04-29..07-31 (63 sessions) / B-HOLD 2026-08-01..11-27
  (83 sessions, part of CHECK, never used by A). B cannot meet a two-split bar by construction. Coverage inside the window
  is good: 4,129 headlines 07:00-11:00 ET on the 80-name point-in-time universe, 3,240 first-per-stock-day events,
  126 names (single source `fiscal.ai`).
- All 16 leveraged vehicles have bars on all 963 sessions. Missing ones (TECS, LABU, FAS, FAZ, DUST; VXX before 2024-09;
  the 11-05..11-27 tail) were fetched by `fetch.py` to scratch.

## Results (LIVE-L net R/trade · day-clustered t · green days · green weeks · positive months · annualised daily Sharpe)

| ID | Rule | CHECK | T2 (B: B-HOLD) | Gross R CHECK / T2 |
|---|---|---|---|---|
| A20 | drive 09:30→09:50 ≥ 0.5σ + VWAP + breadth + VXX slope, to close | +0.057 · 0.53 · 46% · 47% · 43% · 0.85 | −0.119 · −1.51 · 38% · 37% · 24% · −2.05 | +0.117 / −0.052 |
| A16 | drive ≥ 0.5σ + VWAP + breadth, to close | +0.011 · 0.14 · 42% · 41% · 43% · 0.18 | −0.099 · −1.67 · 41% · 39% · 33% · −1.78 | +0.073 / −0.032 |
| A11 | opening drive D0.5, to close (fresh prereg) | −0.024 · −0.41 · 44% · 41% · 36% · −0.46 | −0.078 · −1.83 · 44% · 42% · 29% · −1.66 | +0.039 / −0.013 |
| A10 | opening drive D1.0, to close | **+0.176 · 0.90 · 52% · 52% · 62% · 2.20** | −0.018 · −0.16 · 43% · 46% · 44% · −0.39 | +0.234 / +0.044 |
| A09 | opening drive D1.0, 60 m (exact M4 analog) | +0.111 · 0.83 · 45% · 48% · 54% · 2.03 | −0.040 · −0.66 · 50% · 51% · 50% · −1.62 | +0.168 / +0.018 |
| A17 | 5/15/60 EMA slopes + VWAP + ORB30 + breadth + VXX @11:00, to close | −0.092 · −1.17 · 40% · 38% · 29% · −1.77 | −0.089 · −1.77 · 42% · 39% · 29% · −2.11 | −0.029 / −0.022 |
| B12 | pre-market news, W15 react ≥ 1σ + rvol ≥ 2 + VWAP + CLV, 180 m | — | +0.002 · 0.03 · 54% · 50% · 50% · 0.07 (best day 1176% of total) | +0.060 (B-HOLD) |
| B10 | B12, 120 m | — | −0.065 · −0.85 · 49% · 36% · 25% · −2.28 | −0.009 |
| B09 | any 07-11 news, same four indicators, 180 m | — | +0.017 · 0.19 · 54% · 57% · 50% · 0.50 | +0.073 |

Trades/day: A drive configs 1.2-2.3, A17 3.3, B 1.4. Costs (LIVE-L) 0.057-0.067R at k = 5 (as the cost map predicted).
LR8 + spread is ~0.02-0.04R kinder and flips no verdict. Per-criterion misses for both tiers: `out/misses.md`.

### Closest candidates and what they miss
- **A10 (drive D1.0 to close):** best CHECK row. Sharpe 2.2 (meets SOLID's 1.5) and positive months 62%. But t = 0.90
  on 49 trades, green days 52%, green weeks 52%, SPY up and flat days negative (all the profit is on down days), and the
  best day is ≈ 100% of the total. On T2 it is −0.018R (gross +0.044 < cost 0.062). It misses every strict criterion on
  T2 and all but the controls on CHECK.
- **A09 (drive D1.0, 60 m):** CHECK +0.111 (Sharpe 2.0, t 0.83) and T2 −0.040. Same pattern.
- **A20:** CHECK +0.057 (gross +0.117) but below the random-side 95th percentile (90.6th) and green days 46%; T2 −0.119.
- **B09 / B12:** gross +0.06-0.07R on B-HOLD, net ≈ 0 after 0.057R cost; no T2 exists.

## What the data says
1. **The opening drive is still a CHECK-era (2025-26) effect on leveraged ETFs too.** Gross is +0.04..+0.23R on CHECK
   and −0.05..+0.04R on T2 for every drive variant, matching round 1's M4 on single names. In FIT it was earned almost
   entirely in 2025-04/05 (tariff shock). It is regime-dependent and fails "any market".
2. **Multi-indicator trend agreement on the underlying (A01-A05, A17, A19) has ≈ 0 or negative gross.** Requiring 4-5
   indicators to agree on SMH/QQQ/IWM/XLK/XBI/XLF/GDX/SPY at 10:30-11:00 and holding to the close does not beat a coin
   flip; breadth-thrust momentum (A19) was negative in every FIT fold. Index-level intraday trend is efficiently priced.
3. **Cheap vehicles fixed the cost side, not the edge side.** At k = 5 the LETF cost is 0.06R as planned; the required
   daily Sharpe of ~4 (60% green days) needs ≥ 0.10-0.15R gross at 1-3 correlated trades/day. No rule produced that out
   of sample.
4. **News drift (B):** gross +0.06-0.07R on B-HOLD for 180-minute holds, too small after cost, ~1.4 trades/day, and
   carried by single days (B12's best day > total). Shorter holds (60-120 m) were flat or negative.

## Self-check
- **Lookahead:** indicators read only bars that closed before the decision minute (`at(..., m)` reads bar m−1); entries at
  the OPEN of minute m; ATR5 is stamped at the END of its 5-minute bar; σ20, prior-day CLV from earlier sessions; B
  universe from the prior 60 sessions; news must be published before the reaction window opens. SPY day type is used only
  for scoring.
- **Overlap:** one position per family (A) / stock (B) per session; violations = 0 in every split.
- **Survivorship / reverse splits:** all 16 vehicles are still listed (selection on survival is weak because the signal is on
  the underlying). Bear funds' split-adjusted T2 prices are huge (SOXS median $17k), which puts them in LIVE-L's $100+
  bucket; re-costing T2 at each vehicle's CHECK-era price changes net R by ≤ 0.003R (`sens_split.py`,
  `out/sens_split.txt`). Gross is unaffected (ratios). B's universe is point-in-time but drawn from the 2026 cache.
- **Multiple testing:** deflated Sharpe at N = 32 (this round): best 0.055 (A09 CHECK); at N = 3.07M: 0.000 everywhere.
  Even un-deflated, no finalist has t ≥ 1 on any holdout.
- **Optimistic choices** (would flatter results; still fail): exits on 1-minute bars, no borrow/financing, LETF decay
  only via actual prices.

## Round-4 suggestion
Stop searching index/sector direction at 1-4 h horizons; three rounds put its gross at ≈ 0 outside 2025-26. The only
repeatable positive gross seen across rounds is **event-driven single-name drift** (news / earnings), and its test is
blocked by data, not by cost: (1) start a forward news + bar logger now (Alpaca news history only starts 2026-04-29) or
license historical headlines (Benzinga) so a T2 exists; (2) meanwhile treat B09/B12 as a **paper-shadow** with the
rules frozen here (~1.4 trades/day) and judge after ≥ 120 sessions; (3) if the owner wants a green-most-days book, it
must combine many low-correlation event trades per day (≥ 15) — a single index-direction leg cannot reach a daily
Sharpe of 4.

## Files
`fetch.py`, `fetch_news.py` (data, scratch only) · `c3.py` (loader, lists) · `build_a.py`, `build_b.py` (decision tables) ·
`sigs.py` (indicators + all 32 configs) · `ev3.py` (trades, costs, stats, control) · `search.py` (FIT) · `score.py`
(one-shot) · `misses.py` → `out/misses.md` · `sens_split.py` → `out/sens_split.txt` · `out/configs_fit.jsonl`,
`out/results.json`, `out/score_log.txt`.
