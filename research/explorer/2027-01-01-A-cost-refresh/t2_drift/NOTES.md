Educational only — not financial advice

# A22 cost refresh — track T2 "where did it move" (2027-01-01)

Research only, information track (secondary in PREREG; T1 owns the verdict). Every number is **Live (paper, run 1)**,
10 journals, costs in. FIT = 10-14..11-25 (31 sessions, 32,111 trades), TEST = 12-02..12-31 (21 sessions, 12,065 trades).
Total cost is clipped at the frozen A1 bounds (-0.379R / +0.608R); the parts (entry, exit, fees) are clipped at their own
FIT 1st / 99th percentile, so they add up to the total only to about 0.001R. Ranges = 90% session-clustered bootstrap,
2,000 draws (TEST dates seed 20270101, FIT dates seed 20270102, drawn independently); with 31 / 21 sessions the ranges are
somewhat too narrow. "t" in the csv files is the t of the per-session means (unweighted, so its sign can differ from a
pooled difference near zero). Rule changes inside the windows: 11-20 stop-price rounding (housekeeping), 11-23 burst
brake, 12-02 ARENA (1R halved, one rulebook, seat moves), 12-03 halt scale. No setup's R record is cited here (cost
numbers only), so no avg-R-without-best-day table applies.

## Short answer
1. **Pooled realised cost rose a little: 0.1136R -> 0.1208R per trade (+0.007R, range -0.003..+0.017).** In bps of
   price it rose 13.0 -> 14.4 bps (+1.4, range +0.4..+2.5); in cents per share it is flat (15.6c -> 15.6c).
2. **The small pooled number hides two opposite moves.** Inside like-for-like cells cost rose about **+0.013 to +0.016R**
   (range +0.003..+0.023), and a cheaper trade mix took back **-0.006 to -0.009R** (fewer stop and target exits, more
   flatten exits: market exits 28% -> 53% of trades).
3. **The rise is in the stop exits.** Stops cost 0.128R in FIT and 0.173R in TEST (+0.045R, range +0.029..+0.060); the
   frozen cells still predict 0.127R, so stops are under-charged by 0.046R. Market exits +0.007R (range includes zero),
   target exits got cheaper (-0.014R, range -0.024..-0.004).
4. **ARENA's halved size is not the cause.** Fees per share are identical at the same price (e.g. $50-100 stops 3.84c ->
   3.82c), accounts whose risk $ per trade was cut did no worse than accounts where it did not move (difference
   -0.006R, range -0.017..+0.005), and the Graveyard, which is not under ARENA, shows the largest exit-cost rise.
5. **Two dated, nameable things sit under the stop move** (both [added], no verdict):
   - quick stop-outs became rare: stops inside 15 minutes were 18.1% of FIT stops and 9.7% of TEST stops. Those trades
     have a *negative* cost against the decision close (-0.10R under 5 minutes) because the fill was already better
     than the bar close; losing them raises the stop average by about 0.010R.
   - stop exit slip stepped up on **11-20**, the day stop prices started rounding away from the price (ledger
     2026-11-20-stop-rounding): median slip 1.7c -> 2.6c -> 2.8c per share, stops filled at or better than the model
     17.9% -> 9.4% -> 6.4%. Only 4 of the 31 FIT sessions carry that rule.
6. The stop-width mix moved wider but the a/width term is not what broke: at the FIT price x kind mix it moves the
   prediction by -0.001R.

## (a) Entry part and exit part, FIT vs TEST (a_components.csv, a_contrasts.csv, drift.png)
R per trade; change with its 90% range.

