Educational only — not financial advice

# KH-02 SKEPTIC — costs, universe and data

Separate adversarial pass, 2026-12-28. Lens: are costs applied on the right basis, is the true cost at a news
minute higher, halts, survivorship / bar tier, shortability, split artefacts, half-days, ETFs / ADRs / shared
headlines, and whether the news feed changed over time.

**Source of every number:** bar study on **2-year history bars** (DEV, 2026-05-14..09-30, 93 scored sessions) and
**Live session bars** (HOLDOUT, 2026-10-06..12-23, 53 scored sessions); headlines from the Alpaca news API. Not
Live trades. Costed numbers reuse the builder's columns (engine "KH-02 bar-return event study with costs"); I
wrote no simulator. Holdout files were read only to re-check the frozen P0 exactly as frozen, and for
decision-time counts (cost levels, event counts). Every outcome cut below is DEV only.

**In plain words.**
1. The "no lift" result stands. I rebuilt the primary numbers from the 1-minute bars with my own code and they
   match to rounding on both blocks.
2. Costs do not hide an effect: even at ZERO cost the event's own 60-minute carry is +2.1 bp per event on DEV
   (day t +1.01) and −0.1 bp on HOLDOUT. Break-even needs a round trip under about 2 bp.
3. Halts are not an issue (no halt-like bar gap near any headline), split artefacts are not an issue (5 of 1,842
   events affected), half-days and short packs are out.
4. One number is corrected: the trade form "on plain LR8" is −0.031R (day t −2.00), not −0.022R (day t −1.54);
   the earlier figure left out LR8's own stop cost.
5. Two limits the report must state: the study covers 1,006 of about 2,250 liquid names per session (45% by
   count, about 75% by dollar volume), and the feed's make-up changed three times in May-July 2026.

## 1. Claims checked

