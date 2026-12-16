# TOD-1216: time of day per setup, letting trades ride, and the candidates' early dip

*Educational only — not financial advice. Research only: no rule, config, setup, exit or trading change; no orders; Alpaca market-data GETs only.*
Owner 2026-12-16: "it should be per setup and later only implemented as a rule (if we find substance) if the setup meets a certain TBD level of testing" and "are we running a study to show why there were early dips in our trades ... since we've been doing this nightly picked primary candidates?"

## Plain-English summary

1. **Why the candidates dip early (part 0).** Across the 11 sessions since 12-02, the top-10 group's early lows added up to −42.0R. About half of that (−21.1R) was simply the market moving against how the book leaned: the shorts-heavy group got caught in mid-morning bounces (12-15, 12-16), and the longs-heavy group on 12-04 / 12-07 caught down mornings. Next came stop and −2R latch exits right at the low (−9.8R), then trading costs of lots already open (−5.8R). Entry bunching added only −4.3R beyond its market part, and the remaining stock-specific moves were about zero (−1.0R). The worst day (12-15) was 29% of the total; without it, market direction was still the largest part (43%).
2. **Some "dips" are just booking timing.** On 3 of 11 days (12-08, 12-10, 12-15) the closed-only total showed a dip that the marked-to-market path did not have, or had much less of. Example: 12-10 closed-only −16.4R at 15:55 while the group was really +37.3R. The hold-to-close winners book at 15:55. Real early drawdowns of 4R or more happened on 5 days (12-04, 12-07, 12-08, 12-15, 12-16).
3. **Is the same setup worse at midday? (part 1)** A little in aggregate: 10:30–12:30 trades ran −0.038R per trade below the same setups' other hours (−366R pooled, day t −1.36). No single setup clears a sensible bar, though. 0 of 139 setups are clearly worse at midday, and 5 have t ≤ −1.5 where about 6 would be expected by chance. A per-setup cutoff picked on 10-06..11-20 and scored once on 11-21..12-16 "improved" by +159R. 92% of that came from one losing setup (L3-gap-slope-rsi5hi-FD), so it is not a remedy. The pooled midday gap got bigger after ARENA (12-02..12-16: −0.18R per trade, day t −3.3, 10 of 11 days negative), but one setup (RW7-gapdn-bounce-early-short-FD) is 45% of it. That is worth watching, not acting on.
4. **2-year check (part 2).** Partly done. Stored 2-year trade lists exist for 10 Workbench parents. Most of them trade in only one time window (their names carry AM / LAM / PM / LATE gates). The 2 that span windows show no midday effect on 2 years: MF3-open-flowsell-rsi5hi −0.028 midday vs −0.029 other hours; RW6-ns2-up3-short-FD −0.059 vs −0.056. So RW6's bad live midday (−0.42R) is not confirmed.
5. **Letting trades ride (part 3).** Riding to 15:55 (stop kept, no target, no time exit) changes nothing book-wide: −0.004R per trade, −86R on 22,932 trades, day t −0.85. This agrees with giveback_1119, where 3,836 exit configs failed on 2 years. Per setup, it is a real split: 51 setups would gain and 52 would lose. 7 setups show a ride edge (day t ≥ +1.5, w/o best day > 0). 3 of those also have best day < 50% and a positive later half: MF3-open-flowsell-rsi5hi, NM-MF3-qqqdn-gapdn-FD and L3-gap-slope-fromopen-FD. These are leads for a forward shadow, not rules.
6. **Proposed bar (part 4)** for turning any of this into a per-setup rule is below, plus one Decision Desk card. Nothing is applied.

## Data, engines, rule-change context, configs

