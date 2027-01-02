Educational only — not financial advice

# KH-20 Survivorship bend — ANALYST C: who the dropped names are, and the time profile

Run 2027-01-01-20 KH, lane H (Move Hunt). Independent analyst C, own code, written without reading A's or B's
files. **BAR STUDY** on **Live session bars** (2026-10-06..2026-12-31, 57 good sessions, 52 with repeat flags) and
**2-year history bars** (2025-04-07..2026-10-05, 373 good sessions). Not Live trades, not a 2-year backtest, not a
Session replay. The two tiers are never mixed in one number. No trade is formed and no R is shown, so no cost
model applies. Nothing before 09:50 ET is used except facts being read; movers are measured from 09:50 on.
Rule-change context: no Live rule affects a bar study; the bar tier changes at 2026-10-06.

**In plain words (failures first).**
1. **Too few dead names to measure a bias.** Only 5 liquid names that are gone from today's list were eligible
   in the 57 sessions (56 name-sessions of 64,754 = 0.09%; PREREG's FAIL line is 8 names / 100 name-sessions).
   Two names, KVUE and ROKU, are 42 of the 56. Everything below describes those 5 names.
2. **Direction, as far as it can be seen: the survivor-style universe OVERSTATES the repeat ratio by 0.004
   (1.773 against a true 1.769, 0.2% of the ratio), and that is not different from zero** (day t −1.10, 52
   sessions; the sign flips without the top 2 days). KH-04's lead said the opposite sign. Recall@50 moves by
   +0.04 points on ONE session (day t 1.00).
3. **KH-04's lead was not survivorship.** Its "gone" names (repeat ratio 1.68 against 1.50) reproduce exactly
   here, and 98 of the 111 are still listed today: they only went quiet and fell out of the stored packs. The 10
   that are really off the list repeat at a ratio of 1.02 (5.11% against 5.03%; 372 repeat rows).
4. **The dropped names are quiet, liquid, tradable large caps, not wild small ones.** Median ATR 1.6% against
   3.2% for the universe; spread at 09:50 about 6 bp (controls 16 bp); 54 of 56 name-sessions pass the 30 bp gate.
5. **The hole does grow with distance, slowly:** about 0.11 points of the eligible names per 21 sessions
   (0.34% a quarter, t 10.3, 5.7 after allowing for runs), so roughly 2.4% at the far end of the 2-year tier.
   MODEL (not a measurement): that moves the repeat rate by at most 0.19 points of about 7.3 (2.6%).

Configurations scored by C: **L3 and L6** (pre-registered, own-code recompute; not new), **L1 and L5**
(A's and B's rows, recomputed only because D4 needs their d(s)), **6 descriptive looks D1-D6**, and **1 POST-HOC
look PH-C1** (quote sample for the spread gate; not in PREREG). Nothing else was scored. Alpaca requests by C:
168 (GET, SIP quotes only, under 60 a minute; no bars). MarcoFlow: 0. Locked block: not opened (earliest date
read 2025-03-03; quotes only 2026-10-06..2026-11-06).

## 1. Own-code recompute of L3 and L6 (and L1, L5 for D4)

The survivor-style universe was rebuilt here from the raw facts and own moves in `universe_live.parquet`
(catalogue, percentiles, repeat flags, frozen score, top-50 lists) and compared with the builder's columns:
**0 mismatches** in movers, repeat flags, repeat counts and all three top-50 lists on 64,754 (TRUE) and 64,698
(S-LIST) rows; score differs by at most 3e-15. The same function gives the put-back variants.

d(s) = rate on TRUE − rate on S-LIST, per session. Dropped set behind every row: **5 entities / 56 eligible
name-sessions** (45 in the repeat-scored sessions), on 24 of 57 sessions, none after 2026-11-06.

| | L1 base rate (%) | **L3 repeat ratio (PRIMARY)** | L5 gap lift | L6 recall@50 (%) |
|---|---|---|---|---|
| sessions | 57 | 52 | 57 | 57 |
| name-sessions TRUE / S-LIST | 64,754 / 64,698 | 59,144 / 59,099 (repeat-flag rows 9,531 / 9,523) | 64,754 / 64,698 | 64,754 / 64,698 |
| mean rate, TRUE | 4.0961 | 1.7691 | 3.632 | 23.800 |
| mean rate, S-LIST | 4.0996 | 1.7729 | 3.619 | 23.762 |
| **mean d** | **−0.0035** | **−0.0038** | **+0.0126** | **+0.037** |
| relative bias (d / S-LIST rate) | −0.09% | −0.22% | +0.35% | +0.16% |
| day-clustered t | −5.91 | −1.10 | 1.44 | 1.00 |
| raw two-sided p | < 0.0001 | 0.28 | 0.16 | 0.32 |
| mean d w/o best day | −0.0034 | −0.0013 | +0.0039 | 0.000 |
| mean d w/o top 2 days | −0.0032 | **+0.0011 (sign flips)** | +0.0035 | 0.000 |
| best day, share of the sum of d | 2026-10-19, 6% | 2026-11-04, 66% | 2026-11-02, 70% | 2026-11-02, 100% |
| sessions with d = 0 | 58% (33) | 62% (32) | 60% (34) | 98% (56) |
| t on 5-session block means | −2.58 (12 blocks) | −1.23 (11) | 1.27 (12) | 1.00 (12) |
| mean d with one name put back (range over the 5) | −0.0035..−0.0021 | −0.0041..−0.0013 | +0.0024..+0.0126 | 0.000..+0.037 |
| mean d ± 2 s.e. | −0.0047..−0.0023 | −0.0108..+0.0031 | −0.005..+0.030 | −0.037..+0.112 |
| ± 3% band of the S-LIST rate | ± 0.123 | ± 0.053 | ± 0.109 | ± 0.713 |
| **class (PREREG section 7)** | FIRM-SMALL (mechanical) | **FIRM-NONE** | FIRM-NONE | FIRM-NONE |

- **L3 (primary).** TRUE 1.7691, survivor-style 1.7729: the survivor-style universe OVERSTATES the repeat ratio
  by 0.0038, 0.22% of the ratio. Not different from zero (t −1.10), and the sign is not stable (two days carry it;
  without them +0.0011). The band test holds: |relative bias| under 2% and the ± 2 s.e. range sits inside ± 3%.
  The A5 difference (repeat rate − base rate) beside it: TRUE 3.188 points (7.277% against 4.096%), S-LIST 3.206
  (7.298% against 4.100%).
- **L6.** The whole difference is one session, 2026-11-02: ROKU was in the score's top 50 and did move (rank 6
  down). Put ROKU back and d is exactly 0 on all 57 sessions.
