Educational only — not financial advice

# KH-10 News before 09:50 as a "who is in play" tag — SKEPTIC USE (usability and costs)

Run 2026-12-31-20 KH, lane H, area KH-10. Adversarial review written after the HOLDOUT was scored once.
**Every number: bar study on Live session bars with live-ingested news stamps**, HOLDOUT = 24 sessions
2026-11-16..2026-12-23 (28,436 name-sessions, 1,113 movers), plus an **Alpaca SIP quotes sample** at 09:51:00 ET
(2,015 name-sessions, same 24 sessions). Not Live trades, not a Session replay, not a 2-year backtest. No trade
is simulated and no trade R appears; the only cost numbers are a round-trip LR8 / LR8-strict cost line (and the
measured spread) set beside a direction-free move size, 1R = 0.25 x ATR14 as in the "KH-04 bar-return event
study with costs" engine. Everything below is POST-HOC and cannot pass anything. RESEARCH ONLY.

Rule / config context: no trade number appears, so no sizing, stop or filter change inside the window touches
these rows. The 0.15R cost filter quoted in section 3 is the ARENA rulebook value (from session 2026-12-02).

**Recommended run verdict: FAIL in all three lanes, as HOLDOUT.md says. Nothing to take, no proposal.**
The tag does not lift who-moves, headline names do not move more after 09:50 than their matched controls, and
half of the flagged movers fail the live spread gate at 09:51. The fail is not an artefact of the DEV weight
and not a hidden sub-population.

## 1. Failures and corrections first

1. **U5 as written is not supported; it is corrected.** HOLDOUT.md: swapped-in names sit in price buckets
   with a slightly wider table half-spread (+0.46 bp, day t 4.10). Measured at 09:51 the swapped-in names are
   not wider: median full spread 14.9 bp against 16.4 bp for swapped-out names, per-session difference
   **−1.49 bp** (n 706, 24 sessions, w/o best −2.12, w/o top 2 −2.77, best-day share n/a, day t −0.93, carry
   t −0.71). The t of 4.10 was a t on a price-bucket table, not on spreads. Verdict: **withdrawn** (no
   difference either way).
2. **The 11:21 half-spread table understates 09:51 by about a third.** The table gave 5.9 to 6.4 bp
   half-spread; the 09:51 sample has a median half-spread of 7.9 bp (all 2,015 sampled rows), 9.7 bp for
   flagged movers. HOLDOUT.md said the table understates; this is the size.
3. **U6 was "not done"; it is done here (post-hoc, so it is a description).** Gate pass (spread <= 30 bp AND
   <= ATR14 / 16) at 09:51: swapped-in 64.1% against swapped-out 59.7%, difference **+4.33 points** (n 706,
   24 sessions, w/o best +2.67, w/o top 2 +1.13, best-day share 41%, day t 1.01, carry t 1.04). No
   difference. So 69 of 69 registered configurations now have a value; U6's is a skeptic's number.
4. **A fail that cannot be rescued by the weight.** Every weight I tried on the HOLDOUT itself is below
   zero, including the weight fitted on the HOLDOUT in-sample (section 4). HOLDOUT.md's sentence "the weight
   was fitted where the tag mostly meant results today" is true but is not the cause of the fail.
5. **My own limits.** The borrow flag is a December-2026 snapshot (not dated per session; 13.7% of rows
   class unknown, counted as not shortable). The quote sample is one instant (09:51:00), 96.8% of rows with a
   two-sided quote at most 15 s old; rows without one are kept with the quote found (pass rate 22% there
   against 62%). "Unflagged movers", "flagged non-movers" and "top 50, no headline" are seeded samples of 12 a
   session, the other groups are complete. Hit counts after the gate are small (29 and 37 movers).

## 2. Verdict per claim

