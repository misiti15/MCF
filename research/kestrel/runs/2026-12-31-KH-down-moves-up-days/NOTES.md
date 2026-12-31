Educational only — not financial advice

# KH-06 Big DOWN moves on SPY-up days — NOTES (final write-up)

1. **What was asked:** at 09:50 and 10:30 ET, what did we know about the stocks that became the day's 25 biggest down-movers (news, earnings, sector, weakness against SPY and the sector), how precisely does that pick them, does it work on mornings when SPY is up, and what does shorting the picked names make after costs?
2. **The answer: all three parts fail.** We can say WHO will move big (about 6 of the 25 down-movers in a 50-name list), but nothing known at 09:50 or 10:30 says they will move DOWN: the same 50 names hold just as many of the day's up-movers. Facts about "which side the stock is on" (weaker than SPY, weaker than its sector, gap down, under VWAP, bad earnings reaction) add nothing.
3. **The key numbers (locked holdout, 141 sessions, bar study):** side-aware facts change the down-list hit rate by −0.79 points (25.2% vs 26.0%; floor was +2.0). A name with a bad earnings reaction lands on the down list 18% of the time and on the UP list 20%. Shorting the shortable listed names at 09:51 makes +0.01R before costs, −0.109R after strict costs and −0.25R at the real quote, no better than a random short.
4. **What it means for finding moves beforehand:** the 09:50 list is a "who is in play" list, not a short list. And only about 1.6-1.8 of the day's 25 down-movers are flagged, shortable AND in a name whose spread passes our own live gate at 09:51. The hits are the wide-spread names.
5. **On "SPY-up days" specifically:** there is no early handle. "SPY up in the first 20 minutes" says nothing about the day ending up (23.4% end up against 22.7% of all days). The up-day numbers we do have are look-backs on 32 sessions, and the one pattern they showed (less fall left on up days) is true by construction. Next: no setup; three measurement follow-ups (registry rows KH-29..KH-31) and three data-tool fixes.

**Verdict by the pre-registered bars only: WHO = FAIL. WHICH WAY = FAIL. CAPTURE = FAIL. Overall: FAIL.** Not INFRA: every floor passed. The three skeptics uphold all three verdicts and withdraw three "what did hold" side notes of `HOLDOUT.md` (section 1). Nothing goes to the backlog.

Run 2026-12-31-02 KH, lane H (Move Hunt), area KH-06. RESEARCH ONLY: nothing in the trading system was changed.

**Source of every number:** a **bar study**. DEV = **2-year history bars**, 2025-04-07..2026-05-21, 280 sessions (rankers fitted on the first 100, 5 purged, scored on the last 175 = "DEV-score", 2025-09-09..2026-05-21). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions, 164,756 name-sessions: 88 sessions on **2-year history bars** (to 2026-10-05) + 53 on **Live session bars** (from 2026-10-06). These are NOT Live trades and NOT a 2-year backtest. Every R comes from one engine, **"KH-04 bar-return event study with costs"** (short at the 09:51 open, or 10:31; 1R = 0.25 × ATR14; 1R stop on 1-minute highs; out after 90 minutes; not the MCF backtest engine; no new simulator was written). Costs: **LR8** (`mcf.costs`, checked to 0.0009R), **LR8-strict**, **"at the quote"** (registered: an 11:21 spread table; measured by the costs skeptic: an **Alpaca SIP quotes sample** at 09:51:00 and 11:21:00, 5,373 name-sessions, 141 HOLDOUT + 40 DEV sessions) and MCF **shadow fills B**. Earnings and headline facts: Alpaca news feed and `research/earnings_cal_1222`, HOLDOUT only (the calendar starts 2026-05-13). The locked block 2024-11-01..2025-02-28 was not read (asserted in every script).

**Rule-change context.** No Live rule affects a bar study. Inside the window: the bar tier changes at 2026-10-06 (gated rows shown by tier); the news feed is live-ingested only from 2026-10-19 (earlier stamps are back-filled; shown apart); half-days and short packs are excluded (2025-07-03, 11-28, 12-24; 2026-11-27, 12-02, 12-15). Two **Live** figures are quoted for comparison only: Live arena shorts on the 15 up days among the 54 Live sessions of `research/bdi/upshort_1222` (from 2026-10-06), −0.471R (section 5), and the Live median spread at the signal, 9.3 bp. That Live window contains these rule changes (`research/ledger.jsonl` effective dates): per-setup daily stop latched (10-23), −2R per-setup stop in Primary (10-29), 0.15R cost filter in Testing 1/2 (10-30), **LR8 cost model from 11-12** (the −0.471R is on the one LR8 basis, DQ-P3 11-19), testing-account sizing TSZ1 (11-17), rotation / exit rules (11-16..11-27), and **ARENA from session 12-02** (one rulebook, −2R stop everywhere, SHOCK-V, cost filter 0.15R everywhere). So that Live figure mixes rule regimes; it is a sanity line, not a result of this run.