- **Live:** run 1 closed lots from the 10 journals copied 12-16 night (read only), identical signals once, R = LR8 after costs (`mcf.costs.cost_r_lr8`, same as `mcf.report.c20.read_journals`), non-Graveyard accounts. Part 1 / 3: 139 setups with ≥ 30 live trades since 10-06 that are not Graveyard-only today: 23,630 lots, 10-06..12-16 (51 sessions).
- **Marks (part 0, part 3):** Alpaca 1-minute SIP bars (GET only; split-adjusted). Cross-check: the candidates' open R from these marks equals the runners' own poll-log marks (`polls/<date>/`, `mtm.pos`) exactly on 4 snapshots (12-08 11:30 −1.10R / 24 lots; 12-10 13:00 +29.07R / 62; 12-15 11:25 −7.66R / 33; 12-16 12:10 −0.93R / 5). 100 lots whose bars were split-adjusted after the trade (entry vs bar open > 2%: SOXX, SNDK, MTUM, SITM, SNXX, BITO and others) are dropped from part 3.
- **Engines:** part 0 / 1 = **Live**. Part 2 = **2-year backtest** (lab frames + 1-minute walk, Workbench scorer WB-TOP25-1216; its `scored/*.parquet` PARENT‖2Y rows read only; locked block 2024-11-01..2025-02-28 filtered and asserted absent). Part 3 = **Live entries re-run in the Backtester exit engine** (`mcf.backtest.engine.simulate`, backtest costs `Costs.from_cfg`; the existing engine, as in research/exits/harness.py; no new simulator). Every variant is paired against the engine's own replay of the actual exits. Engine replay vs live: avg −0.052 vs −0.109R (the engine is 0.057R optimistic, as expected from lighter backtest costs), per-trade correlation 0.945; exit-reason agreement in the crosstab in scripts/part3b.py output. Scale-outs are not modelled (324 lots).
- **Candidates group:** `pit_members(lots, 10, assignments, membership_log)` from `mcf/report/primary_candidates.py` on claude/intraday-trading-system-witis4 (aba9951455). Recorded nightly membership for 12-08..12-16 (7 sessions); rebuilt (walk-forward, no hindsight) for 12-02..12-07 (4 sessions). 19 setups were members at least once; 447 lots.
- **Rule changes inside the windows** (research/ledger.jsonl): LR8 cost basis applied to every row (live model from 11-12; earlier rows re-costed). Burst brake from 11-20. **ARENA 12-02** (one rulebook: −2R per-setup daily stop on closed R everywhere, −20R halt, SHOCK-V, 400 slots, Primary → Testing H). HALT-SCALE-1202 from 12-03. Rotations ROT-B4 (12-03), ROT-B5 (12-09), ROT-B6 (12-15). GEN batches 12-03 / 12-07 and GEN-BATCH-10 + GENMOVE-1214 (12-15). Plus many setup moves 10-06..12-01. Part 1 shows the ARENA split separately. The −2R latch exits are one of the four parts in part 0.
- **Configs counted:** 5 scored configs (part 1 cutoff C1 t ≤ −1.5 and C2 t ≤ −1.0, each scored once on the check half; part 3 ride / no-target / target-only). Descriptive cells: 139 × 3 buckets, 927 setup × half-hour cells, 139 × 3 exit-variant cells, 13 two-year bucket cells (no configs), and 1 part-0 decomposition. The cluster definition (≥ 8 lots in 15 minutes) was set once and not tuned.

## Part 0 — the top-10 candidates' early dip (Live + Alpaca marks)

Per session (tables/p0_days.csv; 5-minute paths in tables/p0_paths.csv). MTM = closed R + open R. Open lots carry their full round-trip cost from entry ("underestimate"). Early trough = lowest MTM from 09:30 to 13:00.

| Session | Lots | Short share | Peak R (time) | Early low R (time) | Day low R (time) | Close R | Closed-only low R (time) | MTM at that time | SPY day % |
|---|---|---|---|---|---|---|---|---|---|
| 12-02 | 19 | 0.32 | +11.95 (15:55) | −0.36 (09:55) | −0.36 | +11.59 | 0.00 | 0.00 | +0.12 |
| 12-03 | 35 | 0.03 | +6.58 (15:15) | −2.22 (10:45) | −2.22 | +5.16 | −1.02 (10:30) | −1.06 | +0.81 |
| 12-04 | 90 | 0.51 | +7.83 (12:00) | −4.71 (10:35) | −11.14 (16:00) | −11.14 | −11.14 (16:00) | −11.14 | −0.82 |
| 12-07 | 61 | 0.43 | 0.00 | −10.68 (11:40) | −13.06 (15:10) | −10.76 | −10.76 (16:00) | −10.76 | −0.52 |
| 12-08 | 28 | 0.82 | +3.58 (13:55) | −4.40 (11:30) | −4.40 | −0.64 | −6.78 (15:25) | −2.46 | +0.22 |
| 12-09 | 8 | 1.00 | +5.24 (14:15) | 0.00 | 0.00 | +1.42 | 0.00 | 0.00 | +0.34 |
| 12-10 | 81 | 0.60 | +37.28 (15:55) | −0.51 (10:50) | −0.51 | +34.86 | −16.42 (15:55) | **+37.28** | −2.03 |
| 12-11 | 11 | 0.91 | +14.54 (16:00) | −0.47 (10:35) | −0.47 | +14.54 | 0.00 | 0.00 | +0.35 |
| 12-14 | 19 | 0.89 | +3.00 (16:00) | −0.42 (10:00) | −1.87 (14:35) | +3.00 | −0.28 (15:20) | +0.78 | −1.43 |
| 12-15 | 62 | 1.00 | +17.72 (16:00) | −12.09 (11:25) | −12.09 | +17.72 | −9.87 (14:50) | **+0.27** | −1.80 |
| 12-16 | 33 | 0.36 | +0.82 (11:30) | −6.09 (12:10) | −6.63 (14:30) | −5.24 | −6.01 (15:55) | −5.20 | +0.61 |

