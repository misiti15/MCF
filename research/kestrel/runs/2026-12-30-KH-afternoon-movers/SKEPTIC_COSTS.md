Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — SKEPTIC (costs and tradability)

**In plain words (what broke first).**
1. **The capture number is too generous for trading use.** The report says the noon list holds 12.3 of the
   afternoon's 45.3 movers. Real quotes at 12:01 show 26% of those flagged movers sit in names MCF's own live
   spread gate would refuse (spread over 30 bp, or over a quarter of the stop). About **9.1 a session pass the
   gate (20%)**, and about **8.3 (18%)** once down-movers that cannot be sold short at the market are removed.
2. **The quoted cost of the list (0.043R / 0.091R / 0.210R) is the cost of a trade that never stops out.** With
   the registered 1R stop (half the trades stop), the average charge is **0.064R LR8, 0.125R LR8-strict,
   0.188R at the measured quote, 0.310R with MCF shadow fills B.**
3. **TRADE = FAIL is confirmed, by a wide margin, on the holdout too.** Post-hoc (cannot pass anything): fading
   the morning move loses −0.18R a trade at the quote, following it −0.19R (6,340 / 6,235 trades, 141 sessions,
   day t −6.0 / −5.7). Before any cost both are zero (+0.010R / +0.001R).
4. **To pay the quote, a side call on this list must be right 59.5% of the time** (66% with shadow fills B).
   The list's own side information is 47-49%. That is the gap any setup built on this list has to close.
5. **What held.** The LR8 arithmetic is exact. The 12:01 open print is a fair mid (not a fill): a market order
   pays about 7 bp more. The run's "at the quote" extrapolation from KH-04's 11:21 sample was about right
   (slightly too high). The flags are not late: under 3% of flagged moves were already running at noon, and A1
   on "clean" flags only is +6.0 points (t 10.1) against +6.7.

My view: **WHO = PROMISING stands as a measurement ("carried names only"), with the capture restated as 8-9
tradable movers a session, not 12. WHICH WAY = FAIL. TRADE = FAIL.** Nothing I found points toward a false FAIL.

## 0. What I did, sources, rules kept

- **Sources.** (a) A **bar study** on 2-year history bars (DEV-score 2025-09-09..2026-05-21, 175 sessions; the
  first 88 HOLDOUT sessions) and Live session bars (the last 53 HOLDOUT sessions). Engine of every R: **"KH-04
  bar-return event study with costs", 12:01 entry** (1R = 0.25 x ATR14, 1R stop on 1-minute bars, no target,
  time exit at the 15:54 close). (b) **Alpaca SIP quotes sample**: best bid and offer in force at 12:01:00 and
  15:55:00 ET. Neither is Live trades, and neither is a 2-year backtest.
- **Quote sample.** Seeded (20261231), drawn from feature columns only (frozen rank, entry minute) before any
  quote was seen. All 141 HOLDOUT sessions and 40 random DEV-score sessions; per session 16 of the ranker's top
  50 and 8 other eligible names. 4,344 name-sessions planned, 4,344 returned at both instants; median quote age
  0.15 seconds. 50 rows (1.2%, split-adjusted history) were rescaled to the bar price basis.
- **Alpaca use.** 508 GET requests to the historical quotes endpoint in the full pull, plus at most 4 in a
  one-session probe; 21:35-21:55 ET, market closed; at most 30 a minute. No bars pulled, no order endpoint
  touched. Keys were read from the environment and are in no file (checked: 563 files scanned, 0 hits).
- **Locked block.** Nothing before 2025-09-09 was opened by my code (asserted in the loader and the puller).
- **The holdout was not re-scored.** The registered cells were only reproduced (A1 +6.67, recall 27.56% /
  20.89% / 23.78%: exact). Every new row is POST-HOC, counted in section 7, and cannot pass anything.
- **Rule-change note.** No MCF rule change enters these numbers. 1R here is 0.25 x ATR14 of the name, not an
  account R; the ARENA size (1R = 0.125% of $100,000, from 2026-12-02) is not used in any number below.
- **Not done:** no commit, no push; REGISTRY, KNOWLEDGE, backlog, ledger and config untouched.

