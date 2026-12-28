Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — SKEPTIC (costs and execution)

**In plain words.**
1. **The FAIL stands, and costs are not what makes it fail.** On the holdout the trades make almost nothing
   BEFORE any cost: −6.4 to −0.6 bp per stock trade for the primary, +0.9 to +3.7 bp for the two finalists. No
   cost assumption above about 4 bp a round trip would rescue a single-stock trade, and the cheapest name in the
   list costs 8.6 bp.
2. **The costs in the report are too low, not too high.** I pulled a small sample of real quotes (the national
   best bid and offer at the entry and exit instants of 160 holdout shocks). Crossing the quote in and out costs
   11-12 bp on these stocks. Added to plain LR8 that is an 18-19 bp round trip, against 14 bp charged as
   "LR8-strict" and 6.7 bp charged as "LR8".
3. **The "low-cost tier" is not low cost.** COIN, CRCL, MSTR, HOOD and HUT were charged 4.8-6.3 bp. Measured:
   8.6 to 35.7 bp. The cheapest name in the whole list is HOOD at 8.6 bp.
4. **Re-costed with fills at the quote, every trade form of every frozen cell is more negative:** −0.055R to
   −0.114R per trade (registered: −0.025R to −0.100R). With MCF's own conservative shadow fill level it is −0.106R
   to −0.206R.
5. **Two smaller execution holes:** about 21% of the "tradable" short trades of the primary and of cell 7 sit in
   names already down 10% (short-sale restriction: a market short cannot be filled there), and 4.8% of entries had
   a quote wider than the live runner's own 30 bp gate. Neither changes a sign.

My view of the verdict: **FAIL** for all three frozen cells and for the run. Condition 5 (tradable) fails by a
wider margin than reported. Nothing I found points the other way.

## 0. What I did, sources, rules kept

- **Sources.** (a) Bar study on the builder's tables, DEV 2025-03-31..2026-05-21 on **2-year history bars** and
  HOLDOUT 2026-06-01..2026-12-23 on **2-year history bars** (88 sessions) + **Live session bars** (53); engine
  "KH-03 bar-return event study with costs". (b) **Alpaca SIP quotes sample**: a new source in this run, the
  quote in force at two instants per sampled event. Neither is Live trades. Where a number mixes the two it says
  so.
- **Everything new here is a robustness check on the three frozen cells.** No new cell, window or threshold.
  62 robustness rows were computed (listed in section 4); none can be a finalist.
- **Alpaca use:** 330 GET requests to the historical quotes endpoint only, at most 18.8 a minute, over about 18
  minutes, quotes of holdout dates only (2026-06-01 on). No bars pulled, no order endpoint touched, keys read
  from the environment and written nowhere (checked by a text search of this folder).
- **Sample:** seeded (20261228), drawn before any quote was seen: 70 of the 223 cell-7 holdout events, 40 of
  the remaining P0 events, 50 of the 410 cell-22 events; 4,166 symbol quotes on 85 sessions
  (2026-06-01..2026-12-23); median quote age 0.19 seconds.
- **Not done:** nothing committed; KNOWLEDGE.md, REGISTRY.md, backlog, ledger and config untouched.
- **Rule-change note:** no MCF rule change touches these numbers (a bar study; 1R here is 0.25 × ATR14 of
  price, not an account R).

Code path (all in `skeptic_costs/`; printed output in `skeptic_costs/out/`):

| script | what it does |
|---|---|
| `common.py` | loaders, the day-clustered statistics, the LR8 formulas written out independently |
| `01_reproduce_breakeven.py` | rebuilds T1 and T2 from the raw 1-minute bars for every row of the frozen cells; before-cost bp and break-even cost |
| `02_bar_checks.py` | entry-minute range, tick floor, short-sale restriction, missing bars, price breaks |
| `03_quotes_sample.py` | the paced quote sample |
| `04_harsh_fills.py` | spreads by name; trade forms re-costed at the quote |
| `05_extras.py` | time-stamp cross-check, live spread gate, DEV re-cost, recent listings, cost tiers |
| `06_t2_cost_bp.py`, `07_dev_ex_long30.py` | pair cost in bp; Analyst B's exploratory DEV row re-costed |