The 11 sessions total +60.5R (Live). Booking timing (closed-only low at least 3R deeper than MTM at that moment): 12-08, 12-10, 12-15. Real early drawdowns ≥ 4R: 12-04, 12-07, 12-08, 12-15, 12-16.

**Early-low split** (09:30 → early low; the parts sum to the low; tables/p0_parts.csv):
- *Market* = each lot's side × its 5-minute beta to SPY (12-01..12-16, clipped ±4) × the SPY move while it was held × entry / risk.
- *Costs* = the round-trip cost of lots already open.
- *Stop / latch exits at the low* = the stock-specific remainder of lots closed by a stop, or by a −2R latch / halt flatten (a flatten before 15:50), before the low.
- *Clustered entries* = the remainder of lots entered in the day's busiest 15 minutes (≥ 8 lots).
- *Rest* = the remaining stock-specific move of shorts and longs.

| Session | Early low | Market | Costs | Stop / latch exits | Clustered entries (window, lots) | Shorts rest | Longs rest | SPY 09:50→low % | Net beta (lots) |
|---|---|---|---|---|---|---|---|---|---|
| 12-02 | −0.36 | −0.09 | −0.06 | 0.00 | 0.00 | −0.22 | 0.00 | +0.04 | −9.3 |
| 12-03 | −2.22 | −0.15 | −0.37 | −0.97 | −0.85 (10:21, 11) | 0.00 | +0.11 | +0.21 | +15.8 |
| 12-04 | −4.71 | −3.68 | −0.56 | 0.00 | −0.37 (10:15, 30) | −0.10 | 0.00 | −0.14 | +29.8 |
| 12-07 | −10.68 | −5.48 | −0.77 | −1.90 | −2.87 (10:21, 15) | +0.21 | +0.13 | −0.47 | +33.3 |
| 12-08 | −4.40 | +0.96 | −1.09 | −2.31 | −0.59 (10:45, 17) | −0.59 | −0.79 | −0.66 | −13.2 |
| 12-09 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | 0.00 | — | 0 |
| 12-10 | −0.51 | +0.81 | −1.14 | 0.00 | −0.18 (10:41, 28) | 0.00 | 0.00 | −0.96 | −16.3 |
| 12-11 | −0.47 | −0.52 | −0.06 | 0.00 | 0.00 | +0.10 | 0.00 | +0.48 | −2.9 |
| 12-14 | −0.42 | +0.02 | −0.02 | 0.00 | 0.00 | −0.42 | 0.00 | −0.26 | −1.3 |
| 12-15 | −12.09 | −8.29 | −1.25 | −2.73 | +0.53 (10:45, 30) | −0.35 | 0.00 | −0.27 (SPY +0.37% off its 10:55 low) | −52.3 |
| 12-16 | −6.09 | −4.64 | −0.43 | −1.92 | 0.00 | +0.89 | 0.00 | +0.44 | −11.9 |
| **Sum** | **−41.95** | **−21.06 (50%)** | **−5.75 (14%)** | **−9.83 (23%)** | **−4.33 (10%)** | −0.48 | −0.55 | | |


- **Dominant cause: market direction against the book's lean.** It is the largest part on 5 of the 6 real dips. The shorts' share of the market part was −11.86R and the longs' −9.21R (longs-heavy rebuilt groups on 12-04 / 12-07). One-big-day check: the worst day (12-15) is 29% of the summed dips. Without it: −29.9R, of which market −12.8R (43%) and stops −7.1R (24%). On the recorded-membership sessions only (12-08..12-16): −24.0R, market −11.7R, stops −7.0R, costs −4.0R, clustering −0.2R.
- **Shorts entered into an early bounce** is exactly what drives the market part on 12-15 and 12-16. On 12-15, 30 GEN-261020-10 shorts went in at 10:45–10:56 near SPY's morning low (694.25 at 10:55), then SPY bounced to 696.83 by 11:25 on high-beta names (crypto miners, AI). That cost −8.3R of market part, and the group recovered to +17.7R by the close.
- **Entry clustering is real but it is a carrier, not a cause.** The busiest 15-minute burst (10:15–10:45, not right after 10:00) held lots worth −26.8R at the lows, 64% of the summed dips. Only −4.3R of that is beyond what the market move explains.
- **Stop / latch exits at the low** turn a temporary dip into booked R: −9.8R on 5 days. This is a known trade-off. The −2R latch and stops are protected rules, and giveback_1119 found that removing exits loses money on 2 years.

