# Hunch evaluation pack (read-only for tracks)

*Educational only - not financial advice. Research only: nothing here may drive orders.*

Pack dir: /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu/pack

## RULES for every track
- NEVER read /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/hu/holdout_LOCKED/ (Ship agent
  only, scored once on the single chosen model). Never read the raw 1-min cache directly: use `load1m.load_1min`
  (cuts at the HOLDOUT start, locked block 2024-11-01..2025-02-28 never read).
- No look-ahead: a prediction for (symbol, ts) may use only bars that closed at or before ts (ts = close of bar b).
- Fit on TRAIN (and earlier DEV only in walk-forward / expanding fashion); report DEV. No random K-fold across time.
- Count every configuration you try; report every finalist; label sources ("2-year cache replay").
- Disk: < 1.5 GB per agent; gzip prediction CSVs; do not copy the pack.

## Files
- `splits.json`: TRAIN = 2024-09-16..2025-08-31 (minus the locked block; 158 sessions), DEV = 2025-09-01..2026-11-10
  (301 sessions), HOLDOUT = 2026-11-11..2026-12-09 (20 sessions, hidden). 200 symbols (research/hunch/universe200.txt).
- `labels.parquet` (TRAIN+DEV, 10,987,839 rows, feature-free): ts, symbol, date, b, y (1 = next 3-min bar close >
  this close; ties = 0), tie, next_ret_bp (next bar close-to-close return, bps), split. Only valid Hunch guess slots
  (bars closing 09:51..15:51, not filled, next bar not filled, not a segment warm-up day). Up share: TRAIN 48.81%,
  DEV 48.91% (ties 3.3% / 2.4%) => majority class = DOWN (not-up), base rate ~51.1%.
- `bars3.parquet`: 3-min RTH bars for all 200 symbols, TRAIN+DEV dates: symbol, date, b (0..129; bar b closes at
  09:33+3b ET), o h l c v, pv (sum typical price x volume of the 1-min bars, for VWAP), filled (1 = no trades, carried
  flat). Half days stop at the calendar close.
- `features_hunch.parquet`: the current Hunch inputs (mcf.hunch.data.ALL_FEATURES, 26 cols) for every label row, SAME
  ROW ORDER as labels.parquet.
- `load1m.py`: 1-min SIP bars (TRAIN+DEV only) for new features / other horizons.
- `evaluate.py`: the ONE scorer. `python evaluate.py PRED.csv.gz --split DEV --out OUTDIR --name NAME`.
  PRED columns: ts, symbol, p_up (one row per label row of the split; missing rows lower `label_coverage`, report it).
- `baseline_current.py`: the current Hunch walk-forward (pooled logreg = live `p_pooled`, per-ticker logreg = live
  `p_own`, pooled GBT, 21-input logreg) -> DEV predictions. `CURRENT.md`: what Hunch is today.

Other horizons: build labels yourself from bars3 with the same slot rules and report BOTH the 3-min M1 result (via
evaluate.py) and the other horizon (state the label exactly).
