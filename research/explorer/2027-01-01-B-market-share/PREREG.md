Educational only — not financial advice

# B26 pre-registration — how much of each setup is just the market?
Written 2027-01-01 before any average, split or comparison was computed. No journal was loaded to write this. The build step that follows may print only counts, match distances and an identity check.

**Diagnosis only.** Nothing here may become a filter, a day-type switch, a seat change or an exit change (rule 26). It is bookkeeping on real fills and bars, not a new simulator (ENG1-A).

**The question in plain words.** Every trade's R is part "the whole market moved my way while I was in" and part "my stock did something of its own". We split each Live trade that way, then ask which setups still earn on the stock's own part, and whether that part says more about a setup's later results than its plain R does.

## Known beforehand (all from earlier write-ups, none recomputed here)
| What | Number | Where |
|---|---|---|
| B15: market direction part of ARENA longs (Live, 3,530 trades, 17 days) | +0.036R a trade, w/o best day +0.006, best-day share 86%, p 0.53: not significant | `research/explorer/2026-12-26-B-long-loss/NOTES.md` |
| B15: trading cost, both sides, before and since ARENA | about −0.12 to −0.13R a trade, so "rest" starts from behind | same file |
| B5: two finalist rules were market bets | moved together 0.99 although sharing only 24% of names; buying every common stock at the same minute did as well | `research/explorer/2026-12-24-B-failed-morning/NOTES.md` |
| DECAY-1222: does a Live record hold up? | before ARENA slope −0.06, rank correlation −0.05; good-looking setups went +0.24R to −0.05R; since ARENA a first sign, slope +0.28 (SE 0.14) | `research/decay_1222/NOTES.md` |
| B8: mechanism stories of the top 30 | 0 of 29 confirmed; picking the stock +0.072R against a 0.108R cost (2-year screen) | `research/explorer/2026-12-25-B-mechanism-map/NOTES.md` |

So the honest expectation: the market part is small on average but may carry much of the day-to-day swing, and plain R has forecast little so far. What we hope to find is a cleaner number to rank on. B38 (open) is the forward version of this; B26 is the look back.

## Data
- Source: **Live** journals only (`run kind = paper`, closed trades, entry and exit on the same day), Testing A–H + Setup Generator: branches `mcf-data` (H), `mcf-data-testing` (G), `-testing2`, `-explore1`, `-livelab`, `-testingd`, `-testinge`, `-testingf`, `-gen`. Graveyard left out.
- Window 2026-10-06 .. last available session (expected 2026-12-31, 61 sessions by the calendar). **All sessions count** in the primary tests.
- R after LR8 costs (`mcf.costs.cost_r_lr8`) for every row. One signal (same setup, side, symbol, day) copied in different accounts within 5 minutes = one lot, R averaged (B15 rule, `2026-12-26-B-long-loss/code/build.py`).
- Bars: the repo's 1-minute and daily release packs. The locked block 2024-11-01..2025-02-28 is not involved.
- **Rule changes inside the window, printed beside every figure that spans them:** LR8 booking 11-12 (applied to all rows here), burst brake 11-23, ARENA rulebook 12-02 (1R = 0.125%, −2R per-setup stop everywhere, 0.15R cost filter), HALT-SCALE 12-03, lineup changes (`research/ledger.jsonl`).
- **Qualifying setup:** ≥ 15 active days (days with ≥ 1 lot that has a full split). Sub-list flagged: also ≥ 30 lots (rule 24 verdict floor). Each setup is marked "still in the arena" (enabled in an arena account on the last session) or "removed"; both groups stay in every test and the survivorship split is reported.
- A lot has a **full split** when its stock and SPY have 1-minute bars that day and the stock has a beta (≥ 30 daily returns in the 40 prior sessions). Lots without one are counted and listed, never filled in.