**Per setup (all live days since 10-06, marks at 11:00 and 12:30; tables/p0_setup_early.csv).** "Underwater early" = the setup-day's R at 11:00 or 12:30 is ≤ −1R.
- *Usually underwater early but finish green:* GEN-261020-10-BBpctge0p81-ORBfailDn-AM (4 of 5 underwater days finished green; total +80.2R in 12 days); CWT14-failbrk-orl-p10-long-WB5 (5 of 12 green, but 7 stayed red; total −9.9R).
- *Lose early and stay down:* GEN-261020-09-…-MID-holdtr-long (0 of 6 recovered, −41.5R on those days, yet +71.2R overall on its other days); GEN-261023-06-…-LAM-short (1 of 7); CWT09-gapdn-vwaploss-g10-short (0 of 4); RW5-heat30-…-FD-WB4 (1 of 4); GEN-261021-01-BearDiv-…-LAM-short (0 of 2).
- 9 of the 16 candidate setups with ≥ 30 lots never hold a lot at 11:00 (PM / LATE / LUNCH gates). Their dips come later or not at all.

## Part 1 — per setup, by entry time (Live, LR8)

Book (139 setups, tables/p1_book_halfhour.csv): every half-hour before 13:30 is negative: 09:30 −0.174, 10:00 −0.169, 10:30 −0.173, 11:00 −0.061, 11:30 −0.137, 12:00 −0.123, 12:30 −0.183, 13:00 −0.103. From 13:30 it is about flat: 13:30 0.000, 14:00 +0.020, 14:30 +0.012, 15:00 −0.096. By 3 buckets: open–10:30 −0.170 (4,693 lots), 10:30–12:30 −0.125 (11,076), 12:30–close −0.054 (7,861).

| Era | open–10:30 | 10:30–12:30 | 12:30–close |
|---|---|---|---|
| 10-06..12-01 | −0.190 (4,404; t −6.1) | −0.144 (9,366; t −4.6) | −0.091 (6,174; t −2.7) |
| ARENA 12-02..12-16 | +0.135 (289; w/o best +0.063) | −0.021 (1,710; t −0.1) | +0.080 (1,687; w/o best +0.049, t +1.7) |

**Within-setup test** (same setup, inside vs outside the window; tables/p1_setup_bucket.csv, day t = t of per-session mean R; vs-rest t = Welch t on day means):
- Pooled gap vs the same setups' other windows: open–10:30 −0.026R/trade (day t +0.61), **10:30–12:30 −0.038R/trade (−366R, day t −1.36; w/o worst day −0.027)**, 12:30–close +0.006 (day t +1.90).
- Since ARENA the midday gap is −0.181R/trade (−182R on 1,710 lots, day t −3.31, 10 of 11 days negative, w/o worst day −0.141, worst day 31%). RW7-gapdn-bounce-early-short-FD alone is −82.8R (45%); 25 setups negative, 18 positive. Before ARENA it was −0.023 (day t −0.65).
- Per setup: 91 setups have midday trades on ≥ 3 days in both parts. 5 have vs-rest t ≤ −1.5, where 6.1 are expected by chance. None of them has ≥ 15 midday days and ≥ 30 midday trades. **Clearly worse at midday (≥ 15 days, ≥ 30 trades, day t ≤ −1.5, vs-rest t ≤ −1.5, w/o best day < 0): 0 setups.** For the other windows: open 0, 12:30–close 1.
- Most negative vs the rest at midday (none meets the bar): CWT14-failbrk-pdl-p05-R2A-short (149 tr / 6 days, −0.024 vs +0.011, t −2.09); ST2-slope20up-long-am (27 / 5); RW3-gapdn-rsi5pop-flowsell-short-FD-WB4 (73 / 19, −0.235 vs +0.092, w/o best −0.284, t −1.87); RW6-ns2-up3-short-FD (68 / 13, −0.422 vs +0.200, w/o best −0.527, t −1.77; not confirmed on 2 years, part 2); NM-RWR4-ns2-up3-qqqup-slopedn-short (33 / 5, best day 153%).

