# P2 group B (per-setup): adversarial verification

*Educational only - not financial advice. Read-only: no repo edits, config changes, orders or PRs. Written 2026-12-10.*
Code and outputs: `/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/VB/` (64 KB).

## Verdict: 0 of 7 PASS and 0 of 13 NEAR finalists survive (all REFUTED)

**The main finding:** a per-setup entry gate built from pure noise passes as often as the real B1/B2 gates.
- I re-ran the B1/B2 pipeline 500 times with the same FIT selection, the same VALIDATE + Live pass bar and the same 57 setups.
- The 9 features were replaced by random noise at the same level: trade, symbol-day or day.
- The noise runs averaged **5.1 PASS + 1.5 PASS (live thin) + 11.3 NEAR** per run. The real features gave **6 + 1 + 13**.
- In 50% of noise runs, PASS + thin was at least the observed 7. In 40% of noise runs, PASS alone was at least 6.

So the B1/B2 entry-gate study cannot be told apart from chance (`VB/placebo_pipe.csv`). This repeats research/crunch/w4_conditions (0/31).

## Reproduction and integrity checks
- **Reproduction:** I re-scored every frozen finalist independently (`VB/repro.py`, `repro.csv.gz`). All verdicts match.
  - The one exception is GEN-261202-03: it has 4 VALIDATE rows with NaN R. B2 skipped them (giving NEAR); I dropped them (giving FAIL). It does not matter here.
  - The 6 PASS + 1 thin across B1 and B2 reproduce exactly.
- **Look-ahead:** none found.
  - adv20 and ATR come from prior days only (build_frames.py, live_build.py).
  - vwap_dist, from_open and SPY-from-09:30 are read at the decision bar.
  - or_range_atr uses 09:30-09:50 data, but no row in either the backtest or Live has tod < 950.
  - The atrp units agree between the backtest and Live. The pack's `atr_pct` column does not (backtest median 0.47 vs Live 6.0); B1 is right that the README needs fixing.
- **Leakage and costs:**
  - The cuts and the finalist come from FIT only (checked in code).
  - The locked block 2024-11-01..2025-02-28 is absent (asserted).
  - R is r_lr8 (LR8) throughout.
  - One caveat: GEN modules were searched on data up to 2025-12, so VALIDATE 2025-09..12 is in-sample for every GEN finalist.
- **Matched random gates:** for each finalist I drew 200 random gates per level (trade, symbol-day, day), keeping the same share of VALIDATE and Live trades, and applied the same bar (`VB/placebo_gate.csv`).
  - Random gates pass 10-34% of the time for every PASS finalist.
  - The only gate that clearly beats random is L3-WB4's (0-3% of random gates beat its VALIDATE gain), and Live contradicts that one.

## Per finalist
Cells are VALIDATE (2-year backtest, 5-min lab engine) / Live (LIVE_OOS 11-02..12-08, dedup) unless stated. "Random pass" is the share of matched random gates that pass, at the trade / symbol-day / day level.

