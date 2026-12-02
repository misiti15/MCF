# STEADY_1201 ROUND 4 — daily-rank, balanced long/short book (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (bars, news). No secrets written. Locked block 2024-11-01..2025-02-28 never
requested, filtered at load, asserted absent in every script.

- **Pre-registration:** `PREREG.md` and `PREREG.sha256` (hashes of PREREG, `final.py`, `common.py`, `build.py`,
  `explore.py`, `out/models.pkl`, universe, sector map). Pushed as commit **3481035abc** before any CHECK or T2 row was
  built. Hashes re-verified before the single scoring run (`out/prereg_hash_check.txt`).
- **Configurations:** 754 this round, all on FIT (`out/configs_fit.jsonl`): 160 IC-scan cells, 225 monthly-IC cells,
  225 single-feature books, 12 first-look books and 132 walk-forward cells. 5 were registered and scored once.
  Cumulative count: about 3,068,227 → **about 3,068,981**.
- **Verdict: strict 0 / 5, SOLID 0 / 5. Every config loses on both CHECK and T2.**
- **Rule-change context:** these are bench simulations under today's cost rules over the whole window (LIVE-L / LIVE-P
  primary; LR8 2026 fee rates plus spread as the secondary). The LR8 rates went live on 2026-11-12, inside CHECK, and
  are applied uniformly here. No live ledger change (sizing, stops, filters, timing fixes, moves) touches these rows.

## Design
- **Universe:** 300 liquid stocks, plus context tickers:
  - SPY, QQQ, IWM, DIA and the 11 SPDR sector ETFs;
  - VXX, UVXY, TLT, GLD, HYG and UUP. Missing history was fetched by `fetch.py`, GET only.
- **Sector map:** derived from FIT-only residual correlation (`sectormap.py`); for example AAPL→XLK, JPM→XLF, XOM→XLE.
- **Decision times:** 10:00, 10:30, 11:30, 13:00 and 14:30.
- **Book:** K/2 longs and K/2 shorts, ranked separately, so the long/short split is 50/50 by construction. Each
  position holds to about 15:55, with a stop at 1.0 × ATR20.
- **Passive entry:** a limit at the decision-bar close. It counts as filled only if price trades through the limit by
  at least $0.01 within 10 minutes. Unfilled orders are no-trades.
- **Cost gate:** skip a trade when predicted cost exceeds 0.05R.
- **Features:** about 76 in total:
  - stock: prior-day, opening-range, intraday and same-time-of-day seasonality features;
  - context: sector, peer, breadth, VXX/UVXY, cross-asset and index state.

### Passive entry: what it buys
- **LIVE-P** is LIVE-L minus 75 % of the live-measured entry slippage above the 1 bp cushion.
  - The slippage is measured against the decision-bar close, which is the limit price, so it is the right reference.
  - The full derivation is in the `common.py` docstring.
  - The credit is about 0.02R at a 300 bps stop.
- **Adverse selection, measured on FIT:**
  - 12 % of long and 8 % of short passive orders do not fill.
  - The unfilled orders are the winners: market-entry gross was +0.098R for unfilled longs, against +0.015R for filled
    ones.
  - Filled passive longs gross 0.010R less than all market longs (stop 1.0×ATR).
- **Net effect:** the passive entry saves about 0.01R, not the 0.02R the cost credit suggests. It is real but small.
  At a 0.5×ATR stop it is roughly break-even.

## Results (scored once; CHECK 2025-10-01..2026-11-27, 289 sessions; T2 2023-01-03..2024-09-13, 424 sessions)

Full tables: `out/tables.md` and `out/results.json`. Trades: `out/trades.csv.gz`. Long/short split is 50/50 in every row.

