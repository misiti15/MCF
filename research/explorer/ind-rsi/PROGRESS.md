Educational only — not financial advice

# I2 RSI — progress checkpoint (resumed run 2027-01-02-13 ET)

Pre-registration: `PREREG.md` (2026-12-28, unchanged). A result file that exists is used, never re-scored.

| Test | State | Result file | Configs so far |
|---|---|---|---|
| T1 | not started | | 0 |
| T2 | not started | | 0 |
| T3 Live | not started | | 0 |
| T3 screen (200 names) | not started | | 0 |
| T4 | not started | | 0 |
| Skeptic check | not started | | 0 |
| NOTES.md | not written | | |

## Exact next step
Build the data pack (below), then T1.

## Data pack (scratch, never in git) and how to rebuild it
- Code branch checkout for Hunch's own code (needs `mcf/hunch/v2.py`): `git worktree add /home/user/mcf-code origin/claude/intraday-trading-system-witis4`; `export MCF_ROOT=/home/user/mcf-code`; `pip install -e ".[dev,alpaca]" pyarrow scikit-learn scipy`.
- 1-min bars (outside market hours only, GET only): `RPM=900 THREADS=16 python ../ind-vwap/code/fetch.py $D/bars1 2025-03-03 2026-12-24` (about 10 minutes on a weekend, 0.8 GB).
- Pack: `python ../ind-vwap/code/build.py $D/bars1 $D/pack 2` (I1's pack, unchanged), then `python code/build_rsi.py $D/pack $D/bars1` (adds the 13 `r_*` readings; prints the `rsi14` check against Hunch's own input).
- This run: `D=/home/user/scratch` (container scratch; gone when the session ends).
