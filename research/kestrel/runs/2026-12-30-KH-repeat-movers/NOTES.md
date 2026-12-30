Educational only — not financial advice

# KH-04 Repeat movers — NOTES (final write-up)

1. **What was asked:** each session has a list of its 50 biggest movers (25 up + 25 down, best 90-minute move decided from 09:50 ET). If a stock was on that list in the last 5 sessions, is it more likely to be on it again today, does knowing that add anything to what we already see at 09:50, and does it move the same way as last time or back?
2. **The answer:** yes, it moves again more often; no, that does not add movers to a 50-name list built from the 09:50 facts; and no, it has no preferred direction.
3. **The key number:** on the locked holdout a repeat name is on today's list 6.52% of the time against 3.98% for any name (1.64 times; 26,658 name-sessions, 141 sessions, day t 11.6, about 8.5-10 after allowing for runs of similar days). Adding the repeat flags to the 09:50 ranker changes the movers found in 50 names by −0.19 points (day t −0.74). The direction lean is −0.0019 ATR (26,640 events, day t −0.57).
4. **What it means for finding moves beforehand:** yesterday's list is a real 45-name watchlist that exists before the open (11% hit rate, 2.5-2.8 times the base rate, both blocks and both bar tiers). By 09:50 the opening range, opening volume and gap already say half to two thirds of it, and it tells us nothing about which side. Traded either way it loses before costs, and about 0.26-0.29R a trade once the real quote is paid.
5. **What next:** no setup and no ranker feature is proposed. Proposed: a display-only "on yesterday's list" tag idea, five small follow-ups on NEW sessions (registry rows KH-17..KH-21), and two cost-measurement tools, because this run measured that bar studies under-charge costs by about 3 times on the broad universe.

**Verdict: FAIL** — WHO = FAIL ("mostly carried": repeats are real, the 09:50 facts carry half to two thirds of the lift, the rest does not reach a 50-name list); WHICH WAY = FAIL (no particular direction). Not INFRA: every floor passes.

Run 2026-12-30 KH, lane H (Move Hunt), area KH-04. RESEARCH ONLY: nothing in the trading system was changed.

**Source of every number:** a **bar study**. DEV = **2-year history bars**, 2025-04-07..2026-05-21, 280 sessions (rankers fitted on the first 100, scored on the last 175). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions: 88 on **2-year history bars** (to 2026-10-05) + 53 on **Live session bars** (from 2026-10-06). These are NOT Live trades and NOT a 2-year backtest. Every R number comes from one engine, **"KH-04 bar-return event study with costs"** (entry at the 09:51 open, 1R = 0.25 × ATR14, stop 1R, out after 90 minutes; not the MCF backtest engine; no other simulator was written). Costs: **LR8** (`mcf.costs`), **LR8-strict** = 2 × (1 cent + 1 bp) + 1.4 bp, and, from the costs skeptic, **"at the quote"** = buy at the offer and sell at the bid from an **Alpaca SIP quotes sample** (4,422 name-sessions), then LR8.

**Rule-change context:** no Live rule affects a bar study. Inside the window: the bar tier changes at 2026-10-06; the tariff-shock sessions 2025-04-07..04-11 sit in DEV (results shown without them in section 4); the 2-year packs change price basis for a few funds at 2026-02-02, 10-06 and 11-18 (section 1, item 9); the SEC fee inside LR8 applies from 2026-04-04; ARENA (from session 2026-12-02) covers the last 14 holdout sessions and has no effect here.

Where the reports disagree, the three skeptic passes win (`SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`). All three rebuilt the primary numbers with their own code and got the same figures.

Words used below: *catalogue* = a session's 25 biggest up-moves + 25 biggest down-moves (best 90-minute move from a 5-minute decision grid 09:50-15:00, in ATR units), rebuilt from bars. *Repeat name* = on the catalogue on at least one of the prior 5 good sessions. *Base rate* = the share of all eligible names (price $5+, ATR 1%+, $75M+ a day) that make today's catalogue. *Ranker B* = a logistic score on nine facts known at 09:50 (ATR%, dollar volume, yesterday's range, 5-session range, yesterday's volume, gap, opening 20-minute range, opening volume, opening drift); *B+R* = the same plus the repeat flags. *recall@50* = the share of today's movers found in the ranker's top 50 names. *Excess* = the repeat name's market-adjusted 90-minute move in the direction of its last catalogue move, minus the same for 5 matched no-history names. *Day t* = day-clustered t, the t-statistic of the per-session values.

---

## 1. Failures, corrections and caveats first