Where the reports disagree, the three skeptic passes win (`SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`). The leak skeptic rebuilt 5 sessions from raw packs with its own code (0 of 75 list names differ; largest difference 3e-14) and re-derived A1, A6 and C1 to the last digit.

Words used below: *down list (D25)* = a session's 25 biggest down-moves among eligible names (price $5+, ATR 1%+, $75M+ a day), best 90-minute move from a 5-minute decision grid starting at 09:50 (or 10:30) and ending 15:30, in ATR14 units; *up list (U25)* the same for up-moves. *Side-free ranker (RSF950)* = a logistic score on the nine 09:50 facts of KH-04 (opening range, opening volume, gap size and the like, no direction), refitted on the down list. *Side-aware ranker (RDN950)* = the same plus 12 facts that carry a side (gap sign, 20-minute move sign, strength against SPY and against the sector fund, sector move, tide, prior-day return and drop, 5-day run-up, VWAP side, distance from the low, restriction flag). *recall@50* = the share of the 25 down-movers found in a ranker's top 50 names. *Up-state (S950)* = SPY up more than 0.10% from the 09:30 open to the 09:49 close (known at the decision). *Ex-post up day* = SPY up more than 0.30% from 09:50 to the close (known only at 16:00: description, never a tradable condition). *Day t / carry t* = t of the per-session values / the same with a Newey-West variance, 5 sessions. "w/o best" drops the highest session; on a losing row the best-day share is not defined ("n/a").

---

## 1. Failures, corrections and caveats first

