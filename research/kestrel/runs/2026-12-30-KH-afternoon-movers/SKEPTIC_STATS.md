Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — SKEPTIC (statistics)

Written 2026-12-30 (late evening ET, market closed) by the adversarial statistics skeptic, after the single holdout
run. **Source of every number: a bar study.** DEV-score = 2-year history bars, 2025-09-09..2026-05-21, 175 sessions
(rankers fitted on DEV-fit, 100 sessions). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions (88 on 2-year history
bars + 53 on Live session bars; rankers fitted on all 280 DEV sessions). Not Live trades, not a 2-year backtest.
No R is quoted except the direction cell (engine "KH-04 bar-return event study", 12:01 entry, 1R = 0.25 x ATR14,
before costs; top-50 round-trip costs from HOLDOUT.md: 0.043R LR8, 0.091R LR8-strict, 0.210R at the quote).
Alpaca requests: 0. No data dated 2024-11-01..2025-02-28 was read. Nothing was committed or pushed; no setup,
config, rule or account was touched.

Code: `code/skeptic_stats_common.py`, `skeptic_stats_1_rebuild.py`, `skeptic_stats_2_baseline.py`,
`skeptic_stats_3_regime_names.py` (own code; nothing imported from the analysts or the freeze script).
Tables: `skeptic_stats/`. Every row that is not a plain rebuild of a frozen cell is **post-hoc**: labelled, counted
(section 8), not a finalist. A post-hoc row can lower a wording; it cannot lift a verdict.

## In plain words (what broke first)

