Educational only — not financial advice

# PREREG — B3: can a "spread across days" filter find setups that hold up? (Explorer-B, 2026-12-23)

Written before any score of this study was computed. Already known: 179 of 200 GEN-POOL-1222 picks have a best-day share >= 50%;
DECAY-1222 (Live) found that the past best-day share did not predict the next 15 sessions of live R; B1 found day t misleads when trades bunch.

**Question.** Among random generator setups that made money in the older period, do those whose profit was SPREAD over many days
do better in the later period than those whose profit came from a few days?
**Mechanism for "yes":** a real recurring behaviour pays on many separate days; a lucky one is one or two market events sampled many times
(one signal fires on 50 names at once, so 50 trades are one bet). **Rival (null):** best-day share is only day t in other clothes and adds nothing.

**Rule 26 check.** The guardrail bars choosing Primary books by green-day % or smoothness. This study picks no book and uses no green %; it tests a
generator-stage screen that the queue asked for. If it passes it is only a proposal. No daily trade cap, day-type switch or gate on a live setup is tested.

## Data
**2-year screen** (generator panel, 5-min bars 09:50-15:00, first qualifying bar per symbol-day, 1R = 0.25 x daily ATR), sessions 2024-10-01..2026-12-22.
Locked 2024-11-01..2025-02-28 never read. Excluded: 2026-12-02 and 2026-12-15 (bar packs cut short) and the sessions after them (12-03, 12-16: wrong prior day), half days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27,
and 2025-03-03..03-21 (first sessions after the locked gap: false prior day and inflated ATR). Bars after 2026-12-22 are not used.
**FIT** = to 2025-12-31. **VALID** = 2026. VALID has been seen by earlier generator work, but these are fresh random draws (a few exact repeats of unregistered earlier
specs are possible); selection here uses FIT only.
**LATE** = 2026-10-01 onward is shown separately.
Costs: production-cost R plus the LR8 top-up in R: stop fills 3 bp (every exit of the trailing-stop package, conservative); shorts 1.4 bp (borrow, SEC fee); longs 0.2 bp (SEC fee).
Excess = R minus the mean of the same side x exit over all names above the setup's liquidity floor at the same date and minute.

## Specs
36,000 fresh random specs, both sides, from the generator's own `random_spec` (seeds 2026122501..12, 3,000 each; registry and pool keys excluded).
They are a test population; every one is counted. **Eligible** = FIT: >= 60 trades, >= 20 traded days, 1-40 trades per usable FIT session.
VALID: >= 15 trades on >= 10 traded days (drop rate shown for passers and failers). **BASE** = eligible with FIT avg R > 0.

## Filters (all computed on FIT only; 6 configs)
eff days = (sum n)^2 / sum n^2 over traded days; equal-day avg = mean of the daily average R.
| id | rule |
|---|---|
| F1 | best-day share < 50% (the house flag) |
| F2 | best-day share < 20% |
| F3 | avg R without the top 2 days > 0 |
| F4 | equal-day avg > 0 |
| F5 | eff days >= 60 |
| **F6 SPREAD (primary)** | F2 and F4 and F5 |
Comparator, not a candidate: day t >= 1.5 on FIT.

## Tests
Spec score = VALID sum of R / trades (excess: same). Group score = mean over specs. Specs share days, so intervals resample VALID **days** jointly for all
specs in 5-day blocks (4,000 draws), never specs. p-values are two-sided unless stated. "Cell" = side x exit type (capped t05s1, t1s1, t05s05 /
open t1s05, hold, holdtr) x context direction (up / down).
- **Q1 lift:** passers minus failers inside cells, weights = passers per cell, cells with < 20 of either dropped (share reported). The raw lift is shown beside
  it but does not decide. The standard error and smallest detectable lift (2.8 x SE) are printed first; if that is > 0.05R a null is worded UNDERPOWERED.
- **Q2 beyond t:** inside each cell every passer is matched to its nearest failer on FIT day t (caliper 0.10, with replacement); mean VALID excess
  difference (R beside it). Second check: matched on FIT t and FIT avg R. Not testable if < 50% match or mean t differs by > 0.05; then no PASS.
- **Q3 persistence (descriptive):** Spearman of FIT vs VALID best-day share, raw and after removing log n, eff days and FIT t within side x exit.
  Eff-days persistence is mechanical (the rule fixes it) and is not evidence.
- **Q4 level:** passers' VALID avg R for longs, shorts and a fixed 50/50 side average; the 50/50 number decides (one-sided).
- **Q5 reverse time:** select on VALID, score on FIT. A consistency check, not a replication.
- **One-big-day check on every group result:** without the best and best two contributing days; VALID first and second half separately.
- **Wider interval:** 500 draws resampling FIT days and VALID days, redoing eligibility and filters each time.

**PASS (a filter):** Q1 > 0 at p < 0.05/6 on R and on excess, > 0 without its best day and in both VALID halves; Q2 excess > 0 at p < 0.05; Q4 > 0 at p < 0.05;
Q5 same sign on excess, also without 2025-04-07; wider interval's one-sided 5% bound > 0.
**PROMISING (F6 only):** Q1 excess > 0 at p < 0.05, > 0 without its best day and in both halves; Q2 excess > 0 at one-sided p < 0.10; Q5 same sign.
Otherwise **FAIL**. F1-F5 can only PASS or FAIL. Failing only Q4 is written "ranks setups, but the group still loses after costs".

## Finalists (10 configs, scored on VALID once)
F6 passers ranked by FIT t of the daily averages, one per family, symbol-day overlap <= 0.60, top 10; plus a placebo ten: for
each finalist the BASE non-F6 spec of the same side and exit type with the nearest FIT t of daily averages (reported, never proposed). Each: n, avg R, day t, w/o best day, w/o top 2 days, best-day share, equal-day avg, up / flat / down, LATE.
**Setup PASS:** VALID avg R > 0 with day t AND t of daily averages >= 2.81 (two-sided 0.05/10), >= 20 eff days, w/o best day > 0, VALID best-day share < 50%, equal-day avg > 0, VALID excess > 0,
and a plain-English mechanism. Shorts are re-scored on easy-to-borrow common stocks; passers get a next-minute-open fill check.

## Descriptive only (no config)
- Why R is concentrated: how much of the best-day share comes from t, from bunched signals (eff days) and from the market's direction that day.
- Expected best-day share for a setup with a true small edge and the same number of days (simulation), so that "50%" can be read fairly.
- Generator setups with a Live record: does the FIT spread of their rule go with Live avg R? (Live and screen shown side by side, never blended.)

## Counting
6 filters + 10 finalists = 16 configs; 36,000 random specs are the population; 10 placebo rows. Skeptics try to break each conclusion before it is
written. Any change after scoring starts goes in a dated ADDENDUM and is labelled post hoc.

## Pre-score review
Two critics (statistics; code and data) attacked this plan before any score existed. Their fixes are folded in above: cells, matching on t,
one-big-day check on the lift, the seam after the locked block, the sessions after cut-short packs, trailing-stop cost, screen parity check.