1. **WHO fails on both blocks (A1).** Side-aware minus side-free: −1.37 points on DEV-score (175 sessions, t −2.74 / −2.45) and **−0.79 on the holdout** (164,756 name-sessions, 141 sessions, w/o best −0.89, w/o top 2 −0.98, t −1.52 / −1.40; −0.59 on 2-year history bars, −1.13 on Live session bars). Pooled 316 sessions: −1.11 (t −3.08 / −2.76, bootstrap 95% −1.90..−0.35); the +2.0 floor is excluded at t −5.3. The statistics skeptic's wording wins: **"no lift in any form", not "side facts hurt"** (a both-ends form is +0.98 on DEV and −0.74 on the holdout; 12 noise features move recall by ±0.2).
2. **It fails the same way at 10:30, on up-state mornings, against the frozen KH-04 score and on common stocks** (A2 −0.94, A3 −1.62, A4 −0.96, A5 −0.80; table in section 2). The negative control makes the side condition (W7) empty: the same rankers on the UP list are −1.42 (t −3.00 / −2.89).
3. **WHICH WAY fails (B1).** Names that reported since the prior close and trade under it at 09:49 ("bad-earnings mark"): on the down list 17.8% and on the up list 20.5% of the time; difference **−4.67 points** (836 marks, 66 sessions, t −1.80 / −2.19; needed 5 points at t 2.54, either sign). `HOLDOUT.md`'s "lean toward a bounce" is **withdrawn**: pooled over all marks it is −1.67 (t −1.17), on live-ingested sessions −2.62 (26 sessions, t −0.64), and with a decision-time-clean mark −3.77 (921 marks, 76 sessions, t −1.64 / −2.18). The mark roughly doubles the chance of a big move and says nothing about its side.
4. **CAPTURE fails (C1), by more than the report said.** −0.109R after LR8-strict on the holdout (5,585 trades, 141 sessions, t −2.83 / −2.94; DEV −0.182). Before costs +0.013R. At the **measured** 09:51 quote **−0.252R** (2,248 sampled trades, 141 sessions, w/o best −0.264, w/o top 2 −0.274, t −5.79 / −5.85); shadow fills B −0.376R. Against a matched random short −0.032R (t −1.14; pooled −0.045R, t −2.19); against other shortable names at the quote −0.113R (t −2.58), because the list pays 0.038R more spread.
5. **The capture funnel in `HOLDOUT.md` (K2) is refuted for trading use.** 25 down-movers → 6.31 on the list → 5.00 shortable → 4.43 with 1R of fall left becomes, with MCF's own live spread gate at 09:51: **1.8 pass the gate, 1.6 with room** (36.3% of 281 sampled hits pass). 51.3% of all C1 events and 63.7% of the hits fail the gate.
6. **Precision is lower where we can trade (K3).** 12.6% of listed names make the down list (base 2.15%); among shortable names that pass the gate it is **9.3%, and 9.3% on the up list**; among gate-failing names 15.5% (paired −4.5 points, t −3.07 / −2.81; DEV sample −8.9, t −2.91). Break-even at the quote needs 24% hits.
7. **Withdrawn: the % label lift (A6, +2.87 points, t 5.08) is not side information.** The same down-fitted rankers lift the UP % list by +1.82 (t 2.99 / 2.60; DEV +2.10). It comes from the restriction flag and prior-day facts and sits mostly in leveraged single-stock and volatility products the class file does not know (median absolute beta 4.0). On common stocks: +1.60 (leak skeptic, t 2.35 / 2.66) or +0.86 (statistics skeptic's stricter count, t 0.89; DEV +0.07). By month +6.1, +5.8, +5.0 (June-August), +1.9, −0.9, +1.3, 0.0 (September-December).
8. **Withdrawn: "the one robust up-day finding" (timing).** On ex-post up days 37.8% of down-movers still have 1 ATR to fall at 09:51 against 58.4% on down days (−20.6 points, t −3.30 / −4.12). That is selection on the outcome: an ex-post up day is defined over the same window as the falls, and the 25th-biggest down move is simply smaller on such days (0.87 ATR against 1.07). Split by what is known at 09:50 the difference is **+4.1 (t 0.71) on the holdout and −7.0 (t −1.36) on DEV**. It is a description of days already known to be up and no input for any timing idea.
9. **The run has no decision-time handle on "SPY-up day".** Of 47 holdout up-state mornings, 11 ended as ex-post up days (23.4%; base 22.7%). DEV 19 of 52 (36.5%; base 30.9%). So A3, the up-state anatomy rows and the up-state C1 row measure "SPY rose in the first 20 minutes", not the owner's case. The owner's case is described only by the ex-post rows: 32 holdout sessions, 15 on Live session bars, description without inference. (Whether any 09:50 reading forecasts the close is KQ-14's question and is not answered here.)
10. **Own earnings: a real event mark, but side-blind and redundant at 50 names.** 11.1% of down-movers reported since the prior close against 3.3% of matched controls (+7.80, t 8.71 / 5.14; shifted-calendar placebo −0.24). The up list carries it equally (+7.48). Added to the fitted side-free ranker it changes recall@50 by 0.00 points (66 sessions, 95% ±1.4): 63% of earnings names are already in the top 50.
11. **The earnings calendar is not decision-time clean** (leak skeptic). `research/earnings_cal_1222/build_calendar.py` picks one event day per 45-day cluster by the largest FULL-DAY volume (known at 16:00). Effect here is small: precision 22.8% becomes **20.0%** (any results headline, n 1,932, 137 sessions) or **22.4%** (first in 45 days, n 1,632); the 297 rows the calendar dropped make the down list 3.7% of the time. The calendar must not be used as a feature as it is.
12. **Gap down loses its "marked" tag.** +2.98 points against controls, but the matcher's own control-against-control placebo is +1.39: +1.6 net, under the run's 2-point rule. Marked at 09:50 after the skeptics: own earnings, a live-ingested headline, gap up.
13. **Engine caveats.** The 09:51 open print is the mid on average, not a fill: a market short gets 13.3 bp (0.16R) less. The real 09:51 spread on listed names is 26.9 bp mean / 19.1 bp median (0.33R of the stop), twice the 11:21 spread; the registered quote line assumed a 13.6 bp round trip against 20.5 bp measured (its level, −0.240R, was nearly right because it also over-charged stopped trades). On the 15 Live-tier up days the engine at LR8 (−0.315R, every shortable name) is 0.12-0.16R kinder than MCF's Live shorts on the 15 up days of `upshort_1222` (−0.471R; nearly the same window, different populations).
14. **Data defects found (none moves a verdict).** (a) After an excluded pack the "prior close" is two sessions old on 3 holdout sessions (3,604 rows, 2.2%; 2026-11-30, 12-03, 12-16) and `prev_is_lag1` does not show it. (b) 21 names open 10%+ away from the 2-year tier's last close at the 2026-10-06 seam; 4 are held out, 1 other is eligible (13 rows), none on a list. (c) Borrow and fund class are one 2026-12-26 snapshot (24 of 1,159 flags flipped in 5 days); the restriction flag is a price-rule proxy not checked against an exchange list. (d) `lev_inv` is false for names without a class row (11% of rows, 30% of the 2-year tier's % list). (e) "The 2-year tier is survivor-biased" (BUILD) is weakened: 2,496 of 8,224 pack names vanish over time and are not over-represented among down-movers; but names delisted before the packs were made are missing.
15. **The holdout is "unread for this target", not virgin:** the same window was the holdout of KH-04 and KH-05, and the nine side-free facts come from KH-04. It does not matter for a FAIL.
16. **Multiple testing.** HOLDOUT bar 2.54 (Bonferroni over 9 tests), lane-B row bar 3.03. Of 126 which-way / up-state / up-day anatomy rows, 1 has both t at or over 2.54 (about 1.4 expected by chance) and 0 reach 3.03.
17. **Alpaca use.** Builder: 2,697 GET news requests, 02:55-03:16 ET. Costs skeptic: 554 GET quote requests + 1 asset-list GET, about 03:40-04:00 ET, at most 30 a minute. All with the market closed; no order endpoint; keys in no file. MarcoFlow 0. Two requests to an exchange short-sale list were refused by the network policy.
18. Deviations from PREREG are in section 9. `HOLDOUT.md` is left as scored: read it with this section.

---

## 2. WHO: does a 09:50 / 10:30 list hold the day's down-movers? (points of recall@50)

### Gated cells (every finalist; none passed)

HOLDOUT n = 164,756 name-sessions (A2 162,777; A3 55,394). Bar: +2.0 points at t 2.54 on day t and carry t (A3, A5: sign and robustness).

| cell | DEV-score (175 sessions) | HOLDOUT avg (sessions) | w/o best day | w/o top 2 days | best-day share | day t / carry t | 2-year history bars / Live session bars | result |
|---|---|---|---|---|---|---|---|---|
| **A1** side-aware − side-free, 09:50 | −1.37 (t −2.74 / −2.45) | **−0.79** (141; 25.25% vs 26.04%) | −0.89 | −0.98 | n/a | −1.52 / −1.40 | −0.59 / −1.13 | **MISS** |
| A2 the same at 10:30 | −1.17 (t −2.47 / −2.03) | −0.94 (141; 26.55% vs 27.49%) | −1.03 | −1.12 | n/a | −1.97 / −2.18 | −1.18 / −0.53 | MISS |
| A3 A1 on up-state mornings | −1.77 (52 sessions; t −1.79 / −1.99) | −1.62 (47) | −1.83 | −2.04 | n/a | −1.78 / −2.11 | −0.48 (25) / −2.91 (22) | MISS |
| A4 side-aware − frozen KH-04 score | −1.74 (t −3.23 / −2.86) | −0.96 (141) | −1.06 | −1.15 | n/a | −1.80 / −1.82 | −0.55 / −1.66 | MISS |
| A5 common-stock movers only | −2.55 (t −4.65 / −4.02) | −0.80 (140) | −0.91 | −1.02 | n/a | −1.28 / −1.17 | −0.44 / −1.41 | MISS |
| A6 % label (units check only) | +1.76 (w/o best +1.63, top 2 +1.53, share 8%, t 3.25 / 3.26) | +2.87 (141) | +2.71 | +2.59 | 6% | 5.08 / 4.38 | +4.41 / +0.30 | positive, but **not side information** (section 1 item 7) |

Conditions W1-W6 all fail; W7 is empty (NC1, up list: −1.42, t −3.00 / −2.89; DEV −1.67). **WHO = FAIL.**

### Levels and base rates (HOLDOUT, 141 sessions; DEV-score beside)

| 50-name list | recall of the down 25 | note |
|---|---|---|
| random | 4.3% (DEV 4.5%) | 50 of a median 1,163 eligible names |
| today's list scored on the NEXT session's down list (stale placebo) | 9.1% (9.6%) | a slow name property: 2.1x random |
| fitted on facts known at the prior close only | 11.4% (13.7%) | 2.7x random before the open |
| side-free nine facts at 09:50 | 26.0% (29.4%) | the first 20 minutes add +14.7 points (w/o best +14.4, w/o top 2 +14.1, share 3%, t 14.0 / 9.3; DEV +15.7): KH-04's result, confirmed |
| side-aware 21 facts at 09:50 | 25.2% (28.1%) = 6.31 of 25 | precision 12.6% vs base 2.15%; **12.1% of the same names are on the UP list**; 6.31 down-movers and 6.05 up-movers in the 50 (+0.26, t 0.89) |
| 10:30 pair | 26.6% / 27.5% | no gain from waiting 40 minutes |
| shortable names only (list and target) | 30.0% of 19.5 = 5.9 | side-aware minus side-free −0.17 (140 sessions, w/o best −0.30, w/o top 2 −0.42, t −0.30 / −0.30); DEV −1.88 (t −2.95) |

### Named splits (description; none can change a verdict)

- By the 09:50 state: up −1.62 (47 sessions), flat +0.40 (50; t 0.44; best-day share 60%), down −1.27 (44). At 10:30: −0.86 / −0.80 / −1.18. No up-morning effect, on either block.
- By ex-post day type (known at 16:00): up −0.88 (32 sessions), flat −0.06 (70), down −2.05 (39). The level looks higher on up days (29.4% against 17.7%) for the same selection reason as item 8; by the 09:50 state it is 26.7 / 22.5 / 26.8.
- Single side facts: the 50 weakest names beat random by +5.6 to +8.5 points, and the 50 STRONGEST by +8.5 to +10.9. Down-movers sit at both ends of every side fact, which is why a signed fact cannot help.
- Stored Live Move Hunt catalogue (33 sessions, 307 down rows decided from 09:50): 20.0% found by the side-aware list against 26.7% by the side-free one (−6.70, t −1.94 / −1.66).
- Other registered rows: recall@25 −1.28 (t −2.72 / −2.37); recall@100 +0.60 (t 1.23); one fixed tree setting +0.57 (t 1.24; DEV +0.91); next-session carry +0.17 (t 0.58); sector-mapped names only +0.22 (t 0.41); without the 2025-04-07..11 shock week in the fit −0.45.
- Data filters (leak skeptic, 7 variants): A1 between −0.54 and −1.10.

---

## 3. ANATOMY and WHICH WAY (points; HOLDOUT; earnings and headline facts have no DEV leg)

### Gated cell B1 (two-sided; the finalist; did not pass)

Value = (marked names on the down list − marked names on the up list) / marked × 100, sessions with at least 3 marks. Bar: 5 points at t 2.54 on both t.

| row | marks | sessions | avg | w/o best day | w/o top 2 days | best-day share | day t / carry t |
|---|---|---|---|---|---|---|---|
| **B1** bad-earnings mark, as registered (drops taken toward zero) | 836 | 66 | **−4.67** | −3.82 | −3.10 | 19% | −1.80 / −2.19 |
| B1, 2-year history bars / Live session bars | | 38 / 28 | −5.53 / −3.51 | −4.48 / −1.41 | −3.67 / +0.46 | 21% / 61% | −1.68 / −0.83 |
| B1 mirror (good-earnings mark, up − down) | 877 | 61 | −6.17 | −5.03 | −3.98 | 20% | −1.80 / −1.74 |
| placebo, calendar shifted 5 sessions | 877 | 58 | +0.43 | −0.15 | −0.60 | n/a | 0.55 / 0.58 |
| decision-time-clean mark (leak skeptic; drops the highest session) | 921 | 76 | −3.77 | −4.27 | −4.77 | n/a | −1.64 / −2.18 |
| pooled over all marks (statistics skeptic) | 836 | 105 | −1.67 (down 18.3%, up 20.0%) | | | | −1.17 |
| back-filled sessions / live-ingested sessions | 469 / 367 | 40 / 26 | −6.00 / −2.62 | | | | −1.77 / −0.64 |

Y1 (t) and Y4 (5 points) fail. **WHICH WAY = FAIL**, with no lean either way.

### What marks a down-mover against matched same-session controls (09:50; 141 sessions unless stated)

"Marked" = both t at or over 3.03 AND at least 2 points net of the matcher's own placebo.

| fact | down list | controls | diff | w/o best day | w/o top 2 days | best-day share | day t / carry t | precision vs base 2.1% | on the up list | marked |
|---|---|---|---|---|---|---|---|---|---|---|
| own earnings since the prior close (n 1,714 marked names) | 11.1% | 3.3% | +7.80 | +7.47 | +7.19 | 5% | 8.71 / 5.14 | 22.8% (20.0-22.4% decision-time clean) | 11.06% (the same) | yes |
| headline since the prior close, live-ingested (44 sessions; n 13,570) | 41.6% | 30.5% | +11.07 | +10.51 | +9.94 | 7% | 6.55 / 4.96 | 3.4% | 41.0% (the same) | yes |
| headline, back-filled stamps (97 sessions; not a substitute) | 37.4% | 30.0% | +7.41 | +7.16 | +6.91 | 4% | 5.88 / 4.59 | 3.1% | | shown apart |
| gap up (n 3,172) | 8.5% | 2.9% | +5.65 | +5.42 | +5.19 | 5% | 7.72 / 5.79 | 9.5% | not different | yes (DEV +7.95) |
| gap down (n 3,080) | 5.8% | 2.8% | +2.98 | +2.82 | +2.68 | 6% | 5.98 / 5.45 | 6.6% | 6.2% | **no** (+1.6 net of the placebo) |
| weaker than its sector | 14.4% | 11.9% | +2.45 | +2.22 | | 10% | 2.92 / 2.39 | 3.6% | | no |
| run-up, restricted, heavy drop yesterday | | | +1.65, +1.36, +0.93 | | | | under 2 points | | | no |
| peer earnings | 7.5% | 10.4% | −2.90 | −2.61 | | n/a | −3.58 / −2.72 | 1.55% | | no (carry t) |
| sector down while SPY up | 15.3% | 16.5% | −1.23 | −1.00 | | n/a | −1.30 / −1.26 | 2.2% | 13.8% | no |
| at the low (09:50) | 20.1% | 22.3% | −2.28 | −2.01 | | n/a | −2.07 / −2.45 | 1.6% | | no (at 10:30 +4.44, t 4.06 / 4.02; DEV +4.32) |

- **Down list against up list: 0 of 32 rows marked.** Largest: not easy to borrow −2.84 (t −2.36 / −2.85). Own earnings 11.09% vs 11.06%; headline 41.6% vs 41.0%; gap down 5.8% vs 6.2%.
- **Up-state mornings against other mornings: 0 of 16.** **Ex-post up against down days (description): 0 of 16** ("sector down while SPY up" is 22.9% against 10.1%, which the fact's own definition produces).
- Inside the side-free top 50 an earnings name makes the down list 30.3% of the time against 9.9% for the others (up list 29.5% / 9.8%): it sharpens a SHORT list, on both sides equally (post-hoc; registry row KH-29).
- Headline lift over the 09:50 price facts is KH-10's question and was not run.

---

## 4. CAPTURE: R after costs of shorting the flagged names (per-session mean R; engine "KH-04 bar-return event study with costs")

### Gated cell C1 (the finalist; did not pass) and the other three forms

Bar: at least +0.05R after LR8-strict at t 2.54, above 0 at the quote, and at least +0.05R over a matched random short.

| row (HOLDOUT) | trades / sessions | avg R | w/o best day | w/o top 2 days | best-day share | day t / carry t | DEV-score | 2-year history bars / Live session bars |
|---|---|---|---|---|---|---|---|---|
| **C1** short the shortable top 50 at 09:51, LR8-strict | 5,585 / 141 | **−0.109** | −0.119 | −0.127 | n/a | −2.83 / −2.94 | −0.182 (t −4.91) | −0.090 / −0.142 |
| C1 before costs | | +0.013 | +0.003 | −0.005 | 43% | 0.33 / 0.34 | −0.051 | |
| C1 LR8 | | −0.051 | −0.061 | −0.069 | n/a | −1.34 / −1.38 | −0.117 | |
| C1 at the quote, registered table | | −0.240 | −0.249 | −0.257 | n/a | −6.26 / −6.38 | −0.306 | −0.219 / −0.275 |
| **C1 at the measured quote** (Alpaca SIP quotes sample) | 2,248 / 141 | **−0.252** | −0.264 | −0.274 | n/a | −5.79 / −5.85 | −0.307 (640 / 40) | |
| C1 shadow fills B, measured | 2,248 / 141 | −0.376 | −0.388 | −0.398 | n/a | −8.55 / −8.55 | −0.441 | |
| C1 at the measured quote, names passing the live gate (49%) | 1,095 / 141 | −0.181 | −0.192 | −0.203 | n/a | −3.51 / −4.00 | −0.262 (328 / 40) | |
| C1 excess over the matched random short, LR8-strict | 5,585 / 141 | −0.032 | −0.038 | −0.045 | n/a | −1.14 / −1.09 | −0.055 (t −1.88) | −0.001 / −0.082 |
| C1 minus other shortable names, at the measured quote | sample / 141 | −0.113 | −0.124 | −0.134 | n/a | −2.58 / −2.45 | −0.166 (40) | |
| C2 10:31 entry, LR8-strict | 5,404 / 141 | −0.079 | −0.095 | −0.103 | n/a | −1.97 / −1.81 | −0.184 | excess +0.012 (t 0.49; DEV −0.071: sign flip) |
| C3 side-free list, LR8-strict | 5,625 / 141 | −0.125 | −0.133 | −0.140 | n/a | −3.57 / −3.55 | −0.192 | excess −0.028 |
| C4 top 10, LR8-strict | 1,410 / 141 | −0.107 | −0.117 | −0.127 | n/a | −2.15 / −1.90 | −0.156 | excess −0.067; Live session bars −0.239 |

Pooled 316 sessions (statistics skeptic): C1 −0.150R after LR8-strict (95% −0.200..−0.098), excess −0.045R (95% −0.084..−0.005). T1-T4 all fail. **CAPTURE = FAIL.**

What a C1 short pays a trade: 0.064R LR8, 0.122R LR8-strict, 0.263R at the measured quote, 0.388R with shadow fills B; it earns +0.011R before costs. Stop rate 53%.

### Move Hunt capture (HOLDOUT, a session, of the 25 down-movers)

| step | count | note |
|---|---|---|
| on the 50-name list | 6.31 | DEV 7.0; side-free list 6.51; top 100 9.14 |
| a common stock | 5.50 | |
| shortable with a valid trade | 5.00 | 39.6 of the 50 slots are tradable shorts; 8.4% of the list is restricted at 09:51 against 3.0% of all names |
| **passes the live spread gate at 09:51** | **1.8** | 36.3% of 281 sampled hits; gate-fail share of hits minus other listed names +10.8 points (w/o best +10.1, w/o top 2 +9.5, share 7%, t 3.11 / 3.01; 120 sessions) |
| **and has at least 1R of fall left** | **1.6** | 6-7% of the 25; DEV sample 1.2 |
| for scale: shortable with room, no list at all | 18.2 | the ceiling is the list, then the spread |

Why the hits are the wide names (mechanism, not a proposal): a list scored in ATR units at 09:50 on names with fresh news picks high-priced names whose spread is wide next to a quarter-ATR stop ($100-250 names: 68% fail the gate; $20-50 names: 16%).

Hindsight only: a listed short that did make the down list pays +0.72R at the quote (281 trades, 120 sessions, w/o best +0.65, w/o top 2 +0.61, share 10%, t 3.95); a miss −0.23R. Break-even 24% hits; the list gives 9.3% on tradable names.

---

## 5. The owner's case: ex-post SPY-up days (description only, known at 16:00; 32 holdout sessions, 15 on Live session bars)

- WHO: side-aware minus side-free −0.88 points (32 sessions). No fact marks the down list better on up days (0 of 16 rows).
- Bad-earnings mark: −9.78 points (16 sessions, t −1.66). No reading.
- Shorting the list: −0.389R after LR8-strict (1,238 trades, 32 sessions, t −6.70 / −7.45) against −0.335R for the matched random short; −0.559R at the quote. Per +1% of SPY from 09:50 to the close the list short loses 0.235R and a random short 0.297R (316 sessions): it is the tide on any short. The list's excess has no relation to the day's outcome.
- Sanity against Live (different populations, rule changes as listed at the top): on the 15 Live-tier up days the engine's short of every shortable name is −0.315R after LR8 (12,540 trades, 15 sessions, w/o best −0.368, w/o top 2 −0.413, t −3.75 / −4.75); MCF Live arena shorts on up days −0.471R (Live, LR8 basis; 4,647 trades, 15 sessions of 54, w/o best −0.543, w/o top 2 and best-day share not reported in the source, day t −3.51; `research/bdi/upshort_1222/NOTES.md`).
- Timing: see section 1 item 8 (true by construction, no 09:50 counterpart).

Plain answer to the 12-22 goal: on days that turn out up, big down-movers exist every day (25 by definition, but smaller: the 25th is 0.87 ATR), they carry the same marks as up-movers, and nothing known at 09:50 or 10:30 separates them or tells that the day will be an up day.

---

## 6. Answer to the area question

1. **What was known at 09:50 / 10:30?** That a name is "in play": earnings since the prior close, a fresh headline, a gap (up more than down), a wide opening range and heavy opening volume; at 10:30 also a name sitting at its low. Each rare mark covers 4-11% of the down list (headlines about 40%).
2. **How precise?** 50 names catch about 6 of the 25 (precision 12.6% against 2.15%; 9.3% on tradable names). Own earnings alone: 20-22%.
3. **Does it say DOWN?** No. Every mark is as common on the up list; side-aware facts add nothing on any block, time, state or stock class.
4. **R if traded?** Negative in every form, no better than a random short, −0.25R at the real quote.

---

## 7. What is salvageable (leads only; all post-hoc; none may be re-scored on the spent holdout)

| lead | n | sessions | size | w/o best day | w/o top 2 days | best-day share | day t / carry t | honest weight |
|---|---|---|---|---|---|---|---|---|
| **Earnings names inside the 09:50 list are a short, high-precision, side-free "will move" list** | 1,714 earnings name-sessions (63% in the top 50) | 141 (fit test 66) | 30.3% make the down list and 29.5% the up list, against 9.9% / 9.8% for other listed names | — | — | — | not computed for this cut; the mark itself: +7.80 vs controls, 7.47 / 7.19, 5%, t 8.71 / 5.14 | Who only, both sides. Needs a decision-time-clean mark and new sessions (KH-29). Not a trade: the side is a coin flip |
| **The first 20 minutes are worth 15 points of recall** over prior-close facts | 164,756 | 141 | +14.7 | +14.4 | +14.1 | 3% | 14.0 / 9.3 | Firm (KH-04 confirmed on the down target). A measurement |
| **Tradable capture is a fraction of bar capture, and the hits are the wide names** | 2,248 sampled events | 141 | precision 9.3% (gate-passing) vs 15.5% (gate-failing): −4.5 points | −4.9 | −5.2 | n/a | −3.07 / −2.81 | Firm in direction on both blocks (DEV sample −8.9). Says the yardstick must be in spread units (KH-28) and asks when a flagged name becomes tradable (KH-31) |
| **A tape that has declared itself** (an up-day state known later than 09:50) | — | — | not measured: S950 was no proxy (23.4% vs 22.7%) | — | — | — | — | The owner's question has no decision-time version yet (KH-30). Measurement only, never a switch |

Nothing here is a setup or evidence for one.

---

## 8. Configurations tried (every stage, summed)

| who | count | note |
|---|---|---|
| pre-registered in PREREG | 138 | lane A 30 + lane B 100 + lane C 8; gated cells 8 (A1-A6, B1, C1) |
| analysts A / B / C on DEV | 113 registered scored + 45 post-hoc (A 10, B 33, C 2) + 1 rebuild | 159 scorings; 25 registered rows had no DEV leg |
| freeze + holdout stage | 147 scorings on the HOLDOUT (138 registered + 8 post-hoc re-printed + 1 rebuild) | no new configuration. Holdout passes: **1** |
| skeptic, look-ahead and data | about 69 post-hoc | + a raw-pack rebuild of 5 sessions (a check, not a configuration) |
| skeptic, statistics | 67 post-hoc | |
| skeptic, costs | 48 post-hoc | + 554 quote requests (data, not configurations) |
| **total this run** | **138 pre-registered + about 230 post-hoc = about 368 distinct** | 306 scorings before the skeptics |

- **Finalists:** none was selected (all 8 gated cells were always scored). All 8 are reported above: A1-A5 MISS, A6 positive but side-blind, B1 MISS, C1 MISS.
- Bars: DEV 3.14; HOLDOUT 2.54 on day t and carry t; lane-B rows 3.03. What clears a bar on the holdout: A6 (a units check that cannot give a verdict) and the three "who" anatomy marks (own earnings, live-ingested headline, gap up). Nothing with a side clears any bar.
- Unfrozen rows read on the holdout after the single run (disclosed): every skeptic row. None can pass anything.

## 9. Deviations from PREREG and things not done

1. Stated in PREREG section 11 before any score: earnings / headline facts are holdout-only anatomy, not ranker features; the primary baseline is the side-free facts refitted on the down target (the frozen KH-04 score is gated cell A4); lane B's gated cell is the which-way reading of the bad-earnings mark; lane C has one exit.
2. Build: matched controls and the matched random short were built by the analysts, not the builder; shadow fills B was computed from the quote line (not a column); lane-C floors were re-counted on the top 50 (5,585 events, floor 1,500); the ex-post up count on the holdout was 32 against an estimate of about 41; scratch stood at 4.1 GB for about 3 minutes (limit 4 GB) before pruning.
3. The frozen script prints condition W7 as "true" although it is empty when A1 is negative.
4. `HOLDOUT.md` section 1 "what did hold" (A6, the bounce lean, the up-day timing row, the K2 funnel, K3 precision) is superseded by section 1 here.
5. `build/daystate_counts.json` shows HOLDOUT session counts by ex-post day type before the freeze (counts of SPY sessions, asked for by PREREG; no target).
6. **Not done:** C2-C4 at a measured 10:31 quote; a dated borrow history; delisted names; the restriction proxy against an exchange list (KH-16's question, host refused); headline lift over the price facts (KH-10); whether any 09:50 reading forecasts the close (KQ-14); a tuned learner (KH-21); the earnings calendar rebuilt without the volume pick beyond the leak skeptic's two marks.
7. The close-out commit ends with the session's own attribution lines, as `KESTREL.md` says ("commit trailers as the session gives them"); the earlier KH-06 commits used the trailer the task text named.

## 10. Files

- `DISPATCH.md`, `PREREG.md` (commit bf197188, before any score), `BUILD.md`, `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `FROZEN.md` (freeze commit b9199cb0), `HOLDOUT.md` (2b228644), `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`, `PROPOSALS.md`, this file.
- `code/build_kh06.py`, `check_build06.py`, `analyst_a_who.py`, `analyst_a_posthoc.py`, `analyst_b_anatomy.py`, `analyst_c_trade_capture.py`, `freeze_holdout.py`, `skeptic_leak_01..04_*.py`, `skeptic_stats_01.py`, `skeptic_stats_02.py`, `skeptic_costs_*.py`.
- `build/`, `analyst_a/`, `analyst_b/`, `analyst_c/`, `frozen/`, `holdout/`, `skeptic_leak/`, `skeptic_stats/`, `skeptic_costs/`.
- Scratch `/home/user/kh06-scratch` (3.5 GB, not in git) was deleted at close-out; `code/build_kh06.py` rebuilds it from the public release packs.

Rule 26: nothing in this run proposes a day-type switch, a gate on proven setups, a hedge, a sizing tilt, an earlier exit or a cap.