1. **"More than this morning's movers" does not survive a properly fitted baseline.** The registered "already
   moving" baseline was ONE fact, unfitted (the 09:30-11:59 range). Give the baseline the same treatment as the
   ranker (the nine 09:50 facts + today's range in four forms, fitted the same way) and the 12:00 ranker adds
   **−0.20 points on DEV (t −0.6) and +0.78 on the HOLDOUT (t 2.5 / 2.6, below the 3.2 a surprise needs)**. Eight
   of the twelve noon facts (volume against the name's norm, where the price sits) add under one point.
   The 12:00 list is "the 09:50 facts + how much the name has ranged today". Volatility clusters inside the day
   (mechanism M2); the "volume marks information still being worked" story (M1) is not supported.
2. **About half of the headline gain is not about this afternoon at all.** Today's 12:00 top 50 also beats the
   09:50 list on the NEXT session's afternoon movers: +3.10 points on the HOLDOUT (11.9% vs 8.8%, t 6.3 / 7.8), +1.95
   on DEV (t 4.1). The noon facts partly mark names in a multi-day move whose 14-day ATR has not caught up (the
   stale-ATR trap), which also explains why the gain nearly vanishes on the % label (A4).
3. **The % label condition (W5) is met on sign only.** A4 on the HOLDOUT: +1.13, but the median session is 0.00,
   67 sessions up / 49 down (sign test p 0.11), block-bootstrap interval −0.00..+1.93, five sessions are 50% of
   it, and on the 2-year history tier it is +0.60 (t 0.9). Literally "> 0", so W5 stands; as evidence it is weak.
4. **Fresh names (W6): the miss is a real miss.** A5 +1.31 (t 2.02 / 1.95; bar 2.04). Without 2026-06-09 it is
   +0.84 (t 1.86 / 1.84); without June 2026 +0.74 (t 1.47 / 1.41, 120 sessions); without its 10 best sessions
   +0.19. DEV: +0.52 (t 0.94), negative without its 5 best sessions. Against the fitted range baseline the 12:00
   ranker is no better on fresh names (HOLDOUT +0.16, t 0.4; DEV −1.04, t −3.2).
5. **The holdout bar (2.04) is looser than it reads.** sqrt(2 ln 8) lets a single test through at one-sided
   p 0.021; eight tests at that level is a family error of about 15%, not 5% (Bonferroni: 2.50). No verdict
   changes: A1, A2, A3 clear 2.50 and every stricter bar; A5 fails both; A4 carries no t condition.
6. **What held: the primary, exactly.** My own target, percentiles, fits, ranking and matching reproduce every
   gated cell to 5e-6. A1 = +6.67 points on the HOLDOUT. Its t is 9.2 to 9.8 once runs of similar sessions are
   allowed for (lags 5 / 10 / 20, block bootstrap), 7.7 when the same names coming back is allowed for too
   (two-way session + name). Every month of both blocks is positive (16 of 16), both halves, every weekday,
   every third of busy / quiet mornings, with the 100 most-listed names removed (+6.34).
7. **Direction: nothing, confirmed.** B1 rebuilt from prices: −0.0027 ATR (−0.011R before costs), n 7,040,
   t −0.42 / −0.51, bootstrap interval −0.014..+0.007 ATR: a lean of 0.05 ATR is ruled out. I scored no further
   direction cut.

**Verdict I support:** WHO = **PROMISING — "carried names only"** (the literal mapping is right), with one
correction to the wording of HOLDOUT.md: strike "it is more than this morning's movers" and say "the 12:00 list
is the 09:50 facts plus today's range; W4 holds only against an unfitted one-fact baseline". WHICH WAY = FAIL.
TRADE = FAIL. Nothing here is a setup, a gate, a tilt or a switch.

## 1. Rebuild with own code (`rebuild_rows.csv`, `rebuild_checks.json`, `per_session_*.csv`)

- Target from the afternoon move sizes (top 25 up + top 25 down, ties A-Z): 0 of 442,453 rows differ. Morning
  list, fresh / carried: 0 differ. % target: 15 DEV rows differ (ties), 0 on the HOLDOUT.
- Percentiles of all 21 facts: largest difference 0.0. Own logistic fit against the frozen weights: largest
  coefficient difference 8.5e-6.
- Per-session A1-A5 and B1 against `holdout/holdout_per_session.csv`: largest difference 5e-6 (print rounding).
  B1 hedged move rebuilt from entry / exit prices, beta and SPY; own pick of the 5 controls: n 7,040 (DEV 8,742),
  0 entries before 12:01.

| cell | block | value | median | w/o best | w/o top 2 | w/o top 5 | w/o top 10 | best-day share | day t | carry t (5 / 10 / 20 lags) | bootstrap t, 95% interval | up / down / flat |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1** | HOLDOUT | **+6.67** | +6.38 | +6.36 | +6.19 | +5.84 | +5.44 | 5% | 11.23 | 9.78 / 9.46 / 9.21 | 9.85, 5.24..7.89 | 117 / 13 / 11 |
| A1 | DEV | +7.01 | +6.12 | +6.75 | +6.51 | +6.17 | +5.74 | 4% | 11.47 | 11.89 / 12.32 / 15.43 | 12.24, 6.02..8.24 | 142 / 17 / 16 |
| A2 | HOLDOUT | +3.78 | +2.56 | +3.66 | +3.55 | +3.26 | +2.83 | 4% | 6.64 | 7.59 / 8.33 / 8.43 | 8.24, 2.85..4.62 | 93 / 28 / 20 |
| A2 | DEV | +2.01 | +2.17 | +1.80 | +1.60 | +1.26 | +0.88 | 11% | 3.45 | 3.23 / 3.24 / 3.21 | 3.18, 0.73..3.18 | 96 / 56 / 23 |
| A3 | HOLDOUT | +19.99 | +18.75 | +19.71 | +19.49 | +18.93 | +18.14 | 2% | 20.78 | 13.80 / 11.77 / 10.94 | 11.67, 16.96..23.74 | 138 / 2 / 1 |
| A4 % label | HOLDOUT | +1.13 | **0.00** | +0.98 | +0.87 | +0.59 | +0.17 | 14% (top 5: 50%) | 2.22 | 2.26 / 2.29 / 2.66 | 2.26, **−0.00**..1.93 | 67 / 49 / 25 |
| A4 % label | DEV | +1.30 | +2.38 | +1.22 | +1.14 | +0.91 | +0.61 | 7% | 3.02 | 2.70 / 2.79 / 3.08 | 2.85, 0.32..2.10 | 94 / 60 / 21 |
| A5 fresh | HOLDOUT | +1.31 | +2.08 | +0.84 | +0.75 | +0.52 | +0.19 | 36% (top 5: 62%) | 2.02 | 1.95 / 1.84 / 1.83 | 2.04, −0.16..2.39 | 71 / 45 / 25 |
| A5 fresh | DEV | +0.52 | 0.00 | +0.23 | +0.03 | −0.21 | −0.56 | 57% | 0.94 | 1.06 / 1.08 / 1.43 | 1.06, −0.43..1.53 | 67 / 67 / 41 |
| **B1** (ATR) | HOLDOUT | **−0.0027** | −0.0033 | n/a | n/a | n/a | n/a | n/a | −0.42 | −0.51 / −0.49 / −0.48 | −0.50, −0.014..+0.007 | 66 / 75 / 0 |
| B1 (ATR) | DEV | −0.0069 | −0.0065 | n/a | n/a | n/a | n/a | n/a | −0.89 | −0.92 / −0.83 / −0.86 | −0.88, −0.025..+0.006 | 79 / 96 / 0 |

Values in points of recall@50 (B1 in ATR). Bootstrap = moving blocks of 10 sessions, 4,000 draws. A1 pooled over
movers instead of per session: +6.64 (HOLDOUT), +6.87 (DEV). A1 without leveraged / inverse funds: +6.18 (carry t
9.99). By tier, HOLDOUT A1: 2-year history bars +6.06 (carry t 7.1, 71 up / 9 down), Live session bars +7.67
(7.4, 46 / 4). **A3's day t of 20.8 is about 1.8 times too big** (neighbouring sessions correlate 0.25): read 11-14.

## 2. Weak-baseline attack (`baseline_rows.csv`; all post-hoc)

Each baseline is fitted like the ranker (logistic, L2, C = 1.0, same rows, same target). Recall@50, points.

| the 12:00 ranker (21 facts) minus ... | DEV level | DEV effect (day t / carry t) | HOLDOUT level | HOLDOUT effect | w/o best | w/o top 2 | best-day share | day t / carry t |
|---|---|---|---|---|---|---|---|---|
| registered: morning range alone, unfitted (A2) | 28.65 | +2.01 (3.4 / 3.2) | 23.78 | +3.78 | +3.66 | +3.55 | 4% | 6.6 / 7.6 |
| S2: three ranges only (morning, last 60 min, last 30 min) | 30.56 | **+0.10 (0.2 / 0.2)** | 25.41 | +2.14 | +2.06 | +1.97 | 5% | 4.4 / 3.5 |
| S1: nine 09:50 facts + morning range | 27.52 | +3.13 (7.9 / 8.1) | 23.87 | +3.69 | +3.56 | +3.47 | 4% | 8.5 / 8.3 |
| **S3: nine 09:50 facts + four range facts** | 30.85 | **−0.20 (−0.6 / −0.6)** | 26.78 | **+0.78** | +0.69 | +0.61 | 13% | 2.5 / 2.6 |
| S4: everything except the three volume facts | 30.50 | +0.16 (0.8 / 0.7) | 27.06 | +0.50 | +0.42 | +0.37 | 17% | 2.2 / 2.1 |
| S6: the twelve noon facts alone (DA4) | 30.28 | +0.37 (1.3 / 1.2) | 26.63 | +0.93 | +0.88 | +0.83 | 6% | 3.0 / 3.4 |
| S7: KH-04's own frozen 09:50 weights (DA3) | 24.62 | +6.04 (9.5 / 9.7) | 21.05 | +6.50 | +6.19 | +6.03 | 5% | 10.9 / 8.9 |
| S5: size of the name's best morning-list move, unfitted | 26.32 | +4.33 (7.2 / 7.7) | 22.50 | +5.06 | +4.92 | +4.80 | 4% | 7.9 / 7.8 |
| S8: morning-list names by range, then the 09:50 score | 27.95 | +2.70 (4.5 / 4.7) | 23.59 | +3.97 | +3.85 | +3.73 | 4% | 6.8 / 6.6 |
| S9: the fixed tree setting on S3's 13 facts | 32.90 | **−2.25 (−6.5 / −5.5)** | 28.23 | −0.68 | −0.77 | −0.85 | n/a | −1.7 / −1.6 |
| S10: the fixed tree setting on all 21 facts | 32.86 | −2.20 (−6.8 / −6.2) | 28.43 | −0.87 | −0.96 | −1.03 | n/a | −2.0 / −2.4 |

Reading:
- **A1 is real against every 09:50 baseline**, including the toughest one available (S7: +6.50, carry t 8.9).
  It is not a weak-baseline artefact in that direction.
- **A2 is a strawman win.** The range part of A1 alone (S3 minus the 09:50 ranker) is +7.21 on DEV and +5.88 on
  the HOLDOUT (t 12.0 / 10.0): that is the whole of A1 on DEV and 88% of it on the HOLDOUT. What the other eight
  noon facts add on top: −0.20 / +0.78. With trees the same answer: 21 facts minus 13 facts = −0.04 (DEV), +0.19
  (HOLDOUT, t 0.9).
- **Where each gain sits** (extra movers found a session, carried + fresh). A1: 2.68 + 0.33 on the HOLDOUT (89%
  carried), 2.92 + 0.16 on DEV (95%). A2: −0.01 + 1.71 (HOLDOUT), −0.30 + 1.18 (DEV): the edge over the plain
  morning range is entirely in FRESH names and it comes from the nine 09:50 facts inside the ranker, not from
  noon information (against S3, fresh names: +0.16 HOLDOUT, −1.04 DEV).
- So the ranker is two known things glued together: today's range finds the carried movers (plain range 70%,
  ranker 70%, trees 74-75%), the 09:50 facts find a few fresh ones (14-17%).
- % label against S3: −0.66 on DEV (t −2.5), +1.13 on the HOLDOUT (t 4.1): the sign flips between blocks.
- The frozen logistic weights are not the best form of this list (the one fixed tree setting is 0.7 to 2.2
  points better). Not a learner comparison and not pursued (KH-21 / KM-08 own that); it only means the frozen
  weights should not be handed on as "the" 12:00 ranker.
- Literal W4 (A2 >= +1.0 with t >= 2.04, A3 >= +2.0, both > 0 on DEV) is met and stays met. The wording "more
  than this morning's movers" is not earned.

## 3. Carry, clustering, concentration (`name_concentration.csv`, `regime_rows.csv`; post-hoc)

- **Serial carry.** A1's per-session values barely correlate (lag-1 +0.12 HOLDOUT, −0.03 DEV). Carry t 9.2-9.8
  on the HOLDOUT whatever the lag; 11.9-15.4 on DEV. Use 9.2.
- **Same names coming back.** z of the pooled extra hits under "no difference": by session 8.2, by name 11.7,
  two-way 7.7 (DEV 8.9 / 13.0 / 8.3). 1,334 different names made the holdout list; the 20 most frequent are 6.2%
  of all movers and 7.8% of the ranker's hits; the 20 names that gain most are 13% of the positive extra hits.
  A1 with the 20 / 50 / 100 names most often in the top 50 removed: +6.36 / +6.31 / +6.34 (DEV +7.19 / +7.14 /
  +6.95). Not a few-name result.
- **List turnover.** 19% of today's top 50 were in yesterday's top 50 (09:50 list 20%, plain range 9%); 12% of
  today's afternoon movers were afternoon movers the session before (description of the target, not a test).
- **Few-day carry.** A1: best day 5%, top five days 15%, +5.44 without the ten best days. A2 the same shape.
  A4 and A5 are the few-day cells (section 1).

## 4. Regimes (`regime_rows.csv`; post-hoc, description)

| cut | A1 HOLDOUT | A1 DEV | A5 HOLDOUT | A5 DEV |
|---|---|---|---|---|
| by month (range) | +4.79..+9.98, 7 of 7 positive | +5.37..+8.19, 9 of 9 | −0.53..+4.58, 6 of 7 (June 2026 +4.58; the other six average +0.8) | −1.13..+2.15, 6 of 9 |
| first / second half | +6.39 / +6.94 | +6.87 / +7.16 | +1.70 / +0.93 | +0.28 / +0.76 |
| quiet / middle / busy mornings | +5.68 / +6.53 / +7.79 | +6.84 / +6.31 / +7.90 | +1.15 / +0.34 / +2.44 | +1.34 / +0.24 / −0.03 |
| few / some / many carried movers | +4.35 / +5.59 / **+10.06** | +6.09 / +6.08 / +8.88 | +0.68 / +0.22 / +3.03 | +2.17 / −0.50 / −0.13 |
| weekdays Mon..Fri | +6.3 / +7.3 / +6.5 / +7.2 / +6.0 | +6.0 / +6.6 / +5.9 / +7.6 / +9.0 | +0.8 / +2.1 / +1.4 / +1.4 / +0.6 | +1.0 / −0.1 / −0.4 / −0.8 / +3.1 |
| FOMC sessions | +2.16 (5 sessions, one day 63%, −0.75 w/o top 2) | +6.64 (6 sessions) | −1.54 | −2.92 |

- **A1 has no regime hole**, but it scales with how many morning movers carry over (HOLDOUT +4.3 on sessions with few,
  +10.1 with many; DEV +6.1 and +8.9): one more sign that it is a carried-names result.
- **FOMC afternoons.** On 4 of the 5 holdout FOMC sessions the 12:00 list found 8-10% of the afternoon movers
  (normal 27.6%) and A2 was exactly 0. The 6 DEV FOMC sessions were normal (30%). 11 sessions: no reading, and
  never a switch. It is the only place where the list visibly stops working.
- **April-2025 shock stretch** is in DEV-fit only; not scored. DA10 (weights refitted without it) is the check: +6.54.
- **By when the move starts** (HOLDOUT; DEV in brackets): moves decided 12:00-12:25 (30% of movers) A1 +8.55
  [+8.91], recall 34%; 12:30-13:55 +5.83 [+6.20], 28%; 14:00-15:30 (33% of movers) +5.47 [+3.55], 24%. The gain
  is largest for moves already under way at the seam and fades with the clock; it does not vanish.

## 5. Next-session placebo (post-hoc; the stale-ATR reading)

Same top 50 lists, scored against the NEXT session's afternoon movers (names eligible on both days):

| | 12:00 ranker | 09:50 ranker | morning range | difference | w/o best | w/o top 2 | best-day share | day t / carry t |
|---|---|---|---|---|---|---|---|---|
| HOLDOUT (140 sessions) | 11.9% | 8.8% | 9.1% | **+3.10** | +2.92 | +2.75 | 7% | 6.3 / 7.8 |
| DEV-score (174) | 11.7% | 9.8% | 9.5% | +1.95 | +1.69 | +1.54 | 14% | 4.1 / 4.2 |

Random is about 4.5%. A list made at noon today knows 2.6 times chance about tomorrow afternoon, and beats the
09:50 list there by 2-3 points. So of A1's +6.7, roughly 3 points are a slow property of the name (it is in a
multi-day move and its 14-day ATR is stale) and roughly 3.5 are about this afternoon. Same-day recall is still far
higher than next-day (27.6% vs 11.9%), so the list is not ONLY that.

