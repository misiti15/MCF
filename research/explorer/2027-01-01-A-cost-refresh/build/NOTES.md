Educational only — not financial advice

# A22 cost refresh — builder notes (2027-01-01)

Research only. All numbers are **Live (paper, run 1)**, 10 journals, costs in. No GAP / TEST cost or error statistic was
computed or printed here: only row counts, cleaning counts and FIT-window (<= 11-25) parity numbers.

## Result in short
- **Rows used:** FIT 32,111 (of 34,868 raw) · GAP 2,028 (of 2,053) · TEST 12,065 (of 12,468). Total 46,204 of 49,389.
- **Parity gate: FAIL on the strict reading, by one small cell; immaterial in size.** 17 of 18 cells reproduce the frozen
  (a, b) inside tolerance (most to 4 decimals). One cell, **5-10|stop**, is outside: a 25.645 -> 25.052 (-2.3%, limit 2%),
  b 0.0434 -> 0.0485 (+0.0051, limit 0.002). In R terms that cell's prediction moves 0.002R (0.0024R at its median width).
  Trade count 32,111 vs 32,131 stored = 20 short (-0.06%, limit 0.5%: pass). Start date is 10-14 (pass, see below).
- **A2(b) (frozen cells, A1 bounds, FIT in-sample E = 0 +/- 0.001R per cell):** 17 of 18 pass; 5-10|stop is -0.0019R.
  Pooled FIT E = -0.00001R. So the frozen cells still describe the rebuilt FIT data: worst cell 0.002R, against the
  0.03R MISS threshold and the -0.013R odd-day yardstick.
- **Odd-day validation rebuilt** (fit on even days, score odd days, as the original): n 16,156 (stored 16,165), live 0.1217R
  (0.1216), LIVE-L 0.1083R (0.1083), error **-0.0134R (stored -0.0133R)**, LR8-research error -0.0422R (-0.0422).
- **5-10|stop is not a primary cell** (148 cleaned TEST trades, below the 200 floor, cells_primary.json), so the one failing
  cell cannot set a verdict. Whether the run continues or stops as INFRA is the coordinator's call; the builder's reading:
  the gate's purpose (same pipeline, same data, same model) is met, the miss is 20 trades of data drift with a known cause.

## Why 20 trades are missing, and why dates before 10-14 drop
- **Before 10-14:** all 1,846 trades of 10-06..10-13 (6 sessions) have no `bar_time` in the signal record (2 of them no
  decision price either), so prep() drops them. The fit window really is 10-14..11-25 = 31 sessions, as REPORT.md says.
  After 10-14 exactly 1 trade lacks bar_time (it has no matching signal at all). No TEST or GAP session lacks bar_time.
- **The 20:** 12 stops + 8 market exits, 0 targets; by price 12 in $5-10, 2 in $10-20, 6 in $100+; 19 of 20 in the 200+ bp
  stop-width bucket. Most likely cause: **splits after the original pull.** The exit-minute bars are split-adjusted as of
  the pull date. Every one of the 105 "bad exit bar" rows sits at a clean split ratio (x_open / exit = 2.00, 4.00, 8.0,
  16.0 for reverse-split leveraged / inverse ETFs such as BITO, QID, SNXX, WDCX, RWM; 0.33, 0.25, 0.125, 0.10 for forward
  splits such as SOXX, MTUM, SNDK, ITA). A name that split between 11-26 and 01-01 now has its FIT trades thrown out by
  the unchanged 10% bad-bar filter; the $5-10 / wide-stop / leveraged-ETF profile of the missing trades fits that. Journal
  re-bookings cannot be ruled out (the 11-26 pack was not kept, so the 20 cannot be named one by one). Setup counts
  otherwise match the stored file exactly (e.g. L3-fromopen 436 = 436, RW3 227 = 227; L3-rsi5hi 504 vs 505).
- Side effect to know: **TEST has 0 bad-bar drops** only because nothing has split since; a later re-pull will lose a few.