1. **Both primary tests fail on both blocks.** P0-WHO (A1) is −0.03 points on DEV and −0.19 on the holdout against a +1.0 point floor. P0-WAY (B1) is +0.0004 ATR on DEV and −0.0019 on the holdout; it had already missed its DEV condition (|t| 0.14 against 1.5) and could not pass.
2. **0 of 12 direction cells passed on DEV** (bar |t| 2.61; closest B11 at 2.11, which flipped to −0.0033 ATR, t −0.38, on the holdout when the statistics skeptic scored it post-hoc).
3. **"Absorbed" was too strong a word** (statistics skeptic). The holdout report said the 09:50 facts carry all of the repeat lift. Measured in probability terms they carry about 66% on DEV, 52% on the holdout and 41% on Live session bars. What is left over is real (holdout: repeats move 6.52% where the baseline expects 5.29%, day t 5.8, 5.0 with carry), but it sits in names the ranker puts at rank 401 or lower, so a 50-name list gains nothing. The verdict wording is therefore "FAIL — mostly carried".
4. **The PASS reading of the raw rate (A5) is rejected.** PREREG's literal line "PASS: P0-WHO or the WHO finalist meets 1-5" would pass WHO through A5. All three skeptics ruled for PREREG's more specific clause for exactly this case (A5 and A6 pass DEV, A1 does not = FAIL). Two of A5's five conditions are also weaker than they looked: "A4 > 0" is a weak-baseline artefact (item 6) and A6's DEV ratio of 1.27 against the 1.25 floor is fragile (1.11-1.31 with finer matching; three of four versions below 1.25; it holds on the holdout at 1.23-1.42).
5. **The cost lines in the holdout report are about 3 times too low** (costs skeptic). The study fills at bar prints, which carry no spread; LR8 has no spread in it and LR8-strict adds only 1 cent a side. Measured at 09:51 on repeat names: quoted spread 23.4 bp mean, 16.2 bp median (0.24R / 0.17R); crossing in and out plus LR8 = 21.4 bp against 3.6 bp (LR8) and 7.5 bp (LR8-strict) charged. The verdict does not hang on this: the trade loses before any cost on the holdout.
6. **Leads withdrawn by the skeptics:**
   - "A4 turned positive on the holdout" (+1.17 points, t 4.39, %-ranked target): a weak-baseline artefact. With a tree learner +0.18 (t 0.9); DEV and holdout disagree (difference t 2.46).
   - A3 on the holdout (+0.53, t 2.23): below the 3.2 bar for the number of holdout rows printed.
   - "Three or more appearances continue" (DEV +0.0348 ATR, t 2.09): t 1.66 with session-and-symbol clustering; holdout −0.0078 ATR (t −0.35).
   - "Longs lose less" on DEV: market drift; it reversed on the holdout.
   - "Long prior-down repeats beat a blind long" (+0.044R, t 2.57, holdout): a beta effect; hedged and matched it is −0.0037 ATR (t −0.74).
   - "Repeat movers are cheap, wide and hard to borrow": mostly false (section 6).
7. **Corrections to earlier figures (old -> new):**
   - A5 day t 13.68 / 11.57 -> about 9-10 / 8.5-10 (runs of similar days, same names returning). A6 day t 7.24 / 6.79 -> about 5.4-6.0 / 5.5-6.4.
   - Three-or-more-appearances hit rate 17.0% / 15.0% -> 17.0-19.1% / 15.0-15.5% (by session / pooled).
   - T-CONT on the holdout: long −0.169R, short −0.112R after LR8-strict -> **−0.287R and −0.261R at the quote** (section 3).
   - "Median quote 2.5 bp LR8 / 5.9 bp LR8-strict" in HOLDOUT.md is a modelled cost, not a quote.
   - The registered "cost tiers" are price tiers and mislabelled: "low" was charged 5.6 bp and measures 22.1 bp; "high" was charged 16.8 bp and measures 18.2 bp.
   - "85.3% of prior-down repeat names can be shorted" -> about 49% once MCF's own live spread gate is added.
   - "No spread data" -> 4,422 name-sessions measured.
   - Bar for a holdout-only surprise: 1.67 (the 3 gated cells) -> 3.2 for any other holdout row (about 3.5 if every post-hoc row of the run is counted).
8. **Survivorship (what is missing).** The 2-year history bars hold names only while they were in the stored packs: 19 of 1,301 early eligible names (1.5%) vanish later and ARE in the build while they traded; names never pulled into the packs are invisible. The bias runs against the result: on DEV, names gone from the last 20 packs repeat at 9.64% against a 5.75% base (ratio 1.68; 1,431 repeat rows, 111 names), survivors 6.36% against 4.24% (1.50). The Live session tier, which has no such bias, shows the largest repeat rate (ratio 1.80). Not measurable: a name that was under $5 then and looks $5+ after a later reverse split.
9. **Data facts found on the way (none changes a number):**
   - The bar packs are themselves a trailing volatility screen: a name is in a day's pack when its mean true range over the PRIOR 14 sessions is about 1% or more (known before the open; explains the 1.2-1.3% of rows the builder flagged `hist_gap`; without them A1 −0.15, A5 +2.46, B1 −0.0016).
   - The 2-year packs were pulled on more than one date: BITI, DXD, QID and RWM change price basis on 2026-02-02, 10-06 and 11-18; SNDK and BITO on 10-06 and 11-18. The 1.5× price-break screen with its 14-session hold catches them; 573 of 164,756 holdout rows (0.35%) belong to affected names. Without every such name: A5 holdout +2.35 points (ratio 1.60, t 11.1), B1 −0.0019 ATR.
   - About 5% of DEV rows (1.3% of holdout rows on 2-year bars, 0.2% on Live session bars) sit on a split-adjusted price that differs from the real quote by more than 3%, so cents-based costs and the $5 floor are off on those rows. ATR-unit and R results are scale-free.
10. **Rebuilt catalogue, not the stored one.** The rebuilt list shares 59.9% of names with the stored Live Move Hunt catalogue on 20 common sessions (bar 55%: pass). The repeat effect carries over to the stored list (section 2).
11. **Snapshots:** the easy-to-borrow flag and fund class are a December 2026 snapshot (8-15% of rows have no class and count as not shortable); borrow fees are taken as zero.
12. **Alpaca use.** Builder, analysts, freeze / holdout stage and two skeptics: 0 requests. The costs skeptic made 582 GET requests to the historical quotes endpoint only, 15:46-16:13 ET, at most 19 a minute until 16:05 and 30 a minute after (limit about 60); no bars, no order endpoint, keys in no file. It was a paced sample, partly inside market hours; stated here so the coordinator can judge it against the "no bulk pulls" rule.
13. **Deviations from PREREG** are listed in section 9.