| exit kind | n FIT / TEST | total FIT -> TEST | entry part | exit part | LIVE-L predicted | E (pred - real) in TEST |
|---|---|---|---|---|---|---|
| all | 32,111 / 12,065 | 0.114 -> 0.121 (+0.007, -0.003..+0.017) | 0.049 -> 0.052 (+0.003, -0.004..+0.009) | 0.059 -> 0.063 (+0.005, -0.001..+0.011) | 0.114 -> 0.107 | -0.014 (-0.021..-0.006) |
| stop | 11,459 / 3,314 | 0.128 -> 0.173 (+0.045, +0.029..+0.060) | 0.011 -> 0.038 (+0.027, +0.015..+0.040) | 0.111 -> 0.125 (+0.014, +0.006..+0.022) | 0.128 -> 0.127 | -0.046 (-0.060..-0.033) |
| market | 9,096 / 6,360 | 0.094 -> 0.101 (+0.007, -0.004..+0.019) | 0.049 -> 0.051 (+0.002) | 0.041 -> 0.048 (+0.007, -0.001..+0.015) | 0.094 -> 0.095 | -0.006 (-0.015..+0.004) |
| target | 11,556 / 2,391 | 0.114 -> 0.100 (-0.014, -0.024..-0.004) | 0.088 -> 0.075 (-0.012, -0.021..-0.003) | 0.020 -> 0.017 (-0.003) | 0.114 -> 0.110 | +0.010 (+0.001..+0.019) |

Finer split, all trades, R: entry fill vs decision close 0.039 -> 0.042; entry fees 0.011 -> 0.010; exit fill vs engine
fill **0.021 -> 0.031 (+0.010, +0.005..+0.014)**; exit fees 0.037 -> 0.031 (-0.005: fewer stops, wider stops);
borrow 0.006 -> 0.006.

The same in bps of price and cents per share (winsorised means):

| | entry slip bps | exit slip bps | exit fees bps | total bps | entry slip c | exit slip c | total c | total c, median |
|---|---|---|---|---|---|---|---|---|
| all FIT -> TEST | 4.8 -> 5.2 | 2.6 -> 3.8 | 4.0 -> 3.7 | 13.0 -> 14.4 | 6.9 -> 6.5 | 3.2 -> 4.2 | 15.6 -> 15.6 | 6.1 -> 7.4 |
| stop | 0.2 -> 3.0 | 5.0 -> 6.9 | 6.6 -> 6.4 | 13.3 -> 18.1 | 1.8 -> 4.7 | 6.0 -> 7.3 | 15.0 -> 19.3 | 6.2 -> 9.7 |
| market | 5.7 -> 5.4 | 2.8 -> 3.6 | 2.9 -> 3.0 | 13.1 -> 13.6 | 8.4 -> 6.6 | 3.8 -> 4.2 | 16.1 -> 14.4 | 6.5 -> 6.8 |
| target | 8.8 -> 7.8 | 0 -> 0 | 2.2 -> 2.1 | 12.7 -> 11.7 | 10.7 -> 8.6 | 0 -> 0 | 15.9 -> 13.5 | 5.6 -> 6.3 |

Ranges for stops: entry slip +2.9 bps (+1.6..+4.1), exit slip +2.0 bps (+1.1..+2.9), total +4.8 bps (+3.2..+6.5).
Clipped at the A1 bounds: low end 1.00% -> 0.41% of trades, high end 1.00% -> 1.04% (stops: low 2.06% -> 0.36%,
high 1.50% -> 2.20%). GAP (3 sessions, 2,028 trades, information): total 0.106R, stops 0.152R.

## (b) Mix shift vs real drift (b_mix.csv, b_mix_shares.csv)
Pooled change +0.0073R, split two ways (FIT weights / TEST weights):

| cells used for the re-weighting | within-cell drift | mix |
|---|---|---|
| exit kind (3) | +0.013 (+0.003..+0.022) / +0.013 | -0.006 (-0.009..-0.002) / -0.006 |
| price x kind (15) | +0.013 (+0.003..+0.022) / +0.014 | -0.006 / -0.006 |
| **price x kind x width (60)** | **+0.016 (+0.009..+0.023) / +0.013 (+0.006..+0.020)** | **-0.009 (-0.016..-0.002) / -0.006 (-0.011..0.000)** |
| + account group (120) [added] | +0.012 / +0.012 | -0.005 / -0.005 |
| + side (120) [added] | +0.016 / +0.013 | -0.008 / -0.005 |