## 1. Findings, ranked by severity

### F1 (high; wrong cost basis, verdict unchanged): the report's costs are understated

**What is wrong.** LR8 was built as an add-on to Alpaca paper fills, and paper fills already pay the quote
(`research/live_ready/NOTES.md`: "Paper already pays the quote", entry slip +4.4 bp = the half-spread; "all costs
are applied on top of the broker paper P/L"). This study fills at bar prints (the t+2 open, the exit bar's
close), which carry no spread. So "after LR8" here leaves out the whole spread. "LR8-strict" adds 1 cent a side
for it, which is right for a $15 stock with a 1-cent spread and far too little for a $75-160 stock whose spread
is 5-21 cents.

**Evidence (Alpaca SIP quotes sample, holdout dates).** Mean per trade, bp of price:

| rows (sampled trades) | quoted spread at entry / at exit | market fill worse than the study's print: entry / exit | charged LR8 | charged LR8-strict | **measured: quote crossing + LR8** | MCF shadow fills B |
|---|---|---|---|---|---|---|
| P0, 614 trades, 40 events, 35 sessions | 11.6 / 10.8 | +6.1 / +5.2 | 6.7 | 14.1 | **18.0** | 30.4 |
| cell 22, 209 trades, 50 events, 40 sessions | 8.2 / 8.3 | +5.1 / +4.4 | 5.5 | 11.6 | **15.0** | 25.8 |
| cell 7, 1,081 trades, 70 events, 51 sessions | 12.3 / 12.1 | +6.1 / +6.2 | 6.8 | 14.2 | **19.1** | 31.6 |

The entry offset is half the quoted spread, as it should be if the bar's open print sits at the middle of the
quote on average. Applied by name to all holdout rows, the follower leg costs 18.8 bp (P0), 14.3 bp (cell 22) and
18.9 bp (cell 7); the hedged pair costs 24.5 / 23.0 / 24.6 bp against 21.0 / 19.3 / 21.2 charged.

By name (P0 holdout rows; "measured" = each name's mean quote-crossing offsets + its plain LR8):

| name | median price | charged LR8-strict, bp | measured round trip, bp | registered tier |
|---|---|---|---|---|
| HOOD | $94 | 5.6 | 8.6 | low |
| MSTR | $119 | 5.3 | 9.8 | low |
| IREN | $40 | 10.8 | 9.9 | 61% low |
| BMNR | $18 | 14.9 | 13.5 | high |
| RIOT | $20 | 13.7 | 14.2 | high |
| CRCL | $75 | 6.3 | 14.9 | low |
| WULF | $15 | 16.8 | 15.0 | high |
| CORZ | $17 | 15.6 | 15.5 | high |
| COIN | $158 | 4.8 | 15.8 | low |
| CIFR | $16 | 21.2 | 20.7 | high |
| CLSK | $12 | 24.0 | 22.6 | high |
| BTDR | $11 | 22.4 | 24.0 | high |
| MARA | $11 | 25.5 | 24.3 | high |
| GLXY | $23 | 14.5 | 25.0 | 92% high |
| FIGR | $28 | 10.4 | 30.5 | 35% low |
| SBET | $8 | 31.2 | 31.5 | high |
| HUT | $84 | 6.0 | 35.7 | low |

- LR8-strict is about right (within 2 bp) for the penny-spread names under about $30.
- It is 1.5 to 6 times too low for HOOD, MSTR, CRCL, COIN, GLXY, FIGR and HUT.
- The registered low tier (2,603 rows) was charged 6.1 bp and measures 16.9 bp. The high tier (4,246 rows) was
  charged 18.3 bp and measures 20.0 bp. Only 15.8% of P0 rows have a measured round trip of 10 bp or less.
- This agrees with MCF's own Live table: the half-spread at the signal is 3.8-5.4 bp in every price bucket,
  including $250 and up. Spread in bp does not shrink with price; a cents-based allowance assumes it does.

**Effect on the verdict.** None on the sign: every form was already negative. It makes condition 5 fail by more
(section 2). It does change four statements in the reports:
1. "Cost tiers: the low tier is simply less negative" (HOLDOUT.md section 2, ANALYST_B.md section 3). The tiers
   are mislabelled; measured costs are 16.9 against 20.0 bp, nearly the same.
2. "A cost below 5 bp a leg, which only MSTR has" (HOLDOUT.md section 7). No name has it. MSTR measures 9.8 bp
   and the cheapest name, HOOD, 8.6 bp. The "treasury names keep 4-5 bp for 5 minutes" thread has no tradable
   member.
3. Analyst B's one salvage on DEV (exchange group, long after up-shocks, 30 minutes: +0.019R after LR8-strict,
   day t +2.12). Re-costed at the quote on the same 1,688 DEV trades / 189 sessions it is **−0.032R**, w/o best
   day −0.036, w/o top 2 −0.040, day t +0.50 (best-day share n/a, total negative); with fills B −0.075R. Rough:
   2026 spreads applied to 2025-26 trades. It was never frozen and I did not score it on the holdout.
