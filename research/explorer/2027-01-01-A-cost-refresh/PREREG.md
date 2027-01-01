# PREREG — A22 backtest cost refresh (Explorer-A, written 2027-01-01 ~01:45 ET, before any scoring)

Educational only — not financial advice. Research only: no orders, config, setup, exit, seat or workflow changes.

**Question.** LIVE-L (`research/primshorts_1126/cells_live.json`) is the cost model ~30 research folders use to charge
2-year backtest trades what Live trades really cost against the decision-bar close. It was fitted on Live trades up to
2026-11-25, before ARENA (12-02: 1R halved, one rulebook, many seat moves). Do the frozen cells still predict the cost of
Live trades from 12-02 onward? Where they miss, by how much would 2-year backtest results move?

**Why not a repeat.** A5 (2026-12-24-A-cost-audit) tested LR8 against the tape for Live reporting and said of backtests
"this says nothing about LR8 there ... keep LIVE-L". A21 (cost of size) is about bigger orders. Nobody has scored the
LIVE-L cells out of sample after 11-25. Not a rule 26 item: nothing about execution, latency or limit entries is proposed.

**Seen before writing.** Trade counts per journal and per date (49,389 closed run-1 trades, 10-06..12-31), share of
trades with a decision price (99.99%). No cost, slip or error number of any period has been computed in this run.

## Data
- Live (paper, run 1), the same 10 journals as the fit (Graveyard included, as in the fit; split out as information).
- Exit-minute SIP 1-minute bars (fetch_exitbars.py, GET only, pulled on a market holiday night).
- Cleaning = `calib_live.py prep()` unchanged: single-part exits only, exit kinds stop / market / target, |fill - decision
  close| <= 2%, price >= $5, risk > 0, bad exit bars and moved stops dropped. Realised cost per trade =
  entry slip vs the decision-bar close + exit slip vs the engine fill + LR8 charges and fees + 1.2 bp borrow on shorts.
- **Parity gate first:** the rebuilt pack, cut at 11-25, must reproduce the stored fit (about 32,131 trades; every cell's
  a and b within 2% or 0.002). If it does not, the run stops as INFRA and says why.
- Windows: FIT <= 11-25 (parity only). GAP 11-27..12-01 (3 sessions, information). **TEST 12-02..12-31** (21 sessions,
  half-day 12-24 included; shown without it as a sensitivity).
- Rule changes inside TEST: 12-02 ARENA, 12-03 halt scale, 12-20 one-pool judging (no cost effect). No locked-block data is touched.

## Main number
E = frozen LIVE-L predicted cost minus realised cost, R per trade (realised winsorised at its own 1st / 99th percentile
inside the scored window, as in the fit's own validation table). E < 0 = backtests under-charge (the bad direction:
"underestimate potential, not overestimate"). Yardstick: the fit's own odd-day validation error was -0.013R.
Ranges: session-clustered bootstrap, 2,000 draws, 90% two-sided. LR8-research is scored on the same trades for comparison.

## Primary cells and verdict
The 15 price bucket x exit kind cells (those with >= 200 TEST trades) plus side (long / short) = up to 17.
- cell **MISS**: |E| > 0.03R and its range excludes zero.
- **PASS** (cells still good, no refit): |pooled E| <= 0.015R, pooled range inside +/-0.03R, no cell MISS.
- **PROMISING** (usable, refit worth proposing): |pooled E| <= 0.03R but at least one cell MISS, or pooled range leaves +/-0.03R.
- **FAIL** (stale): |pooled E| > 0.03R.
Secondary (information): entry part vs exit part, account, week, stop width, time of day, spread at entry, share count,
Testing vs Graveyard, before / after 12-02 inside one account, trade-mix shift FIT -> TEST.

## One refit (for PROPOSALS only, never adopted here)
Same formula and cells (spec v1). Fitted on TEST sessions 12-02..12-16 (first 11), scored once on 12-17..12-31 (last 10)
next to the frozen cells on the same trades. "Better" = mean |E| over the primary cells falls by >= 25% and pooled |E| is
not larger. If better, an all-TEST refit is written to the folder as a candidate file. No second spec.

## How far 2-year backtest results move
No 2-year trade file is stored in the repo, so no backtest is re-run. Movement = (candidate cells - frozen cells) in R per
trade, per cell, then weighted by three trade mixes: FIT-period Live, TEST-period Live, and an even grid over price x stop
width x exit kind. Plus: list the research folders that read cells_live.json and, for those that publish an avg R after
LIVE-L, count how many published margins are smaller than the movement (count only; no study is re-judged).

**Configurations planned: 6** (frozen LIVE-L; LR8-research; the one refit; sensitivities: no winsorising, without 12-24,
Testing accounts only). Anything beyond is marked [added], counted, and carries no verdict.