- **L1** is the mechanical effect PREREG expected: 50 movers over slightly fewer names. Size −0.09% of the rate.
  Its t is large only because the same subtraction happens every day a dropped name is eligible.
- **L5.** 70% of the sum is the same ROKU morning (a 1.13 ATR gap that did move). Without ROKU +0.0024.
- Holm: C holds 4 of the 12 p-values. L1 passes at the strictest multiplier (x 12); L3, L5, L6 have raw p above
  0.05, so no multiplier makes them firm; they are classed by the band test. A and B own the final classes.
- **PREREG verdict input:** 5 entities / 56 name-sessions is below the FAIL line (8 / 100). By PREREG section 7
  that reads FAIL ("too few dead names at this distance"), whatever the classes above. The FIRM-NONE rows say the
  band is tight, not that dead names behave like kept names: 5 names cannot show that.
- Tolerance check against A (L3, 0.002 ratio) and B (L6, 0.02 points): not done by C; A's and B's files were not
  read. C's per-session values are in `analyst_c/per_session_live.csv` for the writer or skeptic to compare.

## 2. D1 — who the dropped names are

**Per session (Live session bars, 57 sessions; pack = about 5,030 names, E(s) = about 1,136 liquid names).**

| reason a rebuild today would not carry it | names in the pack, mean a session (range) | names in E(s), mean a session (range) | distinct names in Live packs / ever eligible |
|---|---|---|---|
| **off the list (dead; S-LIST drops these)** | 10.6 (0-23; 22 on 10-06, 0 from 12-28) | **0.98 (0-3; 24 sessions with any)** | 36 / **5** |
| rename carried (kept in every universe) | 4.2 (0-9) | 0.47 (0-2) | 13 / 2 (BKH, MSGS) |
| inactive on the list | 0.5 (0-1) | 0 | 1 / 0 |
| exchange code not in the major set | 6.1 (2-11) | 1.09 (1-2) | 15 / 2 (ET, DDS) |
| active but not tradable | 0.6 (0-3) | 0 | 4 / 0 |
| partnership flag | 7.8 (4-29) | 4.1 (3-5) | 30 / 5 (AGQ, EPD, GS, UGL, KOLD) |