## 6. Multiple testing over everything

- Registered: 48 configurations + 4 post-hoc by the analysts / freeze = 52; the holdout pass printed 81 rows.
  This pass adds 74 post-hoc configurations (347 rows). Cumulative **126 configurations**.
- Bars: registered holdout 2.04; Bonferroni over the 8 holdout tests 2.50 (one-sided) / 2.73 (two-sided); all
  126 configurations 3.11; all rows printed 3.46.

| cell (HOLDOUT, carry t) | 2.04 | 2.50 | 3.11 | 3.46 |
|---|---|---|---|---|
| A1 9.78 (worst reading 7.7) | yes | yes | yes | yes |
| A2 7.59 (day t 6.64) | yes | yes | yes | yes |
| A3 13.80 | yes | yes | yes | yes |
| A4 2.26 (day t 2.22) | yes | **no** | no | no |
| A5 1.95 (day t 2.02) | **no** | no | no | no |
| B1 −0.51 | no | no | no | no |

- DEV: A1 11.5-11.9 and A3 13.7 clear every bar; A2 3.2-3.4 clears 2.79 and 3.11, not 3.46; A4 carry t 2.70 is
  below its own 2.79; A5 and B1 nowhere.
- Post-hoc rows that reach 3.46 on the HOLDOUT and repeat on DEV with the same sign: the next-session placebo,
  the three decision-time rows, S1 / S5 / S7 / S8 (all re-statements of A1 or A2). **S3 (+0.78, t 2.5) and S4
  (+0.50, t 2.2) do not reach any post-hoc bar and have the other sign or zero on DEV: "the other noon facts add
  something" is not a finding.** The same for A5 on Live session bars alone (t 2.2, 53 sessions) and the pooled
  A5 over both blocks (+0.87, 316 sessions, t 2.06 / 2.14): leads at most, and neither can rescue W6.