---

## 2. WHO: is a repeat name more likely to move big again? (percentage points; rebuilt catalogue)

### The gated cells and their supports, DEV against HOLDOUT

| cell | block | n (name-sessions) | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **A1 = P0-WHO**: recall@50 of B+R minus B | DEV | 197,597 | 175 | −0.03 | −0.09 | −0.14 | n/m | −0.13 |
| | HOLDOUT | 164,756 | 141 | **−0.19** | −0.25 | −0.31 | n/m | **−0.74** |
| | HOLDOUT, 2-year history bars | 102,872 | 88 | −0.20 | −0.30 | −0.39 | n/m | −0.58 |
| | HOLDOUT, Live session bars | 61,884 | 53 | −0.18 | −0.31 | −0.40 | n/m | −0.46 |
| **A5 = WHO finalist**: repeat rate minus base rate | DEV | 51,414 | 280 | +2.16 (6.50% vs 4.34%, ratio 1.50) | +2.13 | +2.09 | 1.9% | 13.68 (9-10 with carry) |
| | HOLDOUT | 26,658 | 141 | **+2.54** (6.52% vs 3.98%, ratio 1.64) | +2.47 | +2.40 | 3.4% | **11.57** (8.5-10) |
| | HOLDOUT, 2-year history bars | 16,858 | 88 | +2.16 (6.16% vs 4.00%, ratio 1.54) | +2.06 | +1.99 | 6.0% | 8.95 |
| | HOLDOUT, Live session bars | 9,800 | 53 | +3.16 (7.11% vs 3.95%, ratio 1.80) | +2.99 | +2.81 | 7.3% | 7.66 |
| A6: repeat rate minus no-history names with an equal 5-session range, opening range and ATR% | DEV | 49,371 | 280 | +1.36 (ratio 1.27) | +1.31 | +1.27 | 3.5% | 7.24 (5.4-6.0) |
| | HOLDOUT | 26,187 | 141 | +1.83 (ratio 1.40) | +1.74 | +1.65 | 5.5% | 6.79 (5.5-6.4) |
| A4: A1 with movers ranked in % (artefact, section 1 item 6) | DEV | 197,597 | 175 | +0.29 | +0.21 | +0.17 | 26.7% | 1.21 |
| | HOLDOUT | 164,756 | 141 | +1.17 | +1.11 | +1.06 | 5.7% | 4.39 |
| A3: B+H+R minus B+H (recent, not "usual suspects") | DEV | 197,597 | 175 | +0.08 | −0.01 | −0.07 | 118% | 0.34 |
| | HOLDOUT | 164,756 | 141 | +0.53 | +0.47 | +0.42 | 12% | 2.23 |
| A2: recall@100 (DEV only; not frozen) | DEV | 197,597 | 175 | +0.23 | +0.06 | +0.02 | 73% | 0.88 |
| DA9: A1 without leveraged / inverse funds | DEV / HOLDOUT | 190,331 / 157,586 | 175 / 141 | +0.13 / −0.32 | +0.07 / −0.37 | +0.02 / −0.42 | 46% / n/m | 0.53 / −1.25 |
| DA9: A5 without leveraged / inverse funds | DEV / HOLDOUT | 49,151 / 25,398 | 280 / 141 | +2.07 / +2.32 (ratio 1.48 / 1.59) | +2.04 / +2.25 | +2.01 / +2.20 | 1.9% / 3.6% | 14.04 / 12.09 |

- "n/m": best-day share is not meaningful where the sum of days is not positive.
- **A1 levels:** ranker B finds 23.72% of the day's movers in 50 names on the holdout, B+R 23.53% (DEV 27.90% / 27.87%).
- **PREREG conditions on the holdout.** A1: 1 (value > 0, t >= 1.67) NO; 2 NO; 3 NO; 4 (+1.0 point) NO; 5 NO. A5 meets 1-5 by the letter (ratio 1.64 against 1.25); it is reported as a measurement, not a pass (section 1, item 4).
- **Why the flags add nothing to the list:** in ranker B+R each lag flag carries a real weight (+0.16 to +0.28), but the opening range (2.21), opening volume (1.40) and gap (0.83) dominate: repeat names are already the ones that open loud. The opening 20-minute range alone finds 26.7% of the movers in 50 names on DEV; the repeat count alone 8.3% (random 4.5%).

### By lag and by count (base rate 4.34% DEV, 3.98% HOLDOUT)