| # | claim (who) | verdict | my number |
|---|---|---|---|
| 1 | DEV P0 excess −0.0003 ATR, day t −0.08, n 1,842, 93 sessions, 727 symbols (A, B, C) | CONFIRMED | −0.0003; avg per event +0.0003; w/o best day −0.0011; w/o top 2 −0.0023; best-day share 425% (total near zero); day t −0.08 |
| 2 | HOLDOUT P0 excess +0.0017 ATR, day t +0.36, n 1,032, 53 sessions, 584 symbols (holdout) | CONFIRMED | +0.0017; avg −0.0011; w/o best −0.0030; w/o top 2 −0.0044; best-day share n/a; day t +0.36 |
| 3 | X and the 60-minute outcome are computed as PREREG says (builder) | CONFIRMED | recomputed from the reduced 1-minute grids for all 23,706 DEV and 14,585 HOLDOUT event + control rows: largest difference 4e-16; entry minute identical on every row |
| 4 | LR8 3.1 bp = 0.040R; LR8-strict 6.5 bp (median 5.2) = 0.084R = 0.021 ATR (A, C) | CONFIRMED | DEV LR8 mean 3.08 / median 2.23 bp = 0.0397R; strict 6.52 / 5.16 bp = 0.0842R = 0.0210 ATR. HOLDOUT 3.14 bp, 6.62 bp, 0.0839R. Own formula from `mcf/costs.py` rates: difference 2e-15 |
| 5 | DEV raw carry +1.6 bp before cost; −1.5 after LR8; −4.9 after LR8-strict, day t −3.04 (A) | CONFIRMED | +1.63 / −1.45 / −4.88 bp (mean of day means); per event +2.06 / −1.02 / −4.45; w/o best −5.42; w/o top 2 −5.92; day t −3.04 |
| 6 | HOLDOUT raw carry +0.9 bp; −2.2 after LR8; −5.7 after LR8-strict, day t −2.37 (holdout) | CONFIRMED | +0.93 / −2.23 / −5.71 bp; per event −0.14 / −3.28 / −6.76; day t −2.37 |
| 7 | T1 after costs DEV −0.079R (per trade −0.076), day t −4.60; before costs +0.014R (A, B, C) | CONFIRMED | −0.079 / −0.076; w/o best −0.086; w/o top 2 −0.090; day t −4.60; gross +0.014 (per trade +0.017), best-day share 60%, day t +0.82; 13.2% stopped |
| 8 | T1 after costs HOLDOUT −0.085R, day t −3.51 (holdout) | CONFIRMED | −0.085 (per trade −0.095); w/o best −0.104; w/o top 2 −0.112; day t −3.51; gross +0.006 |
| 9 | "On plain LR8: −0.022R, day t −1.54" (C summary) | **CORRECTED** | −0.022R → **−0.031R** per trade (mean of day means −0.034; w/o best −0.041; w/o top 2 −0.046; day t **−2.00**; n 1,842, 93 sessions). The −0.022 subtracts only the LR8 round trip (0.040R) and leaves out LR8's stop cost max($0.02, 4 bp) on the 13% stopped trades (0.009R on average). C's report text does say "without surcharge"; the summary line does not |
| 10 | Cost is not higher on news names (C: paired ratio 1.00 on the 10 minutes before the decision) | CONFIRMED, with a rider | at the decision bar itself: 1-minute range 10.75 bp events vs 10.49 bp controls, difference +0.26 bp (day t +0.49). Rider: BOTH are about 2.4 bp wider than the same symbol at the same minute on other DEV sessions (day t +7.7), because both were picked for having just moved. The cost of a "move minute" is above normal; a headline adds nothing to it |
| 11 | MDE 0.0104 ATR = 3.2 bp (A) / 4.2 bp (C) | CORRECTED (minor) | 0.0104 ATR is 3.2 bp at the median ATR (312 bp) and 3.8 bp at the mean (361 bp). C's 4.2 bp does not reproduce; the ATR and R figures agree |
| 12 | Every month negative after costs: −0.162, −0.028, −0.086, −0.095, −0.051 (C) | CONFIRMED | identical per-trade T1 by month |
| 13 | 956 of 960 short events are ETB, so the ETB cut equals the short cut (A, C) | CONFIRMED | 956 of 960; the list holds 1,011 ETB of 1,021 names. The flag is the December 2026 one; it cannot tell what was borrowable in May. No borrow fee is charged anywhere |
| 14 | Half-days and short packs are out; no entry before 09:50 (builder) | CONFIRMED | scored sessions: SPY 390 bars, at least 4,571 names with a bar after 15:00; earliest decision 10:02; latest 60-minute window ends 15:19 |
| 15 | No ETFs in the events (PREREG) | CONFIRMED | all 1,968 P0-size DEV events are `kind == STOCK`; 7 sit on names flagged not tradable in December |
| 16 | Feed is one source, single-symbol items, `updated_at` = `created_at` (builder) | CONFIRMED | 133,634 items, all `fiscal.ai`, all one symbol, 0 with a changed stamp; only 3 items are stamped more than an hour earlier than the item with the previous id |
| 17 | "No lift" could be an artefact of costs, halts, splits, tier or universe (my brief) | REFUTED (I could not break it) | sections 2-6 |

## 2. Could costs hide a real effect?

- **Zero cost.** DEV event carry before any cost: +2.06 bp per event, +1.63 bp mean of day means, w/o best day
  +1.08, w/o top 2 +0.60, best-day share 48%, day t +1.01 (n 1,842, 93 sessions). With a flat 1 bp round trip the
  w/o-top-2 figure is already −0.40 bp; with 2 bp the day mean is −0.37 bp (day t −0.23). HOLDOUT gross is +0.93 bp
  (per event −0.14). No cost assumption that anyone could defend turns this positive.
- **Cheapest names (DEV, post-hoc).** LR8-strict of 4 bp or less (n 251, 86 sessions): gross −8.2 bp mean of day
  means (per event +0.9), after costs −12.0 bp, day t −1.86. Price of $100 or more (n 989, 93 sessions): gross
  −0.5 bp, after LR8-strict −4.9 bp, day t −1.79. Top dollar-volume third (n 842): gross −2.9 bp. Cheap-to-trade
  names carry less, not more.
- **Costs understated?** Charging the larger of LR8-strict and the full decision-bar range (mean 12.4 bp):
  −10.5 bp, day t −6.68. Matches C's −0.107R reading.
