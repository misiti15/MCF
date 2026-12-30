Educational only — not financial advice

# KH-04 Repeat movers — SKEPTIC (costs and tradability)

**In plain words.**
1. **WHICH WAY = FAIL stands, and costs are not what makes it fail.** Before any cost the frozen trade loses on
   the holdout (long −0.051R, short −0.001R). My own rebuild from the raw 1-minute packs gives the report's
   trade-form table to the last digit.
2. **The costs in the report are far too low.** I pulled real quotes for 4,422 name-sessions. Repeat movers have a
   quoted spread of 23 bp on average (median 16 bp) at 09:51, which is 0.24R. Crossing the quote in and out plus
   LR8 costs about 20 bp = 0.21R a trade. The report charged 5.4 bp (LR8) and 10.8 bp (LR8-strict).
3. **Re-costed at the quote, every form is 0.1-0.2R worse:** holdout long −0.29R, short −0.26R (report: −0.17R
   and −0.11R after LR8-strict). The opposite direction (reversal) also loses: −0.27R long, −0.20R short.
4. **Four in ten of these entries would not exist in a Live record.** 39% of repeat-mover entries at 09:51 have a
   spread wider than MCF's own live gate (30 bp, or a quarter of the stop). With borrow and the short-sale
   restriction, only about half of the short rows are real market shorts.
5. **The premise "repeat movers are cheap, wide, hard to borrow" is mostly false here.** The repeat list has the
   same price mix and borrow share as every eligible name, and its spread is only 2 bp wider. The exception is
   names with 3+ appearances: 40-45% cannot be shorted, 11-17% are leveraged or inverse funds.

My view: **WHICH WAY = FAIL**, by a much wider margin than reported. WHO is not a costs question; I found
nothing that changes it. Nothing I found points toward a false FAIL.

## 0. What I did, sources, rules kept

- **Sources.** (a) A bar study on **2-year history bars** (DEV 2025-04-07..2026-05-21, 280 sessions; the first 88
  HOLDOUT sessions) and **Live session bars** (the last 53 HOLDOUT sessions, from 2026-10-06); engine "KH-04
  bar-return event study with costs". (b) **Alpaca SIP quotes sample**: the best bid and offer in force at
  09:51:00 and 11:21:00 ET. Neither is Live trades, and neither is a 2-year backtest.
- **Quote sample.** Seeded (20261230), drawn from feature columns before any quote was seen. All 141 HOLDOUT
  sessions and 60 random DEV sessions; per session 7 prior-up repeats, 7 prior-down repeats and 8 names with no
  catalogue history. 4,422 name-sessions planned, 4,422 returned; median quote age 0.01 seconds.
- **Alpaca use.** 582 GET requests to the historical quotes endpoint only (4 probes + 578), 15:46-16:13 ET.
  At most 19 a minute until 16:05 ET, 30 a minute after. No bars pulled, no order endpoint touched. Keys were
  read from the environment and are in no file (checked by a text search of the run folder and the logs).
- **Locked block.** Only packs and quotes dated 2025-04-07 or later were opened; the footer was checked per pack.
- **The holdout was not re-scored.** The registered columns were only reproduced. Every new row changes the cost
  or describes the rows; none is a new cell and none can pass anything. Counted in section 4.
- **Rule-change note.** No MCF rule change touches these numbers. 1R here is 0.25 × ATR14 of the name, not an
  account R; the ARENA size (1R = 0.125% of $100,000, from 2026-12-02) is used only to size one position.
- **Not done:** no commit, no push; REGISTRY, KNOWLEDGE, backlog, ledger and config untouched.

| script (`code/`) | what it does |
|---|---|
| `skeptic_costs_common.py` | day-clustered statistics; LR8 written from `mcf/costs.py`; LR8-strict |
| `skeptic_costs_01_rawpack.py` | re-downloads all 421 scored packs; rebuilds entry, stop path and exit for all 461,119 eligible name-sessions with own code |
| `skeptic_costs_02_tradeform.py` | compares with the builder; rebuilds T-CONT; composition, short side, stops, price buckets |
| `skeptic_costs_03_quotes_sample.py` | the paced quote sample |
| `skeptic_costs_04_quote_fills.py` | spreads; trade form at the quote (sampled trades and all rows) |
| `skeptic_costs_05_extras.py` | size at the quote, the live gate, T-REV at the quote, break-even, price basis |
| `skeptic_costs_06_direction_check.py` | is a lean hiding behind the unhedged trade form |

