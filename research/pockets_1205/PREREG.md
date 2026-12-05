# Live-pocket miner (overnight 2026-12-05) — pre-registration

Educational only — not financial advice. Research only: no config, ledger, account, order or assignment change.
Locked block 2024-11-01..2025-02-28 never read (every bar loader filters it). Written and committed BEFORE any
condition was scored (only whole-record means were looked at while loading: 39,288 live paper trades, 258 setups,
mean R raw −0.109, LR8 −0.158, LIVE-L −0.229).

## Question
Do entry-time CONDITIONS (not setups) carry an after-cost edge across many setups, in both live halves, and does the
same condition hold on clean history (T3 2021-22, T2 2023-24-09) and on 2024-26?

## Data
- Live: trades joined to runs.kind='paper' in the 10 journals (mcf-data, -testing, -testing2, -explore1, -livelab,
  -testingd, -testinge, -testingf, -gen, -graveyard), dates 2026-10-06..2026-12-04, rows with an exit and a risk.
- Discovery half D = 2026-10-06..2026-11-13. Live check half C = 2026-11-16..2026-12-04.
- Costs: LIVE-L decides. Live LIVE-L = raw broker R − r4lib.livel_cost(entry price bucket × exit kind, stop width)
  − 1.2 bp borrow on shorts (stricter than LR8; ≈ 2× LR8 on target-heavy $100+ names). LR8 (`mcf.costs.with_cost_r`,
  config/default.yaml) shown next to it.
- Features from 1-minute bars strictly BEFORE the entry minute (features.py). "Aligned" = multiplied by side
  (+ = in the trade's direction).

## Condition grid (fixed bins, set before scoring)
| id | feature | bins |
|---|---|---|
| tod | entry time | 09:30-10:00, 10:00-10:30, 10:30-11:30, 11:30-13:30, 13:30-15:00, 15:00+ |
| side | side | long, short |
| spy | SPY return open→entry (raw) | <−0.5%, −0.5..−0.15, −0.15..0.15, 0.15..0.5, >0.5% |
| spyal | same, aligned | same bins |
| spy30 | SPY last-30-min return, aligned | <−0.2%, −0.2..−0.05, −0.05..0.05, 0.05..0.2, >0.2% |
| px | entry price | 5-10, 10-20, 20-50, 50-100, 100-200, 200+ |
| rvol | cum. volume to entry ÷ mean of prior 10 sessions at same minute | <0.7, 0.7-1, 1-1.5, 1.5-2.5, 2.5+ |
| gapal | open gap vs prior close, aligned | <−2%, −2..−0.5, −0.5..0.5, 0.5..2, >2% |
| vwapal | distance from session VWAP, aligned | <−1%, −1..−0.3, −0.3..0.3, 0.3..1, >1% |
| atrp | daily ATR14 (prior days) ÷ prior close | <2%, 2-3, 3-4.5, 4.5-7, 7%+ |
| sprd | quoted spread bps at entry (live only, not bench-verifiable) | <3, 3-8, 8-15, 15+ |
| secal | sector ETF return open→entry, aligned (steady_1201 sector map) | <−0.5%, −0.5..0, 0..0.5, >0.5%, unmapped |
| dow | weekday | Mon..Fri |
| mext | minutes since the day's extreme IN the trade direction (long: HOD, short: LOD) | 0-2, 3-15, 16-60, 61-180, 180+ |
| mopp | minutes since the OPPOSITE extreme (long: LOD, short: HOD) | same |
| dayal | stock return open→entry, aligned | <−2%, −2..−0.5, −0.5..0.5, 0.5..2, >2% |
| wid | stop width, bps of price | <30, 30-60, 60-100, 100-200, 200+ |
| rpos | position in the day's range so far, aligned (long: (c−L)/(H−L), short: 1−that) | <0.2, .2-.4, .4-.6, .6-.8, .8+ |

Information only, never selectable (outcomes, not knowable at entry): exit type, MFE speed. Day-level consistency
(median day R, share of green days) is reported for every pocket as information and is NOT a selection criterion
(rule 26: no books by green %).

Cells scored: every 1-way level and every 2-way level pair among the 18 features (count reported exactly).

## Selection rule (live, LIVE-L)
A cell SURVIVES discovery if ALL hold:
1. n ≥ 150 in D and n ≥ 100 in C, ≥ 8 traded sessions in each half;
2. avg R > 0 in D AND in C; avg R w/o best day > 0 in D AND in C;
3. ≥ 10 distinct setups in the cell, ≥ 5 of them with ≥ 5 trades and positive avg R (whole live record);
4. avg R with the largest-|R|-contributing setup removed > 0 (whole live record).
Survivors are ranked by min(day t in D, day t in C). Bench queue: up to 12 survivors (ranked; 1-way survivors first
if any) excluding the bench-unverifiable `sprd` feature (spread pockets are reported live-only). If fewer than 3 cells
survive, the queue is filled with the best near-misses that meet 1, 2 and 3 on avg R only (labelled NEAR-MISS, they
can still pass the bench bar but are flagged).

## Bench translation (verification)
A pocket = a filter on entry-time features. Applied to the trades of the 58 WB-TOP30 roster setups (the live signal
families; blocks_live.json) built by the round 5 engine (r5lib / evalx / bench10, ENG1-A, no new simulator) on T3,
T2 and 2024-26 (FIT + CHECK, wbt raw hits, locked block filtered). Features recomputed on the window's own 1-min
cache with the same features.py. The filter is applied BEFORE the testing book (slots, −2R latch on LIVE-L R), so
the book sees only pocket trades. Caches are read only (bench_cache from pyramid-r6).

## BENCH PASS bar (all)
LIVE-L avg R > 0 on T3 AND T2; avg R w/o best day > 0 on each; best-day share < 50% on each; pooled (T3+T2) day t
≥ 2.0; 2024-26 avg R ≥ 0; ≥ 0.1 trades/session (pooled). A pass becomes a deploy stub under
research/pockets_1205/deploy/ (admission rule applies; nothing placed here).

## Remedy view (report only)
A cell with avg R < 0 in D and C (LIVE-L) and ≤ −0.05 on both T3 and T2 among the queue-tested or the 6 most
negative live cells (1-way, n ≥ 300) is a NEGATIVE pocket. For each live setup with ≥ 10 trades in it: avg R per
trade with vs without those trades; count improving / worsening and by how much. No gate is proposed for proven
setups; no live change.

## Accounting
Every cell scored counts as a configuration. Bench runs count separately. All results reported, pass or fail.
