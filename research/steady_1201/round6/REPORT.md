# STEADY_1201 ROUND 6 — order flow from Alpaca SIP trades + quotes (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (stock trades, quotes, daily bars). No secrets written. The locked block
2024-11-01..2025-02-28 was never requested; this is asserted in the fetcher and at every load. Round 5
(`round5/`) was not touched.

- **Pre-registration:** `PREREG.md` and `PREREG.sha256` were pushed as commit **eba43c531c** before any CHECK or T2
  panel was built. The hashes were re-verified just before the single scoring run (`out/prereg_hash_check.txt`, all
  OK).
- **Verdict: strict 0 / 5, SOLID 0 / 5. All five configs lose on CHECK and on T2.** They also lose on FIT in
  sample.
- **Key diagnostic:** order flow does have a real gross edge, but only at 1-2 minutes, and it is about 8 times
  smaller than the spread. At the 5-60 minute holds MCF can execute, the gross edge is indistinguishable from 0.
- **Configurations:** 254 this round:
  - 123 strategy cells;
  - 90 diagnostic IC cells;
  - 36 conditional cells;
  - 5 frozen configs.

  The cumulative count goes from about 3,068,981 to **about 3,069,235**.
- **Rule-change context:** these are bench simulations under today's cost rules, applied uniformly over each
  window. LR8 fee rates went live on 2026-11-12, inside CHECK, and are applied to every day here. No live ledger
  change (sizing, stops, filters, timing fixes or moves) touches these rows.

## Data coverage (`out/coverage.json`, `out/universe.json`, `out/days.json`)

### What the feed has
- SIP trades and NBBO quotes go back at least to 2016-01-05. They were probed on 2016-01-05, 2018-06-05,
  2020-03-02 and 2023-01-04, so all three splits are fully covered.
- Rate limit: 10,000 requests per minute.

### Sample
- 40 random full sessions per split, seed 6, half days excluded:
  - FIT: 40 of 169 sessions;
  - CHECK: 40 of 288;
  - T2: 40 of 435.
- Universe: 30 stocks plus SPY and QQQ, chosen point-in-time per split from the 60 sessions before the split
  starts:
  - top 80 by dollar volume with price ≥ $20;
  - then the 30 with the tightest quoted spread.

### Coverage
3,840 of 3,840 symbol-days were fetched. Under 0.001 % of minutes had no quote update.

| Split | NBBO updates | Trades | Stock median quotes / trades per day | SPY quotes per day | Stock median spread |
|---|---|---|---|---|---|
| FIT | 852 M | 354 M | 232 k / 130 k | 3.39 M | 1.87 bps |
| CHECK | 972 M | 524 M | 287 k / 218 k | 3.68 M | 2.11 bps |
| T2 | 964 M | 278 M | 302 k / 110 k | 3.70 M | 1.57 bps |

### Processing
- About 3.9 billion raw records were reduced on the fly to 390 one-minute rows per symbol-day, and the raw data
  was discarded.
- The peak scratch footprint was about 0.3 GB, under the 1.2 GB limit.

## Method
- **Features:**
  - OFI over 1, 5 and 15 minutes (Cont, Kukanov & Stoikov), depth-normalised;
  - trade-sign imbalance (Lee-Ready against the prior quote) over 1, 5 and 15 minutes;
  - NBBO size imbalance;
  - microprice minus mid, as a fraction of the spread;
  - spread state;
  - volume burst;
  - SPY and QQQ OFI;
  - 5- and 15-minute mid returns.
- **Timing:**
  - The decision is taken at the close of a minute, from events in that minute or earlier.
  - Entry is at the NBBO 1 s into the next minute: buy at the ask, sell at the bid.
  - Exit is at the NBBO 1 s into minute entry + h.
- **Cost:** the spread is paid at the real quotes, plus the LIVE-L non-spread part.
  - LIVE-L's `a` term (its spread/fees part) is dropped, so the spread is not counted twice.
  - Kept: the volatility-scaled `b × w`, 1 bp entry cushion, max(1 bp, $0.01) exit, SEC/TAF/CAT fees, and
    1.2 bp borrow on shorts.
  - The "spread + LR8" column drops `b × w`.