| group | DEV n / sessions | DEV rate (ratio; day t) | HOLDOUT n / sessions | HOLDOUT rate (ratio; day t) | HOLDOUT lift, points: avg / w/o best / w/o top 2 |
|---|---|---|---|---|---|
| on yesterday's list (lag 1) | 12,232 / 280 | 10.89% (2.51; 14.4) | 6,338 / 141 | 11.05% (2.78; 12.1) | +7.07 / +6.87 / +6.72 |
| on the list 2 sessions ago | 12,042 / 280 | 7.72% (1.78; 9.3) | 6,258 / 141 | 8.11% (2.04; 6.4) | +4.13 / +3.77 / +3.49 |
| 3 / 4 / 5 sessions ago | about 11,900 each / 280 | 6.35% / 6.08% / 5.36% (1.46 / 1.40 / 1.24) | about 6,150 each / 141 | 5.77% / 5.30% / 4.82% (1.45 / 1.33 / 1.21; t 3.8 / 3.3 / 2.6) | +1.79 / +1.32 / +0.84 (w/o top 2: +1.41 / +0.99 / +0.65) |
| 1 appearance in 5 | 44,286 / 280 | 5.78% (1.33; 10.6) | 22,827 / 141 | 5.98% (1.50; 10.4) | +2.00 / +1.93 / +1.86 |
| 2 appearances | 6,001 / 280 | 9.01% (2.08; 9.4) | 3,297 / 141 | 8.30% (2.09; 6.6) | +4.32 / +4.12 / +3.94 |
| 3 or more | 1,127 / 253 | 17.0% (3.9; 7.5; pooled 19.1%) | 534 / 131 | 15.0% (3.8; 4.7; pooled 15.5%) | +11.0 / +10.3 / +9.7 |
| no appearance | 244,949 / 280 | 3.88% (0.90) | 138,098 / 141 | 3.50% (0.88) | −0.48 |

Best-day shares of the holdout lifts by lag are 3.5% (lag 1), 9.5% (lag 2) and 12-15% (lags 3-4); every row is in `holdout/side_by_side.csv`. The 3+ group is thin: a median of 3-4 names a session.

### How much of it the 09:50 facts already carry (statistics skeptic; post-hoc)

| block | group | n | sessions | actual | baseline expects | left over, points (w/o best / w/o top 2; best-day share) | day t (with 5-session carry) | ratio raw -> left over | share carried |
|---|---|---|---|---|---|---|---|---|---|
| DEV (cross-fit, 5 purged folds) | all repeats | 51,414 | 280 | 6.50% | 5.77% | +0.73 (+0.69 / +0.66; 5%) | 4.8 (3.3) | 1.50 -> 1.13 | 66% |
| DEV | yesterday's list | 12,232 | 280 | 10.89% | 8.90% | +1.99 (+1.82 / +1.69; 9%) | 4.5 (3.4) | 2.51 -> 1.22 | 70% |
| HOLDOUT | all repeats | 26,658 | 141 | 6.52% | 5.29% | +1.23 (+1.15 / +1.08; 6%) | 5.8 (5.0) | 1.64 -> 1.23 | 52% |
| HOLDOUT | yesterday's list | 6,338 | 141 | 11.05% | 7.88% | +3.17 (+2.96 / +2.82; 7%) | 5.6 (5.0) | 2.78 -> 1.40 | 55% |
| HOLDOUT, 2-year history bars | all repeats | 16,858 | 88 | 6.16% | 5.33% | +0.84 (+0.72 / +0.66; 15%) | 3.7 (3.5) | 1.54 -> 1.16 | 61% |
| HOLDOUT, Live session bars | all repeats | 9,800 | 53 | 7.11% | 5.24% | +1.87 (+1.69 / +1.53; 11%) | 4.7 (4.2) | 1.80 -> 1.36 | 41% |

- A tree learner as the baseline gives the same answer (+0.75 points DEV, +1.16 holdout).
- **Where the left-over movers are:** repeat names the baseline ranks 401 or lower (about 100 names a session) move 2.9-3.5% of the time against 1.9-2.0% for other names there: +0.9 movers a session on DEV, +1.6 on the holdout, spread over 100 names. Inside the baseline's own top 50 there is no stable edge (repeats 24.2% against 27.5% on DEV; 24.5% against 20.5% on the holdout).
- **A1 = FAIL survives every attempt to rescue it** (all post-hoc): more training data +0.11 (t 0.5, DEV); tree learner with the flags −0.14 (t −0.8) DEV and +0.48 (t 2.3; 2.0 with carry) holdout; +0.28 on 2-year history bars and +0.80 (t 2.5) on Live session bars; recall@25 / @100 / @200 −0.37 / +0.23 / +0.09 on DEV and +0.20 / +0.26 / +0.55 on the holdout. Nothing reaches +1.0 point on either block. Whole-list ranking quality does improve a little (holdout t 3.8, 2.8 with carry): the left-over lift again.

### Checks that it is a real, recent effect (leak skeptic)

- **No look-ahead:** an independent rebuild that can only read a name's earlier rows matches the builder on all 472,227 rows (0 mismatches on eligibility, target, flags, bins; features to 1e-10). The raw-pack reduce step matches on 3 more sessions (0 differences, 19 fields, every pack symbol).
- **Recency, not name type:** a membership 21-25 sessions ago with none in the last 5 gives 1.01 times the base rate on the holdout (1.04 on DEV). The 20 most frequent repeat names are 4.3% of repeat rows; without the 20 names that add most, A5 is +1.79 (t 12.6) DEV and +2.14 (t 11.1) holdout.
- **Not earnings:** outside an earnings window the holdout ratio is 1.64 (t 10.6); inside it 1.15 on 884 rows.
- **Not the dollar floor:** on the $95M-floor catalogue A5 is +2.61 points (ratio 1.57, t 11.7) on the holdout.
- **Stored Live Move Hunt catalogue (post-hoc; Live session bars; 20 sessions):** the rebuilt flag predicts the STORED list of the day: any of the last 5 rebuilt lists 6.78% against 3.43% (ratio 1.98, +3.36 points, w/o best +3.07, w/o top 2 +2.75, best-day share 13.3%, day t 5.26, n 3,624); yesterday's list 11.21% (ratio 3.27, t 4.92, n 889). For stored moves decided at 09:50 or later: ratios 2.16 (t 3.38) and 3.87 (t 2.96). Stored list as both flag and target (29 sessions, 4,979 rows): 7.16% against 3.44%, ratio 2.08, +3.72 points (w/o best +3.53, w/o top 2 +3.35, share 8.3%, t 7.9); that stored file mixes sets and has date gaps.