The last three rows are S-REBUILD only and are not dead names: they trade today.

**The 36 off-list names in the Live packs, by type guess from bars only:** 24 other, 6 distress (last price
under $5 or down 50%+), 6 pinned (last-10-session true range at most 0.5% of price: the buy-out pattern).
Why each is gone is not knowable from bars; the type guess is the only evidence, and no news source was read.

**The 5 that were ever liquid enough to count (the whole S-LIST dropped set):**

| name | eligible sessions | dates | price | ADV20 ($M) | ATR % (first / middle / last eligible day) | movers | repeat-flag days | in top 50 by score / opening range / gap | type guess | last pack, sessions before 12-31 |
|---|---|---|---|---|---|---|---|---|---|---|
| ROKU | 23 | 10-06..11-06 | 155 | 289 | 1.15 / 1.29 / 1.69 | 2 (1 up, 1 down) | 8 | 2 / 3 / 2 | other | 11-06, 33 |
| KVUE | 19 | 10-06..10-30 | 19 | 359 | 1.69 / 1.71 / 1.99 | 1 (down) | 0 | 0 / 0 / 0 | other | 10-30, 38 |
| VRNS | 12 | 10-19..11-03 | 49 | 217 | 3.77 / 2.70 / 1.17 | 0 | 0 | 0 / 0 / 0 | pinned | 11-03, 36 |
| INDV | 1 | 11-02 | 35 | 100 | 3.81 | 0 | 0 | 0 / 0 / 0 | other | 11-02, 37 |
| VAL | 1 | 10-07 | 82 | 106 | 3.21 | 0 | 0 | 0 / 0 / 0 | other | 11-30, 19 |

- They are **quiet large caps**: median ATR 1.62% against 3.25% for all eligible names (mean ATR percentile
  0.16); median ADV20 $305M against $267M. ROKU and KVUE sit just above the 1% ATR floor the whole time. VRNS
  shows the pin: ATR falls from 3.8% to 1.2% in 12 sessions, then it drops out of eligibility.
- **No distress name is among the liquid ones.** The 6 distress names trade $0.3M-$51M a day and never reach
  the $95M floor. PREREG's "wild before they go" mechanism has no case in E(s) at this distance.
- Mean percentile of the opening range 0.46 and of the gap 0.39: the dropped names are, if anything, below the
  middle of the list on the facts the score uses.

**Could we even trade them? Liquidity part of a live-style gate, from bars (36 off-list names):**

| gate (config/default.yaml values, read only) | pass, of 36 |
|---|---|
| price >= $5 | 34 |
| price >= $5 and median daily dollar volume >= $1M (extended tier) | 19 |
| price >= $5 and >= $5M (core tier) | 13 |
| this study's floor ($95M ADV20, ATR >= 1%, price >= $5) on at least one session | **5** |

Median daily dollar volume of the 36: $1.5M, against $8.9M for all names in the Live packs. Two thirds of the
dead names fail the core liquidity gate; a survivor-free list adds mostly names the live system would skip.

**PH-C1, POST-HOC (1 look, not in PREREG): spread gate at 09:50.** Alpaca SIP quotes sample, 09:49:30-09:50:30
ET, median quoted spread, for the 56 dropped name-sessions and 112 controls (2 kept names a row, nearest ADV20,
same session). Gate = spread <= 30 bp AND spread <= 25% of the stop distance; the stop distance is taken as
KH-04's 1R = 0.25 x ATR14 (an assumption: each live setup has its own stop). All 168 rows returned quotes.

