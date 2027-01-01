Educational only — not financial advice

# KQ-16 setup-mix check — ADVERSARIAL SKEPTIC

Run 2027-01-01-09 KQ, area KQ-16. Written after RESULTS_A.md and RESULTS_B.md. Own code in `code/skeptic/`
(`sk_build.py`: own lot table straight from the 10 raw journals; `sk_score.py`: own split, own jackknife, own
placebos), outputs in `results_skeptic/`. Nothing from the analysts' code is imported. Research only: no setup, exit,
rule, config, account or ledger entry is touched, and no protected item is proposed for change.

**Source of every number: Live lots (journal run 1, kind `paper`), R after LR8 costs, 49,368 lots counted once, 61
sessions 2026-10-06..2026-12-31.** Arena only for the five cuts; Graveyard figures are named as such and kept apart.
Rule changes inside the windows: FD windows 10-12; stacking / re-entry 10-13/14; twin cap and -2R per-setup limit
10-20; latch and ST-A 10-23; CF cost filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8
cost); TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook
12-02**; HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27 and 12-24.

## Verdict

**INFRA, as registered** (PREREG 9.3: the T5 placebo mean fails on C1, C3 and C2; my own replication gives the same
three misses). It is not a PASS on any reading: 1 firm word of 5, and 3 are needed.

What the failure is, in plain words:

- The helper's arithmetic is right. Analyst A, analyst B and my own code agree to 4 decimals on every primary figure,
  and a placebo that shuffles the flag inside each setup centres on zero with the right error-bar size.
- The registered check is not wrong by accident either. It found something real: **the "inside setup" level still
  mixes in which sessions fill the buckets.** For C1 that session part (+0.077R) is larger than the whole inside-setup
  gap (+0.056R). For C2 it is a third of it.
- So the tool as built (pooled / setup / setup x time bucket) is one level short. It needs a setup x session print (or
  setup and session fixed effects together) before it is used on other cuts. That is a tool finding, not a trading
  proposal.

If a later design review rules the T5 mean a mis-specified check, the run reads PROMISING (1 firm word). That is not
this step's call to make after the scores are seen.

## Final numbers to report

Primary cuts, level 2 (inside setup), delete-one-session jackknife t in brackets. My numbers; they equal both
analysts' to the third decimal.

| Cut, window | Lots A / B | Sessions | Pooled G | Inside I | Which-setup W | Fixed-effects F (bar) | D = I - W | F w/o best day / best-day share / w/o top 2 | Word |
|---|---|---|---|---|---|---|---|---|---|
| C1 short stop, wide vs tight, 10-06..11-19 | 2,911 / 2,911 | 33 | +0.177 (2.73) | +0.035 (0.41) | +0.141 (2.31) | +0.056 (0.63; 2.74) | -0.106 (-0.78) | +0.026 / 54% / -0.004 | leaning which-setup |
| C3 spread / stop, low vs high, 10-06..11-19 | 6,130 / 6,131 | 33 | +0.160 (5.53) | +0.123 (5.35) | +0.036 (2.39) | +0.130 (5.46; 3.58) | +0.087 (3.30) | +0.116 / 11% / +0.109 | inside setups (firm), inside part established |
| C5 since vs before ARENA, 10-06..12-24 | 6,966 / 24,865 | 17 vs 40 | +0.145 (2.85) | +0.025 (0.50) | +0.120 (2.77) | -0.003 (-0.05; 2.92) | -0.095 (-1.21) | +0.031 / > 100% / +0.044 | depends on setup weighting |
| C4 with vs against the tide, 12-02..12-24 | 3,788 / 1,713 | 12 | +0.439 (3.75) | +0.397 (2.85) | +0.041 (0.32) | +0.564 (3.65; 4.03) | +0.356 (1.49) | +0.461 / 18% / +0.396 | cannot tell |
| C2 3 core setups in Testing H, before vs from 13:00, 10-06..11-19 | 428 / 102 | 25 | +0.369 (2.38) | +0.378 (2.07) | -0.009 (-0.14) | +0.361 (2.01; 2.80) | +0.387 (1.71) | +0.225 / 38% / +0.145 | leaning inside setups |

Count by word: firm inside 1 (C3); firm which-setup 0; leaning which-setup 1 (C1); leaning inside 1 (C2); depends on
setup weighting 1 (C5); pooled gap not re-measured 0; cannot tell 1 (C4).

Each bucket, with the standard columns (lots / sessions / avg R / avg R w/o best day / best-day share / day-clustered
t / avg R w/o top 2 days). Best-day share is not defined where a bucket's total R is not above zero.

