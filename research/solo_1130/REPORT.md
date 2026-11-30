# SOLO-1130: can one setup carry an account on its own?

*Educational only — not financial advice.* Research only. No config, setup, account, assignment or ledger change, no
orders, no Alpaca calls (every bar was already cached), no secrets.

- **Pre-registration:** `PREREG.md` (sha256 in `PREREG.sha256`), pushed as commit eba22ecd56 before any book was scored.
- **Candidates (frozen to 11-27, `candidates.py` / `candidates.csv`):** the top 25 of the live leaderboard (shrunk avg R,
  ≥ 20 trades, every non-Graveyard account, GEN included) plus 4 "up and coming" setups (≥ 10 trades, still positive
  without their best day). **29 candidates; all 29 were replayed.**
- **Engine:** bench10 (`research/ultimate_1119/top10/bench10.py`) signals and 1-minute exits with each setup's exact live
  block, plus the live `hold` / `holdtr` / SPY-exit / time-stop rules (`engine.py`); VP-book `run()` (Primary rules:
  77 slots, 30 per setup, 3 per symbol, netting, −2R per-setup latch, −20R halt on closed + open marks, burst brake);
  LIVE-L costs. Book % = dollar P/L at Primary size (min($250 / risk per share, $4,156 / price) shares) ÷ $100k.
- **Splits:** EARLY 2022-11..12 (42 sessions), T2 2023-01-03..2024-09-13 (427), FIT 2024-10 + 2025-03..09 (170),
  CHECK 2025-10..2026-11-04 (276). The locked block 2024-11-01..2025-02-28 was never read.
- **Configurations:** 49 (29 solo books + 10 combinations × 2 structures). Cumulative about 9,936 → **about 9,985**.

## The answer in plain words (failures first)

1. **No setup passes the pre-registered "viable solo" bar. 0 of 29.** The bar was: positive R/week on CHECK and T2,
   green weeks ≥ 55% on both, still positive without its best week on both, and day-clustered t ≥ 2.60 (N = 29).
2. **No solo book beats the index in any split. 0 of 29 in FIT, CHECK and T2.**
   - SPY buy-and-hold over the same weeks: T2 +46.2%, FIT +10.8%, CHECK +15.6%, EARLY −2.0%.
   - The best solo books made +0.0% to +3.0% of a $100k account over a whole split.
   - The reason is size as well as edge. The setups that stay positive trade 0.2-5 times a week, at $250 risk per lot,
     and the $4,156 slot cap shrinks most lots further.
   - Matching SPY's CHECK +15.6% would take about +62R of account R in the year.
   - The best CHECK solo (NM-RWN5-WB3) made +29.7R per lot, which is only +8.0 account R (+2.0%), and it fails T2.
3. **Most leaderboard leaders lose over the long history.**
   - Positive R/week: 11 of 29 in CHECK, 6 of 29 in T2, **4 of 29 in both**. In FIT 16 of 29 were positive.
   - Median solo R/week: T2 −0.59, FIT +0.04, CHECK −0.39, EARLY −0.74.
   - The 17 GEN setups: 9 positive in FIT, 4 in CHECK, **1 in T2**. Their screens were fitted on FIT/CHECK history, so
     FIT/CHECK flatter them. T2 is the only block that is out of sample for every candidate.
   - The high-volume leaders lose most. Per week: CWT14-WB5 −2.26R (T2) / −4.51R (CHECK); L3-fromopen −1.89 / −3.34;
     RW5-heat30 −2.96 / −3.05; RW3 −1.97 / −2.98; GEN-261026-07 −4.36 / −1.32.
4. **The closest are four small NM short setups.** All of them are thin, and none is strong enough.
   - **NM-RWN5-ns3-mon-weakrs-short** came closest: it passes 6 of 7 conditions.
     - It is positive on both splits: T2 +0.03R/wk and CHECK +0.30R/wk.
     - Green weeks are 55% (T2) and 62% (CHECK). It is positive without its best week on both.
     - It fails the t test: 1.18 against a bar of 2.60.
     - It trades only on Mondays: 24 trades in 89 T2 weeks and 2.8 a week in CHECK. Its T2 best day is 84% of its T2 total.
   - **NM-RWN5-WB3** (the Workbench child of RWN5) has the best t, 2.52. It is +0.51R/wk in CHECK but only
     +0.01R/wk in T2 (20 trades), and fails T2 green weeks and T2 without its best week.
   - **NM-RWR4** shows +0.11R/wk in T2 (72% green weeks) and +0.12 in CHECK, but CHECK is 48% green and negative without its
     best week.
   - **NM-RWR3** shows +0.03 / +0.39R/wk, with 54% / 51% green weeks.