| script (`code/`) | what it does |
|---|---|
| `skeptic_costs_common.py` | loader, frozen ranks, statistics; LR8 formulas imported from KH-04's skeptic (no new simulator) |
| `skeptic_costs_01_costs_capture.py` | cost model check, trade forms both ways on DEV and HOLDOUT, short side, capture honesty, break-even |
| `skeptic_costs_02_quotes_sample.py` | the paced quote pull (GET only) |
| `skeptic_costs_03_quote_fills.py` | spreads, live spread gate, print against quote, trade forms at the quote, tradable capture |
| `skeptic_costs_04_side_free_drift.py` | does the ranked list drift one way into the close |
| `skeptic_costs_99_headers.py` | disclaimer line on every output |

## 1. What I tried to break, and the outcome

| # | attack | outcome |
|---|---|---|
| 1 | LR8 formula wrong, or not the `mcf.costs` one | **held**: 600 sampled trades against `mcf.costs.lot_costs`, largest difference $0.000000 a share |
| 2 | builder's trade columns wrong (stops, fills) | **held**: own re-computation from the stored minute window: gross R identical on every row, 0 stop flags differ |
| 3 | builder prices the exit slip on the entry price | true, immaterial: 0.00002R on average, 0.002R at most |
| 4 | quoted cost levels understate the charge | **broke**: no-stop levels were quoted; real charge is 1.4-1.5 times higher (section 2) |
| 5 | the "at the quote" line is an 11:21 sample of other names | **held, slightly too high**: measured crossing 12.2 bp against 13.0 bp assumed (section 3) |
| 6 | the trade form charges the exit crossing on stopped trades | true: registered at-the-quote R is 0.05R too harsh; corrected in section 4. Does not change any sign |
| 7 | the 12:01 open print cannot be had | **partly broke**: it is the mid on average; a market order is about 7 bp worse (section 3) |
| 8 | names too wide for MCF's live spread gate | **broke**: 18.6% of the top 50, 26.0% of the flagged movers (section 5) |
| 9 | short side not real | **partly broke**: 20-23% of the list's shorts are not market shorts (section 5) |
| 10 | flags arrive after the move started | **held**: 2.5% already running; 16% have less than 1R left at 12:01 (section 6) |
| 11 | the holdout hides a tradable direction | **held (no)**: both forms lose on the holdout at every cost line (section 4) |
| 12 | displayed size too small for the position | **not answered**: the feed's size unit changes inside the window (round lots on 2025 sessions, shares on late-2026 sessions), so I dropped the size columns. KH-04's "offer smaller than position" row may carry the same fault and should be re-checked |

## 2. Costs: what the report quoted against what a trade pays

Top 50 of the 12:00 ranker, HOLDOUT, 7,049 rows with an entry and an exit. 1R is 86 bp of price at the median
(103 bp mean). Stop rate 54% long, 49% short.

| cost line | report (K5, no stop) | charged per trade with the 1R stop | DEV-score |
|---|---|---|---|
| LR8 | 0.043R (3.7 bp) | **0.064R** | 0.063R |
| LR8-strict | 0.091R (7.9 bp) | **0.125R** | 0.126R |
| at the quote, registered (LR8 + 2 x 11:21 half-spread) | 0.210R (16.8 bp) | 0.236R | 0.230R |
| **at the quote, measured (Q1: 12:01 and 15:55 quotes + LR8; a stopped trade pays the entry crossing only)** | 0.17R (15.9 bp) | **0.188R** | 0.189R |
| MCF shadow fills B (Q2) | not shown | **0.310R** | 0.310R |

- A stop pays max($0.02, 4 bp), which on a 1R of about 90 bp is 0.05R by itself. Analyst C said this for DEV;
  the holdout report's headline cost line (0.043R / 0.091R / 0.210R) did not carry it.
- Measured against LR8, the real round trip is **4.3 times** the LR8 charge on a no-stop basis (KH-04 found
  about 3 times on its list) and **2.0 times** LR8-strict. On the charged basis: 0.188R against 0.064R = 2.9
  times.
- Correct line to carry forward: **"about 0.19R a trade at the quote, 0.31R with shadow fills B"**.