- TEST trades at the FIT mix would have cost 0.130R, not 0.121R. So mix explains none of the rise: it hides about half
  of the real drift. Entry part within cells +0.005 to +0.007R; exit part within cells +0.007R.
- The model follows the mix correctly: the frozen prediction falls 0.0065R and all of it is mix (within-cell change of
  the prediction 0.000R). So E is a pure within-cell number: E at the FIT mix -0.0155R vs pooled -0.0137R (same class).
- What moved in the mix: market exits 28.3% -> 52.7%, stops 35.7% -> 27.5%, targets 36.0% -> 19.8%; entries before
  10:30 27.4% -> 14.1%; width under 50 bp 10.8% -> 7.9%, 200 bp+ 22.6% -> 25.6%; price buckets and long / short share
  unchanged (52% long both); Testing A 17.7% -> 7.2%, Testing G 13.8% -> 5.0%, Graveyard 34.7% -> 35.8%.

## (c) ARENA: did halving the share count change cost in R? (c_*.csv)
**Did 1R really halve everywhere?** No. Median risk $ per trade (shares x per-share risk), 11-16..11-25 vs TEST:
Testing H $51.9 -> $6.1 (x0.12), Testing G $13.9 -> $6.1 (x0.44), A $8.7 -> $4.7 (x0.54), E x0.59, Setup Generator
x0.74, B x0.74, F x0.88, **Graveyard $5.5 -> $5.1 (x0.94), Testing D x1.01, Testing C x1.04**. After 12-07 every
account sits at about $4-8 per trade (c_risk_usd_by_account_week.csv).

- **Dose-response [added]:** accounts with risk $ about unchanged (Graveyard, C, D, F): cost +0.009R (-0.002..+0.019).
  Accounts where it was cut (Setup Generator, A, B, E, G, H): +0.003R (-0.010..+0.014). Cut minus unchanged
  **-0.006R (-0.017..+0.005)**: no sign that smaller size costs more. By part the two groups differ: the entry part rose
  in the cut group (+0.009 vs -0.004, difference +0.013, +0.003..+0.022) and the exit part rose in the unchanged group
  (+0.011 vs -0.003, difference -0.015, -0.020..-0.009). The groups hold different setups, so this is mix, not size.
- **Same account x same setup on both sides of 12-02** (38 pairs with >= 20 trades each side, 34% of TEST trades, TEST
  weights): 0.094R -> 0.109R, **+0.015R (-0.003..+0.034)**; holding exit kind as well (74 cells) +0.009R
  (-0.009..+0.030); holding exit kind and width bucket (156 cells) +0.007R (-0.008..+0.025). Same setup x kind in any
  account (179 cells, 66% of TEST): +0.009R (-0.003..+0.019), of which exit part +0.008R (+0.000..+0.015).
  Every range includes zero: a rise of about 0.01R inside the same setups is likely but not shown.
- **Fixed per-share minimums:** fees per share at the same price and exit kind did not change (cents per share, FIT ->
  TEST: $10-20 stops 2.21 -> 2.20; $20-50 stops 2.44 -> 2.46; $50-100 stops 3.84 -> 3.82; $20-50 market 1.45 -> 1.45;
  $5-10 market 1.12 -> 1.12). Inside 100 price bins x kind x side the fee in bps moves 0.09 bps per unit of 1 / shares
  (5 shares instead of 10 = +0.009 bps): nothing is charged per order. A8 holds in the data. Total fees in R fell
  (exit fees 0.037 -> 0.031) because of fewer stops and wider stops.
- By share count (information; share count tracks price): 1 share 0.113 -> 0.139R, 2 shares 0.123 -> 0.138R, 3-5
  0.119 -> 0.131R, 6-10 0.111 -> 0.110R, 11-20 0.105 -> 0.104R. The 1-5 share trades are the $100+ names, where the
  stop cell moved most; it is the price bucket, not the order size (see the dose-response above).