| Config | Split | R/trade (LIVE) | t | Gross | Cost | LR8+spread R | Green days | Green weeks | Trades/day | R long / short |
|---|---|---|---|---|---|---|---|---|---|---|
| R4A HGB all features, 10/day over 5 times, P | CHECK | −0.039 | −4.0 | −0.003 | 0.036 | −0.026 | 38 % | 25 % | 9.2 | −0.036 / −0.041 |
| | T2 | −0.039 | −5.2 | −0.006 | 0.034 | −0.036 | 38 % | 26 % | 8.9 | −0.033 / −0.046 |
| R4B same model, 10/day at 10:30, P | CHECK | −0.029 | −2.8 | +0.007 | 0.037 | −0.017 | 40 % | 31 % | 9.3 | −0.034 / −0.025 |
| | T2 | −0.040 | −4.8 | −0.007 | 0.034 | −0.037 | 41 % | 33 % | 9.1 | −0.029 / −0.051 |
| R4C two net-R HGB models, 20/day, P | CHECK | −0.045 | −7.0 | −0.017 | 0.028 | −0.037 | 34 % | 25 % | 18.2 | −0.052 / −0.038 |
| | T2 | −0.044 | −9.3 | −0.016 | 0.029 | −0.042 | 27 % | 17 % | 17.7 | −0.033 / −0.056 |
| R4D ridge on 13 FIT-stable features, 11:30, P | CHECK | −0.056 | −6.3 | −0.019 | 0.038 | −0.043 | 33 % | 16 % | 9.1 | −0.063 / −0.049 |
| | T2 | −0.033 | −5.0 | +0.002 | 0.034 | −0.029 | 39 % | 25 % | 8.9 | −0.021 / −0.044 |
| R4E HGB stock-only, 10/day, market entry | CHECK | −0.031 | −4.5 | +0.007 | 0.038 | −0.019 | 40 % | 25 % | 10.0 | −0.038 / −0.025 |
| | T2 | −0.036 | −6.1 | +0.002 | 0.038 | −0.031 | 35 % | 21 % | 10.0 | −0.031 / −0.041 |

- **Positive months:** 0-21 %.
- **Daily Sharpe:** −2.6 to −7.1.
- **Day types:** every config is negative on SPY up, down **and** flat days, in both splits.
  - Being balanced did remove the market-direction dependence: up, down and flat days lose about equally.
  - It could not create an edge.
- **Best-day share:** undefined, because total R is negative everywhere.

### Per-criterion misses
- **Strict:** every config misses 6 or 7 of the 7 bars on each split. The only bar met is "beats random p95", in 6 of
  10 cells. That bar is met only because the random books (−0.041 to −0.052R) ignore the cost ranking and so pay
  more. The models pick cheaper names; they do not call direction better.
- **SOLID:** every config misses all 5 criteria on both splits.

### Closest candidates
| Config | Result | Strict misses (both splits) |
|---|---|---|
| R4B, 10:30 | CHECK −0.029R, gross +0.007, 40 % green days; T2 −0.040R | t, green days (−20 pt), green weeks (−39 pt), months, up/down/flat, best-day share; T2 also loses to random |
| R4E, market entry | CHECK −0.031R; T2 −0.036R | same |
| R4D, the FIT walk-forward leader (−0.005R) | Worst on CHECK, −0.056R | all 7 |

The FIT ranking of the five configs did not survive out of sample.

## What the model used (`out/importance.txt`)
- **HGB permutation importance:**
  1. atr_pct (cost per R again, as in round 1)
  2. cross-sectional 5-day return rank
  3. opening-range width
  4. gap rank
  5. sector 30-minute return
  6. 1- and 2-day returns
  7. relative volume
  8. same-time-of-day seasonality
  9. QQQ state
- **Ridge at 11:30 (standardised coefficients):**
  - rs_sec_30: +0.043
  - at_hi: −0.034
  - rs_peer_30: −0.023
  - or_w: −0.020
  - intr1: +0.019
- **FIT IC scan:** the only feature with a stable monthly sign (7 of 8 FIT months) and |t| > 3 was the 14:30 reversal
  of 30-minute return against the stock's sector (rank IC −0.036, t −4.2).
  - Its expected top-vs-bottom spread over the 85-minute hold is about 3-4 bps.
  - The cost is 8-15 bps.
