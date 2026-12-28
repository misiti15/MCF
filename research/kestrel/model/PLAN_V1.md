Educational only — not financial advice

# Kestrel-M v1 — plan pointer

The v1 plan is the pre-registration of run KM-01:
`research/kestrel/runs/2026-12-28-KM-move-target/PREREG.md` (commit 6a5593e, pushed before any score existed).

- What changed from v0 (`PLAN.md`, untouched): the target only. v1 predicts the stock's signed move after entry
  (30 / 60 minutes, prior-day ATR units; one R-unit variant) instead of R after costs. Features, walk-forward by
  session date, purge and model settings are v0's.
- Source: Live lots (paper fills), LR8 costs, cached 5-minute bars. Sessions 2026-10-06..12-24; nothing after
  12-24 (kept for the forward re-score).
- Registered: 11 configurations (6 fits + 5 baselines), one primary test with a Bonferroni level, a pass bar with
  four verdict words, and the skeptic checks.
- One post-registration correction: a split price-basis repair on 195 lots (builder, before any score; the
  literal labels are kept in `*_raw` columns and give the same verdict).
- Result: `V1_RESULTS.md` (FAIL, no lift). Report only.