- Per account, cost change FIT -> TEST (range): Graveyard +0.016 (+0.003..+0.030), Testing F +0.032 (+0.010..+0.055),
  Testing B +0.034 (+0.009..+0.053), Testing A +0.017 (+0.001..+0.032), Testing E +0.019, Setup Generator +0.010,
  Testing C -0.008, Testing G -0.015, Testing H -0.018, Testing D -0.027 (-0.046..-0.008). Testing (all 9 together)
  +0.002 (-0.009..+0.013). Graveyard's rise is all exit part (+0.020, +0.012..+0.028). 10 accounts at 90% give about
  one range exclusion by chance.

## (d) Other cuts (d_cuts.csv, d_weeks.csv, d_holiday.csv, d_sessions.csv)
- **By week** (cost R / E): FIT weeks 0.130, 0.122, 0.129, 0.125, 0.113, 0.104, 0.091 (E within +/-0.005 each);
  11-30 week 0.106 / -0.003; **12-07 0.130 / -0.024; 12-14 0.123 / -0.017**; 12-21 (holiday) 0.117 / -0.010; 12-28
  (holiday) 0.135 / -0.013. For stops alone E by week: +0.015, +0.007, -0.017, -0.008, -0.011, +0.024, -0.009 (FIT);
  -0.035, -0.056, -0.051, -0.028, -0.051 (from 11-30). The stop gap opens in the GAP week and stays.
- **Holiday weeks (12-21..12-31, 8 sessions, 3,110 trades) vs early December (13 sessions, 8,955):** cost 0.126R vs
  0.119R, +0.007R (-0.007..+0.022); at the early-December price x kind x width mix the difference is -0.000R
  (-0.008..+0.009). E -0.012 vs -0.014. The holiday weeks are not different.
- **Time of day:** before 10:30 cost 0.121 -> 0.119R (E 0.000); 10:30-12:00 0.120 -> 0.129R (E -0.021); 12:00-14:00
  0.102 -> 0.114R (E -0.011); from 14:00 0.096 -> 0.112R (+0.016, +0.001..+0.030; E -0.012).
- **Stop width:** under 50 bp 0.159 -> 0.197R (+0.038, +0.014..+0.060); 50-100 bp 0.138 -> 0.158R (+0.020,
  +0.009..+0.031); 100-200 bp 0.109 -> 0.118R (+0.009, +0.001..+0.017); 200 bp+ 0.062 -> 0.058R (-0.004). The rise
  is in tight stops, where a cent is a bigger share of the risk.
- **Spread at entry** (FIT quartiles): <= 4.2 bp 0.090 -> 0.089R; 4.2-8.6 bp 0.108 -> 0.109R; 8.6-15.1 bp 0.123 ->
  0.138R (+0.015, +0.003..+0.026); > 15.1 bp 0.134 -> 0.145R (+0.011, -0.001..+0.022). The rise is in the wider-spread
  half. Standing misfit the cells never had: E by spread in FIT is +0.042 / +0.007 / -0.013 / -0.037, in TEST
  +0.033 / +0.001 / -0.033 / -0.053 (LIVE-L has no spread term).
- **Side:** long 0.109 -> 0.115R, short 0.119 -> 0.127R; E long +0.006 -> -0.009, short -0.007 -> -0.018. Same move.
- **Price:** $5-10 +0.013, $10-20 0.000, $20-50 -0.001, $50-100 +0.013, $100+ +0.010 (all ranges include zero).
- **Stop cells by price** (E in TEST, range): $10-20 -0.044 (-0.066..-0.023), $20-50 -0.034 (-0.052..-0.018),
  $50-100 -0.053 (-0.076..-0.031), $100+ -0.051 (-0.069..-0.032); $5-10 (148 trades, information) -0.032
  (-0.071..+0.020). All stop cells moved the same way.
- **Testing vs Graveyard:** Testing 0.109 -> 0.111R (E -0.011, -0.020..-0.003); Graveyard 0.122 -> 0.138R
  (E -0.019, -0.028..-0.006).

