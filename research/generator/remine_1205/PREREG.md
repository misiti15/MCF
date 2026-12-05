# GEN RE-MINE 2026-12-05 — pre-registration (written before any scoring)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order change.
Locked block 2024-11-01..2025-02-28 is never read (every loader asserts it). Costs always in (LIVE-L decides).

## Why
Pyramid round 5 (research/pyramid_1124/round5_1205/REPORT.md) showed the Setup Generator mined the open 2-year
window; its picks failed on the clean windows T3 (2021-01-04..2022-12-30) and T2 (2023-01-03..2024-09-13).
This run mines ONE clean window (T3) and checks on the others in a fixed order.

## Windows (data read-only; caches built by the pyramid-r6 agent, never by this run)
| Role | Window | Use |
|---|---|---|
| MINE | T3 2021-01-04..2022-12-30 | the only window the search sees |
| CHECK 1 | T2 2023-01-03..2024-09-13 | scored only for the pre-registered finalists |
| CHECK 2 | 2024-26 = FIT (2024-10, 2025-03..2025-09) + CHECK (2025-10..2026-10-08) | third window, finalists only |

## Search space (declared up front)
The existing generator grammar, `mcf/research/generator/spec.py` `random_spec` (7 time windows, 4 context columns
with their fixed thresholds, 1-2 triggers + 0-2 state filters from the IND table at the T3 quantiles QUANT_LO/HI,
one condition per indicator group, ADV floors $20/50/95/150M), with these declared changes:
1. **Geometry** restricted to the three frame-label geometries t05s1, t1s1, t1s05 (R = 0.25 x daily ATR). hold /
   holdtr are not drawn (the T3 frames carry no 15:05-15:55 tail rows for a fast screen).
2. **Side** drawn short with p = 0.60, long with p = 0.40 (owner 60/40 short lean).
3. **Cost floor (new element):** if the atr_d_pct group is not already drawn, with p = 2/3 add
   `atr_d_pct >= 2.0` or `atr_d_pct >= 3.0` (equal odds; R width >= 50 / 75 bps), since LIVE-L cost per R falls
   with R width. A spec may then hold up to 6 conditions incl. the window.
4. Thresholds are taken from the T3 quantile table (a fixed 400k-row sample of T3 universe rows), never from T2 or 2024-26.
5. Specs whose canonical key is already in research/generator/registry.jsonl are skipped (not scored, not counted)
   and redrawn.

## Draws
**N = 8,000 scored configurations** (seed 20261205; 4,800 short / 3,200 long targets by the side draw).
Every scored spec counts toward N. The threshold below uses N = 8,000 even if fewer are scored (never lowered).
No grammar change after the first score; any further idea would be a new pre-registered addendum with its own count.

## Stage A — mining screen on T3 (frame-label screen, engine = r4lib.outcomes on the T3 lab frames)
Trades: first qualifying 5-minute bar per symbol-day (bar close in window, conditions, ADV floor, ATR > 0, price >= $5,
no earnings blackout in the screen; the exact engine handles it as in round 5). Gross R from the frame labels, LIVE-L cost (primshorts_1126
cells_live.json via r4lib.livel_cost) + 1.2 bp borrow on shorts. LR8 and gross shown beside.
Fitness gate (all): n >= 50 and >= 0.1 trades/session over 503 sessions; LIVE-L avg R > 0; avg R without best day > 0;
best-day share < 50%; fitness = day-clustered t (t of per-session summed R, r4lib.dstats).
**Finalists:** the 40 highest-fitness gate-passers, picked greedily so each has symbol-day overlap < 0.60
(|A∩B| / min(|A|,|B|)) with every higher-ranked pick on T3, and overlap < 0.60 with the live roster
(wbt blocks_live.json raw hits, 2024-26 symbol-days) checked on 2024-26 signal days.

## Stage B — exact engine (WB-TOP30-1204 / round-5 r5lib: own GEN module, 1-minute walk, testing-account book, LIVE-L latch)
All 40 finalists (rank order if time runs out; unscored ones reported as unscored) on T3, then T2, then 2024-26.

## Deflated-t threshold (T3)
t* = expected maximum of N iid N(0,1) (Bailey / Lopez de Prado SR0):
a = sqrt(2 ln N); t* = a - (ln ln N + ln 4π)/(2a) + γ/a, N = 8,000 → **t* = 3.82**.

## BENCH PASS (all required; exact engine, LIVE-L book)
- avg R > 0 on T3 AND on T2;
- avg R without best day > 0 on each of T3 and T2;
- best-day share < 50% on each of T3 and T2;
- pooled T3+T2 day-clustered t >= 2.0 AND T3 day t >= t* = 3.82;
- 2024-26 (FIT+CHECK) avg R >= 0;
- >= 0.1 trades/session (T3 and T2 each).
Anything else is NOT a pass (called "near miss" with the failed condition named).

## Reporting
Draws scored, threshold, pass count; top 10 by pooled T3+T2 day t with per-window avg R (LIVE-L / LR8 / gross),
avg R w/o best day, best-day share, day t, w/o top-2 days, green-day % and median day R. Green-day % and median day R
are information only, never a selection input (rule 26). Passers get deploy stubs (GEN module + YAML block) under
deploy/ for the Sunday 18:07 seat fill, which applies the admission rule; this run places nothing.