| claim (HOLDOUT.md) | verdict | my number |
|---|---|---|
| A1 = −0.74 points recall@50, FAIL, no lift over the price facts | **stands** | reproduced with my own top-k and statistics: −0.74 (21.63% vs 22.37%; 239 vs 247 of 1,113 movers), n 28,436, 24 sessions, w/o best −1.06, w/o top 2 −1.38, best-day share n/a, day t −0.95, carry t −1.05 |
| B1 = +0.73, FAIL | **stands** | reproduced: +0.73 (5.10% vs 4.37%), n 6,906, w/o best +0.58, w/o top 2 +0.47, share 23%, day t 2.02, carry t 1.77 |
| C1 = +0.24, FAIL | **stands** | reproduced: +0.24 (4.44% vs 4.20%), n 6,752, w/o best +0.15, w/o top 2 +0.07, share 38%, day t 0.73, carry t 0.63 |
| "Lift only in busy names"; outside s9's top 50 nothing | **stands, strengthened** | the two best-looking descriptive rows vanish outside the list: 2 items outside top 50 −0.15 (DC2-2 was +1.79); top gap tercile outside top 50 +0.19 (DB1 was +2.57); rank 51-100 −0.49 (section 5) |
| Results headlines mark movers but add no recall (50 of 52 movers already listed) | **stands** | 154 results names, 92 in s9's top 50; of the 62 outside the list 2 were movers (3.2%, below the 3.9% base) |
| The tag behaves as a size / coverage proxy (U5 second half) | **stands** | flagged names 94.4% common + easy to borrow against 71.1% of all eligible; unflagged movers 65.4% |
| U5: swapped-in names slightly wider (+0.46 bp, t 4.10) | **withdrawn** | measured −1.49 bp full spread, t −0.93 (item 1) |
| U6 not done | **corrected: done** | +4.33 points gate pass, t 1.01 (item 3) |
| "Cannot tell a true +1.0 from zero" (MDE 2.56) | **stands**, with one addition | no weight on the tag gives a positive A1 even in-sample (section 4), so "underpowered" is not the whole reading |
| Amendment 1 legitimate | **stands** | section 6 |

## 3. Is any of it takeable?

**How wide is the tag.** 288 flagged names a session (164 to 373), a quarter of the eligible names. 14.9 of
them are movers (precision 5.18%, 358 of 6,906; base 3.91%; no headline 3.51%). s9's 50-name list has
precision 20.6%. A tag four times less precise than the list it was meant to improve is not a watch list.

**What the tag changes in the list.** 15.0 names a session swap in. Movers: 29 came in, 37 went out. After
the spread gate and the borrow flag: **11 takeable movers in, 13 takeable movers out** (24 sessions). Net
about zero on names one could actually trade.

**Spread gate and borrow at 09:51 (Alpaca SIP quotes sample; complete groups unless marked).**

| group | n | median spread | spread in R | gate pass | common + easy to borrow | both | spread + LR8 <= 0.15R |
|---|---|---|---|---|---|---|---|
| flagged movers | 353 | 19.3 bp | 0.21R | 51.3% | 93.8% | 48.7% | 24.9% |
| flagged movers outside s9's top 50 | 223 | 18.0 bp | 0.20R | 56.5% | 96.0% | 53.8% | 27.4% |
| unflagged movers (seeded) | 288 | 13.8 bp | 0.15R | 63.5% | 63.5% | 34.7% | 32.3% |
| flagged non-movers (seeded) | 288 | 14.0 bp | 0.14R | 65.3% | 96.2% | 62.5% | 40.3% |
| swapped in | 354 | 14.9 bp | 0.16R | 64.1% | 95.5% | 61.6% | 35.0% |
| swapped out | 352 | 16.3 bp | 0.18R | 59.7% | 82.1% | 44.9% | 28.7% |
| s9 top 50, headline | 463 | 18.0 bp | 0.18R | 56.2% | 93.5% | 53.6% | 30.7% |
| s9 top 50, no headline (seeded) | 288 | 15.8 bp | 0.18R | 60.8% | 79.9% | 44.4% | 25.4% |
| results-headline names in the sample | 104 | 24.7 bp | 0.24R | 47.1% | 95.2% | 45.2% | 26.9% |

- Flagged movers pass the gate LESS often than unflagged movers: 51.5% against 63.5%, **−12.09 points** (n
  641, 24 sessions, w/o best −14.29, w/o top 2 −16.20, best-day share n/a, day t −2.53, carry t −2.47). The
  names the tag marks correctly are the wide ones at 09:51.
- Of 14.7 flagged movers a session, **7.2 pass the gate and the borrow flag** (0 to 13); 5.0 of those are
  outside s9's top 50. Direction unknown for all of them.
