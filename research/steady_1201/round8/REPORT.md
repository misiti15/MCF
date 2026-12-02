# STEADY_1201 ROUND 8 — liquidity provision on the reversal signal (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (1-minute bars, SIP quotes, SIP trades). No secrets written. The locked block
2024-11-01..2025-02-28 was never requested; this is asserted in every fetch and load.

- **Pre-registration:** `PREREG.md` + `PREREG.sha256` were pushed as commit **4273c9f0d3** before any CHECK or T2 bar,
  quote or trade was requested. The hashes were re-verified (all OK) before each single scoring run
  (`out/score_log.txt`).
- **Verdict: strict 0 / 5, SOLID 0 / 5, under both the normal and the pessimistic queue rule.** All five configs lose
  on FIT, CHECK and T2: −0.036 to −0.189R per trade, t −1.3 to −24. Deflated Sharpe is 0.00 everywhere.
- **The lever does not work, for two measured reasons:**
  1. **Adverse selection is in our favour nowhere.**
     - Filled passive orders see the mid move **−3 to −12 bps against them**.
     - Unfilled orders would have made **+13 to +26 bps**.
     - This holds the same way on every split and every config.
     - The ~1-4 bps of spread captured is eaten several times over.
  2. **On real quotes the reversal signal has ≈ 0 mid-to-mid gross.**
     - The bar-level IC is real in every split (+0.025 to +0.039 at 15 min, t 4-9).
     - But the mid move of all signal orders is −3.6 to +1.2 bps, no better than random names.
     - Most of the bar-level "reversal" is bid-ask bounce in the last print. It cannot be harvested by posting at the
       quote.
- **Configurations:** 173 this round (106 FIT grid cells + 60 FIT conditional cells + 2 IC diagnostics + 5 frozen).
  Cumulative: about 3,074,356 → **about 3,074,529**.
- **Rule-change context:** this is a bench simulation under today's cost rules over every window.
  - LIVE-L non-spread components are charged in full; no rebates.
  - LR8 fee rates went live on 2026-11-12, inside CHECK, and are applied uniformly to every day.
  - No live ledger change (sizing, stops, filters, timing fixes, moves) touches these rows.

## Design (details in `PREREG.md`, code in `r8lib.py`)

### Sample and signal
- **Sessions:** 40 random full sessions per split (seeded, drawn from the calendar before any data was read).
  - FIT: 2024-10 and 2025-03..09.
  - CHECK: 2025-10-01..2026-11-27.
  - T2: 2023-01-03..2024-09-13.
- **Universe:** the round-4 300 stocks.
- **Signal:** a pre-registered equal-weight reversal score S from the R7E feature family.
  - Inputs: 1m and 5m close location, 5m body, 1m RSI2, 15m return. Ranked cross-sectionally, no fitting.
  - The frozen R7E itself was not used: its Hunch-pressure input needs the Hunch pipeline, and its FIT coefficients
    carry a mixed sign on 5m close location.
- **Decision sets:**
  - **T5:** the round-7 times (10:00 10:30 11:30 13:00 14:30), top 5 / bottom 5, plus 3 random names as a control.
  - **F5:** every 5 minutes 10:00..15:00, top 2 / bottom 2.
- **Volume:** 11,560 unique candidate orders per split; both sides simulated on each. About 186k GET requests per
  split. Raw ticks were never written to disk.

### Execution
- **Entry:** post at bar close + 2 s, at the NBBO bid (long) or ask (short) prevailing then (newest quote with
  timestamp ≤ post time).
- **Queue:** the displayed NBBO size ahead of us in shares, plus our own $10k size. Quote sizes are round lots × 100
  before 2025-11-03 and shares after; this was probed and is documented in `out/size_units.txt`.
- **Fill rules** (lit regular prints strictly after the post time only):
  - **N (primary):** fill on a print through our price, or once the volume printed at our price exceeds the queue
    ahead plus our size.
  - **P (pessimistic):** a print through our price by ≥ $0.01 only.
  - **NL:** rule N with +1 s of latency.
- **Cancel:** after 2, 5 or 10 minutes.
- **Exit:** on the clock (5, 15, 30 or 60 minutes, or 15:55):
  - passive at the opposite quote with the same rule, then market after 2 minutes; or
  - market.
- **Cost:**
  - The spread is handled by the simulation.
  - The LIVE-L non-spread components are charged in full: cushion, min exit, SEC/TAF/CAT, b × w slippage, and
    1.2 bp borrow on shorts.
  - **No maker rebates are assumed: Alpaca retail does not pay them.**
  - The 'adj' view (information only) drops the cushion and half the slippage on passive legs.