## The split (exact, per lot, in R)
Window = the lot's own real entry to its own real exit. Price known at a time = last completed 1-minute close (B15 convention).
`net = market + rest`
| Part | Meaning |
|---|---|
| market | side × (entry price ÷ stop distance) × beta × SPY's return in the window |
| rest | net − market: the stock's own move, fill and cost together |
| rest_gross | rest + LR8 cost ("rest before the cost model"); where B15's parts exist also fill (real gross R − own stock's bar move) so "rest before all trading cost" can be shown |
- **Beta (primary):** slope of the stock's daily returns on SPY's over up to 40 prior sessions, none from the trade day. Leveraged and inverse ETFs get theirs the same way. No clipping.
- **Sensitivities (described only):** beta = 1 for everything; the average liquid stock's move (price ≥ $5, ≥ $20M a day) in place of beta × SPY; beta shrunk half-way to 1.
- Identity check at build: |net − market − rest| < 1e-9 on every lot.

## Primary tests (5, two-sided, Holm at 5% over P1..P5)
Means are per lot. **Days are the unit**: whole-day sign flips of day totals, 20,000 flips (`lib15.flip_p`).
| | Test | Made precise |
|---|---|---|
| P1 | Pool (all full-split lots of qualifying setups): mean rest | day-flip p |
| P2 | Pool: mean market part | day-flip p |
| P3 | Per setup: mean rest | A setup **"still earns on the rest"** only if rest avg > 0 AND rest avg w/o best day > 0 AND its day-flip p passes Holm across all qualifying setups. Also reported: the Benjamini-Hochberg count at 5%. In the family P1..P5, P3 is represented by its smallest Holm-adjusted setup p among setups with rest avg > 0 and w/o best day > 0 (1 if none). If 0.05 ÷ (number of setups) is below 10 ÷ 20,001, P3 uses 200,000 flips |
| P3 luck yardstick | How many setups show rest avg > 0 with raw p < 0.05 | Compared with the count under random signs: 20,000 draws, ONE sign per calendar day shared by all setups (so setups that win on the same days stay tied together), each setup's raw p recomputed analytically from its own day totals (normal approximation of its flip distribution, same for observed and drawn counts). Reported: mean and 95th percentile of the drawn count. Signs drawn separately per setup = described only |
| P4 | Persistence of the rest | Split at ONE date fixed from the calendar alone: with N sessions in the window, early = the first floor(N/2), late = the others (N = 61 gives early 10-06..11-16, late 11-17..12-31). Setups with ≥ 8 active days in each half. Spearman of early avg rest per lot with late avg rest per lot; p by shuffling setups, 20,000, two-sided. "Positive" = correlation > 0 |
| P5 | Do they hold up better | Same setups and halves. D = Spearman(early rest, late NET) − Spearman(early net, late NET). Bootstrap over setups (10,000, pairs kept together); two-sided p = 2 × the smaller tail share at 0; 95% interval printed. "Positive" = D > 0. Asks whether ranking by the stock's own part forecasts later plain R better than ranking by plain R |

Second split, **described only**: before / since the ARENA rulebook (12-02), same two statistics, same ≥ 8-day floor.

For every setup cited anywhere: lots, active days, avg R, avg R w/o best day, best-day share, Day t (day-clustered), avg R w/o top 2 days (`lib15.stat`), for net and for rest, with its arena status.