| | rows (names, sessions) | median spread | mean | 90th pct | spread / stop, median | pass 30 bp | pass both |
|---|---|---|---|---|---|---|---|
| dropped names | 56 (5, 24) | **5.7 bp** | 7.7 bp | 11.5 bp | 0.14 | **54 (96%)** | 43 (77%) |
| kept controls, same days and size | 112 (100, 24) | 15.6 bp | 20.1 bp | 39.0 bp | 0.18 | 88 (79%) | 67 (60%) |

By name: KVUE 19 of 19 pass both (5.3 bp), VRNS 12 of 12 (2.0 bp), ROKU 23 of 23 pass 30 bp and 12 of 23 pass
both (8.3 bp, but its low ATR makes the spread 25% of a quarter-ATR stop), INDV 0 of 1 (55 bp), VAL 0 of 1
(48 bp). **Yes: the dropped liquid names were names we could trade, with tighter quotes than their peers.** One
sample minute a row; no fill is modelled.

## 3. D2 — time slope of the hole

Dropped share against the distance to the list date (good sessions before 2026-12-31), Live session bars,
57 sessions. Newey-West (10 lags) t is shown because neighbouring sessions share the same names.

| share of | mean | slope per 21 sessions | t | t, Newey-West | far third (mean 47 sessions back) | middle (28) | near third (9) |
|---|---|---|---|---|---|---|---|
| **eligible names E(s)** | 0.087% | **+0.114 points** | 10.3 | 5.7 | 0.226% (2.5 names) | 0.036% (0.4) | 0.000% (0) |
| all names in the pack | 0.214% | **+0.184 points** | 43.7 | 27.6 | 0.392% (18.9 names) | 0.197% (10.0) | 0.054% (2.8) |

- The hole grows with distance: about **0.34% of liquid names a quarter** (0.55% of all pack names). PREREG's
  arithmetic prior was 0.3% a quarter. A through-origin fit gives 0.078 points per 21 sessions (0.23% a quarter).
- The curve is a step more than a line: no liquid name that traded in the last 38 sessions is off the list yet.
  Names leave the list weeks after they stop trading (ROKU's last pack is 11-06, yet it was still on the list at
  the 2-year pull of 11-17), so the near end understates and a later snapshot would show more.
- 2-year tier, visible part only (P-GONE removed names, 373 sessions): share of E(s) 0.62% on average, slope
  +0.017 points per 21 sessions (t 18.0, Newey-West 8.5). This is NOT an attrition curve: all 15 names died in
  the same 6 weeks after the pull, so the slope only says when they happened to be liquid.

## 4. D3 — dropped names' share of each list, and their rates (Live session bars)

| list (TRUE universe) | rows | dropped rows | dropped share | ratio to their share of E(s) |
|---|---|---|---|---|
| eligible names E(s), 57 sessions | 64,754 | 56 | 0.086% | 1.00 |
| TRUE catalogue (movers) | 2,648 | 3 | 0.113% | 1.31 |
| top 50 by the 09:50 score | 2,850 | 2 | 0.070% | 0.81 |
| top 50 by opening range | 2,850 | 3 | 0.105% | 1.22 |
| top 50 by gap | 2,850 | 2 | 0.070% | 0.81 |
| eligible names, 52 repeat-scored sessions | 59,144 | 45 | 0.076% | 1.00 |
| repeat-flag names (REP5) | 9,531 | 8 | 0.084% | 1.10 |

Every share is within 1 row of the dropped names' share of E(s). All 8 flag-days, 2 of 3 movers and all 7
top-50 entries are ROKU.

Pooled rates, the KH-04 PH6 cut on Live session bars:

| | rows (names, sessions) | movers | mover rate | repeat-flag rows | repeat rate | ratio |
|---|---|---|---|---|---|---|
| dropped, all 57 sessions | 56 (5, 24) | 3 | 5.36% | 8 | 0.00% (0 of 8) | 0.00 |
| kept, all 57 sessions | 64,698 (1,517, 57) | 2,645 | 4.09% | 9,916 | 7.30% | 1.79 |
| kept, the same 24 sessions | 27,103 (1,386, 24) | 1,095 | 4.04% | 3,947 | 6.21% | 1.54 |
| dropped, 52 repeat-scored sessions | 45 (4, 19) | 3 | 6.67% | 8 | 0.00% | 0.00 |
| kept, 52 repeat-scored sessions | 59,099 (1,507, 52) | 2,411 | 4.08% | 9,523 | 7.27% | 1.78 |

