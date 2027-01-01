Educational only — not financial advice

# KQ-16 setup-mix check — BUILD

Run 2027-01-01-09 KQ, area KQ-16. Built 2027-01-01 (US market holiday) exactly as registered in PREREG.md with
Amendment 1. **Build only: no average R by bucket, setup or cell was computed, printed or looked at.** Every number
below is a lot count, a coverage rate, a breakpoint (a quantile of a lot attribute) or a match rate against an earlier
build. 0 configurations scored. Research only: no setup, exit, rule, config, account or ledger entry is touched.

## 1. What was built

Source of every lot: **Live** (journal run 1, kind `paper`, closed lots) from the 10 account journals, tips
2026-12-31 about 21:00 UTC (data/journal_tips.txt, data/hashes.txt). R = trade R after costs on one LR8 basis
(`mcf.costs.cost_r_lr8`). The what-if table is a different source (journal run 2, signals not taken) and is kept in
its own file.

| Table | Where | Rows | In git |
|---|---|---|---|
| Per-lot study table | `data/study_lots.csv.gz` | 49,368 Live lots counted once, 30 columns | yes, 1.87 MB |
| W1 side table (What-if, NOT Live) | `data/w1_whatif_blocks.csv.gz` | 3,238 spread-gate what-if blocks 10-06..11-19 | yes, 50 KB |
| Lot counts per configuration | `data/cut_counts.csv` | 41 rows (the 41 registered configurations) | yes |
| Coverage by session | `data/coverage_by_session.csv` | 61 sessions | yes |
| Frozen numbers and anchors | `data/breakpoints.json` | | yes |
| Build log | `data/build_study_log.txt` | | yes |
| Full per-lot table (79 columns) | scratch `$S/out/study_lots.parquet` | 49,368 | no (12 MB) |

`$S` = /tmp/claude-0/-home-user-MCF/db7e5a58-55f3-50b2-831a-cb27a4342ec2/scratchpad/kq

### Columns of `data/study_lots.csv.gz` (one row = one Live lot, counted once)

| Column | Meaning |
|---|---|
| acct | account key: primary (= Testing H, then Primary), testing (= Testing G, then On Deck), testing2, explore1, livelab, testingd, testinge, testingf, gen, graveyard |
| id | trade id inside that account's journal (acct + id is unique) |
| strategy | setup id (the group for level 2; copies are their own setups) |
| symbol, date | ticker; session date (ET, from the entry time) |
| hm | ET entry minute of day (590 = 09:50; 780 = 13:00); range 590..930 |
| tb3 | time bucket for level 3: `0950-1029` (hm < 630), `1030-1229` (630..749), `1230-close` (>= 750) |
| side_lbl | long / short |
| graveyard | 1 = Graveyard lot (own tables only), 0 = arena |
| arena_era | 1 = session from 2026-12-02 (ARENA rulebook), 0 = before. This is the C5 flag |
| tide3 | session tag up / down / flat: SPY 09:49 bar close to the calendar close, bands at +0.25% and -0.25% (data/spy_days.csv). Known only at the close |
| r | R after LR8 costs (the registered R) |
| r_gross | R before costs, sign x (exit - entry) / stop distance (required companion line for C1 and C3, Amendment A5.1) |
| r_adjb | market-adjusted R after costs (secondary view; beta from prior sessions only) |
| stop_pct | stop distance in % of entry price (C1 variable) |
| spread_frac | (ask - bid) / stop distance, from the fill-time quote on the lot (C3 variable); empty on 3 lots |
| c1_third | tight (stop_pct <= 0.8487) / mid / wide (> 1.6256). C1 uses short arena lots: A = wide, B = tight |
| c3_third | low (spread_frac <= 0.04782) / mid / high (> 0.09724); empty without a quote. A = low, B = high |
| c2_core | 1 = one of the 3 gap-down core setups. C2's primary population = c2_core 1 and acct primary |
| before13 | 1 = entry before 13:00 ET (hm < 780). C2: A = 1, B = 0 |
| c4_tide | with (short on a down day, long on an up day) / against / flat. C4: A = with, B = against |
| c1_own_pub, c1_own_full | own-setup thirds of stop_pct among arena short lots, window PUB-1119 / FULL: top / mid / bot, empty when the setup has under 30 such lots. A = top (widest), B = bot |
| c3_own_pub, c3_own_full | the same for spread_frac among arena lots with a quote. A = **bot** (lowest spread share), B = top |
| pk_rr | T4 only: pre-entry Parkinson range / 1R, the KQ-01 `analyst_c.py` definition (section 4) |
| pre_L, pre_n | T4 only: minutes in the pre-entry window (up to 60) and how many of them had a bar |
| t4_pool | T4 only: quiet / mid / active third of pk_rr over arena lots 10-06..12-24 (`qcut`) |
| t4_own | T4 only: the same thirds inside each setup with >= 30 such lots (`qcut` of `rank(method="first")`) |