5. **Pairs and triples of the 4 closest do not change the answer.** They are small, slightly positive and far from the index.
   - They never conflict: 0 netting, 0 slot and 0 opposite-side skips. Only the RWN5 family overlaps with itself.
   - One account and separate accounts give the same R. Separate accounts only halve R per $100k.
   - The best CHECK triple (RWR4 + RWR3 + RWN5-WB3) is +0.14R/wk in T2 and +1.02R/wk in CHECK, with 45% green weeks over CHECK + T2.

## Solo headline (each setup alone, Primary rules, LIVE-L costs; green weeks = of the weeks it traded)

| # | Setup | T2 R/wk | T2 tr/wk | T2 green wk | CHECK R/wk | CHECK tr/wk | CHECK green wk | FIT R/wk | EARLY R/wk | T2 book % vs SPY % | CHECK book % vs SPY % | t (C+T2) | Holm p | bar passes | Viable |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `NM-RWR4-ns2-up3-qqqup-slopedn-shor…` | +0.11 | 0.72 | 72% | +0.12 | 4.72 | 48% | +0.11 | -0.58 | +0.7 vs +46.2 | +0.8 vs +15.6 | 0.72 | 1.0 | 4/7 | no |
| 2 | `NM-RWN5-ns3-mon-weakrs-short` | +0.03 | 0.27 | 55% | +0.30 | 2.81 | 62% | +0.51 | +0.09 | +0.2 vs +46.2 | +0.9 vs +15.6 | 1.18 | 1.0 | 6/7 | no |
| 3 | `NM-RWR3-ns3-qqqup-early-short` | +0.03 | 0.55 | 54% | +0.39 | 3.78 | 51% | +0.28 | -0.25 | +0.3 vs +46.2 | +3.0 vs +15.6 | 1.26 | 1.0 | 3/7 | no |
| 4 | `NM-RWN5-ns3-mon-weakrs-short-WB3` | +0.01 | 0.22 | 50% | +0.51 | 2.12 | 66% | +0.40 | +0.20 | +0.0 vs +46.2 | +2.0 vs +15.6 | 2.52 | 0.6525 | 4/7 | no |
| 5 | `ULT-HV1-etf-late-pop-fade-short-X` | -0.01 | 0.53 | 55% | +0.23 | 1.78 | 63% | +0.04 | -0.55 | +0.1 vs +46.2 | +0.9 vs +15.6 | 1.1 | 1.0 | 4/7 | no |
| 6 | `GEN-261023-02-Ret15mATRlem0p068-EM…` | -0.08 | 2.96 | 39% | +0.39 | 10.38 | 45% | +2.10 | -1.66 | -0.4 vs +46.2 | +2.1 vs +15.6 | 0.28 | 1.0 | 1/7 | no |
| 7 | `GEN-261019-02-BBpctle0p017-SMA20sl…` | -0.09 | 1.31 | 47% | -0.01 | 8.21 | 54% | +0.50 | +0.65 | -0.6 vs +46.2 | +0.7 vs +15.6 | -0.34 | 1.0 | 0/7 | no |
| 8 | `NM-RWN4-ns2-spyup05-notfri-short` | -0.11 | 1.31 | 62% | +0.15 | 4.57 | 40% | +0.25 | -0.33 | -0.6 vs +46.2 | +0.5 vs +15.6 | -0.03 | 1.0 | 2/7 | no |
| 9 | `NM-RWN3-ns3-spyup-early-short` | +0.02 | 0.6 | 49% | -0.13 | 4.12 | 43% | +0.20 | -0.38 | +0.3 vs +46.2 | +0.1 vs +15.6 | -0.29 | 1.0 | 1/7 | no |
| 10 | `GEN-261023-06-RSI7le38-Ret15mge0p5…` | -0.27 | 0.91 | 29% | +0.35 | 4.43 | 44% | +0.80 | +0.78 | -0.7 vs +46.2 | +0.8 vs +15.6 | -0.08 | 1.0 | 1/7 | no |
| 11 | `GEN-261021-04-NewHOD-PDHdistlem0p6…` | -0.45 | 2.55 | 30% | -0.08 | 8.31 | 42% | -0.48 | +1.27 | -0.8 vs +46.2 | +0.3 vs +15.6 | -0.73 | 1.0 | 0/7 | no |
| 12 | `GEN-261022-02-ORBfailUp-EMAdChglem…` | -0.59 | 6.12 | 42% | +0.32 | 15.03 | 58% | +0.10 | -4.70 | -2.5 vs +46.2 | +0.5 vs +15.6 | -0.88 | 1.0 | 3/7 | no |
| 13 | `GEN-261029-07-UpWickge0p59-DayRngV…` | -0.49 | 4.29 | 40% | -0.70 | 11.72 | 28% | -0.68 | -1.83 | -1.1 vs +46.2 | -1.1 vs +15.6 | -2.76 | 1.0 | 0/7 | no |
| 14 | `RW5-heat30-flowsell-rsi5pop-gapdn-…` | -0.90 | 9.84 | 42% | +0.74 | 28.67 | 51% | -1.21 | -2.23 | -2.2 vs +46.2 | +1.6 vs +15.6 | -0.54 | 1.0 | 2/7 | no |
| 15 | `GEN-261027-01-MACDhge0p12-Ret15mAT…` | -0.43 | 9.43 | 43% | -0.99 | 36.17 | 40% | -1.52 | +3.36 | -1.9 vs +46.2 | -3.5 vs +15.6 | -1.53 | 1.0 | 0/7 | no |
| 16 | `GEN-261026-03-NewLOD-Flow3lem0p37-…` | -1.03 | 7.24 | 33% | -0.70 | 17.21 | 40% | +0.26 | -0.74 | -1.8 vs +46.2 | -1.3 vs +15.6 | -1.9 | 1.0 | 0/7 | no |
| 17 | `GEN-261023-09-ORBfailDn-Ret15mge0p…` | +0.49 | 18.76 | 55% | -1.18 | 24.26 | 39% | -2.21 | -3.74 | +1.8 vs +46.2 | -3.1 vs +15.6 | -0.17 | 1.0 | 1/7 | no |
| 18 | `GEN-261022-05-MACDhge0p079-UpWickg…` | -1.30 | 11.6 | 36% | +0.21 | 17.93 | 49% | +0.04 | -6.63 | -3.9 vs +46.2 | +0.4 vs +15.6 | -0.95 | 1.0 | 1/7 | no |
| 19 | `GEN-261027-10-FlowShiftlem1p2-MACD…` | -0.90 | 10.28 | 36% | -1.30 | 26.43 | 51% | +1.44 | -5.20 | -3.9 vs +46.2 | -4.0 vs +15.6 | -1.41 | 1.0 | 0/7 | no |
| 20 | `GEN-261029-06-EMAdChgge0p092-DayRn…` | -0.94 | 12.58 | 43% | -1.66 | 45.71 | 46% | -3.44 | -9.45 | -5.9 vs +46.2 | -2.8 vs +15.6 | -1.95 | 1.0 | 0/7 | no |
| 21 | `GEN-261019-10-FlowShiftge0p42-SMA5…` | -1.69 | 8.52 | 36% | -0.39 | 44.41 | 51% | -2.50 | +1.09 | -8.9 vs +46.2 | +0.4 vs +15.6 | -2.03 | 1.0 | 0/7 | no |
| 22 | `GEN-261020-09-EMAdChgge0p093-Z12le…` | -0.81 | 8.98 | 42% | -2.01 | 27.86 | 38% | -1.86 | -5.25 | -4.2 vs +46.2 | -8.8 vs +15.6 | -1.63 | 1.0 | 0/7 | no |
| 23 | `GEN-261020-10-BBpctge0p81-ORBfailD…` | -2.33 | 13.64 | 31% | -1.28 | 16.45 | 42% | +2.27 | -1.83 | -7.3 vs +46.2 | -3.4 vs +15.6 | -2.15 | 1.0 | 0/7 | no |
| 24 | `GEN-261023-07-RSIslopege9p1-BarRng…` | -1.39 | 26.31 | 42% | -2.78 | 28.4 | 29% | +4.07 | +8.78 | -3.3 vs +46.2 | -6.4 vs +15.6 | -1.56 | 1.0 | 0/7 | no |
| 25 | `RW3-gapdn-rsi5pop-flowsell-short-F…` | -1.97 | 18.96 | 33% | -2.98 | 52.17 | 34% | -6.71 | -3.55 | -5.2 vs +46.2 | -4.4 vs +15.6 | -3.36 | 1.0 | 0/7 | no |
| 26 | `RW5-heat30-flowsell-rsi5pop-gapdn-…` | -2.96 | 20.92 | 35% | -3.05 | 49.81 | 43% | -5.56 | -2.59 | -6.5 vs +46.2 | -4.7 vs +15.6 | -4.03 | 1.0 | 0/7 | no |
| 27 | `L3-gap-slope-fromopen-FD` | -1.89 | 15.42 | 37% | -3.34 | 49.1 | 38% | -5.13 | +1.25 | -13.4 vs +46.2 | -9.5 vs +15.6 | -3.04 | 1.0 | 0/7 | no |
| 28 | `GEN-261026-07-Flow3ge0p56-BBpctge0…` | -4.36 | 22.45 | 26% | -1.32 | 23.91 | 41% | -2.94 | -15.40 | -9.5 vs +46.2 | -1.9 vs +15.6 | -3.46 | 1.0 | 0/7 | no |
| 29 | `CWT14-failbrk-orl-p10-long-WB5` | -2.26 | 53.45 | 44% | -4.51 | 181.12 | 36% | -4.72 | -4.16 | -15.6 vs +46.2 | -14.8 vs +15.6 | -3.4 | 1.0 | 0/7 | no |


