Educational only — not financial advice

# KQ-16 setup-mix check — RESULTS, analyst B (independent rebuild)

Run 2027-01-01-09 KQ. Written 2027-01-01 (US market holiday). Research only: no setup, exit, rule, config, account or
ledger entry is changed, and no proposal follows from any word below (PREREG A5.9). Protected items are re-measured,
never proposed for change. I did not read analyst A's code or results.

Source of every figure unless a table says otherwise: **Live** lots (journal run 1, closed), 49,368 counted once, 316
setups, 61 sessions 2026-10-06..2026-12-31, trade R after costs on ONE LR8 basis (`mcf.costs.cost_r_lr8`). Arena =
Testing A-H + Setup Generator (32,905 lots). The Graveyard (16,463 lots) is in its own table and in no verdict. No
Shadow, Session replay or 2-year number is used anywhere. The locked block 2024-11-01..2025-02-28 was not read.

Rule changes inside the windows (beside every table): FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R limit 10-20; latch, ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost: 27 of PUB-1119's 33 sessions); TSZ1 half-size lots 11-17; C3 rules 11-19; stop rounding, FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02** (26 setups change account); HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27 and 12-24. Session 11-25 holds 2,778 lots.

Code (committed in 1a280849 BEFORE any R was scored): `code/analyst_b/b_build.py` (own SQL, time conversion, duplicate
rule, tags, SPY tide tag, beta fit and market return), `b_split.py` (own split, jackknife, robustness columns),
`b_tests.py` (synthetic checks), `b_score.py` (read-out), `b_compare.py` (rebuild vs built table). Added after scoring:
`b_placebo_diag.py` (one post-hoc diagnostic, labelled) and `b_report.py` (formats tables). Full tables for all 27
configurations: `data/analyst_b/tables_b.md`; numbers: `data/analyst_b/results_b.json`.

## 1. Failures and problems first

1. **Tool check T5 (placebo mean) FAILS as registered on three cuts.** With the flag shuffled inside (setup, session),
   the level-2 fixed-effects gap F does not centre on 0: C1 +0.076R, C3 +0.038R, C2 +0.123R (bar: within 0.005R). C5
   and C4 pass (+0.003, -0.002). By the letter of PREREG 9.3 this makes the run **INFRA**.
   Cause (traced): the registered shuffle keeps each setup's session-by-session count of A and B lots. F at level 2
   removes setup differences but not "which sessions of that setup were A-heavy". So the registered placebo measures
   a third thing: the part of the inside-setup gap that is a which-SESSION effect. It is a flaw in the check's design,
   not in the arithmetic: T1, T2, T3, T6, T7 pass, and one post-hoc diagnostic (not registered, written after T5 was
   seen) that shuffles the flag inside the setup only gives mean F +0.000 / -0.000 / -0.001 and rejects at the 5%
   point in 3.4% / 5.1% / 4.2% of 1,000 draws (`data/analyst_b/placebo_diag_b.json`).
   What it means for the cuts: for C1 the whole inside-setup gap (+0.056) is at or below the placebo's which-session
   level (+0.076), and the paired within-session day t of F is -0.04. For C3 the real F (+0.130) is about 6 placebo
   standard deviations above the placebo mean (+0.038, sd 0.015), and the bar raised to the placebo's 99th percentile
   (3.58) is still cleared (t 5.46).
2. **Only 1 of 5 cuts gets a firm word** (C3). C1, C5 and C2 are not firm; C4 is "cannot tell" (12 tide sessions).
3. **C1 (stop width, PROT-10 re-measured): the inside-setup part is the cost model.** Before costs the inside-setup
   gap is zero (F -0.002, t -0.03; I -0.020). After LR8 costs it is +0.056 (t 0.63). The cost part of F is +0.059R,
   and 27 of the 33 sessions carry the modelled cost. Setups with >= 10 lots each side: wide better in 16, worse in
   13 (sign test p 0.71). The pooled gap itself re-measures (+0.177, t 2.73; published terciles give +0.142 on all
   accounts including the Graveyard).
