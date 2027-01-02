Educational only — not financial advice

# KH-20 Survivorship bend — SKEPTIC (meaning lens)

Run 2027-01-01-20 KH, lane H (Move Hunt). Written 2027-01-02 (market closed) by the adversarial skeptic with the
"what does it mean" lens. **BAR STUDY** on **Live session bars** (2026-10-06..2026-12-31, 57 good sessions, 52
with repeat flags) and **2-year history bars** (2025-04-07..2026-10-05, 373 good sessions). Not Live trades, not a
2-year backtest, not a Session replay. The two tiers are never mixed in one number. No trade is formed and no R
is shown, so no cost model applies. Facts are read at 09:50 ET; movers are measured from 09:50 on. Rule-change
context: none applies to a bar study; the bar tier changes at 2026-10-06.

Own code: `code/skeptic_meaning_1.py` .. `_4.py`, outputs in `skeptic_meaning/`. Counted: the 12 pre-registered
configurations were re-derived (not new), plus **9 POST-HOC looks (11 cells)**, all labelled below; they pass
nothing. Alpaca: 578 GET requests, SIP quotes only (no bars, no orders, about 46 a minute, Live dates only, keys
never printed). MarcoFlow: 0. Locked block not opened (earliest date read 2025-03-03). Nothing committed.

## 0. The short answer (failures first)

1. **The run is a FAIL by its own pre-registered line, and the "FIRM-NONE" rows must not be read as "no bias".**
   5 dead names / 56 name-sessions against the line of 8 / 100. What the Live tier measured is 5 quiet,
   deal-pinned large caps in their last weeks. It saw **zero event mornings**: inside the Live window the 5
   dropped names had 0 eligible mornings with an overnight gap of 3% or more.
2. **All 12 analyst numbers reproduce.** I found no arithmetic error. Exact Holm over all 12 (the step the
   analysts left open): L1, Y1 and Y3 pass; the other nine have adjusted p = 1.00.
3. **No standing Move Hunt number in KNOWLEDGE moves by more than 0.4% of itself.** One KNOWLEDGE line is wrong
   in its reading and should be rewritten (2026-12-30 "Survivorship can understate a Move Hunt rate").
4. **New, and the one thing that changes the answer:** the $95M liquidity floor is why the dead names look
   harmless. With a $5M floor (closer to what MCF really trades) dead names are 3 times as common and 3 times
   as likely to be a top-50 mover (5.80% against 1.86% for matched kept names, day t 2.97, 14 names).
5. **But most of that extra moving is in names the live spread gate would skip:** of the 18 dead movers below
   $95M, 4 pass the gate (assumed quarter-ATR stop). So it bends bar rates more than tradable capture.
6. **The 2-year tier is not characterised.** Its visible "later-gone" names were all alive for the whole block.
   The size of its real hole is a projection with a wide range: 0.2% to 5.6% of liquid names at the far end.

## 1. Findings, ranked by how much they change the answer

### F1. The $95M floor hides the dead names; in a wider universe they move 3 times as often (POST-HOC, 3 cells)

Live session bars, 57 sessions. Same eligibility as the build (price >= $5, ATR >= 1%, 20 daily bars, no price
break, 09:50 coverage) with only the dollar floor changed; catalogue = top 25 up + top 25 down in ATR units,
rebuilt inside each universe. My rebuild of the $95M universe matches the builder's E(s) on 64,754 of 64,754 rows.

| dollar floor (ADV20) | names a session | dead name-sessions (share of names) | sessions with a dead name | dead movers | dead mover rate | kept mover rate | per-session difference, dead minus kept | day t | w/o best day / w/o top 2 |
|---|---|---|---|---|---|---|---|---|---|
| $95M (the study) | 1,136 | 56 (0.086%) | 24 | 3 | 5.36% | 4.09% | +0.13 pts | 0.05 | −1.17 / −2.56 |
| **$5M** | 2,365 | **345 (0.256%)** | 53 | **20** | **5.80%** | **1.90%** | **+4.66 pts** | **3.03** | +3.82 / +3.28 |
| $1M | 2,447 | 351 (0.252%) | 53 | 20 | 5.70% | 1.81% | +4.69 pts | 3.07 | +3.85 / +3.31 |

