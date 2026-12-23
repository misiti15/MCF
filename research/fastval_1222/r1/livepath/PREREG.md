# FASTVAL r1 "livepath" - pre-registration (written 2026-12-22 before any hold-out scoring)

Educational only - not financial advice. Research only; no orders/config/setup/exit changes; locked block never read.

## Finding before building
MCF already HAS a live-path replay: `mcf/replay/harness.py` runs the real `PaperRunner.run` loop (strategies, caps,
-2R latch, slots, burst brake, reconcile, flatten) on a simulated clock + broker stub (`mcf/replay/broker.py`), with a
fast path exact-checked (frame/mask/rvol diffs 0). The baseline "Session replay" row IS that harness, run as-traded
over 11-17..12-17 for 9 accounts (scratchpad/rruns/aslive). Re-running it is ~1,000 s per account-session (≈60 CPU-h
for the window on 4 cores ≈ 15 h wall) - not possible inside this round, so round 1 = **LP1: the existing live-path
replay output + three live-path fixes applied as a deterministic post-process**, each one a live rule or a calibrated
fill model, no setup knowledge:

- **C1 fill model** (calibrated on CALIBRATION matched pairs only): additive R correction per replay trade =
  mean(live R - replay R) on calibration matched pairs, cell = (side, replay exit reason in {target, stop, flatten,
  timestop/other}), cells with < 30 pairs fall back to the side mean; then minus a fixed pessimism margin 0.005R.
  Variant C1g: one global constant instead of cells.
- **C2 dated shortability**: drop a replay SHORT entry when, on that date, the live journals (12-18 snapshot, run 1,
  all 10 accounts) show a "not shortable/ETB" skip for that symbol by any setup NOT among the 24 baseline setups (no
  leakage from the scored setups) and no submitted short on that symbol that date by such a setup.
- **C3 latch re-application**: after C1, per account-day, re-walk ALL replay trades (all setups in that account run,
  not only the 24) in time order: per-setup closed corrected R <= -2R (from 12-02 every account; before 12-02 Primary
  only) -> drop that setup's later entries; account closed corrected R <= -20R -> drop all later entries.

## Configurations (all reported): C1 in {none, global, cell} x C2 in {off, on} x C3 in {off, on} = 12 configs.
Selection on CALIBRATION / scope all: most viability bars passed (B1-B3), ties broken by smaller |r_bias|, then
smaller (100-match)+extra. The chosen config is scored on the HOLD-OUT ONCE (scopes all and clean). No retuning after.

## Speed (B4)
Measured from the harness run logs (replay_aslive_seconds.csv) and a fit of seconds vs setups per account-session;
reported for 1 setup alone and for a batch of N generator setups per runner pass (N = 20, 40), on 4 cores.
The post-process itself costs seconds.

## Known limits stated up front
Timing (which bar the entry lands on: 15% of lots, poll/bar-arrival latency) is NOT fixed by a post-process; it needs
latency injection in a re-run (next round). Trades the replay never took (missing) cannot be added post hoc.