| Bucket | Lots | Sessions | Avg R | W/o best day | Best-day share | Day t | W/o top 2 days |
|---|---|---|---|---|---|---|---|
| C1 wide | 2,911 | 33 | -0.043 | -0.064 | n/a | -0.36 | -0.086 |
| C1 tight | 2,911 | 32 | -0.219 | -0.236 | n/a | -3.71 | -0.253 |
| C3 low spread | 6,130 | 33 | -0.085 | -0.096 | n/a | -2.45 | -0.109 |
| C3 high spread | 6,131 | 33 | -0.245 | -0.256 | n/a | -10.38 | -0.256 |
| C5 since ARENA | 6,966 | 17 | -0.027 | -0.043 | n/a | -1.10 | -0.050 |
| C5 before ARENA | 24,865 | 40 | -0.173 | -0.182 | n/a | -7.05 | -0.192 |
| C4 with the tide | 3,788 | 12 | +0.135 | +0.110 | 25% | +2.50 | +0.086 |
| C4 against the tide | 1,713 | 12 | -0.304 | -0.338 | n/a | -5.17 | -0.349 |
| C2 before 13:00 | 428 | 24 | +0.187 | +0.104 | 53% (1 day) | -0.10 | -0.004 |
| C2 from 13:00 | 102 | 20 | -0.181 | -0.224 | n/a | -0.22 | -0.257 |

Four things that must travel with those numbers (all are new from this pass or sharpen what the analysts wrote):

1. **C3's firm word is mostly the arithmetic of paying the spread.** The spread at the fill is 2.9% of the stop
   distance in the low bucket and 15.7% in the high bucket. The entry fill alone sits 0.015R from the quote midpoint in
   the low bucket and 0.076R in the high bucket. Inside setups, on R before costs:
   - as booked: F +0.107 (t 4.72), D +0.076 (t 3.06);
   - with the entry marked at the midpoint: F +0.048 (t 2.11), D +0.022 (t 0.90);
   - with half the entry-time spread also given back on exits that were not target fills (an assumption; the exit
     quote is not stored): F +0.007 (t 0.32), D -0.016 (t -0.65).
   So the gap does sit inside setups, and the word stands under the registered rule. What it says is "a lot filled
   into a wide spread pays that spread", not that the same setup picks worse moves when spreads are wide. It is not a
   lead on conditions and, as A5.9 already says, nothing follows from it.
2. **C1: nothing is left inside setups.** Before costs F is -0.002 (t -0.03). Inside setup x session cells it is
   -0.032 (t -0.35). With setup and session fixed effects together it is +0.039 (t 0.40) after costs and -0.019
   before. On the 6 sessions with booked (not modelled) LR8 costs, 11-12..11-19, F is -0.187 (t -1.21); on the later
   sessions 11-20..12-31 the pooled gap itself turns round (-0.173, t -1.17; -0.046 without 11-25) and F is -0.014.
   Average cost is 0.025R in the wide bucket against 0.097R in the tight one, so 0.072R of the pooled +0.177R is
   cost; the pooled gap before costs is +0.104 (t 1.61). Re-measured only: PROT-10 is not proposed for change.
3. **C5: the pooled improvement since ARENA is a change of setup list.** 106 setups (13,535 lots) traded only before
   12-02 and averaged -0.236R; the setups trading on both sides averaged -0.097R before and -0.035R since. Inside
   setups the gap is nil (F -0.003), and its sign rests on one day: without 11-25, I is -0.007 and F -0.041, and the
   word becomes "leaning which-setup" (D -0.123, t -1.60). 100 of the 143 setups on both sides also changed account
   on 12-02; inside setup x account cells F is -0.017 (t -0.15). Rulebook and market of those weeks cannot be
   separated.
4. **C2 rests on two days.** The before-13:00 bucket's total is +80.2R; 10-22 gave +42.7R and 11-12 gave +38.8R, more
   than the total between them. Session by session (19 sessions with both sides) the mean gap is -0.030 (t -0.17).
   With setup and session fixed effects together F falls from +0.361 to +0.204 (t 1.56). The three setups' own
   before-13:00 records (Live, Testing H, 10-06..11-19):

   | Setup, before 13:00 | Lots | Sessions | Avg R | W/o best day | Best-day share | Day t | W/o top 2 days |
   |---|---|---|---|---|---|---|---|
   | L3-gap-slope-fromopen-FD | 163 | 13 | +0.219 | +0.043 | 86% | -0.44 | -0.130 |
   | RW3-gapdn-rsi5pop-flowsell-short-FD | 139 | 22 | +0.182 | +0.018 | 92% | +0.83 | -0.132 |
   | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | 126 | 23 | +0.152 | -0.023 | > 100% | +0.65 | -0.112 |

   Re-measured only: PROT-08 is not proposed for change, and no 13:00 cut-off follows.