Per-session difference, dropped minus kept (sessions with a dropped name):

| rate | sessions | mean difference | day t | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|
| mover rate | 24 | +0.13 points | 0.05 | −1.17 | −2.56 | 982% (one day is the whole sum) |
| repeat rate (sessions with a dropped repeat-flag name) | 8 | −6.13 points | −8.49 | −5.65 | −5.24 | 19% |
| share carrying a repeat flag | 19 | +8.9 points | 1.03 | +4.6 | −0.1 | 51% |
| share in the top 50 by score | 24 | −1.65 points | −0.85 | −1.52 | −1.38 | 12% |

- **Mover rate: no difference** (3 movers in 56 rows; t 0.05).
- **Repeat rate: 0 of 8, and all 8 are one name (ROKU).** The t of −8.5 is an artefact of eight zeros from one
  stock on neighbouring days; the real sample is 1 name. It is the whole reason L3 leans negative.

## 5. D4 — does the bias grow with distance?

Mean d in date thirds of each configuration's scored sessions (far = early dates):

| config | far third (dates; sessions; dropped name-sessions) | middle | near third | slope of d per 21 sessions of distance (t; Newey-West t) |
|---|---|---|---|---|
| L1 base rate | **−0.0092** (10-06..10-30; 19; 48), t −20.8 | −0.0014 (11-02..11-30; 19; 8), t −2.2 | 0 (12-01..12-31; 19; 0) | −0.0047 (−10.6; −5.8) |
| L3 repeat ratio | −0.0113 (10-13..11-05; 18; 44), t −1.13 | +0.0002 (11-06..12-03; 17; 1), t 0.21 | 0 (12-04..12-31; 17; 0) | −0.0030 (−0.62; −0.67) |
| L5 gap lift | +0.0098 (19; 48), t 6.9 | +0.0279 (19; 8), t 1.06 | 0 (19; 0) | +0.0105 (0.94; 1.35) |
| L6 recall@50 | 0.000 (19; 48) | +0.112 (19; 8), t 1.00 | 0 (19; 0) | +0.026 (0.54; 0.90) |

- Only the mechanical base-rate effect grows cleanly with distance, in step with the dropped share: at the far
  end it is −0.23% of the rate.
- The repeat ratio is −0.011 in the far third (0.8% of that third's ratio of 1.47), t −1.13: no measurable slope.
- The near third is exactly zero for every rate because TRUE and S-LIST are the same rows there.
- L5's far-third t of 6.9 is 18 small same-sign values from the same 2-3 names (mean +0.010 on a lift of 4.19,
  0.23%); it is not evidence of a material gap-lift bias.

## 6. D5 — 2-year history bars: the visible later-gone names

**P-GONE removed names (15 entities: 12 off the list, 3 inactive) against kept names, 373 sessions, pooled:**

| | rows (names) | movers | mover rate | share with a repeat flag | repeat-flag rows | repeat rate | ratio |
|---|---|---|---|---|---|---|---|
| removed (later gone) | 2,481 (15) | 132 | 5.32% | 21.8% | 541 | 6.28% | 1.18 |
| kept | 402,971 (1,949) | 16,865 | 4.19% | 17.1% | 68,712 | 6.37% | 1.52 |
| removed, off the list only | 2,359 (12) | 128 | 5.43% | 22.3% | 525 | 6.29% | 1.16 |
| removed, inactive only | 122 (3) | 4 | 3.28% | 13.1% | 16 | 6.25% | 1.91 |