## 3. Measured spreads at 12:01:00 and 15:55:00 (Alpaca SIP quotes sample)

| group (HOLDOUT, 141 sessions) | n | spread at 12:01, mean / median | in R, mean | spread at 15:55, mean | round-trip crossing | fails the live gate |
|---|---|---|---|---|---|---|
| top 50 of the ranker | 2,256 | 13.9 / 9.8 bp | 0.15R | 10.4 bp | 12.2 bp | **18.6%** |
| other eligible names | 1,128 | 10.1 / 7.3 bp | 0.10R | 7.8 bp | 8.9 bp | 8.8% |
| top 50, afternoon movers (the hits) | 549 | 15.8 / 10.9 bp | 0.18R | 12.0 bp | 13.9 bp | **26.0%** |
| top 50, not movers | 1,707 | 13.4 / 9.5 bp | 0.14R | 9.9 bp | 11.6 bp | 16.2% |
| top 50, on the morning list | 932 | 15.1 / 10.6 bp | 0.16R | 11.5 bp | | 22.0% |
| top 50, 2-year history bars | 1,408 | 13.6 / 9.5 bp | 0.14R | 10.5 bp | 12.1 bp | 17.8% |
| top 50, Live session bars | 848 | 14.5 / 10.2 bp | 0.16R | 10.2 bp | 12.4 bp | 20.1% |
| top 50, price $100-250 | 592 | 17.7 / 14.4 bp | 0.20R | 13.1 bp | | 30.7% |
| top 50, price $250+ | 388 | 18.6 / 14.5 bp | 0.22R | 13.2 bp | | 34.3% |
| DEV-score sample: top 50 (40 sessions) | 640 | 15.6 / 10.4 bp | 0.16R | 10.8 bp | 13.2 bp | 23.8% |

- Top 50 minus other names, paired by session: **+3.86 bp** (w/o best day +3.74, w/o top 2 +3.64, best-day
  share 4%, day t 8.19, carry t 6.74). DEV sample +6.45 bp (t 7.1). The ranked names are wider than the
  universe; KH-05's table assumed they were the same (6.5 bp against 6.0 bp half-spread).
- Gate failure, flagged movers minus other top-50 names, paired by session: **+7.9 points** (w/o best day +7.3,
  w/o top 2 +6.6, best-day share 9%, day t 3.31, carry t 3.52; 139 sessions). DEV sample +5.4 (t 1.3, 39
  sessions). Reason: the hits have a smaller 1R (79 bp of price at the median against 87 bp) and a wider spread.
  A list scored in ATR units favours names whose ATR is small next to their spread. Most failures are the
  "quarter of the stop" leg (16.3% of the top 50; 9.4% are over 30 bp), so they are tied to this engine's
  0.25 x ATR stop; a wider stop would fail fewer.
- **The 11:21 extrapolation was sound.** Assumed 2 x 6.5 bp = 13.0 bp; measured 7.0 bp at 12:01 plus 5.2 bp at
  15:55 = 12.2 bp. The spread at the close is a quarter narrower than at noon.
- **Print against quote (2,219 rows with a 12:01 print).** The 12:01 open print sits at the mid on average
  (+0.23 bp; median distance 1.5 bp; inside the 12:01:00 quote 94.5% of the time). A buyer at the offer pays
  6.6 bp more than the print, a seller at the bid gets 7.1 bp less. So "entry at the next bar open" is a real
  price but not a fill: the half-spread must be added, which Q1 does. 1.6% of top-50 rows have no print in the
  12:01 minute (entered at 12:02-12:05).
- Timing is achievable: features stop at the 11:59 close, the entry is the 12:01 open, which leaves 60 seconds
  to rank about 1,100 names.

## 4. Trade forms at the quote (POST-HOC on the holdout; cannot pass, can only confirm the FAIL)

The registered rule computed no holdout R because DEV failed. I computed it only to test for a false FAIL.
All top-50 trades, long + shorts that are easy to borrow and not under the short-sale-restriction proxy; own
12:01 / 15:55 half-spread table by price bucket and dollar-volume third. Avg = mean of per-session means.