- **Process:** iteration on FIT only, with an expanding monthly walk-forward. Two passes were run: `explore.py`
  (ridge/HGB) and `explore2.py`. The families tried:
  - pooled ridge;
  - cross-sectional balanced books;
  - SPY/QQQ on their own flow;
  - bracket exits.

  The best walk-forward cell was +0.019 R, t 0.24, on 173 trades: noise. Every other cell was negative.

## Gross edge vs cost by hold (pre-registered diagnostic, sign-aligned, bps; `out/tables.md`)
Top-vs-bottom decile of NBBO size imbalance (qimb), the strongest raw signal:

| Hold | FIT gross (t) | CHECK gross (t) | T2 gross (t) | Spread paid (F / C / T2) | Non-spread cost |
|---|---|---|---|---|---|
| 1 min* | +0.27 (7.2) | +0.05 (1.4) | +0.21 (9.1) | 2.3 / 3.2 / 1.7 | 3.8 |
| 2 min* | +0.23 (5.3) | +0.05 (0.8) | +0.18 (6.2) | 2.3 / 3.2 / 1.7 | 4.0 |
| 5 min | +0.22 (3.2) | +0.06 (0.6) | +0.08 (1.3) | 2.3 / 3.2 / 1.7 | 4.4-4.7 |
| 15 min | +0.12 (1.0) | −0.11 (−0.9) | +0.15 (1.2) | 2.2 / 3.2 / 1.7 | 5.3-6.0 |
| 30 min | −0.05 | +0.03 | +0.22 (1.0) | 2.2 / 3.1 / 1.7 | 6.1-7.3 |
| 60 min | +0.02 | +0.23 (0.4) | +0.17 (0.6) | 2.2 / 3.0 / 1.6 | 7.3-9.1 |

\* Not executable by MCF; included only to show where the edge lives.

- The R6A model's top-2 % predictions gross −0.3 to +1.3 bps, with |t| < 2 out of sample at every hold.
- In FIT the daily rank IC of qimb at 1 minute is 0.027 (t 13). It halves by 5 minutes and is gone by 15.
- This matches the literature. Quote imbalance predicts the next tick, and the edge is worth about 0.2-0.3 bps,
  against a 1.7-3.2 bps round-trip spread.
- Post hoc, information only:
  - In CHECK the edge survives only when the spread is 1 cent (+0.21 bps).
  - Only 21 % of CHECK's extreme-imbalance rows are 1-cent states, against 46-57 % in FIT and T2, because the CHECK
    universe is higher-priced.

## Results (scored once; 40 sessions per split; full table in `out/tables.md`)
| Config | Split | n | R/trade | t | Gross bps | Spread bps | Non-spread bps | Net bps | Green days / weeks / months | Up / down / flat R |
|---|---|---|---|---|---|---|---|---|---|---|
| R6A ridge flow7, 30 min, q99.5 | CHECK | 312 | −0.154 | −4.7 | −4.1 | 4.5 | 10.9 | −19.5 | 22 / 17 / 8 % | −0.13 / −0.22 / −0.14 |
| | T2 | 354 | −0.157 | −4.3 | −1.1 | 2.4 | 7.9 | −11.4 | 25 / 28 / 26 % | −0.22 / −0.10 / −0.16 |
| R6B ridge flowret9, 60 min, q98 | CHECK | 1319 | −0.089 | −4.8 | −1.3 | 3.8 | 12.2 | −17.3 | 25 / 27 / 15 % | −0.06 / −0.14 / −0.08 |
| | T2 | 1560 | −0.044 | −1.2 | +5.9 | 2.0 | 8.7 | −4.8 | 32 / 28 / 26 % | −0.02 / −0.13 / +0.03 |
| R6C SPY+QQQ own flow, 60 min, q90 | CHECK | 304 | −0.140 | −3.6 | −3.2 | 0.3 | 5.7 | −9.1 | 18 / 20 / 0 % | +0.01 / −0.23 / −0.20 |
| | T2 | 324 | −0.138 | −3.9 | −1.4 | 0.3 | 5.6 | −7.4 | 35 / 31 / 16 % | −0.10 / −0.27 / −0.04 |
| R6D balanced cross-sectional, 60 min, 3+3 every 15 min | CHECK | 2879 | −0.098 | −10.9 | −0.6 | 3.6 | 10.4 | −14.6 | 2 / 3 / 0 % | all negative |
| | T2 | 2811 | −0.109 | −14.8 | −0.7 | 1.8 | 8.0 | −10.5 | 2 / 0 / 0 % | all negative |
| R6E raw qimb ≥ ±0.6, 5 min | CHECK | 34030 | −0.248 | −51.1 | +0.02 | 3.2 | 4.8 | −7.9 | 0 / 0 / 0 % | all negative |
| | T2 | 34388 | −0.257 | −47.0 | +0.17 | 1.7 | 4.3 | −5.8 | 0 / 0 / 0 % | all negative |

