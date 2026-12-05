# REWORK-1205 — rule-18 rework round, earnings-calendar event family (PRE-REGISTRATION, before any score)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order change.
Written Sat 2026-12-05 ~11:05 ET, committed and pushed BEFORE any outcome below is computed.

## Why this family (and not another bar recipe)
This weekend's six searches (WB night 0/18, Pyramid R5 0/76, R6 census 0/73, GEN re-mine 0/30,128, live pockets
0 of ~27,400 cells, small-cap 0/18) agree: price/volume bar recipes show no out-of-sample gross edge. The rework
round therefore takes the most promising failed backlog lineage whose mechanism uses information BEYOND bars and
whose data is already on disk (research-data `earnings_yf.parquet`: report date + AMC/BMO timing, 2014-2027,
open block only; the locked-block rows live in a separate file that is never loaded):

- Parent lineage: `guild-1110-evd1-earnings-reaction` (parked, 4 configs; 2-year TRAIN +0.078 / VALID -0.134 ATR),
  whose post-hoc AMC-fade cell became the forward-only shadow FAMC (research/guild/1110/evd1/FORWARD_AMC.md).
- Mechanism (outside evidence, SOURCES.md): the overnight window carries the earnings reaction; the regular session
  tends to trade AGAINST the overnight move (Lou-Polk-Skouras 2019 "tug of war"; Liu-Hope-Hu 2023).
- FAMC was chosen on the 2-year window (2024-26), so that window cannot judge it. T3 (2021-22) and T2 (2023-24-09)
  were never used by EVD1 / FAMC: this is the first clean-window test of the frozen FAMC rule and 5 neighbours.

Ideas that need the open owner picks are noted, NOT built (no pipelines): pre-market volume / drift (D2PM rework,
pre-market RVOL gap-and-go) -> PREMKT; SQZR2 crowded day-2 fade (FINRA short volume) -> BORROW-FREE.

## Engine (no new simulator, ENG1-A)
- Trade walk: the frozen FAMC function `research/guild/1110/evd1/famc_shadow.py::fade_trade` (gross part only):
  entry at the 09:51 one-minute open, 1.0 x ATR14 stop (R = 1 ATR14 of prior sessions), stop-first on 1-min bars,
  a minute opening through the stop fills at its open, time exit at the close of the last bar of the hold.
- Costs: **LIVE-L decides** (`research/pyramid_1124/round4_1204/r4lib.livel_cost`, as round 5/6/small-cap) + 1.2 bp
  borrow on shorts; LR8-style production cost (FAMC's own) and gross shown beside. Price >= $5 (testing book rule),
  adv20 >= $60M (FAMC), no ETPs (earnings names are operating companies), -2R per-setup daily latch on LIVE-L R
  (the ARENA rule since 12-02), <= 1 trade per symbol per session.
- Data: bench_cache T3 / T2 1-minute SIP bars + daily files (read-only copies from the Pyramid R5/R6 runs).
  The 2024-26 leg is NOT run: it is FAMC's discovery window (in-sample) and its frames are not on this machine;
  the forward FAMC shadow (sessions from 2026-11-11) stays the live-era check.
- Events: earnings_yf rows with session 'amc' -> reaction session = next trading session; 'bmo' -> the report date;
  'dmh' / 'unknown' dropped; same-symbol events < 45 days apart deduped (first kept). gap = 09:30 open / prior close - 1.

## Configurations (6, all scored on T3; only finalists go to T2, once)
| id | events | side | gap rule | extra | hold |
|---|---|---|---|---|---|
| ER1 FAMC-as-frozen | AMC | against the gap | abs(gap) >= 1% | — | 09:51 -> 15:55 |
| ER2 BMO-fade | BMO | against the gap | abs(gap) >= 1% | — | 09:51 -> 15:55 |
| ER3 AMC-big | AMC | against the gap | abs(gap) >= 3% | — | 09:51 -> 15:55 |
| ER4 AMC-held | AMC | against the gap | abs(gap) >= 1% | gap still held at 09:50 (09:50 close vs prior close same sign as gap, and >= half the gap) | 09:51 -> 15:55 |
| ER5 EARNAH-cont | AMC + BMO | WITH the gap | abs(gap) >= 1% | — (the opposite hypothesis, scout-1202-earnah1) | 09:51 -> 15:55 |
| ER6 AMC-early | AMC | against the gap | abs(gap) >= 1% | — | 09:51 -> 11:29 close |

## Gates (fixed now)
- T3 finalist: n >= 50, LIVE-L avg R > 0, LIVE-L avg R w/o best day > 0, best-day share < 50%.
- BENCH PASS (T2 scored once per finalist): T2 LIVE-L avg R > 0 and w/o best day > 0, pooled T3+T2 day-clustered
  t >= 2.0. Reported beside it: the lineage try-count bar sqrt(2 ln N) with N = 858 (EVD1 family, PLAN.md) + 4 (EVD1)
  + 1 (FAMC) + 6 = 869 -> t* = 3.68 (rule 19). A pass at t < 3.68 is "lead, forward only", not a seat.
- Even a pass cannot go live without an OWNER EXCEPTION: live trading blacks out earnings names +-4 days.
- Every config is reported (finalist or not), with gross, LR8-style, LIVE-L, w/o best day, w/o top 2, best-day share,
  day t, worst day; green % and median day are information only (rule 26).
- Locked block 2024-11-01..2025-02-28: never requested or read (asserted in code; neither window touches it).
