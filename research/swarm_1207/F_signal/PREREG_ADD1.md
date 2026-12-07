# Lane F addendum 1 (written before any dir1R number exists)

Educational only - not financial advice.

## Why
A dry run of the pre-registered grid on T3 / T2 / X (no LIVE yet) showed many hit1R cells passing, almost all of them
"busy / stretched" states (high relative volume, wide range so far, big move against the trade, fast last 30 min) -
while the secondary outcome (final R after costs > 0) passed nowhere. hit1R counts "neither +1R nor -1R by 15:55" as a
miss, so a state that simply makes price MOVE more (a SIZE effect, which earlier waves found real) raises hit1R even
with no directional edge. To tell size from direction, a third outcome is added.

## Added outcome
- **dir1R** = +1R touched first, among signals where +1R or -1R was touched first (neither and same-minute ties dropped).
  Base = setup-matched dir1R rate. This is the directional part of hit1R.
- Every record also reports, per window, the share of -1R-first and of neither (descriptive, not selected on).

## Added configs and the new bar
dir1R on every pre-registered cell: 504 singles + 45 L1 pairs + 4 L2 stack cells + 4 model cuts = 557 configs.
Lane total = 1,114 + 557 = **1,671**; deflated bar sqrt(2 ln 1,671) = **3.85**, applied to EVERY record (hit1R and win
included). The dry run itself (same 1,114 configs, no LIVE) is not a separate config set: the final run repeats it
with the same T3-fixed thresholds and the same top-10 selection rule.
