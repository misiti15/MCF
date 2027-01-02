Educational only — not financial advice

# GW17 gates — are the live gates where the edge is? PRE-REGISTRATION (written 2027-01-02 before any scoring)

Question: do the protected live gates (PROT-20 borrow/ETB, PROT-01/19 spread, PROT-22 cost filter) systematically remove
losing signals across MANY setups (not just ST3, GW11 post hoc n 91/31), so that gate-blind 2-year backtests mis-state
live setups and mis-rank admissions / seat fill?

Prior work cited, not repeated: GW11 whatworks (ST3 post hoc +0.052 traded vs −0.203 not traded, 2-year backtest);
GW4 grossedge (spread ≥ 10 bp lots −0.105R worse, mostly the spread itself); week_review_1231/REVIEW.md (spread what-if
−871.5R day t −6.12, cost −460.7R day t −4.10 over 20 HALT-SCALE sessions — raw what-if sums, not a per-signal test
against a control). No prior gate-aware 2-year backtest found (grep: gate-aware / borrow backtest / spread proxy).

## Part A — Live skip records (SIMULATED what-if outcomes)
- Source: Live journals, run 1 signals (status skipped) + the runner's what-if run (journal run kind 'whatif',
  PaperRunner.what_if: each signal not taken replayed on the day's 1-minute bars with backtest costs — an existing engine,
  no new simulator). Accounts: primary, testing, testing2, gen, livelab, explore1, testingd, testinge, testingf (no Graveyard).
  Window 2026-12-02 .. 2026-12-31 (ARENA, one rulebook). Identical (setup, symbol, day, HH:MM, reason) across accounts once.
- R basis: what-if r_multiple (engine/backtest costs; cost_r keeps r_multiple for simulation rows) = primary;
  LIVE-L (mcf.report.missed_whatif.livel_r) = secondary.
- Buckets by skip reason: G-BORROW (not shortable / ETB / shorts disabled), G-SPREAD (reason starts "spread": > 30 bp or
  > 25% of stop), G-COST ("cost filter"). CONTROL = skips whose cause is not the symbol's own quote/borrow: slots full,
  per-setup caps, symbol held by another setup / twin / lot cap, trades/day cap. (Daily-loss, window/shadow, missed,
  crosscheck, price-through and other reasons are excluded from both.)
- A1 (primary): pooled gate-skipped minus CONTROL mean what-if R, day-clustered (per-day difference of means on days with
  both; t over days). PASS "gates remove losers" if difference ≤ −0.03R AND day t ≤ −2.0. Reported per gate too.
- A2: per setup with ≥ 10 gate skips and ≥ 10 control skips: count gate-worse vs gate-better, and by how much.
- A3 (descriptive only, different cost basis — flagged): Live traded lots (LR8) of the same setups.
- Every bucket: avg R, avg R w/o best day, best-day share, day t, avg R w/o top 2 days.

## Part B — 2-year backtest, gated vs ungated
- Setups: every ENABLED type:lab setup in the non-Graveyard account configs (code branch, today) whose module runs on the
  lab frames; failures listed. Engine: lab engine (module.mask & YAML window & point-in-time adv20 ≥ min_adv [& context],
  first qualifying bar per symbol-day, module GEOM, production costs with time-of-day entry costs = mcf.research.gates.lab_trades).
  History: open months 2024-10, 2025-03 .. 2026-12-03. Locked block never loaded.
- Gate proxies, applied as a per-trade pass weight w (gated avg R = Σ w·r / Σ w; day t on per-day weighted means):
  * CF (EXACT formula of runner._realism): (2·(0.01 + px·1bp) + 0.02) / stop_dist > 0.15 (or the setup's own
    max_stop_cost_r) → w = 0. stop_dist = GEOM stop × 0.25 × daily ATR.
  * SPREAD (PROXY): log(spread_bps) ~ OLS on log price, log adv, time-of-day bucket, with normal residual, fitted on Live
    decision-time quotes (journal signals' info.spread_bps, 12-02..12-15) and VALIDATED on 12-16..12-31 (AUC for
    pass/fail, predicted vs actual pass rate by decile). P(pass) = P(spread ≤ 30 bp AND spread ≤ 0.25·stop_dist).
    adv for Live rows = universe.csv adv (dollar ADV, same unit as frames adv20).
  * ETB (PROXY, shorts only): days with a borrow record (mcf-data-borrow, 21 days from 11-04) → the 09:08 flag
    (shortable & easy_to_borrow); all other days → share of recorded days the symbol was shortable & ETB (hindsight,
    today's-list bias; labelled). Symbols absent from the record → 0.
- Variants per setup: UNGATED, CF, SPREAD, ETB, ALL = 5 (configs = 5 × setups, all reported).
- B1 (primary): equal-weight mean over setups of (ALL − UNGATED avg R). PASS "gates matter" if ≥ +0.02R AND ≥ 60% of
  setups improve AND the mean lift is > 0 in both halves (2024-10..2025-09 / 2025-10..2026-12).
- B2: admission-verdict flips UNGATED → ALL under two fixed verdicts: POSITIVE = avg > 0 & w/o best day > 0 & day t ≥ 1.5;
  REALLY-BAD (admission rule) = avg ≤ −0.05 & day t ≤ −2.0. Count flips each way.
- B3: rank correlation of setups' UNGATED vs ALL avg R (mis-ranking), and of each with Live avg R (ARENA, LR8) where
  the setup has ≥ 30 Live lots — does the gated backtest track Live better?
- If B1 PASS: write PROPOSAL (research-tool change: gate-aware 2-year backtest for admissions / seat fill). No trading change.

## AMEND-1 (written after counting skip reasons, BEFORE any R was looked at)
The reason census (12-02..12-31, 15,890 skips) shows ARENA never fills 400 slots: no "max concurrent positions" skips,
so the pre-registered CONTROL is only lot cap (110) + opposite side held (78). A1 is run as registered on it. Added as
secondary controls (same what-if engine, same cost basis): C-LATCH = "setup daily loss limit" (incl. "(open)") + "halted"
(a setup/account-state skip, not the symbol's quote; biased TOWARD worse outcomes on losing days, i.e. conservative
against "gates remove losers"), and C-BURST = "burst brake". A1 pass bar unchanged, reported against each control.