## 7. Verdict mapping, applied literally

| condition | literal reading | my check |
|---|---|---|
| W1 | A1 HOLDOUT +6.67 >= 2.0, t 11.23 / 9.78; DEV +7.01, t 11.47 / 11.89 | met, also at 7.7 |
| W2 | +6.36 / +6.19 without the best 1 / 2 days; best-day share 5% | met (+5.44 without the best 10) |
| W3 | +6.06 and +7.67 by tier | met |
| W4 | A2 +3.78 (t 6.6 / 7.6), A3 +19.99 (t 20.8 / 13.8), both > 0 on DEV | **met as written; fails in substance** (section 2) |
| W5 | A4 +1.13 and +1.30; A1 without leveraged funds +6.18 | met as written (the rule asks only "> 0"); weak |
| W6 | A5 t 2.02 / 1.95 < 2.04 | **not met**, and not a hidden pass |
| WHO | W1-W3 hold, W6 fails | **PROMISING — "carried names only"**: correct |
| WAY / TRADE | DEV part of Y1 failed | **FAIL / FAIL ("no direction to trade")**: correct; no holdout R exists and none was computed here |

Wording corrections to HOLDOUT.md (numbers there are right):
1. Item 4 "It is more than this morning's movers": replace with "against the plain morning range it is +3.8
   points, but against a fitted range baseline with the 09:50 facts it is +0.8 (DEV −0.2)".