- The only real usability plus: swapped-in names are more often common and easy to borrow, so "gate AND
  borrow" is 61.7% against 44.6%, **+17.07 points** (n 706, 24 sessions, w/o best +14.82, w/o top 2 +13.01,
  best-day share 17%, day t 3.89, carry t 4.58). It is the size / coverage proxy again (funds and unknown
  classes drop out), and it buys no movers (11 in, 13 out).
- Inside s9's top 50, headline names pass the gate no more often than no-headline names: 57.0% against
  60.8%, −3.74 points (n 751, w/o best −4.99, w/o top 2 −6.09, share n/a, day t −1.11, carry t −1.75).

**The cost line.** Round-trip LR8 (time exit, no stop) median 2.3 bp = 0.03R for flagged names, LR8-strict
5.2 bp = 0.06R (controls 0.089R against 0.075R: flagged names are cheaper on the model, day t −13.5, because
they are larger and dearer). The model line is not the binding cost at 09:51: the measured spread is. One
full spread is 0.21R for a flagged mover; spread + LR8 is 0.24R at the median, and only 25% of flagged movers
sit under the 0.15R cost filter.

## 4. The move left after 09:50 (direction-free sizes; no side, no trade, no simulator)

Readings: `rx_atr` = range expansion beyond the 09:30-09:50 range, in ATR14 (how far the day's high / low went
past the opening range); |09:51 open -> 11:21| and |09:51 open -> 15:54| in R. These are sizes with no side:
they say whether a name MOVED, not that anything could be earned. Rows with a 09:51 bar: 97.5% (27,737).

| group | n | range expansion, mean (ATR) | median | \|09:51 -> 11:21\| median | \|09:51 -> 15:54\| median | in R | LR8-strict round trip |
|---|---|---|---|---|---|---|---|
| no headline | 20,951 | 0.39 | 0.31 | 64 bp | 98 bp | 1.04R | 0.07R |
| flagged (hl_any) | 6,786 | 0.37 | 0.31 | 70 bp | 103 bp | 1.10R | 0.06R |
| results headline | 154 | 0.48 | 0.40 | 110 bp | 194 bp | 1.90R | 0.06R |
| s9 top 50, headline | 463 | 0.42 | 0.32 | 102 bp | 150 bp | 1.53R | 0.06R |
| s9 top 50, no headline | 718 | 0.36 | 0.27 | 82 bp | 114 bp | 1.27R | 0.07R |
| swapped in | 354 | 0.36 | 0.29 | 93 bp | 122 bp | 1.21R | 0.06R |
| swapped out | 352 | 0.35 | 0.27 | 77 bp | 110 bp | 1.25R | 0.08R |
| movers (y) | 1,093 | 0.89 | 0.81 | 169 bp | 238 bp | 2.64R | 0.07R |