Tables and printed output: `skeptic_costs/` (`02_out.txt`, `04_out.txt`, `05_out.txt`, `06_out.txt` and the csv files).

## 1. Findings, ranked by severity

### F1 (high; wrong cost basis, verdict unchanged): the cost lines leave out the spread

**What is wrong.** The study fills at bar prints (the 09:51 open, the exit bar's close). A print carries no
spread. LR8 was built to sit on top of paper fills that already pay the quote, so "after LR8" here has no spread
in it. LR8-strict adds 1 cent a side, which is 1-2 bp on these names (median price $85). KNOWLEDGE.md already
says this (2026-12-28 line); HOLDOUT.md states the cost lines without the caveat.

**Measured (Alpaca SIP quotes sample; repeat-mover names).**

| block | n / sessions | spread at 09:51, mean / median / 90th pct | spread at 11:21, mean / median | spread at 09:51 in R, mean / median | half in + half out | charged LR8 / LR8-strict (entry price, no stop charge) | **measured: crossing + LR8** |
|---|---|---|---|---|---|---|---|
| HOLDOUT | 1,974 / 141 | 23.4 / 16.2 / 51.5 bp | 12.3 / 8.6 bp | 0.24 / 0.17 | 17.9 bp | 3.6 / 7.5 bp | **21.4 bp** |
| HOLDOUT, 2-year history bars | 1,232 / 88 | 23.4 / 16.5 / 51.9 bp | 12.4 / 8.6 bp | 0.24 / 0.17 | 17.9 bp | 3.5 / 7.5 bp | 21.4 bp |
| HOLDOUT, Live session bars | 742 / 53 | 23.5 / 15.4 / 51.4 bp | 12.2 / 8.6 bp | 0.24 / 0.17 | 17.8 bp | 3.6 / 7.6 bp | 21.4 bp |
| DEV | 840 / 60 | 21.5 / 14.6 / 47.9 bp | 12.8 / 9.3 bp | 0.22 / 0.15 | 17.1 bp | 3.7 / 8.1 bp | 20.7 bp |

- **Why it bites so hard here:** 1R is small. 1R = 0.25 × ATR14 is 88 bp of price at the median on the holdout
  (10th to 90th percentile about 50 to 180 bp). One basis point is 0.011R, so a 20 bp round trip is 0.21R.
- **The entry instant is the expensive one.** The same names are quoted about half as wide at 11:21 as at 09:51.
- **The print is a fair mid.** The 09:51 open print differs from the quote mid by −0.1 bp on average (median
  absolute gap 2.2 bp), and the measured entry penalty (12.1 bp long, 11.3 bp short) equals the half-spread.

**By price (HOLDOUT, repeat names).** LR8-strict falls with price; the quoted spread rises with it (crossing alone: 10 bp at $10-50, 22-24 bp above $100).

| price | n | spread at 09:51, mean / median | charged LR8-strict | measured crossing + LR8 | fails the live spread gate |
|---|---|---|---|---|---|
| $5-10 | 52 | 14.0 / 12.5 bp | 29.2 bp | 28.0 bp | 4% |
| $10-20 | 152 | 12.3 / 8.1 bp | 17.4 bp | 18.5 bp | 6% |
| $20-50 | 386 | 13.7 / 8.0 bp | 9.6 bp | 14.9 bp | 15% |
| $50-100 | 500 | 23.3 / 16.2 bp | 6.2 bp | 20.2 bp | 41% |
| $100-250 | 521 | 29.3 / 21.9 bp | 4.8 bp | 24.3 bp | 55% |
| $250+ | 363 | 31.5 / 24.4 bp | 3.9 bp | 26.2 bp | 59% |

- **The registered "cost tiers" are price tiers, and mislabelled.** The "low" tier (price above about $35) was
  charged 5.6 bp and measures 22.1 bp. The "high" tier was charged 16.8 bp and measures 18.2 bp. The row "cost
  tier high +0.0083 ATR, t 1.49" in HOLDOUT.md section 3 is the cheap-to-trade low-priced group, not the dear one.
- **Funds are the cheap names:** plain, bond and inverse funds measure 8-11 bp; single stocks 22.2 bp.
- **Caveat on the level.** These are quoted spreads of the national best bid and offer. Small real orders often
  fill inside the quote. MCF's convention is that paper pays the quote, so I kept it. The table in section 2 also
  shows a "half the crossing" line; every form is still negative there.
- **Cross-check with MCF Live.** Entries that pass the live gate have a mean spread of 10.3 bp (HOLDOUT) and
  9.9 bp (DEV). The Live journals show 9.3 bp at the signal (`research/live_ready/NOTES.md`). The sample agrees
  with Live where Live exists.

### F2 (high; confirms the FAIL): there is nothing to trade before costs, in either direction

HOLDOUT, avg R per session-mean, before any cost (my rebuild; identical to the report).

| form | n / sessions | before costs | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|
| T-CONT long | 13,027 / 141 | −0.051 | −0.058 | −0.065 | n/m | −1.84 |
| T-CONT short, easy to borrow and not restricted | 11,614 / 141 | −0.001 | −0.009 | −0.017 | n/m | −0.04 |
| T-REV long (post-hoc) | 13,613 / 141 | −0.017 | −0.024 | −0.031 | n/m | −0.60 |
| T-REV short, easy to borrow and not restricted (post-hoc) | 10,939 / 141 | +0.040 | +0.028 | +0.019 | 28.8% | +1.19 |

- **The one positive is market drift.** A blind short of every name with no catalogue history made +0.057R
  before costs on the same holdout mornings (n 137,998, w/o best +0.048, w/o top 2 +0.039, best-day share 17.6%,
  day t +1.67), and a blind long lost −0.061R. On DEV the signs were the other way (blind long +0.034R). The
  repeat trades simply follow the tape.
- **Break-even.** B1 on the holdout is −0.0019 ATR = −0.008R = −1.5 bp of price per trade (DEV +0.06 bp). The
  measured round trip is about 20 bp. The lean would have to be more than ten times its size, with the right sign.
- **A false lead I checked and closed.** Long prior-down repeats beat a blind long by +0.044R on the holdout
  (141 sessions, w/o best +0.041, w/o top 2 +0.038, share 7.4%, day t +2.57). It is a beta effect: with the
  registered hedge and matched control the same names show −0.0037 ATR (n 13,613 / 141, w/o best −0.0049, w/o
  top 2 −0.0059, share n/m, day t −0.74), and on DEV the blind difference is +0.004R (t +0.26). Not a lead.

### F3 (medium): four in ten entries fail MCF's own live spread gate

The live runner takes a market entry only when the spread is at most 30 bp and at most 25% of the stop
(`live.max_spread_bps`, PROT-01). At 09:51 (Alpaca SIP quotes sample, repeat names):

| block | wider than 30 bp | wider than 25% of the stop | fails either | spread of passing entries | spread of failing entries |
|---|---|---|---|---|---|
| HOLDOUT (1,974) | 25.7% | 36.6% | **39.4%** | mean 10.3 bp (0.11R), median price $61 | mean 43.7 bp (0.44R), median price $130 |
| DEV (840) | 22.9% | 32.7% | **37.4%** | mean 9.9 bp (0.10R), median price $54 | mean 41.0 bp (0.43R), median price $121 |

- **Passing entries only, at the quote (HOLDOUT, sampled trades):** long −0.248R (n 607 / 141, w/o best −0.264,
  w/o top 2 −0.281, share n/m, day t −4.46); short, easy to borrow and not restricted, −0.133R (n 496 / 139,
  −0.150 / −0.162, share n/m, day t −2.13). Still negative.
- **Size.** The displayed offer is about one MCF position: median $16,600 against a $14,100 position on the
  holdout ($7,900 on DEV). It is smaller than the position 43% of the time (62% on DEV). The crossing cost is a
  floor for anything larger.

### F4 (medium): who is on the repeat list, and how much of the short side is real

Share of rows, from the builder's flags (no outcome used).

| group (HOLDOUT; DEV in brackets) | rows | median price | under $20 | not easy to borrow or unknown | short-sale restricted | cannot be shorted (either) | leveraged / inverse fund |
|---|---|---|---|---|---|---|---|
| no catalogue history | 138,098 | $85 ($78) | 10.1% (10.4%) | 15.8% (19.1%) | 2.9% (1.9%) | 17.4% (20.0%) | 4.3% (3.4%) |
| all repeats | 26,658 | $85 ($79) | 10.2% (11.7%) | 13.0% (17.9%) | 3.7% (4.0%) | 15.4% (20.1%) | 4.7% (4.4%) |
| yesterday's list (lag 1) | 6,338 | $84 ($78) | 10.4% (12.2%) | 14.6% (19.6%) | 7.3% (8.8%) | 19.8% (25.0%) | 5.3% (4.7%) |
| yesterday's list, prior side down | 3,175 | $89 ($84) | 8.8% (10.1%) | 13.2% (17.6%) | 9.6% (11.6%) | 20.1% (24.7%) | 4.1% (4.8%) |
| 3+ appearances in 5 sessions | 534 | $55 ($48) | 14.8% (19.5%) | 36.7% (38.2%) | 11.8% (16.6%) | 40.1% (44.8%) | 17.2% (10.6%) |

- **Repeat movers as a whole are ordinary names.** Same price mix, same borrow share; the restriction is twice
  as common (3.7% against 2.9% on the holdout, 4.0% against 1.9% on DEV) but still rare. Their spread is 2.3 bp
  wider than no-history names the same morning (141 sessions, w/o best +2.05, w/o top 2 +1.89, share 10.1%,
  day t +2.31; DEV +2.9 bp, t +2.30).
- **The 3+ group is different:** lower priced, 1R twice as wide, 40-45% not shortable, and one in six a leveraged
  or inverse fund on the holdout. Its "15-17% hit rate" belongs to names that are hard to trade short.
- **The restriction was handled correctly by the builder.** The frozen short form drops rows where the name was
  10% under the prior close on the prior session or today before the entry (4.0% of holdout short rows, 4.7% on
  DEV), plus names not easy to borrow. 85.3% of holdout short rows are left (81.0% on DEV).
- **Adding the live spread gate, about half is left.** 42.0% of the easy-to-borrow, unrestricted short entries
  fail the gate, so about 49% of the prior-down repeat names were real market shorts under MCF's own rules.
- **Restricted rows are not where the money was hiding in a usable way.** On the holdout they made +0.151R
  before costs (n 541 / 127, w/o best +0.122, w/o top 2 +0.099, share 20.3%, day t +1.91); on DEV +0.018R
  (n 1,243 / 246, +0.006 / −0.004, share 67.2%, t +0.36). Unfillable as market shorts, and not stable.
- **Limits.** The borrow flag is a December 2026 snapshot; 8-14% of rows have no class and count as not
  shortable; the restriction is rebuilt from regular-session bars. Borrow fees are taken as zero, as LR8 does.

### F5 (low): stop fills are a little kind

- **Stop rate 42-45%.** 88-92% of stops fill exactly at the stop price; the rest gap through and fill at the
  bar's open. Mean fill is 0.4-0.6 bp beyond the stop; the bar's extreme is 11-13 bp beyond it.
- **Bounds (HOLDOUT, after LR8-strict):** stop filled half-way to the bar's extreme: long −0.193R, short (all
  names) −0.132R; at the extreme: −0.218R and −0.154R (registered −0.169R and −0.110R).