2. "W6 misses by a hair": true of the t, misleading as a summary. One session and one month carry it, and DEV has
   nothing.
3. "A2 ... clearly better than expected": the extra is the 09:50 facts finding fresh names, not noon information.
4. Section 6 (for KM-08): add "at 12:00 the volume-against-norm and price-position facts add under 1 point of
   recall@50 to range facts; about half of the gain over the 09:50 list also shows up for the next session".
5. Next step 1 (forward re-score): keep, but add the S3 baseline and the next-session placebo as registered rows,
   and a Bonferroni bar.

## 8. Post-hoc count (this pass)

| group | configurations | rows |
|---|---|---|
| Rebuild of registered cells (not counted as new) | 0 | 12 |
| Extra inference on registered cells: longer carry lags + block bootstrap + sign / rank / sign-flip tests (1), pooled-over-movers basis (1) | 2 | 14 |
| Baselines S1-S10 x (all / fresh / carried movers) (30), trees 21 vs 13 facts (1), range part of A1 (1), % label vs S3 and vs % range (2), carried / fresh split of extra hits (3), top-50 overlaps (3) | 40 | 94 |
| Regime cuts for A1, A2, A5 and "vs S3": month (4), halves (4), busy mornings (4), carried count (4), weekday (4), FOMC for A2 / A5 / vs S3 (3); names removed (3); decision time (1); next-session placebo (1); pooled A5 (1); two-way clustering (1); concentration shares (1); list turnover (1) | 32 | 199 + 28 |
| **Total post-hoc** | **74** | 347 |

