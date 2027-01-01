Educational only — not financial advice

# A22 cost refresh — T4: how far 2-year backtest results would move (2027-01-01)

Research only. Every cost number is **Live (paper, run 1)**, costs in, 10 journals. No 2-year backtest was re-run and no
2-year trade file or locked-block data was read. The candidate cells are an all-TEST refit that has **no out-of-sample
score**; T3 judges whether it is "better", not this track. The builder's parity gate failed by one small non-primary cell
(5-10|stop, 0.002R); this track ran on the coordinator's instruction and inherits that caveat.

## Result in short
- **A backtest charged what December Live cost would lose about 0.014R per trade** (realised minus frozen LIVE-L,
  12,065 TEST trades, 21 sessions 12-02..12-31; 90% range +0.008 to +0.019R, per-session t 4.4). The range comes from
  21 sessions and is somewhat too narrow.
- **It is almost all in stop exits: +0.046R per stopped trade** (range +0.041 to +0.052, t 10.7, n 3,314). Market exits
  +0.006R (range -0.002 to +0.013, straddles zero). Target exits **-0.010R** (LIVE-L now slightly over-charges them).
- The three mixes agree on the size when measured from realised cost: **FIT-period Live mix +0.015R, TEST-period Live mix
  +0.014R, even grid +0.014R.** With the candidate refit instead: +0.017 / +0.014 / +0.027R. So the range to quote is
  **+0.014 to +0.027R per trade**, and the +0.027 top end leans on grid points with almost no December trades (below).
- Longs and shorts: the cells have no side term, so the candidate moves both about the same (long +0.015, short +0.013 on
  the TEST mix; +0.017 both on the FIT mix). Realised cost says shorts drifted more: **short +0.019R** (range +0.007 to
  +0.030, t 3.5) vs **long +0.009R** (range +0.002 to +0.016, per-session t only 0.7, so not solid).
- A backtest's movement depends on how often it stops out: roughly **0.046 x stop share + 0.006 x market-exit share -
  0.010 x target share**. With the rest split evenly: 30% stops = about +0.012R, 50% stops = about +0.022R; all stops = +0.046R.

## 1. Realised December cost minus the frozen charge, by price and exit kind (main number, AMENDMENTS A12)
Realised cost clipped at the frozen A1 bounds (-0.379R / +0.608R). Positive = backtests under-charge. Range = session
bootstrap, 2,000 draws, seed 20270101, 5 / 95 (somewhat too narrow with 21 sessions). t = t of the per-session mean.

| price | stop exits | market exits | target exits |
|---|---|---|---|
| $5-10 | +0.032 (-0.015..+0.069), n 148, info only | +0.021 (+0.005..+0.036), n 277 | -0.005 (-0.029..+0.019), n 79, info only |
| $10-20 | **+0.044** (+0.025..+0.063), t 2.8, n 249 | +0.003 (-0.008..+0.013), n 537 | -0.017 (-0.033..+0.001), n 228 |
| $20-50 | **+0.034** (+0.024..+0.045), t 6.3, n 816 | +0.010 (+0.003..+0.016), n 1,530 | -0.014 (-0.025..-0.006), n 540 |
| $50-100 | **+0.053** (+0.039..+0.066), t 5.8, n 799 | +0.011 (+0.000..+0.021), n 1,518 | +0.002 (-0.012..+0.014), n 572 |
| $100+ | **+0.051** (+0.040..+0.063), t 6.5, n 1,302 | -0.001 (-0.015..+0.014), n 2,498 | -0.013 (-0.022..-0.005), n 972 |

All four primary stop cells are above +0.03R with a range that excludes zero. Whether they are formal MISS cells, and
whether it is mix or drift, is T1's call; this table is only the size. Full table with sides and account groups:
`movement_cells.csv` (Testing accounts +0.011R, Graveyard +0.019R pooled).

## 2. Candidate cells minus frozen cells on the grid (secondary; candidate UNVALIDATED)
`movement_grid.csv`: 5 price buckets x 8 stop widths (25..500 bp) x 3 kinds = 120 points, with the number of December
trades near each width. **Only 74 of the 120 points have 30 or more December trades nearby.** On those 74 the movement is
-0.038 to +0.070R (stops +0.006..+0.070, mean +0.042; market -0.011..+0.034, mean +0.009; targets -0.038..+0.023, mean
-0.013). The other 46 points are extrapolation and include absurd values (-0.34R to +0.54R at 25 bp in the $5-10
bucket, where December has zero trades). Do not read those as costs.

| mix | candidate minus frozen | realised minus frozen |
|---|---|---|
| FIT-period Live trades (32,111; 36% stops, 28% market, 36% targets) | +0.017 | +0.015 |
| TEST-period Live trades (12,065; 27% stops, 53% market, 20% targets) | +0.014 | +0.014 |
| even grid (A12: 5 prices x 35 / 75 / 150 / 300 bp x 3 kinds) | +0.027 | +0.014 (plain mean of the 15 cells) |
| [added] even grid over the 8 task widths | +0.026 | n/a |
| [added] same, only the 74 points with December trades nearby | +0.014 | n/a |