## Results (scored once; full tables in `out/tables.md`, trades in `out/trades_*.csv.gz`)
| Config | Split | n | Fill | R (N) | t | R (P) | R adj | Green d / w / m | Up / down / flat R | Sign-ctrl p95 |
|---|---|---|---|---|---|---|---|---|---|---|
| R8A T5, 5/side, cancel 2, hold to 15:55, passive exit | CHECK | 1221 | 65 % | −0.058 | −3.4 | −0.068 | −0.010 | 30 / 25 / 23 % | −0.02 / −0.07 / −0.07 | −0.061 |
| | T2 | 1193 | 65 % | −0.109 | −8.2 | −0.122 | −0.060 | 10 / 6 / 0 % | −0.12 / −0.07 / −0.12 | −0.071 |
| R8B T5, 1/side, cancel 2, hold to 15:55, passive exit | CHECK | 263 | 66 % | −0.036 | −1.3 | −0.054 | +0.012 (t 0.4) | 45 / 47 / 31 % | −0.03 / −0.02 / −0.05 | −0.018 |
| | T2 | 256 | 64 % | −0.093 | −4.5 | −0.096 | −0.045 | 22 / 19 / 5 % | −0.11 / −0.06 / −0.09 | −0.050 |
| R8C T5, 5/side, cancel 10, hold 30, passive exit | CHECK | 1619 | 81 % | −0.111 | −7.2 | −0.120 | −0.052 | 8 / 3 / 8 % | all < 0 | −0.110 |
| | T2 | 1602 | 81 % | −0.162 | −12.9 | −0.175 | −0.097 | 5 / 6 / 5 % | all < 0 | −0.133 |
| R8D F5 (every 5 min), 2/side, cancel 5, hold 15, passive exit | CHECK | 6897 | 75 % | −0.170 | −18.6 | −0.190 | −0.097 | 0 / 0 / 0 % | all < 0 | −0.161 |
| | T2 | 6987 | 76 % | −0.189 | −24.3 | −0.213 | −0.105 | 0 / 0 / 0 % | all < 0 | −0.183 |
| R8E T5, 5/side, cancel 5, hold 60, market exit | CHECK | 1513 | 76 % | −0.081 | −4.5 | −0.083 | −0.051 | 25 / 22 / 15 % | −0.02 / −0.11 / −0.09 | −0.085 |
| | T2 | 1468 | 75 % | −0.134 | −10.7 | −0.141 | −0.103 | 8 / 6 / 0 % | all < 0 | −0.106 |

- **Long / short:** both sides lose in every config. In T2 the shorts are worse (−0.16 to −0.23R), the familiar
  2023-24 drift.
- **One-big-day check:** total R is negative everywhere, so the best-day share is undefined. Avg R without the best
  day is 0.003-0.013R below the average.

### Fill rate, adverse selection, gross vs net by hold (`out/tables.md`)
- **Fill rate:**
  - Cancel after 2 min: 62-66 %.
  - Cancel after 5 min: 73-76 %.
  - Cancel after 10 min: 81-83 %.
  - The pessimistic rule fills about 4-5 points less.
- **Adverse selection** (CHECK / T2, all signal orders):
  - Mid move after posting, filled orders: −5.8 to −9.1 bps (T5 holds 15 min-15:55); about −5 bps for F5.
  - Mid move after posting, unfilled orders: +14 to +26 bps.
  - Market-entry gross of filled vs unfilled orders: −11 to −18 bps vs +3 to +16 bps.
  - Round 4 found the same thing on bars. Here it is confirmed on real quotes.
- **By hold:**
  - At 5 minutes, gross −2 to −5 bps against 5-6 bps of cost.
  - At 15:55, gross −2 to −10 bps against 15-20 bps of cost.
  - Spread captured is +0.7 to +3.5 bps at every hold.
  - Longer holds lose fewer R only because w grows.
- **Controls:**
  - **Random names** (same execution, T5) earn about the same as or better than the signal: R8A random −0.069 / −0.098
    / −0.028 vs signal −0.077 / −0.058 / −0.109 on FIT / CHECK / T2.
  - **Random-direction control** (same names, random side): the signal beats its p95 only for R8A and R8E on CHECK.

### Per-criterion misses (rule N / rule P; full grid in `out/tables.md`)
- Every config misses every strict criterion on both holdout splits, under both rules.
  - Exception: "beats random p95", met by R8A and R8E on CHECK only.
- Every config misses every SOLID criterion (R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks) on both splits,
  under both rules.

## Closest candidates and what they miss
| Candidate | Result | What it misses |
|---|---|---|
| R8B, CHECK | −0.036R (t −1.3), 45 % green days, 47 % green weeks | R > 0, t, green days (−10 pt to SOLID), green weeks (−13 pt), months, all day types, random p95 (−0.018). T2 is −0.093R (t −4.5). |
| R8B 'adj' cost, CHECK | +0.012R (t 0.4), 57 % green days | Information-only cost view. t is far below 2, and the same view on T2 is −0.045R (t −2.2). |
| R8A, CHECK | −0.058R, beats random p95 | Everything else. The T2 random-name control (−0.028R) beats the signal (−0.109R). |

