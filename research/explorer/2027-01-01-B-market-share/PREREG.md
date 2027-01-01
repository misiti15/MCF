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

_Empty on purpose. The plan critic fills this from counts and day noise only, before any primary test is scored: smallest visible effect at 80% power for P1, P2, a typical single setup in P3, and the smallest correlation / difference P4 and P5 can see with the number of setups that qualify._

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