## Verdict rule
- **PASS** = (at least one setup passes P3 AND the count with rest avg > 0 and raw p < 0.05 is above the luck yardstick's 95th percentile) OR (P4 positive and P5 positive, both passing Holm over P1..P5); and it survives the skeptics.
- **PROMISING** = P4 positive with raw p < 0.10, or the P3 count above the yardstick's 95th percentile without a Holm pass, or P5 positive with raw p < 0.10.
- **FAIL** = otherwise.
- The descriptive answer to "how much is just the market" is reported whatever the verdict. A PASS names setups to watch, nothing more: no seat, rank or lineup change follows (rule 26, and no promotion path exists outside the path-to-live gate).

## Power (filled by the plan critic before scoring)

Filled 2027-01-01 by the plan critic, before any primary test was scored. Source: **Live** lots from the build (R after LR8). Only spread was used: day totals were centred or given random signs first; no average of net, market or rest and no early/late correlation of the real data was printed or saved. Code `code/p0_power.py`, all 246 numbers in `results/p0_power.csv`. "Smallest visible" = the true size the test would catch 4 times in 5 (80% power) at the stated level. Rule changes inside the window (LR8 11-12 applied to all rows, burst brake 11-23, ARENA rulebook 12-02, HALT-SCALE 12-03, lineup changes) sit inside this noise and are not separated here.

**Split date (P4 / P5).** Well defined. 61 sessions have a lot (10-06 .. 12-31, the same 61 in the qualifying pool). Early = the first floor(61/2) = 30 sessions, **2026-10-06 .. 2026-11-16**; late = 31 sessions **from 2026-11-17**. 61 is odd, so the median session itself (11-17) is the first late one. **30 setups** have ≥ 8 active days in each half (all qualifying, all ≥ 30 lots; 10 long, 20 short; 17 still in the arena on 12-31, 13 removed; 2,738 lots early, 3,948 late; median 13 active days in each half). The early half is thin: the pool has 6,473 lots early against 9,410 late.

| Test | Noise (1 SE) | Smallest visible at raw 5% | At the Holm worst case (p < 0.01; P3: 0.05 ÷ 84) | In plain words |
|---|---|---|---|---|
| P1 pool mean rest | 0.014R a lot (15,883 lots, 61 days, worth about 29 equal days) | **±0.040R a lot** | ±0.048R | Sharp enough: the known trading cost (about 0.12R) is three times this |
| P2 pool mean market part | 0.032R a lot (same lots, worth only about 14 equal days: a few big days carry it) | **±0.087R a lot** | ±0.104R | Blunt: B15's +0.036R market part could not be seen. "Not significant" here means "smaller than about 0.09R", not "zero" |
| P3 one setup's avg rest (median of 84) | 0.077R a lot (quartiles 0.054 / 0.120) | **0.24R a lot** (quartiles 0.18 / 0.36; best setup 0.05; 6 setups can see 0.10R) | **0.46R a lot** (quartiles 0.36 / 0.67; best 0.11; 0 setups can see 0.10R, 13 can see 0.25R; 1 setup cannot pass at any size tried) | Very blunt. The two extra conditions (avg > 0, w/o best day > 0) cost no power. With 15-28 days a Holm pass needs about 5.4 SE, not the textbook 4.3 |
| P4 Spearman, early rest vs late rest, 30 setups | a half's avg rest is known to ±0.145R (median setup); Spearman SD under no persistence 0.20 | true spread of setups' stock-specific edge **≥ 0.16R a lot** (1 SD across setups) → expected Spearman **0.50**; the cut-off itself is 0.36 (0.38 with shared day signs) | spread ≥ 0.19R → expected Spearman 0.58-0.60; cut-off 0.46-0.49 | Can see only strong persistence. A spread of 0.10R (already large next to B8's +0.07R picking edge) is caught 4 times in 10; 0.06R 1 time in 10. PROMISING (raw p < 0.10) needs a spread of 0.14R |
| P5 difference D | SD of D under no persistence 0.18; cut-off about ±0.35 (5%), ±0.46 (1%) | **not reachable**: with the edge planted entirely in the rest, the expected D is never above +0.06 at any spread from 0.02 to 0.50R | not reachable; chance that P4 and P5 both pass Holm ≤ 2% at every spread tried | **Close to blind.** See below |

Cuts: P1 / P2 without the 808 `cut` lots 0.038R / 0.089R; without the 6 fault and half days 0.040R / 0.094R: the same picture.

**Why P5 is close to blind, and how to read it.** Early rest and early net rank the 30 setups almost alike (Spearman 0.62 between the two rankings in the sign-randomised data, 0.70-0.94 once a real edge is planted), so the two forecasts of late net can only differ by a sliver. Even when every bit of true edge is stock-specific, D averages +0.03 to +0.06 against a cut-off of 0.35. So: **a P5 that does not pass means "cannot tell with 30 setups", never "the rest is no better than plain R"**, and the second PASS route (P4 and P5 both passing Holm) is out of reach in practice; a PASS can realistically come only through P3. In the same planted worlds, the rest was the steadier number to rank on (Spearman early-to-late 0.48 for rest against 0.30 for net at a 0.15R spread); the write-up may show Spearman(early net, late net) next to P4 as a description (DECAY-1222's figure on these 30 setups), counted as one cell, no verdict.

**How often luck alone gives PROMISING.** With no persistence at all (whole days given random signs), P4 positive with raw p < 0.10 happens 6.1% of the time, P5 positive with raw p < 0.10 6.0%, either one **11%**; the P3 yardstick route adds up to 5 points. So a PROMISING label has roughly a 1-in-7 chance of being luck and should be written that way.

**Market leaking into "rest" through beta error.** The 40-day beta is rough for a single stock: standard error 0.40 (median lot; quartiles 0.26 / 0.63; 2,126 pool lots have an error larger than the beta itself). But SPY moves little inside a trade (median 19 bp, 90th percentile 68 bp, size only), so little leaks. Replacing beta by beta + noise of that size, using SPY window returns only:
- Pool mean rest moves by ±0.0015R a lot (1 SD): a tenth of P1's noise. Negligible.
- One setup's avg rest moves by ±0.011R (median; quartiles 0.008 / 0.017; worst setup 0.20R): about 14% of that setup's own noise at the median, 71% for the worst one. Small for almost all; the analysts should flag any cited setup whose leak SD is above a third of its SE (column is in the code).
- P4 / P5 half averages: ±0.019R early, ±0.013R late against ±0.145R of noise. Negligible.
- Day totals of the pool: leak SD 3R a day against 65R (market part), 40R (rest), 85R (net): 0.2%, 0.6% and 0.1% of the variance. S1's variance share is not distorted by estimation noise. Lots with |beta| > 3 (3,261, leveraged / inverse ETFs) carry 12% of the leak.
- Holding one error per symbol for the whole window instead of a fresh one each day changes none of these.
- Not covered by this simulation: a beta that is wrong on average (intraday beta differing from daily beta, extreme estimates overstated). The three pre-registered beta sensitivities (beta = 1, half-shrunk, average liquid stock) are the check for that, and they matter most for the short side on big market days.

**Amendments before scoring (2027-01-01, plan critic; the five tests and their statistics are unchanged, only how two p-values are computed):**
- **A1 (P3 flips).** P3 uses 200,000 flips for every setup, fixed seed. Reason: the Holm first-step level is 0.05 ÷ 84 = 0.000595, a hair above the 10 ÷ 20,001 = 0.0005 trigger written above, so 20,000 flips would have been kept; at that level a 20,000-flip p wobbles by 29% of the level from the draw alone (9% with 200,000), enough to flip a pass.
- **A2 (P4 / P5 p-values).** Shuffling or resampling setups treats them as independent, but setups win and lose on the same days (10 long, 20 short). With one random sign per day shared by all setups and no persistence, the nominal 5% tests fire 6.5% of the time (P4 and P5 alike; 4.5-4.8% when signs are drawn per setup, so the shared days are the cause). Therefore each of P4 and P5 also gets a **day-sign p**: 20,000 draws, one sign per session applied to every setup's day totals of net, market and rest together, two-sided share of draws with |statistic| ≥ the observed one. The p used for Holm and for the verdict thresholds is the **larger** of the pre-registered p and the day-sign p; both are printed. Cost in power: small (P4's cut-off moves from 0.36 to 0.38).
- **A3 (described cell).** P1 and P2 are also shown without the 808 `cut` lots (truncated 1-minute packs of 12-02 and 12-15, where the market part stops at the last bar and the rest absorbs what follows). Described only; S4 already drops both days.

## Secondary (described, never a verdict; every cell counted and the count reported)
- S1 Share of day-to-day R variance explained by the market part: for the pool and for each setup (day totals; 1 − var(rest) ÷ var(net), and the squared correlation of market with net, both shown because the parts can be correlated).
- S2 The same split by side (long / short) and before / since ARENA.
- S3 Beta sensitivities (the three above): P1..P5 statistics redone, no new verdict.
- S4 Fault-day list excluded (2026-12-02, 12-03, 12-15, 12-16; half days 11-27, 12-24): P1..P5 statistics redone.
- S5 Current top 30 (`arena_priority` in `config/default.yaml` on `origin/claude/intraday-trading-system-witis4`): each one's rank by net against its rank by rest, among qualifying setups.
- S6 Rest before costs (rest_gross, and before fill where available) for the pool and per setup.
- S7 Survivorship: P1, P3 counts and P4 for "still in the arena" and "removed" apart.

## Agents
Pre-register (this file) → build (counts only) → plan critic (power, before scoring) → 4 analysts → 3 skeptics (independent rebuild; statistics; meaning) → write-up. Every configuration and cell looked at is counted and the total is in NOTES.md.