---

## 3. WHICH WAY: same side as last time, or back? (excess in ATR units; + = continuation)

| cell | block | n (events) | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| **B1 = P0-WAY**: all repeats, 90 minutes | DEV | 51,385 | 280 | +0.0004 (+0.001R) | −0.0000 | −0.0004 | n/m | 0.14 (0.08 two-way clustered) |
| | HOLDOUT | 26,640 | 141 | **−0.0019 (−0.008R)** | −0.0029 | −0.0036 | n/m | **−0.57** (−0.59) |
| | HOLDOUT, 2-year history bars | 16,845 | 88 | −0.0004 | −0.0020 | −0.0031 | n/m | −0.08 |
| | HOLDOUT, Live session bars | 9,795 | 53 | −0.0044 | −0.0059 | −0.0071 | n/m | −0.91 |
| own hedged move, no control | HOLDOUT | 26,640 | 141 | −0.0034 | −0.0046 | −0.0053 | n/m | −0.93 |
| own raw move | HOLDOUT | 26,640 | 141 | −0.0040 | −0.0054 | −0.0063 | n/m | −0.97 |
| repeats minus ordinary-move names (DB8) | DEV / HOLDOUT | 51,385 / 26,640 | 280 / 141 | +0.0004 / −0.0023 | — | — | n/m | — / −0.76 |
| 09:55 entry (DB9) | DEV / HOLDOUT | — | 280 / 141 | −0.0003 / −0.0020 | — | — | n/m | — / −0.60 |