| Finalist | Claimed | Verdict | Decisive reason (corrected numbers) |
|---|---|---|---|
| GEN-261019-10 FlowShift short (B1) | PASS | **REFUTED** | Random pass 17% / 18% / 14%; 27% of random day-level gates beat its VALIDATE gain. In-sample for the generator: in 2025-Q4 the gated w/o best day is -0.077. Gated months beat base in only 8 of 14. VALIDATE day t -0.10; w/o top-2 days +0.008. |
| L3-gap-slope-rsi5hi-FD-WB4 (B1) | PASS (blocked) | **REFUTED as actionable** | The gate is statistically real on VALIDATE: 775 trades, +0.018 -> +0.087, w/o best day +0.061, t 3.3, and 0-3% of random gates beat it. But Live is 193 trades at -0.441 (w/o best day -0.549) against a base of -0.459. The 2-year backtest clearly does not represent this setup live. The C3-WB block stands. |
| NM-ETF-late-dip-di-long (B2) | PASS | **REFUTED** | The whole Live improvement is one day. On 11-20 the gate removed all 12 trades (-12.57R). Without 11-20, Live base is 39 trades at +0.172 and gated is 18 at +0.161, so the gate is slightly worse. The ARENA -2R per-setup stop already caps a day like 11-20. On VALIDATE the gate made 2025-Q4 worse (+0.150 -> +0.135), beat base in only 7 of 14 months, and its FIT avg-R gain was just +0.005. Random pass 20% / 24% / 17%; about 30% of random gates beat its VALIDATE gain. |
| NS4-pm-vwap-reclaim-oversold-short-FD (B2) | PASS (held) | **REFUTED** | Live: 33 gated trades at -0.212 vs base -0.193, both negative. Random pass 16% / 25% / 19%. |
| GEN-POD1022-01 thrasher long (B2) | PASS (held) | **REFUTED** | VALIDATE w/o top-2 days +0.003; Live w/o best day -0.062. Random pass 11% / 21% / 43%; 43% of random day-level gates beat its gain. Screen-contaminated. |
| GEN-261026-08 RSIslope short (B2) | PASS (held) | **REFUTED** | VALIDATE w/o top-2 days +0.005; Live w/o best day -0.436 (best-day share 4.1). Random pass 12% / 12% / 18%. |
| NS5-sma50-flush-oversold-long (B2) | PASS (live thin) | **REFUTED** | Live 14 gated trades at -0.401 vs base -0.255 (worse). 2025-Q4 gated -0.084, w/o best day -0.193. Random pass 34% / 30% / 28%, the highest of all. |
| B1 NEARs: RW7, L3-fromopen, GEN-261021-04, GEN-261026-06, NM-MF3 | NEAR | **REFUTED** | RW7 and GEN-261021-04 stay negative on VALIDATE. RW7 Live -0.085 -> -0.153. L3-fromopen Live gated is +24.95R in total, of which +24.94R is one day (11-12). NM-MF3 Live -0.054 -> -0.168. GEN-261026-06 w/o best day fell on VALIDATE and Live is -0.561. |
| B2 NEARs: ST5, NS1, GEN-261202-02/-03, GEN-261023-08, CWT09, GEN-261021-01, GEN-261028-05 | NEAR | **REFUTED** | Each one has VALIDATE w/o best day <= 0, is still negative, or Live is worse or one-day. Random pass + near rates are 25-47%. |
| B3 GEN-261021-01 BearDiv short, target 1R -> 2R | PASS | **REFUTED** | See the paired check below the table. |
| B3 ULT-05-withgap-cont-short, k=2 + 1R target | NEAR | **REFUTED** | Still negative: VALIDATE -0.035, Live -0.1195 (unchanged). It adds an earlier exit (a target) on a gap-down short with no stated mechanism, which conflicts with STOP2. |

**B3 GEN-261021-01 paired check (VALIDATE, 274 trades, 71 days):**
- The total gain is +6.23R. The top-2 days give +11.8R, i.e. 189% of that gain; without them the change loses R.
- The paired day t is 0.41, and the bootstrap P(gain <= 0) is 0.33.
- Avg R w/o best day moves only +0.0004 (0.0346 -> 0.0350). That would fail the +0.01 bar used by B1/B2.
- w/o top-2 days goes from +0.011 to -0.011.
- Live is counterfactual only: 40 trades over 10 sessions, day t -0.31.
- It was the R1 finalist too, under 855 FIT configs x 2 selection units.
- Screen-contaminated GEN.

## Notes for the lead
- Configs tried: 572 (B1) + 537 (B2) + 855 x 2 units (B3) = 1,964 selections, plus my 500 pipeline placebo runs and 19 x 600 matched random gates.
- No PASS or NEAR conflicts with the lock-in or LEASH shadows: these are entry gates or a later target. ULT-05's added target does conflict with STOP2.
- Recommendation: create no Workbench copies from P2-B (none of WB3 for GEN-261019-10, WB5 for NM-ETF-late-dip, or the GEN-261021-01 t2s1 copy).
- What the data does show:
  - The 11-20 and 11-12 single days drive most of the Live "improvements".
  - Those days are already handled by the ARENA -2R per-setup stop and the 12-03 open-R latch.