By kind on the FIT mix: stops +0.047, market +0.007, targets -0.005 (candidate). December's exit mix (20% targets) is
unlike the fit period and unlike most backtests, so the FIT mix is the better guide for older studies.
In-sample check: realised minus candidate on TEST = -0.0005R (as it must be; it proves nothing about next month).

## 3. [added] cuts, no verdict (movement_added.csv)
- The stop movement is **not** the trailing-stop (holdtr) family the builder flagged: stops without holdtr +0.045R
  (n 2,764), holdtr stops +0.051R (n 550). In the fit window non-holdtr stops were -0.002R.
- It is the same in both halves: 12-02..12-16 +0.047R, 12-17..12-31 +0.045R. It already shows in the GAP days (+0.029R, n 423).
- On stopped trades both parts rose: entry part +0.008R (FIT) -> +0.038R (TEST), exit part +0.113R -> +0.134R
  (unclipped means). Why the entry part rose is for T1 / T2; AMENDMENTS A8 says it cannot be share-count arithmetic.

## 4. Who is exposed
- Mentions of cells_live.json / predict_R / "LIVE-L" sit in **62 research folders**; **32 of them hold Python that reads
  the cells or calls predict_R** (51 .py files), led by steady_1201, pyramid_1124, bdi, forward and workbench.
- `mcf/report/missed_whatif.py` (the dashboard "Missed (what-if)" figure) says "LIVE-L" but **does not read the cells**:
  it hard-codes backtest costs plus a time-of-day multiplier, x3 under $5 and 1.2 bp borrow (the LR8-research basis).
  A cell refresh would not move it. By the fit's own validation that basis under-charges by about 0.04R, so that figure is
  already more lenient than the cells. Naming fix worth a backlog line; nothing changed here.
- `exposed.csv`: **45 published avg R figures after LIVE-L, copied by hand from 15 NOTES / REPORT / RESULTS files in 13
  folders. None was re-run, no study is re-judged, and each study's own exit mix is unknown**, so the count is against
  several movement sizes. 32 figures are negative (more cost only makes them more negative), 13 positive.

| movement assumed | positive figures smaller than it (sign could flip) | any figure with \|avg R\| smaller |
|---|---|---|
| +0.014R (December pooled) | 2 of 45 | 4 |
| +0.017 to +0.019R (FIT mix / top of range) | 4 of 45 | 6 |
| +0.027R (even grid, candidate) | 4 of 45 | 9 |
| +0.046R (a backtest that always stops out) | 4 of 45 | 9 |

  The 4 positive ones are +0.001, +0.011, +0.014 and +0.017. Their sources already call all four failed or "not evidence",
  so no published pass rests on a margin this thin. The next smallest positive figure is +0.050. The 3 largest positive
  figures (+0.42 to +0.49) are Live records re-costed at LIVE-L, not backtests. Source labels in the csv are the source's own.
- No setup record is cited as evidence here, so no avg R w/o best day / best-day share / day t table applies; the
  figures in exposed.csv are copied margins only.

## 5. What a backtest user should do now (conditional on T1 and T3, which this track cannot see)
1. **If T1 says the stop drift is real and T3's refit is not "better": keep the frozen cells and add +0.045R to every
   stop-exit trade.** Charge market and target exits as now; do not hand back the -0.010R on targets ("underestimate
   potential, not overestimate"). On a fit-period mix that is about +0.016R per trade.
2. **If only a flat number is wanted: add +0.015R per trade** (+0.03R for a setup that stops out on more than half its
   trades).
3. **If T3's refit is "better": use its candidate file, but only for stop widths of about 50-300 bp** ($5-10 and $10-20
   names: 100 bp and wider). Outside that, fall back to rule 1.
4. **If T1 says PASS or "mix, not drift": keep the frozen cells unchanged** and quote +0.014R as the known December gap.
5. Old reports need no re-run on this evidence: at most 4 of 45 published figures sit inside the movement and all 4 were
   already written off. A new result within about +0.03R of zero should be read as "zero" until the cells are refreshed.

Rule changes inside the window (ledger): 12-02 ARENA (1R halved, one rulebook, seat moves), 12-03 halt scale, 12-20
one-pool judging. One month of paper fills, holiday weeks included; a refit needs a second month before adoption.

## Configurations
Cost models scored: **2** (frozen LIVE-L with A1 bounds; the all-TEST candidate refit, spec v1). Reporting cuts of those
two: cells, sides, kinds, account groups, three mixes. **[added], no verdict: 5** (8-width even grid; the same on
supported points only; stops by holdtr family; TEST stops by half; entry / exit part of stopped trades).

## Files
`move.py` (everything; `python move.py`), `movement_grid.csv`, `movement_cells.csv`, `movement_mix.csv`,
`movement_added.csv`, `exposed.csv`, `move.json`, `movement.png`, `cells_candidate_T4_UNVALIDATED.json` (this track's
own copy of the all-TEST refit; not a proposal, T3 owns the named candidate file).