4. **C5 (since vs before ARENA): the pooled +0.145R is re-measured to the digit (-0.027 vs -0.173), but inside setups
   it is nil.** F -0.003 (t -0.05); setups present on both sides: better since ARENA in 40, worse in 45. I is +0.025
   and F is -0.003, opposite signs, so my word is "depends on setup weighting". **Rule-order ambiguity:** A3 also
   lets this case read "leaning which-setup" (D -0.095, t -1.21, F opposes G). Neither is firm. If analyst A chose the
   other reading, the difference is the rule's wording, not the numbers. Rulebook and market of those weeks cannot be
   separated (whole-session flag); 106 setups traded only before and 57 only since.
5. **C2 (core before 13:00, one account, PROT-08 re-measured): not firm, and carried by few days.** G +0.369 (t 2.38),
   F +0.361 (t 2.01, bar 2.80), t of D 1.71. The before-13:00 bucket's best day is 53% of its total R (`1 day` tag),
   its day-clustered t is -0.10 and its avg R w/o top 2 days is -0.004. The paired per-session gap over the 19
   sessions with both sides has day t -0.17. On the full window the market-adjusted gap is +0.085 (t 1.30).
6. **C4 (tide): "cannot tell" by the registered screen** (12 sessions, 38% of lots in setups with >= 10 each side).
   Market-adjusted, the gap is -0.052 (t -0.93) on its primary window and -0.057 (t -1.17) to 12-31: the raw +0.439
   is the market's own move, as STRENGTHS section 6 already says. Hindsight label; a description, never a signal.