**Per-setup cutoff (remedies rule), picked on 10-06..11-20, scored once on 11-21..12-16** (tables/p1_cutoff_oos*.csv). Cut a setup's bucket when the fit half has ≥ 10 days, ≥ 20 trades, day t ≤ threshold and w/o best day < 0:

| Config | Buckets cut | With check trades | Improve | Worsen | Net R | Gains / losses |
|---|---|---|---|---|---|---|
| C1 t ≤ −1.5 | 19 | 3 | 2 | 1 | +158.7 | +161.9 / −3.2 |
| C2 t ≤ −1.0 | 30 | 5 | 3 | 2 | +134.7 | +165.8 / −31.1 |

16 of 19 cut setups had already moved or retired by the check half. Of the gain, +146.1R is L3-gap-slope-rsi5hi-FD's afternoon (a losing setup overall; the check half total was −221.9R). The other changes were NS3-failed-vwap-reclaim-short open +15.8R, NS4-pm-vwap-reclaim-oversold-short-FD −3.2R and GEN-261019-04 midday −27.9R. Verdict: no targeted remedy here. The gain is one losing setup.

## Part 2 — 2-year backtest split (lab frames, WB-TOP25-1216 scorer; tables/p2_2y_bucket.csv)

This leg was **done only for the 10 parents whose per-trade 2-year lists already exist** (read only). 2-year lists for the other 129 setups would need a new Backtester run per setup. That is not feasible tonight inside the existing engines' stored outputs, and it is filed as a follow-up (backlog entry tod-midday-weakness-per-setup, test_needed).
- 8 of 10 trade in a single window. Their names carry the gate (PM / LAM / LATE), so time of day is already part of the setup.
- MF3-open-flowsell-rsi5hi: 2-year midday −0.028 (1,348 tr) vs other hours −0.029; live midday −0.053 (96) vs open +0.068 (69).
- RW6-ns2-up3-short-FD: 2-year midday −0.059 (798) vs other hours −0.056; live midday −0.422 (68). Not confirmed.
- Same sign live vs 2-year in 6 of 11 cells with live trades. Live is higher than 2-year on 8 of 11 (live samples are small; the 2-year is the sober number).

## Part 3 — letting trades ride (Live entries, Backtester exit engine, bt costs; tables/p3_setup.csv)

Variants, all with the stop kept; −2R latch / halt flattens kept as fixed exits in every variant:
- **ride** = no target, no setup time exit, exit at 15:55;
- **no-target** = no target, setup time exits kept;
- **target-only** = target kept, time exits removed.

| Variant | Lots | Δ R / trade vs engine replay of actual exits | Δ total | Day t | Setups improve / worsen | Edge setups (≥ 15 d, ≥ 30 tr, day t ≥ +1.5, w/o best > 0) | Clearly worse (day t ≤ −1.5) |
|---|---|---|---|---|---|---|---|
| ride | 22,932 | −0.0037 | −85.7R | −0.85 | 51 / 52 (+481.2 / −566.9R) | 7 | 3 |
| no-target | 22,932 | −0.0033 | −75.0R | −0.94 | 51 / 51 | 7 (same) | 3 |
| target-only | 22,932 | −0.0005 | −10.7R | +0.52 | 2 / 2 | 0 | 0 |

Ride is almost all "no target": only a few setups use time exits. Fit → check: the 24 setups with fit-half ride Δ > +0.05 scored −6.0R on the check half (10 better, 9 worse), so picking by past ride edge did not carry over in general.

Ride-edge setups (Δ R/trade; day t; w/o best day; best-day share; shrunk = n/(n+150)·Δ; check-half Δ, n):