## Cleaning drops (drops.csv; FIT / GAP / TEST x ALL / Testing / Graveyard; count, % of previous step, % of the natural base)
| step | FIT | GAP | TEST |
|---|---|---|---|
| raw | 34,868 | 2,053 | 12,468 |
| no decision price | 3 | 0 | 0 |
| no bar_time | 1,844 (5.3%, all 10-06..10-13 but 1) | 0 | 0 |
| multi-part exit | 380 (1.15%) | 2 (0.10%) | 16 (0.13%) |
| unmapped exit reason | 0 | 0 | 0 |
| fill vs decision close > 2% | 3 | 0 | 0 |
| price < $5 | 0 | 0 | 0 |
| no exit-minute bar (% of stop + market exits) | 113 (0.54%) | 9 (0.57%) | 65 (0.65%) |
| risk <= 0 | 0 | 0 | 0 |
| bad exit bar > 10% (% of stop + market exits) | 103 (0.49%) | 2 (0.13%) | 0 (0.00%) |
| moved stop (% of stop exits) | 311 (2.64%) | 12 (2.76%) | **322 (8.86%)** |
| duplicate k | 0 | 0 | 0 |
| **used** | **32,111 (92.1%)** | **2,028 (98.8%)** | **12,065 (96.8%)** |

Matches the critic's FIT reference (380 / 3 / 113 / 103 / 314): moved stop is 311 here because 3 trades that fail both
the bad-bar and the moved-stop test are counted under bad bar (the step order); the kept set is identical.
All 332 "unmapped" exit reasons (scaled+breakeven 186, scaled+target 145, scaled+flatten 1) are multi-part exits from
the FIT window and leave at the multi-part step; none remain. Scaled exits stopped after FIT (multi-part 1.15% -> 0.13%).

**Do the filters remove a different share after 12-02? Yes, one of them: the moved-stop filter.**
- 8.86% of TEST stops vs 2.64% of FIT stops (3.4x, +6.2 points): **A9 bound run is triggered** (config 8 of A13).
- It is a mix effect, not a behaviour change. The moved stops are almost all the Setup Generator's trailing-stop family
  (ids containing `holdtr`): FIT 285 of 311, GAP 12 of 12, TEST 316 of 322. Inside that family the filter removes the same
  share in both windows (FIT 285 / 794 = 36%, TEST 316 / 866 = 36%); outside it 0.24% (26 / 10,976) vs 0.22% (6 / 2,770).
  What changed is that the family went from 6.7% of all stop exits in FIT to 23.8% in TEST and spread over the accounts
  after the ARENA seat moves (TEST moved-stop share of stops: Setup Generator 21.6%, Testing E 16.9%, A 10.9%, D 10.5%,
  G 10.0%, Graveyard 5.4%; FIT: Setup Generator 8.3%, Graveyard 0.2%, Testing G 0.2%).
- By group: Testing 3.9% -> 11.2% of stops, Graveyard 0.2% -> 5.4%.
- Consequence for the tracks: the kept `holdtr` stops are a selected 64% (trail moved less than 0.25R), the same selection
  as in the fit, but they now weigh 3.5x more inside the stop cells. Worth one [added] cut "stop cells without holdtr".
- **Warning for the A9 bound run:** for a moved stop the journal `stop` is the ORIGINAL stop, so the pipeline's exit slip
  (engine fill at the original stop minus the real exit) is the trail's gain, not a cost; those rows come out strongly
  negative and land on the A1 lower bound. Kept-in, they can only pull realised cost down (E up): read it as a bound
  in that one direction, not as an estimate.
- Other outcome-dependent filters: no exit bar 0.54% -> 0.65% (inside 0.5 points and 2x: no trigger; 61 of 65 are market
  exits, spread over 18 of 21 sessions, no session missing); 2% filter 3 -> 0; bad bar 0.49% -> 0.00% (nothing to keep:
  no TEST rows, and it is the split artefact above, not an outcome effect).

## Files
- `prep.py` — faithful copy of calib_live.py prep() / fit() / predict_R() / tab() (formulas unchanged; paths are arguments);
  adds window, group, drop log, frozen-cell prediction. `python prep.py [PACK] [CELLS_JSON]`. Import: `import prep as P`.
- `parity.py` — the gate (FIT only). Outputs `parity.csv` (per cell: frozen vs refit a, b, n, pass flags, prediction
  difference in R, frozen-cell FIT E with A1 bounds), `parity.json` (summary + odd-day validation stored vs rebuilt).