- **PREREG conditions for B1 on the holdout:** 1 NO (DEV |t| 0.14; holdout sign opposite); 2 NO; 3 NO; 4 NO; 5 (tradable) NO.
- **Power:** B1 could have seen a lean of 0.0039 ATR = 0.016R on DEV (pre-registered placebo; 0.025R by the skeptic's stricter figure) and 0.0083 ATR = 0.033R on the holdout. Costs are 0.06R (LR8), 0.11R (LR8-strict) and 0.21R at the quote. A lean big enough to pay costs would have shown several times over: a clean "no", not an underpowered "maybe".
- **The sign chain works:** signing the same hedged move by TODAY's catalogue side (the future, on purpose) gives +0.50 ATR, t 34.
- **Continuation share:** 49.4% on the holdout (DEV 50.0%). Of the day's 50 moves, 13.38% are on a repeat name on its prior side and 13.42% on a repeat name against it (difference t −0.05).

### The other 11 registered direction cells (DEV as registered; HOLDOUT scored post-hoc by the statistics skeptic, 141 sessions each)

| cell | DEV n / avg ATR (day t) | HOLDOUT n / avg ATR (w/o best / w/o top 2; day t) |
|---|---|---|
| B2 all repeats, to the close | 51,410 / −0.0066 (−1.52) | 26,648 / −0.0013 (−0.0026 / −0.0038; −0.27) |
| B3 yesterday's list | 12,225 / +0.0035 (0.56) | 6,334 / −0.0027 (−0.0053 / −0.0069; −0.40) |
| B4 yesterday's list, to the close | 12,225 / −0.0139 (−1.01) | 6,335 / −0.0038 (−0.0073 / −0.0094; −0.38) |
| B5 list 2-5 sessions ago | 39,160 / −0.0008 (−0.31) | 20,306 / −0.0014 (−0.0022 / −0.0029; −0.39) |
| B6 prior move up | 24,896 / +0.0037 (0.99) | 13,027 / +0.0004 (−0.0008 / −0.0019; 0.09) |
| B7 prior move down | 26,489 / −0.0024 (−0.60) | 13,613 / −0.0037 (−0.0049 / −0.0059; −0.74) |
| B8 yesterday up | 6,083 / +0.0006 (0.07) | 3,161 / +0.0041 (+0.0016 / −0.0006; 0.49) |
| B9 yesterday down | 6,142 / +0.0063 (0.74) | 3,173 / −0.0102 (−0.0129 / −0.0150; −1.02) |
| B10 same side each time | 2,469 / −0.0076 (−0.81) | 1,511 / +0.0006 (−0.0036 / −0.0076; 0.05) |
| B11 both sides | 4,654 / +0.0163 (2.11) | 2,317 / −0.0033 (−0.0053 / −0.0070; −0.38) |
| B12 early move agrees | 25,158 / +0.0042 (1.21) | 13,183 / +0.0039 (+0.0024 / +0.0012; 0.81) |

All DEV rows are on 280 sessions. Best-day share is not meaningful at totals this close to zero. Largest |day t| on the holdout: 1.02. Signs by lag and by count shuffle between blocks. No pattern.

### R if traded: trade form T-CONT (trade the side of the last catalogue move; avg R per session-mean)

| side | block | n | sessions | before costs | after LR8 | after LR8-strict (w/o best / w/o top 2; day t) | **at the quote + LR8** (w/o best / w/o top 2; day t) | half the crossing |
|---|---|---|---|---|---|---|---|---|
| long | DEV | 24,896 | 280 | +0.035 | −0.026 | −0.092 (−0.100 / −0.106; −3.68) | **−0.209** (−0.217 / −0.223; −8.63) | −0.118 |
| long | HOLDOUT | 13,027 | 141 | −0.051 | −0.110 | −0.169 (−0.176 / −0.183; −5.99) | **−0.287** (−0.294 / −0.300; −10.43) | −0.198 |
| short, easy to borrow and not restricted | DEV | 21,463 | 280 | −0.041 | −0.101 | −0.165 (−0.170 / −0.174; −6.78) | **−0.310** (−0.315 / −0.320; −13.26) | −0.206 |
| short, easy to borrow and not restricted | HOLDOUT | 11,614 | 141 | −0.001 | −0.058 | −0.112 (−0.120 / −0.127; −3.38) | **−0.261** (−0.269 / −0.276; −8.19) | −0.159 |

- Best-day share is not defined on any costed row (totals negative). Stop rate 42-45%.
- "At the quote" on all rows applies sampled half-spreads by price bucket × dollar-volume third (extrapolated). Directly on trades whose own quotes were sampled (holdout): long −0.296R (n 987 / 141 sessions, w/o best −0.309, w/o top 2 −0.319, day t −6.67); short −0.204R (n 855 / 141, −0.215 / −0.226, t −4.31). With Shadow-style fills B: −0.38 to −0.44R.
- **The opposite trade (T-REV, post-hoc, holdout) also loses:** before costs long −0.017R (n 13,613, t −0.60), short +0.040R (n 10,939, w/o best +0.028, w/o top 2 +0.019, best-day share 28.8%, t +1.19); at the quote −0.272R and −0.201R. The one positive is market drift: a blind short of no-history names made +0.057R before costs the same mornings, and on DEV the signs were reversed.
- **Break-even:** B1 on the holdout is −1.5 bp of price per trade against a 20 bp round trip.
- **Only entries that pass MCF's live spread gate (holdout, sampled, at the quote):** long −0.248R (n 607 / 141 sessions, w/o best −0.264, w/o top 2 −0.281, t −4.46); short −0.133R (n 496 / 139, −0.150 / −0.162, t −2.13).

---

## 4. Tests of the result (none could break it in either direction)

- **Arithmetic:** four independent rebuilds (freeze stage, three skeptics). Target 0 of 461,119 rows differ; flags 0 differ (side: 9 near-ties on both-side days); B1 9 of 78,025 events differ (the same 9); trade form rebuilt from all 421 raw packs: 0 entry minutes, 0 stop flags differ, R equal to 1e-15.
- **Freeze order:** analysts read only the DEV files; frozen weights written 20:38:07 UTC, freeze commit `e2b8421d` 20:39:18, holdout files 20:39:29; script hash equals the committed one; the frozen weights equal an independent fit to 9 decimals. The push time could not be seen (11 seconds separate commit and run).
- **Locked block:** no 2024 tag and no daily pack opened; earliest stamp in any file 2025-03-03 14:30 UTC; quotes only from 2025-04-07 on.
- **Half-days and holes:** only the 6 excluded sessions are short; no good session has a hole in 09:51-11:28 (the worst minute keeps 89% of the usual names). Names dropped for a missing entry or exit bar: 0.06-0.07%.
- **Entry timing:** the 09:50 bar is skipped; the fill is the 09:51 open (98% of rows; the rest 09:52-09:55); 0 entries before 09:51; the quote mid at 09:51:00 is −0.1 bp from the open print on average.
- **Shock sessions (DEV without 2025-04-07..04-11):** A5 +2.08 points (n 50,491, 275 sessions, w/o best +2.05, w/o top 2 +2.01, share 2.1%, t 13.51); A6 +1.29 (t 7.01); B1 +0.0005 ATR (n 50,462, t 0.21).
- **Stability:** A5 is positive in 14 of 14 DEV months and 7 of 7 holdout months. DEV against HOLDOUT: A1 difference t −0.47, A5 1.39, A6 1.44, B1 −0.53; only A4 (2.46) and the T-CONT long (−2.03, tape drift) disagree.
- **LR8:** the builder's formula equals `mcf.costs.lot_costs` on 6,000 trades (2e-16 a share), stop cost included.
- **Stop fills are slightly kind:** 88-92% fill exactly at the stop; the Live paper stop slip of 4.6 bp would cost about 0.024R more; filling at the bar's extreme about 0.05R more.

---

## 5. Move Hunt capture

**How many of the day's 50 big movers were flagged in advance?**

| list known before the open | names a session | share of the day's movers on it: DEV | HOLDOUT (lift over the list's size; w/o best / w/o top 2 where printed; day t) | about how many of 50 |
|---|---|---|---|---|
| on the catalogue in the last 5 sessions | 184 DEV / 189 HOLDOUT (16.2% of eligible names) | 26.3% (+8.7 points, t 13.7) | 26.5% (+10.2 points, t 11.6); counted by moves 26.8% (26.5 / 26.2 w/o best / top 2) against 16.2% by chance | 13 of 50, against 8 by chance |
| yesterday's list alone | 44 / 45 (3.9%) | 10.6% | 10.6% (+6.8 points, t 12.3) | 5 of 50, against 2 by chance |
| ... with the side right | — | 13.30% on the prior side, 13.29% against | 13.38% on the prior side, 13.42% against (t −0.05) | no side information |

**Does the flag put more movers into the 50-name 09:50 list?** No. The top 50 of ranker B holds 21.74% movers on the holdout, B+R 21.59% (base rate 3.98%): −0.08 movers a session (w/o best −0.11, w/o top 2 −0.14, day t −0.66; 141 sessions). DEV 24.95% against 24.93% (−0.01 movers, t −0.11; 175 sessions).