4. On DEV, cell 7's two small positives on plain LR8 (T1-long +0.006R, T1-short +0.009R) become −0.054R
   (n 2,658 / 115, w/o best −0.060, w/o top 2 −0.065, day t −3.12) and −0.053R (n 2,187 / 102, −0.065 / −0.072,
   day t −3.49).

**Wider than this run.** Any Kestrel bar study that quotes "after LR8" on bar prints is missing the spread, and
LR8-strict understates names above about $50. KH-02 used the same two cost lines. Suggested memory line in
section 5.

### F2 (high; confirms the FAIL): no before-cost move is larger than its round-trip cost

Holdout, per trade, before any cost (bar study; `out/01_holdout.txt`). "Cost" = measured quote crossing + LR8.

| cell, form | n trades / sessions | before costs, bp | w/o best day | w/o top 2 | best-day share | day t | cost, bp | cost ÷ move |
|---|---|---|---|---|---|---|---|---|
| P0 T1-long | 3,765 / 106 | −6.43 | −7.61 | −8.69 | n/a | −0.89 | 18.8 | move < 0 |
| P0 T1-short, easy-to-borrow | 3,035 / 92 | −0.60 | −1.98 | −3.36 | n/a | +0.81 | 18.8 | move < 0 |
| P0 T2 pair | 6,849 / 128 | −1.50 | −2.25 | −2.94 | n/a | +0.69 | 24.5 | move < 0 |
| cell 22 T1-long | 919 / 102 | +1.80 | +0.90 | +0.02 | 51% | +0.80 | 14.3 | 8x |
| cell 22 T1-short, easy-to-borrow | 570 / 95 | +3.69 | +2.15 | +0.61 | 43% | +0.96 | 14.3 | 4x |
| cell 22 T2 pair | 1,704 / 126 | +2.83 | +2.49 | +2.13 | 14% | +0.70 | 23.0 | 8x |
| cell 7 T1-long | 2,127 / 80 | +0.87 | −1.25 | −2.80 | 239% | −0.22 | 18.9 | 22x |
| cell 7 T1-short, easy-to-borrow | 1,397 / 63 | +2.02 | +0.34 | −1.26 | 83% | +0.76 | 18.9 | 9x |
| cell 7 T2 pair | 3,545 / 103 | +3.63 | +2.84 | +2.11 | 23% | +1.62 | 24.6 | 7x |
| cell 7 T2 pair, short side, easy-to-borrow | 1,397 / 63 | +6.40 | +5.27 | +4.14 | 19% | +2.17 | 24.6 | 4x |

- The largest before-cost number anywhere is the short pair of cell 7, +6.4 bp, against a two-leg cost of about
  25 bp (9.9 bp even on plain LR8 with no spread at all).
- On DEV the before-cost moves were larger (cell 7 T1 +7.3 / +8.2 bp per trade) and still under half of the
  measured cost.