- `winsor_bounds.json` — **A1 frozen bounds**: pooled 1st / 99th percentile of real_R on the cleaned FIT set =
  **lo -0.37908R, hi +0.60837R** (1.00% of FIT trades clipped at each end by construction). Use unchanged everywhere.
- `cells_primary.json` — **A4**, counts only: 13 of the 15 price x kind cells have >= 200 cleaned TEST trades; both sides
  do (long 6,304, short 5,761) = **15 primary cells**. Information only (< 200): 5-10|stop 148 and 5-10|target 79.
  Both are shown by the tracks, never dropped silently.
- `drops.csv`, `rows.csv` (used rows per window x account x exit kind).
- Scratch (not in the repo):
  - `/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack/scored.parquet` — 46,204 kept trades.
  - `/tmp/claude-0/-home-user-MCF/2d099b3b-c492-519d-ae2f-4a83d6a91648/scratchpad/pack/scored_all.parquet` — all 49,389
    trades with `drop` (first failing step, '' = kept), one `f_<step>` flag per filter and the cost columns wherever they can
    be computed (NaN otherwise) — the input for the A9 bound run.

## Schema of scored.parquet (one row per kept trade)
| column | meaning |
|---|---|
| k | trade key: strategy\|symbol\|date\|entry minute\|account |
| date, window | session date; FIT (<= 2026-11-25), GAP (11-27..12-01), TEST (12-02..12-31) |
| account, group | journal key (primary = Testing H, testing = G, testing2 = A, explore1 = B, livelab = C, testingd / e / f = D / E / F, gen = Setup Generator, graveyard); group = Testing or Graveyard |
| strategy, symbol, side | setup id, ticker, +1 long / -1 short |
| kind, exit_reason | stop / market / target (market = flatten, timestop, spy_exit); raw journal reason |
| ref_price, entry, stop, target, exit, shares | decision-bar close, entry fill, original stop, target, exit fill, shares |
| risk_ps, w_bps | \|ref_price - stop\| per share; the same in bps of price (stop width) |
| pb, wb, tb | price bucket (5-10, 10-20, 20-50, 50-100, 100+), width bucket (<50, 50-100, 100-200, 200+), time bucket |
| tod, bar_time | decision time HHMM ET (bar_time + 1 minute), raw bar_time |
| spread_bps | quoted spread at the signal (where logged) |
| x_open, x_high, x_low, x_close | exit-minute SIP bar (stop / market exits; NaN for targets) |
| lr8_usd, lr8_entry_usd | LR8 charges and fees per trade in $, total and entry part |
| ent_ps, ext_ps, real_ps | realised cost $ per share: entry part, exit part, total (+ 1.2 bp borrow on shorts) |
| res_ps | LR8-research cost $ per share on the same trade |
| real_R, res_R, ent_R, ext_R | the same divided by risk_ps (**real_R is NOT winsorised**: clip with winsor_bounds.json) |
| liveL_R | frozen LIVE-L prediction (cells_live.json), R |
| r, r_multiple, entry_time, exit_time | LR8 trade R, journal raw R, timestamps (for record cuts) |

E per trade for the tracks = `liveL_R - real_R.clip(lo, hi)`. Sessions: FIT 31 used (37 raw), GAP 3, TEST 21.

## Configurations run by the builder
No scoring configuration of the 8 in A13 was run. Parity checks only, all on FIT data: (1) fit() on all FIT trades vs the
frozen cells; (2) even-day fit scored on odd days (replication of the stored validation); (3) frozen cells on FIT with the
A1 bounds. No setup record is cited, so no per-setup R table applies.

## What can be used, next step
The pipeline reproduces the 11-26 fit to the fourth decimal in 17 of 18 cells, so TEST E is a clean drift number. Two things
to carry into the tracks: the A9 bound run is triggered by the trailing-stop family's growth, and the stop cells now hold
a different kind of stop (3.5x more trailing `holdtr` stops) than the fit saw: A6(c) "largest setup / family share" should
show it. For future refits: pin the exit bars (or use unadjusted bars) so that later splits cannot remove trades.