Per-session difference, removed minus kept: mover rate **+1.11 points** (373 sessions, day t 2.45, w/o best day
+1.01, w/o top 2 +0.93, best-day share 9%); repeat rate +0.64 points (307 sessions, t 0.51, w/o top 2 +0.02).
By entity the mover-rate gap is weak: 7 of 15 names are above the kept rate, entity-level t 0.79, and the
pooled rate runs 4.66%-5.73% when one name is left out (WBD 32 movers in 334 rows, PSKY 19 in 194). Repeat
ratio of the removed names 1.07-1.30 leaving one out: **below** the kept names' 1.52 every time.
Four of these 15 (KVUE, ROKU, VRNS, VAL) are the Live block's dropped names too, so D3 and D5 are not
independent samples.

**KH-04's "gone from the last 20 packs" names, split by today's list status.** The KH-04 PH6 numbers reproduce
exactly on its DEV sessions (2025-04-07..2026-05-21, 280 sessions): gone names 9.64% of repeat rows are movers
against a 5.75% base (ratio 1.68; 1,431 repeat rows, 6,621 rows, 111 names); still there 6.36% / 4.24% (1.50).

| group (DEV, 280 sessions) | names | rows | mover rate | repeat-flag rows | repeat rate | ratio |
|---|---|---|---|---|---|---|
| **merely quiet: still listed and active today** | **98** | 4,749 | 6.09% | 1,043 | **11.31%** | **1.86** |
| dead: off today's list | 10 | 1,750 | 5.03% | 372 | **5.11%** | **1.02** |
| inactive on today's list | 3 | 122 | 3.28% | 16 | 6.25% | 1.91 |
| still in the last 20 packs | 1,741 | 289,742 | 4.24% | 49,983 | 6.36% | 1.50 |

Same cut on all 373 sessions: merely quiet 110 names, 10.71% / 5.60% (1.91; 1,195 repeat rows); dead 10 names,
6.55% / 5.51% (1.19; 504); still there 6.29% / 4.16% (1.51). Per-session mover-rate difference against the
names still there, 373 sessions: quiet +1.55 points (t 3.81, w/o top 2 +1.33), dead +1.30 (t 2.66, w/o top 2
+1.11); on DEV: quiet +2.35 (t 4.75), dead +0.66 (t 1.30).

**Reading.** KH-04's "names later gone repeat more" is real, but 88% of those names are alive. They are names
that were hot for a while, then cooled below the pack's volatility screen. That is a statement about the pack
screen, not about delisting. The truly dead names repeat no more than their own base rate.

**Mover rate by good sessions before the name's last pack appearance (2-year history bars, 373 sessions):**

| group | 0-5 sessions before the last pack | 6-20 | 21+ |
|---|---|---|---|
| P-GONE removed | 0.00% (0 of 54 rows, 9 names) | 4.55% (5 of 110, 10 names) | 5.48% (127 of 2,317, 14 names) |
| gone from the last 20 packs, dead | 0.00% (0 of 42, 7 names) | 4.55% (4 of 88, 8) | 5.66% (118 of 2,085, 9) |
| gone from the last 20 packs, merely quiet | 0.00% (0 of 72, 19 names) | 0.99% (2 of 202, 26) | 5.84% (325 of 5,564, 100) |
| kept names, the same sessions | 3.9%-4.0% | 3.8%-4.0% | 4.16% |

Names do not go out with a bang inside E(s): in their last week in the packs none of them is a top-50 mover
(0 of 126 distinct rows against about 4% expected; the dead rows are part of the P-GONE rows). The extra moving happens a month or more before. The packs are a
volatility screen, so a name's last pack is by construction a quiet day; this is partly that screen.

## 7. D6 — MODEL, not a measurement: projected bias on the 2-year tier