| form, block | cost | n / sessions | avg R | w/o best day | w/o top 2 | best-day share | day t | carry t | R a session |
|---|---|---|---|---|---|---|---|---|---|
| **T-REV (fade), HOLDOUT** | before | 6,340 / 141 | +0.010 | +0.000 | −0.007 | 97% | 0.33 | 0.33 | +0.5 |
| | LR8 | | −0.054 | −0.064 | −0.071 | — | −1.80 | −1.79 | |
| | LR8-strict | | −0.115 | −0.124 | −0.132 | — | −3.78 | −3.74 | −5.1 |
| | **at the quote (Q1)** | | **−0.178** | −0.187 | −0.195 | — | −5.98 | −5.99 | **−7.9** |
| | shadow fills B (Q2) | | −0.299 | −0.309 | −0.317 | — | −9.87 | −9.73 | −13.4 |
| **T-CONT (follow), HOLDOUT** | before | 6,235 / 141 | +0.001 | −0.011 | −0.020 | over 100% | 0.03 | 0.03 | −0.3 |
| | LR8 | | −0.063 | −0.075 | −0.084 | — | −1.91 | −1.95 | |
| | LR8-strict | | −0.124 | −0.136 | −0.145 | — | −3.73 | −3.80 | −5.8 |
| | **at the quote (Q1)** | | **−0.187** | −0.198 | −0.207 | — | −5.75 | −5.75 | **−8.6** |
| | shadow fills B (Q2) | | −0.309 | −0.321 | −0.329 | — | −9.43 | −9.34 | −14.0 |
| T-REV, DEV-score | at the quote (Q1) | 7,635 / 175 | −0.185 | −0.193 | −0.200 | — | −6.49 | −6.73 | |
| T-CONT, DEV-score | at the quote (Q1) | 7,392 / 175 | −0.164 | −0.176 | −0.188 | — | −5.06 | −5.74 | |

- DEV rows reproduce analyst C to the digit at the registered cost lines (−0.119R / −0.103R LR8-strict, per
  trade; −0.223R / −0.209R registered quote). The measured quote is 0.04-0.05R kinder than the registered
  at-the-quote line and still far below zero.
- By tier, HOLDOUT, LR8-strict: T-REV −0.130R on 2-year history bars (88 sessions) and −0.089R on Live session
  bars (53); T-CONT −0.144R / −0.091R. Negative on both.
- Sampled trades at their own quotes (2,032 / 1,992 trades): T-REV −0.202R, T-CONT −0.143R at Q1. Only entries
  that pass the live spread gate: −0.207R / −0.104R. The gate does not rescue either form.
- **One thing that could be misread as a lead, and is not.** On the holdout both SHORT forms are positive before
  costs (short the morning-up names +0.106R, n 2,804, w/o best day +0.091, w/o top 2 +0.079, day t 2.43, carry
  t 2.57; short the morning-down names +0.086R, day t 1.65) and both LONG forms negative (−0.046R / −0.048R).
  The same sign in both directions means it is not about the morning move: the ranked names drifted down as a
  group. Check (`04_out.txt`): top 50 minus other names, SPY-hedged, 12:01 to close: −0.017 ATR = −0.07R on
  the holdout (w/o best day −0.019, w/o top 2 −0.021, day t −2.14, carry t −2.02), but −0.004 ATR on DEV
  (t −0.45). After the quote the short forms lose anyway (−0.084R / −0.108R, day t −1.9 / −2.1). Not stable,
  not big enough to pay costs, found after the fact among about 150 rows.

## 5. Short side and tradable capture

| HOLDOUT, top-50 events | short-sale-restriction proxy | not easy to borrow | real market shorts |
|---|---|---|---|
| T-REV shorts = morning-UP names (3,504) | 6.4% | 15.0% | 80.0% |
| T-CONT shorts = morning-DOWN names (3,536) | **11.4%** | 14.9% | 77.2% |
| DEV-score: morning-up / morning-down | 8.4% / **15.1%** | 19.7% / 21.9% | 74.9% / 68.9% |
| all eligible names | 3.8% | 14.9% | |

- Following a morning fall is where the restriction bites: one in nine such shorts (one in seven on DEV) is in
  a name already down 10% from the prior close, where a market short is not allowed. No restriction is first
  triggered inside the 12:00 bar (0.0%), so the 11:59 state knows it.