- **Not a size or volatility effect.** Against kept names of the same session, ADV20 bucket and ATR% bucket the
  dead names' expected rate is 1.86%; difference +4.52 points (53 sessions, day t 2.97, w/o best day +3.70,
  w/o top 2 days +3.16, best-day share 20%).
- **By name (the real sample):** 14 dead names, 10 above their matched expectation, entity-level t 2.48,
  leave-one-name-out rate 4.21%..6.85%. PSNL alone is 7 of the 20 movers. BIPC and BEPC (84 rows, 1 mover) may
  be renames the strict rule missed; without them 19 movers in 261 rows (7.3%).
- **Share of the catalogue:** dead names are 0.26% of names but **0.78% of movers (20 of 2,577)**; below $95M,
  0.41% of names and 1.09% of movers (18 of 1,645). 64% of the wide catalogue sits below the $95M floor.
- **Base rate in the wide universe:** survivor-style overstates by 0.28% of the rate ($5M) and 0.36% ($1M),
  against 0.09% at $95M. Still mechanical.
- **Analyst C's "names do not go out with a bang" (0 movers in 126 last-week rows) does not hold here:** in the
  $5M universe 7 of 73 rows in a name's last 0-5 pack sessions are movers (9.6%; 3 names: PSNL 5, IRDM 1,
  BIPC 1). C's zero is a property of the $95M floor and the 2-year pack screen.
- **MODEL, not a measurement:** the dead share of wide-universe names is 0.48% / 0.21% / 0.05% in the far /
  middle / near third of the Live block. Carried in a straight line to the far end of the 2-year tier (19
  months before its pull) that is about 4% of names and, at 3 times the mover rate, about 13% of the movers of
  a wide catalogue (about 6% at mid-tier). 14 names stand behind this; read it as "could be material", not as
  a size.

**Corrected number:** "dead names move like kept names" (A, C: 5.36% against 4.09%, t 0.05) is true only above
$95M a day. At a $5M floor: 5.80% against 1.86% matched, day t 2.97.

### F2. Most of that extra moving fails the spread gate: bar rates bend more than tradable capture (POST-HOC, 2 cells)

Alpaca SIP quotes sample at 09:49:30-09:50:30 for the 287 dead name-sessions below $95M (12 names) and one
matched kept control each (same session and buckets). Gate as analyst C: spread <= 30 bp AND spread <= 25% of a
stop of 0.25 x ATR14 (an assumption; each live setup has its own stop). 572 of 578 rows returned quotes.

| | rows (names) | median spread | 90th pct | pass 30 bp | pass both | movers | movers passing 30 bp | movers passing both | mover rate, gate-passing rows |
|---|---|---|---|---|---|---|---|---|---|
| dead, ADV20 $5M-$95M | 287 (12) | 18.8 bp | 69.4 bp | 197 (69%) | 118 (41%) | 18 (6.27%) | 10 | **4** | 3.39% (4 of 118) |
| kept controls | 285 (215) | 20.7 bp | 76.1 bp | 169 (59%) | 124 (44%) | 3 (1.05%) | 2 | 2 | 1.61% (2 of 124) |

- The dead names quote like their peers (no wider), but their mover days are the bad-quote days or the
  low-ATR days: 14 of 18 movers fail the gate. RKLZ and ASTN (5 movers) quote at 68-86 bp.
- After the gate the gap is 4 movers against 2: not distinguishable from zero.
- Above $95M (analyst C's sample, my join): the 3 dead movers all pass 30 bp and 2 pass both (ROKU on
  2026-11-02 fails the share-of-stop part at 0.39). So there the dead names were tradable, as C says, and there
  are only 3 of them.