- **Walk-forward on FIT:** out-of-fold rank IC was −0.011 to +0.004 for every model, so the stock-level relationships
  do not persist even month to month.

## Self-check
- **Lookahead:**
  - Features use bars up to and including the decision bar.
  - Prior-day features use only prior sessions in the same contiguous segment, so no ATR or return spans the locked
    gap. The first 10 sessions of each segment are dropped.
  - Same-time seasonality and relative volume use prior days only.
  - The VXX level uses the prior close against the 20-day mean of prior closes.
  - Context and breadth are taken at the same minute.
  - Entries start at the next minute.
  - SPY day type is used only to split results.
- **Overlap:** one position per symbol per day. Labels never cross a day. t-stats are computed on daily sums (days
  with no trade count as 0).
- **Survivorship:**
  - The universe was chosen on FIT liquidity among names present in both caches. This flatters T2, and T2 still loses.
  - 18 names lack T2-era bars.
- **Fill realism:**
  - The passive fills are conservative: the price must trade through the limit, there is no queue credit, and a stop
    touched in the fill minute counts as hit.
  - The LIVE-P credit carries a 25 % haircut. The market-entry config (R4E) loses about the same.
  - Real 2023-24 spreads may differ from the 2026 live calibration.
- **Multiple testing / deflated Sharpe:**
  - Every t is negative, so deflation is moot.
  - For reference, the expected maximum null t over about 3.07M trials is about 5.5.
- **Data:**
  - NYSE half days are dropped.
  - The 2026-11-05..11-27 tail and the cross-asset history were fetched to scratch, used, then deleted. Only scripts
    and small outputs are committed.

## Forward news logger (new)
`research/steady_1201/newslog/log_news.py`
- Fetches one ET day of Alpaca headlines (GET, no article content) for the 300 stocks and 21 context ETFs.
- Appends new ones, de-duplicated by id, to `research/steady_1201/newslog/data/news_YYYY-MM-DD.csv`.
- Columns: `id`, `created_at`, `updated_at`, `fetched_at`, `source`, `author`, `symbols`, `headline`, `url`.
- Safe to re-run; an optional date argument backfills one day.
- The first file, 2026-12-01, has 302 headlines.

Command (run from the repo root; schedule after 16:30 ET, and optionally also pre-market):

    python research/steady_1201/newslog/log_news.py

## Round-5 suggestion
Five rounds now agree that public 1-minute price, volume and context features carry about 0 gross edge
cross-sectionally or directionally, while costs are 0.03-0.06R.

Round 5 should change the **information**, not the model:
1. **News/event-conditioned books, from the forward log.** Score them only on data logged after today, which gives a
   clean forward split. It needs 60+ sessions.
2. **Earnings-day and post-earnings drift names** as a separate daily-rank book. A real earnings calendar is needed.
3. **Liquidity-provision economics.** Measure the real spread capture of passive two-sided quotes on cheap, high-ATR
   $10-50 names with quote (not trade) data. This needs Alpaca quote GETs.

Keep the balanced daily-rank harness (`common.book`, `control`, `dstats`): it is the right test bed for "any market".

## Files
- **Scripts:**
  - `universe.py`, `sectormap.py`, `fetch.py`, `build.py`
  - `common.py` (costs, book, statistics)
  - `ic_scan.py`, `ic_month.py`, `feat_books.py`, `quick_books_fit.py`, `explore.py` (FIT only)
  - `final.py` (train / score), `tables.py`
- **Outputs (`out/`):**
  - `universe.json`, `sectormap.json`, `models.pkl`
  - `configs_fit.jsonl`
  - `ic_*`, `feat_books_*`, `explore_*.txt`
  - `score_log.txt`, `results.json`, `tables.md`, `trades.csv.gz`, `importance.txt`, `prereg_hash_check.txt`

Educational only — not financial advice.
