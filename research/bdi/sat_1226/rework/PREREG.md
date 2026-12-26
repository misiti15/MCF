# BD&I Saturday 2026-12-26 — rule-18 rework round (pre-registration, written and pushed BEFORE any config below is scored)

*Educational only — not financial advice. Research only: no setup, exit, config, ledger or account change. A pass becomes
a DECISION for the owner (testing-arena admission), never a live change.*

## Why these two (2 of the most promising recent failures)
Both failed parents share ONE diagnostic: the **day selection was good, the entry timing was bad** — a random bar on the
same symbol-days beat the rule's own entry.
- **BRKGAP1** (backlog `scout-1224-brkgap1-breakaway-gap-range-break-long`, 4 configs, research/bdi/scout_1224):
  E1 (first-hour-high break 10:35-11:30) g2 avg −0.007 / g4 −0.013, but random entry on the same breakaway symbol-days
  (09:50-15:00) **+0.065 / +0.087**; the range break itself added ~+0.06R over inside-range gap-ups.
- **EC-DAY2 long** (backlog `mh-1209-earn-s4`, swarm configs 10, research/movehunt_1209/earn-catalyst): the only earnings
  pick positive in all three windows (FIT +0.056 / VALIDATE +0.025 / LIVE_OOS +0.074) but carried by one day and below
  the same-day RANDOM (FIT +0.312, VALIDATE +0.076).
Not chosen: H3 news-drift short (38 configs over 3 rounds, relative edge smaller than the up-day hole), GUFAIL (lineage
closed 12-19), QHOUR1 (no boundary effect), the rest of the 12-22..12-24 scout list ("really bad" or long beta with no
selection edge). C3-WB: neither parent is a live setup (no losing parent with 100+ live trades); no -FD copies.

## Mechanism of the change (one change per idea)
A day whose selection carries drift (a breakaway gap that cleared its 20-day range; a big earnings reaction one day
earlier) is accumulated through the session by slower holders (funds re-weighting, analyst revisions, closing demand).
Early-session triggers buy the noisiest part of the day; an **afternoon acceptance** entry (the gap / the drift is still
holding above VWAP and above the open after midday) buys the part of the move that the mechanism predicts, closer to
the closing demand. Change 1 (both ideas): entry = the FIRST 5-min bar inside window W whose close is above VWAP
(vwapDistPct > 0) and above the official open (fromOpen > 0). W in {A = 12:00-13:25, B = 13:30-15:00} (lab tod
1200..1325 / 1330..1500). Nothing else changes from the parent (universe, day definition, geometry t1s1 long, one trade
per symbol-day, flat 15:55).

### R1 BRKGAP2 (parent BRKGAP1; lineage 4 -> 8 configs)
Universe prior close >= $5, prior-day adv20 rank <= 1000. Breakaway day = official open >= prior close x (1+g) AND open
> highest daily high of the prior 20 sessions (20-session window may not span the locked gap). g in {2%, 4%}.
Grid g {2, 4} x W {A, B} = **4 configs**. Mechanism control: same rule on gap-ups >= g whose open stays <= the 20-day
high (as the parent).

### R2 PEAD-D2 (parent EC-DAY2 long; lineage 10 -> 14 configs)
Reaction day = the earnings report date when the report is before the open / during market hours (session bmo / dmh),
the next trading session when after the close (amc); `unknown` dropped (research/bdi/earnings/data/earnings_yf.parquet,
read-only). Day 2 = the next trading session after the reaction day (<= 5 calendar days later, so no chain across the
locked gap); day 2 must not itself be a reaction day. Reaction ret = reaction-day close / prior close − 1 >= X (daily
bars, lib.daily). Universe prior close >= $5, prior-day adv20 rank <= 1000. Kept from the parent: today's fromOpen > 0
and above VWAP (now part of change 1). Grid X {4%, 8%} x W {A, B} = **4 configs**. Mechanism control: day-2 names whose
reaction was between 0% and +2% (no real news reaction), same entry rule.

## Engine, data, costs (label: **2-year screen**, docs/GLOSSARY.md)
Lab frames + daily bars via research/history2y/lib.py (read-only, /home/user/MCF/research/history2y/data); the locked
block 2024-11-01..2025-02-28 is never read (lib.months() / lib.daily() exclude it; asserted). Trades via
mcf.research.gates.lab_trades, t1s1 long (0.25 x daily ATR brackets), flat 15:55, production + time-of-day costs
(prod_r; the parent's harness unchanged). Splits: TRAIN <= 2025-12-31, VALID 2026-01-01..2026-10-05, LATE after.

## Reported for every config
n, sessions, avg R, avg R w/o best day, avg R w/o top-2 days, day-clustered t, best-day share, TRAIN / VALID / LATE avg,
up / flat / down day split (lib.regimes, descriptive only), mechanism control avg, random-entry percentile (200 draws of
one random 09:50-15:00 bar per same symbol-day, production costs).

## Pass bar (parent's, unchanged; ALL required)
day t >= bar = round(max(1.35, 0.9 x t_required(lineage N)), 3) (N 8 for R1, 14 for R2); TRAIN avg > 0 and VALID avg
> 0; avg w/o best day > 0 and w/o top-2 days > 0; best-day share < 50%; random-entry pct >= 90%; avg > mechanism control;
n >= 60. Near-miss (backlog note only): everything but the t bar / random pct. Really bad (admission rule): avg <= −0.05
with day t <= −2, or < −0.03 on TRAIN and VALID.
A pass is not an admission: it becomes an owner DECISION (testing-arena seat, labelled "debatable / derived from <parent>"
only if the admission rule's conditions hold), no live change while the promotion hold is on.

Configs this round: **8** (R1 4 + R2 4). Every config is reported.