- **Answer to "is the bias confined to names we could not trade":** above $95M no, but it is too small to
  matter (3 movers). Below $95M mostly yes: 5 of the 20 dead movers of the wide universe pass the full gate (4 of 18 below $95M, 1 of 2 above).
  Borrow / shortability of dead names is not measured (they are off the list; no borrow record was read).

### F3. KNOWLEDGE line 2026-12-30 "Survivorship can understate a Move Hunt rate" is wrong in its reading (POST-HOC, 2 looks)

KH-04's "names gone from the last 20 packs" reproduce here to the row (2-year history bars, DEV, 280 sessions:
9.64% of repeat rows are movers against a 5.75% base, ratio 1.68, 1,431 repeat rows, 110 names on my cut).

| group (2-year history bars, DEV, 280 sessions) | names | rows | base rate | repeat rows | repeat rate | ratio | per-session repeat rate minus "still there" |
|---|---|---|---|---|---|---|---|
| gone from the packs, **still listed and active** | **97** | 4,744 | 6.09% | 1,043 | **11.31%** | **1.86** | +3.87 pts (257 sessions, day t 3.26, w/o best +3.51, w/o top 2 +3.15) |
| gone, **off the list (dead)** | 10 | 1,750 | 5.03% | 372 | **5.11%** | **1.02** | −0.59 pts (216 sessions, day t −0.42, w/o top 2 −0.46) |
| gone, inactive on the list | 3 | 122 | 3.28% | 16 | 6.25% | 1.91 | — |
| still in the last 20 packs | 1,742 | 289,747 | 4.24% | 49,983 | 6.36% | 1.50 | — |

- Analyst C is right that the lead was not survivorship (88% of the names are alive). Dead names' ratio by
  name: leave-one-out 0.94..1.17; 9 of 10 names have a repeat row.
- **Analyst C is wrong about who they are.** They did not "go quiet": 78 of the 97 are the distress type, 80%
  last traded under $5 (median last price $4.84), the median name lost 50% from its price while eligible, and
  the median true range of their last 10 pack sessions is 8.6% of price (only 9% are under 1%). They left the
  packs by **falling through the $5 price floor** (STLA, LCID, ACHR, QS, NIO, DJT, OPEN...). Their last pack
  dates spread over the whole year (30 before July 2026); it is not a seam effect at 2026-10-06 (1 name).
- These names are in the 2-year packs for every day they qualified, so they make no hole in the tier.
- **Corrected reading for KNOWLEDGE:** "names on their way down through the $5 floor repeat at 11.3% against a
  6.1% base (ratio 1.86); truly dead names repeat at their base rate (1.02). Neither is a survivorship bias of
  the 2-year tier." Knowing a name will later fall under $5 is hindsight, not a 09:50 fact.

### F4. The tier gap (1.80 Live against 1.54 on 2-year bars) is not survivorship, and is not shown to be a tier effect either (POST-HOC, 1 look)

- Removing the dead names changes the Live repeat ratio by −0.004 (L3) and the 2-year one by −0.0001 (Y2).
- The 2-year tier's own non-overlapping 52-session blocks run **1.80, 1.35, 1.32, 1.47, 1.69, 1.49, 1.49**
  (mean 1.52, sd 0.17). Live TRUE is 1.77: 1.4 block-sd above the mean (6 degrees of freedom, p about 0.2).
  Session-level Welch t 2.55 overstates it because ratios cluster by period.
- The **highest** 2-year block is the earliest (2025-04..06), the one furthest from the pull date, where a
  survivor hole would be largest. "The biased tier understates" predicts the opposite.
- The last 52 sessions of the 2-year tier, right before the Live tier starts: 1.51. So the step at 2026-10-06
  is real in the data but is one block among seven; period, basis (daily against minute) or tier cannot be
  told apart here.

**Corrected number:** KNOWLEDGE's "the survivor-free Live session tier shows the larger effect (1.80 vs 1.54)"
stands as a description and fails as evidence about survivorship.