7. **The built table costs 113 lots differently from `mcf.costs` on a raw journal row.** All 113 are multi-part exits
   (`;exit_parts=` in `meta`) dated before 2026-11-12. The KQ-10 loader does not select `meta`, so `cost_r_lr8`
   re-costs them as one exit; my frame carries `meta`, so the parts are costed as booked. Size: 0.23% of lots, mean
   absolute difference 0.014R on those lots and 0.00003R over all lots, max 0.10R. Too small to move any figure
   here by 0.001R, but the built table (and KQ-10's panel) is not exactly the production LR8 basis.
8. **T4 (KQ-01 known case) was not run by me** (it is analyst A's check and needs the pre-entry range). Under A4 a
   run without T4 is capped at PROMISING.
9. **Benjamini-Hochberg is only over my 22 description cells**, not the registered 36 (the other 14 are analyst A's
   secondary windows). A second column applies the 36-cell step-up bound to my p-values; the flags are the same.
10. Not registered and therefore not computed: the before-cost line for the own-setup thirds. So I cannot say
    whether the own-setup-thirds gap for C1 (+0.129, below) is also a cost-model effect; given item 3 it may be.

## 2. Rebuild against the built table (`data/study_lots.csv.gz`)

| Check | Result |
|---|---|
| Lots in both / B only / built only | 49,368 / 0 / 0 (same 21 duplicates dropped, all `testing` copies of a `primary` lot) |
| Setup, symbol, date, entry minute, time bucket, side, Graveyard, ARENA era | 100.00% equal |
| C1 third, C3 third, C2 core, before-13:00, C4 tide flag, session tide tag (61 sessions) | 100.00% equal |
| Own breakpoints from my build | 0.848668 / 1.625622 (8,731 lots) and 0.047822 / 0.097237 (18,394 lots) = the frozen values |
| R after LR8 costs (`r`) within 0.0005R | **99.77%** (113 lots differ, item 7); mean abs difference 0.000032R; max 0.10R |
| R before costs (`r_gross`) within 0.0005R | 100.00%; mean abs difference 0.000002R |
| Market-adjusted R (`r_adjb`, own beta and SPY return) | within 0.0005R 92.66%; within 0.01R 99.40%; within 0.05R 99.89%; mean abs difference 0.0009R; max 2.45R (56 lots beyond 0.05R, mostly 11-25 and 11-13, thinly traded names where the beta fit differs) |
| stop_pct, spread_frac | 100.00% within rounding |
| What-if spread blocks to 11-19 | 3,238 in both, 0 apart; `r_multiple`, entry minute and duplicate flag 100.00% equal |
| Lot / session / setup counts per configuration vs `data/cut_counts.csv` | 27 of 27 configurations equal on all 11 count columns (`data/analyst_b/counts_b.csv`) |
| T7 anchors | 24,865 / 6,966 / 530 / 428: all equal |

My beta uses 5-minute closes at :34, :39, ... from forward-filled 1-minute closes inside the session, SPY from the
direct 1-minute pull; 49,092 of 49,368 lots get a fitted beta, the rest the prior. The own-setup thirds use
`ceil(3 x rank / n)` on `rank(method="first")` after sorting by entry time; that reproduces the built counts exactly.

## 3. Primary read-out (5 configurations, level 2 = inside setup)

G = pooled gap (A minus B, A = the bucket the standing claim favours). I = inside part, W = which-setup part,
F = fixed-effects gap, D = I - W. t = delete-one-session jackknife t. Order as registered: C1, C3, C5, C4, C2.
ARENA 12-02 sits inside the C5 and C4 windows; the C1, C3, C2 windows end 11-19 and hold the 10-12..11-19 changes.

| Cut (window) | Lots A / B | Sessions | G pooled (t) | G w/o best day / top 2 / best-day share | I inside (t) | W which-setup (t) | F fixed-effects (t; bar) | F w/o best day / top 2 / best-day share | D = I - W (t) | Setups >= 10 each side: A better / worse (sign p) | Word |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 short stop width, wide vs tight third (PUB-1119) | 2,911 / 2,911 | 33 | +0.177 (+2.73) | +0.154 / +0.130 / 13% | +0.035 (+0.41) | +0.141 (+2.31) | +0.056 (+0.63; 2.74) | +0.026 / -0.004 / 54% | -0.106 (-0.78) | 16 / 13 (0.711) | leaning which-setup |
| C3 spread / stop, low vs high third (PUB-1119) | 6,130 / 6,131 | 33 | +0.160 (+5.53) | +0.147 / +0.134 / 8% | +0.123 (+5.35) | +0.036 (+2.39) | +0.130 (+5.46; 3.58) | +0.116 / +0.109 / 11% | +0.087 (+3.30) | 65 / 31 (0.001) | inside setups (firm), inside part established |
| C5 since vs before ARENA (TO-1224) | 6,966 / 24,865 | 57 | +0.145 (+2.85) | +0.110 / +0.094 / 25% | +0.025 (+0.50) | +0.120 (+2.77) | -0.003 (-0.05; 2.92) | +0.031 / +0.044 / > 100% | -0.095 (-1.21) | 40 / 45 (0.665) | depends on setup weighting |
| C4 with vs against the tide (ARENA-PUB) | 3,788 / 1,713 | 12 | +0.439 (+3.75) | +0.382 / +0.344 / 13% | +0.397 (+2.85) | +0.041 (+0.32) | +0.564 (+3.65; 4.03) | +0.461 / +0.396 / 18% | +0.356 (+1.49) | 25 / 1 (0.000) | cannot tell |
| C2 core setups before vs from 13:00 (PUB-1119) | 428 / 102 | 25 | +0.369 (+2.38) | +0.268 / +0.186 / 27% | +0.378 (+2.07) | -0.009 (-0.14) | +0.361 (+2.01; 2.80) | +0.225 / +0.145 / 38% | +0.387 (+1.71) | 3 / 0 (0.250) | leaning inside setups |

Headline, count of cuts by word: **firm inside setups 1 (C3)**; firm which-setup 0; leaning which-setup 1 (C1);
leaning inside setups 1 (C2); depends on setup weighting 1 (C5; "leaning which-setup" under the other reading);
pooled gap not re-measured 0; cannot tell 1 (C4). All five pooled gaps re-measure with the published sign and
abs(t) >= 2.

Buckets (standard columns, `mcf/analytics/robust.py`; best-day share is not defined where the bucket's total R is
not positive):

| Cut | Bucket | Lots | Sessions | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 days |
|---|---|---|---|---|---|---|---|---|
| C1 | A wide third | 2,911 | 33 | -0.043 | -0.064 | n/a (total R <= 0) | -0.36 | -0.086 |
| C1 | B tight third | 2,911 | 32 | -0.219 | -0.236 | n/a (total R <= 0) | -3.71 | -0.252 |
| C1 | outside the gap (middle third / flat days), description | 2,909 | 33 | -0.120 | -0.135 | n/a (total R <= 0) | -3.22 | -0.151 |
| C3 | A low third | 6,130 | 33 | -0.085 | -0.096 | n/a (total R <= 0) | -2.45 | -0.109 |
| C3 | B high third | 6,131 | 33 | -0.245 | -0.256 | n/a (total R <= 0) | -10.38 | -0.256 |
| C3 | outside the gap (middle third / flat days), description | 6,133 | 33 | -0.131 | -0.146 | n/a (total R <= 0) | -5.35 | -0.154 |
| C5 | A since ARENA | 6,966 | 17 | -0.027 | -0.042 | n/a (total R <= 0) | -1.10 | -0.050 |
| C5 | B before ARENA | 24,865 | 40 | -0.173 | -0.182 | n/a (total R <= 0) | -7.05 | -0.192 |
| C4 | A with the tide | 3,788 | 12 | +0.135 | +0.110 | 25% | +2.50 | +0.086 |
| C4 | B against the tide | 1,713 | 12 | -0.304 | -0.338 | n/a (total R <= 0) | -5.17 | -0.349 |
| C4 | outside the gap (middle third / flat days), description | 1,465 | 5 | -0.121 | -0.139 | n/a (total R <= 0) | -2.62 | -0.185 |
| C2 | A before 13:00 | 428 | 24 | +0.187 | +0.104 | 53% | -0.10 | -0.004 |
| C2 | B from 13:00 | 102 | 20 | -0.181 | -0.224 | n/a (total R <= 0) | -0.22 | -0.257 |

Level 3 (setup x time bucket; for C2 setup x session, description only), the before-cost companion line for C1 / C3
(A5.1) and the paired day t:

| Cut | Level 3 I / G (level 2) | Level 3 F (t) | Before-cost G (t) | Before-cost I | Before-cost F (t) | Cost part of G / F | Paired day t of G (sessions) | Paired day t of F |
|---|---|---|---|---|---|---|---|---|
| C1 | 0.15 (0.20) | +0.061 (+0.69) | +0.104 (+1.61) | -0.020 | -0.002 (-0.03) | +0.072 / +0.059 | +2.51 (32) | -0.04 |
| C3 | 0.76 (0.77) | +0.130 (+5.43) | +0.126 (+4.62) | +0.101 | +0.107 (+4.72) | +0.034 / +0.023 | +4.91 (33) | +2.25 |
| C5 | 0.20 (0.17) | -0.001 (-0.02) | not required | | |  | whole-session flag |  |
| C4 | 0.86 (0.91) | +0.570 (+3.35) | not required | | |  | whole-session flag |  |
| C2 | 0.74 (1.02) | +0.340 (+2.16) | not required | | |  | -0.17 (19) | +1.35 |

Level 3 moves no answer: the inside share changes by at most 0.05 for C1, C3, C5, C4 and F keeps its sign (C5's F is
nil at both levels). C2 level 3 (description): 63 setup-sessions, 30 with both sides of 13:00, 28 before-only, 5
after-only; afternoon lots exist only where the setup was not already stopped for the day, so the both-sides cells
leave out the worst mornings.

Published figure vs this re-measurement (same source, Live): C1 published -0.187 / -0.074 / -0.045 on all accounts;
here, arena only, frozen breakpoints: tight -0.219 / middle -0.120 / wide -0.043. C5 published -0.173 vs -0.027; here
-0.173 vs -0.027. C4 published shorts on down days +0.238R, longs on up days +0.134R (its tag: 5 / 7 / 5 days); here
(tag 6 / 5 / 6) +0.251 (6 sessions, w/o best day +0.216, day t 3.70, w/o top 2 +0.168) and +0.042 (6 sessions, w/o
best day +0.012, best-day share 77%, day t 0.67, w/o top 2 -0.028). C2 published +0.207 vs -0.148; here +0.187 vs
-0.181 on the one LR8 basis.

## 4. Tool checks run by analyst B

| Check | Result |
|---|---|
| T1 synthetic, zero inside gap, different mix | PASS: G +0.350, I 0.000000, F 0.000000, W +0.350 |
| T2 synthetic, inside gap +0.10R, same mix | PASS: I +0.1000, F +0.1000, W 0.000000 |
| T3 identity on every real table (54 tables) | PASS: max error 1.1e-16 |
| T4 KQ-01 known case | not run by analyst B |
| T5 placebo, 1,000 draws per cut | **FAIL on the mean for C1, C3, C2** (table below); C5, C4 pass |
| T6 weight formula = dummy regression | PASS: synthetic 7e-16, real C1 table 1e-15 |
| T7 anchors | PASS |
| Jackknife null check (synthetic, unclustered) | sd of t 1.04; 5.0% beyond the 5% point |

| Cut | Draws | Placebo mean F | sd of F | Share abs(t) above the 5% point | 99th pct abs(t) | Registered bar | Bar used | Mean within 0.005 | Share <= 7.5% |
|---|---|---|---|---|---|---|---|---|---|
| C1 | 1000 | +0.076 | 0.028 | 8.4% | 2.54 | 2.74 | 2.74 | NO | NO |
| C3 | 1000 | +0.038 | 0.015 | 35.1% | 3.58 | 2.74 | 3.58 | NO | NO |
| C5 | 1000 | +0.003 | 0.050 | 2.9% | 2.43 | 2.92 | 2.92 | yes | yes |
| C4 | 1000 | -0.002 | 0.153 | 2.5% | 3.30 | 4.03 | 4.03 | yes | yes |
| C2 | 1000 | +0.123 | 0.059 | 0.2% | 1.79 | 2.80 | 2.80 | NO | yes |

The bar for C3 is raised to 3.58 as section 8 requires; t(F) 5.46 still clears it. For C5 the permuted labels break
the one-block-of-dates shape, so its placebo only checks the size of the error bar.

## 5. Pre-declared secondaries run by analyst B (22 configurations, description only)

None of these is a verdict or a basis for any proposal. Day-clustered t, w/o top 2 days and best-day share for every
bucket are in `data/analyst_b/tables_b.md`.

**Market-adjusted view** (10). Source: Live, market-adjusted R after LR8 costs, analyst B's own beta and SPY return.
ARENA 12-02 inside every FULL, TO-1224, ARENA and ARENA-PUB window.

| n | Cut | Window | Lots A / B | Sessions | Avg R A / B (w/o best day A / B) | G (t) | G w/o best day / top 2 | I | W | F (t) | F w/o best day / top 2 / best-day share | p of F | BH 10% (B's 22 / scaled to 36) | Tally A better / worse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 20 | C1 | PUB-1119 | 2,911 / 2,911 | 33 | -0.100 / -0.267 (-0.112 / -0.281) | +0.167 (+2.58) | +0.141 / +0.115 | +0.058 | +0.109 | +0.105 (+1.54) | +0.078 / +0.055 / 26% | 0.1343 | - / - | 21 / 8 |
| 21 | C1 | FULL | 6,576 / 4,741 | 61 | -0.133 / -0.187 (-0.146 / -0.194) | +0.054 (+0.88) | +0.036 / +0.019 | -0.015 | +0.069 | +0.025 (+0.53) | +0.007 / -0.011 / 73% | 0.5967 | - / - | 25 / 18 |
| 24 | C3 | PUB-1119 | 6,130 / 6,131 | 33 | -0.083 / -0.247 (-0.088 / -0.257) | +0.163 (+8.23) | +0.156 / +0.148 | +0.132 | +0.032 | +0.138 (+7.59) | +0.130 / +0.123 / 5% | 0.0000 | flag / flag | 65 / 31 |
| 25 | C3 | FULL | 12,030 / 10,587 | 61 | -0.073 / -0.220 (-0.077 / -0.225) | +0.148 (+9.44) | +0.142 / +0.137 | +0.132 | +0.016 | +0.139 (+8.56) | +0.134 / +0.130 / 4% | 0.0000 | flag / flag | 118 / 42 |
| 28 | C5 | TO-1224 | 6,966 / 24,865 | 57 | -0.069 / -0.160 (-0.078 / -0.163) | +0.091 (+3.23) | +0.076 / +0.067 | +0.050 | +0.041 | +0.058 (+2.05) | +0.042 / +0.034 / 27% | 0.0566 | - / - | 50 / 35 |
| 29 | C5 | FULL | 8,040 / 24,865 | 61 | -0.075 / -0.160 (-0.083 / -0.163) | +0.085 (+3.06) | +0.070 / +0.062 | +0.043 | +0.042 | +0.048 (+1.67) | +0.033 / +0.025 / 32% | 0.1105 | - / - | 50 / 35 |
| 26 | C4 | ARENA-PUB | 3,788 / 1,713 | 12 | -0.080 / -0.028 (-0.097 / -0.042) | -0.052 (-0.93) | -0.013 / +0.009 | +0.003 | -0.055 | -0.038 (-0.48) | +0.009 / +0.037 / > 100% | 0.6412 | - / - | 13 / 13 |
| 27 | C4 | ARENA | 4,406 / 1,958 | 15 | -0.086 / -0.029 (-0.101 / -0.042) | -0.057 (-1.17) | -0.024 / -0.007 | -0.004 | -0.053 | -0.048 (-0.71) | -0.014 / +0.009 / 71% | 0.4922 | - / - | 12 / 15 |
| 22 | C2 (Testing H) | PUB-1119 | 428 / 102 | 25 | -0.011 / -0.302 (-0.055 / -0.343) | +0.291 (+2.39) | +0.236 / +0.174 | +0.280 | +0.011 | +0.265 (+1.98) | +0.196 / +0.107 / 26% | 0.0598 | - / - | 3 / 0 |
| 23 | C2 (Testing H) | FULL | 886 / 317 | 53 | -0.063 / -0.148 (-0.086 / -0.170) | +0.085 (+1.30) | +0.058 / +0.036 | +0.093 | -0.008 | +0.087 (+1.36) | +0.053 / +0.029 / 39% | 0.1796 | - / - | 2 / 1 |

**Own-setup thirds** (4). Lots ranked into thirds inside each setup with >= 30 lots; by construction there is no
which-setup part. Arena: 63 / 107 setups for C1, 121 / 214 for C3; no setup dropped for a single-valued variable.

| n | Cut | Window | Lots A / B | Sessions | Avg R A / B (w/o best day A / B) | G (t) | G w/o best day / top 2 | I | W | F (t) | F w/o best day / top 2 / best-day share | p of F | BH 10% (B's 22 / scaled to 36) | Tally A better / worse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | C1own | PUB-1119 | 2,740 / 2,695 | 33 | -0.087 / -0.215 (-0.110 / -0.233) | +0.128 (+2.52) | +0.101 / +0.084 | +0.129 | -0.001 | +0.129 (+2.36) | +0.103 / +0.079 / 20% | 0.0248 | flag / flag | 39 / 24 |
| 31 | C1own | FULL | 5,491 / 5,414 | 61 | -0.090 / -0.202 (-0.124 / -0.225) | +0.112 (+2.57) | +0.093 / +0.078 | +0.112 | +0.000 | +0.112 (+2.56) | +0.091 / +0.074 / 19% | 0.0131 | flag / flag | 60 / 47 |
| 32 | C3own | PUB-1119 | 5,733 / 5,813 | 33 | -0.097 / -0.234 (-0.110 / -0.245) | +0.137 (+5.50) | +0.126 / +0.118 | +0.137 | +0.000 | +0.137 (+5.89) | +0.125 / +0.118 / 8% | 0.0000 | flag / flag | 83 / 38 |
| 33 | C3own | FULL | 10,520 / 10,671 | 61 | -0.084 / -0.225 (-0.092 / -0.229) | +0.141 (+7.55) | +0.135 / +0.129 | +0.141 | +0.000 | +0.141 (+7.77) | +0.134 / +0.128 / 5% | 0.0000 | flag / flag | 155 / 59 |

**Graveyard** (6), own table, never pooled with the arena, frozen arena breakpoints. Graveyard trading starts
10-21; ARENA 12-02 inside the FULL window.

| n | Cut | Window | Lots A / B | Sessions | Avg R A / B (w/o best day A / B) | G (t) | G w/o best day / top 2 | I | W | F (t) | F w/o best day / top 2 / best-day share | p of F | BH 10% (B's 22 / scaled to 36) | Tally A better / worse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 34 | C1 | FULL | 2,020 / 2,166 | 50 | -0.027 / -0.264 (-0.044 / -0.281) | +0.236 (+3.45) | +0.199 / +0.180 | +0.132 | +0.105 | +0.192 (+2.54) | +0.160 / +0.129 / 17% | 0.0143 | flag / flag | 17 / 3 |
| 35 | C3 | FULL | 5,271 / 5,806 | 50 | -0.059 / -0.194 (-0.068 / -0.206) | +0.135 (+4.26) | +0.127 / +0.118 | +0.121 | +0.014 | +0.113 (+4.53) | +0.106 / +0.097 / 7% | 0.0000 | flag / flag | 51 / 22 |
| 36 | C4 | FULL | 5,150 / 5,223 | 33 | +0.100 / -0.437 (+0.081 / -0.454) | +0.537 (+6.24) | +0.500 / +0.464 | +0.529 | +0.009 | +0.608 (+6.47) | +0.561 / +0.525 / 8% | 0.0000 | flag / flag | 44 / 7 |
| 37 | C5 | FULL | 4,428 / 12,035 | 50 | -0.117 / -0.146 (-0.132 / -0.158) | +0.029 (+0.62) | +0.015 / +0.002 | -0.038 | +0.067 | -0.123 (-1.07) | -0.087 / -0.047 / 29% | 0.2975 | - / - | 3 / 10 |
| 38 | C1 | PUB-1119 | 1,027 / 1,500 | 22 | +0.036 / -0.281 (+0.009 / -0.300) | +0.317 (+3.71) | +0.266 / +0.236 | +0.264 | +0.053 | +0.280 (+3.00) | +0.236 / +0.194 / 16% | 0.0068 | flag / flag | 13 / 1 |
| 39 | C3 | PUB-1119 | 2,835 / 3,739 | 22 | -0.081 / -0.184 (-0.102 / -0.202) | +0.104 (+3.17) | +0.084 / +0.068 | +0.089 | +0.015 | +0.082 (+2.54) | +0.067 / +0.052 / 18% | 0.0191 | flag / flag | 21 / 10 |

**Side table W1: What-if vs Live, TWO SOURCES** (2). A = taken Live lots before costs (`r_gross`); B = spread-gate
blocks, What-if rows (journal run 2, simulated outcome, no costs). Both before costs, which understates the gate.
Outside the Live table and every verdict. Never a "rule saved / cost R" figure. Tally rule: >= 10 taken and >= 5
blocked.

| n | Cut | Window | Lots A / B | Sessions | Avg R A / B (w/o best day A / B) | G (t) | G w/o best day / top 2 | I | W | F (t) | F w/o best day / top 2 / best-day share | p of F | BH 10% (B's 22 / scaled to 36) | Tally A better / worse |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 40 | W1 (Testing H) | PUB-1119 | 1,397 / 132 | 33 | -0.036 / -0.226 (-0.094 / -0.260) | +0.190 (+1.25) | +0.107 / +0.044 | +0.080 | +0.110 | +0.208 (+1.24) | +0.098 / +0.039 / 53% | 0.2228 | - / - | 5 / 2 |
| 41 | W1 | PUB-1119 | 18,397 / 1,798 | 33 | -0.099 / -0.084 (-0.109 / -0.094) | -0.014 (-0.38) | +0.000 / +0.016 | -0.031 | +0.017 | -0.045 (-1.20) | -0.031 / -0.018 / 32% | 0.2386 | - / - | 36 / 41 |

Read in plain words: the spread / stop gap (C3) holds inside setups on every view (after costs, before costs,
market-adjusted, own-setup thirds, full window, and separately in the Graveyard). The stop-width gap (C1) fades on
the full window (market-adjusted G +0.054, t 0.88; F +0.025). The published PROT-01 headline (blocked -0.41R vs taken
-0.12R in the then-Primary) re-measures before costs as -0.226 vs -0.036 on 132 blocks (G +0.190, t 1.25, 53% of F
from one day); across all arena accounts the blocked What-if rows are not worse than taken Live lots before costs
(G -0.014, t -0.38). That is a two-source, before-cost description and says nothing about what the gate is worth
after the wider spread is paid.

## 6. Configurations tried

- Analyst B scored **27 configurations**: 5 primary + 22 description cells (market-adjusted 10, own-setup thirds 4,
  Graveyard 6, W1 2). Each was computed once. The 14 secondary-window rows are analyst A's and were not run here.
- Not configurations: T5 placebo (5,000 draws), T1 / T2 / T6 synthetic checks, 1 post-hoc placebo diagnostic
  (3,000 draws, labelled, no word rests on it). T4 reproduction: not run by B.
- Registered total for the run stays 41 configurations + 1 reproduction. Primary family 5, Bonferroni 0.01 each.

## 7. Verdict (analyst B)

- **As registered (PREREG 9.3 + A4): INFRA**, because T5's mean test fails on C1, C3 and C2.
- The failure is in the placebo's design (it keeps each setup's session mix, which a setup-level fixed effect does
  not remove), not in the split: every other check passes and a setup-only shuffle centres on zero. If the skeptic
  accepts that reading, the run is **PROMISING**: 1 firm word (C3 inside setups, inside part established), tool
  otherwise sound, and T4 not run by B caps it at PROMISING in any case. It is not a PASS (that needs 3 firm words).
- What the tool showed, in counts: of the 5 standing pooled cuts, 1 holds inside setups (spread / stop), 1 leans to
  a which-setup effect and has no inside part before costs (stop width), 1 has no inside-setup part at all (since vs
  before ARENA), 1 leans inside setups on 3 setups in one account and few days (before 13:00), and 1 cannot be
  settled (tide, and it vanishes once the market's move is taken out).
- Agreement targets for analyst A: lot counts in the table above; G, I, F within 0.002R; words as listed, with the
  C5 wording ambiguity noted in item 4.