Missing share at a distance = D2 slope x distance. Projected bias (TRUE − survivor-style) of a pooled rate =
missing share x (rate of dropped names − rate of kept names); for the repeat rate the missing share is scaled
by how much more often dropped names carry a flag. R1 also has the mechanical part (50 movers over fewer names),
shown instead of the composition part because the catalogue always holds 50 names. Slope used: OLS, 0.114 points
per 21 sessions (the through-origin slope and PREREG's 0.3% a quarter give 70-90% of these; all in `model.csv`).

| distance from the list date | missing share of E(s) | R1 base rate, mechanical (points; of about 4.1) | R2 repeat rate with Live dropped-name rates (0 of 8 against 7.27%) | R2 with P-GONE removed-name rates (6.28% against 6.37%) | R2 with dead "gone" names' rates (6.55% against 6.29%) |
|---|---|---|---|---|---|
| 3 months | 0.34% | −0.014 | −0.027 points (−0.4%) | −0.0004 (−0.01%) | +0.001 (+0.02%) |
| 9 months | 1.03% | −0.042 | −0.082 (−1.1%) | −0.001 (−0.02%) | +0.004 (+0.06%) |
| 15 months | 1.71% | −0.070 | −0.137 (−1.9%) | −0.002 (−0.03%) | +0.006 (+0.10%) |
| 21 months | 2.40% | −0.098 | **−0.192 (−2.6%)** | −0.003 (−0.04%) | +0.008 (+0.13%) |

- The largest projection (−2.6% of the repeat rate at 21 months) rests on 8 rows of one stock and should be
  read as the outer edge, not an estimate. With either 2-year rate set the projected bias is under 0.2% of the
  rate at every distance.
- Projected repeat ratio at 21 months: −0.005 to +0.039 on about 1.5 (mechanical base rate included).
- So the model agrees with PREREG's prior: **survivorship of this size cannot explain the gap between the
  tiers in KH-04** (ratio 1.54 on 2-year history bars against 1.80 on Live session bars; TRUE here 1.77).
- What the model cannot see: names that died before the 2-year pull and traded only before 2026-10-06 (in no
  pack), and whether older dead names were wilder than these. Lifts and recall are not projected.

## 8. What surprised me

1. **The sign.** The prior (and KH-04's lead) said survivors understate the repeat ratio. On the only true
   universe we hold, the survivor-style number is a hair HIGHER, not lower, and indistinguishable from equal.
2. **KH-04's "gone" names are 88% alive.** The 1.68 was a pack-screen effect; the dead names' ratio is 1.02.
3. **The dead liquid names are the calm ones.** Half the universe's ATR, a third of its spread. No distress name
   clears the $95M floor. The "wild before they go" story has no case among names we would trade.
4. **Zero movers in the last week before a name leaves the packs** (0 of 126 rows).
5. **One stock (ROKU) is every repeat flag, every top-50 entry and two of the three movers** in the dropped set.

## 9. Limits

- 5 names. Every Live number here is a description of KVUE, ROKU, VRNS, INDV and VAL over 5 weeks.
- 0-3 months of distance only; the list lag hides recent deaths (section 3).
- The rename rule is the builder's strict one (BUILD.md section 5); with the literal rule S-LIST drops nothing.
- D5's names were all alive at the 2-year pull, so their rows are months or years before they left.
- The type guess is from bars; reasons for leaving were not looked up.
- PH-C1 is post-hoc, one quote minute a row, and assumes a quarter-ATR stop.
- No fresh holdout: these sessions were already scored by KH-04 (PREREG point 6).

## 10. Files

- Code: `code/analyst_c_main.py` (L1/L3/L5/L6 recompute, D1-D6), `code/analyst_c_extra.py` (entity-level
  robustness, ATR comparison, the L6 session), `code/analyst_c_quotes.py` (PH-C1).
  Run with `/home/user/kh20-scratch/venv/bin/python`; the quote script needs Alpaca keys in the environment.
- `analyst_c/dropped_names.csv` — 99 symbols seen in a Live pack that a rebuild would not carry or carries under
  a new symbol: reason, type guess, price, dollar volume, gate flags, eligible sessions, list entries.
- `analyst_c/time_profile.csv` — per session, both tiers: dropped names and shares in the pack and in E(s).
- `analyst_c/model.csv` — D6, 3 slopes x 4 distances x 3 rate sets (36 rows, all labelled MODEL).
- `analyst_c/per_session_live.csv` — R1-R6 on TRUE and S-LIST, d(s), dropped names, per session.
- `analyst_c/d1_per_session.csv`, `analyst_c/d4_bias_by_third.csv`, `analyst_c/results.json` (every number
  above), `analyst_c/extra.json`, `analyst_c/ph_c1_quotes.csv`, `analyst_c/ph_c1_quotes.json`.
