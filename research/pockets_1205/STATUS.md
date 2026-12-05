# Live-pocket miner (overnight 2026-12-05) — report / STATUS

Educational only — not financial advice. Research only: no config, ledger, account, order or assignment change.
Locked block 2024-11-01..2025-02-28 never read (every bar loader filters it). GET-only data. Journal copies deleted.
Engine: round 5 (r5lib / evalx / bench10; "2-year backtest"-style bench on T3 / T2 / 2024-26 replay of the 58
WB-TOP30 roster setups), no new simulator. Pre-registration: PREREG.md (fe08a621f8), PREREG_ADD1.md (9e7c9dc753),
PREREG_ADD2.md, PREREG_ADD3.md, each committed before its numbers.

## Bottom line
**0 pockets pass the BENCH PASS bar. 0 deploy stubs.** About 27,400 condition cells were scored across 8 grid passes, plus 36 bench runs
(filter applied before the testing book). No entry-time condition (time, SPY state, price, rvol, gap, VWAP distance,
ATR%, spread, sector trend, weekday, minutes since the high/low, range position, stop width, or any 2-way pair) is
positive after LIVE-L costs in both live halves, and none holds on T3 + T2 + 2024-26.
- Live (Live source, 39,288 paper trades, 258 setups, 10 accounts, 10-06..12-04): LIVE-L −0.229 R/trade (LR8 −0.158,
  raw broker R −0.109; target exits +0.48, stops −1.15, market exits −0.01). With the PREREG rules, 0 cells survive on
  LIVE-L and 0 on LR8. Every 1-way cell is negative in both halves.
- Bench base (roster, post-book, LIVE-L): T3 −0.093, T2 −0.129, 2024-26 −0.067 (gross +0.021 / +0.002 / +0.047).
  Reproduces round 5 (T3 −0.091). The best clean-window cell (T3-first discovery) has day t 1.49 out of 2,940 eligible cells,
  which is what noise looks like.
- What does carry over (filter info, not a pass): **within-setup lift**. 16 cells raise a setup's trades by more than +0.05R
  over that setup's own average in live D, live C, T3 and T2. 14 of the 16 also lift on 2024-26, which was not used to
  pick them (p ≈ 0.002 vs coin-flip). 9 of the 16 involve the **$10-20 price bucket**. But the lift lands on negative
  setups, so the absolute result stays ≤ ~0 (best pooled +0.011, px 10-20 × gap-with-trade 0.5..2%).
- Bug caught and disclosed: the journals mix ET and UTC timestamps. The first scoring pass gave about half the trades
  end-of-day features (lookahead) and showed 349 fake "survivors". Fixed before any use (ADD1); both passes count as configurations.

## Configurations
| Lane | Cells / runs | Result |
|---|---|---|
| PREREG pass 1 (bugged timestamps, invalid) | 3,359 | void (lookahead) |
| PREREG live grid, LIVE-L | 3,691 | 0 survivors, 3 near-misses (benched) |
| A1 live grid, LR8 | 3,691 | 0 survivors (6 near-misses) |
| A2 T3-first discovery | 3,322 | 0 survivors (best day t 1.49) |
| A3 T2-first mirror | 3,323 | 1 survivor, fails the bench (T3 −0.079, 2024-26 −0.109, live −0.166) |
| (A3 code run on 2024-26 for its base book; 2 "survivors" printed, never used) | 3,329 | not a lane |
| A4 relative (within-setup) pockets | 3,360 | 16 relative pockets, 0 absolute pass |
| A5 gross-edge census (info only) | 3,360 | 10 cells gross ≥ +0.15R on T3 & T2; benched as info: 0 pass, all < 0 live or on 2024-26 |
| Bench runs (filter before the book) | 9 + 1 + 16 + 10 = 36 | 0 pass |
Total about 27,435 cells + 36 bench runs. Lineage trial count rises by the same amount.