## (e) Stop-width distribution (e_width_dist.csv, e_width_term.csv, e_width_shape.csv)
- Widths are wider in TEST: median 111 -> 123 bp, 25th percentile 70 -> 78 bp, share under 35 bp 3.6% -> 1.8%, share
  under 50 bp 10.8% -> 7.9%. By kind: stops unchanged (median 102 -> 105 bp), market exits tighter (152 -> 136 bp),
  **targets wider (97 -> 126 bp)**. Graveyard 96 -> 118 bp, Testing 122 -> 127 bp.
- The a/width term of the prediction: 0.0490R -> 0.0531R pooled (+0.004, mostly the move to market-exit cells, which
  have larger a); at the FIT price x kind mix it is -0.001R (-0.006..+0.003). Width did not create fake drift.
- Is the a/width shape still right? E by width, FIT -> TEST: under 50 bp +0.016 -> -0.007; 50-100 bp -0.008 -> -0.029;
  100-200 bp -0.007 -> -0.021; 200 bp+ +0.015 -> +0.012. The curve already bent in FIT (too dear at both ends, too
  cheap in the middle, +/-0.015R); TEST adds a level shift of about -0.02R below 200 bp. For stops the shift is -0.082R
  under 50 bp (368 trades), -0.049R at 50-100, -0.042R at 100-200, -0.020R at 200 bp+: bigger where the stop is
  tighter, which is what a few fixed cents of extra slip per share would do.

## [added] Why the stop cells moved (x_hold.csv, x_hold_reweight.csv, x_stop_rounding*.csv, x_weeks_kind.csv, x_holdtr.csv)
All of this is beyond the PREREG plan: marked [added], counted, no verdict.
- **Not the trailing-stop family.** Stops without `holdtr`: 0.127 -> 0.174R, E -0.045 (2,764 TEST trades); `holdtr`
  stops alone 0.157 -> 0.171R, E -0.036 -> -0.051 (550 trades; already under-charged in FIT). The builder's worry does
  not explain the gap.
- **Quick stop-outs.** Cost of a stop by time in the trade (FIT / TEST): under 5 min -0.101 / -0.010R; 5-15 min
  +0.099 / +0.115R; 15-60 min +0.144 / +0.178R; 60 min+ +0.149 / +0.184R. Share of stops: under 5 min 4.7% -> 1.8%,
  5-15 min 13.4% -> 7.9%, 60 min+ 41.4% -> 60.0% (median hold 48 -> 80 minutes). A stop hit within minutes means the
  price was already moving against the trade, so the entry fill beat the decision close (entry slip -24 bps under
  5 minutes). Re-weighting TEST stops to the FIT holding-time mix: of the +0.045R, **+0.010R is holding-time mix and
  +0.035R (+0.020..+0.048) remains inside the same holding-time bucket** (entry +0.012, exit +0.019). Inside the same
  setups (20 setups with >= 30 stops each side) the quick-stop share fell only 10.9% -> 8.2%, so most of the fall is
  setup mix (fewer entries before 10:30, where 27% of FIT stops were quick).
- **Stop exit slip stepped up on 11-20.** Stops, by period:

  | period | sessions | stops | exit slip median c | 25th pct c | at or better than model | exit slip bps | exit slip R | E |
  |---|---|---|---|---|---|---|---|---|
  | FIT before 11-20 | 27 | 9,004 | 1.71 | 0.38 | 17.9% | 4.3 | 0.043 | +0.002 |
  | FIT 11-20..11-25 | 4 | 2,455 | 2.59 | 1.00 | 9.4% | 7.3 | 0.046 | -0.006 |
  | GAP | 3 | 423 | 2.84 | 1.08 | 5.2% | 6.3 | 0.056 | -0.029 |
  | TEST | 21 | 3,314 | 2.83 | 1.01 | 6.4% | 6.9 | 0.061 | -0.046 |

  TEST minus FIT before 11-20: +1.4c per share (+0.6..+2.2), +2.6 bps (+2.0..+3.2), +0.018R (+0.013..+0.024).
  The date matches ledger entry 2026-11-20-stop-rounding (broker stops rounded to the cent away from the price instead
  of to the nearest cent: up to 1c, about 0.5c on average). The median moved about 0.9-1.1c, so rounding can explain
  roughly half to all of the cents; at the TEST median stop risk of 71c, 0.5-1.0c is 0.007-0.014R. This is a date
  match, not a proof: the 11-20..11-25 block is 4 sessions and includes 11-25 (1,321 stops in one day).