- **Long and short:** both sides lose in every cell.
  - Long share is 44-65 %.
  - R6D (50/50 by construction) loses equally on up, down and flat days.
- **Best-day share:** undefined, because total R is negative everywhere.
- **Deflated Sharpe:** 0.000 for every cell, because every daily Sharpe is negative. For reference, the expected
  maximum null daily SR over about 3.07 M trials with 40 days is 0.80 (t ≈ 5.1).

### Per-criterion misses
- **Strict:** every config misses all 7 bars on both splits. The one exception is "beats random p95", which R6B
  and R6E meet on T2 only. Their losses are smaller than the random-direction control, but still negative.
- **SOLID:** every config misses all 4 bars on both splits.

## Closest candidates and what they miss
| Config | Result | What it misses |
|---|---|---|
| R6B, T2 | Gross +5.9 bps against 10.7 bps of total cost; −0.044 R, t −1.2 | On CHECK the gross turns −1.3 bps. Needs about 2× the gross to break even. Misses green days by 28 pt and green weeks by 42 pt. |
| R6B "spread + LR8" view, T2 | +1.0 bps net | Without the volatility-scaled slippage term it would be about flat on T2 only. CHECK is −7.9 bps on the same basis. |
| R6C SPY/QQQ | Cheapest spread (0.3 bps) | The 60-minute gross is negative in both splits (−3.2 / −1.4 bps). |

## Self-checks
- **Lookahead:**
  - Features use events with timestamps inside minutes ≤ m.
  - The execution quote is the NBBO prevailing at minute m+1 + 1 s.
  - Trade signs use the quote strictly before each print. No print of the entry minute feeds the decision.
  - SPY day type is used only to split results.
- **Sampling bias:**
  - Days are a fixed seeded random draw (`out/days.json`), made before any data was read.
  - Universes are point-in-time from pre-split data. The candidate pool comes from caches built later, so delisted
    names may be missing. That would flatter results, and the results still lose.
  - With 40 days, "weeks" and "months" mostly hold 1-3 sampled days each.
- **Multiple testing:** every out-of-sample t is negative, so deflation is moot.
- **Fill realism:** latency is modelled as 1 s, with no queue position and no price improvement.
  - Stops in brackets fill at the stop level less max($0.02, 4 bps).
  - Real 2023-24 non-spread costs may differ from the 2026 live calibration.

## Conclusion
Six rounds now agree on public bars and order flow:
- Public 1-minute bars carry no gross edge at intraday horizons.
- Public SIP order flow carries a real edge only at 1-2 minutes. Even there it is worth about a tenth of a
  round-trip spread.

A taker strategy with 5-60 minute holds cannot be made "green most days" from these inputs. What could change this
is the execution side: passive, maker entries that earn the spread rather than paying it, and queue modelling. That
would need different infrastructure and a different evidence standard, and it should go to the backlog
(`research/backlog.jsonl`) rather than ship.

## Files
- **Scripts:**
  - `tick.py`: fetch and 1-minute reduction;
  - `universe.py`, `fetch_all.py`;
  - `build.py`: feature panel;
  - `diag.py`, `cond.py`: FIT diagnostics;
  - `explore.py`, `explore2.py`;
  - `final.py`: freeze and score;
  - `r6lib.py`: costs and statistics;
  - `tables.py`, `coverage.py`.
- **Outputs (`out/`):**
  - `results.json`, `tables.md`, `trades.csv.gz`, `score_log.txt`;
  - `frozen.json`, `configs_fit.jsonl`;
  - `explore2_fit.csv`, `diag_fit.csv`, `cond_fit.csv`;
  - `coverage.json`, `universe.json`, `days.json`.
- The 1-minute cache and the panels stayed in scratch and were deleted.
