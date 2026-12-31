Educational only — not financial advice

# KH-09 ANALYST C — lane TRADE (a measurement: MCF trades stock, not options) — DEV only

Written 2026-12-31 about 17:15-17:45 ET by the independent analyst for lane C. Only `*_dev` files were opened
(DEV-score, 175 sessions 2025-09-09..2026-05-21). **No holdout file was opened; the holdout script was run on DEV
only.** Every number is a **bar study** (2-year history bars + Alpaca option bars; DEV has no Live session bars),
engine **"KH-09 option-bar straddle event study with the options_1206 cost model"** (spread from the 2026-12-04
snapshot x 1.5 + $0.05 a contract a side; option bars are trade prints treated as mid). Not Live trades, not a
2-year backtest, not Shadow, not Session replay. Prior carried: **options as an MCF overlay: 0 of 206 cells**
(`research/options_1206/REPORT.md`). Values are % of entry premium; "mean" = mean of per-session means.
Rule-change context: none applies (no Live trade is in any number).

## In plain words (failures first)

1. **Buying the straddle on flagged names loses on DEV: C1 = −6.7% of premium a session after the cost model**
   (442 trades, 155 sessions, day t −2.75, carry t −2.99; 23% green days). It is negative past the DEV bar
   (2.72) in the wrong direction. Rule T1 needs DEV C1 > 0: **it fails on DEV already.**
2. **The loss is the cost, not the move.** Before costs C1 is +2.4% (t +0.96, not different from zero); the cost
   model charges 9.2% of premium a round trip. The trade is at zero only if the whole round trip costs about
   0.4 x the 12-04 table spread. On the tight line (0.5 x, comparison only) it is −0.7% (t −0.27).
3. **No selection edge that clears a bar: C5 = +0.5 points (73 sessions with >= 3 names, t +0.10); −1.0 w/o the
   best day.** On every session with >= 1 name (labelled post-hoc reading) it is +4.6 points (152 sessions,
   t +1.45). The MDE is 6.5 points, so +4.6 cannot be told from zero and a real edge under ~6 points cannot be
   seen with this sample. Flagged straddles lose less than their matched controls (−7.2% against −11.8%), both
   lose.
4. **Selling is worse: C6 = −11.6% a session (t −4.42)**, worst day −174%, worst single name −236% (SLV
   2025-12-26). Both sides lose after costs: the spread is wider than any edge on either side.
5. **Outside lists A-C the cost model swallows everything: C2 = −43.8%** (1,784 trades, t −25.6; before costs
   −0.2%).
6. **Getting out at 11:30 is not better: C3 = −8.8% (t −7.2)**; before costs +0.2%.
7. **Same-day expiry: C4 = −6.6% (114 trades, 38 sessions, t −0.81)**, −10.4% w/o the best day: too thin to say.
8. Coverage (K1): of 50 flagged names a session only a median 2 become a C1 trade; of the 2,183 flagged
   catalogue movers on DEV-score only 92 (4%) end inside a C1 trade.
9. No R-equivalent is given: PREREG defines none. No stock-leg line after LR8: PREREG registers no cell with a
   stock leg (BUILD deviation 10).