## Self-checks
- **Queue realism:**
  - The pessimistic rule (through-print only) costs 0.002-0.024R more in every cell and changes no conclusion.
  - Even rule N is optimistic in two places:
    - it uses consolidated at-price volume, not volume on our venue;
    - it gives no credit for cancellations ahead of us.
  - The direction of the bias is unclear, but the loss is far beyond the 0.01-0.02R either could move.
- **Lookahead in quote timing:**
  - Features use bars ≤ the decision bar. Alpaca bar timestamps are bar starts, so the decision bar closes at the
    decision time.
  - The posted price is the newest quote with timestamp ≤ post time. This is asserted in code
    (`assert tq <= t_ns`).
  - Fills count only prints strictly after the post.
  - The +1 s latency variant (NL) moves R by ≤ 0.008R.
  - The forward bar IC is a diagnostic only.
- **Sampling bias:**
  - Sessions are seeded random draws fixed before any data was read. Random-name and side controls use seeded RNGs.
  - Weeks and months hold 1-3 sampled days each, so green-week and month rates are noisy.
  - The universe is today's liquid names, so T2 is survivor-biased; that would flatter T2, which loses most.
  - Operational note: the CHECK / T2 candidate files were generated twice (an earlier backgrounded run and a
    foreground rerun). The script is deterministic, so the files are identical. Scoring ran once per split.
- **Deflated Sharpe:**
  - 0.00 for all configs. Every daily Sharpe is negative (−0.2 to −3.8 per day).
  - The expected maximum null daily SR over about 3.07M trials with 40 days is 0.80.
- **Costs:** the full LIVE-L non-spread charge may overstate the slippage on passive legs, which is why the 'adj' view
  exists. Under 'adj' every config is still negative on T2, and all but R8B are negative on CHECK.

## Could MCF execute it? (and what would need building)
No edge was found, so nothing should be built for this. For the record, MCF's current Alpaca broker code
(`mcf/execution/alpaca_broker.py`) **could not run these configs as they stand**:
- **Entries:**
  - Live entries are `MarketOrderRequest` OTO / bracket orders only.
  - The only `LimitOrderRequest` in the code is the after-hours flatten.
  - The cancel / replace paths exist only for cleanup, and in the replay broker.
- **What it would need:**
  - limit-parent bracket / OTO entries priced off a live NBBO snapshot (MCF decides on 1-minute bars and has no quote
    feed in the decision path);
  - a cancel-after-N timer and unfilled-order bookkeeping in the runner and reconcile;
  - a passive exit (replace the exit with a limit at the opposite quote, then a market fallback after 2 minutes);
  - fill-quality logging (queue, time to fill, post-fill drift).
- **Rate limits:** the order flow is well within Alpaca's 200 trading requests per minute.
  - T5 sends at most ~10 orders per decision time.
  - F5 sends ~4 orders + cancels per 5 minutes.
- **The real blocker is economic, not technical:**
  - without rebates or queue priority, a retail resting order at the NBBO fills mostly when it is about to lose;
  - Alpaca routing gives no control over venue or queue position.

## Conclusion
Providing liquidity on the reversal signal does not rescue it. Three effects combine:
- On real quotes the reversal signal carries ≈ 0 mid-to-mid edge; its bar-level IC is mostly bounce.
- Passive fills are strongly adversely selected: filled −6 bps, unfilled +15-25 bps.
- The LIVE-L non-spread cost remains.

Earning about 2-3 bps of spread does not offset these. The finding is robust to the queue rule, latency, cancel time,
hold, exit type and decision frequency.

Constructive next steps, if any (backlog only, not tested):
- Passive execution may still help a strategy with a **real mid-to-mid gross edge** (≥ 10 bps at the hold). Measure
  the edge on mids, not bar closes, before considering maker entries.
- Re-check round 7's reversal IC on mid prices. The bar-based IC overstates it.

## Files
- **Pipeline:**
  - `days8.py`: session sample.
  - `sig8.py`: bars, score, candidates, bar IC.
  - `tick8.py` + `r8lib.py`: quote / trade simulation, costs.
  - `book8.py`: configs, controls, diagnostics.
- **FIT and scoring scripts:**
  - `explore8.py`, `cond8.py`: FIT only.
  - `final8.py`: single scoring run.
  - `tables8.py`: tables.
- **Outputs (`out/`):**
  - `days.json`, `size_units.txt`;
  - `explore_fit.csv`, `cond_fit.csv`, `fit_counts.json`;
  - `results_{FIT,CHECK,T2}.json`, `tables.md`, `trades_{FIT,CHECK,T2}.csv.gz`;
  - `ic_bars_*.csv`, `daytype_*.csv`, `score_log.txt`.
- The candidate and simulation tables (6.5 MB) stayed in scratch and were deleted.
