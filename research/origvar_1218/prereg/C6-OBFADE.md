# C6-OBFADE pre-registration (F1218 swarm) - written 2026-12-19 ~02:45 ET BEFORE any scoring
Educational only - not financial advice.

Cluster: overbought / exhaustion fades and SPY-up-day shorts (NS2 SMA50-break overbought, NS3 VWAP-pop on a weak name,
ST3 RSI5 bounce on a failed gap-up, RW6/RWR4/RWN3/RWN4 reworks).
Sources re-read: research/owner1008 (NS2), research/bdi/fullday (ST3-FD, RW6-FD modules), research/swarm1017/rework-ns
NOTES (12 finalists; only RW6G1 RSI>=65 sat on a plateau; day-of-week filters = noise -> NOT reused), rework-rw NOTES
(family negative at the median; "SPY red" gates do not help; RW6 + breadth>.65 & slope<0 the one t-bar config, failed
only the down-session regime n), docs/RESEARCH.md s3 (high-win fades carry negative skew -> 0.5R target favoured).
Live parents (data/live_records.json, LR8, all accounts, to 12-18):
- NM-RWR4-ns2-up3-qqqup-slopedn-short n 45 / 12 days, +0.199, w/o best +0.182, share 0.58, t 2.10 -> PROMISING
- NM-RWN3-ns3-spyup-early-short n 29 / 11 days, +0.277, w/o best +0.096, share 0.73, t 1.48 -> PROMISING (few reps)
- ST3-rsi5up-short-pm-t1s1-FD n 50 / 18 days, +0.120, w/o best +0.071, share 0.47, t 1.23 -> PROMISING
Not used as parents: every retired/archived NS2 / exhaustion / RW2 / RW4 / heat_fade, RW6G1-FD (losing 100+), NM-RWR1,
NM-RWN5 (Monday filter = no mechanism; 5 days), NM-RWN4 (w/o best -0.123), RW6-FD (w/o best -0.036).
No -FD copies, no CWT variants, no execution tunes.

## Engine / data
2-year backtest (top-10 benchmark engine, LR8 + 1.2 bp borrow, testing book) via the shared driver run_bench.py,
unchanged. T1 = 2024-10 + 2025-03..2026-10 (FIT = 2024-10 + 2025-03..09, CHECK = 2025-10..2026-10); T2 =
2023-01-03..2024-09-13 (472 names). Locked block 2024-11-01..2025-02-28 never read.

## Common
Short only (ETB >= 90% enforced by the book). Bar close inside the window (>= 09:50), flat by 15:55 (engine), min_adv
$95M (parents' YAML), first hit per symbol-session (parents run refire: false). Exits are the lab geometries with
R = 0.25 x daily ATR and NO time stop (hold 400 -> to target/stop/15:55; matches the parents' live YAML).
z = (close - VWAP) / daily ATR. All features point-in-time at the 5-minute bar close; context columns spy_fo /
qqq_fo / breadth are live-supported (`context:` in YAML).

## Variants and grid (16 configs total)
A. C6A-rwr4 = Workbench copy of NM-RWR4 (<= 2 changes). Rule: close crosses above 5-min SMA50, up > 3% from the open,
   RSI14 >= 60, SMA20 slope < 0, index gate, t05s1. Grid gate {qqq (parent: QQQ above its open), brd65 (breadth > 0.65
   instead)} x window end {11:00 (parent), 11:30} = 4 (the qqq/11:00 cell = the parent rule, reference).
B. C6B-rwn3 = Workbench copy of NM-RWN3. Rule: close crosses above VWAP, above the 5-min SMA50, down > 2% from the open,
   SPY gate, t1s1. Grid gate {spy0 (parent: SPY > its open), spy950 (also SPY above its 09:50 level = 09:50 anchor,
   owner 11-14)} x window end {10:30 (parent), 11:00} = 4.
C. C6C-st3 = Workbench copy of ST3-FD. Rule: RSI5 crosses back above 20, down > 3% from the open, above VWAP, gap up
   > 1%, 09:50-15:00. Grid gate {none (parent), spyup (SPY > its open)} x geom {t1s1 (parent), t05s1} = 4.
D. C6D-upday-stall (fresh angle, parent = null -> admissible ONLY on TIER A): SPY > +0.3% from its open AND breadth >
   0.6; stock up > 3% from the open, z >= K, RSI14 >= 65; trigger RSI5 crosses below 80 (stall); t05s1.
   Grid K {0.5, 0.8} x window {09:50-11:30, 11:30-15:00} = 4.
Total configs tried = 16 (<= 24).

## Random control (not counted as configs)
For EVERY config a twin with the same state filters / gate / window / side / geometry / exit / first-hit rule, with the
trigger replaced by a deterministic pseudo-random bar draw (hash of symbol, date, tod). The per-bar probability is
calibrated on two open months (2025-06, 2026-02) from signal COUNTS only (no outcomes) so the twin fires about as often
as the real rule. The twin uses only information known at its bar (no look-ahead).

## Selection and pass bar (fixed)
- Per family the finalist = best T1 FIT avg R (testing book) among its 4 configs with >= 20 fit trades. CHECK, T2 and
  the random twins are NOT used for selection.
- Verdict = run_bench PLAN.md tiers unchanged: TIER A / TIER B "debatable / derived from <parent>" (families A-C only,
  promising parents) / REALLY BAD (not admitted) / debatable-no-parent (D: not admitted).
- Extra bar for admission: finalist T1 combined avg R > its random twin's T1 combined avg R.
- Report all 16 configs and all 16 twins with avg R, w/o best day, best-day share, day t, SPY up/flat/down, T2.