The full per-split detail is in `out_tables.md`, `out/solo_summary.csv`, `out/results.json` and `out/weekly_r.csv`.
That detail covers trades a week, total R, green weeks (of traded weeks and of all weeks), green rolling 3-session rate,
worst week, max drawdown, R without its best week, avg R without its best day, best-day share, t, and book %/yr against
SPY %/yr.

## POST-HOC addendum: pile-up days (requested after scoring; `posthoc_pileup.py`, `out_posthoc.txt`, `out/posthoc_*.csv`)
A pile-up setup-day has lots > 3x that setup's median lots per traded day, or > 20 lots. This section is post-hoc: the
candidate list, the bar and the verdict above are unchanged.

**1. Live records (non-Graveyard, to 11-27).**
- Pile-up setup-days are 453 of 2,213 setup-days. They hold 68% of lots and −3,213R of the −4,190R total.
- **11 of the 25 TOP25 candidates lead only because of pile-up days.** Without those days, their live R is ≤ 0 and
  they drop out of the top 25:

  | Candidate | Live R | Live R without pile-up days |
  |---|---|---|
  | GEN-261022-05 | +99.3 | −20.3 |
  | GEN-261023-07 | +63.9 | −7.6 |
  | GEN-261026-07 | +98.9 | −2.7 |
  | GEN-261020-09 | +76.0 | −29.1 |
  | GEN-261027-10 | +25.8 | −16.8 |
  | L3-gap-slope-fromopen-FD | +33.4 | −33.9 |
  | CWT14-WB5 | +11.2 | −1.6 |
  | NM-RWN5-WB3 | +11.3, all on one day | none left |
  | NM-RWN4 | +8.9 | −0.5 |
  | NM-RWN3 | +6.3 | −2.2 |
  | NM-RWR4 | +5.0 | −0.2 |