### F5. The 2-year tier is not characterised; the projection is wider than analyst C's (MODEL, 1 look)

- P-GONE's 15 names were alive through the whole 2-year block. Y1-Y4 move the pull date by 6 weeks; they say
  nothing about the names missing before 2026-11-17.
- The attrition rate behind D6 rests on 5 events. Exact Poisson 95% range for 5 events is 1.6 to 11.7, so C's
  0.34% of liquid names a quarter is **0.11% to 0.79%**, and the missing share at the far end is **0.8% to
  5.6%** (C: 2.4%). The fixed cohort of 2026-10-06 gives less: 2 of 1,122 names gone (0.18% in 57 sessions,
  range 0.02%..0.64%), 1.3% at the far end (0.2%..4.6%).
- Repeat-rate bias at the far end, outer edge: C wrote "at most −0.19 points (−2.6%)". With the upper attrition
  bound and the same rate gap (0 of 8 repeat rows, all ROKU) it is about **−0.45 points (−6% to −7%)**. With
  either 2-year rate set it stays under 0.5% of the rate. No version reaches the 10% "material" line, and none
  closes the 0.25 tier gap.
- **Event mornings, the part the Live tier never saw** (2-year history bars, P-GONE names): 24 overnight gaps
  of 10% or more, 11 of them inside E(s). Each name's single largest gap was eligible for 7 names (AES, DNB,
  IRDM, KVUE, ROKU, TECH, WBD); all 7 were on the gap top 50 and 1 was a mover (14%; kept names 17.5%). Over
  all their gap-list mornings the later-gone names hit more, not less: 25 of 77 (32.5%; leave-one-name-out
  31.0%..34.3%; 10 of 14 names above the kept rate). PREREG's "buy-out morning = false alarm" mechanism has no
  support. 8 of the 15 names' largest gaps fell outside E(s) (which floor excluded them was not checked).
- Y3 (the one firm non-mechanical-looking row) is arithmetic, as analyst B says: recall of the gap list
  changes by +0.058 points (t 1.58); the rest of the +0.93% is the pool being 0.6% larger.

### F6. Smaller checks

- **Is TRUE really the true universe?** Yes for what can be checked: of the names on the stored Live universe
  lists, 61 lack a bar on some session (198 name-sessions) and 1 never has a bar; none of the never-a-bar names
  is off today's list. Dead names were not lost to purged bars. (The stored list is shorter than the "asked" count, by 29
  names on the one session I compared; that part was not checked.)
- **Y3 block t:** 4.41 with my block rule against B's 4.78. No class changes.
- **L6 / L4 / L5:** one ROKU morning, as A, B and C all say. Agreed.

## 2. Standing Move Hunt conclusions in KNOWLEDGE: what moves

| KNOWLEDGE line | standing number | bend measured here | change |
|---|---|---|---|
| 2026-12-30 "Survivorship can understate a Move Hunt rate: names later gone ... 9.64% vs 5.75% ... (1.80 vs 1.54)" | ratio 1.68 against 1.50 | dead names 1.02; under-$5 fallers 1.86; Live bias −0.004 | **rewrite** (F3, F4): not survivorship, no understatement shown |
| 2026-12-27 "Bar packs ... treat that tier as survivor-biased" | no size | $95M+: 0.09% of names at 0-3 months, rates bend under 0.4% of the rate; hole before 2026-10-06 projected 0.2%..5.6% of liquid names | **keep the label, add the size and the floor caveat** (F1, F5) |
| 2026-12-30 "Repeat movers are real ... ratio 1.54 on 2-year history bars, 1.80 on Live session bars" | 1.54 / 1.80 | −0.0001 (2-year, visible names) / −0.004 (Live) | none (under 0.3%) |
| 2026-12-30 "... not a 09:50 ranker feature"; recall@50 gains −0.03 / −0.19 / +0.80 | points of recall | +0.04 points (Live, one morning), +0.02 (2-year, t 0.41) | none |
| "A simple 09:50 score finds 23% of the day's biggest movers in 50 names" (movehunt_1127) | 23% | +0.04 points on 23.8% | none |
| "WHO moves is visible at 09:50: ... wide 09:30-09:50 range (~4x), gap ..." (movehunt_1209) | lifts about 4x | opening-range lift +0.27%, gap lift +0.35% (Live), +0.93% (2-year, arithmetic) | none |
| 2026-12-30 boosted trees +1.25 / noon list +6.67 points recall@50 | paired differences | not re-scored; same floor ($75M), so the same under-1% bend is the fair expectation | none expected; not measured |
| Broad-universe spread at 09:51 (21-23 bp; 37-39% fail the gate) | $75M+ universe | dead names above $95M quote tighter (5.7 bp); below $95M like their peers (18.8 against 20.7 bp) | none |