**R after costs if the flagged names are traded** (engine "KH-04 bar-return event study with costs"; section 3): holdout long −0.110R (LR8) / −0.169R (LR8-strict) / −0.287R (at the quote), n 13,027, 141 sessions; short −0.058R / −0.112R / −0.261R, n 11,614. Before costs −0.051R and −0.001R. A repeat mover moves again; nothing in the flag says where to stand.

---

## 6. Tradability of the repeat list (costs skeptic; Alpaca SIP quotes sample + builder flags)

- **Spread at the entry minute:** 23.4 bp mean / 16.2 bp median / 51.5 bp 90th percentile at 09:51 on the holdout (1,974 name-sessions, 141 sessions; DEV 21.5 / 14.6 bp on 840 / 60). The same names at 11:21: 12.3 / 8.6 bp, about half. Both bar tiers agree (23.4 and 23.5 bp).
- **Why it bites:** 1R = 0.25 × ATR14 is 88 bp of price at the holdout median, so a 20 bp round trip is 0.21R.
- **LR8-strict is wrong in opposite directions by price:** charged 29.2 bp at $5-10 and 3.9 bp at $250+, while the measured crossing + LR8 is 28.0 bp and 26.2 bp (lowest, 14.9 bp, at $20-50).
- **39% of 09:51 entries fail MCF's own live spread gate** (at most 30 bp and at most 25% of the stop): holdout 39.4% (25.7% wider than 30 bp), DEV 37.4%. Passing entries average 10.3 bp, against 9.3 bp in the Live journals: the sample agrees with Live where Live exists.
- **Size:** the displayed offer is about one MCF position (median $16,600 against $14,100) and smaller than it 43% of the time.
- **Who is on the list:** all repeats look like every other eligible name (median price $85 both; under $20: 10.2% against 10.1%; not easy to borrow or unknown: 13.0% against 15.8%; spread 2.3 bp wider, t 2.31). The short-sale restriction is somewhat more common (3.7% against 2.9%; DEV 4.0% against 1.9%). Yesterday's list with a prior down move: 9.6% restricted, 20-25% not shortable. The 3+ group is different: median price $55, 40.1% not shortable (DEV 44.8%), 17.2% leveraged or inverse funds.
- **Short side that is real:** 85.3% of holdout short rows survive borrow and the restriction; adding the live spread gate leaves about 49%.
- Caveat: these are quoted spreads; small real orders can fill inside. The "half the crossing" column in section 3 is still negative on every form.

---

## 7. What is salvageable (leads only; all post-hoc; none may be re-scored on the spent holdout)

| lead | n | sessions | size | w/o best day | w/o top 2 days | best-day share | day t | honest weight |
|---|---|---|---|---|---|---|---|---|
| **Yesterday's list as a pre-open watchlist** (hit rate, holdout) | 6,338 | 141 | 11.05% vs 3.98%, +7.07 points | +6.87 | +6.72 | 3.5% | 12.1 | Firm as a base-rate fact on both blocks and both tiers. Not a 09:50 ranker feature, no side. 41% of its 09:51 entries fail the live spread gate; 20-25% of the names cannot be shorted. The usable hit rate is not known (KH-19) |
| **Flags with a tree learner, Live session bars only** (recall@50 with flags minus without) | 61,884 | 53 | +0.80 points | +0.66 | +0.54 | 19% | 2.5 | Failed on two of three blocks (+0.28 on the 88 holdout sessions of 2-year history bars, −0.14 on DEV). Below the 3.2 bar. Forward test only (KH-17) |
| **Counter-tape members:** on yesterday's list with only a 90-95th-percentile move (listed because its side was the quiet one that day) | 1,121 DEV / 425 HOLDOUT | 200 / 85 | repeat 10.5% / 12.0% vs 6.5% for non-members of the same size | — | — | — | not computed | Thin; members still have slightly larger moves inside the band. A new feature idea (KH-18) |
| **Pre-open ranker** (5 facts known before 09:30, with minus without the flags, recall@50) | 164,756 | 141 | +1.20 points (12.33% vs 11.13%) | +1.08 | +0.99 | 10.8% | 2.78 | DEV −0.53 (t −1.39): the sign flips. A pre-open list finds half as many movers as the 09:50 ranker. Folded into KH-19 |
| **Quiet-open repeats** (repeat names the 09:50 ranker puts at rank 401+) | about 100 names a session | 280 / 141 | 2.9% / 3.5% vs 1.9% / 2.0% | — | — | — | part of the 5.0 left-over lift | A 3% hit rate is no list. May matter for a later decision time (a note for KH-05) |
| **Not a repeat-mover result: trees against the logistic on the same nine 09:50 facts** (recall@50) | 197,597 DEV / 164,756 HOLDOUT | 175 / 141 | +2.62 / +1.25 points | +2.42 / +1.13 | +2.34 / +1.04 | 8% / 11% | 6.4 / 3.4 (3.5 with carry) | One fixed setting, no search; clears the 3.2 bar. A better "who moves" ranker, still no direction (KH-21) |

Nothing here is a setup or evidence for one. Each needs its own pre-registration and sessions from 2026-12-28 on.

---

## 8. Configurations tried (every stage, summed)