- Only 8 of the 25 stay in the top 25 without pile-up days. Ranked per setup-day, 24 of the 25 stay.
- 17 setups that are not candidates enter the top 25 once pile-up days are excluded (`out/posthoc_new_ex_pileup_top25.csv`).
  - Examples: RW7-gapdn-bounce-early-WB3 (rank 59 → 2), NM-ETF-late-dip-di-long (38 → 4), GEN-261021-06 (107 → 6),
    NM-ETF-WB4, ST8-volspikedn, CWT13, NM-HL-T75 and ST7.
  - They were not replayed here. Earlier bench10 runs (VPRIMARY-1130) already found NM-ETF-late-dip and ST7 not
    positive on both CHECK and T2. The rest are a sensible next run if the owner wants the ex-pile-up list tested
    the same way.

**2. Solo bench books without pile-up days** (`out/posthoc_solo_pileup.csv`).
- Setups positive on both CHECK and T2: 4 with pile-up days and still **4 without**. They are the same four NM shorts.
- Their R/week without pile-up days, T2 / CHECK:

  | Setup | T2 R/wk | CHECK R/wk |
  |---|---|---|
  | NM-RWR4 | +0.06 | +0.08 |
  | NM-RWN5 | +0.03 | +0.29 |
  | NM-RWR3 | +0.03 | +0.25 |
  | NM-RWN5-WB3 | +0.01 | +0.43 |

