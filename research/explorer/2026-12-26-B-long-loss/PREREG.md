Educational only — not financial advice

# B15 pre-registration — why have Live longs lost since ARENA (12-02)?
Written 2026-12-26 before any average, split or period comparison was computed. The build step printed only counts, match distances and an identity check.

**Diagnosis only.** Nothing here may become a filter, a day-type switch, a seat change or an exit change (rule 26).
Already done elsewhere and not repeated: gating longs on up days (upday_1218, 0 of 3,358), reserved long seats (longseats_1218). **Known beforehand:** Live arena longs averaged about −0.15R on every day type over 10-06..12-18 (upday_1218), so the premise "they lost since ARENA" may simply be "they always lost". 11-25 was a very large losing day (B14).

## Data
- Source: **Live** journals only (`run kind = paper`), Testing A–H + Setup Generator, Graveyard left out, 2026-10-06..12-24. R after LR8 costs for every row. One signal copied across accounts within 5 minutes = one lot. 31,764 lots, 31,696 with a full split (15,700 long).
- PRE = 10-06..12-01 (40 sessions). ARENA = 12-02..12-24 (17 sessions). **All sessions count**, because we are explaining a real loss; leaving out 12-02/03/15/16 (faults) and half days is a sensitivity check.
- Rule changes inside: LR8 booking 11-12 (applied to all rows), burst brake 11-23, ARENA rulebook 12-02 (size, −2R stop everywhere, 0.15R cost filter), HALT-SCALE 12-03, Friday lineup changes.
- Bars: the repo's 1-minute release packs. No new simulator (ENG1-A): this is bookkeeping on real fills. The locked block is not involved.

## The split (exact, per lot, in R)
Window = the lot's own real entry to its own real exit. Prices known at a time = last completed 1-minute close.
`net = market + group + pick + fill − cost`
| Part | Meaning |
|---|---|
| market | side × beta (up to 40 prior sessions) × SPY's move in the window |
| group | side × (20 similar stocks' move) − market. Similar = nearest on daily ATR %, dollar volume and beta, price ≥ $5, ≥ $20M a day |
| pick | side × (own stock's move − similar stocks' move). This is stock choice |
| fill | real gross R − own stock's bar move: spread, slippage and up to a minute of timing |
| cost | the LR8 model's extra cost. `trading` = fill − cost |
`pick` splits further into `state` (20 stocks that also match today's move since the open and over the last 30 minutes, minus similar) and `trigger` (own stock minus those).

## Primary tests (8, two-sided, Holm at 5%)
Mean per lot; days are the unit: whole-day sign flips (20,000) for P1–P5 and P7, day-clustered t with (days − 2) d.f. for P6 and P8.
1. P1 ARENA longs: net
2. P2 market  3. P3 group  4. P4 pick  5. P5 trading
6. P6 ARENA minus PRE, long net (did anything change?)
7. P7 ARENA pick: long minus short (days with both; day totals over the side's lots)
8. P8 ARENA minus PRE inside the same setup (setups with ≥ 10 long lots in each period, weight = harmonic lots)

**Reading.** A part is a *main cause* only if it is negative, passes Holm, is at least half of the net loss, stays negative without its worst day and with the sensitivity day list. If P6 fails, we say plainly that ARENA is not shown to have changed anything.
**Verdict:** PASS = at least one main cause that survives the skeptics. PROMISING = a part with ≥ half of the loss, right sign in PRE and ARENA, but failing one check. FAIL = no cause can be named.
Smallest visible effect (80% power, 5%) is worked out from PRE day noise and printed before ARENA is scored.

## Secondary (described, never a verdict; every cell counted)
S1 same split for PRE and for shorts, and without 11-25. S2 market part by tape after entry; longs in inverse ETFs apart. S3 trading cost by stop size, spread and exit type. S4 what changed: setups that left, joined, stayed (mix against same-setup change). S5 stock choice by family, by move since the open and last 30 minutes, by fixed 60-minute and to-close holds without exits, `state` against `trigger`.

## Agents
Plan critic (power, before scoring) → 5 analysts → 3 skeptics (independent rebuild; statistics; meaning) → write-up.