| who | count | note |
|---|---|---|
| pre-registered in PREREG | 62 | 18 gated cells + 40 descriptive + 2 trade forms + 2 capture |
| analysts A / B / C on DEV | 36 / 33 / 17 | overlapping: 60 distinct registered rows (2 are holdout-only) + 14 post-hoc |
| freeze + holdout stage | 59 rows on DEV, 72 on the HOLDOUT | 3 gated, 3 post-hoc; the rest are the registered supporting rows. Holdout runs: **1** |
| skeptic, look-ahead and data | 13 post-hoc definitions (22 block-rows) | no new gated cell |
| skeptic, statistics | 147 post-hoc rows (79 on the HOLDOUT) | + 22 plain rebuilds and 33 re-statistics of existing cells (not new configurations) |
| skeptic, costs | 194 post-hoc rows | cost levels and descriptions of the frozen rows |
| **total this run** | **62 pre-registered + 380 post-hoc = 442** | about 580 rows printed if every re-score is counted; the stages overlap heavily |

- **Unfrozen cells read on the holdout after the single run (disclosed):** B2-B12 by the statistics skeptic and B6 / B7 (+ B7 by tier) by the costs skeptic. All are zero; none can pass anything.
- Catalogue-history family count: 0 before this run, 442 after.
- Bars: 2.61 for the 18 gated cells on DEV; 1.67 for the 3 frozen holdout cells; 3.2 for any other holdout row (151 printed when the statistics skeptic counted; about 3.5 against all 442). What clears it on the holdout with carry allowed: the left-over lift of repeats (5.0) and of yesterday's list (5.0), the finer matched rates (3.6-7.2), the tree learner against the logistic (3.5). What does not: A1 on trees (2.0), A3 (2.2), every direction cell (at most 1.0).

## 9. Deviations from PREREG and things not done

1. **Raw-pack rebuild by analyst C (PREREG section 8) was not done before the freeze.** Closed afterwards: the leak skeptic rebuilt everything after the reduce step on all rows and checked the reduce step on 3 sessions (the builder on 12 others); the costs skeptic rebuilt the trade form from all 421 raw packs.
2. **The verdict reading was fixed at the freeze** (FROZEN.md section 5), because PREREG is ambiguous when A5 passes and A1 does not. Skeptics upheld the cautious reading (section 1, item 4).
3. The freeze stage printed the header, first 2 rows and rows-per-date count of `research/bdi/moves/moves.csv` before the freeze, to write the stored-catalogue rule. No rate was computed.
4. The skeptic passes ran after the holdout run; they added no gated cell (the post-hoc holdout reads are in section 8).
5. "Without best day" on losing rows: analyst B dropped the most negative day; every table here drops the highest day, as FROZEN.md fixed.
6. PREREG counted 458 packs; 457 were read (the 2026-12-24 half-day lies after the last block).
7. The earlier KH-04 commits end with the session attribution lines, not the bare trailer the task text named.
8. Three build files (`build/sessions.csv`, `build_counts.json`, `check_build.json`) are plain data without the disclaimer line.
9. **Not done:** quotes at each stop time (two fixed instants only: 09:51:00 and 11:21:00); entries at 09:52-09:55 (2% of rows) not quote-sampled; DEV re-costed from 60 sampled sessions; a tuned tree baseline (one fixed setting only); a Live-trades cross-check (no Live lot is a "repeat mover" trade); thin minutes against halts not separated (36-39% of trades miss at least one 1-minute bar in the hold); the round-9 symbol list (13,210 names incl. delisted) was not found, so survivorship is sized from the packs only; ATR14 was not recomputed by the costs skeptic (the other two did).

## 10. Files

- Plan and freeze: `PREREG.md`, `DISPATCH.md`, `FROZEN.md`. Build: `BUILD.md`, `build/`.
- Reports: `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `HOLDOUT.md`, `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`. Proposals: `PROPOSALS.md`.
- Numbers behind every table above: `holdout/side_by_side.csv`, `holdout/holdout_scores.csv`, `holdout/verdict.json`, `frozen/dev_scores.csv`, `frozen/ranker_coefs.json`, `analyst_a/`, `analyst_b/`, `analyst_c/`, `skeptic_leak/rebuild_cells.csv`, `skeptic_leak/posthoc.csv`, `skeptic_stats/` (`carried_share.csv`, `baseline_rows.csv`, `residual_by_baseline_rank.csv`, `way_and_carry_rows.csv`, `dose_response.csv`, `cluster_twoway.csv`), `skeptic_costs/` (`04_spreads.csv`, `04_tradeform_at_quote_all_rows.csv`, `04_tradeform_at_quote_sampled.csv`, `05_trev_at_quote.csv`, `02_composition.csv`, `02_short_side.csv`).
- Code (enough to rebuild everything from the bar packs; re-run steps in `BUILD.md` section 1): `code/build_kh04.py`, `check_build.py`, `analyst_a_who.py`, `analyst_b_way.py`, `analyst_c_trade_capture.py`, `freeze_holdout.py`, `skeptic_leak_*.py`, `skeptic_stats_*.py`, `skeptic_costs_*.py`.
- Data tables are not in git. The scratch folder (about 3 GB: per-session pack summaries, the universe / control / catalogue tables, the quote cache) was deleted at close-out; everything rebuilds from the code above (packs about 6 minutes; the quote sample needs about 580 paced Alpaca GETs).

**Verdict: FAIL** — a name on the catalogue in the last 5 sessions makes today's list 1.64 times as often (6.52% vs 3.98%; 26,658 name-sessions, 141 holdout sessions, day t 11.6), but the flags add −0.19 points of recall to a 50-name 09:50 list (day t −0.74) and carry no direction (−0.0019 ATR, day t −0.57; −0.26 to −0.29R a trade at the quote).