Nothing above $75-95M a day moves. **No standing KNOWLEDGE line uses 2-year history bars with a floor under
$75M for a who-moves rate**, so F1 changes no standing number; it is a warning for the next study that does
(Explorer E-B29, any wide-universe Move Hunt work on the 2-year tier).

## 3. Still unmeasured

1. The 2-year tier's real hole: names gone before 2026-11-17 that traded only before 2026-10-06. In no pack.
2. Any who-moves rate on 2-year history bars below the $75M floor, where F1 says the dead names matter most.
3. Death-event mornings on a true universe (0 in the Live window above $95M).
4. Distances beyond 3 months on the true tier; and whether the list lags deaths (no liquid name that traded in
   the last 38 sessions is off the list: lag or chance, not resolvable with 5 events).
5. Borrow / shortability and the live setups' own stops for dead names; the gate here assumes a quarter-ATR stop.
6. Why each name left (no news source read); BIPC / BEPC may be undetected renames.
7. Recall and lifts in the wide universe (only the mover rate and base rate were rebuilt there; the frozen
   score was fitted above $75M).
8. F1 and F2 are POST-HOC on sessions already scored; 14 names. PREREG section 10's forward check should carry
   a $5M-floor row if the owner of that check agrees; I changed no pre-registration.

## 4. Verdict on the analysts

- **A:** numbers right. "FIRM-NONE" for L2 / L3 / L7 / Y2 is the letter of the rule; A says so. Exact Holm
  confirms A's classes.
- **B:** numbers right; the arithmetic split of Y3 is right (my recall-only t 1.58 against B's 1.65). "Nothing
  says the 2-year tier is bent" holds only for names above $75M.
- **C:** numbers right. Two readings fail: "merely quiet" (F3: they fell under $5) and "names do not go out
  with a bang" (F1: 7 of 73 last-week rows are movers at a $5M floor). "At most −2.6%" should be about −6% to
  −7% at the outer edge (F5). "They were tradable" holds above $95M only (F2).

**Claims that survive:** the run is FAIL by the pre-registered line (5 dead names / 56 name-sessions); all 12
configuration numbers; above $95M a day and at 0-3 months survivorship bends every who-moves rate by under 0.4%
of the rate, with only the mechanical base-rate effect firm (−0.09% Live, −0.65% 2-year visible names); Y3 is
pool-size arithmetic; KH-04's "gone names repeat more" was not survivorship; survivorship does not explain the
1.80 against 1.54 tier gap; the dropped names above $95M were tradable; no standing KNOWLEDGE number changes.
**Claims that do not:** "FIRM-NONE" read as "no bias" or as "dead names behave like kept ones" (true only above
$95M; at a $5M floor 5.80% against 1.86%, day t 2.97); "the 98 gone names merely went quiet" (78 of 97 fell
under $5); "names do not go out with a bang" (7 of 73 at a $5M floor); "projected bias at most −2.6%" (outer
edge about −6% to −7%, still not material); KNOWLEDGE's "survivorship can understate a Move Hunt rate ... the
survivor-free tier shows the larger effect" as evidence of a survivor bias; any claim that the 2-year tier's
hole is measured.
