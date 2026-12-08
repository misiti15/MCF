Educational only — not financial advice.

# OV-07 "Options as a crystal ball" — FAIL (6 configs, pre-registered in PREREG.md)

**Source / engine:** 2-year backtest-type history (GLOSSARY): Alpaca OPRA daily option bars + the swarm_1207 harness
1-minute stock caches, trades by harness `stock_r` (09:50 entry, 1-ATR stop, exit 15:55, LR8 costs). Not Live / Shadow.
Locked block 2024-11-01..2025-02-28 never requested. No live rule changes apply (history only; ARENA 12-02 /
HALT-SCALE-1202 12-03 do not touch these numbers).

**Feasibility (the useful part).** Alpaca serves historical OPRA option bars from 2024-02 by generated OCC symbol (no historical
contract list, no historical IV / greeks / open interest — bars only). 94 names, +/-10% strikes, Friday expiries <= 14 days out:
11,991 GET requests in 262 s, 95 MB. Cheap; a full-chain version is feasible too.

**Failures first — TEST (2025-10-01..2026-12-03, 296 sessions, scored once), R per trade after costs:**

| config | direction (from TRAIN) | n | avg R | day t | w/o best day | w/o top 2 | random side |
|---|---|---|---|---|---|---|---|
| C1 call/put ratio vs 20d | long top / short bottom | 11,215 | -0.022 | -4.25 | -0.023 | -0.024 | -0.028 |
| C2 unusual option volume | short top / long bottom | 11,215 | -0.017 | -3.71 | -0.018 | -0.019 | -0.029 |
| C3 change in ATM IV | short top / long bottom | 10,425 | -0.022 | -4.05 | -0.023 | -0.024 | -0.014 |
| C4 C1 among unusual-volume names | long top / short bottom | 3,909 | -0.029 | -3.73 | -0.031 | -0.032 | -0.021 |
| C5 calls + rising IV combo | short top / long bottom | 10,421 | -0.018 | -3.35 | -0.020 | -0.021 | -0.019 |

Best-day share: n/a (all totals negative). Baselines TEST: all long -0.026R, all short -0.010R.
TRAIN (2024-03..2025-09, 293 sessions) already showed no signal: top-minus-bottom 09:50->15:55 move |t| <= 0.93 for every config.
TEST top-minus-bottom moves: -0.007 / -0.003 / +0.011 (t 1.06, opposite to the TRAIN direction) / -0.021 / -0.001 ATR.
Size check S1: Spearman(unusual volume, |09:50->15:55 move|) = 0.002 TRAIN / 0.009 TEST — none.
Not pre-registered, descriptive only: unusual option volume and rising IV go with bigger overnight gaps (Spearman vs |gap|
0.08 / 0.07 TRAIN, 0.05 / 0.07 TEST) — the information is spent by the open.

**Plain words.** Yesterday's options tape does not help pick today's post-09:50 direction or size; what the options crowd
knows is in the gap, and MCF never trades the open. Every version lost about as much as random side-picking (the costs).

**Caveats.** ATM IV back-solved from non-synchronous daily closes (noisy); Friday expiries only (SPY/QQQ/IWM dailies missed);
near-term, near-the-money volume only; daily data only (intraday options flow was not tested).

**Next step.** Drop daily options flow as a 09:50 signal. A cheap optional follow-up through the backlog: "unusual option volume +
rising IV" as a context tag on gap setups (it weakly flags bigger gaps). Intraday same-day options flow is a separate idea.

Files: PREREG.md, fetch_opts.py, score.py (uses ../OV-08/build_targets.py, ../OV-08/ovstats.py), scores.json, results.json.