- In the bench, pile-up days hurt the losers and flatter the in-sample winners in about equal measure:
  - GEN-261026-07 in T2 goes from −4.36 to −1.89R/wk without its pile-up days.
  - GEN-261023-07 in FIT goes from +4.07 to −4.22R/wk without them.
  - GEN-261020-10 in FIT goes from +2.27 to −0.54R/wk.
- No setup turns positive on both splits once pile-up days are removed. The verdict does not change.

## Pairs / triples

| Combo | T2 one acct R/wk | T2 separate R/wk (per $100k) | CHECK one acct R/wk | CHECK separate R/wk (per $100k) | green wk C+T2 one / sep | skipped in one acct (netting, slots, halt) | shared sym-days | opposite | corr daily R |
|---|---|---|---|---|---|---|---|---|---|
| RWR4+RWN5 | +0.13 | +0.13 (+0.07) | +0.42 | +0.42 (+0.21) | 37% / 37% | 0, 0, 0 | 0 | 0 | -0.034 |
| RWR4+RWR3 | +0.13 | +0.13 (+0.07) | +0.50 | +0.50 (+0.25) | 39% / 39% | 0, 0, 0 | 0 | 0 | -0.031 |
| RWR4+RWN5-WB3 | +0.11 | +0.11 (+0.06) | +0.63 | +0.63 (+0.32) | 37% / 37% | 0, 0, 0 | 0 | 0 | -0.057 |
| RWN5+RWR3 | +0.05 | +0.05 (+0.03) | +0.68 | +0.68 (+0.34) | 36% / 36% | 0, 0, 0 | 57 | 0 | 0.254 |
| RWN5+RWN5-WB3 | +0.03 | +0.03 (+0.01) | +0.81 | +0.81 (+0.41) | 24% / 24% | 0, 0, 0 | 139 | 0 | 0.853 |
| RWR3+RWN5-WB3 | +0.03 | +0.03 (+0.01) | +0.90 | +0.90 (+0.45) | 34% / 34% | 0, 0, 0 | 46 | 0 | 0.302 |
| RWR4+RWN5+RWR3 | +0.16 | +0.16 (+0.05) | +0.80 | +0.80 (+0.27) | 44% / 44% | 0, 0, 0 | 0, 0, 57 | 0, 0, 0 | -0.034, -0.031, 0.254 |
| RWR4+RWN5+RWN5-WB3 | +0.14 | +0.14 (+0.05) | +0.93 | +0.93 (+0.31) | 40% / 40% | 0, 0, 0 | 0, 0, 139 | 0, 0, 0 | -0.034, -0.057, 0.853 |
| RWR4+RWR3+RWN5-WB3 | +0.14 | +0.14 (+0.05) | +1.02 | +1.02 (+0.34) | 45% / 45% | 0, 0, 0 | 0, 0, 46 | 0, 0, 0 | -0.031, -0.057, 0.302 |
| RWN5+RWR3+RWN5-WB3 | +0.06 | +0.06 (+0.02) | +1.10 | +1.20 (+0.40) | 36% / 37% | 0, 0, 3 | 57, 139, 46 | 0, 0, 0 | 0.254, 0.853, 0.302 |

- Correlations are of daily R over CHECK + T2 sessions, with zero on days a setup did not trade.
- RWN5 and its WB3 child correlate at 0.85 and share 139 symbol-days. They are one idea, not two.
- The other pairs are uncorrelated (−0.06 to +0.30).
- One account vs separate accounts: identical except the last triple, where 3 halt skips cost 0.1R/wk. Separate
  accounts halve or third the R per $100k.