- **Live paper stops fill about 4.6 bp beyond the stop** before LR8 is added. On LR8 that moves the long from
  −0.110R to −0.134R and the short from −0.054R to −0.079R.

### F6 (low): 5% of DEV rows sit on a different price basis than the real market

- **What.** The 2-year history bars are split-adjusted. For 93 of 4,422 sampled name-sessions the bar price and
  the quote differ by more than 3%: 5.0% of DEV rows, 1.3% of HOLDOUT rows on 2-year history bars, 0.2% on Live
  session bars. Half are later forward splits, half later reverse splits (leveraged and volatility funds).
- **Effect.** Cents-based costs and the $5 price floor are applied to the adjusted price. On those rows
  LR8-strict was charged 7.3 bp; on the real price it is 20.4 bp. 9 sampled rows were really under $5. Moves in
  ATR units and R are scale-free, so no result changes. The quotes were rescaled to the bar basis before use.

### Checked and clean

- **The trade form is reproduced exactly from the raw packs.** All 461,119 eligible name-sessions: 0 entry
  minutes differ, entry and exit prices equal, 0 stop flags differ, gross R and LR8-strict R equal to 1e-15. The
  T-CONT table of HOLDOUT.md section 3 is reproduced to three decimals on both blocks and both bases.
- **LR8 is applied as `mcf/costs.py` defines it.** My formula equals `mcf.costs.lot_costs` on 6,000 trades (gap
  2e-16 a share): entry 1 bp; time exit max(1 cent, 1 bp); stop exit max(2 cents, 4 bp) in place of the market
  exit; SEC from 2026-04-04; TAF; CAT. The builder prices the exit slip and the SEC fee at the entry price; with
  the exit price the mean changes by 0.00002R. LR8-strict adds the stop charge on top, as registered.