Left out on purpose: mechanism group, information source and family group (KQ-10's holdout 12-02..12-31 is scored
once there; this run's groups are setups and setup x time cells only) and everything known only after entry (exit
reason, hold time, excursions). They remain in the scratch parquet for the skeptic.

Windows (by `date`): PUB-1119 10-06..11-19 (33 sessions); LATER 11-20..12-31 (28); PRE 10-06..12-01 (40); ARENA
12-02..12-31 (21); ARENA-PUB 12-02..12-24 (17); FULL 10-06..12-31 (61); C5's primary window 10-06..12-24 (57).

### Columns of `data/w1_whatif_blocks.csv.gz` (What-if, journal run 2: signals NOT taken, simulated, no costs)

acct, id, strategy, symbol, date, hm, tb3, side_lbl, graveyard, spread_pct_of_stop (the % in the block reason),
r_multiple (simulated outcome before costs), exit_reason, dup_all (same setup|symbol|date|HH:MM already seen in an
earlier account, all accounts), dup_arena (same, arena accounts only). The taken side of W1 is `r_gross` of the Live
lots in study_lots (same accounts, PUB-1119). Never sum these rows as "the rule cost / saved R".

### `data/cut_counts.csv`

One row per registered configuration (5 primary, 14 secondary windows, 10 market-adjusted, 4 own-setup thirds, 6
Graveyard, 2 W1 = 41): population, window, lots in A and B, lots outside the gap (middle third, flat days), sessions
(all / with A lots / with B lots), setups, setups with lots on both sides, setups with >= 10 lots each side, share of
A + B lots in those setups, sessions carrying them, and V (share of the flag's variance that sits inside setups). No
R column. Analysts should land on these lot counts before reading any R.

## 2. Commands (about 6 minutes from nothing; 80 seconds for this step alone)

```
S=<scratch dir>; RUN=research/kestrel/runs/2027-01-01-KQ-setup-mix; KQ10=research/kestrel/runs/2026-12-31-KQ-partial-pooling
# inputs (DATA.md section "REBUILD"): journals to $S/db, code-branch checkout to $S/code, pyarrow + scipy to $S/pylib,
# 61 Live-session packs + SPY patches to $S/packs
cd $S/code && PYTHONPATH=$S/pylib python3 $RUN/code/make_lots.py $S/db $S/packs $S/out $KQ10      # lots.parquet, whatif.parquet
cd $S && PYTHONPATH=$S/pylib python3 $RUN/code/build_study.py $S/out $S/packs $RUN $KQ10            # everything in section 1
```

(Use absolute paths for `$RUN` and `$KQ10`.) The output files are byte-stable (gzip written without a timestamp).
sha256: study_lots.csv.gz 31a34cc3...9854da; w1_whatif_blocks.csv.gz 1207e2d8...af63a58; cut_counts.csv
8192e2d0...c4c29d.

## 3. Coverage and drops

- 49,389 closed Live lots in the 10 journals; 0 without a finite LR8 R; **21 dropped** as the same
  setup|symbol|date|HH:MM already held in an earlier account (counted once) -> **49,368 lots**, 316 setups, 61
  sessions 2026-10-06..2026-12-31.
- Arena 32,905 (24,865 before ARENA, 8,040 since; 6,966 since to 12-24). Graveyard 16,463 (first lot 10-21), flagged,
  never pooled with the arena.
- r, r_gross, r_adjb, stop_pct, tide3: 49,368 of 49,368. spread_frac: 49,365 (**3 lots without a quote**, all in
  October, outside C3 only).
- Entries before 09:50 ET: 0.
- Pre-entry range (T4 input only): 48,936 of 49,368 lots. Missing 432 = 8 lots with under 15 minutes of window + 424
  with no bar in the window, of which 142 on 12-02 and 282 on 12-15 (short stock packs: bars end at 12:02 and 10:43
  ET). Within the T4 window (arena, to 12-24): 31,533 of 31,831. Of all pre-entry window minutes 95.64% carry a bar;
  a minute without a bar counts as zero range, as in KQ-01.
- Lot symbols missing from their session pack: 7 symbol-days (3 on 10-23, 4 on 12-15).
- What-if spread-gate blocks 10-06..11-19: 3,238 rows (arena 1,805, Graveyard 1,433); Testing H 132, none repeated;
  arena counted once 1,798. 5 of the what-if rows carry an entry time before 09:50.
- Own-setup thirds: C1 PUB-1119 keeps 8,153 of 8,731 lots in 63 setups (51 setups / 578 lots under 30 lots); C1 FULL
  16,349 of 16,903 in 107 setups; C3 PUB-1119 17,315 of 18,394 in 121 setups; C3 FULL 31,770 of 32,902 in 214 setups.
  No setup was dropped for a single-valued variable.

Coverage by session (full columns in data/coverage_by_session.csv):

| Session | Lots | Arena | Graveyard | Setups | Short | 09:50-10:29 | 10:30-12:29 | 12:30-close | Tide tag | Lots with pre-entry range | Pre-entry minutes with a bar |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 10-06 | 44 | 44 | 0 | 4 | 16 | 17 | 20 | 7 | flat | 44 of 44 | 99.9% |
| 10-07 | 16 | 16 | 0 | 4 | 9 | 8 | 4 | 4 | up | 16 of 16 | 99.5% |
| 10-08 | 48 | 48 | 0 | 10 | 42 | 13 | 16 | 19 | flat | 48 of 48 | 99.7% |
| 10-09 | 107 | 107 | 0 | 20 | 83 | 44 | 41 | 22 | up | 107 of 107 | 97.9% |
| 10-12 | 586 | 586 | 0 | 51 | 249 | 187 | 288 | 111 | flat | 586 of 586 | 98.5% |
| 10-13 | 1,036 | 1,036 | 0 | 68 | 414 | 357 | 388 | 291 | flat | 1,036 of 1,036 | 98.3% |
| 10-14 | 690 | 690 | 0 | 52 | 298 | 374 | 140 | 176 | down | 690 of 690 | 99.1% |
| 10-15 | 806 | 806 | 0 | 49 | 429 | 280 | 504 | 22 | up | 806 of 806 | 99.8% |
| 10-16 | 742 | 742 | 0 | 58 | 310 | 298 | 325 | 119 | down | 742 of 742 | 99.4% |
| 10-19 | 804 | 804 | 0 | 67 | 389 | 358 | 249 | 197 | flat | 804 of 804 | 99.1% |
| 10-20 | 483 | 483 | 0 | 60 | 336 | 181 | 185 | 117 | up | 483 of 483 | 98.9% |
| 10-21 | 696 | 349 | 347 | 58 | 271 | 298 | 285 | 113 | up | 696 of 696 | 99.4% |
| 10-22 | 662 | 381 | 281 | 64 | 369 | 165 | 391 | 106 | down | 662 of 662 | 99.4% |
| 10-23 | 635 | 361 | 274 | 64 | 202 | 219 | 346 | 70 | flat | 632 of 635 | 99.4% |
| 10-26 | 511 | 318 | 193 | 59 | 263 | 0 | 385 | 126 | up | 511 of 511 | 99.3% |
| 10-27 | 968 | 576 | 392 | 66 | 288 | 377 | 452 | 139 | up | 968 of 968 | 96.8% |
| 10-28 | 769 | 471 | 298 | 77 | 300 | 251 | 363 | 155 | up | 769 of 769 | 96.5% |
| 10-29 | 1,020 | 619 | 401 | 97 | 430 | 263 | 537 | 220 | flat | 1,020 of 1,020 | 97.1% |
| 10-30 | 813 | 452 | 361 | 87 | 287 | 201 | 339 | 273 | down | 813 of 813 | 97.7% |
| 11-02 | 838 | 443 | 395 | 90 | 295 | 298 | 332 | 208 | down | 838 of 838 | 98.3% |
| 11-03 | 737 | 315 | 422 | 70 | 256 | 207 | 359 | 171 | flat | 737 of 737 | 96.8% |
| 11-04 | 979 | 472 | 507 | 82 | 508 | 430 | 435 | 114 | flat | 979 of 979 | 99.0% |
| 11-05 | 1,276 | 932 | 344 | 102 | 615 | 248 | 635 | 393 | down | 1,276 of 1,276 | 99.4% |
| 11-06 | 1,331 | 708 | 623 | 103 | 548 | 474 | 588 | 269 | down | 1,331 of 1,331 | 98.7% |
| 11-09 | 966 | 454 | 512 | 90 | 430 | 355 | 390 | 221 | up | 966 of 966 | 97.6% |
| 11-10 | 1,294 | 665 | 629 | 95 | 548 | 385 | 601 | 308 | flat | 1,294 of 1,294 | 96.6% |
| 11-11 | 761 | 367 | 394 | 84 | 340 | 259 | 378 | 124 | up | 761 of 761 | 96.1% |
| 11-12 | 1,793 | 883 | 910 | 107 | 819 | 662 | 857 | 274 | flat | 1,793 of 1,793 | 96.4% |
| 11-13 | 1,434 | 687 | 747 | 97 | 590 | 334 | 746 | 354 | flat | 1,434 of 1,434 | 95.9% |
| 11-16 | 1,503 | 754 | 749 | 112 | 719 | 387 | 673 | 443 | down | 1,503 of 1,503 | 96.7% |
| 11-17 | 1,552 | 1,178 | 374 | 116 | 747 | 465 | 801 | 286 | down | 1,552 of 1,552 | 97.3% |
| 11-18 | 1,131 | 952 | 179 | 113 | 564 | 269 | 554 | 308 | flat | 1,131 of 1,131 | 97.3% |
| 11-19 | 1,066 | 698 | 368 | 98 | 657 | 110 | 568 | 388 | down | 1,066 of 1,066 | 97.6% |
| 11-20 | 1,467 | 1,089 | 378 | 103 | 619 | 264 | 596 | 607 | down | 1,467 of 1,467 | 98.2% |
| 11-23 | 1,232 | 965 | 267 | 101 | 602 | 288 | 551 | 393 | up | 1,232 of 1,232 | 96.4% |
| 11-24 | 1,273 | 880 | 393 | 107 | 786 | 152 | 589 | 532 | flat | 1,273 of 1,273 | 96.7% |
| 11-25 | 2,778 | 2,278 | 500 | 107 | 1,928 | 163 | 1,128 | 1,487 | up | 2,778 of 2,778 | 95.1% |
| 11-27 (half) | 672 | 490 | 182 | 63 | 304 | 272 | 356 | 44 | up | 672 of 672 | 97.3% |
| 11-30 | 592 | 356 | 236 | 73 | 255 | 94 | 269 | 229 | flat | 592 of 592 | 96.0% |
| 12-01 | 789 | 410 | 379 | 88 | 228 | 122 | 466 | 201 | flat | 789 of 789 | 96.5% |
| 12-02 | 740 | 462 | 278 | 78 | 440 | 130 | 371 | 239 | flat | 598 of 740 | 65.6% |
| 12-03 | 936 | 545 | 391 | 92 | 332 | 118 | 540 | 278 | up | 936 of 936 | 96.1% |
| 12-04 | 691 | 382 | 309 | 95 | 363 | 126 | 345 | 220 | down | 691 of 691 | 97.5% |
| 12-07 | 592 | 444 | 148 | 93 | 377 | 48 | 329 | 215 | down | 592 of 592 | 96.0% |
| 12-08 | 447 | 338 | 109 | 86 | 241 | 41 | 204 | 202 | flat | 447 of 447 | 96.8% |
| 12-09 | 816 | 482 | 334 | 94 | 404 | 161 | 306 | 349 | down | 816 of 816 | 95.0% |
| 12-10 | 562 | 425 | 137 | 75 | 310 | 114 | 236 | 212 | down | 562 of 562 | 97.2% |
| 12-11 | 703 | 482 | 221 | 88 | 173 | 70 | 515 | 118 | up | 703 of 703 | 97.0% |
| 12-14 | 634 | 417 | 217 | 104 | 356 | 82 | 271 | 281 | down | 634 of 634 | 96.9% |
| 12-15 | 575 | 414 | 161 | 90 | 369 | 41 | 291 | 243 | down | 288 of 575 | 32.5% |
| 12-16 | 768 | 575 | 193 | 113 | 243 | 63 | 248 | 457 | up | 768 of 768 | 95.2% |
| 12-17 | 990 | 607 | 383 | 108 | 242 | 162 | 499 | 329 | up | 990 of 990 | 95.6% |
| 12-18 | 838 | 469 | 369 | 104 | 328 | 150 | 485 | 203 | up | 838 of 838 | 96.0% |
| 12-21 | 334 | 217 | 117 | 83 | 188 | 68 | 167 | 99 | flat | 334 of 334 | 96.3% |
| 12-22 | 551 | 305 | 246 | 77 | 383 | 89 | 229 | 233 | flat | 551 of 551 | 94.9% |
| 12-23 | 449 | 259 | 190 | 80 | 120 | 38 | 232 | 179 | up | 449 of 449 | 90.5% |
| 12-24 (half) | 296 | 143 | 153 | 49 | 64 | 62 | 212 | 22 | flat | 296 of 296 | 91.6% |
| 12-28 | 283 | 177 | 106 | 61 | 170 | 42 | 160 | 81 | up | 283 of 283 | 93.5% |
| 12-29 | 321 | 211 | 110 | 43 | 203 | 41 | 122 | 158 | flat | 321 of 321 | 92.6% |
| 12-30 | 471 | 327 | 144 | 72 | 283 | 69 | 202 | 200 | down | 471 of 471 | 92.9% |
| 12-31 | 471 | 359 | 112 | 74 | 337 | 20 | 190 | 261 | down | 471 of 471 | 93.4% |

Things visible in the table: 11-25 holds 2,778 lots; 10-26 has no lot in the first time bucket; the two half-days
have few lots from 12:30.

## 4. Reproduction checks (counts and match rates only)

| Check | Result |
|---|---|
| Earlier KQ-10 build, `setup_session.csv` (4,775 setup x session rows, all 61 sessions) | 4,775 of 4,775 rows present on both sides; lot count equal on **100.00%**; summed R after LR8 costs equal (within 0.0005R) on **100.00%**; summed market-adjusted R equal on **100.00%** |
| T7 panel anchors (24,865 / 6,966 arena lots; 530 core lots, 428 before 13:00) | **all four match** |
| Breakpoints against Amendment A2 | this build's quantiles 0.848668 / 1.625622 (8,731 lots) and 0.047822 / 0.097237 (18,394 lots): equal to the frozen 0.8487 / 1.6256 and 0.04782 / 0.09724 at 4 significant figures |
| Amendment A1 counts, primary cuts | C2, C4, C5 equal. **C1 2,911 / 2,911 (A1: 2,910 / 2,911); C3 6,130 / 6,131 (A1: 6,132 / 6,131)**; sessions, setups and setups with >= 10 each side equal on all five. See gap 1 |
| PROT-01 block count (Testing H to 11-19) | 132, as published |
| T4 count anchors (KQ-01: 31,530 pooled lots; 204 setups, 30,388 lots inside) | 31,533 (+0.01%); 204; 30,391 (+0.01%): inside the 1% tolerance. The T4 gap itself was not read |
| What-if `r_multiple` = sign x (exit - entry) / stop distance | within 0.001R on 100.0% of the 3,238 rows (so it is on the same before-cost basis as `r_gross`) |

## 5. Known gaps and things the analysts must know

1. **Frozen breakpoints are the rounded numbers.** Amendment A2 freezes 0.8487 / 1.6256 and 0.04782 / 0.09724; the
   A1 lot counts were made with the unrounded quantiles. The flags here use the frozen numbers as written. The two
   versions differ on 1 lot for C1 (stop_pct 1.625622, mid -> wide) and 3 lots for C3 (two at 0.047822, low -> mid;
   one Graveyard lot at 0.097239, high -> mid) out of 49,368. Registered lot counts to reconcile are therefore those
   in data/cut_counts.csv. The CSV's rounded stop_pct and spread_frac reproduce both flag columns on 100% of lots.
2. **C1 / C3 / C4 are re-measured, not reproduced** (no whatworks finder script, no STRENGTHS tag script), as
   registered. The published populations for C1 / C3 included the Graveyard; the 2 Graveyard rows on PUB-1119 are in
   cut_counts.csv (rows 38, 39).
3. **C4 primary window has 12 tide sessions** (6 up, 6 down): "cannot tell" by the registered rule; only 38% of its
   lots sit in setups with >= 10 each side. Its ARENA-to-12-31 row has 15.
4. **Own-setup thirds for C3**: A (favoured) is the BOTTOM third (`bot`), since low spread share is the favoured
   side; for C1 A is `top`.
5. **W1 mixes two sources by design** (What-if vs Live, both before costs) and stays outside the Live table. Its
   "all arena accounts" row uses blocks counted once across arena accounts (`dup_arena` false, 1,798) against 18,397
   arena Live lots; the Testing H row uses 132 blocks against 1,397 Live lots. A taken lot's spread is the fill-time
   quote, a blocked row's is the decision-time quote.
6. **Short packs 12-02 and 12-15** touch only the T4 variable (424 lots without a pre-entry range, the same packs
   KQ-01 used); market-adjusted R is complete because SPY was patched for both days.
7. **Rule changes inside the windows** (print beside every table): FD windows 10-12; stacking and re-entry
   10-13/14; twin cap and -2R per-setup limit 10-20; latch and ST-A 10-23; -2R latch in Primary 10-29; CF cost
   filter 10-30; LR1 / LR3 / LR8 11-12 (rows before it carry the MODELLED LR8 cost: 27 of PUB-1119's 33 sessions);
   TSZ1 11-17; C3 rules 11-19; stop rounding and FOOTRACE-EXIT 11-20; BRAKE-BURST 11-23; **ARENA one rulebook 12-02**;
   HALT-SCALE 12-03; Friday moves to the Graveyard 12-07 / 12-14 / 12-21. Half-days 11-27 and 12-24.
8. **Analyst B** rebuilds from the raw journals in `$S/db` with its own code (PREREG section 10); this table is
   analyst A's input and the reconciliation target, not B's source. Dedup key: setup|symbol|ET date|ET entry HH:MM,
   first account kept in the order of `mcf.research.shadow_calib.BRANCHES` (primary, testing, testing2, gen, graveyard,
   livelab, explore1, testingd, testinge, testingf). All 21 dropped lots are `testing` copies of a `primary` lot, on
   10-09 (9), 10-16 (5), 10-19 (6) and 10-20 (1); none involves the Graveyard.
9. The scratch directory can be cleared by a reboot; the committed CSVs are enough for analyst A, the skeptic needs
   the rebuild in section 2 for anything beyond them.
10. No mechanism-group, information-source or family-group figure may be computed on 12-02..12-31 (KQ-10 holdout).