## What could not be replayed, and what was approximated
- **Not replayed: none.** All 29 candidates have a live block, a module and the data they need.
- **Approximations:**
  - T2 and EARLY use the 469 cache_fresh names, not the 1,226 lab names. Trade counts are lower there: CHECK
    trades/week are 2-4x T2.
  - `breadth` and `breadth_open` for T2 and EARLY were rebuilt from those 469 names, using the lab definition. They
    feed the 11 GEN candidates that need them.
  - EARLY `spy_fo` / `qqq_fo` come from SPY / QQQ 1-minute bars.
  - The live earnings blackout (±4 days) is not applied: the earnings file is not on this machine. bench10 did not
    apply it either.
- **Thin samples:** NM-RWN5 (24 T2 trades) and NM-RWN5-WB3 (20). EARLY is 9 weeks: descriptive only.

## What would settle the closest ones
- Each needs about t = 2.60 on independent data. At its CHECK + T2 weekly mean and spread, that takes roughly:

  | Setup | Weeks needed |
  |---|---|
  | NM-RWN5-WB3 | 208 |
  | NM-RWN5 | 857 |
  | ULT-HV1-X | 866 |
  | NM-RWR3 | 998 |
  | NM-RWR4 | 1,881 |

- Forward live sessions cannot settle these edges in any useful time. They are too small, near +0.1-0.2R a week.
- The practical reading: these setups are not losing money, but they are not an engine for an account either.
- What could change the picture is a much larger, independent sample. One option is the 1,226-name universe on T2:
  it needs the 2023-24 minute bars for the other 757 names, about 4-5 GB, so it is out of scope on this disk.

## Rule-change context (rule 2026-11-02)
- The candidates were picked on live records from 10-12 to 11-27. Ledger changes fall inside that window:
  - 10-28: Primary size.
  - 10-29: −2R latch.
  - 10-30: testing cost filter.
  - 11-11: TEAM-6.
  - 11-12: LR8 costs, −20R halt / latch on cost R, account restructure.
  - 11-16: ROT1.
  - 11-17: TSZ1.
  - 11-19: Epoch 1, U9-TGT, EXIT100.
  - 11-20: stop rounding, FOOTRACE-EXIT.
  - 11-21: cost-basis fix.
  - 11-23: ST7 out of Primary, BRAKE-BURST.
  - 11-27: GYH, ROT-B3, GEN seed.
- After the window: 11-30 AV50 / ETF-STOP50 and the Friday-review-1127 moves.
- Live records mix all of these rule sets. The replay applies one fixed rule set: today's Primary book rules with
  LIVE-L costs.

## Self-check
- **Lookahead in candidate selection:**
  - The list was frozen from live data to 11-27, before any scoring (PREREG commit).
  - CHECK overlaps the live selection window on 10-13..11-04, which is 3.5 of its 58 weeks. That flatters CHECK slightly
    for the setups that were live then.
  - GEN screens (train ≤ 2025-12, valid 2026-01+) and the NM / RW / L3 / CWT lineages were searched on FIT + CHECK
    history. Only T2 and EARLY are out of sample, and T2 is where nearly all of them fail.
- **Survivorship:**
  - The leaderboard ranks 19-33 live sessions by shrunk avg R. 28 of the 29 candidates carry the `1 day` tag.
  - The long replay shows that live rank mostly reflects luck. The live top-5 (all GEN) are −0.3 to −4.4R/wk in T2.
  - The name lists are today's names applied to the past, which flatters every split.
- **Engine vs live (`out/parity.csv`):**
  - 22 candidates traded live on 10-13..11-04. Over those days, engine and live total R correlate at 0.89, with the same
    sign for 17 of 22.
  - The engine takes 1.43x as many trades: live ran in Testing accounts with benching, rotation and half-day rules.
  - The engine finds 67% of the live symbol-days (median).
  - The engine is close enough to rank setups, but not to reproduce exact live R.
- **Multiple testing:** the t bar is max(1.5, sqrt(2 ln 29)) = 2.60. The best is 2.52 (NM-RWN5-WB3). Holm-adjusted
  bootstrap p is ≥ 0.65 for every candidate.

## Files
`PREREG.md`, `PREREG.sha256`, `candidates.py`, `candidates.csv`, `engine.py` (bench10 wrapper), `score.py` (VP-book solo /
combos / parity), `tables.py`, `out_tables.md`, `out_run.txt`, `out/`. Scratch (signals, 1-minute grids, about 170 MB) is
kept outside the repo and deleted after the run.