- **What is left unexplained:** the entry fill of trades that later stop out is worse by about +0.012R inside the same
  holding-time bucket (+2 bps), in every account. Median delay from decision-bar close to entry fill rose 72 s -> 82 s
  (90th percentile 145 s -> 153 s); not tested further here.
- All trades re-weighted over kind x holding time (12 cells): within-cell drift +0.014R, mix -0.006R; E unchanged
  (-0.014R). Holding time does not explain the pooled E; it explains a quarter of the stop gap.

## What can be used, next step
- The frozen cells are still level for market exits and slightly too dear for targets; the whole problem is the stop
  cells, about -0.046R per stop exit, the same in every price bucket. A refit (T3) should show it as a b shift in the
  stop cells of roughly +0.03 to +0.05R.
- For a future spec (proposal only, not run here): the stop cell is sensitive to the share of quick stop-outs; a
  backtest knows its own holding times, so a "stopped within 15 minutes" split of the stop cell would remove a
  mix effect the current cells cannot see (FIT itself: E +0.255 under 5 min, -0.026 at 60 min+).
- Any refit should treat 11-20 as the start of the current stop behaviour: 27 of the 31 FIT sessions predate the
  stop-rounding change, so the FIT stop cells describe a rule that no longer runs.
- The spread at entry ranks cost errors more strongly than anything else (E from +0.03R to -0.05R across quartiles, in
  both windows); backtests that carry a spread estimate could use it.

## Configurations and cuts tried
74 cuts / contrasts are listed in drift.json (`configs`): 55 inside the T2 brief ((a) 4, (b) 15, (c) 16, (d) 18,
(e) 2) and **19 marked [added]** (two extra re-weighting cell sets x 5 metrics = 10; account dose-response; holdtr;
holding time x kind; 4 holding-time re-weights; the 11-20 stop-rounding periods; quick-stop share in the same setups).
None of the 8 scoring
configurations of A13 was run here, and nothing here carries a verdict. Three exploratory looks were run before
being folded into drift.py (stops by week / holding time / account; quick-stop share by setup; stop slip by date
11-09..12-04); one first version of the fee-vs-share-count slope (cents per share inside the 5 price buckets, slope 14c)
was discarded as confounded by price and replaced by the 100-price-bin version.

## Caveats
- FIT and TEST differ in setups, seats and market, so "within-cell" is within price x kind x width, not a controlled
  experiment. The same-setup comparison covers a third of TEST trades.
- Holding time and exit kind are outcomes; cuts on them describe where cost sits, they are not causes.
- Paper fills: the stop exit slip is how the paper broker filled stop orders against the 1-minute SIP bar.
- Moved stops are dropped as in the fit (8.9% of TEST stops vs 2.6% of FIT); the A9 bound run belongs to T1.
- The t2 numbers for E repeat T1's pooled and per-kind E only as context; if they differ from T1 by more than
  rounding, T1 is the reference.

## Files
`drift.py` (one run, about 1 minute: `python drift.py [PACK_DIR]`), `drift.png`, `drift.json` (bounds, config list),
`a_components.csv`, `a_contrasts.csv`, `b_mix.csv`, `b_mix_shares.csv`, `c_accounts.csv`, `c_account_contrasts.csv`,
`c_risk_usd_by_account_week.csv`, `c_risk_dose.csv`, `c_same_setup.csv`, `c_same_setup_detail.csv`, `c_fees_shares.csv`,
`d_cuts.csv`, `d_weeks.csv`, `d_sessions.csv`, `d_holiday.csv`, `e_width_dist.csv`, `e_width_term.csv`,
`e_width_shape.csv`, `x_holdtr.csv`, `x_hold.csv`, `x_hold_reweight.csv`, `x_stop_rounding.csv`,
`x_stop_rounding_contrasts.csv`, `x_weeks_kind.csv`.