- **Basis.** 1R = 0.25 × ATR14 (median 78 bp of price on DEV, 77 bp on HOLDOUT). Cost in R = per-share cost ÷ 1R,
  per row, at the decision price. Correct. LR8 here is the round trip only; the stop cost is added separately in
  T1 (see claim 9).

## 3. Halts and missing bars

- A LULD pause leaves at least 5 minutes with no 1-minute bar. Census over all 146 scored sessions, names with at
  least 350 bars that day: **13 halt-like gaps** (10 DEV, 3 HOLDOUT; median length 7.5 and 9 minutes; median price
  jump across the gap 243 and 626 bp). **None has a headline within 40 minutes.** The builder dropped 7 of 9,080
  candidates for having no bar within 5 minutes of the decision.
- P0 events on names with a bar in at least 95% of minutes (n 1,442): 0 gaps of 5 minutes or more from 36 minutes
  before the stamp to 60 minutes after the decision. Same for their controls (0 of 5,200).
- Warning for anyone reusing a gap test: in these packs a high-priced liquid name often has no bar in a minute
  (GRMN has a bar in 59-84% of minutes on $180M a day; same in both bar tiers). 12% of P0 events and 19% of
  control rows have bars in under 90% of minutes. That is thin round-lot printing, not halts.
- DEV re-scores (events and controls filtered alike):

| cut | n | sessions | excess ATR (day mean) | avg | w/o best | w/o top 2 | best-day share | day t | T1 after costs R (day t) |
|---|---|---|---|---|---|---|---|---|---|
| P0 as frozen | 1,842 | 93 | −0.0003 | +0.0003 | −0.0011 | −0.0023 | 425% | −0.08 | −0.076 (−4.60) |
| no gap of 3+ minutes at the stamp, none of 5+ in the next 60 | 1,797 | 93 | −0.0007 | +0.0003 | −0.0011 | −0.0021 | 440% | −0.17 | −0.075 (−4.48) |
| bars in at least 95% of minutes | 1,393 | 93 | −0.0043 | −0.0048 | −0.0065 | −0.0077 | n/a | −0.84 | −0.084 (−4.36) |
| entry bar exists at the decision minute (no 1-4 minute wait) | 1,759 | 93 | −0.0009 | −0.0003 | −0.0012 | −0.0023 | n/a | −0.22 | −0.079 (−4.73) |

## 4. Universe, survivorship and bar tier

- **Coverage is the larger limit, not survivorship.** Per session about 2,250 names pass the price / $25M /
  ATR floors in the daily pack; the study's list covers **1,006 of them (DEV) and 1,012 (HOLDOUT)**: 45% by
  count, 75% (DEV) and 71% (HOLDOUT) of their dollar volume. About 190 more are known ETFs / funds; about 1,060
  have no class at all in the list (stocks and funds mixed). The study says nothing about those names, and B's
  note that 14 of the 50 daily catalogue moves fall outside the list follows from this.
- **Survivorship.** The list is as of December 2026 and 997-1,008 of the 1,021 names pass the floors in every DEV
  month, so the DEV universe is "names still liquid in December". Names that were liquid in May and gone by
  December are missing from events and controls alike. I cannot size it from the scratch data (raw packs
  deleted; news was pulled only for listed names).
- **Tier.** Frozen P0: DEV (2-year history bars) −0.0003 ATR, HOLDOUT (Live session bars) +0.0017 ATR; difference
  +0.0021, Welch t +0.34. No tier difference. Bars per name and RTH volume ÷ 20-day average volume look the same
  in both tiers (median 0.62-0.79 on 8 sampled sessions), so the two tiers are the same kind of bar.
- **Cost levels by month** (P0 events, decision-time facts): LR8 2.98-3.24 bp, LR8-strict 6.32-6.88 bp,
  0.077-0.091R, May to December. No drift.

## 5. Splits, half-days, ADRs, shared headlines, shorts

- **Split / scale artefacts.** P0-size DEV events whose first print is more than 20% from the prior daily close:
  2 (QURE 2026-06-17, RBLX 2026-07-31); both are real news gaps, not splits. Controls: 0. Session range above
  4 × ATR14: 6 events, 3 controls. Without all of these: excess −0.0006, day t −0.17 (n 1,837). Median session
  range ÷ ATR14 is 0.92 for events and 0.83 for controls, so daily and 1-minute prices are on one scale.