None is a finalist. None changes a verdict. The ones worth a registered re-test on NEW sessions: S3 as the
baseline, the next-session placebo.

## 9. Follow-up areas this digging suggests (lane H; proposals only)

1. **Afternoon movers in today's units.** Rank and label the afternoon move against the name's OWN morning range
   (who speeds up after noon) instead of the 14-day ATR. *Why new:* every who-moves target so far (OV-06, KH-04,
   KH-05) is in ATR14 units, and the placebo shows about half of the 12:00 gain is the stale unit; this target
   removes it. (Not a range forecast scored by QLIKE: a list-membership question; check the KQ fence at dispatch.)
2. **Scheduled 14:00-type afternoons: who moves when the clock, not the morning, decides.** On 4 of 5 holdout FOMC
   afternoons the 12:00 list found 8-10% of movers instead of 27.6%. Widen the event set (FOMC, minutes, 13:00
   Treasury auctions; about 40 sessions a year) and ask whether facts known before the event (rate sensitivity,
   prior-event behaviour) find those movers. *Why new:* event afternoons have only ever been a 5-11 session split,
   never a target; no news or fund-shock feature is needed.
3. **"Done by noon": which morning movers stop.** 47 names a session are on the morning list; about 1 in 4.5
   keeps going, and plain range ordering already finds 70% of those. The open question is the other side: which
   morning movers are finished, as a Move Hunt "what is left to take" measurement. *Why new:* every study asks
   who WILL move; none measures which current movers are spent. A measurement only (earlier exits on proven
   setups are rule-26 ask-first).

## 10. Limits of this pass

- The holdout had been read by the holdout pass before I started; every cut here was chosen knowing the headline.
- The next-session placebo and the S3 baseline were designed after seeing A4 and DA4; they explain, they do not test.
- Two-way clustering uses the pooled extra-hit count under "no difference" (uncentred), which understates z.
- Tree rows use one fixed setting on one seed; differences under 1 point between tree rows are noise.
- 88 of 141 holdout sessions are 2-year history bars (survivor-biased; the packs are a trailing-volatility screen).