**DEV reading of the verdict rules:** T1 cannot hold (DEV C1 < 0). T3 needs DEV C5 > 0 and > 0 w/o best day on
the holdout: DEV C5 is +0.5 but −1.0 w/o the best day. On DEV the lane points to **FAIL** ("selection is not a
trade", M4 not falsified). The holdout is still scored once, all gated cells, from the frozen script.

## 1. MDE (printed before any cell mean)

2.49 x sd / sqrt(sessions), from the matched control straddles: sd 32.1 over 152 sessions -> **6.5 points of
premium** (with the C1 rows' own sd 30.5 over 155 sessions: 6.1).

## 2. Registered cells, DEV-score (8 configurations)

| cell | n | sessions | mean | w/o best day | w/o top 2 days | best-day share | day t | carry t | worst day | green days |
|---|---|---|---|---|---|---|---|---|---|---|
| **C1** long straddle, L50 x lists A-C, 09:51+ -> close, cost model | 442 | 155 | **−6.73** | −7.75 | −8.66 | n/a (total < 0) | **−2.75** | −2.99 | −83.8 | 23% |
| **C5** C1 − matched unflagged controls (sessions with >= 3 names) | 283 | 73 | **+0.53** | −1.01 | −2.14 | 289% | **+0.10** | +0.14 | −200.2 | 49% |
| C2 flagged, lists A-D | 1,784 | 175 | −43.78 | −44.36 | −44.80 | n/a | −25.62 | −20.61 | −115.8 | 3% |
| C3 exit 11:20-11:29 | 439 | 155 | −8.81 | −9.46 | −9.89 | n/a | −7.22 | −6.80 | −46.4 | 15% |
| C4 same-day expiry only | 114 | 38 | −6.63 | −10.35 | −13.88 | n/a | −0.81 | −0.92 | −83.8 | 42% |
| C6 mirror: SELL the C1 straddle (description only) | 442 | 155 | −11.58 | −12.10 | −12.57 | n/a | −4.42 | −5.02 | −174.4 | 32% |
| C7 C1 on the tight line (comparison only) | 442 | 155 | −0.67 | −1.70 | −2.66 | n/a | −0.27 | −0.30 | −78.6 | 33% |
| K1 coverage funnel | section 4 | | | | | | | | | |

C5: 79 sessions left out for fewer than 3 names; 37 of 442 C1 trades have no control (8.4%).
C6 worst name: SLV 2025-12-26, −236% of premium; undefined risk, never proposed.
DEV bar 2.72 (all 40 configurations): no lane C cell clears it on the positive side.

### Levels beside the cells (same cells: other cost line, the control side; not new configurations)

| line | n | sessions | mean | w/o best day | w/o top 2 days | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| C1 before costs | 442 | 155 | +2.43 | +1.39 | +0.41 | 43% | +0.96 | +1.07 |
| C1 cost charged (cost model) | 442 | 155 | 9.15 | | | | | |
| matched control straddles (784 unique), cost model | 784 | 152 | −12.35 | −13.40 | −14.28 | n/a | −4.74 | −4.82 |
| matched control straddles, before costs | 784 | 152 | −2.86 | −3.98 | −4.89 | n/a | −1.06 | −1.09 |
| matched control straddles, tight | 784 | 152 | −6.08 | −7.18 | −8.08 | n/a | −2.28 | −2.34 |
| matched control straddles, SOLD, cost model | 784 | 152 | −6.63 | −7.22 | −7.78 | n/a | −2.37 | −2.46 |
| all unflagged A-C straddles, cost model | 7,372 | 175 | −9.44 | −10.70 | −11.38 | n/a | −4.81 | −5.16 |
| C5 flagged side (trades with a control) | 405 | 152 | −7.24 | −8.30 | −9.14 | n/a | −2.99 | −3.05 |
| C5 control side | 405 | 152 | −11.79 | −13.19 | −14.10 | n/a | −4.12 | −4.27 |
| C5 before costs (>= 3 names) | 283 | 73 | −0.39 | −2.04 | −3.19 | n/a | −0.07 | −0.10 |
| C2 before costs / tight | 1,784 | 175 | −0.19 / −14.79 | −0.93 / −15.48 | −1.37 / −15.88 | n/a | −0.13 / −10.45 | −0.14 / −10.18 |
| C3 before costs / tight | 439 | 155 | +0.24 / −2.82 | −0.40 / −3.47 | −0.82 / −3.89 | 265% / n/a | +0.19 / −2.30 | +0.18 / −2.18 |
| control straddles, 11:30 exit, cost model | 780 | 152 | −9.48 | −10.21 | −10.75 | n/a | −7.01 | −7.66 |
| C4 before costs | 114 | 38 | +2.23 | −1.80 | −5.34 | 179% | +0.26 | +0.30 |
| control straddles, same-day expiry, cost model | 156 | 35 | −21.72 | −26.66 | −30.48 | n/a | −2.14 | −3.01 |
| C6 mirror on the tight line | 442 | 155 | −5.52 | −6.03 | −6.50 | n/a | −2.16 | −2.43 |

Pooled over trades, C1: mean −8.9%, median −14.9%, 24% of trades positive. DEV-score has one bar tier only
(2-year history bars); the tier split (rule T4) is printed by the script on the holdout.

## 3. Post-hoc rows (12, LABELLED exploratory; none can be a finalist; DEV-score)

| # | row | n | sessions | mean | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| C5-all | C5 on every session with >= 1 name (the other reading of the 3-name rule; in the frozen script) | 405 | 152 | +4.55 | +3.83 | +3.11 | 16% | +1.45 |
| PH1 | C1, both exit legs printed | 392 | 152 | −10.30 | −11.36 | −12.07 | n/a | −4.29 |
| PH2 | C1, expiry in 1-2 sessions | 165 | 66 | −5.17 | −7.57 | −8.91 | n/a | −1.40 |
| PH3 | C1, expiry in 3+ sessions | 163 | 60 | −10.21 | −10.60 | −10.98 | n/a | −10.02 |
| PH4 | C1, class-known common stocks | 421 | 152 | −7.71 | −8.76 | −9.69 | n/a | −3.13 |
| PH5 | HINDSIGHT ceiling: C1 trades that became catalogue movers (not knowable at 09:50) | 92 | 62 | +6.30 | +3.94 | +1.63 | 39% | +1.14 |
| PH6 | C1 by rank 1-10 / 11-25 / 26-50 (3 rows) | 90 / 143 / 209 | 67 / 87 / 116 | −11.01 / −12.63 / −4.07 | −13.08 / −13.78 / −5.68 | −14.95 / −14.76 / −7.05 | n/a | −3.01 / −4.06 / −1.16 |
| PH7 | C5-all, each difference clipped at ±100 points | 405 | 152 | +4.10 | +3.47 | +2.97 | 16% | +1.74 |
| PH8 | C1, each trade capped at +200% | 442 | 155 | −6.73 | −7.75 | −8.66 | n/a | −2.75 |
| PH9 | bridge to lane A: X (realised / implied − 1), C1 trades − their trade controls | 405 | 152 | +0.231 | +0.221 | +0.210 | 5% | +4.43 |

PH5 detail: the 92 trades that did become catalogue movers make +16.9% before costs (t +2.96) and +6.3% after
(t +1.14); the 350 that did not make −11.5% after costs (t −4.94). PH1 is a selected subset, not a bias check:
a leg goes silent mostly after a large move, so parity-priced exits are the winners (10.6% of C1 exits).

## 4. K1 coverage funnel, DEV-score (counts; 175 sessions)

| step | flagged names | median a session | sessions with any | of them catalogue movers | movers a session |
|---|---|---|---|---|---|
| L50 | 8,750 | 50 | 175 | 2,183 | 12.5 |
| weekly-capable | 4,227 | 24 | 175 | 990 | 5.7 |
| valid 09:50 straddle | 1,761 | 9 | 175 | 489 | 2.8 |
| valid + lists A-C | 437 | 2 | 156 | 94 | 0.54 |
| valid + A-C + entry print | 412 | 2 | 152 | 88 | 0.50 |
| valid + A-C + exit | 410 | 2 | 152 | 87 | 0.50 |
| C1 as traded (A-C + entry + exit; a valid 09:50 straddle is not required) | 442 | 2 | 155 | 92 | 0.53 |

All catalogue movers in E950 at any rank: 7,946 (45.4 a session); weekly-capable 3,650; valid straddle 1,148;
valid + A-C 340; A-C with a completed trade 360 (2.1 a session = 4.5% of the day's movers). C1 exits: both legs
printed 392, parity 47 (10.6%), intrinsic 3. A-C flagged candidates 505 -> entry print 445 -> exit 442.
C1 trades sit in 53 names; the top 10 names are 37% of trades (SNDK 22, INTC 20, RKLB 18, ARM 17, MU 17, CLSK
15, MRVL 15, AMD 14, ORCL 13, HIMS 13). Lists: A 70, B 156, C 216. Median entry premium $5.25; median half
spread in the cost model 4.3% of price.

## 5. Independent rebuild of A1 on DEV (PREREG section 8)

Recomputed here from raw columns (S0, close, IM, `im_atr`; own tercile and own matcher), not from the builder's
X or control file: **A1 = +0.236** (1,751 flagged name-sessions, 173 sessions, w/o best day +0.229, w/o top 2
days +0.223, best-day share 3%, day t +8.00, carry t +8.21). Levels: flagged X = −0.004 (t −0.16: realised
equals the implied move), controls X = −0.240 (realised = 0.76 x implied, t −9.4). My X equals the builder's X on
every row (largest difference 0.0). Analyst A's figure should be within 0.01 of +0.236.

## 6. What DEV says about the mechanism

- **M4 ("selection is not a trade") stands on DEV.** Flagged names do realise more of their implied move than
  matched controls (A1 +0.24), and the same gap is there inside the tradable set (PH9 +0.23, t +4.4). But in
  premium terms it is small: flagged straddles before costs +2.4% against controls −2.9%, a gap of about 4-5
  points with t about +1.3, against a round-trip cost of 9 points.
- **Where the gap goes (post-hoc, PH9 split).** With an expiry 1+ sessions away the X gap is +0.25 (t +4.5) but
  the before-cost straddle gap is +0.7 points (121 sessions, t +0.4): a bigger same-day move in implied-move
  units does not show up in the price of a multi-day straddle sold at the close. So part of A1 on those rows is
  the time rule (R1's share of today) or volatility coming back out of the option after the morning (the
  sceptical M2 reading), not money. Same-day expiry, where no model is involved: +16.5 points before costs but
  35 sessions, t +1.3, one name-session of −220. Lane A's A2 / S5 is the place where this is judged.
- **The level, not the selection, sinks the trade.** Flagged X is 0.00: the 09:50 straddle on a flagged name is
  about fairly priced before costs, on unflagged names it is over-priced. "Fair before costs" loses the spread.
- **Sellers do not collect it either** (C6 −11.6%, control straddles sold −6.6%): at 1.5 x the 12-04 spread
  neither side has an edge; on the tight line the seller of control straddles is at about 0.
- Entry is not flattered by the bars: the 09:51-09:59 entry premium is a median 0.3% below the 09:50 straddle.

## 7. What would salvage the idea (optimistic, honest)

1. **Use the finding as a stock-side fact, not an option trade.** The clean DEV fact is "flagged names move as
   much as the option market expects; other optionable names move 24% less". For a stock system that is a
   target-distance / expected-range input for flagged names (lane A / Kestrel-M territory), with no option
   spread to pay. It needs lane A's holdout first.
2. **PH5 says who-moves skill is the lever:** with perfect hindsight of which flagged names become movers the
   straddle makes +16.9% before costs and +6.3% after (t +1.1, 92 trades). A list twice as precise as L50 would
   still be near zero after the spread. So a better ranker alone does not rescue a long straddle at these costs.
3. **Costs are the binding constraint:** break-even is about 0.4 x the table spread. Only names on list A with
   live quotes could ever be measured honestly; that needs a forward paper measurement with real option quotes
   (PREREG: a PASS output only), and limit-entry work is a rule-26 guardrail (ask first), so nothing is
   proposed here.
4. **Same-day expiry** is the only place the before-cost selection gap is large (+16.5 points), on 97 trades.
   A new pre-registration on same-day expiries only, with more sessions, is the one lead; today it is noise.

## 8. Configurations counted

- **Registered, lane C: 8** (C1, C5, C2, C3, C4, C6, C7, K1), all run once on DEV-score. Gated: C1, C5.
- **Post-hoc, labelled: 12** (C5-all; PH1-PH5 = 5; PH6 = 3; PH7; PH8; PH9). None can be a finalist.
- Not counted as configurations: the before-cost / tight / control-side / tier levels beside each cell, and the
  rebuild of lane A's A1 (a check of an already registered cell).
- Multiple testing: DEV bar 2.72 over the 40 registered configurations; holdout bar 2.50 over the 8 gated
  cells. With 12 post-hoc rows added the DEV bar would be sqrt(2 ln 53) = 2.82; nothing positive is near it
  (best positive: PH5 before costs +2.96, a hindsight row; PH7 +1.74).

## 9. Data problems and choices

1. **The 3-name rule and C5.** PREREG section 5 leaves sessions with fewer than 3 flagged names out of every
   difference cell. For C5 that keeps 73 of 152 DEV sessions (median 2 trades a session). I froze C5 with the
   literal rule (>= 3) BEFORE reading any return, and print "C5-all" (>= 1 name) beside it as a labelled
   post-hoc reading. The two disagree in size (+0.5 against +4.6), not in verdict. The holdout agent should
   state which one carries T3 before the run; by the text it is the >= 3 version.
2. **SPY / QQQ are ordinary eligible names on most sessions** (`anchor` true AND `in_E950` true) and serve as
   trade controls in the builder's file (3 pairs on DEV). The script keeps them (filter = `in_E950` only); my
   rebuilt trade controls then equal the builder's file exactly (1,169 pairs, 0 different).
3. C1 does not require a valid 09:50 straddle (PREREG's trade form does not): 32 of 442 C1 trades have none
   and can have no control.
4. Costs are the 2026-12-04 spread snapshot applied back to 2025-09 (assumption); lists A-C are a look-ahead
   choice of names; option bars are trade prints, treated as mid. 53 names carry all C1 trades.
5. Catalogue movers inside E950 are 45.4 a session on DEV-score, not 50 (cause not checked here; K1 counts only).
6. `best-day share` is "n/a" where the total is negative, and above 100% where the total is near zero.
7. Alpaca requests by this analyst: 0. MarcoFlow: 0. Locked block not read (asserted in the script). Git not
   touched.

## 10. Frozen holdout script

- Spec: `results/frozen_C.json` (rules only: nothing was fitted on DEV; no free parameter).
- Script: `code/holdout_C.py`. It rebuilds the trade controls itself, prints the MDE line, the 8 registered
  cells, C5-all, the levels and the bar-tier split, and writes `C_<block>_rows.csv`, `C_<block>_funnel.csv`,
  `C_<block>.json` (with the sha256 of the script and the spec).
- Tested end to end on DEV only: `results/C_dev_rows.csv`, `results/C_dev_funnel.csv`, `results/C_dev.json`.
- Holdout command (ONCE, by the holdout agent, after the freeze commit):

```
/home/user/kh09-scratch/venv/bin/python research/kestrel/runs/2026-12-31-KH-implied-vs-realised/code/holdout_C.py --block holdout --data /home/user/kh09-scratch --out research/kestrel/runs/2026-12-31-KH-implied-vs-realised/holdout
```

- DEV-only extras (A1 rebuild, post-hoc rows): `code/analyst_c_dev.py` -> `results/C_dev_posthoc_rows.csv`.