- **So the FAIL cannot be an artefact of harsh costs.** With a cost of zero the best single-stock form would be
  +0.023R (cell 22 T1-short, n 570 / 95, w/o best day +0.012, w/o top 2 +0.003, best-day share 50%, day t +0.87);
  cell 7's two are +0.007R and +0.009R, both ≤ 0 without the best day.
- By group the best before-cost move is cell 22's two treasury names, +5.2 bp (n 468 / 126, w/o best +4.10,
  w/o top 2 +3.20, day t +0.89) against a measured cost of 16.3 bp; every other group in every cell is at most
  +2.3 bp (`out/01_holdout.txt` and `out/04_harsh_fills.txt`, last block of each cell).

### F3 (medium): about a fifth of the "tradable" shorts could not be filled as assumed

Short-sale restriction (Reg SHO rule 201): once a stock trades 10% under the prior close, shorts may not hit the
bid for the rest of that day and all of the next. MCF's own setup code skips this case
(`mcf/strategies/research_setups.py`: "short-sale restriction territory: paper would fill what a real book will
not"). The study counted these rows as easy-to-borrow shorts.

| cell (HOLDOUT, T1-short easy-to-borrow) | rows restricted | sessions touched | restricted rows: before costs R (n / sessions) | free rows only: after LR8-strict R (n / sessions; w/o best; w/o top 2; day t) | reported, all rows |
|---|---|---|---|---|---|
| P0 | 20.8% | 46 of 92 | −0.068 (630 / 46) | −0.043 (2,405 / 91; −0.052; −0.059; −1.24) | −0.061 |
| cell 22 | 9.6% | 13 of 95 | −0.040 (55 / 13) | −0.019 (515 / 94; −0.031; −0.038; −0.78) | −0.025 |
| cell 7 | 20.6% | 33 of 63 | −0.021 (288 / 33) | −0.043 (1,109 / 62; −0.055; −0.061; −1.76) | −0.051 |

Best-day share is n/a in every row (totals negative). On DEV the share is 13.0% (P0), 12.9% (cell 22) and 15.5%
(cell 7). The restriction is rebuilt from regular-session bars (low so far that day, or the day before, at or
under 0.9 × the prior close), so it is an approximation.

**Effect on the verdict:** none. Dropping the restricted rows makes the short side a little less negative
(they were the worst rows) and it stays negative; at the measured cost it is −0.065R (P0, day t −1.95), −0.049R
(cell 22, −1.95) and −0.074R (cell 7, −2.80).

Borrow, smaller points:
- The easy-to-borrow flag is one December 2026 snapshot. On DEV 4.3% of P0's short rows are in a name's first 60
  sessions after listing (BMNR, CRCL, FIGR, GLXY), where borrow is usually hard. On the holdout it is 0%.
- None of the four leveraged funds is easy-to-borrow, so the leveraged cells have no registered short form at
  all (already reported).
- Intraday borrow fee is taken as zero, as LR8 does.

### F4 (medium): the live runner would not take 4.8% of these entries

The live entry gate is a quote no wider than 30 bp (`live.max_spread_bps`). In the sample 4.8% of 1,924 follower
entry quotes are wider: HUT 44%, FIGR 38%, GLXY 8%, every other name under 2%. These are the same names the cost
model understates most. Effect on the verdict: none; it means part of the study's trades would not exist in a
Live record, and the ones that would exist are not the cheap ones.

### F5 (low): the entry minute is not as wild as feared, and halts play no part

- The follower's entry bar (t+2) has a 1-minute range of 31-36 bp, 1.35 to 1.5 times an ordinary minute of the
  same name that session (the shock bar itself: 42-50 bp).
- Quoted spreads at the entry instant are about the same as 5 or 15 minutes later (12.3 against 12.1 bp in cell
  7, 11.6 against 10.8 in P0, 8.2 against 8.3 in cell 22). By the t+2 open the spread widening is over.
- The open print used as the fill is unbiased against the quote: the mid at the entry instant differs from it
  by −0.1 to −0.2 bp on average.
- Missing bars between the shock and the exit (a halt would show here): on the holdout 0.2-0.7% of rows miss
  at least one bar and none misses 5 or more (at most 3 missing minutes). On DEV 0.018% of P0 rows miss 5 or
  more.
- Not measured: the spread at the t+1 open (row D8, the "no delay" entry). It does not matter for the verdict:
  D8 is negative after LR8-strict in every form on the holdout as well (P0 −0.093 / −0.058 / −0.099R, cell 22
  −0.060 / −0.010 / −0.086R, cell 7 −0.046 / −0.058 / −0.077R, from `holdout/holdout_results.json`).

### F6 (low): stop fills are slightly kind

A stopped trade exits exactly at the stop price plus the LR8 stop charge. In Live the paper stop fill is itself
about 4.6 bp beyond the stop before LR8 is added (`research/live_ready/NOTES.md`). Stop rates are 5.4% (P0, 15
minutes) and 0.6-0.7% (5 minutes), so this is worth at most about 0.25 bp a trade. No effect.

### Checked and clean

- **The cost arithmetic is applied as registered.** Rebuilding T1 and T2 from the raw 1-minute bars with my own
  cost formulas matches the builder's six columns on all 12,098 holdout rows and 19,987 DEV rows of the frozen
  cells: largest difference 9e-16, no stop flag differs. The reported trade-form table (HOLDOUT.md section 3) is
  reproduced to the last digit.
- **LR8 parts** match `mcf/costs.py lot_costs` and `config/default.yaml costs.live_model`: entry 1 bp, market
  exit max(1 cent, 1 bp), stop exit max(2 cents, 4 bp) in place of the market exit, SEC fee from 2026-04-04,
  TAF, CAT. Two harmless simplifications: the SEC fee uses the entry price for a long's sale, and the TAF cap is
  ignored.
- **1R and stop** follow the MCF standard: 1R = 0.25 × ATR14 (PROT-27), ATR as `mcf/features.py atr` (plain
  14-session mean of the true range), stop one R from the entry, stop first inside a bar, gap through → bar open.
  1R is 212 bp of price at the median (10th to 90th percentile 155-320 bp), so a 14-19 bp cost is 0.06-0.09R.
- **Price breaks:** six close-to-open gaps beyond 30% in the listed names (BMNR 2025-06-30 and 07-01, SBET
  2025-05-30 and 06-13, ETHU 2025-04-07, WULF 2025-08-14). All are real moves, all in DEV, none a split; they
  widen 1R for 14 sessions after, which shrinks R numbers there rather than inflating them.
- **Time stamps (a by-product of the quotes).** The quote mid at the entry instant is within 2.8 bp (daylight
  time, 1,240 quotes) and 3.8 bp (standard time, 684 quotes) of the study's t+2 open print on average. A
  one-minute slip in either clock regime would show a gap several times larger (an ordinary 1-minute range of
  these names is 23 bp, the entry bar's 31-36 bp). On the equity side the bars are where the
  study says they are, so a real lead is not being hidden by misdated equity bars.

### Not covered

- Spreads of BITX, MSTU, MSTX and CONL were not sampled (only ETHU: 6.4 bp spread, 13.9 bp measured round trip
  against 15.7 charged). Their cells (19-21) failed on DEV before any cost (day t 1.12-1.70 against 2.52), so
  cost cannot change their status. Inverse funds are not in the study.
- Resting (limit) entries could earn the spread instead of paying it. That is a different study and an
  ask-first item under rule 26; nothing here supports it, since the before-cost move is 1-2 bp.
- Real routing may give price improvement over the quote. MCF's convention is that paper pays the quote; I kept
  it.
- Size. The displayed size at the quote is small on the multi-cent names (median 100-200 at the offer for COIN,
  CRCL, HUT, HOOD, GLXY, FIGR, read as shares), which is about one MCF position (about $6,000 at 1R = 0.125% of
  $100,000). The quote-crossing cost is therefore a floor; anything larger pays more. Not pursued.
- The quote sample is 160 events out of the cells' 431 + 410 + 223 holdout events and covers 2026-06..12 only.

## 2. The finalists' trade forms re-costed (the harsher, defensible fill)

Fill levels:
- **Registered:** entry at the t+2 open print, exit at the exit bar's close print, LR8 or LR8-strict.
- **Q1, "LR8 on its real basis":** buy at the offer and sell at the bid in force at the entry and exit instants,
  then plain LR8 on top. This is what a Live paper trade plus LR8 would book.
- **Q2, "MCF shadow fills B":** Q1 plus max(2 cents, 7.2 bp) at the entry and 3 bp more on a stop fill
  (`config/default.yaml shadow.fill_profiles.B`, the owner's conservative level).

HOLDOUT, avg R per trade, 1R = 0.25 × ATR14, session = cluster. Q1 and Q2 apply each name's mean measured
offsets to every holdout row (bar study + Alpaca SIP quotes sample; `out/04_harsh_fills.txt`, "EXTRAPOLATED").
Best-day share is n/a in every Q1 / Q2 row (totals negative).

| cell | form | n trades / sessions | registered LR8 | registered LR8-strict | **Q1** | Q1 w/o best day / w/o top 2 | Q1 day t | **Q2** (day t) |
|---|---|---|---|---|---|---|---|---|
| P0 | T1-long | 3,763 / 106 | −0.056 | −0.089 | **−0.109** | −0.116 / −0.122 | −3.72 | −0.163 (−5.65) |
| P0 | T1-short, easy-to-borrow | 3,034 / 92 | −0.029 | −0.061 | **−0.081** | −0.088 / −0.094 | −1.94 | −0.133 (−3.66) |
| P0 | T2 pair | 6,846 / 128 | −0.049 | −0.100 | **−0.114** | −0.117 / −0.119 | −5.37 | −0.197 (−9.87) |
| 22 | T1-long | 919 / 102 | −0.010 | −0.041 | **−0.063** | −0.069 / −0.074 | −2.40 | −0.119 (−4.88) |
| 22 | T1-short, easy-to-borrow | 570 / 95 | +0.001 | −0.025 | **−0.055** | −0.067 / −0.076 | −2.31 | −0.106 (−4.36) |
| 22 | T2 pair | 1,704 / 126 | −0.030 | −0.084 | **−0.111** | −0.112 / −0.114 | −11.31 | −0.206 (−19.96) |
| 7 | T1-long | 2,127 / 80 | −0.022 | −0.053 | **−0.080** | −0.087 / −0.095 | −3.25 | −0.134 (−5.26) |
| 7 | T1-short, easy-to-borrow | 1,396 / 63 | −0.020 | −0.051 | **−0.078** | −0.087 / −0.094 | −2.60 | −0.131 (−4.48) |
| 7 | T2 pair | 3,544 / 103 | −0.026 | −0.077 | **−0.097** | −0.099 / −0.101 | −5.12 | −0.180 (−9.96) |

Row counts are 1-3 lower than the report's because rows entered at t+3 (the late-entry fallback) have no quote
at their instant and are left out.

The same on only the trades whose own quotes were sampled (direct measurement, no averaging by name; small):

| cell | form | n trades / sessions | registered LR8-strict | Q1 | Q1 w/o best / w/o top 2 | Q1 day t |
|---|---|---|---|---|---|---|
| P0 | T1-long | 320 / 20 | −0.183 | −0.197 | −0.222 / −0.248 | −2.41 |
| P0 | T1-short, easy-to-borrow | 287 / 17 | +0.020 | −0.000 | −0.037 / −0.065 | +0.02 |
| P0 | T2 pair | 614 / 35 | −0.073 | −0.083 | −0.097 / −0.110 | −2.26 |
| 22 | T1-long | 135 / 29 | +0.016 | −0.004 | −0.024 / −0.045 | −0.32 |
| 22 | T1-short, easy-to-borrow | 54 / 17 | −0.149 | −0.179 | −0.206 / −0.236 | −2.20 |
| 22 | T2 pair | 209 / 40 | −0.069 | −0.105 | −0.118 / −0.130 | −3.01 |
| 7 | T1-long | 588 / 31 | −0.044 | −0.069 | −0.082 / −0.094 | −2.02 |
| 7 | T1-short, easy-to-borrow | 487 / 26 | −0.041 | −0.061 | −0.078 / −0.093 | −1.09 |
| 7 | T2 pair | 1,081 / 51 | −0.050 | −0.063 | −0.070 / −0.076 | −1.74 |

Best-day share is n/a in every Q1 row here too. These subsamples are 17-51 sessions, so their own level is noisy
(two rows happen to be slightly positive at the registered cost); the direction of the correction is the same in
all nine.

## 3. Verdict, condition by condition (costs view)

| condition | effect of this review |
|---|---|
| 1-4 (drift, robustness, tiers, placebo and controls) | not a costs question; untouched. One note: condition 3's "both bar tiers" is unaffected by the mislabelled *cost* tiers |
| 5. a trade form > 0 after LR8-strict, also w/o best day, also at t+5 | **fails for all three cells, by more than reported.** Registered: 0 of 15 rows positive. At the quote: 0 of 9, the best −0.055R. Before any cost the best single-stock form is +0.023R (cell 22 T1-short) |
| PROMISING ("1-4 hold but 5 fails: a real lead, too small or too fast for costs") | not reached by any cell (cell 7 misses 4a). On costs alone cell 7's leftover is 1-2 bp per stock trade against 19 bp, and 6.4 bp for the short pair against 25 bp: a twentieth to a quarter of what it would need |

**Verdict: FAIL** for P0, cell 22, cell 7 and the run. Where my numbers differ from the analysts' (cost per
trade, the cost tiers, the short rows that count as tradable, the "cost below 5 bp" line, the exchange-group
salvage), mine make the result more negative; none makes it less.

## 4. Robustness rows computed here (62; none a new cell, none a finalist)

- 36: Q1 and Q2 × three forms × three cells, on the sampled trades and on all holdout rows (`04_harsh_fills.py`).
- 6: T1-short without restricted rows, at LR8-strict and at Q1, three cells (`04_harsh_fills.py`).
- 12: restricted against free short rows, three cells, holdout and DEV (`02_bar_checks.py`).
- 6: Q1 on the DEV rows of the three cells, T1-long and T1-short (`05_extras.py`).
- 2: Q1 and Q2 on Analyst B's exploratory DEV row (`07_dev_ex_long30.py`).

If the orchestrator counts them, the run goes from 190 to 252 configurations and the family from 218 to 280.
The holdout was not re-scored for any registered statistic: the registered columns were only reproduced, and
the new rows change the cost, not the cell.

## 5. Suggested corrections and memory lines (not written anywhere else)

- HOLDOUT.md section 2: the "low-cost tier / high-cost tier" costs (6.1 / 18.3 bp) should read measured 16.9 /
  20.0 bp; section 7: drop "a cost below 5 bp a leg, which only MSTR has".
- HOLDOUT.md section 3 and ANALYST_B.md: T1-short rows include 21% (P0, cell 7) and 10% (cell 22) that sit
  under the short-sale restriction.
- ANALYST_B.md section 6: the exchange-group salvage is −0.032R at the quote on DEV, not a lead to follow.
- KNOWLEDGE.md candidate line: "Bar studies: 'after LR8' on bar prints omits the spread (LR8 sits on top of
  paper fills at the quote). LR8-strict is right within 2 bp for penny-spread names under about $30 and 1.5-6x
  too low above about $50 (COIN 4.8 charged / 15.8 measured, HUT 6.0 / 35.7). Crypto-stock round trip measured
  at 8.6 bp (HOOD) to 35.7 bp (HUT), mean 18-19 bp. (KH-03 SKEPTIC_COSTS, Alpaca SIP quotes sample, 160 holdout
  events, 2026-06..12)".
- KNOWLEDGE.md candidate line: "Shorts in a bar study: drop rows where the name is 10% under the prior close
  that day or the day before (short-sale restriction); 10-21% of crypto-stock short rows after down-shocks."
