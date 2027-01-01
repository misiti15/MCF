Educational only — not financial advice

# KQ-16 setup-mix check — RESULTS, analyst A (the registered primary computation)

Run 2027-01-01-09 KQ, area KQ-16. Scored 2027-01-01 (US market holiday), once, exactly as registered in PREREG.md
with Amendment 1. Research only: nothing here changes a setup, exit, rule, config, account or the ledger, and no
protected item is proposed for change. No proposal of any kind follows from a word (Amendment A5.9).

**Source of every figure: Live** (journal run 1, closed lots, 10 account journals, tips 2026-12-31), **R after costs
on one LR8 basis**, 49,368 lots counted once, 61 sessions 2026-10-06..2026-12-31. Arena only for verdicts (32,905
lots); the Graveyard (16,463 lots) is in its own rows. The one exception is side table W1 (rows 40-41), which sets
What-if rows against Live lots, both before costs, and is outside every count. No Shadow, Session replay or 2-year
number is used. The locked block 2024-11-01..2025-02-28 is not in range.

**Rule changes inside the windows** (apply to every table): FD windows 10-12; stacking / re-entry 10-13/14; twin cap
and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8
11-12 (rows before it carry the MODELLED LR8 cost: 27 of PUB-1119's 33 sessions); TSZ1 half-size 11-17; C3 rules
11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook from session 12-02** (26 setups
change account); HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27 and 12-24.
Session 11-25 holds 2,778 lots. Since 12-02 the -2R per-setup stop applies everywhere, so afternoon lots exist only
where a setup was not already stopped for the day (caution for every table that uses time buckets).

**Configurations tried: 41 + 1 reproduction (T4).** 5 primary (Bonferroni 0.01 each), 36 description cells
(Benjamini-Hochberg 10%, flag only). One real scoring run; code committed first (commit 0a5cd8ea).

## 1. Failures first

1. **A registered tool check fails: T5 (placebo mean) on 3 of the 5 cuts. By the registered rule the run verdict is
   INFRA.** Placebo mean of F: C1 +0.077R, C3 +0.039R, C2 +0.125R (bar: within 0.005R of zero); C5 +0.002R and C4
   +0.001R pass. The cause was seen on the shuffled dry run and written into the code notes BEFORE any real R was read
   (code/analyst_a/README.md note 7, commit 0a5cd8ea): the registered placebo shuffles the bucket flag inside
   (setup, session), but F is the gap inside SETUPS. So the placebo does not remove the part of F that comes from
   which SESSIONS fill the buckets, and its mean is that part, not zero. The helper itself is not off: on the same
   draws the gap inside (setup, session) cells has placebo mean -0.0002R (C1), +0.0010R (C3), +0.0041R (C2), all
   inside 0.005R (diagnostic T5b, declared before the run, not a registered check). T1, T2, T3, T4, T6, T7 pass.
   Analyst A applies the rule as written and does not overrule it; whether T5 is judged mis-specified is for the
   skeptic. Read on T5b instead of T5, the run would be PROMISING (1 firm word, T4 met), pending analyst B.
2. **What the failed check shows is a finding in itself: "inside setups" is partly "which sessions".** The gap inside
   (setup, session) cells is -0.032R (jackknife t -0.35) for C1 against +0.056R inside setups; +0.113R (t +4.80) for
   C3 against +0.130R; +0.340R (t +2.16) for C2 against +0.361R.
3. **Only 1 of 5 cuts gets a firm word** (C3). No cut is a firm which-setup effect.
4. **C1 (short stop width, PROT-10 re-measured): the pooled gap is re-measured, but it does not sit inside setups.**
   Pooled +0.177R (t +2.73; published +0.142). Inside part +0.035R (t +0.41), fixed-effects gap +0.056R (t +0.63),
   which-setup part +0.141R (t +2.31). Tally: wide better in 16 setups, tight better in 13 (published: 40 of 64).
   Before costs the pooled gap is +0.104R (t +1.61) and the inside-setup gap is -0.002R: all of the inside part is
   the cost part (+0.059R). On the later sessions the published figure never saw (11-20..12-31) the pooled gap is
   -0.173R (t -1.17) and the inside gap -0.014R. Against that, ranking each setup's own lots into thirds gives
   +0.129R (t +2.36) on PUB-1119 and +0.112R (t +2.56) on the full window after costs, but +0.069R (t +1.26) and
   +0.068R (t +1.51) before costs. Word: **leaning which-setup** (D -0.106R, t -0.78; not firm).
5. **C5 (since vs before ARENA): the pooled gap is real as arithmetic (+0.145R, t +2.85; published +0.146) but the
   same setups did not do better.** Inside part +0.025R (t +0.50; -0.007R without 11-25), fixed-effects gap -0.003R
   (t -0.05), tally 40 setups better since, 45 worse. Which-setup part +0.120R (t +2.77), of which +0.086R (t +2.51)
   is the no-overlap line: setups that traded on one side of 12-02 only (57 since-only, 106 before-only; 16,542 of
   31,831 lots are in setups on both sides). Word: **depends on setup weighting** (I and F differ in sign, both near
   zero); under the listed-order reading it would be "leaning which-setup". Market-adjusted, the pooled gap is
   +0.091R (t +3.23) and the inside gap +0.057R (t +2.03, p 0.059, not flagged). Rulebook and market of those weeks
   cannot be separated.
6. **C2 (core before vs from 13:00, PROT-08): pooled +0.369R (t +2.38; published +0.355), inside the 3 setups +0.361R
   (t +2.01, under the 2.80 bar). Word: leaning inside setups, not firm, and carried by few days.** Without 10-22 the
   pooled gap is +0.268R, without the top 2 days +0.186R. The before-13:00 bucket: avg +0.187R, w/o best day
   +0.104R, best-day share 53% (`1 day`), w/o top 2 days -0.004R, day-clustered t -0.10. Session by session (19
   sessions with lots on both sides) the mean gap is -0.030R (t -0.17). On the full window the gap is +0.108R
   (t +0.91); since ARENA +0.036R (t +0.27). With 3 setups the inside answer is the pooled one by construction.
7. **C4 (tide): cannot tell, as known before scoring** (12 tide sessions, under the 15-session floor). Printed only:
   pooled +0.439R (t +3.75), inside-setup gap +0.564R (t +3.65, under the 4.03 bar). Market-adjusted the gap is
   -0.053R (t -0.94): the tide gap is the market's move, as STRENGTHS section 6 already says. Hindsight tag; no
   signal.
8. **W1 (What-if vs Live, two sources, both before costs; outside the Live table):** Testing H taken -0.036R vs
   blocked -0.226R, gap +0.190R (t +1.25), inside setups +0.208R (t +1.24). All arena accounts: taken -0.099R vs
   blocked -0.084R, gap -0.014R (t -0.38), inside setups -0.045R (t -1.20), tally 36 / 41. Before costs understates
   the gate (blocked lots would have paid the wider spread); this is a re-measurement and never "the rule cost /
   saved R".

## 2. The answer: count of the 5 standing cuts by word

| Word | Count | Cuts |
|---|---|---|
| inside setups (firm) | 1 | C3 spread / stop |
| which-setup effect (firm) | 0 | |
| leaning which-setup | 1 | C1 short stop width |
| leaning inside setups | 1 | C2 core before 13:00 |
| depends on setup weighting | 1 | C5 since vs before ARENA |
| pooled gap not re-measured | 0 | |
| cannot tell | 1 | C4 tide |

How many are which-setup effects? None firmly. Two point that way: C1 (20% of the pooled gap is inside setups) and
C5 (17%). One is firmly inside setups (C3, 77%).

| Cut (primary window) | Lots A / B | Sessions | Avg R A / B after LR8 | Pooled G (t) | Inside I (t) | Which-setup W (t) | Fixed-effects F (t; bar) | D = I - W (t) | F w/o best day / best-day share / w/o top 2 days | Word |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 short stop, wide vs tight, 10-06..11-19 | 2,911 / 2,911 | 33 | -0.043 / -0.219 | +0.177 (+2.73) | +0.035 (+0.41) | +0.141 (+2.31) | +0.056 (+0.63; 2.74) | -0.106 (-0.78) | +0.026 / 54% / -0.004 | leaning which-setup |
| C3 spread / stop, low vs high, 10-06..11-19 | 6,130 / 6,131 | 33 | -0.085 / -0.245 | +0.160 (+5.53) | +0.123 (+5.35) | +0.036 (+2.39) | +0.130 (+5.46; 3.53 raised by T5) | +0.087 (+3.30) | +0.116 / 11% / +0.109 | inside setups (firm), inside part established |
| C5 since vs before ARENA, 10-06..12-24 | 6,966 / 24,865 | 17 vs 40 | -0.027 / -0.173 | +0.145 (+2.85) | +0.025 (+0.50) | +0.120 (+2.77) | -0.003 (-0.05; 2.92) | -0.095 (-1.21) | +0.031 / > 100% / +0.044 | depends on setup weighting |
| C4 with vs against the tide, 12-02..12-24 | 3,788 / 1,713 | 12 (6 up, 6 down) | +0.135 / -0.304 | +0.439 (+3.75) | +0.397 (+2.85) | +0.041 (+0.32) | +0.564 (+3.65; 4.03) | +0.356 (+1.49) | +0.461 / 18% / +0.396 | cannot tell |
| C2 core before vs from 13:00, 10-06..11-19 | 428 / 102 | 25 | +0.187 / -0.181 | +0.369 (+2.38) | +0.378 (+2.07) | -0.009 (-0.14) | +0.361 (+2.01; 2.80) | +0.387 (+1.71) | +0.225 / 38% / +0.145 | leaning inside setups |

Every bucket's avg R w/o best day, best-day share, day-clustered t and avg R w/o top 2 days are in the per-cut tables
of section 5. Market-adjusted averages are in the same tables (secondary view).

**C3 in plain words** (the one firm result): inside the same setup, lots whose spread was a small share of the stop
did +0.13R better than lots where it was a large share (65 of 96 setups, sign test p 0.001). It holds before costs
(+0.107R, t +4.72; the cost part is +0.023R), inside setup x time bucket (+0.130R), inside (setup, session) cells
(+0.113R, t +4.80), on the later sessions (+0.171R, t +5.13), market-adjusted (+0.137R) and in the Graveyard's own
table (+0.113R, t +4.53). The spread here is the fill-time quote, not the decision-time quote the gate reads, and
"inside setups" is not "tradeable": the spread gate (PROT-01) already exists and nothing is proposed.

## 3. Pass-bar read against the registered numbers

| Registered item | Result |
|---|---|
| T1, T2 (synthetic), T6 | pass (results_a/test_output.json; T6 largest difference 3.0e-15 on the real tables) |
| T3 identity, 177 real tables | pass (largest error 1.1e-16) |
| T4 known case, targets -0.059 and -0.013 within 0.015 | **met**: -0.060R (day t -1.88) and -0.013R (day t -0.48); counts 31,533 / 204 / 30,391 |
| T5 placebo mean within 0.005R | **FAIL on C1, C3, C2** (+0.077, +0.039, +0.125); pass on C5, C4 |
| T5 size (<= 7.5% above the 5% point) | C1 9.1% (99th percentile 2.51, bar stays 2.74); C3 35.8% (bar raised to 3.53); C5 2.9%, C4 1.0%, C2 0.1% |
| T7 anchors | pass (24,865 / 6,966 / 530 / 428) |
| Firm words | 1 of 5 (C3) |
| Analyst agreement | not known to analyst A (B works blind) |

**Verdict as registered: INFRA** (T5 mean fails). If the skeptic rules T5 mis-specified and accepts T5b in its
place: **PROMISING** (1 firm word, T4 met), subject to analyst B agreeing within 0.002R and on the words. Not PASS on
either reading (3 firm words needed).

Benjamini-Hochberg 10% over the 36 description cells flags 17 (rows 13-18, 24, 25, 30-36, 38 and 39 in
section 5): every C3 row, the C4 rows on R after costs, the own-setup thirds rows, and the Graveyard C1 / C3 / C4
rows. Flags are descriptions, never a verdict or the basis of a proposal.

## 4. Deviations and declarations

None in windows, definitions, configurations or the number of scoring runs. Declared:

1. Analyst A printed all 41 configurations. PREREG section 10 gives the market-adjusted, own-setup thirds, Graveyard
   and W1 blocks to analyst B; the step brief asked A for every registered table. B still recomputes blind.
2. This file is RESULTS_A.md (section 10 calls it ANALYST_A.md).
3. Choices where the text left room, fixed in code/analyst_a/README.md before the real run: jackknife n = sessions
   with an A or B lot; "depends on setup weighting" overrides a firm or leaning word (conservative; it changes C5
   only, from "leaning which-setup"; no firm word is affected); T4 gap = the KQ-01 per-session definition; degrees of
   freedom; bucket best-day share shown only when the bucket's total R is above zero.
4. Diagnostic T5b was added before the real run (not registered; changes no verdict).
5. C1 and C3 lot counts are those of data/cut_counts.csv (frozen rounded breakpoints): 2,911 / 2,911 and 6,130 /
   6,131, against 2,910 / 2,911 and 6,132 / 6,131 in Amendment A1. All 41 configurations' lot, session and setup
   counts and V were matched to cut_counts.csv before R was read.
6. One formatting bug was fixed after the real run: on market-adjusted bucket rows (20-29) the "Avg R" column showed
   the plain R instead of the market-adjusted R. score.py was re-run unchanged otherwise; levels.csv, summary.csv,
   verdicts.csv, bh.csv, c4_cells.csv and tool_checks.json are byte-identical to the first run.
7. Before the code was committed, a column check printed the first 3 lot rows of the table (their R values were
   visible); the shuffled dry run showed the overall average R. No bucket, setup or cell average was seen before the
   committed real run.
8. Not computed: any mechanism-group, information-source or family-group figure (KQ-10 holdout untouched).

Limits: 61 sessions (21 since ARENA) is few clusters; C2 has 3 setups; C4 and C5 flags are whole-session properties,
so their inside-setup gaps compare different days; C1 / C3 / C4 are re-measured, not reproduced (no finder script);
the whatworks population included the Graveyard (rows 38-39 show it apart: Graveyard C1 pooled +0.317R, inside
+0.280R, t +3.00 on 22 sessions).

Files: code/analyst_a/ (setup_mix.py, test_setup_mix.py, score.py, make_tables.py, robust_copy.py, README.md);
results_a/ (levels.csv, summary.csv, buckets.csv, c4_cells.csv, verdicts.csv, bh.csv, tool_checks.json,
test_output.json, score_log.txt, TABLES.md).

# 5. Every registered table

## Tool checks

| Check | Result | Pass |
|---|---|---|
| T3 identity G = I + M + N on every real table | 177 tables, largest error 1.1e-16 | yes |
| T4 known case (KQ-01 skeptic 2; arena Live lots 10-06..12-24; 1 reproduction) | counts 31,533 pooled lots (anchor 31,530), 204 setups (204), 30,391 lots inside (30,388). Pooled active-minus-quiet gap -0.060R, day t -1.88, 57 sessions (target -0.059 within 0.015). Own-setup thirds -0.013R, day t -0.48 (target -0.013 within 0.015) | yes |
| T5 placebo C1 (1,000 draws) | mean F +0.0772R (sd 0.0286); share of draws with abs(t) above the 5% point (2.04) 9.1%; 99th percentile of abs(t) 2.51; Bonferroni bar 2.74 -> bar used 2.74; share of draws with abs(t of D) >= 2: 0.7%. T5b diagnostic: placebo mean of the gap inside (setup, session) cells -0.0002R; real gap inside (setup, session) cells -0.032R (t -0.35) against level-2 F +0.056R. | mean NO; size no (bar raised) |
| T5 placebo C3 (1,000 draws) | mean F +0.0385R (sd 0.0146); share of draws with abs(t) above the 5% point (2.04) 35.8%; 99th percentile of abs(t) 3.53; Bonferroni bar 2.74 -> bar used 3.53; share of draws with abs(t of D) >= 2: 1.5%. T5b diagnostic: placebo mean of the gap inside (setup, session) cells +0.0010R; real gap inside (setup, session) cells +0.113R (t +4.80) against level-2 F +0.130R. | mean NO; size no (bar raised) |
| T5 placebo C5 (1,000 draws) | mean F +0.0019R (sd 0.0487); share of draws with abs(t) above the 5% point (2.12) 2.9%; 99th percentile of abs(t) 2.43; Bonferroni bar 2.92 -> bar used 2.92; share of draws with abs(t of D) >= 2: 2.5%. | mean yes; size yes |
| T5 placebo C4 (1,000 draws) | mean F +0.0007R (sd 0.1567); share of draws with abs(t) above the 5% point (2.57) 1.0%; 99th percentile of abs(t) 2.48; Bonferroni bar 4.03 -> bar used 4.03; share of draws with abs(t of D) >= 2: 1.7%. | mean yes; size yes |
| T5 placebo C2 (1,000 draws) | mean F +0.1250R (sd 0.0616); share of draws with abs(t) above the 5% point (2.06) 0.1%; 99th percentile of abs(t) 1.74; Bonferroni bar 2.80 -> bar used 2.80; share of draws with abs(t of D) >= 2: 0.0%. T5b diagnostic: placebo mean of the gap inside (setup, session) cells +0.0041R; real gap inside (setup, session) cells +0.340R (t +2.16) against level-2 F +0.361R. | mean NO; size yes |
| T6 F = dummy-variable regression (5 primary cuts, levels 2 and 3) | largest difference 3.0e-15 | yes |
| T7 panel anchors | 24,865 / 6,966 arena lots before / since ARENA to 12-24; 530 core lots, 428 before 13:00 | yes |

T1, T2 and T6 on synthetic lots: `code/analyst_a/test_setup_mix.py` (run before any real R; output in results_a/test_output.json).

## Primary cuts (Source: Live, R after LR8 costs; arena only; order C1, C3, C5, C4, C2)

### C1 — short stop width: wide third vs tight third (PROT-10 re-measured)

Source: Live. Population: arena short lots; window PUB-1119 (2026-10-06..2026-11-19); 2,911 A lots, 2,911 B lots, 2,909 outside the gap; 33 sessions. Published gap: +0.142 (wide -0.045 minus tight -0.187). Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**; HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27, 12-24.

| Bucket | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| wide third (A) | 2,911 | 33 | -0.043 | -0.064 | n/a (total <= 0) | -0.36 | -0.086 | -0.018 | -0.100 |
| tight third (B) | 2,911 | 32 | -0.219 | -0.236 | n/a (total <= 0) | -3.71 | -0.252 | -0.123 | -0.266 |
| middle third (outside the gap) | 2,909 | 33 | -0.120 | -0.135 | n/a (total <= 0) | -3.22 | -0.151 | -0.076 | -0.180 |

| Level | Figure | Value (R) | Jackknife t | w/o best day | Best-day share | w/o top 2 days | Day removed first |
|---|---|---|---|---|---|---|---|
| 1 pooled | pooled gap G | +0.177 | +2.73 | +0.154 | 13% | +0.130 | 10-29 |
| 2 inside setup | inside part I | +0.035 | +0.41 | +0.012 | 66% | -0.021 | 10-26 |
| 2 inside setup | which-setup part W | +0.141 | +2.31 | +0.103 | 27% | +0.087 | 11-17 |
| 2 inside setup | - mix part M | +0.131 | +2.03 | +0.091 | 30% | +0.071 | 11-17 |
| 2 inside setup | - no-overlap line N | +0.010 | +0.79 | +0.004 | 61% | -0.000 | 11-19 |
| 2 inside setup | fixed-effects gap F | +0.056 | +0.63 | +0.026 | 54% | -0.004 | 10-16 |
| 2 inside setup | D = I - W | -0.106 | -0.78 | -0.026 | 75% | +0.016 | 11-17 |
| 3 inside setup x time bucket | inside part I | +0.027 | +0.35 | +0.005 | 83% | -0.019 | 11-04 |
| 3 inside setup x time bucket | which-setup part W | +0.150 | +2.34 | +0.112 | 25% | +0.085 | 11-17 |
| 3 inside setup x time bucket | - mix part M | +0.139 | +2.12 | +0.102 | 26% | +0.072 | 11-17 |
| 3 inside setup x time bucket | - no-overlap line N | +0.011 | +0.46 | +0.002 | 79% | -0.003 | 11-19 |
| 3 inside setup x time bucket | fixed-effects gap F | +0.061 | +0.69 | +0.029 | 53% | -0.002 | 10-16 |
| 3 inside setup x time bucket | D = I - W | -0.123 | -0.97 | -0.043 | 65% | -0.002 | 11-17 |

- Level 2: 112 groups, 78 with lots in both buckets (5,180 of 5,822 lots; 18 A-only, 16 B-only), V 0.50, inside share I / G +0.20. Tally (groups with >= 10 lots in each bucket): 29 groups, 3,526 lots (61%), 33 sessions; A better in 16, B better in 13, sign test p 0.711.
- Level 3: 216 groups, 122 with lots in both buckets (4,877 of 5,822 lots; 50 A-only, 44 B-only), V 0.48, inside share I / G +0.15. Tally (groups with >= 10 lots in each bucket): 31 groups, 2,617 lots (45%), 33 sessions; A better in 15, B better in 16, sign test p 1.000.
- Paired day t of the pooled gap (sessions carrying both buckets): mean per-session gap +0.192R over 32 sessions, t +2.51.

Before-cost companion (Amendment A5.1; the word rests on R after costs):

| Level | Figure | After LR8 costs | Before costs | Cost part (after - before) | Jackknife t before costs |
|---|---|---|---|---|---|
| 1 | G | +0.177 | +0.104 | +0.072 | +1.61 |
| 2 | I | +0.035 | -0.020 | +0.055 | -0.23 |
| 2 | W | +0.141 | +0.124 | +0.017 | +2.10 |
| 2 | F | +0.056 | -0.002 | +0.059 | -0.03 |
| 2 | D | -0.106 | -0.144 | +0.038 | -1.07 |
| 3 | I | +0.027 | -0.025 | +0.052 | -0.32 |
| 3 | W | +0.150 | +0.130 | +0.020 | +2.09 |
| 3 | F | +0.061 | +0.001 | +0.060 | +0.01 |
| 3 | D | -0.123 | -0.155 | +0.032 | -1.22 |

**Word: leaning which-setup.** Step 1 screen: clear. Pooled gap G +0.177R, jackknife t +2.73. I +0.035, W +0.141, D = I - W -0.106 (t -0.78); F +0.056 (t +0.63, bar 2.74). Modifier: F does not clear the Bonferroni bar. I and F differ in sign: no; word under the listed-order reading of step 3 (if steps 1-2 were clear): leaning which-setup. Level 3: inside share +0.15 against +0.20 at level 2, F +0.061 -> level 3 does not move the answer.

### C3 — spread / stop: low third vs high third (Live half of PROT-01, re-measured)

Source: Live. Population: arena lots with a quote; window PUB-1119 (2026-10-06..2026-11-19); 6,130 A lots, 6,131 B lots, 6,133 outside the gap; 33 sessions. Published gap: no single number published ("R falls steadily as spread / stop rises"). Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**; HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27, 12-24.

| Bucket | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| low third (A) | 6,130 | 33 | -0.085 | -0.096 | n/a (total <= 0) | -2.45 | -0.109 | -0.046 | -0.083 |
| high third (B) | 6,131 | 33 | -0.245 | -0.256 | n/a (total <= 0) | -10.37 | -0.256 | -0.172 | -0.247 |
| middle third (outside the gap) | 6,133 | 33 | -0.131 | -0.146 | n/a (total <= 0) | -5.34 | -0.154 | -0.077 | -0.138 |

| Level | Figure | Value (R) | Jackknife t | w/o best day | Best-day share | w/o top 2 days | Day removed first |
|---|---|---|---|---|---|---|---|
| 1 pooled | pooled gap G | +0.160 | +5.53 | +0.147 | 8% | +0.134 | 11-05 |
| 2 inside setup | inside part I | +0.123 | +5.35 | +0.110 | 11% | +0.103 | 10-22 |
| 2 inside setup | which-setup part W | +0.036 | +2.39 | +0.029 | 20% | +0.024 | 11-05 |
| 2 inside setup | - mix part M | +0.035 | +2.18 | +0.027 | 23% | +0.020 | 10-30 |
| 2 inside setup | - no-overlap line N | +0.002 | +0.50 | +0.000 | 80% | -0.001 | 11-10 |
| 2 inside setup | fixed-effects gap F | +0.130 | +5.46 | +0.116 | 11% | +0.109 | 10-22 |
| 2 inside setup | D = I - W | +0.087 | +3.30 | +0.071 | 18% | +0.063 | 10-22 |
| 3 inside setup x time bucket | inside part I | +0.121 | +5.22 | +0.108 | 11% | +0.101 | 10-22 |
| 3 inside setup x time bucket | which-setup part W | +0.039 | +2.20 | +0.031 | 20% | +0.026 | 11-05 |
| 3 inside setup x time bucket | - mix part M | +0.033 | +1.85 | +0.025 | 26% | +0.018 | 10-30 |
| 3 inside setup x time bucket | - no-overlap line N | +0.006 | +1.34 | +0.004 | 34% | +0.002 | 11-18 |
| 3 inside setup x time bucket | fixed-effects gap F | +0.130 | +5.43 | +0.116 | 11% | +0.109 | 10-22 |
| 3 inside setup x time bucket | D = I - W | +0.082 | +2.80 | +0.068 | 17% | +0.054 | 10-22 |

- Level 2: 213 groups, 181 with lots in both buckets (12,015 of 12,261 lots; 23 A-only, 9 B-only), V 0.86, inside share I / G +0.77. Tally (groups with >= 10 lots in each bucket): 96 groups, 10,563 lots (86%), 33 sessions; A better in 65, B better in 31, sign test p 0.001.
- Level 3: 393 groups, 300 with lots in both buckets (11,831 of 12,261 lots; 55 A-only, 38 B-only), V 0.83, inside share I / G +0.76. Tally (groups with >= 10 lots in each bucket): 122 groups, 9,231 lots (75%), 33 sessions; A better in 80, B better in 42, sign test p 0.001.
- Paired day t of the pooled gap (sessions carrying both buckets): mean per-session gap +0.168R over 33 sessions, t +4.91.

Before-cost companion (Amendment A5.1; the word rests on R after costs):

| Level | Figure | After LR8 costs | Before costs | Cost part (after - before) | Jackknife t before costs |
|---|---|---|---|---|---|
| 1 | G | +0.160 | +0.126 | +0.034 | +4.62 |
| 2 | I | +0.123 | +0.101 | +0.022 | +4.64 |
| 2 | W | +0.036 | +0.025 | +0.012 | +1.73 |
| 2 | F | +0.130 | +0.107 | +0.023 | +4.72 |
| 2 | D | +0.087 | +0.076 | +0.011 | +3.06 |
| 3 | I | +0.121 | +0.099 | +0.022 | +4.62 |
| 3 | W | +0.039 | +0.026 | +0.012 | +1.60 |
| 3 | F | +0.130 | +0.108 | +0.022 | +4.80 |
| 3 | D | +0.082 | +0.073 | +0.009 | +2.71 |

**Word: inside setups (firm).** Step 1 screen: clear. Pooled gap G +0.160R, jackknife t +5.53. I +0.123, W +0.036, D = I - W +0.087 (t +3.30); F +0.130 (t +5.46, bar 3.53). Modifier: inside part established (F clears the bar with G's sign). I and F differ in sign: no; word under the listed-order reading of step 3 (if steps 1-2 were clear): inside setups (firm). Level 3: inside share +0.76 against +0.77 at level 2, F +0.130 -> level 3 does not move the answer.

### C5 — since ARENA vs before

Source: Live. Population: arena lots; window TO-1224 (2026-10-06..2026-12-24); 6,966 A lots, 24,865 B lots, 0 outside the gap; 57 sessions. Published gap: +0.146 (-0.027 minus -0.173). Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**; HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27, 12-24.

| Bucket | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| since ARENA (A) | 6,966 | 17 | -0.027 | -0.042 | n/a (total <= 0) | -1.10 | -0.050 | +0.005 | -0.069 |
| before ARENA (B) | 24,865 | 40 | -0.173 | -0.182 | n/a (total <= 0) | -7.05 | -0.192 | -0.124 | -0.160 |

| Level | Figure | Value (R) | Jackknife t | w/o best day | Best-day share | w/o top 2 days | Day removed first |
|---|---|---|---|---|---|---|---|
| 1 pooled | pooled gap G | +0.145 | +2.85 | +0.110 | 25% | +0.094 | 11-25 |
| 2 inside setup | inside part I | +0.025 | +0.50 | -0.007 | > 100% | -0.028 | 11-25 |
| 2 inside setup | which-setup part W | +0.120 | +2.77 | +0.108 | 10% | +0.098 | 12-15 |
| 2 inside setup | - mix part M | +0.034 | +1.18 | +0.016 | 53% | +0.010 | 11-25 |
| 2 inside setup | - no-overlap line N | +0.086 | +2.51 | +0.074 | 14% | +0.062 | 12-17 |
| 2 inside setup | fixed-effects gap F | -0.003 | -0.05 | +0.031 | > 100% | +0.044 | 11-20 |
| 2 inside setup | D = I - W | -0.095 | -1.21 | -0.066 | 30% | -0.050 | 11-20 |
| 3 inside setup x time bucket | inside part I | +0.029 | +0.64 | +0.002 | 93% | -0.017 | 11-25 |
| 3 inside setup x time bucket | which-setup part W | +0.116 | +2.59 | +0.103 | 11% | +0.093 | 12-15 |
| 3 inside setup x time bucket | - mix part M | +0.029 | +0.93 | +0.008 | 72% | +0.002 | 11-25 |
| 3 inside setup x time bucket | - no-overlap line N | +0.087 | +2.42 | +0.075 | 14% | +0.063 | 12-17 |
| 3 inside setup x time bucket | fixed-effects gap F | -0.001 | -0.02 | +0.034 | > 100% | +0.047 | 11-20 |
| 3 inside setup x time bucket | D = I - W | -0.087 | -1.16 | -0.058 | 33% | -0.042 | 11-20 |

- Level 2: 306 groups, 143 with lots in both buckets (16,542 of 31,831 lots; 57 A-only, 106 B-only), V 0.54, inside share I / G +0.17. Tally (groups with >= 10 lots in each bucket): 85 groups, 14,405 lots (45%), 55 sessions; A better in 40, B better in 45, sign test p 0.665.
- Level 3: 550 groups, 228 with lots in both buckets (16,240 of 31,831 lots; 90 A-only, 232 B-only), V 0.52, inside share I / G +0.20. Tally (groups with >= 10 lots in each bucket): 98 groups, 13,028 lots (41%), 55 sessions; A better in 44, B better in 54, sign test p 0.363.
- Paired day t: not defined (whole-session flag: no session carries both buckets).

**Word: depends on setup weighting.** Step 1 screen: clear. Pooled gap G +0.145R, jackknife t +2.85. I +0.025, W +0.120, D = I - W -0.095 (t -1.21); F -0.003 (t -0.05, bar 2.92). Modifier: F does not clear the Bonferroni bar. I and F differ in sign: yes; word under the listed-order reading of step 3 (if steps 1-2 were clear): leaning which-setup. Level 3: inside share +0.20 against +0.17 at level 2, F -0.001 -> level 3 does not move the answer.

### C4 — with the tide vs against it (hindsight day tag; description only)

Source: Live. Population: arena lots, up and down days; window ARENA-PUB (2026-12-02..2026-12-24); 3,788 A lots, 1,713 B lots, 1,465 outside the gap; 12 sessions. Published gap: with-tide +568R vs against -482R (totals; cells +0.238 / +0.134). Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**; HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27, 12-24.

| Bucket | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| with the tide (A) | 3,788 | 12 | +0.135 | +0.110 | 25% | +2.50 | +0.086 | +0.166 | -0.081 |
| against the tide (B) | 1,713 | 12 | -0.304 | -0.338 | n/a (total <= 0) | -5.17 | -0.349 | -0.265 | -0.028 |
| flat days (outside the gap) | 1,465 | 5 | -0.121 | -0.139 | n/a (total <= 0) | -2.62 | -0.185 | -0.094 | -0.089 |

| Level | Figure | Value (R) | Jackknife t | w/o best day | Best-day share | w/o top 2 days | Day removed first |
|---|---|---|---|---|---|---|---|
| 1 pooled | pooled gap G | +0.439 | +3.75 | +0.382 | 13% | +0.344 | 12-10 |
| 2 inside setup | inside part I | +0.397 | +2.85 | +0.261 | 34% | +0.219 | 12-16 |
| 2 inside setup | which-setup part W | +0.041 | +0.32 | +0.006 | 85% | -0.003 | 12-10 |
| 2 inside setup | - mix part M | -0.065 | -1.13 | -0.017 | 73% | +0.020 | 12-16 |
| 2 inside setup | - no-overlap line N | +0.106 | +1.20 | +0.063 | 41% | +0.056 | 12-10 |
| 2 inside setup | fixed-effects gap F | +0.564 | +3.65 | +0.461 | 18% | +0.396 | 12-16 |
| 2 inside setup | D = I - W | +0.356 | +1.49 | +0.091 | 74% | +0.019 | 12-16 |
| 3 inside setup x time bucket | inside part I | +0.375 | +2.88 | +0.250 | 33% | +0.213 | 12-16 |
| 3 inside setup x time bucket | which-setup part W | +0.063 | +0.52 | +0.024 | 61% | +0.007 | 12-10 |
| 3 inside setup x time bucket | - mix part M | -0.047 | -0.88 | -0.008 | 83% | +0.033 | 12-11 |
| 3 inside setup x time bucket | - no-overlap line N | +0.110 | +1.23 | +0.065 | 41% | +0.053 | 12-10 |
| 3 inside setup x time bucket | fixed-effects gap F | +0.570 | +3.35 | +0.459 | 19% | +0.399 | 12-16 |
| 3 inside setup x time bucket | D = I - W | +0.312 | +1.40 | +0.070 | 78% | +0.006 | 12-16 |

- Level 2: 185 groups, 106 with lots in both buckets (3,460 of 5,501 lots; 60 A-only, 19 B-only), V 0.50, inside share I / G +0.91. Tally (groups with >= 10 lots in each bucket): 26 groups, 2,068 lots (38%), 12 sessions; A better in 25, B better in 1, sign test p 0.000.
- Level 3: 283 groups, 129 with lots in both buckets (3,066 of 5,501 lots; 99 A-only, 55 B-only), V 0.43, inside share I / G +0.86. Tally (groups with >= 10 lots in each bucket): 23 groups, 1,427 lots (26%), 12 sessions; A better in 22, B better in 1, sign test p 0.000.
- Paired day t of the pooled gap (sessions carrying both buckets): mean per-session gap +0.456R over 12 sessions, t +3.85.

**Word: cannot tell.** Step 1 screen: 12 sessions (< 15). Pooled gap G +0.439R, jackknife t +3.75. I +0.397, W +0.041, D = I - W +0.356 (t +1.49); F +0.564 (t +3.65, bar 4.03). Modifier: F does not clear the Bonferroni bar. I and F differ in sign: no; word under the listed-order reading of step 3 (if steps 1-2 were clear): leaning inside setups. Level 3: inside share +0.86 against +0.91 at level 2, F +0.570 -> level 3 does not move the answer.

### C2 — the 3 gap-down core setups in Testing H: before 13:00 vs from 13:00 (PROT-08)

Source: Live. Population: 3 core setups, Testing H; window PUB-1119 (2026-10-06..2026-11-19); 428 A lots, 102 B lots, 0 outside the gap; 25 sessions. Published gap: +0.355 (+0.207 minus -0.148). Rule changes inside the window: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**; HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27, 12-24.

| Bucket | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| before 13:00 (A) | 428 | 24 | +0.187 | +0.104 | 53% | -0.10 | -0.004 | +0.230 | -0.011 |
| from 13:00 (B) | 102 | 20 | -0.181 | -0.224 | n/a (total <= 0) | -0.22 | -0.257 | -0.124 | -0.303 |

| Level | Figure | Value (R) | Jackknife t | w/o best day | Best-day share | w/o top 2 days | Day removed first |
|---|---|---|---|---|---|---|---|
| 1 pooled | pooled gap G | +0.369 | +2.38 | +0.268 | 27% | +0.186 | 10-22 |
| 2 inside setup | inside part I | +0.378 | +2.07 | +0.260 | 31% | +0.149 | 10-22 |
| 2 inside setup | which-setup part W | -0.009 | -0.14 | +0.041 | > 100% | +0.073 | 11-18 |
| 2 inside setup | - mix part M | -0.009 | -0.14 | +0.041 | > 100% | +0.073 | 11-18 |
| 2 inside setup | - no-overlap line N | +0.000 | n/a | +0.000 | n/a | +0.000 | 10-16 |
| 2 inside setup | fixed-effects gap F | +0.361 | +2.01 | +0.225 | 38% | +0.145 | 10-22 |
| 2 inside setup | D = I - W | +0.387 | +1.71 | +0.248 | 36% | +0.076 | 11-18 |
| 3 inside setup x session | inside part I | +0.273 | +2.37 | +0.190 | 30% | +0.133 | 10-22 |
| 3 inside setup x session | which-setup part W | +0.096 | +0.80 | +0.026 | 73% | -0.031 | 11-11 |
| 3 inside setup x session | - mix part M | +0.177 | +1.90 | +0.115 | 35% | +0.086 | 11-11 |
| 3 inside setup x session | - no-overlap line N | -0.081 | -1.33 | -0.065 | 19% | -0.051 | 11-03 |
| 3 inside setup x session | fixed-effects gap F | +0.340 | +2.16 | +0.250 | 26% | +0.159 | 10-22 |
| 3 inside setup x session | D = I - W | +0.177 | +1.00 | +0.111 | 37% | +0.045 | 10-22 |

- Level 2: 3 groups, 3 with lots in both buckets (530 of 530 lots; 0 A-only, 0 B-only), V 0.96, inside share I / G +1.02. Tally (groups with >= 10 lots in each bucket): 3 groups, 530 lots (100%), 25 sessions; A better in 3, B better in 0, sign test p 0.250.
- Level 3: 63 groups, 30 with lots in both buckets (372 of 530 lots; 28 A-only, 5 B-only), V 0.67, inside share I / G +0.74. Tally (groups with >= 10 lots in each bucket): 1 groups, 21 lots (4%), 1 sessions; A better in 0, B better in 1, sign test p 1.000.
- Paired day t of the pooled gap (sessions carrying both buckets): mean per-session gap -0.030R over 19 sessions, t -0.17.

Level 3 here is setup x session and is a DESCRIPTION only (Amendment A5.2): 63 setup-sessions, 30 with lots on both sides of 13:00, 28 before-only, 5 after-only. Sessions where a setup was stopped for the day before 13:00 can only be before-only, so the both-sides cells leave out the worst mornings.

**Word: leaning inside setups.** Step 1 screen: clear. Pooled gap G +0.369R, jackknife t +2.38. I +0.378, W -0.009, D = I - W +0.387 (t +1.71); F +0.361 (t +2.01, bar 2.80). Modifier: F does not clear the Bonferroni bar. I and F differ in sign: no; word under the listed-order reading of step 3 (if steps 1-2 were clear): leaning inside setups. Level 3: inside share +0.74 against +1.02 at level 2, F +0.340 -> level 3 moves the answer.

## C4 side x day-type cells (Source: Live, arena; the day tag is known only at the close)

Window 12-02..12-24 (primary window, 17 sessions):

| Cell | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| long on up days | 2,107 | 6 | +0.042 | +0.012 | 77% | +0.67 | -0.028 | +0.074 | -0.094 |
| long on down days | 883 | 6 | -0.387 | -0.415 | n/a (total <= 0) | -5.92 | -0.438 | -0.348 | -0.049 |
| long on flat days | 561 | 5 | -0.020 | -0.091 | n/a (total <= 0) | -0.29 | -0.144 | +0.007 | -0.062 |
| short on up days | 830 | 6 | -0.216 | -0.278 | n/a (total <= 0) | -2.44 | -0.334 | -0.176 | -0.004 |
| short on down days | 1,681 | 6 | +0.251 | +0.216 | 30% | +3.70 | +0.168 | +0.281 | -0.064 |
| short on flat days | 904 | 5 | -0.184 | -0.184 | n/a (total <= 0) | -8.95 | -0.193 | -0.157 | -0.106 |

Window 12-02..12-31 (21 sessions):

| Cell | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| long on up days | 2,173 | 7 | +0.046 | +0.018 | 68% | +0.95 | -0.020 | +0.078 | -0.089 |
| long on down days | 1,017 | 8 | -0.390 | -0.415 | n/a (total <= 0) | -8.01 | -0.420 | -0.352 | -0.059 |
| long on flat days | 612 | 6 | -0.035 | -0.102 | n/a (total <= 0) | -0.71 | -0.152 | -0.009 | -0.067 |
| short on up days | 941 | 7 | -0.202 | -0.253 | n/a (total <= 0) | -2.59 | -0.278 | -0.163 | +0.003 |
| short on down days | 2,233 | 8 | +0.143 | +0.100 | 40% | +1.45 | +0.051 | +0.177 | -0.084 |
| short on flat days | 1,064 | 6 | -0.190 | -0.190 | n/a (total <= 0) | -10.18 | -0.199 | -0.161 | -0.117 |

Window 10-06..12-01 (before ARENA, 40 sessions):

| Cell | Lots | Sessions | Avg R after LR8 costs | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Avg R before costs | Avg market-adjusted R |
|---|---|---|---|---|---|---|---|---|---|
| long on up days | 3,316 | 13 | +0.008 | -0.038 | 501% | -0.38 | -0.054 | +0.054 | -0.124 |
| long on down days | 4,135 | 11 | -0.384 | -0.390 | n/a (total <= 0) | -7.08 | -0.420 | -0.329 | -0.120 |
| long on flat days | 4,749 | 16 | -0.106 | -0.138 | n/a (total <= 0) | -2.66 | -0.152 | -0.058 | -0.131 |
| short on up days | 4,364 | 13 | -0.470 | -0.547 | n/a (total <= 0) | -4.22 | -0.580 | -0.421 | -0.267 |
| short on down days | 3,932 | 11 | +0.115 | +0.013 | 90% | +1.13 | -0.018 | +0.166 | -0.189 |
| short on flat days | 4,369 | 16 | -0.143 | -0.184 | n/a (total <= 0) | -2.87 | -0.197 | -0.098 | -0.123 |

## The 36 description cells (level 2 unless marked; flag only, never a verdict)

p = two-sided p of the jackknife t of F (degrees of freedom as registered); BH = Benjamini-Hochberg at 10% over the 36 cells. Rows 40-41 are the W1 side table: What-if vs Live, two sources, both before costs, outside the Live table.

| n | Block | Cut | Population | Window | R view | Lots A / B | Sessions | G (t) | I (t) | W (t) | F (t) | D (t) | F w/o best day | F best-day share | F w/o top 2 days | Level-3 I | Level-3 F (t) | Tally A / B better (groups) | p of F | BH 10% |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | secondary window | C1 | arena short lots | LATER | after LR8 costs | 3,665 / 1,830 | 28 | -0.173 (-1.17) | -0.076 (-1.15) | -0.097 (-0.67) | -0.014 (-0.17) | +0.022 (+0.13) | +0.018 | > 100% | +0.054 | -0.091 | +0.016 (+0.21) | 11 / 9 (20) | 0.867 | - |
| 7 | secondary window | C1 | arena short lots | PRE | after LR8 costs | 5,029 / 3,464 | 40 | +0.062 (+0.50) | +0.019 (+0.25) | +0.043 (+0.40) | +0.051 (+0.72) | -0.024 (-0.17) | +0.028 | 45% | +0.004 | +0.018 | +0.064 (+0.94) | 21 / 14 (35) | 0.473 | - |
| 8 | secondary window | C1 | arena short lots | ARENA | after LR8 costs | 1,547 / 1,277 | 21 | -0.094 (-0.95) | -0.111 (-1.13) | +0.018 (+0.22) | -0.076 (-0.64) | -0.129 (-0.87) | -0.019 | 75% | +0.029 | -0.067 | -0.064 (-0.53) | 6 / 5 (11) | 0.528 | - |
| 9 | secondary window | C1 | arena short lots | FULL | after LR8 costs | 6,576 / 4,741 | 61 | +0.017 (+0.18) | -0.007 (-0.11) | +0.023 (+0.25) | +0.023 (+0.39) | -0.030 (-0.24) | +0.006 | 76% | -0.012 | -0.019 | +0.036 (+0.62) | 22 / 21 (43) | 0.699 | - |
| 10 | secondary window | C2 | 3 core setups, Testing H | FULL | after LR8 costs | 886 / 317 | 53 | +0.108 (+0.91) | +0.132 (+1.17) | -0.024 (-1.00) | +0.128 (+1.11) | +0.156 (+1.38) | +0.057 | 56% | +0.020 | +0.156 | +0.235 (+3.27) | 3 / 0 (3) | 0.272 | - |
| 11 | secondary window | C2 | 3 core setups, all arena accounts | FULL | after LR8 costs | 1,130 / 361 | 57 | +0.191 (+1.85) | +0.219 (+2.18) | -0.028 (-1.18) | +0.200 (+1.98) | +0.247 (+2.40) | +0.144 | 28% | +0.111 | +0.212 | +0.324 (+4.09) | 3 / 0 (3) | 0.053 | - |
| 12 | secondary window | C2 | 3 core setups, Testing H | ARENA | after LR8 costs | 306 / 183 | 21 | +0.036 (+0.27) | +0.053 (+0.42) | -0.016 (-0.65) | +0.044 (+0.34) | +0.069 (+0.59) | -0.013 | > 100% | -0.065 | +0.080 | +0.179 (+2.83) | 2 / 1 (3) | 0.740 | - |
| 13 | secondary window | C3 | arena lots with a quote | LATER | after LR8 costs | 5,900 / 4,456 | 28 | +0.117 (+2.47) | +0.165 (+4.91) | -0.047 (-1.37) | +0.171 (+5.13) | +0.212 (+4.36) | +0.155 | 9% | +0.140 | +0.152 | +0.166 (+4.97) | 57 / 16 (73) | 0.000 | FLAG |
| 14 | secondary window | C3 | arena lots with a quote | PRE | after LR8 costs | 9,000 / 7,867 | 40 | +0.152 (+4.61) | +0.135 (+5.61) | +0.016 (+0.87) | +0.140 (+5.39) | +0.119 (+4.28) | +0.130 | 7% | +0.121 | +0.132 | +0.140 (+5.39) | 87 / 40 (127) | 0.000 | FLAG |
| 15 | secondary window | C3 | arena lots with a quote | ARENA | after LR8 costs | 3,030 / 2,720 | 21 | +0.119 (+2.65) | +0.148 (+3.39) | -0.030 (-0.83) | +0.152 (+3.04) | +0.178 (+2.68) | +0.132 | 13% | +0.109 | +0.132 | +0.154 (+2.92) | 35 / 14 (49) | 0.006 | FLAG |
| 16 | secondary window | C3 | arena lots with a quote | FULL | after LR8 costs | 12,030 / 10,587 | 61 | +0.143 (+5.34) | +0.144 (+6.23) | -0.001 (-0.06) | +0.150 (+6.45) | +0.145 (+4.38) | +0.142 | 6% | +0.134 | +0.141 | +0.153 (+6.57) | 113 / 47 (160) | 0.000 | FLAG |
| 17 | secondary window | C4 | arena lots, up and down days | ARENA | after LR8 costs | 4,406 / 1,958 | 15 | +0.395 (+3.68) | +0.368 (+2.66) | +0.027 (+0.22) | +0.513 (+3.56) | +0.341 (+1.43) | +0.413 | 19% | +0.356 | +0.353 | +0.546 (+3.48) | 25 / 2 (27) | 0.012 | FLAG |
| 18 | secondary window | C4 | arena lots, up and down days | PRE | after LR8 costs | 7,248 / 8,499 | 24 | +0.494 (+3.52) | +0.378 (+3.28) | +0.117 (+1.32) | +0.479 (+4.07) | +0.261 (+1.75) | +0.378 | 21% | +0.353 | +0.367 | +0.481 (+4.25) | 70 / 9 (79) | 0.002 | FLAG |
| 19 | secondary window | C5 | arena lots | FULL | after LR8 costs | 8,040 / 24,865 | 61 | +0.124 (+2.35) | +0.000 (+0.00) | +0.124 (+2.99) | -0.046 (-0.61) | -0.123 (-1.58) | -0.004 | 91% | +0.019 | +0.003 | -0.047 (-0.62) | 38 / 47 (85) | 0.550 | - |
| 20 | market-adjusted | C1 | arena short lots | PUB-1119 | market-adjusted, after LR8 costs | 2,911 / 2,911 | 33 | +0.166 (+2.57) | +0.057 (+0.84) | +0.109 (+2.70) | +0.103 (+1.51) | -0.051 (-0.56) | +0.076 | 26% | +0.054 | +0.059 | +0.113 (+1.64) | 21 / 8 (29) | 0.141 | - |
| 21 | market-adjusted | C1 | arena short lots | FULL | market-adjusted, after LR8 costs | 6,576 / 4,741 | 61 | +0.054 (+0.87) | -0.015 (-0.29) | +0.069 (+1.66) | +0.025 (+0.52) | -0.085 (-1.18) | +0.006 | 75% | -0.011 | -0.022 | +0.034 (+0.67) | 25 / 18 (43) | 0.604 | - |
| 22 | market-adjusted | C2 | 3 core setups, Testing H | PUB-1119 | market-adjusted, after LR8 costs | 428 / 102 | 25 | +0.292 (+2.40) | +0.282 (+1.85) | +0.010 (+0.16) | +0.266 (+1.99) | +0.271 (+1.35) | +0.197 | 26% | +0.108 | +0.168 | +0.231 (+1.89) | 3 / 0 (3) | 0.059 | - |
| 23 | market-adjusted | C2 | 3 core setups, Testing H | FULL | market-adjusted, after LR8 costs | 886 / 317 | 53 | +0.086 (+1.31) | +0.094 (+1.47) | -0.008 (-0.46) | +0.087 (+1.37) | +0.102 (+1.52) | +0.054 | 38% | +0.029 | +0.069 | +0.149 (+2.42) | 2 / 1 (3) | 0.177 | - |
| 24 | market-adjusted | C3 | arena lots with a quote | PUB-1119 | market-adjusted, after LR8 costs | 6,130 / 6,131 | 33 | +0.163 (+8.22) | +0.131 (+6.94) | +0.032 (+3.01) | +0.137 (+7.54) | +0.099 (+4.23) | +0.130 | 5% | +0.123 | +0.127 | +0.137 (+6.99) | 64 / 32 (96) | 0.000 | FLAG |
| 25 | market-adjusted | C3 | arena lots with a quote | FULL | market-adjusted, after LR8 costs | 12,030 / 10,587 | 61 | +0.148 (+9.43) | +0.132 (+7.78) | +0.016 (+1.50) | +0.139 (+8.57) | +0.116 (+4.95) | +0.134 | 4% | +0.129 | +0.128 | +0.141 (+8.40) | 119 / 41 (160) | 0.000 | FLAG |
| 26 | market-adjusted | C4 | arena lots, up and down days | ARENA-PUB | market-adjusted, after LR8 costs | 3,788 / 1,713 | 12 | -0.053 (-0.94) | +0.002 (+0.04) | -0.055 (-1.04) | -0.039 (-0.49) | +0.058 (+0.65) | +0.008 | > 100% | +0.036 | +0.006 | -0.040 (-0.45) | 13 / 13 (26) | 0.644 | - |
| 27 | market-adjusted | C4 | arena lots, up and down days | ARENA | market-adjusted, after LR8 costs | 4,406 / 1,958 | 15 | -0.058 (-1.18) | -0.005 (-0.10) | -0.053 (-1.06) | -0.048 (-0.72) | +0.048 (+0.59) | -0.015 | 69% | +0.008 | -0.002 | -0.043 (-0.54) | 12 / 15 (27) | 0.499 | - |
| 28 | market-adjusted | C5 | arena lots | TO-1224 | market-adjusted, after LR8 costs | 6,966 / 24,865 | 57 | +0.091 (+3.23) | +0.049 (+1.64) | +0.041 (+1.57) | +0.057 (+2.03) | +0.008 (+0.16) | +0.042 | 27% | +0.033 | +0.051 | +0.061 (+2.23) | 50 / 35 (85) | 0.059 | - |
| 29 | market-adjusted | C5 | arena lots | FULL | market-adjusted, after LR8 costs | 8,040 / 24,865 | 61 | +0.085 (+3.06) | +0.042 (+1.49) | +0.043 (+1.74) | +0.048 (+1.65) | -0.000 (-0.00) | +0.032 | 32% | +0.024 | +0.043 | +0.049 (+1.74) | 50 / 35 (85) | 0.115 | - |
| 30 | own-setup thirds | C1 | arena short lots, setups >= 30 | PUB-1119 | after LR8 costs | 2,740 / 2,695 | 33 | +0.128 (+2.52) | +0.129 (+2.36) | -0.001 (-0.07) | +0.129 (+2.36) | +0.130 (+2.12) | +0.103 | 20% | +0.079 | +0.123 | +0.130 (+2.34) | 39 / 24 (63) | 0.025 | FLAG |
| 31 | own-setup thirds | C1 | arena short lots, setups >= 30 | FULL | after LR8 costs | 5,491 / 5,414 | 61 | +0.112 (+2.57) | +0.112 (+2.56) | +0.000 (+0.04) | +0.112 (+2.56) | +0.111 (+2.41) | +0.091 | 19% | +0.074 | +0.119 | +0.120 (+2.75) | 60 / 47 (107) | 0.013 | FLAG |
| 32 | own-setup thirds | C3 | arena lots with a quote, setups >= 30 | PUB-1119 | after LR8 costs | 5,733 / 5,813 | 33 | +0.137 (+5.50) | +0.137 (+5.89) | +0.000 (+0.07) | +0.137 (+5.90) | +0.137 (+6.00) | +0.125 | 8% | +0.118 | +0.136 | +0.136 (+5.77) | 83 / 38 (121) | 0.000 | FLAG |
| 33 | own-setup thirds | C3 | arena lots with a quote, setups >= 30 | FULL | after LR8 costs | 10,520 / 10,671 | 61 | +0.141 (+7.55) | +0.141 (+7.68) | +0.000 (+0.01) | +0.141 (+7.77) | +0.141 (+7.18) | +0.134 | 5% | +0.128 | +0.140 | +0.140 (+7.74) | 155 / 59 (214) | 0.000 | FLAG |
| 34 | graveyard | C1 | Graveyard short lots | FULL | after LR8 costs | 2,020 / 2,166 | 50 | +0.236 (+3.45) | +0.132 (+1.79) | +0.105 (+1.67) | +0.192 (+2.54) | +0.027 (+0.23) | +0.160 | 17% | +0.129 | +0.160 | +0.206 (+2.83) | 17 / 3 (20) | 0.014 | FLAG |
| 35 | graveyard | C3 | Graveyard lots with a quote | FULL | after LR8 costs | 5,271 / 5,806 | 50 | +0.135 (+4.26) | +0.121 (+4.60) | +0.014 (+0.74) | +0.113 (+4.53) | +0.106 (+3.18) | +0.106 | 7% | +0.097 | +0.117 | +0.108 (+4.40) | 51 / 22 (73) | 0.000 | FLAG |
| 36 | graveyard | C4 | Graveyard lots, up and down days | FULL | after LR8 costs | 5,150 / 5,223 | 33 | +0.537 (+6.24) | +0.529 (+6.78) | +0.009 (+0.20) | +0.608 (+6.47) | +0.520 (+5.52) | +0.561 | 8% | +0.525 | +0.500 | +0.608 (+6.50) | 44 / 7 (51) | 0.000 | FLAG |
| 37 | graveyard | C5 | Graveyard lots | FULL | after LR8 costs | 4,428 / 12,035 | 50 | +0.029 (+0.62) | -0.038 (-0.95) | +0.067 (+1.61) | -0.123 (-1.07) | -0.105 (-1.56) | -0.087 | 29% | -0.047 | -0.026 | -0.102 (-0.87) | 3 / 10 (13) | 0.297 | - |
| 38 | graveyard | C1 | Graveyard short lots | PUB-1119 | after LR8 costs | 1,027 / 1,500 | 22 | +0.317 (+3.71) | +0.264 (+2.96) | +0.053 (+0.64) | +0.280 (+3.00) | +0.211 (+1.41) | +0.236 | 16% | +0.194 | +0.283 | +0.288 (+3.15) | 13 / 1 (14) | 0.007 | FLAG |
| 39 | graveyard | C3 | Graveyard lots with a quote | PUB-1119 | after LR8 costs | 2,835 / 3,739 | 22 | +0.104 (+3.17) | +0.089 (+2.67) | +0.015 (+0.77) | +0.082 (+2.54) | +0.074 (+1.71) | +0.067 | 18% | +0.052 | +0.077 | +0.070 (+2.25) | 21 / 10 (31) | 0.019 | FLAG |
| 40 | side table W1 (What-if vs Live) | W1 | Testing H | PUB-1119 | before costs, two sources | 1,397 / 132 | 33 | +0.190 (+1.25) | +0.080 (+0.52) | +0.110 (+1.38) | +0.208 (+1.24) | -0.030 (-0.15) | +0.098 | 53% | +0.039 | +0.103 | +0.234 (+1.47) | 5 / 2 (7) | 0.223 | - |
| 41 | side table W1 (What-if vs Live) | W1 | all arena accounts | PUB-1119 | before costs, two sources | 18,397 / 1,798 | 33 | -0.014 (-0.38) | -0.031 (-0.97) | +0.017 (+0.77) | -0.045 (-1.20) | -0.047 (-1.23) | -0.031 | 32% | -0.018 | -0.038 | -0.046 (-1.25) | 36 / 41 (77) | 0.239 | - |

Before-cost companion for the C1 / C3 description cells (Amendment A5.1):

| n | Cut | Population | Window | G after / before costs | I after / before | W after / before | F after / before (t before) |
|---|---|---|---|---|---|---|---|
| 6 | C1 | arena short lots | LATER | -0.173 / -0.208 | -0.076 / -0.105 | -0.097 / -0.103 | -0.014 / -0.048 (-0.58) |
| 7 | C1 | arena short lots | PRE | +0.062 / -0.005 | +0.019 / -0.032 | +0.043 / +0.027 | +0.051 / -0.004 (-0.05) |
| 8 | C1 | arena short lots | ARENA | -0.094 / -0.129 | -0.111 / -0.137 | +0.018 / +0.008 | -0.076 / -0.107 (-0.92) |
| 9 | C1 | arena short lots | FULL | +0.017 / -0.042 | -0.007 / -0.052 | +0.023 / +0.010 | +0.023 / -0.025 (-0.41) |
| 13 | C3 | arena lots with a quote | LATER | +0.117 / +0.103 | +0.165 / +0.158 | -0.047 / -0.055 | +0.171 / +0.164 (+4.94) |
| 14 | C3 | arena lots with a quote | PRE | +0.152 / +0.121 | +0.135 / +0.117 | +0.016 / +0.004 | +0.140 / +0.121 (+4.71) |
| 15 | C3 | arena lots with a quote | ARENA | +0.119 / +0.105 | +0.148 / +0.142 | -0.030 / -0.037 | +0.152 / +0.145 (+2.91) |
| 16 | C3 | arena lots with a quote | FULL | +0.143 / +0.116 | +0.144 / +0.128 | -0.001 / -0.012 | +0.150 / +0.134 (+5.77) |
| 30 | C1 | arena short lots, setups >= 30 | PUB-1119 | +0.128 / +0.068 | +0.129 / +0.069 | -0.001 / -0.001 | +0.129 / +0.069 (+1.26) |
| 31 | C1 | arena short lots, setups >= 30 | FULL | +0.112 / +0.068 | +0.112 / +0.068 | +0.000 / +0.000 | +0.112 / +0.068 (+1.51) |
| 32 | C3 | arena lots with a quote, setups >= 30 | PUB-1119 | +0.137 / +0.115 | +0.137 / +0.115 | +0.000 / +0.000 | +0.137 / +0.115 (+5.12) |
| 33 | C3 | arena lots with a quote, setups >= 30 | FULL | +0.141 / +0.126 | +0.141 / +0.126 | +0.000 / +0.000 | +0.141 / +0.126 (+6.89) |
| 34 | C1 | Graveyard short lots | FULL | +0.236 / +0.171 | +0.132 / +0.082 | +0.105 / +0.088 | +0.192 / +0.139 (+1.89) |
| 35 | C3 | Graveyard lots with a quote | FULL | +0.135 / +0.109 | +0.121 / +0.104 | +0.014 / +0.005 | +0.113 / +0.097 (+4.11) |
| 38 | C1 | Graveyard short lots | PUB-1119 | +0.317 / +0.251 | +0.264 / +0.204 | +0.053 / +0.047 | +0.280 / +0.225 (+2.47) |
| 39 | C3 | Graveyard lots with a quote | PUB-1119 | +0.104 / +0.081 | +0.089 / +0.073 | +0.015 / +0.008 | +0.082 / +0.067 (+2.24) |

## Buckets of the description cells (standard columns)

For market-adjusted rows the first R column is the market-adjusted R after LR8 costs and the last column is the plain R after LR8 costs. Rows 40-41: R before costs; the blocked rows are What-if (NOT Live).

| n | Cut | Population | Window | Bucket | Lots | Sessions | Avg R (row's view) | Avg R w/o best day | Best-day share | Day-clustered t | Avg R w/o top 2 days | Other view |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 6 | C1 | arena short lots | LATER | wide third (A) | 3,665 | 28 | -0.188 | -0.242 | n/a (total <= 0) | -1.54 | -0.287 | market-adj -0.158 |
| 6 | C1 | arena short lots | LATER | tight third (B) | 1,830 | 28 | -0.015 | -0.060 | n/a (total <= 0) | -0.59 | -0.105 | market-adj -0.060 |
| 6 | C1 | arena short lots | LATER | middle third (outside the gap) | 2,677 | 28 | -0.175 | -0.267 | n/a (total <= 0) | -1.45 | -0.303 | market-adj -0.178 |
| 7 | C1 | arena short lots | PRE | wide third (A) | 5,029 | 40 | -0.146 | -0.183 | n/a (total <= 0) | -0.71 | -0.211 | market-adj -0.146 |
| 7 | C1 | arena short lots | PRE | tight third (B) | 3,464 | 39 | -0.208 | -0.236 | n/a (total <= 0) | -3.02 | -0.250 | market-adj -0.241 |
| 7 | C1 | arena short lots | PRE | middle third (outside the gap) | 4,172 | 40 | -0.184 | -0.242 | n/a (total <= 0) | -3.00 | -0.257 | market-adj -0.211 |
| 8 | C1 | arena short lots | ARENA | wide third (A) | 1,547 | 21 | -0.050 | -0.069 | n/a (total <= 0) | -1.27 | -0.089 | market-adj -0.090 |
| 8 | C1 | arena short lots | ARENA | tight third (B) | 1,277 | 21 | +0.044 | -0.010 | 122% | -0.52 | -0.067 | market-adj -0.037 |
| 8 | C1 | arena short lots | ARENA | middle third (outside the gap) | 1,414 | 21 | -0.037 | -0.079 | n/a (total <= 0) | -1.34 | -0.121 | market-adj -0.087 |
| 9 | C1 | arena short lots | FULL | wide third (A) | 6,576 | 61 | -0.124 | -0.150 | n/a (total <= 0) | -1.17 | -0.169 | market-adj -0.133 |
| 9 | C1 | arena short lots | FULL | tight third (B) | 4,741 | 60 | -0.140 | -0.159 | n/a (total <= 0) | -2.67 | -0.178 | market-adj -0.186 |
| 9 | C1 | arena short lots | FULL | middle third (outside the gap) | 5,586 | 61 | -0.147 | -0.188 | n/a (total <= 0) | -3.27 | -0.202 | market-adj -0.179 |
| 10 | C2 | 3 core setups, Testing H | FULL | before 13:00 (A) | 886 | 52 | +0.002 | -0.050 | 2196% | -0.74 | -0.106 | market-adj -0.063 |
| 10 | C2 | 3 core setups, Testing H | FULL | from 13:00 (B) | 317 | 42 | -0.106 | -0.152 | n/a (total <= 0) | -0.32 | -0.177 | market-adj -0.149 |
| 11 | C2 | 3 core setups, all arena accounts | FULL | before 13:00 (A) | 1,130 | 56 | +0.065 | +0.029 | 58% | +0.23 | -0.008 | market-adj -0.018 |
| 11 | C2 | 3 core setups, all arena accounts | FULL | from 13:00 (B) | 361 | 46 | -0.126 | -0.168 | n/a (total <= 0) | -0.96 | -0.190 | market-adj -0.166 |
| 12 | C2 | 3 core setups, Testing H | ARENA | before 13:00 (A) | 306 | 21 | -0.070 | -0.111 | n/a (total <= 0) | -0.54 | -0.155 | market-adj -0.058 |
| 12 | C2 | 3 core setups, Testing H | ARENA | from 13:00 (B) | 183 | 17 | -0.107 | -0.192 | n/a (total <= 0) | -0.41 | -0.242 | market-adj -0.080 |
| 13 | C3 | arena lots with a quote | LATER | low third (A) | 5,900 | 28 | -0.076 | -0.098 | n/a (total <= 0) | -0.82 | -0.109 | market-adj -0.061 |
| 13 | C3 | arena lots with a quote | LATER | high third (B) | 4,456 | 28 | -0.193 | -0.212 | n/a (total <= 0) | -4.27 | -0.238 | market-adj -0.184 |
| 13 | C3 | arena lots with a quote | LATER | middle third (outside the gap) | 4,152 | 28 | -0.133 | -0.149 | n/a (total <= 0) | -2.42 | -0.156 | market-adj -0.127 |
| 14 | C3 | arena lots with a quote | PRE | low third (A) | 9,000 | 40 | -0.111 | -0.127 | n/a (total <= 0) | -2.81 | -0.136 | market-adj -0.088 |
| 14 | C3 | arena lots with a quote | PRE | high third (B) | 7,867 | 40 | -0.263 | -0.279 | n/a (total <= 0) | -9.96 | -0.289 | market-adj -0.254 |
| 14 | C3 | arena lots with a quote | PRE | middle third (outside the gap) | 7,995 | 40 | -0.153 | -0.165 | n/a (total <= 0) | -5.87 | -0.172 | market-adj -0.149 |
| 15 | C3 | arena lots with a quote | ARENA | low third (A) | 3,030 | 21 | +0.010 | -0.002 | 123% | -0.15 | -0.017 | market-adj -0.027 |
| 15 | C3 | arena lots with a quote | ARENA | high third (B) | 2,720 | 21 | -0.108 | -0.134 | n/a (total <= 0) | -3.50 | -0.145 | market-adj -0.124 |
| 15 | C3 | arena lots with a quote | ARENA | middle third (outside the gap) | 2,290 | 21 | -0.056 | -0.065 | n/a (total <= 0) | -1.48 | -0.076 | market-adj -0.080 |
| 16 | C3 | arena lots with a quote | FULL | low third (A) | 12,030 | 61 | -0.080 | -0.091 | n/a (total <= 0) | -2.39 | -0.097 | market-adj -0.073 |
| 16 | C3 | arena lots with a quote | FULL | high third (B) | 10,587 | 61 | -0.223 | -0.231 | n/a (total <= 0) | -9.50 | -0.242 | market-adj -0.220 |
| 16 | C3 | arena lots with a quote | FULL | middle third (outside the gap) | 10,285 | 61 | -0.131 | -0.140 | n/a (total <= 0) | -5.41 | -0.145 | market-adj -0.134 |
| 17 | C4 | arena lots, up and down days | ARENA | with the tide (A) | 4,406 | 15 | +0.095 | +0.071 | 31% | +1.78 | +0.048 | market-adj -0.087 |
| 17 | C4 | arena lots, up and down days | ARENA | against the tide (B) | 1,958 | 15 | -0.300 | -0.329 | n/a (total <= 0) | -6.07 | -0.344 | market-adj -0.029 |
| 17 | C4 | arena lots, up and down days | ARENA | flat days (outside the gap) | 1,676 | 6 | -0.134 | -0.151 | n/a (total <= 0) | -3.35 | -0.192 | market-adj -0.099 |
| 18 | C4 | arena lots, up and down days | PRE | with the tide (A) | 7,248 | 24 | +0.066 | +0.010 | 86% | +0.72 | -0.010 | market-adj -0.159 |
| 18 | C4 | arena lots, up and down days | PRE | against the tide (B) | 8,499 | 24 | -0.428 | -0.463 | n/a (total <= 0) | -7.14 | -0.477 | market-adj -0.196 |
| 18 | C4 | arena lots, up and down days | PRE | flat days (outside the gap) | 9,118 | 16 | -0.124 | -0.145 | n/a (total <= 0) | -3.92 | -0.161 | market-adj -0.128 |
| 19 | C5 | arena lots | FULL | since ARENA (A) | 8,040 | 21 | -0.049 | -0.063 | n/a (total <= 0) | -1.80 | -0.070 | market-adj -0.075 |
| 19 | C5 | arena lots | FULL | before ARENA (B) | 24,865 | 40 | -0.173 | -0.182 | n/a (total <= 0) | -7.05 | -0.192 | market-adj -0.160 |
| 20 | C1 | arena short lots | PUB-1119 | wide third (A) | 2,911 | 33 | -0.100 | -0.112 | n/a (total <= 0) | -1.04 | -0.121 | after LR8 -0.043 |
| 20 | C1 | arena short lots | PUB-1119 | tight third (B) | 2,911 | 32 | -0.266 | -0.281 | n/a (total <= 0) | -5.41 | -0.294 | after LR8 -0.219 |
| 20 | C1 | arena short lots | PUB-1119 | middle third (outside the gap) | 2,909 | 33 | -0.180 | -0.191 | n/a (total <= 0) | -5.53 | -0.202 | after LR8 -0.120 |
| 21 | C1 | arena short lots | FULL | wide third (A) | 6,576 | 61 | -0.133 | -0.146 | n/a (total <= 0) | -2.18 | -0.152 | after LR8 -0.124 |
| 21 | C1 | arena short lots | FULL | tight third (B) | 4,741 | 60 | -0.186 | -0.194 | n/a (total <= 0) | -4.79 | -0.203 | after LR8 -0.140 |
| 21 | C1 | arena short lots | FULL | middle third (outside the gap) | 5,586 | 61 | -0.179 | -0.185 | n/a (total <= 0) | -6.62 | -0.190 | after LR8 -0.147 |
| 22 | C2 | 3 core setups, Testing H | PUB-1119 | before 13:00 (A) | 428 | 24 | -0.011 | -0.055 | n/a (total <= 0) | -1.63 | -0.094 | after LR8 +0.187 |
| 22 | C2 | 3 core setups, Testing H | PUB-1119 | from 13:00 (B) | 102 | 20 | -0.303 | -0.344 | n/a (total <= 0) | -1.39 | -0.373 | after LR8 -0.181 |
| 23 | C2 | 3 core setups, Testing H | FULL | before 13:00 (A) | 886 | 52 | -0.063 | -0.086 | n/a (total <= 0) | -2.37 | -0.104 | after LR8 +0.002 |
| 23 | C2 | 3 core setups, Testing H | FULL | from 13:00 (B) | 317 | 42 | -0.149 | -0.170 | n/a (total <= 0) | -1.73 | -0.185 | after LR8 -0.106 |
| 24 | C3 | arena lots with a quote | PUB-1119 | low third (A) | 6,130 | 33 | -0.083 | -0.088 | n/a (total <= 0) | -2.97 | -0.093 | after LR8 -0.085 |
| 24 | C3 | arena lots with a quote | PUB-1119 | high third (B) | 6,131 | 33 | -0.247 | -0.257 | n/a (total <= 0) | -10.57 | -0.258 | after LR8 -0.245 |
| 24 | C3 | arena lots with a quote | PUB-1119 | middle third (outside the gap) | 6,133 | 33 | -0.138 | -0.145 | n/a (total <= 0) | -6.23 | -0.149 | after LR8 -0.131 |
| 25 | C3 | arena lots with a quote | FULL | low third (A) | 12,030 | 61 | -0.073 | -0.077 | n/a (total <= 0) | -3.54 | -0.082 | after LR8 -0.080 |
| 25 | C3 | arena lots with a quote | FULL | high third (B) | 10,587 | 61 | -0.220 | -0.225 | n/a (total <= 0) | -11.96 | -0.230 | after LR8 -0.223 |
| 25 | C3 | arena lots with a quote | FULL | middle third (outside the gap) | 10,285 | 61 | -0.134 | -0.137 | n/a (total <= 0) | -7.62 | -0.141 | after LR8 -0.131 |
| 26 | C4 | arena lots, up and down days | ARENA-PUB | with the tide (A) | 3,788 | 12 | -0.081 | -0.097 | n/a (total <= 0) | -2.47 | -0.111 | after LR8 +0.135 |
| 26 | C4 | arena lots, up and down days | ARENA-PUB | against the tide (B) | 1,713 | 12 | -0.028 | -0.042 | n/a (total <= 0) | -1.07 | -0.054 | after LR8 -0.304 |
| 26 | C4 | arena lots, up and down days | ARENA-PUB | flat days (outside the gap) | 1,465 | 5 | -0.089 | -0.125 | n/a (total <= 0) | -2.02 | -0.143 | after LR8 -0.121 |
| 27 | C4 | arena lots, up and down days | ARENA | with the tide (A) | 4,406 | 15 | -0.087 | -0.101 | n/a (total <= 0) | -2.59 | -0.113 | after LR8 +0.095 |
| 27 | C4 | arena lots, up and down days | ARENA | against the tide (B) | 1,958 | 15 | -0.029 | -0.042 | n/a (total <= 0) | -1.37 | -0.052 | after LR8 -0.300 |
| 27 | C4 | arena lots, up and down days | ARENA | flat days (outside the gap) | 1,676 | 6 | -0.099 | -0.131 | n/a (total <= 0) | -2.66 | -0.147 | after LR8 -0.134 |
| 28 | C5 | arena lots | TO-1224 | since ARENA (A) | 6,966 | 17 | -0.069 | -0.078 | n/a (total <= 0) | -3.95 | -0.084 | after LR8 -0.027 |
| 28 | C5 | arena lots | TO-1224 | before ARENA (B) | 24,865 | 40 | -0.160 | -0.162 | n/a (total <= 0) | -8.98 | -0.167 | after LR8 -0.173 |
| 29 | C5 | arena lots | FULL | since ARENA (A) | 8,040 | 21 | -0.075 | -0.083 | n/a (total <= 0) | -4.10 | -0.087 | after LR8 -0.049 |
| 29 | C5 | arena lots | FULL | before ARENA (B) | 24,865 | 40 | -0.160 | -0.162 | n/a (total <= 0) | -8.98 | -0.167 | after LR8 -0.173 |
| 30 | C1 | arena short lots, setups >= 30 | PUB-1119 | own-setup favoured third (A) | 2,740 | 33 | -0.087 | -0.110 | n/a (total <= 0) | -1.84 | -0.127 | market-adj -0.137 |
| 30 | C1 | arena short lots, setups >= 30 | PUB-1119 | own-setup other third (B) | 2,695 | 33 | -0.215 | -0.233 | n/a (total <= 0) | -4.24 | -0.250 | market-adj -0.272 |
| 30 | C1 | arena short lots, setups >= 30 | PUB-1119 | middle third (outside the gap) | 3,296 | 33 | -0.090 | -0.112 | n/a (total <= 0) | -2.90 | -0.129 | market-adj -0.146 |
| 31 | C1 | arena short lots, setups >= 30 | FULL | own-setup favoured third (A) | 5,491 | 61 | -0.090 | -0.124 | n/a (total <= 0) | -1.89 | -0.141 | market-adj -0.129 |
| 31 | C1 | arena short lots, setups >= 30 | FULL | own-setup other third (B) | 5,414 | 61 | -0.202 | -0.225 | n/a (total <= 0) | -2.69 | -0.241 | market-adj -0.203 |
| 31 | C1 | arena short lots, setups >= 30 | FULL | middle third (outside the gap) | 5,998 | 61 | -0.118 | -0.147 | n/a (total <= 0) | -3.49 | -0.163 | market-adj -0.159 |
| 32 | C3 | arena lots with a quote, setups >= 30 | PUB-1119 | own-setup favoured third (A) | 5,733 | 33 | -0.097 | -0.110 | n/a (total <= 0) | -2.96 | -0.120 | market-adj -0.096 |
| 32 | C3 | arena lots with a quote, setups >= 30 | PUB-1119 | own-setup other third (B) | 5,813 | 33 | -0.234 | -0.245 | n/a (total <= 0) | -9.58 | -0.250 | market-adj -0.238 |
| 32 | C3 | arena lots with a quote, setups >= 30 | PUB-1119 | middle third (outside the gap) | 6,848 | 33 | -0.133 | -0.147 | n/a (total <= 0) | -5.61 | -0.153 | market-adj -0.137 |
| 33 | C3 | arena lots with a quote, setups >= 30 | FULL | own-setup favoured third (A) | 10,520 | 61 | -0.084 | -0.092 | n/a (total <= 0) | -2.47 | -0.097 | market-adj -0.080 |
| 33 | C3 | arena lots with a quote, setups >= 30 | FULL | own-setup other third (B) | 10,671 | 61 | -0.225 | -0.229 | n/a (total <= 0) | -9.95 | -0.235 | market-adj -0.213 |
| 33 | C3 | arena lots with a quote, setups >= 30 | FULL | middle third (outside the gap) | 11,711 | 61 | -0.120 | -0.128 | n/a (total <= 0) | -5.23 | -0.133 | market-adj -0.125 |
| 34 | C1 | Graveyard short lots | FULL | wide third (A) | 2,020 | 50 | -0.027 | -0.044 | n/a (total <= 0) | -0.60 | -0.061 | market-adj -0.079 |
| 34 | C1 | Graveyard short lots | FULL | tight third (B) | 2,166 | 50 | -0.264 | -0.281 | n/a (total <= 0) | -3.10 | -0.295 | market-adj -0.246 |
| 34 | C1 | Graveyard short lots | FULL | middle third (outside the gap) | 2,180 | 50 | -0.108 | -0.125 | n/a (total <= 0) | -1.78 | -0.137 | market-adj -0.123 |
| 35 | C3 | Graveyard lots with a quote | FULL | low third (A) | 5,271 | 50 | -0.059 | -0.068 | n/a (total <= 0) | -2.13 | -0.079 | market-adj -0.050 |
| 35 | C3 | Graveyard lots with a quote | FULL | high third (B) | 5,806 | 50 | -0.194 | -0.206 | n/a (total <= 0) | -8.13 | -0.209 | market-adj -0.191 |
| 35 | C3 | Graveyard lots with a quote | FULL | middle third (outside the gap) | 5,386 | 50 | -0.156 | -0.162 | n/a (total <= 0) | -5.35 | -0.165 | market-adj -0.142 |
| 36 | C4 | Graveyard lots, up and down days | FULL | with the tide (A) | 5,150 | 33 | +0.100 | +0.081 | 24% | +2.21 | +0.070 | market-adj -0.131 |
| 36 | C4 | Graveyard lots, up and down days | FULL | against the tide (B) | 5,223 | 33 | -0.437 | -0.454 | n/a (total <= 0) | -8.22 | -0.459 | market-adj -0.143 |
| 36 | C4 | Graveyard lots, up and down days | FULL | flat days (outside the gap) | 6,090 | 17 | -0.084 | -0.102 | n/a (total <= 0) | -2.17 | -0.113 | market-adj -0.117 |
| 37 | C5 | Graveyard lots | FULL | since ARENA (A) | 4,428 | 21 | -0.117 | -0.132 | n/a (total <= 0) | -2.61 | -0.144 | market-adj -0.111 |
| 37 | C5 | Graveyard lots | FULL | before ARENA (B) | 12,035 | 29 | -0.146 | -0.158 | n/a (total <= 0) | -6.57 | -0.164 | market-adj -0.136 |
| 38 | C1 | Graveyard short lots | PUB-1119 | wide third (A) | 1,027 | 22 | +0.036 | +0.009 | 77% | -0.05 | -0.020 | market-adj -0.097 |
| 38 | C1 | Graveyard short lots | PUB-1119 | tight third (B) | 1,500 | 22 | -0.281 | -0.300 | n/a (total <= 0) | -3.10 | -0.328 | market-adj -0.253 |
| 38 | C1 | Graveyard short lots | PUB-1119 | middle third (outside the gap) | 1,363 | 22 | -0.089 | -0.114 | n/a (total <= 0) | -1.79 | -0.138 | market-adj -0.149 |
| 39 | C3 | Graveyard lots with a quote | PUB-1119 | low third (A) | 2,835 | 22 | -0.081 | -0.102 | n/a (total <= 0) | -3.77 | -0.120 | market-adj -0.074 |
| 39 | C3 | Graveyard lots with a quote | PUB-1119 | high third (B) | 3,739 | 22 | -0.184 | -0.202 | n/a (total <= 0) | -6.73 | -0.214 | market-adj -0.186 |
| 39 | C3 | Graveyard lots with a quote | PUB-1119 | middle third (outside the gap) | 3,126 | 22 | -0.159 | -0.172 | n/a (total <= 0) | -6.32 | -0.179 | market-adj -0.151 |
| 40 | W1 | Testing H | PUB-1119 | taken: Live lots, R before costs (A) | 1,397 | 33 | -0.036 | -0.094 | n/a (total <= 0) | -1.59 | -0.135 | n/a |
| 40 | W1 | Testing H | PUB-1119 | blocked by the spread gate: What-if rows, no costs (B) | 132 | 28 | -0.226 | -0.260 | n/a (total <= 0) | -0.43 | -0.294 | n/a |
| 41 | W1 | all arena accounts | PUB-1119 | taken: Live lots, R before costs (A) | 18,397 | 33 | -0.099 | -0.109 | n/a (total <= 0) | -4.70 | -0.116 | n/a |
| 41 | W1 | all arena accounts | PUB-1119 | blocked by the spread gate: What-if rows, no costs (B) | 1,798 | 32 | -0.084 | -0.094 | n/a (total <= 0) | -0.07 | -0.107 | n/a |