- Borrow and fund class are a December 2026 snapshot; the restriction flag is a price-rule proxy from bars.
- Leveraged and inverse funds in the top 50: 83% not easy to borrow (92 sampled rows), though their spread is
  small in R (0.07R).

**Tradable capture (levels, HOLDOUT; quote sample of 549 flagged movers scaled to all).**

| | movers a session | share of the 45.3 |
|---|---|---|
| flagged by the 12:00 list (report) | 12.3 | 27.6% |
| separate cut: not already running at noon and at least 1R left at the 12:01 open (section 6) | 11.5 | 25.6% |
| flagged, in names that pass the live spread gate (26.0% fail) | **9.1** | **20.1%** |
| flagged, passes the gate, and a down-mover can be sold short at the market (20.8% of 240 cannot) | **8.3** | **18.3%** |

DEV-score: 13.6 → 9.8 → 8.7 (21.8% / 19.3%). The two cuts (clean, tradable) were not combined; together they
would be lower still. I could not apply the same cut to the 09:50 ranker's list (no
quotes for its names), so **A1 on tradable names is unknown**: the +6.67 points is a statement about bars.

## 6. Capture honesty: flagged before the move, or after?

HOLDOUT, 2,103 flagged list moves against 4,947 unflagged (DEV in `01_capture_honesty_dev.csv`: same picture).

| | flagged | unflagged |
|---|---|---|
| best 90-minute move starts at 12:00 exactly | 11.6% | 10.2% |
| starts 12:05-12:55 | 32.1% | 29.7% |
| starts 13:00 or later | 56.3% | 60.1% |
| move is on the morning (09:50-12:00) side | 48.0% | 49.4% |
| price at the 30-minute extreme on the move's side at 11:59 | 24.0% | 24.2% |
| **already running** (starts 12:00, morning side, at the 30-minute extreme) | **2.5%** | 2.5% |
| list move, median | 0.76 ATR | 0.72 ATR |
| left from the 12:01 open to the best price, median | 0.62 ATR = 2.5R | 0.66 ATR = 2.6R |
| **less than 1R left at the 12:01 open** | **15.6%** | 8.6% |

- The flags are honest: nine in ten moves start after the decision time and more than half start after 13:00.
  The list is not a list of moves already in progress.
- Flagged movers are somewhat more used up than the ones missed (15.6% against 8.6% with under 1R left).
- A1 on clean flags only (not running, at least 1R left): **+6.01 points** (w/o best day +5.69, w/o top 2
  +5.53, best-day share 6%, day t 10.08, carry t 8.93). Against the morning range: +3.31 (t 6.08 / 6.29). The
  edge is not made of late flags.
- **The catch in "2.5R left".** Because most moves start an hour or more after the entry, a 12:01 entry with a
  1R stop is stopped 40% of the time even when the name IS a mover and the side is KNOWN. Hindsight ceiling for
  this engine: +1.23R before costs (w/o best day +1.21, day t 18; not a trade result). K4's "the prize is 14
  times the cost" compares the best price in hindsight with a no-stop cost. The honest ratio is the one below.

**Size before costs against cost (top 50, side unknown, HOLDOUT).** Mean absolute move 12:01 to close 1.38R
(median 1.07R). With the 1R stop the right side makes +0.95R, the wrong side −0.93R, a coin flip +0.01R.

| cost line | charge | side accuracy needed to break even |
|---|---|---|
| LR8 | 0.064R | 52.9% |
| LR8-strict | 0.125R | 56.2% |
| at the quote, measured | 0.188R | **59.5%** |
| shadow fills B | 0.310R | 66.0% |

The list's own side information: continuation share 48.8%, flagged movers on their morning side 47.1%.

## 7. Post-hoc count and limits

- **Post-hoc rows printed by me: 147** (step 1: 20 holdout rows and cuts; step 3: 111 spread, gate and cost
  rows across both blocks; step 4: 16). All description or re-costing; none is a new gated cell; none can pass.
  With the run's 52 configurations and 81 holdout rows, a surprise would need |t| of about 3.3. The only
  positive rows (the holdout short forms before costs, t 2.4) are well under that.