| Setup | n / days | Δ | Day t | W/o best | Best day | Shrunk | Check half |
|---|---|---|---|---|---|---|---|
| L3-gap-slope-rsi5hi-FD-WB5 | 260 / 15 | +0.107 | +2.74 | +0.051 | 54% (`1 day`) | +0.068 | +0.100 (254) |
| NM-MF3-qqqdn-gapdn-FD | 111 / 23 | +0.085 | +2.67 | +0.068 | 31% | +0.036 | +0.051 (46) |
| MF3-open-flowsell-rsi5hi | 162 / 32 | +0.081 | +2.24 | +0.058 | 29% | +0.042 | +0.101 (88) |
| L3-gap-slope-rsi5hi-FD | 521 / 29 | +0.053 | +2.12 | +0.031 | 46% | +0.041 | −0.033 (362) |
| NM-HL-T75-pm-long | 103 / 27 | +0.052 | +1.84 | +0.003 | 94% (`1 day`) | +0.021 | +0.124 (33) |
| L3-gap-slope-fromopen-FD | 574 / 43 | +0.048 | +1.71 | +0.025 | 49% | +0.038 | +0.091 (184) |
| NS3V1-am-widestop-short | 265 / 21 | +0.028 | +1.55 | +0.015 | 63% (`1 day`) | +0.018 | +0.022 (179) |

Clearly worse when riding: MF4-h40-open-flowsell-FD (−0.047, t −2.14), ST3-rsi5up-short-pm-t1s1-FD (−0.107, t −1.98), NM-ETF-late-dip-di-long (−0.147, t −1.65).
**Prior result (flagged):** research/giveback_1119/REPORT.md: 3,836 exit configs on 2 years, 0 passed; "no target" lost on every book-wide config (−1,136 to −16,007R); owner GB-NOEXIT. These per-setup leads do not overturn that. The L3 family are losing parents (C3-WB: no copies of a losing parent with 100+ live trades), so of the leads only MF3-open-flowsell-rsi5hi and NM-MF3-qqqdn-gapdn-FD are clean candidates for a forward shadow.

## Part 4 — proposed testing bar (propose only; not applied)

A time-of-day or ride finding becomes a per-setup rule only when ALL hold, on the setup's own record:
1. **Live sample in the affected bucket / variant:** ≥ 15 active days AND ≥ 30 trades (C3-ROT reps).
2. **Within-setup and clustered:** cutoff: the bucket's day t ≤ −1.5 AND vs-rest day t ≤ −1.5 AND avg R w/o best day < 0. Ride: paired Δ day t ≥ +1.5 AND Δ w/o best day > 0. Best-day share < 50% in both cases (WW-CLUSTER: report day t and w/o top 2).
3. **Shrunk estimate** n/(n+150)·effect beyond ±0.02R (cutoff: shrunk bucket-minus-rest ≤ −0.02; ride: shrunk Δ ≥ +0.02).
4. **Out of time:** picked on an earlier block, same sign on a later block of ≥ 10 days scored once (the check-half design used here).
5. **2-year backtest same sign** where the existing engines can produce per-trade lists (E1 / Workbench scorer). Where they cannot, a 20-session journal-only forward shadow replaces it.
6. **Remedies rule:** report every affected setup (better / worse and by how much). No family-wide or book-wide switch. Owner approval, ledger entry, protected-list guard where relevant, and changes outside market hours.

Today against this bar: **cutoffs 0 setups pass; ride 0 pass in full** (MF3-open-flowsell-rsi5hi and NM-MF3-qqqdn-gapdn-FD pass 1-4; 5 is missing).

### Decision Desk card (text only; docs/live/decisions.json not edited)
- **Title:** TOD-1216 — the bar for per-setup time-of-day / let-it-ride rules
- **Recommendation:** Adopt the 6-point bar as the standard; today nothing passes it, so nothing changes, and the 2 clean ride leads (MF3-open-flowsell-rsi5hi, NM-MF3-qqqdn-gapdn-FD) get a journal-only 20-session forward shadow.
- **Chart numbers:**
  1. Candidates' early dips: −42.0R in total, of which market direction −21.1R, stop / latch exits at the low −9.8R, costs −5.8R.
  2. Setups clearly worse at midday: 0 of 139 (pooled midday gap −0.038R/trade, day t −1.36).
  3. Let it ride, book-wide: −0.004R/trade (−86R); 7 setups with a ride edge, 2 clean leads.
- **Answers:** A) Adopt the bar + forward shadow for the 2 leads · B) Adopt the bar, no shadow yet · C) Stricter bar (day t 2.0, ≥ 20 days) · D) Not now. **Pick an option and add a comment or condition if you like** (for example "yes, with condition X"); it is recorded and followed exactly.

## Files
- Charts: tod0_candidates_early_dip.png, tod1_per_setup_time_of_day.png, tod2_two_year_vs_live.png, tod3_let_it_ride.png
- Tables: tables/*.csv (p0_ part 0, p1_ part 1, p2_ part 2, p3_ part 3)
- Scripts (provenance; they use the session's scratch paths): scripts/*.py

Educational only — not financial advice.