Against matched controls (same session, gap, opening range, early volume; B1's pairs):

| reading | headline names | controls | difference | w/o best | w/o top 2 | best-day share | day t | carry t | + days |
|---|---|---|---|---|---|---|---|---|---|
| range expansion (ATR), n 6,786 | 0.37 | 0.38 | **−0.012** | −0.014 | −0.016 | n/a | −1.87 | −1.96 | 7/24 |
| \|09:51 -> 15:54\| (R) | 1.42 | 1.45 | **−0.037** | −0.046 | −0.055 | n/a | −1.33 | −1.42 | 12/24 |
| \|09:51 -> 11:21\| (R) | 0.91 | 0.89 | +0.016 | +0.011 | +0.008 | 33% | 1.40 | 1.87 | 16/24 |
| catalogue move, best decision point (ATR) | 0.49 | 0.48 | +0.003 | +0.001 | +0.000 | 58% | 0.86 | 0.92 | 14/24 |
| range expansion, non-results headlines (C1 pairs, n 6,632) | 0.37 | 0.38 | **−0.014** | −0.016 | −0.018 | n/a | −2.18 | −2.19 | 5/24 |
| range expansion, units inside s9's top 50 (n 463) | 0.41 | 0.37 | +0.038 | +0.022 | +0.009 | 45% | 1.12 | 1.46 | 14/24 |
| \|09:51 -> 15:54\| (R), units inside s9's top 50 | 1.87 | 1.75 | +0.121 | +0.073 | +0.033 | 42% | 0.96 | 1.19 | 12/24 |
| swapped-in minus swapped-out, range expansion (n 706) | 0.37 | 0.35 | +0.018 | +0.008 | −0.003 | 57% | 0.71 | 0.72 | 13/24 |
| swapped-in minus swapped-out, \|09:51 -> 15:54\| (R) | 1.66 | 1.60 | +0.068 | +0.023 | −0.011 | 68% | 0.69 | 0.75 | 11/24 |
| S1's top 50 minus s9's top 50, range expansion (n 27,737) | 0.39 | 0.39 | +0.003 | +0.000 | −0.002 | 95% | 0.45 | 0.44 | 13/24 |

**Reading.** A headline name does not move more after 09:50 than a no-headline name with the same tape: the
range expansion is a little SMALLER (−0.012 ATR, 7 sessions up of 24), the move to 15:54 is not larger, and the
S1 list holds no more movement than the s9 list. Inside the price list the headline names look a touch bigger
(+0.12R to 15:54) but the t is under 1.5 and it fades to +0.03R without two days. There is no extra move to
pay the 0.21R spread with. Plain words: **the tape has already voted; the headline adds nothing to it.**

## 5. "No lift": is it hiding a sub-population? (post-hoc, all counted)

**The weight (A1 form, points of recall@50 against s9, n 28,436, 24 sessions).**

| weight on the tag (c / b) | swaps a session | A1 | w/o best | w/o top 2 | best-day share | day t | carry t | + days |
|---|---|---|---|---|---|---|---|---|
| 0.10 | 3.1 | −0.08 | −0.28 | −0.40 | n/a | −0.25 | −0.27 | 4/24 |
| 0.25 | 8.0 | −0.36 | −0.57 | −0.70 | n/a | −0.88 | −0.98 | 6/24 |
| 0.47 (frozen, the registered A1) | 15.0 | −0.74 | −1.06 | −1.38 | n/a | −0.95 | −1.05 | 7/24 |
| 1.0 | 26.9 | −3.29 | −3.88 | −4.45 | n/a | −2.45 | −1.93 | 5/24 |
| 2.0 | 30.3 | −5.21 | −5.79 | −6.27 | n/a | −3.98 | −2.94 | 5/24 |
| 0.167, fitted on the HOLDOUT itself (in-sample) | 5.2 | **−0.72** | −0.94 | −1.09 | n/a | −1.85 | −2.06 | 3/24 |

The more weight the tag gets, the worse the list. Even the in-sample fit loses recall: the tag's small positive
logistic weight comes from the 1,000+ names far below the cut, not from names near rank 50.

**Sub-populations (B1 form unless said; points of P(mover)).**

| cell | n | unit vs control | difference | w/o best | w/o top 2 | best-day share | day t | carry t | + days |
|---|---|---|---|---|---|---|---|---|---|
| least liquid `ladv` tercile | 1,599 | 6.73 vs 5.04 | **+1.69** | +1.12 | +0.93 | 36% | 2.25 | 2.55 | 16/24 |
| middle `ladv` tercile | 2,063 | 5.49 vs 4.58 | +0.91 | +0.69 | +0.45 | 28% | 1.63 | 1.40 | 15/24 |
| most liquid `ladv` tercile | 3,244 | 4.00 vs 3.93 | +0.07 | −0.13 | −0.31 | 273% | 0.16 | 0.16 | 12/24 |
| target = up list only | 6,906 | 2.81 vs 2.42 | +0.38 | +0.26 | +0.17 | 36% | 1.70 | 1.80 | 16/24 |
| target = down list only | 6,906 | 2.86 vs 2.28 | +0.58 | +0.47 | +0.38 | 21% | 2.16 | 1.65 | 17/24 |
| common + easy to borrow only | 6,509 | 5.05 vs 4.04 | +1.00 | +0.90 | +0.81 | 14% | 2.78 | 2.01 | 19/24 |
| exactly 2 items AND outside s9's top 50 | 1,182 | 3.36 vs 3.51 | −0.15 | −0.37 | −0.57 | n/a | −0.31 | −0.27 | 9/24 |
| top gap tercile AND outside s9's top 50 | 2,044 | 3.77 vs 3.57 | +0.19 | −0.01 | −0.24 | 107% | 0.33 | 0.44 | 11/24 |
| units at s9 rank 51-100 | 406 | 8.01 vs 8.50 | −0.49 | −1.33 | −2.14 | n/a | −0.25 | −0.34 | 8/24 |
| A1 lists, recall over up-list members | 28,436 | 23.17 vs 24.50 | −1.33 | −1.74 | −2.00 | n/a | −1.36 | −1.71 | 5/24 |
| A1 lists, recall over down-list members | 28,436 | 25.00 vs 25.50 | −0.50 | −1.04 | −1.45 | n/a | −0.47 | −0.54 | 7/24 |
| A1 lists, recall over common + easy-to-borrow movers | 28,436 | — | +0.07 | −0.70 | −1.15 | 1088% | 0.06 | 0.06 | 8/24 |

**Reading.** One row has a pulse: the least liquid third (+1.69, t 2.25 / 2.55). It is 1 of 12 post-hoc
sub-population rows, under the 2.40 bar on the day t, under the 3.2 surprise rule, before the matcher's own
placebo (+0.48) is taken off, and it is where taking is hardest: flagged movers in that tercile pass the gate
35% of the time (27% with the borrow flag), median spread 34 bp, spread + LR8 0.33R (most liquid tercile: 69%,
14 bp, 0.17R). Not a lead. The names a re-order could actually pull into the list (rank 51-100) show −0.49.
Nothing is hiding.

## 6. Amendment 1: legitimate

- **Order of events (git, UTC 2027-01-01 = evening of 2026-12-31 ET).** PREREG `709ab4bd` 01:48; build
  `ad01d4f9` 02:20 (BUILD.md, counts, build code only); INFRA note `ba932e44` 02:22; **Amendment 1
  `e1702428` 02:24, PREREG.md only**; rebuild `47caf48b` 02:45; first analyst scripts `88ecc9da` 02:51;
  freeze `5ffeac72` 02:56; holdout `708b1eb6` 02:58. No analyst, freeze or holdout script exists in any
  commit before the amendment.
- **What had been printed before it.** I read all 372 values of the first `build/build_counts.json`: row,
  session, name and headline counts, file hashes, label counts per session. No mover rate, recall or precision
  by any feature. The build code holds one per-session table of counts (`n_E`, `n_y`, `n_hl_any`), no cross of
  a feature with the label.
- **Both changes are drafting fixes.** (a) 25 up + 25 down with 11 names on both is a complete target, 39
  distinct names is a count of overlap. (b) s9 was fitted on KH-04's label `y`; the `y1530` side check gives
  the same four answers (−0.74 / −1.10 / +0.76 / +0.27).
- **It could not have helped a result.** Old reading (drop DEV 2026-10-30, refit S1 on 15 sessions, c / b
  0.479 against 0.469): A1 on the HOLDOUT = **−0.74** (n 28,436, 24 sessions, w/o best −1.06, w/o top 2
  −1.38, share n/a, day t −0.95, carry t −1.05; 8 list names differ in 24 sessions). B1 and C1 carry no fitted
  weight, so the DEV session cannot move them. The run failed either way.
- Limit of this check: commit times and file contents, not what anyone looked at on screen.

## 7. Configurations and requests

- **34 extra post-hoc configurations** by this skeptic (X01-X34; `skeptic_use/01_posthoc_cells.csv`,
  `03_posthoc_cells.csv`): 1 amendment sensitivity, 5 weights, 12 sub-populations, 11 direction-free size
  rows, 5 quote-sample rows. X30 is the registered U6, done post-hoc. Level tables (sections 3 and 4) and the
  three reproductions are not configurations. None can pass anything.
- Run total with this review: 81 + 34 = **115 configurations tried** (the other two skeptics count their own).
- **Alpaca: 137 GET** (historical quotes endpoint only, 6 probe + 131, 2.0 s apart, at most 30 in any minute,
  0 rate-limit answers). MarcoFlow 0. Locked block and sessions after 2026-12-23 not read. No file outside
  this run folder and scratch was written; no git add / commit / push by this skeptic.

## 8. Files

- `code/skeptic_use_common.py`, `code/skeptic_use_01_bars.py`, `code/skeptic_use_02_quotes_sample.py`,
  `code/skeptic_use_03_gate.py`
- `skeptic_use/01_out.txt`, `01_counts_per_session.csv`, `01_move_and_cost_levels.csv`, `01_posthoc_cells.csv`
- `skeptic_use/02_quotes_pull_log.json`
- `skeptic_use/03_out.txt`, `03_gate_by_group.csv`, `03_takeable_flagged_movers_per_session.csv`,
  `03_posthoc_cells.csv`, `03_quote_sample_rows.csv`
