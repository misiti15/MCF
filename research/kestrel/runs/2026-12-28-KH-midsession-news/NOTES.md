Educational only — not financial advice

# KH-02 Mid-session single-stock news — NOTES (final write-up)

1. **What was asked:** when a company headline is stamped in the middle of the day (after 09:50 ET) and the stock has already moved, does the move keep going for the next hour more than an equal-size move in a stock with no headline at that same minute? And does a headline flag the day's big movers in advance?
2. **The answer: no.** A headline from this news feed adds nothing to an equal move, on the development sessions and on the locked holdout sessions alike. Traded, it loses about one round-trip cost, exactly like the no-news stocks.
3. **The key number:** extra carry over 60 minutes = −0.0003 ATR on development (1,842 events, 93 sessions, day t −0.08) and +0.0017 ATR on the holdout (1,032 events, 53 sessions, day t +0.36). As a trade: −0.079R and −0.085R after costs. (ATR = the stock's normal daily range; 1R = a quarter of it.)
4. **What it means for finding moves beforehand:** this feed cannot do it. Its stamps are a half-hourly sweep of older stories (at least 44% of press-release items are provably 30+ minutes old, 29% four hours old), most of the day's big moves start before 10:30 and most headlines are stamped at 14:00. A headline came before the bulk of a big move for 0.2-0.3 of the day's 50 movers, no better than chance.
5. **What next:** no setup is proposed. Three leads are worth their own small, pre-registered tests on NEW sessions (news as a "who is in play" tag, the news that arrives BEFORE 09:50, and old press releases on stocks that are moving now), plus one data tool: a first-seen news log, because the feed's own clock cannot be trusted.

**Verdict: FAIL** (for "this feed as stamped"; see section 1 for the INFRA caveat on the development block).

Run 2026-12-28 KH, lane H (Move Hunt), area KH-02. RESEARCH ONLY: nothing in the trading system was changed.

**Source of every number:** a **bar study** — development (DEV) on **2-year history bars** (2026-05-14..09-30, 93 scored sessions), HOLDOUT on **Live session bars** (2026-10-06..12-23, 53 scored sessions); headlines from the Alpaca news API (one vendor, fiscal.ai). These are NOT Live trades. Every costed number comes from one engine, **"KH-02 bar-return event study with costs"** (the builder's columns; not the MCF backtest engine; no other simulator was written). Costs: **LR8** (`mcf.costs`) = 3.1 bp round trip = 0.040R; **LR8-strict** = 2 × (1 cent + 1 bp) + 1.4 bp = 6.5 bp (DEV) / 6.6 bp (HOLDOUT) = 0.084R = 0.021 ATR; the trade form adds max($0.02, 4 bp) on stopped trades. 1R = 0.25 × ATR14 (about 78 bp of price at the median).

**Rule-change context:** no Live rule affects a bar study. Inside the window: the bar tier changes at 2026-10-06 (DEV vs HOLDOUT); the feed changed its make-up in the weeks of 05-11, 05-25 and 07-06; every stamp before 2026-10-18 21:00 ET was loaded into Alpaca in one block on 2026-11-13 (section 1). ARENA (from session 2026-12-02) covers 14 holdout sessions and has no effect here.

Where the reports disagree, the three skeptic passes win (`SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`). All three rebuilt the primary numbers with their own code and got identical figures.

Words used below: *event* = a stock's first headline of the day, stamped 09:50-15:00 ET, non-earnings day. *X* = the move the stock had already made over the roughly 37 minutes up to the decision, market-adjusted, in ATR units. *Control* = up to 5 no-news stocks with an equal move (0.8-1.25×, same sign) at the same minute, same liquidity and volatility third. *Excess* = the event's carry minus its controls' carry, in the direction of the move. *Day t* = day-clustered t, the t-statistic of the per-session mean (above about 2 is unusual; with many looks the bar is higher). *P0* = the one primary test: all headline types, |X| >= 0.10 ATR, 60 minutes.

---

## 1. Failures, corrections and caveats first

1. **The primary test fails in both blocks.** No part of the pre-registered pass bar is met: the excess is zero, it is negative without the best day, and the trade loses after costs.
2. **0 of 24 pre-registered cells passed on DEV** (bar day t >= 2.52; best +1.41, and that cell is +0.49 when events are pooled). So the holdout was scored once, on P0 only.
3. **The stamp is not when the market learned the news** (leak skeptic). Three facts:
   - Every item stamped before 2026-10-18 21:00 ET (98,960 of 133,634 items: all of DEV and 9 of 53 HOLDOUT sessions, 252 of 1,032 holdout events) sits in one Alpaca id block inserted on 2026-11-13. Those stamps were never seen live. 44 holdout sessions (780 events) are live-ingested.
   - Of 1,809 DEV events that link to a press-release wire, 44% are provably >= 30 minutes old at the stamp, 39% >= 2 hours, 29% >= 4 hours (a lower bound from release numbers). The 14:00 batch is a sweep of the day.
   - Nothing happens at the stamp: headline names trade 9-13% more than no-news names all morning (18% more in the first 20 minutes), 6% more at the stamp, 2% more from the stamp to the close.
4. **INFRA caveat, stated plainly.** By the letter of PREREG section 10 ("item availability after the batch cannot be bounded") the DEV block qualifies as INFRA, because its stamps were back-filled. The verdict is kept as FAIL because (a) the holdout, which decides, is 83% live-ingested and gives the same zero; (b) a live poll of the API found items 19-73 seconds after their stamp (9 items, pre-market batches only); (c) the 5-minute-delay rebuild is also zero on DEV. FAIL here means "entering after THIS feed's stamp adds nothing". It is NOT a test of "new information is absorbed slowly".
5. **A claim in the analyst and holdout reports is withdrawn:** "94% of the move was made before the stamp, so stamps are stale." No-news controls show the same 94% (it comes from the window: 35 of its ~37 minutes lie before the stamp). Stamps ARE stale, on the evidence in item 3 instead.
6. **Leads withdrawn by the statistics skeptic:** "analyst-note moves fade at 15 / 30 minutes" (day t −2.15 / −2.08 becomes −1.06 / −1.07 when events are pooled and clustered by session: an artefact of giving thin sessions full weight); LEGAL headlines (+0.044 ATR, 45 events); hard news / short / 11:00 batch (+0.153R, 92 events); earnings-type words (8.8% vs 3.8%). None is near the bar; 6 of 8 headline classes flip sign on the holdout.
7. **Corrections to earlier figures (old -> new):**
   - Trade form on plain LR8: −0.022R (day t −1.54) -> **−0.031R per trade** (day mean −0.034, w/o best day −0.041, w/o top 2 −0.046, day t −2.00); the old figure left out LR8's stop cost.
   - Minimum detectable effect in bp: 3.2 / 4.2 -> **3.4 bp**.
   - "73% of events in the 14:00 batch" is for all events; **59.5%** of the P0 set.
   - "Events and controls are equal": events are 27% lower-priced, have 7% more turnover and 5% more dollar volume. Stricter matching does not change the result (section 4).
   - "Re-pull is reproducible": true for December only (see item 3).
   - "The smallest fetch lag is 2.4 minutes": the stored log fetched once a day at about 16:35 ET and cannot bound mid-session availability.
   - News-family configuration count: 201 -> about 569 (section 7).
8. **"Loses after costs" is firm on LR8-strict and on the trade form (day t −3.0 to −4.6), soft on plain LR8** (raw carry −1.4 bp, t −0.90 on DEV; −2.2 bp, t −0.92 on HOLDOUT). The verdict does not hang on the cost level: before any cost the excess is zero.
9. **Controls are "no headline in this feed", not "no news".** Other vendors are gone from the API. Any hidden news in the controls pulls the excess toward zero and cannot be repaired with this data.
10. **Not done:** the by-eye read of 100 random events (PREREG checklist item 7); entry delays of 1 and 2 minutes (the 0-5 minute segment is −1.35 bp and the +5-minute rebuild is zero, so they cannot change the sign); a Live cross-check (no Live lot falls in DEV).

---

## 2. The primary test P0 (all headline types, move >= 0.10 ATR, 60 minutes, event minus matched controls)

| measure | DEV (2-year history bars) | HOLDOUT (Live session bars) |
|---|---|---|
| window / sessions | 2026-05-14..09-30 / 93 | 2026-10-06..12-23 / 53 |
| events (n) / symbols | 1,842 / 727 | 1,032 / 584 |
| events of that size with no control (dropped) | 6.4% | 7.3% |
| event carry / control carry, ATR (mean of day means) | +0.0048 / +0.0051 | +0.0009 / −0.0009 |
| **excess, ATR (mean of day means)** | **−0.0003** (+0.44 bp) | **+0.0017** (+0.58 bp) |
| **day-clustered t** (bar 2.52 DEV; 1.50 HOLDOUT) | **−0.08** | **+0.36** |
| avg per event | +0.0003 | −0.0011 |
| avg w/o best day | −0.0011 | −0.0030 |
| avg w/o top 2 days | −0.0023 | −0.0044 |
| best-day share | 425% (meaningless: the total is near zero) | n/a (total is negative) |
| sessions with a positive excess | 54% | 51% |
| 90% interval, ATR | −0.0068 .. +0.0061 | −0.0063 .. +0.0098 |

- Both blocks together (146 sessions; a summary of the frozen test, not a new one): +0.0004 ATR, 90% interval −0.0046 .. +0.0054. An extra carry above about 0.006 ATR (2 bp, 0.02R) is ruled out. DEV vs HOLDOUT: difference +0.0021, Welch t +0.34 — the two blocks agree, and agree on zero.
- PREREG section 10 on the holdout: condition 1 (excess > 0 with t >= 1.50) NO; 2 (positive w/o best day and w/o top 2 days) NO; 3 (carry and trade positive after LR8-strict) NO; 4 (same sign as DEV, enough events) sign differs but both are zero within error, size part yes; 5 (5-minute delay still > 0) yes. PASS needs all five; PROMISING needs 1, 2 and 4.

### Before and after costs (the event's own carry, not the excess)

| measure | DEV | HOLDOUT |
|---|---|---|
| raw 60-minute carry before costs, bp (day mean / day t) | +1.6 / +1.01 | +0.9 / +0.38 |
| ... avg per event / w/o best day / w/o top 2 days | +2.1 / +1.1 / +0.6 (best-day share 48%) | −0.1 / −1.0 / −1.7 (share n/a) |
| after LR8 (3.1 bp = 0.040R), bp (day mean / day t) | −1.5 / −0.90 | −2.2 / −0.92 |
| **after LR8-strict (6.5 / 6.6 bp = 0.084R), bp (day mean / day t)** | **−4.9 / −3.04** | **−5.7 / −2.37** |
| ... avg per event / w/o best day / w/o top 2 days | −4.5 / −5.4 / −5.9 (share n/a) | −6.8 / −7.6 / −8.3 (share n/a) |

### R if traded — trade form T1 (enter at the decision price with the move, stop 1R, out after 60 minutes; LR8-strict plus stop-fill cost; n and sessions as above)

| measure | DEV | HOLDOUT |
|---|---|---|
| before costs, R (day mean / day t) | +0.014 / +0.82 (avg +0.017, w/o best +0.007, w/o top 2 +0.003, best-day share 60%) | +0.006 / +0.26 |
| **after costs, R (day mean / day t)** | **−0.079 / −4.60** | **−0.085 / −3.51** |
| ... avg per trade / w/o best day / w/o top 2 days / best-day share | −0.076 / −0.086 / −0.090 / n/a | −0.095 / −0.104 / −0.112 / n/a |
| matched no-news controls after costs, R (day mean / day t) | −0.080 / −6.18 | −0.089 / −4.46 |
| events minus controls after costs, R (day mean / day t) | +0.001 / +0.08 | +0.004 / +0.21 |
| stopped, events / controls | 13.2% / 12.9% | 13.4% / 12.3% |
| on plain LR8 (corrected), per trade | −0.031 (w/o best −0.041, w/o top 2 −0.046, day t −2.00) | not computed |

- The cost is 3 to 5 times the whole before-cost carry. Break-even would need a round trip under about 2 bp on DEV; on the holdout the before-cost carry per event is already negative.
- Every DEV month is negative after costs (May −0.162R, June −0.028R, July −0.086R, August −0.095R, September −0.051R). 70% of DEV sessions are red. Best day 2026-09-16.
- Costs are not higher on headline names than on equal-move names (decision-bar range 10.75 vs 10.49 bp, day t +0.49). Both are about 2.4 bp wider than the same stock on a normal day, because both just moved.

---

## 3. The rest of the pre-registered grid (excess in ATR, 60 minutes unless said)

24 gated cells on DEV = 2 sizes × 4 horizons × 3 headline sets: 12 positive, 12 negative, 0 pass. After LR8-strict the trade form is negative in all 24.

| row | DEV: n / sessions / excess / avg / w/o best / w/o top 2 / best-day share / day t | HOLDOUT: n / sessions / excess / avg / w/o best / w/o top 2 / best-day share / day t |
|---|---|---|
| 5 minutes | 1,842 / 93 / −0.0006 / −0.0004 / −0.0008 / −0.0011 / n/a / −0.40 | 1,032 / 53 / −0.0007 / −0.0023 / −0.0028 / −0.0032 / n/a / −0.43 |
| 15 minutes (DEV only) | 1,842 / 93 / −0.0037 / −0.0029 / −0.0037 / −0.0042 / n/a / −1.60 | not frozen, not scored |
| to the close (DEV only) | 1,842 / 93 / −0.0066 / −0.0077 / −0.0094 / −0.0112 / n/a / −0.86 | not frozen, not scored |
| move >= 0.20 ATR (DEV only) | 498 / 90 / +0.0077 / +0.0109 / +0.0068 / +0.0050 / 39% / +0.68 | not frozen, not scored |
| hard news (guidance, M&A, FDA, offering, legal, contract; DEV only) | 618 / 91 / +0.0039 / +0.0058 / +0.0043 / +0.0028 / 27% / +0.53 | not frozen, not scored |
| analyst notes | 456 / 89 / −0.0078 / −0.0081 / −0.0098 / −0.0116 / n/a / −0.73 | 373 / 53 / +0.0047 / +0.0095 / +0.0063 / +0.0031 / 35% / +0.58 |
| up-move events (long) | 882 / 93 / −0.0046 / −0.0034 / −0.0054 / −0.0069 / n/a / −0.75 | 516 / 52 / −0.0051 / −0.0048 / −0.0072 / −0.0096 / n/a / −0.51 |
| down-move events, easy-to-borrow names (short) | 956 / 93 / +0.0035 / +0.0034 / +0.0020 / +0.0006 / 41% / +0.57 | 510 / 53 / +0.0041 / +0.0033 / +0.0012 / −0.0003 / 63% / +0.67 |
| headline but no move (\|X\| < 0.10) | 2,997 / 93 / −0.0006 / +0.0002 / −0.0006 / −0.0013 / 337% / −0.19 | 1,951 / 53 / +0.0036 / +0.0024 / +0.0013 / +0.0005 / 47% / +1.04 |
| volume-matched controls | 1,479 / 93 / −0.0011 / −0.0033 / −0.0047 / −0.0057 / n/a / −0.24 | 804 / 53 / −0.0008 / −0.0035 / −0.0065 / −0.0082 / n/a / −0.12 |
| decision 5 minutes later | 1,939 / 93 / +0.0005 / +0.0007 / −0.0010 / −0.0021 / 244% / +0.11 | 1,104 / 53 / +0.0079 / +0.0058 / +0.0044 / +0.0033 / 26% / +1.76 |
| "fresh" move (half or more in the last 10 minutes) | 473 / 93 / −0.0027 / −0.0032 / −0.0061 / −0.0076 / n/a / −0.29 | 276 / 50 / −0.0048 / −0.0028 / −0.0070 / −0.0109 / n/a / −0.33 |
| earnings days (shown only) | 7 / 6 / +0.1396 / +0.1359 / +0.0664 / −0.0247 / 58% / +0.96 | 13 / 8 / −0.0434 / −0.2023 / −0.2639 / −0.3149 / n/a / −0.41 |

- **By headline type:** nothing repeats. Earnings-word, M&A, offering, analyst, contract and "other" headlines all flip sign between DEV and HOLDOUT. Hard news is not better than analyst notes in any way that survives.
- **By side:** the short side is +0.004 ATR in both blocks (t about +0.6 each), about 1 bp against a 6.6 bp cost; as a trade −0.045R (DEV, day t −1.55) and −0.064R (HOLDOUT). Longs −0.134R / −0.154R. The no-news controls show the same tilt: a period effect, not a headline effect.
- **5-minute delay on the holdout (t +1.76)** is 1 of 18 ungated rows; DEV was +0.0005; it comes from the controls falling, not from the events carrying (event carry −0.1 bp before costs, −6.8 bp after). Not a lead.
- **By batch hour (DEV):** 14:00 batch +0.0015 (n 1,096, t +0.26); 11:00 batch −0.0031 (n 449, t −0.28); all others +0.0068 (n 298, t +0.53) with the worst trade result (−0.133R).

---

## 4. Tests of the "no lift" result (all DEV unless said; none could break it)

- **Arithmetic:** three independent rebuilds (events, moves, control sets, outcomes) match the builder to 16 decimals: 5,432 of 5,432 DEV events and 1,842 of 1,842 control sets; 38,291 event and control rows recomputed from the 1-minute grids.
- **Look-ahead:** changing every bar after the decision changes no feature and no match. Three small leaks, each removed, leave the excess at zero: controls entering 1-4 minutes late (n 1,759, −0.0009, w/o best −0.0012, w/o top 2 −0.0023, t −0.22); the earnings filter (n 1,849, +0.0003, w/o best −0.0005, w/o top 2 −0.0017, t +0.07); controls defined by "no item up to the decision" (n 1,849, −0.0001, t −0.03). Not fixable: the December-2026 name list.
- **Controls:** seven control definitions, from looser to much stricter (size, dollar volume, volatility, turnover, timing of the move, price), give −0.0056 to +0.0096 with no order; two regressions on 162,490 no-news rows give +0.0017 (t +0.36) and +0.0011 (t +0.24). Controls with no item in the prior 3 days: n 1,597, −0.0003, w/o best −0.0015, w/o top 2 −0.0024, t −0.07.
- **Chance:** with the news label shuffled among equal movers (40 full re-matches) the real result sits at the 44th percentile; the fast version (1,000 shuffles) gives p 0.37. A random no-news name does as well as a headline name.
- **Clustering and tails:** standard error is 0.0040 whether clustered by session, by symbol, both, or not at all; winsorised −0.0005 (t −0.12); rank statistic t +0.12.
- **Concentration:** without the best symbol −0.0011; without the top 5 −0.0026 (t −0.66); leaving any month out, |t| <= 0.62. May alone (10 sessions, unsettled feed) is −0.0231 (t −1.68); DEV from June is +0.0024 (n 1,626, 83 sessions, w/o top 2 −0.0001, t +0.62).
- **Costs, halts, splits, tier:** break-even needs under 2 bp; cheapest names carry less, not more (LR8-strict <= 4 bp: −12.0 bp after costs, n 251); 13 halt-like gaps in 146 sessions, none within 40 minutes of a headline; without gappy rows −0.0007 (n 1,797, t −0.17); 2 events more than 20% from the prior close, both real; no bar-tier difference.
- **Foreign-listed names** (328 events, crude name match) lose more (trade form −0.177R). Without them: excess +0.0003 (t +0.07), trade form −0.054R (day t −3.23). Still nothing.
- **Fresher news does not help:** events with half or more of the move AFTER the stamp: −0.036 (n 79, 46 sessions, w/o best −0.029, w/o top 2 −0.034, t −1.54); a post-stamp reaction >= 0.05 ATR: 0.000 (n 265, t 0.00).

---

## 5. Move Hunt capture (catalogue = each session's 25 biggest up-moves + 25 biggest down-moves over 90 minutes, decided from 09:50)

**How many of the day's 50 big movers did a headline flag in advance** (headline event before the move's extreme, with at least half the move still to come)?

| measure | DEV (93 sessions) | HOLDOUT (53 sessions) |
|---|---|---|
| flagged per session | **0.34 of 50 (0.69%)**; 32 in total; 67 sessions flag none | **0.23 of 50 (0.45%)**; 41 sessions flag none |
| base rate: the same flag over all ranked names (analyst A) | 0.89%; lift 0.78; day t −1.65 | 0.94%; lift 0.48; day t −4.13 |
| base rate: no-news names at the same windows (analyst B, DEV only) | 0.31 per session; lift 1.10; day t +0.50 | not scored |
| direction also right (move >= 0.10 ATR on the mover's side) | 0.13 of 50; lift 1.66 (A, t +1.41) or 0.90 (B, t −0.39) | 0.06 of 50; lift 0.74; t −0.62 |
| any mid-session first headline that day | 2.4 of 50 (4.8% vs 4.5% for any name) | 2.5 of 50 (5.0% vs 4.9%) |

- Either base gives the same reading: a mid-session headline is in front of well under 1 in 100 of the day's big moves, at or below chance. The two base rates differ in definition and the skeptics did not rule between them.
- **Why:** 31 of the 50 daily moves start before 10:30 and 73% before 11:00; 60% of headline events sit at the 14:00 batch; 76% of headline-plus-mover pairs have the headline AFTER the move's extreme. 14 of the 50 daily movers are outside the study's 1,021 names and can never be flagged.
- **Precision** (does an event become a catalogue-size move in the next 90 minutes?): 16 of 5,154 DEV events (0.31-0.38% vs a 0.17-0.20% base, day t about +1.2); 9 of 3,204 HOLDOUT events. For moved events the matched no-news controls score the same on the holdout (0.53% vs 0.49%). Too few hits to read; the earlier move, not the headline, carries what lift there is.
- **R if traded on those sets (T1, after LR8-strict):** headline-only −0.071R DEV (n 3,270, 93 sessions, avg −0.062, w/o best −0.065, w/o top 2 −0.067, best-day share n/a, day t −5.02) and −0.079R HOLDOUT (n 2,139, 53 sessions, avg −0.078, w/o best −0.084, w/o top 2 −0.088, t −6.55); moved events −0.089R DEV (n 1,884, avg −0.083, w/o best −0.090, w/o top 2 −0.094, t −5.15) and −0.090R HOLDOUT (n 1,065, avg −0.098, w/o best −0.109, w/o top 2 −0.117, t −3.32). Before costs: 0.00 to +0.01R.

---

## 6. What is salvageable (leads only; all DEV, all post-hoc, none scored on the holdout and none may be)

| lead | n | sessions | size | avg | w/o best day | w/o top 2 days | best-day share | day t | honest weight |
|---|---|---|---|---|---|---|---|---|---|
| **"Who", not "which way":** a headline name is about 1.3× as likely as an equal-move no-news name to be among the 50 biggest movers of the NEXT 90 minutes (4.69% vs 3.57%) | 4,610 | 93 | +1.23 points | +1.11 | +1.01 | +0.92 | 10% | 2.86 | Beats all 400 label shuffles on size (p <= 0.0025), but falls to +0.88 points, t 1.63 (n 3,373) when turnover and liquidity are matched tightly. No direction. Below the 3.4-3.5 bar. About 1 extra mover per 90 headline names |
| **Old press release + a stock moving now:** wire-linked events provably >= 30 minutes old carry on more than their controls | 258 | 82 | +0.0338 ATR | +0.0298 | +0.0263 | +0.0242 | 15% | 2.91 | 1 of 18 cells the skeptic added. As a trade +0.105R before costs, **+0.008R after** (avg +0.010, w/o best −0.024, w/o top 2 −0.033, best-day share 347%, day t +0.17). First half of DEV +0.044, second half +0.024 |
| **News before the first decision time marks the day's movers:** 30.9% of daily movers had an item before the first event window vs 24.9% of other names; top-25 rate 4.2% with such an item vs 3.2% without | all names | 93 | lift 1.33 | — | — | — | — | 5.7 | Descriptive only; timing against the move not checked; "who" only. Outside this pre-registration |
| Bigger moves carry a little more (slope of excess on move size +0.117 per ATR) | 1,842 | 93 | — | — | — | — | — | 1.92 | Weak hint; hard news with a move >= 0.20 ATR has 171 events and an interval of −0.024..+0.039 ATR: cannot be read. Needs about 4× the events |

Nothing here is a setup or evidence for one. Each needs its own pre-registration and NEW sessions (from 2026-12-28); the spent holdout must not be re-cut.

---

## 7. Configurations tried (every agent, summed)

| who | count | note |
|---|---|---|
| pre-registered in PREREG | 44 | 24 gated cells + 17 descriptive + 1 trade form + 2 capture counts |
| analyst A | 54 | the 44 + 10 exploratory |
| analyst B | 100 | 18 pre-registered rows re-run + 82 exploratory |
| analyst C | 157 | 12 pre-registered rows re-run + 145 exploratory |
| holdout | 1 test | P0 only; the ungated rows are the same 44, not new |
| skeptic, timestamps | 18 | all DEV, post-hoc |
| skeptic, statistics | 61 | all DEV, post-hoc |
| skeptic, costs / data | 31 | all DEV, post-hoc |
| **total this run** | **422** | analysts 311 + holdout 1 + skeptics 110; the analysts overlap heavily (P0 was computed four times), so this overstates independent looks |

- Holdout tests: **1**. New holdout cuts by skeptics: 0.
- News-family count: 147 before this run + 422 = **about 569** (the analysts' "201" and one skeptic's "about 520" are superseded).
- Bar for anything picked out of the exploratory rows: day t >= sqrt(2 ln 422) = about **3.5** (3.4 at the analysts' 311). The pre-registered bars (2.52 for the 24 cells, 1.50 for the single holdout test) stay valid for those tests. Nothing positive reaches any of them.

## 8. Minimum detectable effect (the smallest effect this study could see; 80% power, one-sided 5%)

| block | sessions | sd of the per-session mean excess | smallest visible excess |
|---|---|---|---|
| DEV | 93 | 0.0373 ATR (placebo 0.0401) | **0.0096 ATR = 3.4 bp = 0.039R** |
| HOLDOUT | 53 | 0.0351 ATR | 0.012 ATR = about 3.8 bp = 0.048R |
| both | 146 | — | 0.0075 ATR |

- One LR8-strict round trip is 0.021 ATR and one plain LR8 round trip 0.010 ATR, so a cost-sized carry would have shown: **not underpowered** for P0. Control-vs-control placebo: +0.0008 ATR, day t +0.20.
- What the study cannot see: an effect of 1-2 bp; hard news with a big move (171 DEV events; smallest visible effect 0.047 ATR); headlines that arrive before the move (79 events); the catalogue-size label (base rate 0.18%).

## 9. Deviations from PREREG (every one)

1. The freeze and the holdout script were NOT committed and pushed before the holdout run (roles were told not to commit). File hashes were recorded instead (`FROZEN.md`, `HOLDOUT.md`); the frozen P0 recomputes exactly.
2. The skeptic passes ran AFTER the holdout, not before the freeze (PREREG stage 4). They added no holdout cut.
3. The timestamp-honesty check that PREREG put first used the wrong evidence (section 1, item 5); the right evidence came from the skeptic afterwards.
4. PREREG checklist item 7 (100 random events read by eye) was not done. Headline classes are literal substring matches (one seen: "CNH Industrial" classed FDA because of "trial"); classes were not edited.
5. INFRA clause by the letter on the DEV block (section 1, item 4); verdict kept as FAIL with the caveat.
6. Condition 4 ("same sign") was read on the per-session mean, fixed in `FROZEN.md` before the holdout; it decides nothing.
7. Analyst B's capture flag uses the entry minute, not the decision minute (stricter on 418 events).
8. DEV scored sessions start 2026-05-14 (05-13 failed the news-coverage test); HOLDOUT ends 12-23 (12-24 is a half-day).
9. Build choices listed in `BUILD.md` section 7 (19 items), the main ones: the stored mover list covers 22 sessions, not 38 (overlap 67%, bar 60%); 779 extra names pulled for the capture base rate only; controls may enter 1-4 minutes late (6.5% of rows); the 5-minute delay is a full second build; the earnings calendar ends 2026-12-22.
10. Entry delays of 1 and 2 minutes were not computed.

## 10. Data caveats

- **One feed, one vendor, batch stamps.** 99.2% of items are stamped in minutes :00-:05 or :30-:35; most event URLs are aggregator re-posts (marketscreener 529, prnewswire 289, moomoo 181 of the P0 set); 15.8% of event URLs are tagged to more than one stock as separate items; 8.9% had appeared on another item more than 10 minutes earlier.
- **Back-fill:** stamps before 2026-10-18 21:00 ET were never seen live (section 1). In the live era, id order matches stamp order on 99.97% (5 items arrived 57 minutes to 18.5 hours late).
- **Feed regimes:** items per session fell from about 1,200-1,660 to about 520 in the week of 05-11; marketscreener went from 2.5% to 25% (week of 05-25) and to 34-39% (week of 07-06). Stable June to December; coverage thins slowly (176 mid-session items per session in June, 138 in December).
- **Coverage:** the 1,021-name list covers about 1,006 of about 2,250 liquid names per session (45% by count, 71-75% by dollar volume). No ETFs.
- **Survivorship:** the name list and the easy-to-borrow flag are December-2026 snapshots; the 2-year history bar tier holds almost no dead names. The bias cannot be sized here. No borrow cost is charged on shorts (956 of 960 DEV shorts are easy-to-borrow).
- **Bars:** half-days (11-27, 12-24) and short packs (12-02, 12-15) excluded; high-priced liquid names often have no bar in a minute (GRMN 59-84% of minutes), so a bar gap alone is not a halt. Locked block 2024-11-01..2025-02-28 never read (earliest daily bar 2026-02-23). No entry before 09:50 (earliest decision 10:02).
- **The stored news log** fetched once a day at about 16:35 ET; the 971 December items it lacks are stamped after the fetch or on days with no fetch (logger coverage, not back-dating).
- Wire pages could not be fetched, so staleness is a lower bound from release numbers. The live-lag poll has 9 items, pre-market only.

## 11. Files

- Plan and freeze: `PREREG.md`, `DISPATCH.md`, `FROZEN.md`. Build: `BUILD.md`, `build/`.
- Reports: `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `HOLDOUT.md`, `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`. Proposals: `PROPOSALS.md`.
- Numbers: `analyst_a/`, `analyst_b/`, `analyst_c/`, `holdout/`, `skeptic_stats/`, `skeptic_costs/`.
- Code (enough to rebuild everything from the bar packs and the news API; re-run steps in `BUILD.md` section 1): `code/build_news.py`, `build_events.py`, `check_build.py`, `analyst_a.py`, `analyst_b.py`, `analyst_c.py`, `holdout.py`, `skeptic_leak.py`, `skeptic_leak_poll.py`, `skeptic_stats.py`, `skeptic_costs_*.py`.
- Data tables are not in git. At close-out the large scratch files (1-minute grids, the per-window pool, daily and raw news files; about 2 GB) were deleted; the small event / control / catalogue / news tables (about 0.2 GB) stay on scratch until it is wiped. Everything rebuilds from the code above.

**Verdict: FAIL** — a mid-session headline from this feed adds nothing to an equal-size move (holdout excess +0.0017 ATR, day t +0.36; −0.085R after costs) and flags 0.2-0.3 of the day's 50 big movers in advance.