- **Unflagged catalyst days.** 28 P0 events open more than 5% from the prior close without an earnings flag (RBLX
  above is a quarterly-metrics headline the calendar missed). Without them: −0.0001, day t −0.03 (n 1,814).
- **Foreign / ADR-like names** (name contains ADR, ADS, plc, Ltd, N.V. and similar; a crude text match): 328 of
  1,842 P0 events (18%). They lose more: gross −7.1 bp per event, T1 −0.177R after costs (day t −4.83), excess
  −0.0093 (day t −0.86). Without them: excess +0.0003 (avg +0.0025, w/o best +0.0010, w/o top 2 −0.0001, best-day
  share 60%, day t +0.07; n 1,514, 93 sessions); gross +4.1 bp per event (day t +1.63); after LR8-strict −2.3 bp
  per event (day mean −3.5, day t −2.02); T1 −0.054R (day t −3.23). Still no lift and still negative after costs.
- **Shared articles.** Every item carries one symbol, but 286 P0 events (16%) use a URL that is also tagged to
  other symbols (round-ups, sector pieces). Those show excess +0.0215 ATR (avg +0.0108, w/o best +0.0082, w/o
  top 2 +0.0065, best-day share 25%, day t +2.07; 88 sessions), the remaining 1,556 show −0.0026 (day t −0.57).
  This is 1 of 31 post-hoc cuts in this pass (a t near 2 is expected by chance among 31), its own carry is
  +0.2 bp per event before costs and −6.4 bp after, and T1 is −0.093R per trade. Not a lead; listed so it is
  counted.
- **Where the items come from.** P0 event URLs: marketscreener.com 529, prnewswire.com 289, moomoo.com 181,
  globenewswire.com 146, barchart.com 76, businesswire.com 60. Most are aggregator re-posts.
- **Shorts.** ETB shorts: excess +0.0035 ATR (avg +0.0034, w/o best +0.0020, w/o top 2 +0.0006, best-day share
  41%, day t +0.57; n 956, 93 sessions); gross T1 +0.064R per trade (day t +1.59), after costs −0.030R (day mean
  −0.045, day t −1.55). Longs: after costs −0.126R (day t −5.27). Confirms A and C. Non-ETB short events at P0
  size: 4 (ARCC, UBS).
- **Batches (DEV).** 14:00: excess +0.0014 (day t +0.25, n 1,095), T1 −0.067R. 11:00: −0.0031 (day t −0.28,
  n 449), T1 −0.058R. All other stamps: +0.0068 (day t +0.53, n 298), T1 −0.133R.

## 6. Did the feed change over time?

Universe items on session dates (news only, no price read):

| month | items per session | mid-session items (09:50-15:00) per session | % of mid-session items in the 14:00 batch | % in the 11:00 batch | URL domains | marketscreener share |
|---|---|---|---|---|---|---|
| 2026-04 (2 sessions) | 1,860 | 442 | 57 | 11 | 1,410 | 3.8% |
| 2026-05 | 782 | 224 | 54 | 16 | 2,466 | 10.1% |
| 2026-06 | 677 | 176 | 62 | 19 | 639 | 24.1% |
| 2026-07 | 745 | 215 | 61 | 19 | 622 | 35.1% |
| 2026-08 | 573 | 157 | 67 | 19 | 545 | 32.1% |
| 2026-09 | 536 | 139 | 63 | 20 | 482 | 25.7% |
| 2026-10 | 637 | 165 | 65 | 20 | 551 | 31.5% |
| 2026-11 | 603 | 163 | 67 | 19 | 492 | 23.2% |
| 2026-12 | 532 | 138 | 65 | 21 | 522 | 29.4% |

- **Yes, three times, all early.** By week: to the week of 05-04 the feed carried 1,200-1,660 items a session
  from about 1,800 domains; from the week of **05-11** about 510-540 a session from about 280 domains; from the
  week of **05-25** marketscreener jumps from 2.5% to 25% of items; from the week of **07-06** to 34-39%. The
  warm-up cut (to 05-12) removes the first regime almost exactly.