## Pocket table (every benched pocket; LIVE-L; live green % and median day are information only, rule 26)
See out/table.md for the full table (live D and C: n / avg / w/o best day / day t / green / median day; T3, T2: n / avg /
w/o best / best-day share / day t / green / median day; 2024-26 n / avg; pooled day t). Closest cells:
| pocket | live D | live C | T3 | T2 | 2024-26 | pooled day t |
|---|---|---|---|---|---|---|
| tod 13:30-15:00 × 3-15 min since the extreme in the trade direction (A5 info) | 23, −0.128 | 91, +0.210 | 1,707, +0.116 (w/o best +0.043, share 0.66) | 772, +0.050 (w/o best −0.008) | 2,702, −0.024 | 1.41 |
| tod 09:30-10:00 × gap with trade 0.5..2% (A5 info) | 163, −0.363 | 93, +0.233 | 167, +0.113 | 101, +0.052 (w/o best +0.003, share 0.94) | 465, +0.008 | 0.96 |
| px 10-20 × gap with trade 0.5..2% (A4) | 279, −0.145 | 111, +0.121 | 286, +0.033 | 248, −0.015 | 799, +0.017 | 0.20 |
| vwap > +1% with trade × sector −0.5..0 (A3) | 41, +0.012 | 41, −0.344 | 572, −0.079 | 338, +0.146 (t 2.22) | 686, −0.109 | 0.11 |
| spy30 < −0.2% × day move with trade > 2% (PREREG near-miss) | 388, +0.088 (w/o best −0.082) | 617, +0.084 (w/o best −0.013) | 2,710, −0.070 | 643, −0.090 | 4,216, −0.018 | −1.78 |

## Remedy view (report only: no gate on proven setups, no live change)
Negative pockets per the pre-registered rule (live < 0 in both halves AND ≤ −0.05 on T3 and on T2). Caveat: the
arena baseline is itself negative (live −0.229, T3 −0.093, T2 −0.129). Only **ATR% < 2%** (T3 −0.140, T2 −0.192,
2024-26 −0.134, live −0.304, pooled day t −9.2) and, more weakly, **range position < 0.2 against the trade** are clearly
worse than the baseline on every source. Weekday Wed is listed only because it met the rule; it is noise and not a mechanism.
Per live setup with ≥ 10 trades in the pocket, skipping the pocket's trades (in-sample on live; setups with all
trades inside the pocket are excluded):
| pocket | live trades | pocket avg / rest avg | setups | improve | worse | mean gain (improvers) | mean loss (worse) |
|---|---|---|---|---|---|---|---|
| ATR% < 2% | 3,052 | −0.304 / −0.223 | 49 | 30 | 18 | +0.045 | −0.023 |
| range position < 0.2 vs trade | 11,046 | −0.292 / −0.204 | 125 | 79 | 44 | +0.115 | −0.100 |
| minutes since opposite extreme 0-2 | 4,730 | −0.331 / −0.215 | 79 | 48 | 31 | +0.084 | −0.068 |
| SPY < −0.5% against the trade | 8,400 | −0.323 / −0.203 | 106 | 65 | 36 | +0.152 | −0.108 |
| Wednesday (noise) | 8,560 | −0.351 / −0.195 | 124 | 80 | 43 | +0.151 | −0.103 |
Per-setup rows: out/remedy_*.csv. A relative-negative census (A4) adds tight stops of 30-60 bp in counter-SPY trades
(spyal < −0.5 × width 30-60: within-setup −0.06..−0.13R on live D, live C, T3 and T2).

## Honest read
Three sources agree with round 5: the roster's signals have about zero gross edge out of sample. A condition can sort a
setup's trades (the price-10-20 and range-position effects persist), but it cannot turn a −0.1R signal into a
positive one after costs. The −0.23R live loss comes from the signals plus costs, not from any condition that could be
cut out. Day-level: the whole live record had 2.3% green days on LIVE-L (43 sessions). No condition made days green in
both halves.

## Next steps (backlog candidates, not applied)
1. A cost-lean execution test for the 3-15-min-pullback-after-a-fresh-extreme family. Its gross is +0.19..+0.24R on T3
   and T2, but 2024-26 and live are negative, so it is weak. Run it only as a new mechanism with its own pre-registration.
2. ATR% < 2% as a remedy candidate for the Friday review (owner's targeted-remedy rule; report only, rule 26/STOP2 apply).
3. Fix the mixed timestamp formats at the journal-reader level for every research tool (housekeeping; a lookahead trap).