- The quote sample covers 16 of 50 ranked names a session (32%); DEV is 40 of 175 sessions and noisy.
- Quotes are the best bid and offer at one instant. Depth and impact are not measured (size columns dropped,
  attack 12). Q1 assumes one position fills at the touch.
- The live-gate test uses this engine's stop (0.25 x ATR). A setup with a wider stop fails the "quarter of the
  stop" leg less often.
- 88 of 141 holdout sessions are 2-year history bars (survivor-biased); spreads and gate failures are about the
  same on the 53 Live sessions (14.5 bp, 20.1%).

## 8. Corrected numbers to carry into NOTES

| item | report | corrected |
|---|---|---|
| cost of a top-50 trade, LR8 / LR8-strict | 0.043R / 0.091R | **0.064R / 0.125R** (with the 1R stop) |
| cost at the quote | 0.210R (extrapolated) | **0.188R measured** (0.17R with no stop); 0.310R shadow fills B |
| bar study under-charge | "about 3 times" (KH-04) | 4.3 times LR8, 2.0 times LR8-strict on this list |
| flagged movers a session | 12.3 of 45.3 (27.6%) | 12.3 on bars; **9.1 pass the live spread gate (20%); 8.3 tradable (18%)** |
| top-50 names failing the live spread gate | not measured | **18.6%** (other names 8.8%; flagged movers 26.0%) |
| short-sale-restriction proxy | 8.9% of the top 50 | 11.4% of morning-down shorts, 6.4% of morning-up shorts |
| holdout trade R | not computed | post-hoc: −0.18R / −0.19R at the quote, day t −6.0 / −5.7 |
| K4 "2.5R left, 14 times the cost" | hindsight | break-even needs 59.5% side accuracy at the quote; the list has 47-49% |
| entry at the 12:01 open | assumed | the print is the mid; a market order is 6.6-7.1 bp worse |

## 9. Follow-up areas (lane H; proposals only, for NEW sessions)

1. **Afternoon movers in cost units, on gate-passing names only.** Re-define the target as the move in
   multiples of the name's own quoted spread (or R after the quote), on names that pass the live spread gate at
   12:00, and re-ask recall there. *Why new:* every Move Hunt list so far is ranked in ATR or %, which this run
   shows tilts hits toward names with a small ATR next to their spread (26% of hits fail the gate against 16%
   of misses); no run has scored capture on the tradable subset.
2. **When does the flagged move start? A "start clock" on the noon list.** 56% of flagged moves start at 13:00
   or later and a 12:01 entry is stopped 40% of the time even with the side known. Ask whether a state read at
   the move's start (first 5-minute bar outside the 12:00-12:30 range, with volume) on the 50 listed names
   gives a side better than 59.5%, with the entry at that time. *Why new:* KH-05 asked the side once, at 12:00;
   the LD and PMDRIFT rules used fixed clock times on the whole universe, not an event time on a ranked list.
3. **Spread at the close against noon as an exit-cost fact.** Spreads on these names are a quarter narrower at
   15:55 than at 12:01 (10.4 bp against 13.9 bp) and KH-04 found 09:51 far wider (23 bp). A small measured
   spread-by-clock table (09:50, 10:30, 12:00, 14:00, 15:55) by price and dollar-volume bucket would replace
   the extrapolated "at the quote" line in every future bar study. *Why new:* a tool, not a setup; two runs have
   now each pulled a one-off sample and extrapolated across the clock.

## 10. Files

- Report: `SKEPTIC_COSTS.md`. Code: `code/skeptic_costs_*.py` (6 files).
- `skeptic_costs/`: `01_out.txt`, `01_summary.json`, `01_trade_forms_both_blocks.csv`,
  `01_capture_honesty_{dev,holdout}.csv`, `02_quotes_pull_log.json`, `03_out.txt`, `03_summary.json`,
  `03_spreads.csv`, `03_half_spread_table_{dev,holdout}.csv`, `03_tradeform_at_quote_sampled.csv`,
  `03_tradeform_at_quote_all_rows.csv`, `04_out.txt`.
- Scratch (outside git): `/home/user/kh05-scratch/sk_costs/` (34 MB: quote cache, plan, per-trade tables).