## Check by check

| # | Check | Outcome | Numbers |
|---|---|---|---|
| 1 | Look-ahead | CONFIRMED (none found) | See below |
| 2 | Cost basis LR8 on every lot, journals not rewritten | CONFIRMED, with one known blemish that moves nothing | See below |
| 3 | Source mixing | CONFIRMED | See below |
| 4 | One-day carry | CONFIRMED (analysts' columns reproduce); C2 and C5 called out harder | See "Final numbers" items 3, 4 |
| 5 | Data gaps and dropped lots | CONFIRMED | See below |
| 6 | Setup-mix and rulebook shifts between eras | CONFIRMED for C5; C1 and C3 split by cost regime | See below |
| 7 | Multiple testing | CONFIRMED | See below |
| 8 | A vs B | CONFIRMED (no disagreement on any figure or word) | See below |
| 9 | Placebo / negative control | CHANGED (the reading of T5 and of C3); BROKEN as a tool claim: "inside setup" is not free of session effects | See below |

### 1. Look-ahead — CONFIRMED

- **Stop width (C1) uses the original stop.** On 48,970 single-exit lots, R before costs rebuilt from the journal's
  `stop` column equals the booked `r_multiple` within 0.02R on 100.0%. A stop moved after entry would break that.
- **Breakpoints** are quantiles of lot attributes over 10-06..11-19 (no R): 0.8487 / 1.6256 and 0.04782 / 0.09724.
  Applied to the later window they are a forward read.
- **Spread (C3)** is the quote at the fill, so it is known before the outcome but after the decision. It is not the
  quote the gate read. See item 1 under "Final numbers" for what that does to the reading.
- **Entries**: the earliest entry minute is 09:50 ET on all 49,368 lots. The journal date equals the ET entry date
  on every lot.
- **Beta** (market-adjusted view, secondary only): `madj_copy.py` fits on sessions strictly before the lot's session
  (`str(d) < str(day)`). Analyst B rebuilt it independently (99.4% of lots within 0.01R).
- **Tide tag (C4)** is hindsight by design and declared so. My own tag from SPY 1-minute bars (09:49 bar close to the
  15:59 bar close, 12:59 on half-days) equals the committed one on 61 of 61 sessions. Two sessions sit within 0.011
  points of the band: 10-21 (+0.254%, up) and 12-09 (-0.260%, down). 12-09 is one of C4's 6 down days, so the 12
  tide sessions could as easily be 11. C4 is "cannot tell" either way.

### 2. Cost basis — CONFIRMED

- The 10 journal files match the committed sha256 list. All 49,389 rows are run 1, kind `paper`; 0 open lots; 0 lots
  without a finite R.
- From 11-12 on, R equals booked `pnl_adj` / risk on 100.0% of lots, so the re-cost did not touch booked rows.
  Before 11-12 all 19,618 lots are re-costed; the LR8 model takes 0.038R per lot more than the booking did.
- **Blemish (analyst B's item 7, confirmed):** the loader the study table uses leaves out `meta`, so `mcf.costs`
  sees lots with several exit fills as one exit. 113 lots, all before 11-12, differ; mean absolute difference 0.013R
  on those lots, largest 0.10R. My table costs them with `meta` present. Every primary G, I, F and D is the same to 4
  decimals on both bases.
- **C1 and C3 by cost regime inside 10-06..11-19** (Live, level 2):

  | Cut | 10-06..11-11, modelled LR8 (27 sessions) | 11-12..11-19, booked LR8 (6 sessions) | 11-20..12-31, booked LR8 (28 sessions) |
  |---|---|---|---|
  | C1 pooled G | +0.170 (t 1.77) | +0.097 (t 0.81) | -0.173 (t -1.17) |
  | C1 inside-setup F | +0.131 (t 1.31) | -0.187 (t -1.21) | -0.014 (t -0.17) |
  | C3 pooled G | +0.162 (t 4.29) | +0.145 (t 3.51) | +0.118 (t 2.47) |
  | C3 inside-setup F | +0.136 (t 4.27) | +0.096 (t 2.10) | +0.171 (t 5.13) |

  C3 does not depend on the modelled cost. C1's inside part appears only where the cost is modelled.

### 3. Source mixing — CONFIRMED

- Every journal holds three run kinds (paper, what-if, shadow; 19,000 to 57,000 rows each). The study table contains
  run 1 only: my outer join on account + trade id gives 49,368 on both sides, 0 on one side only. No Shadow, Session
  replay or 2-year number appears in either results file.
- Graveyard = the 16,463 lots of the Graveyard account, flagged on 100% and outside all five cuts. W1 (What-if vs
  Live, before costs) stays a side table in both results files.
- C2 is defined on one account (Testing H) because the published cut was; it is listed last.

### 4. One-day carry — CONFIRMED

The bucket table above is my own recomputation; it matches both analysts' columns. For the gap figures, the day whose
removal shrinks each most: C1 F 10-16 (then 10-19); C3 F 10-22 (then 10-23); C5 I 11-25 (then 12-01); C4 F 12-16
(then 12-18); C2 F 10-22 (then 11-18). C4's D falls from +0.356 to +0.091 without 12-16 and to +0.019 without the top
2, so even with more sessions its split would have been one day's story.

C4 cells, Live, arena, 12-02..12-24 (hindsight tag, description only; ARENA rulebook throughout):

| Cell | Lots | Sessions | Avg R | W/o best day | Best-day share | Day t | W/o top 2 days |
|---|---|---|---|---|---|---|---|
| Shorts on down days | 1,681 | 6 | +0.251 | +0.216 | 30% | +3.70 | +0.168 |
| Longs on up days | 2,107 | 6 | +0.042 | +0.012 | 77% | +0.67 | -0.028 |
| Longs on down days | 883 | 6 | -0.387 | -0.415 | n/a | -5.92 | -0.438 |
| Shorts on up days | 830 | 6 | -0.216 | -0.278 | n/a | -2.44 | -0.334 |
| Longs on flat days | 561 | 5 | -0.020 | -0.091 | n/a | -0.29 | -0.144 |
| Shorts on flat days | 904 | 5 | -0.184 | -0.184 | n/a | -8.95 | -0.193 |

The published "longs on up days +0.134R" re-measures to +0.042R under this tag (6 up days against the published 5).

### 5. Data gaps and dropped lots — CONFIRMED

- 21 lots dropped as duplicates, all Testing G copies of a Testing H lot on 10-09 / 10-16 / 10-19 / 10-20. Dropped
  lots average -0.080R, their kept twins -0.043R: under 1R in total, unrelated to any cut.
- 3 lots without a quote (10-06 twice, 10-14) are outside C3 only.
- The short packs (12-02, 12-15) and symbols without bars touch only the T4 variable and the market-adjusted view,
  never a primary figure. Primary figures need no bars at all.
- Half-days: 11-27 is outside every primary window's inside-setup claim except C5's "before" side; 12-24 is tagged
  flat and so outside C4.
- C2's afternoon lots exist only on sessions where the setup was not already stopped for the day (A5.2). That
  selection is real and cannot be removed with this data.

### 6. Eras — CONFIRMED (C5 is a setup-list change)

- Setups before only: 106 (13,535 lots, -0.236R). Since only: 57 (1,754 lots, -0.003R). Both sides: 143.
- Of the 106 that left the arena, 34 went on trading in the Graveyard in 12-02..12-24 (2,862 Graveyard lots, -0.092R).
  Adding those lots back to the "since" bucket, as a survivorship check only (it mixes arena and Graveyard lots and
  is not a reportable figure), gives -0.046R and a gap of +0.127R against +0.145R. So the moves to the Graveyard hide
  about 0.02R of the pooled gap; most of it is the 72 setups that stopped trading altogether.
- Setups on both sides that kept the same account set: 43 (1,704 / 2,483 lots), gap +0.233 (t 0.96), +0.002 without
  11-25. Setups that changed account: 100 (3,508 / 8,847 lots), gap +0.021 (t 0.25), inside-setup F -0.048.
- Placebo for the block shape: every run of 17 consecutive sessions inside the 40 pre-ARENA sessions against the
  other 23 (24 overlapping blocks, no rulebook change inside). Pooled gaps range -0.042 to +0.118; the real +0.145 is
  outside all 24. Inside-setup F ranges -0.046 to +0.130; the real -0.003 is in the middle. The pooled step is
  unusual; the inside-setup step is not there.
- Before-ARENA bucket by sub-period: 10-06..11-11 -0.185R (13,245 lots); 11-12..12-01 -0.159R (11,620); 11-20..12-01
  -0.227R (6,468 lots, 7 sessions, day t -2.12).

### 7. Multiple testing — CONFIRMED

- Registered: 41 configurations + 1 reproduction (T4). Analyst A scored all 41 + T4; analyst B re-scored 27 of the
  same 41 (no new ones).
- Not registered, run after or beside the scores: A's T5b (3 cell-level figures), B's paired day t of F (3) and one
  placebo diagnostic, and this pass's 24 extra reads (cost and midpoint views 8, cost-regime splits 4, cell and
  two-way fixed effects 8, C5 era cuts 4). None selects a result, and none changes a word. About 72 reads of real R
  in the folder in all.
- Primary family of 5, Bonferroni 0.01 each, on the level-2 F: C1 p 0.53; **C3 p 0.000005**; C5 p 0.96; C4 p 0.015
  (5 degrees of freedom); C2 p 0.056. Only C3 clears, and it still clears if all 72 reads are charged to it
  (0.0004). Against the T5-raised bar (3.53 for A's draws, 3.58 for B's) t 5.46 clears.
- Description cells: my own Benjamini-Hochberg on A's 36 p-values flags 17, as A reports. Flags only.

### 8. A vs B — CONFIRMED

No disagreement to resolve. Lot counts, G, I, W, F, D, jackknife t's, the w/o best day columns and all five words are
the same in RESULTS_A, RESULTS_B and here (G, I, F within 0.0001R; the bar is 0.002R). The only differences are
random-draw noise in T5 (C3's raised bar 3.53 vs 3.58) and the C1 / C3 lot counts against Amendment A1 (2,911 / 2,911
and 6,130 / 6,131 from the frozen 4-figure breakpoints; 4 lots, explained in BUILD section 5.1). Both chose "depends
on setup weighting" for C5.

### 9. Placebo — CHANGED / BROKEN

Three controls, each matched to one question.

**a. The registered T5 (flag shuffled inside setup x session), 1,000 draws, my replication.**

| Cut | Placebo mean of F (bar: within 0.005R of 0) | Placebo sd | Real F | Draws with F at or above the real one | Real D | Placebo mean of D | Draws with D at or above the real one |
|---|---|---|---|---|---|---|---|
| C1 | +0.077 FAIL | 0.027 | +0.056 | 77% | -0.106 | -0.067 | 75% |
| C3 | +0.037 FAIL | 0.014 | +0.130 | 0 of 1,000 | +0.087 | -0.015 | 0 of 1,000 |
| C2 | +0.123 FAIL | 0.063 | +0.361 | 0 of 1,000 | +0.387 | +0.086 | 0 of 1,000 |

The mean is not zero because the shuffle keeps how many wide / tight (or early / late) lots each setup had on each
day, and the setup-level F still sees those day differences. Read as a reference distribution it is useful: C3's
real F and D sit beyond every draw, so its firm word is not a which-session effect; C1's inside part is entirely one.

**b. Flag shuffled inside the setup only (400 draws with the full jackknife).** Mean F -0.000 (C1), -0.002 (C3),
-0.003 (C2); share of draws beyond the two-sided 5% point 3.5%, 5.2%, 6.8%. The helper's arithmetic and error bars
are sound.

**c. Session effects removed directly (Live, same windows).**

| Cut | F inside setup (registered level 2) | F inside setup x session cells | F with setup and session fixed effects |
|---|---|---|---|
| C1 | +0.056 (t 0.63) | -0.032 (t -0.35) | +0.039 (t 0.40) |
| C3 | +0.130 (t 5.46) | +0.113 (t 4.80) | +0.126 (t 5.28) |
| C2 | +0.361 (t 2.01) | +0.340 (t 2.16) | +0.204 (t 1.56) |

**d. C4, exact relabelling** of which 6 of the 12 tide sessions are "up" (924 ways): 3 give a pooled gap at or above
the real +0.439, 1 gives an F at or above +0.564. The with-tide gap is not an accident of day labels. It is also what
a hindsight tag must produce (a long earns on a day that went up), and market-adjusted it is -0.05R.

**What is broken:** the claim that level 2 (and level 3, which moves nothing: inside share 0.15 / 0.76 / 0.20 / 0.86
against 0.20 / 0.77 / 0.17 / 0.91) isolates an inside-setup effect. It isolates "inside setup, across whatever days
the setup happened to trade each bucket". The split needs the session removed as well.

**What is changed:** C3's firm word survives every control here, but item 1 under "Final numbers" shows the gap is
about the size of the spread paid, so its content is cost arithmetic.

## Not checked

- T4 (the KQ-01 known case) was not rebuilt here; it needs the bar packs. Analyst A's -0.060 / -0.013 against
  targets -0.059 / -0.013 stands on A's run alone.
- The 36 description cells were not recomputed one by one; only the Benjamini-Hochberg step on A's p-values and the
  cells quoted above.
- The exit-side half of the midpoint view in item 1 uses the entry-time spread, because no exit quote is stored.