- **Entry is the minute after the decision.** Features use bars that start before 09:50; the 09:50 bar is
  skipped; the fill is the open of the 09:51 bar (98% of rows; the rest 09:52-09:55). 0 entries before 09:51.
  The skipped minute is worth at most 1.2 bp (0.013R) on any side and block.
- **Bar time stamps are right.** The quote mid at 09:51:00.000 sits 2.2 bp (median absolute) from the bar's open
  print; an ordinary one-minute range of these names is 11-12 bp and the entry bar's 18-21 bp.
- **Statistics.** Per-session means, "without best day" dropping the highest session, as FROZEN.md fixed.
  Analyst B's losing-row column (drops the most negative day) is the one to ignore.
- **Tiers.** Spreads and measured costs are the same on 2-year history bars and Live session bars.

### Not covered

- ATR14 itself was not recomputed by me (the builder's 14-row check and the other skeptics cover it).
- Quotes were sampled at two fixed instants (09:51:00 and 11:21:00), not at each stop time. A stopped trade is
  charged the entry crossing plus the LR8 stop charge only.
- Entries at 09:52-09:55 (2% of rows) were not sampled.
- DEV rows are re-costed from 60 sampled DEV sessions, HOLDOUT rows from all 141.
- Halts: 36-39% of trades miss at least one 1-minute bar in the 90 minutes and 8-9% miss ten or more. These are
  thin minutes, not shown to be halts; I did not separate them.
- Resting (limit) entries could earn the spread. That is a different study and a rule-26 ask-first item.

## 2. Corrected numbers (old -> new)

Trade form T-CONT, avg R per session-mean. "At the quote" = buy at the offer and sell at the bid in force, then
plain LR8 (what a Live paper trade plus LR8 would book). "Shadow fills B" adds max(2 cents, 7.2 bp) at the
entry and 3 bp on a stop (`config/default.yaml shadow.fill_profiles.B`). All rows: half-spreads applied by price
bucket × dollar-volume tercile from the sample of the same block (bar study + Alpaca SIP quotes sample,
extrapolated). Best-day share is n/m in every re-costed row (totals negative).

| side | block | n / sessions | reported LR8 | reported LR8-strict | **at the quote** | w/o best day / w/o top 2 | day t | shadow fills B | half the crossing |
|---|---|---|---|---|---|---|---|---|---|
| long | DEV | 24,896 / 280 | −0.026 | −0.092 | **−0.209** | −0.217 / −0.223 | −8.63 | −0.330 | −0.118 |
| long | HOLDOUT | 13,027 / 141 | −0.110 | −0.169 | **−0.287** | −0.294 / −0.300 | −10.43 | −0.399 | −0.198 |
| short, easy to borrow and not restricted | DEV | 21,463 / 280 | −0.101 | −0.165 | **−0.310** | −0.315 / −0.320 | −13.26 | −0.438 | −0.206 |
| short, easy to borrow and not restricted | HOLDOUT | 11,614 / 141 | −0.058 | −0.112 | **−0.261** | −0.269 / −0.276 | −8.19 | −0.376 | −0.159 |
| short, all names | HOLDOUT | 13,613 / 141 | −0.054 | −0.110 | **−0.253** | −0.261 / −0.269 | −8.16 | −0.367 | −0.153 |

The same on only the trades whose own quotes were sampled (direct; no averaging by bucket):

| side | block | n / sessions | before costs | LR8-strict | **at the quote** | w/o best day / w/o top 2 | day t | shadow fills B |
|---|---|---|---|---|---|---|---|---|
| long | HOLDOUT | 987 / 141 | −0.088 | −0.206 | **−0.296** | −0.309 / −0.319 | −6.67 | −0.408 |
| short, easy to borrow and not restricted | HOLDOUT | 855 / 141 | +0.012 | −0.099 | **−0.204** | −0.215 / −0.226 | −4.31 | −0.320 |
| long | DEV | 419 / 60 | +0.032 | −0.090 | **−0.167** | −0.189 / −0.210 | −2.38 | −0.283 |
| short, easy to borrow and not restricted | DEV | 337 / 60 | −0.137 | −0.266 | **−0.355** | −0.383 / −0.409 | −4.66 | −0.485 |

The sampled subsets differ from the full blocks before costs by sampling noise; the cost step is the same in all.

Other lines:

| statement in the reports | old | new |
|---|---|---|
| Cost per trade, HOLDOUT long (with stop charges) | 0.059R LR8 / 0.118R LR8-strict (5.4 / 10.8 bp) | 0.21R at the quote (20.1 bp); 0.31R with shadow fills B (29.9 bp) |
| Cost per trade, HOLDOUT short (easy to borrow, not restricted) | 0.057R / 0.111R (4.5 / 8.9 bp) | 0.21R (20.1 bp); 0.32R (29.3 bp) |
| "median quote 2.5 bp LR8 / 5.9 bp LR8-strict" (HOLDOUT.md section 3) | reads like a quote | it is a modelled cost (2.4 / 5.8 bp at the entry price on the holdout); the measured quoted spread is 16.2 bp median, 23.4 bp mean |
| "No spread data" (caveats) | none | 4,422 name-sessions measured (this file) |
| Cost tier "low" / "high" | 5.6 / 16.8 bp | measured 22.1 / 18.2 bp: the tiers are price tiers |
| Share of prior-down repeat names that can be shorted | 85.3% HOLDOUT, 81.0% DEV | about 49% once MCF's live spread gate is added |
| T-REV (not scored on the holdout) | — | post-hoc: long −0.017R before costs, −0.131R LR8-strict, −0.272R at the quote; short (easy to borrow, not restricted) +0.040R, −0.070R, −0.201R |
| "DEV longs lose less was market drift" | stated | confirmed: blind long of no-history names +0.034R on DEV, −0.061R on the holdout |

## 3. What stands

- **WHICH WAY = FAIL.** Condition 5 fails on both sides, both blocks and every cost level, including zero cost
  on the holdout long and half the quoted spread on every form. Conditions 1-4 are not cost questions and I found
  nothing that moves them: the hedged matched excess is zero for prior-up and prior-down names alike.
- **WHO.** Not a costs question. The repeat rate is a count of list membership; no fill enters it. On the open
  ruling (PASS through A5 or "FAIL — absorbed"), the costs view adds one fact: a PASS proposes a ranker feature,
  and the feature adds no recall (A1), so I see no reason to overturn the frozen reading.
- **The salvage, with its tradability stated.** Yesterday's list is a real 45-name watchlist. About 60% of its
  09:51 entries pass the live spread gate (41% fail), 20-25% of the names cannot be shorted, and it carries no
  side. For the 3+ group, 40-45% cannot be shorted.
- **Survivorship.** Unchanged from BUILD.md: 2-year history bars are survivor-biased (19 of 1,301 early names
  vanish later; names never pulled are invisible). Spreads and costs are the same on the Live session tier.

## 4. Extra looks, counted (all post-hoc; none a new cell, none can pass)

| script | rows | what |
|---|---|---|
| `02` | 8 registered cells rebuilt (× 3 cost bases), not new | T-CONT, both blocks |
| `02` | 66 | T-REV (8), blind no-history trades (4), T-CONT minus blind (4), short-side splits (14), stop / minute / size rows (12), price buckets (24) |
| `04` | 107 | spread groups (45), paired spread difference (2), sampled trades at 7 fill levels (42), all rows at 6 fill levels (18; counted 3 a cell) |
| `05` | 11 | size at the quote (2), gate pass / fail (2), T-REV at the quote (6), price basis (1) |
| `06` | 10 | B6 / B7 excess on both blocks (4), T-REV minus blind (4), B7 by tier (2) |

**194 post-hoc rows.** Disclosure: `06` reads the registered cells B6 and B7 on the HOLDOUT, which were not
frozen for it. That is 2 unfrozen cells (plus B7 by tier) looked at once after the single holdout run; both are
zero. If the orchestrator counts these rows, the run's configuration count rises by 194.

## 5. Suggested corrections and memory lines (written nowhere else)

- **HOLDOUT.md section 3:** state the trade form "at the quote" beside LR8 and LR8-strict (table in section 2);
  replace "median quote" with "median modelled cost"; rename the cost tiers as price tiers.
- **HOLDOUT.md section 5:** replace "no spread data" with the measured spread and the 39% gate failure.
- **KNOWLEDGE.md candidate line:** "Broad universe at 09:51 (eligible names, $75M+ a day, ATR 1%+): quoted spread
  mean 21-23 bp, median 15-16 bp, half as wide at 11:21; crossing in and out + LR8 = about 20 bp against 3.6 bp
  (LR8) and 7.5 bp (LR8-strict) charged. LR8-strict falls with price (29 bp at $5-10, 3.9 bp at $250+) while the
  quote crossing rises (10 bp at $10-50, 22-24 bp above $100). With 1R = 0.25 × ATR14 (about 85 bp) a
  round trip is 0.21R. 37-39% of 09:51 entries fail the live spread gate. (KH-04 SKEPTIC_COSTS, Alpaca SIP
  quotes sample, 4,422 name-sessions, 201 sessions, 2025-04..2026-12)".
- **KNOWLEDGE.md candidate line:** "2-year history bars are split-adjusted: about 5% of DEV rows sit on a price
  basis that differs from the real quote, so cents-based costs and the $5 floor are off on those rows."

## 6. Leads worth their own pre-registered test

1. **A measured cost table for Kestrel bar studies (KQ lane).** Replace LR8-strict in bar studies by a table of
   quote-crossing cost by price bucket × dollar volume × time of day, built from a pre-registered quote sample
   and checked against the Live journals' spread at the signal. *Why new:* KH-03 measured 17 crypto names; this
   run is the first broad-universe sample, and it shows LR8-strict is wrong in opposite directions at the two
   ends of the price range. A measurement, not a gate and not a limit-entry project.
2. **The spread clock.** Quoted spread at 09:51 is about twice the 11:21 spread on the same names the same day
   (23.4 against 12.3 bp). Pre-register a minute-of-day spread curve for the eligible universe (09:50 to 15:55)
   and test whether Live trade R after costs by entry time follows it. *Why new:* no stored study has spreads by
   time of day; the Live table has them only by price and dollar volume. Any use as an entry rule on proven
   setups is rule-26 ask-first; the lead is the measurement.
3. **Tradable watchlist share.** If yesterday's list is ever used as a pre-open watchlist, pre-register its
   hit rate among names that pass the live spread gate at 09:50 and can be shorted. *Why new:* the 2.5-2.8 times
   base rate was measured on all names; 41% of them fail the gate at the entry minute and the 3+ group is 40-45%
   unshortable, so the usable hit rate is not known.

Not leads: any direction rule on repeat movers (zero before costs on both blocks, both sides, hedged or not); the
"long prior-down names" difference against a blind long (a beta effect, closed in F2).