- Consequence for controls: May sessions take "feed-covered in the last 30 days" from the richer first regime,
  so May controls include names the later feed would not cover.
- DEV May only (10 sessions, n 216): excess −0.0231 ATR (avg −0.0180, w/o best −0.0301, w/o top 2 −0.0393,
  best-day share n/a, day t −1.68); T1 −0.162R. **DEV from 2026-06-01 (83 sessions, n 1,626): excess +0.0024**
  (avg +0.0028, w/o best +0.0012, w/o top 2 −0.0001, best-day share 56%, day t +0.62); after LR8-strict −4.4 bp
  per event (day t −2.75); T1 −0.064R (day t −3.76). Dropping the unsettled feed month moves the excess from
  −0.0003 to +0.0024, which is the same size as the HOLDOUT (+0.0017) and still a quarter of the smallest effect
  the test can see (0.0104 ATR). Post-hoc; it changes no verdict.
- From June the feed is stable through December: items per session 530-750, 14:00 batch share 62-67%, events per
  session 55-66, P0 events per session 16-25. Coverage thins slowly (176 mid-session items per session in June,
  138 in December), which makes "no item" a slightly weaker statement late in the HOLDOUT.
- Sessions with under 40 mid-session items: 2026-05-22 and 07-02 (0 each, excluded as not NEWS-OK) and 12-24
  (half-day, excluded).

## 7. What survives

1. **"No lift" survives** every cost, halt, split, tier, ADR, batch and feed-regime cut I could build. The
   primary excess is −0.0003 ATR on DEV and +0.0017 on HOLDOUT; the largest honest variant (DEV from June) is
   +0.0024, against a minimum detectable effect of 0.0104 and a round-trip cost of 0.021 ATR.
2. **The trade form loses at every cost level**, including zero-cost break-even within 2 bp. On LR8 it is
   −0.031R (corrected from −0.022R), on LR8-strict −0.076R.
3. **Costs are applied on the right basis** and are not inflated at headline minutes relative to equal-move
   minutes.
4. **Limits to state with the verdict:** (a) the result holds for the 1,021-name December list, about 45% of
   liquid names by count; (b) the DEV universe is survivor-selected and its size cannot be measured here;
   (c) the ETB flag is a December snapshot and no borrow cost is charged; (d) the feed changed make-up in May and
   again in July; (e) most items are aggregator re-posts stamped in two daily batches, so this is a test of
   "this feed's batch stamp", which the analysts and the holdout report already say.

## 8. Configurations, files, problems

- **Configurations in this pass: 31 post-hoc DEV cuts**, none able to become a finalist: 3 gap / entry filters,
  1 split filter, 4 ADR / URL cuts, 2 side cuts (repeats of D10 / D12), 3 batch cuts, 5 month cuts, 1 cost
  stress, 4 flat-cost levels, 4 cheap-name cuts, 1 plain-LR8 T1, 1 open-gap filter, 2 May / from-June cuts.
  HOLDOUT: 0 new cuts; the frozen P0 was recomputed only. News-family count 201 + 31 = 232 if the orchestrator
  counts skeptic cuts.
- Code (run folder `code/`): `skeptic_costs_lib.py`, `skeptic_costs_bars.py` (recompute from bars + bar facts),
  `skeptic_costs_halts.py`, `skeptic_costs_dev.py`, `skeptic_costs_feed.py`, `skeptic_costs_extra.py`.
- Outputs (run folder `skeptic_costs/`): `dev_rescore.json`, `extra.json`, `halt_census.csv`,
  `feed_by_month.csv`, `feed_by_week.csv`, `feed_domain_by_month.csv`, `events_by_month.csv`,
  `universe_by_session.csv`, `universe_coverage.csv`. Scratch: `skeptic_costs_bars_dev.parquet`,
  `skeptic_costs_bars_holdout.parquet`.
- Problems: the 7 no-price drops are not named in `drops.json`, so I could not look at them one by one. The
  foreign-name flag is a text match on company names, not a real ADR list. The halt census skips names with
  fewer than 350 bars a day. A paired log-ratio version of the decision-bar range broke on zero-range bars and was
  replaced by the bp difference reported in claim 10. Nothing committed; no Alpaca request made.
