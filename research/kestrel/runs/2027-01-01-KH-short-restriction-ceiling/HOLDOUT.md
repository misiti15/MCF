Educational only — not financial advice

# KH-16 How much of the day's big down-moves can a short seller take? — HOLDOUT (scored once)

Run 2027-01-01-14 KH, lane H (Move Hunt), area KH-16. Holdout run 2027-01-01 16:03 ET (21:03:30-21:03:42 UTC,
market holiday) by `code/freeze_holdout.py holdout` (sha256 `61ba644e626e…`, recorded in `FROZEN.md` section 9
before the run), exclusive marker `holdout/RUN_ONCE.json`. The three analysts' frozen scorers were imported
unchanged (hashes verified before any holdout row was read). **One run, exit code 0, no crash, no fix, no
re-run, no changed definition.** Alpaca requests: 0. MarcoFlow: 0. Locked block 2024-11-01..2025-02-28 not read
(every frame asserted inside 2026-06-01..2026-12-23). Nothing was committed by this stage.

Sources. Every number is a **bar study**. DEV = 2-year history bars, 2025-04-07..2026-05-21, 280 sessions
(survivor-biased). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions: 88 on **2-year history bars** (to 2026-10-05,
survivor-biased) + 53 on **Live session bars** (from 2026-10-06; 52 with a dated borrow flag). Rows A8 = Live list
(stored Move Hunt catalogue), Live session bars. Trade rows (lane C only): engine "bar study" (KH-04 bar-return
event study with costs), short at the first bar open 09:51..09:55, 1R = 0.25 x atr14, 1R stop, exit at +89
minutes, costs LR8 (`mcf.costs`), LR8-strict and "at the quote" beside. Not Live trades, not a 2-year backtest,
not a 2-year screen. Rule-change context: none applies to a bar study; the only seam in the window is the bar
tier at 2026-10-06, shown on every row.

Statistics: per-session values; "w/o best day" / "w/o top 2" drop the largest sessions (lane B: the sessions
adding most in the direction of the mean); t = day-clustered t / carry t (Newey-West, 5 lags), for A1, A2, C1
against the 5-point null. Gate for the 8 tests: both t >= 2.50. Any other row is description (a surprise needs
|day t| >= 3.2 and is only a lead).

## In plain words (failures first)

1. **Lane A, the ceiling on the 25 daily down-moves: FAIL, meaning "the cut is small".** On the liquid,
   ATR-ranked list only **4.7% of the move size is blocked** by the short-sale restriction at the ideal entry
   (Live session bars, 53 sessions; bar 10). A short seller could take about **95%** of that list's size as far
   as the restriction goes, and about **89%** once that morning's easy-to-borrow flag is added.
2. **Carry-over from yesterday's trip does not pile onto today's list** (A3 −0.36 points, t −0.38): not shown.
3. **Lane B, stall or continue: FAIL, meaning "nothing visible".** A name that trips the 10% line moves over the
   next 30 minutes like matched names that fell 7-9.5% and stayed above it: −0.0025 atr14 (t −0.15; interval
   −0.034 to +0.029, inside the ±0.05 bar). The two bar tiers disagree in sign. Day 2 is the same: −0.015 (t −0.89).
4. **Lane C, research short lists: PASS, but read it narrowly.** Of the big down-movers a frozen 09:50 list
   flags and that still have 1R of fall left, **16.6% cannot be market-shorted at 09:51** (52 Live-tier sessions,
   300 names, t 3.66 / 3.69 against 5 points; bar 10). Two thirds of that is the restriction (10.8 points, which
   alone does not clear the t gate: 2.42 / 2.05), one third is the borrow flag. It is a correction to capture
   counts, not a trade: the same list shorted after costs is still negative (−0.093R LR8, −0.287R at the quote).
5. The proxy check came back strongly: names the bar proxy calls restricted show **16.7 times** the short-exempt
   share of other names (13 sessions, every one between 10x and 30x). The proxy is validated; no verdict is capped.
6. The size of the cut depends on how a "big down-move" is measured, by a factor of seven: 4.7% blocked on the
   ATR-ranked liquid list, 25% when the same names are ranked in %, 35% on the wider universe ranked in %, and
   42% of a whole-day %-ranked fall lies after the trip.
7. Weak points of this holdout: lane A's and lane C's primary cells have no DEV leg on their own tier; C1 rests
   on 5.8 names a session (median session 3.8 points, sd 22.9, MDE 7.9 points); 4 of 52 borrow snapshots were
   built at or after 09:50; class is one undated snapshot.

## 1. Verdicts

| lane | cell | verdict | one line |
|---|---|---|---|
| A ceiling | A1 | **FAIL** (small effect; M1 stands) | blocked size at the ideal entry 4.66 points (t −0.35 / −0.31 against 5; 95% interval 2.78 .. 6.54, does not reach the 10-point bar). DEV 5.05 |
| B stall or continue | B1 | **FAIL** (no visible stall or continuation at the line) | −0.0025 atr14 (t −0.15 / −0.16; interval −0.034 .. +0.029); DEV +0.0003. S1, S2, S3, S4 fail |
| C capture | C1 | **PASS** (research short lists overstate capture by a material amount) | 16.63 points not takeable (t 3.66 / 3.69 against 5; interval 10.40 .. 22.86); K1, K2, K3 hold; proxy validated |

**Run verdict: A FAIL / B FAIL / C PASS** (never averaged). A lane-C PASS is a measured correction for Move Hunt
capture tables (at most measurement plumbing); it is not a setup, gate or filter, and the short form it sits on
stays negative after costs. INFRA: none (section 6).

Secondary readings: A2 (size under restriction) 6.11 points, under its 15-point bar. A3 / M3 "not shown". B2
(day 2) −0.015, under its 0.10 bar. M4 (dropping untakeable rows lowers R) "not shown": +0.001R, t 1.26.

## 2. The takeable ceiling (headline numbers; description, reported whatever the verdict)

| what (per-session mean; pooled in brackets) | DEV 2y (280) | HOLDOUT Live (53) | HOLDOUT 2y (88) |
|---|---|---|---|
| D950 size blocked at the ideal entry (A1) | 5.05 (5.35) | **4.66** (4.67) | 3.66 (3.53) |
| D950 size under restriction, incl. after a trip during the move (A2) | 6.72 (7.25) | **6.11** (6.37) | 4.80 (4.67) |
| **Takeable, restriction only: ideal entry / late entrant** | 94.9% / 93.3% | **95.3% / 93.9%** | 96.3% / 95.2% |
| D950 rows restricted at the entry (A4a) = carried + opened under + tripped earlier | 4.99 = 1.54 + 1.47 + 1.97 | **4.68 = 1.36 + 2.11 + 1.21** | 3.55 = 1.11 + 0.88 + 1.56 |
| D950 rows not shortable / easy-to-borrow that morning (A14a; by size A14b) | no dated flag | **6.69** (6.34 by size pooled; 6.70 mean) | no dated flag |
| rows both restricted and not borrowable (A14c) | | 0.85 | |
| **TAKE: size takeable with restriction AND dated borrow flag (A14d)** | | **89.36%** (89.51) | |
| catalogue-definition list CAT: blocked / under restriction (A7a / A7b) | 4.63 / 6.44 | 4.67 / 6.20 | 3.10 / 4.46 |
| same liquid names ranked in % (A7c / A7d) | 18.61 / 22.18 | **25.46 / 29.65** | 28.38 / 31.99 |
| wider universe ranked in % (A7e / A7f) | 26.55 / 31.99 | **35.14 / 41.43** | 34.97 / 39.96 |
| whole-day fall after the trip: ATR-ranked / %-ranked (A7g / A7h) | 15.18 / 30.45 | **17.62 / 41.82** | 14.38 / 37.41 |
| stored Live catalogue rows restricted at their decision minute (A8a `all` / A8b `tradable` / A8c `lite-1m`) | | 7.80% / 5.90% / 0.92% (500 / 511 / 325 rows; 20 / 21 / 13 sessions) | |
| research short list, names a session: flagged and on the 25 → >= 1R left → not restricted → borrow ok → common (C2a-d) | 7.85 → 6.75 → 5.99 → 5.06 → 4.86 (undated flag) | **6.56 → 5.77 → 5.04 → 4.79 → 4.29** (dated flag, 52) | 6.13 → 5.48 → 4.97 → 4.48 → 4.44 (undated flag) |

Q1 (share after the trip, incl. day-2 carry): 4.7% of rows and of size at the ideal entry, 6.1% of size counting
moves that trip on the way; carried-over rows are 1.4% of the list. Q2 (also fail easy-to-borrow): 6.7% of rows
fail the dated flag, only 0.85% fail both; restricted rows fail the flag more often than unrestricted ones
(+14.7 points, 25 sessions with a restricted row, t 2.17 / 2.38: description). Q3: section 4.

## 3. Lane A — the 8 gated tests' lane-A cells and conditions (points; Live session bars unless stated)

| cell | DEV 2y (280 sessions) | HOLDOUT | n / sessions | w/o best day | w/o top 2 | best-day share | t day / carry | 95% interval | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|
| **A1** BLK(D950) | 5.05 (t 0.13 / 0.10) | **4.66** (pooled 4.67) | 1,325 rows / 53 | 4.11 | 3.79 | 13% of the plain sum (excess over 5 is negative: n/a) | −0.35 / −0.31 | 2.78 .. 6.54 | >= 10, t 2.50 | **MISS** |
| A2 RSIZE(D950) | 6.72 (t 3.38 / 2.72) | 6.11 (pooled 6.37) | 1,325 / 53 | 5.42 | 5.07 | 13% of sum (63% of the excess) | 1.03 / 0.86 | 3.99 .. 8.23 | >= 15, t 2.50 | MISS |
| A3 carry-over (M3) | +0.64 (t 1.24 / 1.19) | −0.36 (pooled −0.99; 1.81% of carried names on the list vs 2.17% of the others) | 1,537 carried names / 52 | −1.11 | −1.59 | n/a | −0.38 / −0.36 | −2.17 .. +1.46 | >= +3, t 2.50 | not shown |
| A12 = A1 on 2-year history bars (88) | 5.05 | 3.66 (pooled 3.53) | 2,168 / 88 | 3.41 | 3.30 | 8% of sum | −2.85 / −4.22 | 2.74 .. 4.58 | > 5 (P4) | under the null |

Conditions: **P1 fail** (4.66 < 10; t negative). P2 fail (w/o best day 4.11 and w/o top 2 3.79 are under 5).
P3 fail (A10a, line at 0.995 x L: 4.08 < 7.5). P4 fail (A12 3.66 < 5). **P5 holds** (A15 = 16.72 on 13 sessions;
pooled 14.53, median 15.52, lowest session 10.3; short-exempt share 11.8% in proxy-restricted names against 0.7%
in the others). **Lane A = FAIL**: the interval's upper end (6.54) does not reach the bar, so a material cut of
the liquid ATR-ranked list is excluded on this sample. Measured MDE on the Live tier: 2.39 points (sd 7.00).
Spread: 28 of 53 Live sessions have nothing blocked, 9 have 10 points or more, the largest is 2026-11-06 (33.3
points, 212 carried liquid names).

Controls (Live): line at −8% 7.33, −12% 3.24 (steep, no cliff); ambiguous band 4.08 / 5.07; old flag 4.73 (1 list
row differs); up mirror 11.67 (the up list holds more 10% movers than the down list); list rows restricted 4.68%
against 3.17% of all liquid names at 09:50 (A13 +1.51, t 1.79; DEV +2.79). A5: 3.62% of rows are entered free
and trip on the way (4.96% of list size, 1.45% of it after the trip). A6: 62% of catalogue-definition size sits
in rows decided before 09:50, 77% of that list's size is still ahead at 09:50, and 4.4% of what is ahead is in
names already restricted at 09:50.

## 4. Lane B — stall or continue (atr14; positive = the fall continues; all 141 sessions)

| cell | DEV 2y (280) | HOLDOUT all (141) | n / sessions | w/o best day | w/o top 2 | best-day share | t day / carry | 95% interval | 2-year bars (B20a) | Live bars (B20b) | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **B1** trip vs matched 7-9.5% falls, 30 min | +0.0003 (t 0.02 / 0.03) | **−0.0025** (pooled −0.0011; +1.7 bp) | 1,544 trips / 111 | +0.0065 | +0.0121 | n/m (sum about 0) | −0.15 / −0.16 | −0.034 .. +0.029 | +0.0053 (858 / 69; t 0.26) | −0.0152 (686 / 42; t −0.56) | abs >= 0.05, abs t 2.50 | **MISS** |
| B2 day 2: carried − near-miss, 09:49 to 15:54 | −0.0298 (t −2.09 / −2.66) | −0.0150 (pooled −0.0178; −19.8 bp) | 3,738 carried names / 138 | −0.0109 | −0.0068 | 28% | −0.89 / −1.04 | −0.048 .. +0.018 | −0.0107 (85; t −0.45) | −0.0221 (53; t −0.94) | abs >= 0.10, abs t 2.50 | MISS |

Conditions: **S1 fail** (size and t; the holdout sign is also opposite to DEV's nominal +). **S2 fail** (the mean
turns positive without the best day). **S3 fail** (tiers disagree in sign). S4 fail (no B1 effect for the mirror
to be smaller than; B25 mirror +0.0086, t 0.70; B26 = B1 − mirror −0.0188, t −0.83). S5 holds trivially (placebo
B24 +0.0057, t 0.70). S6 holds (B27 control against control +0.0104, inside ±0.02). S7 holds (no possible-halt
event on either side; B21 = B1). **Lane B = FAIL: no visible stall or continuation at the line.** Measured MDE
0.040 atr14, under the 0.05 bar, and the interval sits inside ±0.05: a real "nothing", not a weak test.

What else the rows say (description):
- DEV's "design tilt" did not repeat: the +10% mirror fell from +0.039 (t 3.55) to +0.009 (t 0.70) and the −7%
  placebo from +0.018 to +0.006. The weak DEV hint of "stall relative to a 10% up-move" is gone (B26 t −0.83).
- Horizons 5 / 15 / 60 minutes / close: +0.012 / +0.006 / +0.029 / +0.063, all |t| under 2.5 on both t.
- Ladder (B7-B12): a small bounce after the first cross of every line again: −7% −0.028 (t −4.23 / −4.47),
  −8% −0.029 (t −3.51 / −3.88), −9% −0.010, −10% −0.034 (t −2.22), −11% −0.044, −12% −0.024. B7 and B8 pass the
  3.2 surprise line, as on DEV, but only on the 2-year tier (Live: −0.012, t −1.24 and −0.019, t −1.46), and the
  pooled values are about zero or positive. A known mean-reversion after deep first crosses whose two long
  setups already failed (pod1022 rows 373, 396): no lead is raised. Ladder break at −10% (B13) −0.040 (t −2.23
  / −2.31; DEV −0.007): under 3.2, description.
- 18.0% of controls trip within 30 minutes themselves (B23; pooled 26.3%; DEV 24.3%).
- By class and time: common −0.007, other names +0.016; 09:50-10:29 +0.041 (t 2.28 / 2.62, under 3.2), 10:30-15:00
  −0.020. The 09:50 state (B19) +0.020 (t 0.81). Wider-universe names (B22) +0.013 (t 0.74).
- B14, the up mirror of day 2: +0.028 (t 2.11 / 2.48); on Live session bars +0.065 (t 2.87 / 4.07), on 2-year
  bars +0.007. Under 3.2 on the day t; no rule exists on that side; description.

## 5. Lane C — capture of the research short lists (C1 in points; Live tier with the dated flag, 52 sessions)

| cell | DEV 2y (280) | HOLDOUT | n / sessions | w/o best day | w/o top 2 | best-day share | t day / carry | 95% interval | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|
| **C1** flagged down-movers with >= 1R left that are NOT takeable at 09:51 (restriction + dated borrow flag) | no DEV leg (no dated flag) | **16.63** (pooled 17.00) | 300 names / 52 | 15.00 | 13.70 | 16% | 3.66 / 3.69 | 10.40 .. 22.86 | >= 10, t 2.50 vs 5 | **OVER** |
| C1 restriction only, Live tier (beside, no verdict) | 9.26 (t 5.60 / 4.65) | 10.82 (pooled 12.67) | 300 / 52 | 9.47 | 8.66 | 25% | 2.42 / 2.05 | 6.12 .. 15.53 | | under the t gate alone |
| C1 restriction only, 2-year history bars (K3) | 9.26 | 8.03 (pooled 9.34) | 482 / 87 | 7.35 | 6.97 | 23% | 2.39 / 2.77 | 5.54 .. 10.52 | > 5 | over the null |
| C1 with the undated `etb` stand-in, 2-year bars (beside) | 23.69 | 18.77 (pooled 18.26) | 482 / 87 | 17.82 | 16.86 | 8% | 6.03 / 5.30 | 14.29 .. 23.24 | | not a dated flag |

Conditions: **K1 holds** (16.63 >= 10; both t over 2.50). **K2 holds** (15.00 and 13.70 over 5; best-day share
16%). **K3 holds** (8.03 > 5 on the 88 sessions of 2-year history bars). A15 validated. **Lane C = PASS.**

How to read it honestly:
- The 51 names lost (of 300): 38 restricted at the entry (22 opened under the line, 10 tripped before 09:51, 6
  carried from yesterday) and 13 free of the restriction but not shortable / easy-to-borrow that morning.
- The pass needs the borrow step. The restriction alone is 10.8 points on the Live tier, over the size bar on the
  point estimate but with t 2.42 / 2.05, and 8.0 points on 2-year bars.
- The cell is lumpy: 5.8 names a session in the denominator, median session 3.8 points, sd 22.9, MDE 7.9
  points. The interval's lower end (10.4) is just over the bar.
- C1 is larger than A1 because it is a different question: names (not size) at one clock time (09:51, not each
  row's own best decision minute), on a list that prefers names already down hard, with the borrow flag in.
  Lane A's number with the borrow flag in is 10.6 points of size (100 − 89.4).

Trade form (no verdict; bar study; avg R per trade after the named costs; rankers frozen; Live tier, 52 sessions;
cost per trade LR8 3.12 bp = 0.042R, LR8-strict 0.088R, at the quote 0.235R; stop rate 51.6%; before costs −0.031R):

| row | n | sessions | LR8 avg R | mean of sessions | w/o best day | w/o top 2 | best-day share | t day / carry | LR8-strict | at the quote (11:21 spread: understated) | DEV (2y, undated flag) LR8 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C-T1 KH-06 form (common, undated flag, old restriction flag) | 2,048 | 52 | **−0.095** | −0.103 | −0.113 | −0.131 | n/a (total < 0) | −1.54 / −1.62 | −0.153 (t −2.38) | −0.289 (t −4.39) | −0.080 (10,581 trades, t −2.87) |
| C-T2 takeable rows only (new proxy, dated flag) | 2,038 | 52 | **−0.093** | −0.101 | −0.111 | −0.129 | n/a | −1.52 / −1.61 | −0.151 (t −2.36) | −0.287 (t −4.37) | −0.079 (10,498, t −2.84) |
| C-T3 rows dropped (9 borrow, 1 restricted) | 10 | 8 | −0.414 | −0.468 | −0.552 | −0.645 | n/a | −2.32 / −2.69 | −0.507 | −0.621 | −0.179 (83) |

M4 = C-T2 − C-T1 per session: +0.0013R (t 1.26 / 1.18): **not shown**; only 10 events separate the two rows,
because KH-06's own "shortable" filter already removed almost every restricted name. By 09:50 state (LR8): C-T2
up −0.120 (829 trades, 21 sessions), flat −0.216 (541; 13), down +0.039 (668 trades, 18 sessions, t 0.24; −0.011 w/o best day): no state is a
result. The 2-year tier with the undated flag: C-T1 −0.022R (3,495 trades, 88 sessions, t −0.69), at the quote
−0.209R. **The honest prior stands: no short form here is positive after costs.**

Other rows: C3 (10:30 leg) 4.33 takeable common names a session, C4 (nine-fact list) 4.65 (Live, dated flag).
C5: 0.77% of takeable entries trip during the 90-minute hold (15 of 2,038). C6 (bound only, rule 26 fence: no
entry rule, no proposal): a resting sell at the entry minute's close in a restricted flagged name is traded
through within 1 / 15 minutes 73.1% / 93.4% of the time (585 names, 129 sessions; Live bars 67.5% / 89.9%; DEV
79.7% / 94.7%). C7: filled names have less fall left than unfilled ones, −0.172 atr14 (25 sessions with both, t
−1.28 / −2.06; Live bars −0.279, t −2.10 / −3.28; DEV −0.300): same sign as DEV, thin.

## 6. INFRA counts, configurations, surprises, bug fixes

- INFRA: none. Sessions 141 = 88 + 53 (floors 130 / 50). Dated flag found for 1,298 of 1,300 Live D950 rows on
  snapshot sessions (floor 90%). A3: 52 sessions with >= 3 carried names (floor 35). A15: 13 sessions (floor
  10). B1: 1,544 trips with a pair value, 111 sessions, 170 of 1,714 dropped (9.9%; floors 300 / 60 / 30%). B2:
  138 sessions (floor 60). C1: 52 sessions with a denominator (floor 35); 0 of 2,600 top-50 events without a
  valid trade. No D950 row lacks a reference on the Live tier; 32 do on the 2-year tier (dropped, counted).
- Configurations: all **80 registered rows** were scored on the holdout. The script wrote 318 statistic rows in
  all: the 80, plus the second tier beside lane A (28), lane B's tier splits (52) and B20's two tiers, lane C's
  restriction-only / undated forms, cost levels and 09:50-state splits of the three trade rows, the A14 split
  without late snapshots (6), the A8 before / from 09:50 splits (6) and M4. None of the extra rows decides
  anything. No DEV post hoc row was re-scored.
- Rows over the 3.2 surprise line (leads at most, never results): A15 (a validity check, expected); B7, B8
  (bounce after −7% / −8%, 2-year tier only, known); C-T1 / C-T2 "at the quote" (negative, expected); C-T3 on
  the 2-year tier (29 trades, 27 of them names without a reference close: an artefact row).
- **Bug fixes: none.** The holdout script ran once as frozen. Before the freeze, two layout-only edits were made
  to it after a DEV dry run (stated in `FROZEN.md` section 9); the dry run reproduced the analysts' DEV tables
  to 0.0.
- Departures from PREREG section 9 (stated in `FROZEN.md` before the run): the script is named
  `code/freeze_holdout.py`, and nothing was committed or pushed by this stage.
- Late borrow snapshots: without the 4 sessions whose snapshot was built at or after 09:50, TAKE is 89.46%
  (48 sessions) against 89.36%.

## 7. Caveats carried with every number

The restriction is a bar proxy (1-minute lows against the prior daily close): it cannot see the second inside
the trip minute, the bid (a short above the bid stays legal, so every ceiling is for MARKET shorts), halts,
locates or fees. It now has one outside check (A15) on 13 sessions. The borrow flag is one broker's morning
reading. The 2-year tier is survivor-biased and lacks a reference for about 10 names: both understate trips.
Class is one undated snapshot. `at the quote` uses the 11:21 half-spread, which understates 09:51. Nothing here
is a setup, gate, filter or limit-entry proposal; "MCF's live path has no restriction check" is a finding only.

## 8. Every pre-registered row, DEV beside HOLDOUT (copied from `holdout/side_by_side.md`)

Files: `holdout/rows_lane_a.csv`, `rows_lane_b.csv`, `rows_lane_c.csv`, `trade_rows_lane_c.csv`,
`side_by_side.csv`, `verdicts.json`, `counts.json`, `per_session_d950_live.csv`, `per_session_d950_2y.csv`,
`manifest.json`, `run.log`. For descriptive shares and counts the t against 0 is not a test. In lane A the
"best-day share" column is the largest excess over the row's null / the summed excess (n/a when that sum is
not positive); `share_of_sum` is the largest session / the plain sum. Lane B rows `HOLDOUT Live` / `HOLDOUT 2y`
are tier splits of the counted row.

### Lane A (points; A15 a ratio; share_of_sum = largest session / plain sum of session values)

| row | block | share_of_sum | n | sessions | mean | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1 | DEV 2y (280) | 5% | 6,916 | 280 | **5.05** | 5.35 | 4.82 | 4.71 | n/a | 0.13 | 0.10 | 4.22 .. 5.88 |
| A1 | HOLDOUT Live | 13% | 1,325 | 53 | **4.66** | 4.67 | 4.11 | 3.79 | n/a | −0.35 | −0.31 | 2.78 .. 6.54 |
| A1 | HOLDOUT 2y | 8% | 2,168 | 88 | **3.66** | 3.53 | 3.41 | 3.30 | n/a | −2.85 | −4.22 | 2.74 .. 4.58 |
| A2 | DEV 2y (280) | 4% | 6,916 | 280 | **6.72** | 7.25 | 6.47 | 6.30 | 15% | 3.38 | 2.72 | 5.72 .. 7.72 |
| A2 | HOLDOUT Live | 13% | 1,325 | 53 | **6.11** | 6.37 | 5.42 | 5.07 | 63% | 1.03 | 0.86 | 3.99 .. 8.23 |
| A2 | HOLDOUT 2y | 8% | 2,168 | 88 | **4.80** | 4.67 | 4.46 | 4.32 | n/a | −0.35 | −0.52 | 3.70 .. 5.91 |
| A3 | DEV 2y (280) | 43% | 5,208 | 261 | **0.64** | −0.33 | 0.37 | 0.16 | 43% | 1.24 | 1.19 | −0.38 .. 1.66 |
| A3 | HOLDOUT Live | n/a | 1,537 | 52 | **−0.36** | −0.99 | −1.11 | −1.59 | n/a | −0.38 | −0.36 | −2.17 .. 1.46 |
| A3 | HOLDOUT 2y | n/a | 2,195 | 83 | **0.01** | −1.05 | −0.27 | −0.56 | n/a | 0.02 | 0.02 | −1.19 .. 1.21 |
| A4a | DEV 2y (280) | 5% | 6,916 | 280 | **4.99** | 4.99 | 4.77 | 4.67 | 5% | 12.25 | 9.93 | 4.19 .. 5.79 |
| A4a | HOLDOUT Live | 15% | 1,325 | 53 | **4.68** | 4.68 | 4.08 | 3.69 | 15% | 4.77 | 4.21 | 2.76 .. 6.60 |
| A4a | HOLDOUT 2y | 8% | 2,168 | 88 | **3.55** | 3.55 | 3.30 | 3.20 | 8% | 7.71 | 10.23 | 2.64 .. 4.45 |
| A4b | DEV 2y (280) | 15% | 6,916 | 280 | **1.54** | 1.53 | 1.31 | 1.24 | 15% | 5.31 | 5.30 | 0.97 .. 2.11 |
| A4b | HOLDOUT Live | 33% | 1,325 | 53 | **1.36** | 1.36 | 0.92 | 0.78 | 33% | 2.52 | 2.06 | 0.30 .. 2.41 |
| A4b | HOLDOUT 2y | 17% | 2,168 | 88 | **1.11** | 1.11 | 0.93 | 0.80 | 17% | 3.60 | 3.94 | 0.51 .. 1.71 |
| A4c | DEV 2y (280) | 4% | 6,916 | 280 | **1.47** | 1.47 | 1.42 | 1.37 | 4% | 8.20 | 6.44 | 1.12 .. 1.83 |
| A4c | HOLDOUT Live | 14% | 1,325 | 53 | **2.11** | 2.11 | 1.85 | 1.65 | 14% | 3.95 | 4.61 | 1.07 .. 3.16 |
| A4c | HOLDOUT 2y | 11% | 2,168 | 88 | **0.88** | 0.88 | 0.79 | 0.71 | 11% | 4.13 | 4.70 | 0.46 .. 1.29 |
| A4d | DEV 2y (280) | 3% | 6,916 | 280 | **1.97** | 1.98 | 1.92 | 1.89 | 3% | 9.88 | 7.93 | 1.58 .. 2.36 |
| A4d | HOLDOUT Live | 25% | 1,325 | 53 | **1.21** | 1.21 | 0.92 | 0.78 | 25% | 3.04 | 3.49 | 0.43 .. 1.99 |
| A4d | HOLDOUT 2y | 9% | 2,168 | 88 | **1.56** | 1.57 | 1.44 | 1.32 | 9% | 5.75 | 6.40 | 1.03 .. 2.09 |
| A5 | DEV 2y (280) | 5% | 6,916 | 280 | **3.80** | 3.79 | 3.63 | 3.53 | 5% | 10.49 | 8.13 | 3.09 .. 4.51 |
| A5 | HOLDOUT Live | 10% | 1,325 | 53 | **3.62** | 3.62 | 3.31 | 3.06 | 10% | 5.05 | 5.77 | 2.22 .. 5.03 |
| A5 | HOLDOUT 2y | 9% | 2,168 | 88 | **3.05** | 3.04 | 2.81 | 2.60 | 9% | 6.69 | 7.64 | 2.16 .. 3.94 |
| A6a | DEV 2y (280) | 1% | 6,922 | 280 | **54.90** | 55.33 | 54.74 | 54.58 | 1% | 43.49 | 39.34 | 52.43 .. 57.38 |
| A6a | HOLDOUT Live | 3% | 1,325 | 53 | **62.39** | 63.41 | 61.67 | 61.06 | 3% | 23.82 | 26.18 | 57.26 .. 67.52 |
| A6a | HOLDOUT 2y | 2% | 2,176 | 88 | **56.13** | 55.10 | 55.67 | 55.20 | 2% | 22.63 | 21.85 | 51.27 .. 60.99 |
| A6b | DEV 2y (280) | 0% | 6,922 | 280 | **79.33** | 79.60 | 79.26 | 79.18 | 0% | 132.70 | 108.60 | 78.16 .. 80.50 |
| A6b | HOLDOUT Live | 2% | 1,325 | 53 | **76.66** | 76.58 | 76.27 | 75.99 | 2% | 65.77 | 77.56 | 74.38 .. 78.95 |
| A6b | HOLDOUT 2y | 1% | 2,176 | 88 | **79.01** | 79.50 | 78.77 | 78.53 | 1% | 68.55 | 65.97 | 76.76 .. 81.27 |
| A6c | DEV 2y (280) | 5% | 6,922 | 280 | **4.77** | 5.10 | 4.54 | 4.44 | 5% | 11.68 | 9.82 | 3.97 .. 5.57 |
| A6c | HOLDOUT Live | 10% | 1,325 | 53 | **4.39** | 4.43 | 4.01 | 3.72 | 10% | 5.04 | 3.77 | 2.68 .. 6.10 |
| A6c | HOLDOUT 2y | 8% | 2,176 | 88 | **3.47** | 3.40 | 3.23 | 3.09 | 8% | 7.15 | 8.42 | 2.52 .. 4.43 |
| A7a | DEV 2y (280) | 5% | 6,922 | 280 | **4.63** | 4.96 | 4.40 | 4.29 | 5% | 11.42 | 9.71 | 3.84 .. 5.43 |
| A7a | HOLDOUT Live | 9% | 1,325 | 53 | **4.67** | 4.75 | 4.31 | 4.00 | 9% | 5.19 | 3.96 | 2.91 .. 6.44 |
| A7a | HOLDOUT 2y | 7% | 2,176 | 88 | **3.10** | 3.10 | 2.91 | 2.76 | 7% | 6.99 | 7.80 | 2.23 .. 3.98 |
| A7b | DEV 2y (280) | 4% | 6,922 | 280 | **6.44** | 7.02 | 6.19 | 6.05 | 4% | 13.21 | 10.59 | 5.49 .. 7.40 |
| A7b | HOLDOUT Live | 9% | 1,325 | 53 | **6.20** | 6.50 | 5.74 | 5.39 | 9% | 5.98 | 4.40 | 4.17 .. 8.24 |
| A7b | HOLDOUT 2y | 7% | 2,176 | 88 | **4.46** | 4.47 | 4.18 | 3.97 | 7% | 8.25 | 10.20 | 3.40 .. 5.52 |
| A7c | DEV 2y (280) | 2% | 6,940 | 280 | **18.61** | 18.54 | 18.37 | 18.13 | 2% | 20.39 | 12.95 | 16.83 .. 20.40 |
| A7c | HOLDOUT Live | 5% | 1,325 | 53 | **25.46** | 24.92 | 24.53 | 23.71 | 5% | 10.52 | 7.99 | 20.72 .. 30.21 |
| A7c | HOLDOUT 2y | 3% | 2,190 | 88 | **28.38** | 26.56 | 27.76 | 27.15 | 3% | 12.50 | 7.50 | 23.93 .. 32.83 |
| A7d | DEV 2y (280) | 1% | 6,940 | 280 | **22.18** | 22.52 | 21.93 | 21.68 | 1% | 22.50 | 13.69 | 20.25 .. 24.11 |
| A7d | HOLDOUT Live | 6% | 1,325 | 53 | **29.65** | 29.75 | 28.50 | 27.42 | 6% | 10.90 | 7.93 | 24.32 .. 34.98 |
| A7d | HOLDOUT 2y | 3% | 2,190 | 88 | **31.99** | 30.24 | 31.34 | 30.73 | 3% | 13.33 | 7.64 | 27.28 .. 36.69 |
| A7e | DEV 2y (280) | 1% | 6,962 | 280 | **26.55** | 26.12 | 26.32 | 26.09 | 1% | 24.93 | 16.88 | 24.47 .. 28.64 |
| A7e | HOLDOUT Live | 5% | 1,325 | 53 | **35.14** | 33.42 | 33.89 | 32.81 | 5% | 11.47 | 8.25 | 29.13 .. 41.14 |
| A7e | HOLDOUT 2y | 3% | 2,195 | 88 | **34.97** | 32.38 | 34.29 | 33.60 | 3% | 14.32 | 8.55 | 30.19 .. 39.76 |
| A7f | DEV 2y (280) | 1% | 6,962 | 280 | **31.99** | 32.04 | 31.77 | 31.55 | 1% | 29.23 | 18.76 | 29.85 .. 34.14 |
| A7f | HOLDOUT Live | 5% | 1,325 | 53 | **41.43** | 40.65 | 40.30 | 39.16 | 5% | 12.85 | 8.65 | 35.11 .. 47.75 |
| A7f | HOLDOUT 2y | 3% | 2,195 | 88 | **39.96** | 37.66 | 39.34 | 38.71 | 3% | 15.86 | 8.96 | 35.03 .. 44.90 |
| A7g | DEV 2y (280) | 2% | 7,000 | 280 | **15.18** | 17.62 | 14.95 | 14.80 | 2% | 19.46 | 12.39 | 13.65 .. 16.71 |
| A7g | HOLDOUT Live | 7% | 1,325 | 53 | **17.62** | 20.68 | 16.65 | 15.83 | 7% | 7.73 | 6.20 | 13.15 .. 22.08 |
| A7g | HOLDOUT 2y | 5% | 2,200 | 88 | **14.38** | 16.07 | 13.87 | 13.49 | 5% | 10.84 | 7.83 | 11.78 .. 16.98 |
| A7h | DEV 2y (280) | 1% | 7,000 | 280 | **30.45** | 33.78 | 30.21 | 29.98 | 1% | 24.40 | 14.33 | 28.00 .. 32.89 |
| A7h | HOLDOUT Live | 4% | 1,325 | 53 | **41.82** | 45.40 | 40.83 | 39.86 | 4% | 12.35 | 10.62 | 35.19 .. 48.46 |
| A7h | HOLDOUT 2y | 3% | 2,200 | 88 | **37.41** | 39.57 | 36.79 | 36.16 | 3% | 14.39 | 9.03 | 32.31 .. 42.51 |
| A8a | HOLDOUT Live | 21% | 500 | 20 | **7.80** | 7.80 | 6.53 | 6.00 | 21% | 4.39 | 7.03 | 4.32 .. 11.28 |
| A8a_pre0950 | HOLDOUT Live | 21% | 311 | 20 | **8.03** | 8.68 | 6.70 | 5.84 | 21% | 3.72 | 5.18 | 3.81 .. 12.26 |
| A8a_from0950 | HOLDOUT Live | 23% | 189 | 20 | **6.31** | 6.35 | 5.14 | 4.50 | 23% | 3.45 | 5.46 | 2.73 .. 9.90 |
| A8b | HOLDOUT Live | 26% | 511 | 21 | **5.90** | 6.07 | 4.60 | 3.58 | 26% | 3.01 | 3.91 | 2.06 .. 9.75 |
| A8b_pre0950 | HOLDOUT Live | 27% | 315 | 20 | **6.16** | 6.67 | 4.73 | 3.79 | 27% | 3.08 | 4.74 | 2.24 .. 10.08 |
| A8b_from0950 | HOLDOUT Live | 28% | 196 | 20 | **5.48** | 5.10 | 4.15 | 2.79 | 28% | 2.46 | 3.65 | 1.12 .. 9.83 |
| A8c | HOLDOUT Live | 33% | 325 | 13 | **0.92** | 0.92 | 0.67 | 0.36 | 33% | 1.90 | 2.58 | −0.03 .. 1.88 |
| A8c_pre0950 | HOLDOUT Live | 100% | 207 | 13 | **0.37** | 0.48 | 0.00 | 0.00 | 100% | 1.00 | 1.27 | −0.35 .. 1.08 |
| A8c_from0950 | HOLDOUT Live | 59% | 118 | 13 | **1.87** | 1.69 | 0.83 | 0.00 | 59% | 1.45 | 1.60 | −0.66 .. 4.39 |
| A9a | DEV 2y (280) | 4% | 5,313 | 278 | **3.66** | 3.76 | 3.54 | 3.46 | 4% | 10.82 | 7.99 | 3.00 .. 4.32 |
| A9a | HOLDOUT Live | 17% | 1,069 | 53 | **3.63** | 4.07 | 3.08 | 2.83 | 17% | 4.22 | 3.47 | 1.95 .. 5.31 |
| A9a | HOLDOUT 2y | 6% | 1,754 | 87 | **2.92** | 2.87 | 2.79 | 2.67 | 6% | 7.14 | 8.65 | 2.12 .. 3.72 |
| A9b | DEV 2y (280) | 3% | 5,313 | 278 | **4.89** | 5.10 | 4.77 | 4.65 | 3% | 12.22 | 8.73 | 4.10 .. 5.67 |
| A9b | HOLDOUT Live | 16% | 1,069 | 53 | **5.05** | 5.61 | 4.34 | 4.04 | 16% | 4.91 | 4.13 | 3.03 .. 7.06 |
| A9b | HOLDOUT 2y | 5% | 1,754 | 87 | **3.96** | 3.84 | 3.82 | 3.69 | 5% | 8.47 | 11.60 | 3.05 .. 4.88 |
| A10a | DEV 2y (280) | 5% | 6,916 | 280 | **4.35** | 4.68 | 4.15 | 4.05 | 5% | 11.40 | 9.45 | 3.61 .. 5.10 |
| A10a | HOLDOUT Live | 13% | 1,325 | 53 | **4.08** | 4.05 | 3.62 | 3.29 | 13% | 4.82 | 4.04 | 2.42 .. 5.74 |
| A10a | HOLDOUT 2y | 6% | 2,168 | 88 | **2.91** | 2.86 | 2.76 | 2.65 | 6% | 7.26 | 9.70 | 2.12 .. 3.69 |
| A10b | DEV 2y (280) | 4% | 6,916 | 280 | **5.60** | 5.87 | 5.37 | 5.26 | 4% | 12.66 | 10.04 | 4.74 .. 6.47 |
| A10b | HOLDOUT Live | 17% | 1,325 | 53 | **5.07** | 5.06 | 4.31 | 3.85 | 17% | 4.40 | 4.04 | 2.81 .. 7.34 |
| A10b | HOLDOUT 2y | 10% | 2,168 | 88 | **4.15** | 3.99 | 3.77 | 3.63 | 10% | 7.05 | 10.66 | 3.00 .. 5.31 |
| A11 | DEV 2y (280) | 5% | 6,916 | 280 | **5.03** | 5.36 | 4.79 | 4.68 | 5% | 11.61 | 9.54 | 4.18 .. 5.88 |
| A11 | HOLDOUT Live | 13% | 1,325 | 53 | **4.73** | 4.72 | 4.18 | 3.85 | 13% | 4.93 | 4.28 | 2.85 .. 6.60 |
| A11 | HOLDOUT 2y | 7% | 2,168 | 88 | **3.61** | 3.50 | 3.41 | 3.30 | 7% | 8.08 | 11.82 | 2.74 .. 4.49 |
| A12 | DEV 2y (280) | 5% | 6,916 | 280 | **5.05** | 5.35 | 4.82 | 4.71 | n/a | 0.13 | 0.10 | 4.22 .. 5.88 |
| A12 | HOLDOUT 2y | 8% | 2,168 | 88 | **3.66** | 3.53 | 3.41 | 3.30 | n/a | −2.85 | −4.22 | 2.74 .. 4.58 |
| A13 | DEV 2y (280) | 8% | 6,916 | 280 | **2.79** | 2.71 | 2.59 | 2.50 | 8% | 6.93 | 6.60 | 2.00 .. 3.58 |
| A13 | HOLDOUT Live | 22% | 1,325 | 53 | **1.51** | 1.47 | 1.20 | 0.93 | 22% | 1.79 | 1.97 | −0.14 .. 3.16 |
| A13 | HOLDOUT 2y | 32% | 2,168 | 88 | **0.80** | 0.74 | 0.55 | 0.43 | 32% | 1.51 | 1.57 | −0.24 .. 1.85 |
| A14a | HOLDOUT Live | 20% | 1,300 | 52 | **6.69** | 6.69 | 5.49 | 5.12 | 20% | 4.52 | 4.41 | 3.79 .. 9.59 |
| A14a_ex0950 | HOLDOUT Live | 21% | 1,200 | 48 | **6.75** | 6.75 | 5.45 | 5.04 | 21% | 4.31 | 4.32 | 3.68 .. 9.82 |
| A14b | HOLDOUT Live | 19% | 1,300 | 52 | **6.70** | 6.34 | 5.52 | 5.20 | 19% | 4.58 | 4.49 | 3.83 .. 9.57 |
| A14b_ex0950 | HOLDOUT Live | 21% | 1,200 | 48 | **6.78** | 6.44 | 5.50 | 5.15 | 21% | 4.38 | 4.40 | 3.75 .. 9.82 |
| A14c | HOLDOUT Live | 27% | 1,300 | 52 | **0.85** | 0.85 | 0.63 | 0.48 | 27% | 2.52 | 2.46 | 0.19 .. 1.50 |
| A14c_ex0950 | HOLDOUT Live | 30% | 1,200 | 48 | **0.83** | 0.83 | 0.60 | 0.43 | 30% | 2.34 | 2.30 | 0.13 .. 1.53 |
| A14d | HOLDOUT Live | 2% | 1,300 | 52 | **89.36** | 89.51 | 89.16 | 88.94 | 2% | 56.29 | 52.69 | 86.25 .. 92.48 |
| A14d_ex0950 | HOLDOUT Live | 2% | 1,200 | 48 | **89.46** | 89.63 | 89.24 | 89.00 | 2% | 52.98 | 49.96 | 86.15 .. 92.77 |
| A14e | HOLDOUT Live | 50% | 1,300 | 52 | **0.15** | 0.15 | 0.08 | 0.00 | 50% | 1.43 | 1.62 | −0.06 .. 0.36 |
| A14e_ex0950 | HOLDOUT Live | 50% | 1,200 | 48 | **0.17** | 0.17 | 0.09 | 0.00 | 50% | 1.43 | 1.64 | −0.06 .. 0.40 |
| A14f | HOLDOUT Live | 26% | 1,300 | 25 | **14.70** | 11.60 | 11.32 | 7.83 | 26% | 2.17 | 2.38 | 1.45 .. 27.96 |
| A14f_ex0950 | HOLDOUT Live | 29% | 1,200 | 23 | **14.53** | 11.98 | 10.84 | 6.99 | 29% | 1.99 | 2.39 | 0.25 .. 28.82 |
| A15 | HOLDOUT Live | 14% | 2,844 | 13 | **16.72** | 14.53 | 15.60 | 14.94 | 14% | 10.75 | 13.88 | 13.85 .. 19.58 |
| A16a | DEV 2y (280) | 4% | 6,916 | 280 | **7.97** | 8.30 | 7.69 | 7.48 | 4% | 13.46 | 11.02 | 6.81 .. 9.13 |
| A16a | HOLDOUT Live | 12% | 1,325 | 53 | **7.33** | 7.39 | 6.55 | 6.14 | 12% | 5.82 | 5.18 | 4.86 .. 9.80 |
| A16a | HOLDOUT 2y | 8% | 2,168 | 88 | **5.42** | 5.30 | 5.06 | 4.75 | 8% | 8.04 | 10.56 | 4.10 .. 6.74 |
| A16b | DEV 2y (280) | 5% | 6,916 | 280 | **3.26** | 3.51 | 3.12 | 3.03 | 5% | 10.34 | 8.43 | 2.64 .. 3.87 |
| A16b | HOLDOUT Live | 14% | 1,325 | 53 | **3.24** | 3.24 | 2.84 | 2.54 | 14% | 4.40 | 3.40 | 1.80 .. 4.69 |
| A16b | HOLDOUT 2y | 6% | 2,168 | 88 | **2.08** | 2.05 | 1.98 | 1.88 | 6% | 6.40 | 7.57 | 1.45 .. 2.72 |
| A16c | DEV 2y (280) | 2% | 6,908 | 280 | **13.26** | 13.31 | 13.04 | 12.89 | 2% | 20.57 | 15.26 | 12.00 .. 14.53 |
| A16c | HOLDOUT Live | 6% | 1,325 | 53 | **11.67** | 12.15 | 11.14 | 10.66 | 6% | 7.47 | 5.29 | 8.61 .. 14.73 |
| A16c | HOLDOUT 2y | 5% | 2,175 | 88 | **8.49** | 8.55 | 8.12 | 7.79 | 5% | 9.53 | 7.37 | 6.75 .. 10.24 |

### Lane B (atr14; positive = the move continues; B23 a share)

| row | block | n | sessions | mean | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B1 | DEV 2y (280) | 1,919 | 219 | **0.0003** | −0.0024 | −0.0050 | −0.0081 | n/a | 0.02 | 0.03 | −0.0248 .. 0.0255 |
| B1 | HOLDOUT all (141) | 1,544 | 111 | **−0.0025** | −0.0011 | 0.0065 | 0.0121 | n/a | −0.15 | −0.16 | −0.0343 .. 0.0294 |
| B1 | HOLDOUT Live | 686 | 42 | **−0.0152** | 0.0009 | 0.0087 | 0.0139 | n/a | −0.56 | −0.64 | −0.0683 .. 0.0379 |
| B1 | HOLDOUT 2y | 858 | 69 | **0.0053** | −0.0027 | −0.0027 | −0.0076 | n/a | 0.26 | 0.27 | −0.0346 .. 0.0452 |
| B2 | DEV 2y (280) | 5,223 | 269 | **−0.0298** | −0.0139 | −0.0245 | −0.0193 | 18% | −2.09 | −2.66 | −0.0578 .. −0.0018 |
| B2 | HOLDOUT all (141) | 3,738 | 138 | **−0.0150** | −0.0178 | −0.0109 | −0.0068 | 28% | −0.89 | −1.04 | −0.0483 .. 0.0182 |
| B2 | HOLDOUT Live | 1,539 | 53 | **−0.0221** | −0.0077 | −0.0113 | −0.0053 | 50% | −0.94 | −1.16 | −0.0678 .. 0.0237 |
| B2 | HOLDOUT 2y | 2,199 | 85 | **−0.0107** | −0.0247 | −0.0041 | 0.0019 | 62% | −0.45 | −0.54 | −0.0567 .. 0.0354 |
| B3 | DEV 2y (280) | 1,919 | 219 | **−0.0070** | −0.0014 | −0.0042 | −0.0021 | 40% | −0.92 | −0.90 | −0.0220 .. 0.0079 |
| B3 | HOLDOUT all (141) | 1,544 | 111 | **0.0115** | 0.0046 | 0.0085 | 0.0067 | 27% | 1.68 | 2.00 | −0.0019 .. 0.0249 |
| B3 | HOLDOUT Live | 686 | 42 | **0.0053** | 0.0065 | 0.0006 | −0.0036 | 90% | 0.46 | 0.61 | −0.0172 .. 0.0277 |
| B3 | HOLDOUT 2y | 858 | 69 | **0.0153** | 0.0031 | 0.0105 | 0.0076 | 32% | 1.79 | 2.07 | −0.0014 .. 0.0320 |
| B4 | DEV 2y (280) | 1,919 | 219 | **0.0083** | 0.0003 | 0.0047 | 0.0013 | 44% | 0.76 | 0.89 | −0.0131 .. 0.0298 |
| B4 | HOLDOUT all (141) | 1,544 | 111 | **0.0062** | 0.0082 | 0.0024 | −0.0012 | 63% | 0.51 | 0.49 | −0.0179 .. 0.0304 |
| B4 | HOLDOUT Live | 686 | 42 | **−0.0080** | 0.0180 | 0.0086 | 0.0193 | n/a | −0.34 | −0.35 | −0.0540 .. 0.0379 |
| B4 | HOLDOUT 2y | 858 | 69 | **0.0149** | 0.0003 | 0.0088 | 0.0031 | 42% | 1.08 | 1.08 | −0.0121 .. 0.0419 |
| B5 | DEV 2y (280) | 1,919 | 219 | **0.0021** | −0.0003 | −0.0026 | −0.0069 | n/a | 0.12 | 0.11 | −0.0321 .. 0.0363 |
| B5 | HOLDOUT all (141) | 1,544 | 111 | **0.0285** | 0.0106 | 0.0173 | 0.0117 | 40% | 1.33 | 1.64 | −0.0134 .. 0.0705 |
| B5 | HOLDOUT Live | 686 | 42 | **0.0249** | 0.0174 | −0.0053 | −0.0123 | n/a | 0.52 | 0.69 | −0.0686 .. 0.1183 |
| B5 | HOLDOUT 2y | 858 | 69 | **0.0308** | 0.0052 | 0.0219 | 0.0162 | 30% | 1.63 | 1.80 | −0.0063 .. 0.0678 |
| B6 | DEV 2y (280) | 1,919 | 219 | **−0.0132** | 0.0014 | −0.0010 | 0.0063 | 93% | −0.55 | −0.52 | −0.0603 .. 0.0339 |
| B6 | HOLDOUT all (141) | 1,544 | 111 | **0.0628** | 0.0073 | 0.0364 | 0.0269 | 43% | 1.86 | 2.13 | −0.0035 .. 0.1292 |
| B6 | HOLDOUT Live | 686 | 42 | **0.0634** | 0.0029 | −0.0074 | −0.0264 | n/a | 0.82 | 0.95 | −0.0888 .. 0.2157 |
| B6 | HOLDOUT 2y | 858 | 69 | **0.0624** | 0.0108 | 0.0475 | 0.0391 | 25% | 2.26 | 2.58 | 0.0082 .. 0.1167 |
| B7 | DEV 2y (280) | 6,372 | 278 | **−0.0284** | −0.0102 | −0.0236 | −0.0221 | 17% | −3.54 | −3.69 | −0.0441 .. −0.0127 |
| B7 | HOLDOUT all (141) | 3,863 | 141 | **−0.0279** | 0.0059 | −0.0261 | −0.0242 | 7% | −4.23 | −4.47 | −0.0408 .. −0.0150 |
| B7 | HOLDOUT Live | 1,605 | 53 | **−0.0120** | 0.0114 | −0.0070 | −0.0034 | 43% | −1.24 | −1.45 | −0.0311 .. 0.0070 |
| B7 | HOLDOUT 2y | 2,258 | 88 | **−0.0374** | 0.0020 | −0.0346 | −0.0318 | 9% | −4.31 | −4.63 | −0.0545 .. −0.0204 |
| B8 | DEV 2y (280) | 4,616 | 272 | **−0.0368** | −0.0142 | −0.0318 | −0.0297 | 14% | −3.99 | −4.06 | −0.0549 .. −0.0187 |
| B8 | HOLDOUT all (141) | 2,883 | 140 | **−0.0289** | 0.0066 | −0.0268 | −0.0248 | 8% | −3.51 | −3.88 | −0.0450 .. −0.0128 |
| B8 | HOLDOUT Live | 1,214 | 53 | **−0.0194** | 0.0171 | −0.0142 | −0.0106 | 28% | −1.46 | −1.64 | −0.0453 .. 0.0066 |
| B8 | HOLDOUT 2y | 1,669 | 87 | **−0.0347** | −0.0011 | −0.0314 | −0.0282 | 11% | −3.30 | −3.56 | −0.0553 .. −0.0141 |
| B9 | DEV 2y (280) | 3,339 | 267 | **−0.0395** | −0.0192 | −0.0335 | −0.0299 | 16% | −3.56 | −4.20 | −0.0613 .. −0.0177 |
| B9 | HOLDOUT all (141) | 2,301 | 135 | **−0.0103** | 0.0048 | −0.0066 | −0.0041 | 36% | −0.85 | −0.91 | −0.0339 .. 0.0133 |
| B9 | HOLDOUT Live | 1,008 | 50 | **−0.0028** | 0.0125 | 0.0075 | 0.0148 | n/a | −0.11 | −0.11 | −0.0522 .. 0.0467 |
| B9 | HOLDOUT 2y | 1,293 | 85 | **−0.0147** | −0.0012 | −0.0115 | −0.0088 | 23% | −1.21 | −1.30 | −0.0387 .. 0.0092 |
| B10 | DEV 2y (280) | 2,491 | 258 | **−0.0346** | −0.0173 | −0.0263 | −0.0237 | 24% | −2.52 | −2.77 | −0.0615 .. −0.0077 |
| B10 | HOLDOUT all (141) | 1,796 | 131 | **−0.0335** | 0.0037 | −0.0272 | −0.0208 | 19% | −2.22 | −2.40 | −0.0632 .. −0.0039 |
| B10 | HOLDOUT Live | 779 | 47 | **−0.0246** | 0.0178 | −0.0066 | 0.0016 | 74% | −0.85 | −1.05 | −0.0817 .. 0.0325 |
| B10 | HOLDOUT 2y | 1,017 | 84 | **−0.0385** | −0.0071 | −0.0287 | −0.0242 | 26% | −2.24 | −2.05 | −0.0723 .. −0.0048 |
| B11 | DEV 2y (280) | 1,730 | 244 | **−0.0338** | −0.0123 | −0.0244 | −0.0217 | 28% | −2.25 | −2.26 | −0.0632 .. −0.0043 |
| B11 | HOLDOUT all (141) | 1,381 | 126 | **−0.0439** | −0.0023 | −0.0294 | −0.0228 | 33% | −2.14 | −2.02 | −0.0841 .. −0.0036 |
| B11 | HOLDOUT Live | 626 | 45 | **−0.0323** | −0.0060 | −0.0246 | −0.0167 | 25% | −1.33 | −1.29 | −0.0797 .. 0.0152 |
| B11 | HOLDOUT 2y | 755 | 81 | **−0.0503** | 0.0007 | −0.0278 | −0.0174 | 45% | −1.73 | −1.62 | −0.1073 .. 0.0066 |
| B12 | DEV 2y (280) | 1,265 | 215 | **−0.0334** | −0.0235 | −0.0216 | −0.0157 | 36% | −1.78 | −1.87 | −0.0702 .. 0.0034 |
| B12 | HOLDOUT all (141) | 1,021 | 114 | **−0.0244** | 0.0022 | −0.0164 | −0.0124 | 34% | −1.41 | −1.55 | −0.0583 .. 0.0094 |
| B12 | HOLDOUT Live | 448 | 45 | **−0.0406** | 0.0032 | −0.0310 | −0.0230 | 25% | −1.46 | −1.62 | −0.0949 .. 0.0138 |
| B12 | HOLDOUT 2y | 573 | 69 | **−0.0139** | 0.0015 | −0.0003 | 0.0064 | 98% | −0.63 | −0.72 | −0.0574 .. 0.0295 |
| B13 | DEV 2y (280) | 2,491 | 254 | **−0.0069** | 0.0068 | −0.0035 | 0.0000 | 50% | −0.51 | −0.59 | −0.0339 .. 0.0200 |
| B13 | HOLDOUT all (141) | 1,796 | 129 | **−0.0396** | 0.0007 | −0.0332 | −0.0290 | 17% | −2.23 | −2.31 | −0.0744 .. −0.0048 |
| B13 | HOLDOUT Live | 779 | 47 | **−0.0323** | 0.0098 | −0.0144 | −0.0021 | 56% | −1.04 | −0.96 | −0.0930 .. 0.0284 |
| B13 | HOLDOUT 2y | 1,017 | 82 | **−0.0438** | −0.0057 | −0.0372 | −0.0306 | 16% | −2.02 | −2.43 | −0.0863 .. −0.0013 |
| B14 | DEV 2y (280) | 6,197 | 278 | **−0.0025** | −0.0323 | 0.0012 | 0.0043 | n/a | −0.16 | −0.15 | −0.0327 .. 0.0277 |
| B14 | HOLDOUT all (141) | 3,717 | 138 | **0.0281** | 0.0210 | 0.0244 | 0.0212 | 14% | 2.11 | 2.48 | 0.0020 .. 0.0542 |
| B14 | HOLDOUT Live | 1,347 | 50 | **0.0654** | 0.0773 | 0.0558 | 0.0486 | 16% | 2.87 | 4.07 | 0.0208 .. 0.1099 |
| B14 | HOLDOUT 2y | 2,370 | 88 | **0.0069** | −0.0122 | 0.0016 | −0.0030 | 76% | 0.43 | 0.54 | −0.0246 .. 0.0385 |
| B15 | DEV 2y (280) | 937 | 148 | **0.0313** | 0.0087 | 0.0236 | 0.0161 | 25% | 1.54 | 1.76 | −0.0085 .. 0.0712 |
| B15 | HOLDOUT all (141) | 1,034 | 87 | **−0.0071** | −0.0056 | 0.0044 | 0.0141 | n/a | −0.31 | −0.29 | −0.0526 .. 0.0384 |
| B15 | HOLDOUT Live | 524 | 32 | **−0.0140** | 0.0010 | 0.0177 | 0.0312 | n/a | −0.38 | −0.41 | −0.0868 .. 0.0589 |
| B15 | HOLDOUT 2y | 510 | 55 | **−0.0031** | −0.0123 | 0.0121 | 0.0236 | n/a | −0.10 | −0.09 | −0.0617 .. 0.0555 |
| B16 | DEV 2y (280) | 982 | 191 | **−0.0178** | −0.0129 | −0.0129 | −0.0092 | 28% | −1.51 | −1.42 | −0.0410 .. 0.0054 |
| B16 | HOLDOUT all (141) | 510 | 87 | **0.0158** | 0.0080 | 0.0105 | 0.0057 | 35% | 1.23 | 1.17 | −0.0094 .. 0.0410 |
| B16 | HOLDOUT Live | 162 | 31 | **−0.0026** | 0.0006 | 0.0036 | 0.0081 | n/a | −0.19 | −0.17 | −0.0293 .. 0.0241 |
| B16 | HOLDOUT 2y | 348 | 56 | **0.0260** | 0.0114 | 0.0178 | 0.0105 | 33% | 1.41 | 1.42 | −0.0101 .. 0.0622 |
| B17 | DEV 2y (280) | 466 | 133 | **0.0041** | −0.0154 | −0.0056 | −0.0100 | n/a | 0.19 | 0.22 | −0.0382 .. 0.0463 |
| B17 | HOLDOUT all (141) | 462 | 82 | **0.0412** | 0.0208 | 0.0358 | 0.0320 | 14% | 2.28 | 2.62 | 0.0058 .. 0.0765 |
| B17 | HOLDOUT Live | 219 | 31 | **0.0316** | 0.0363 | 0.0217 | 0.0144 | 34% | 1.21 | 1.28 | −0.0194 .. 0.0826 |
| B17 | HOLDOUT 2y | 243 | 51 | **0.0470** | 0.0068 | 0.0383 | 0.0322 | 20% | 1.92 | 2.44 | −0.0009 .. 0.0948 |
| B18 | DEV 2y (280) | 1,453 | 194 | **0.0126** | 0.0018 | 0.0066 | 0.0009 | 48% | 0.78 | 0.92 | −0.0193 .. 0.0445 |
| B18 | HOLDOUT all (141) | 1,082 | 99 | **−0.0202** | −0.0104 | −0.0102 | −0.0019 | 50% | −1.04 | −0.97 | −0.0580 .. 0.0177 |
| B18 | HOLDOUT Live | 467 | 37 | **−0.0263** | −0.0157 | 0.0006 | 0.0064 | n/a | −0.85 | −0.88 | −0.0871 .. 0.0346 |
| B18 | HOLDOUT 2y | 615 | 62 | **−0.0165** | −0.0064 | −0.0033 | 0.0054 | 80% | −0.67 | −0.60 | −0.0652 .. 0.0321 |
| B19 | DEV 2y (280) | 1,066 | 190 | **0.0247** | 0.0047 | 0.0174 | 0.0112 | 30% | 1.13 | 1.25 | −0.0183 .. 0.0677 |
| B19 | HOLDOUT all (141) | 843 | 105 | **0.0195** | 0.0119 | 0.0118 | 0.0041 | 40% | 0.81 | 0.91 | −0.0277 .. 0.0667 |
| B19 | HOLDOUT Live | 335 | 38 | **0.0226** | 0.0158 | 0.0014 | −0.0093 | 94% | 0.59 | 0.64 | −0.0531 .. 0.0984 |
| B19 | HOLDOUT 2y | 508 | 67 | **0.0177** | 0.0092 | 0.0056 | −0.0037 | 69% | 0.57 | 0.70 | −0.0429 .. 0.0783 |
| B20 | DEV 2y (280) | 1,919 | 219 | **0.0003** | n/a | n/a | n/a | n/a | 0.02 | n/a | n/a |
| B20a | DEV 2y (280) | 1,919 | 219 | **0.0003** | n/a | n/a | n/a | n/a | 0.02 | n/a | n/a |
| B20b | DEV 2y (280) | 1,919 | 219 | **0.0003** | n/a | n/a | n/a | n/a | 0.02 | n/a | n/a |
| B20a | HOLDOUT all (141) | 858 | 69 | **0.0053** | −0.0027 | −0.0027 | −0.0076 | n/a | 0.26 | 0.27 | −0.0346 .. 0.0452 |
| B20b | HOLDOUT all (141) | 686 | 42 | **−0.0152** | 0.0009 | 0.0087 | 0.0139 | n/a | −0.56 | −0.64 | −0.0683 .. 0.0379 |
| B21 | DEV 2y (280) | 1,919 | 219 | **0.0003** | −0.0024 | −0.0050 | −0.0081 | n/a | 0.02 | 0.03 | −0.0248 .. 0.0255 |
| B21 | HOLDOUT all (141) | 1,544 | 111 | **−0.0025** | −0.0011 | 0.0065 | 0.0121 | n/a | −0.15 | −0.16 | −0.0343 .. 0.0294 |
| B21 | HOLDOUT Live | 686 | 42 | **−0.0152** | 0.0009 | 0.0087 | 0.0139 | n/a | −0.56 | −0.64 | −0.0683 .. 0.0379 |
| B21 | HOLDOUT 2y | 858 | 69 | **0.0053** | −0.0027 | −0.0027 | −0.0076 | n/a | 0.26 | 0.27 | −0.0346 .. 0.0452 |
| B22 | DEV 2y (280) | 1,566 | 227 | **0.0227** | 0.0054 | 0.0163 | 0.0109 | 29% | 1.66 | 1.69 | −0.0041 .. 0.0496 |
| B22 | HOLDOUT all (141) | 1,098 | 126 | **0.0128** | 0.0000 | 0.0054 | 0.0010 | 58% | 0.74 | 0.74 | −0.0213 .. 0.0470 |
| B22 | HOLDOUT Live | 493 | 44 | **0.0269** | −0.0023 | 0.0161 | 0.0082 | 41% | 1.31 | 1.67 | −0.0133 .. 0.0670 |
| B22 | HOLDOUT 2y | 605 | 82 | **0.0053** | 0.0019 | −0.0062 | −0.0132 | n/a | 0.22 | 0.21 | −0.0427 .. 0.0533 |
| B23 | DEV 2y (280) | 4,991 | 219 | **0.2429** | 0.2541 | 0.2394 | 0.2359 | 2% | 13.16 | 12.81 | 0.2067 .. 0.2791 |
| B23 | HOLDOUT all (141) | 4,244 | 111 | **0.1800** | 0.2627 | 0.1725 | 0.1649 | 5% | 8.50 | 8.33 | 0.1385 .. 0.2215 |
| B23 | HOLDOUT Live | 1,910 | 42 | **0.1248** | 0.2435 | 0.1157 | 0.1074 | 10% | 5.62 | 6.18 | 0.0813 .. 0.1684 |
| B23 | HOLDOUT 2y | 2,334 | 69 | **0.2135** | 0.2785 | 0.2020 | 0.1901 | 7% | 6.96 | 7.60 | 0.1534 .. 0.2737 |
| B24 | DEV 2y (280) | 5,473 | 269 | **0.0180** | 0.0005 | 0.0149 | 0.0126 | 17% | 2.34 | 2.45 | 0.0029 .. 0.0331 |
| B24 | HOLDOUT all (141) | 3,415 | 138 | **0.0057** | 0.0029 | 0.0012 | −0.0004 | 79% | 0.70 | 0.71 | −0.0104 .. 0.0219 |
| B24 | HOLDOUT Live | 1,434 | 51 | **0.0196** | 0.0031 | 0.0075 | 0.0030 | 62% | 1.19 | 1.24 | −0.0126 .. 0.0517 |
| B24 | HOLDOUT 2y | 1,981 | 87 | **−0.0024** | 0.0028 | 0.0013 | 0.0045 | n/a | −0.27 | −0.30 | −0.0196 .. 0.0149 |
| B25 | DEV 2y (280) | 2,286 | 240 | **0.0388** | 0.0210 | 0.0353 | 0.0326 | 10% | 3.55 | 3.54 | 0.0174 .. 0.0603 |
| B25 | HOLDOUT all (141) | 1,207 | 126 | **0.0086** | 0.0156 | 0.0039 | −0.0006 | 55% | 0.70 | 0.65 | −0.0154 .. 0.0326 |
| B25 | HOLDOUT Live | 424 | 45 | **−0.0200** | 0.0022 | −0.0039 | 0.0031 | 81% | −0.95 | −0.82 | −0.0611 .. 0.0211 |
| B25 | HOLDOUT 2y | 783 | 81 | **0.0245** | 0.0229 | 0.0174 | 0.0104 | 30% | 1.65 | 1.85 | −0.0046 .. 0.0536 |
| B26 | DEV 2y (280) | 1,919 | 190 | **−0.0319** | −0.0234 | −0.0262 | −0.0211 | 18% | −1.67 | −1.75 | −0.0692 .. 0.0055 |
| B26 | HOLDOUT all (141) | 1,544 | 97 | **−0.0188** | −0.0167 | −0.0080 | −0.0005 | 58% | −0.83 | −0.98 | −0.0632 .. 0.0256 |
| B26 | HOLDOUT Live | 686 | 35 | **−0.0269** | −0.0013 | 0.0033 | 0.0107 | n/a | −0.72 | −0.89 | −0.1003 .. 0.0465 |
| B26 | HOLDOUT 2y | 858 | 62 | **−0.0142** | −0.0256 | −0.0026 | 0.0080 | 82% | −0.50 | −0.59 | −0.0704 .. 0.0420 |
| B27 | DEV 2y (280) | 1,635 | 174 | **−0.0138** | 0.0025 | −0.0090 | −0.0062 | 35% | −1.22 | −1.22 | −0.0362 .. 0.0085 |
| B27 | HOLDOUT all (141) | 1,403 | 89 | **0.0104** | −0.0012 | 0.0063 | 0.0026 | 41% | 0.73 | 0.98 | −0.0177 .. 0.0386 |
| B27 | HOLDOUT Live | 632 | 33 | **0.0180** | −0.0035 | 0.0067 | −0.0030 | 64% | 0.74 | 0.96 | −0.0295 .. 0.0655 |
| B27 | HOLDOUT 2y | 771 | 56 | **0.0060** | 0.0006 | 0.0002 | −0.0056 | 96% | 0.33 | 0.35 | −0.0291 .. 0.0411 |

### Lane C (C1, C5, C6 points; C2-C4 names a session; M4 R; C7 atr14)

| row | block | n | sessions | mean | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|
| C1 | DEV 2y (280), restriction only | 1,891 | 276 | **9.262** | 11.317 | 9.066 | 8.917 | 5% | 5.60 | 4.65 | 7.770 .. 10.755 |
| C1 | DEV 2y (280), undated etb | 1,891 | 276 | **23.688** | 25.013 | 23.411 | 23.131 | 2% | 14.76 | 12.47 | 21.207 .. 26.170 |
| C1 | HOLDOUT Live dated flag | 300 | 52 | **16.630** | 17.000 | 14.995 | 13.695 | 16% | 3.66 | 3.69 | 10.397 .. 22.862 |
| C1 | HOLDOUT Live restriction only | 300 | 52 | **10.825** | 12.667 | 9.468 | 8.658 | 25% | 2.42 | 2.05 | 6.116 .. 15.533 |
| C1 | HOLDOUT 2y restriction only | 482 | 87 | **8.031** | 9.336 | 7.350 | 6.965 | 23% | 2.39 | 2.77 | 5.540 .. 10.523 |
| C1 | HOLDOUT 2y undated etb | 482 | 87 | **18.766** | 18.257 | 17.821 | 16.855 | 8% | 6.03 | 5.30 | 14.293 .. 23.239 |
| C2a | DEV 2y (280), restriction only | 1,891 | 280 | **6.754** | 6.754 | 6.710 | 6.673 | 1% | 31.34 | 21.63 | 6.331 .. 7.176 |
| C2a | DEV 2y (280), undated etb | 1,891 | 280 | **6.754** | 6.754 | 6.710 | 6.673 | 1% | 31.34 | 21.63 | 6.331 .. 7.176 |
| C2a | HOLDOUT Live dated flag | 300 | 52 | **5.769** | 5.769 | 5.627 | 5.480 | 4% | 16.84 | 16.57 | 5.098 .. 6.441 |
| C2a | HOLDOUT Live restriction only | 300 | 52 | **5.769** | 5.769 | 5.627 | 5.480 | 4% | 16.84 | 16.57 | 5.098 .. 6.441 |
| C2a | HOLDOUT 2y restriction only | 482 | 88 | **5.477** | 5.477 | 5.368 | 5.267 | 3% | 16.10 | 11.67 | 4.811 .. 6.144 |
| C2a | HOLDOUT 2y undated etb | 482 | 88 | **5.477** | 5.477 | 5.368 | 5.267 | 3% | 16.10 | 11.67 | 4.811 .. 6.144 |
| C2b | DEV 2y (280), restriction only | 1,677 | 280 | **5.989** | 5.989 | 5.961 | 5.932 | 1% | 32.53 | 23.48 | 5.628 .. 6.350 |
| C2b | DEV 2y (280), undated etb | 1,677 | 280 | **5.989** | 5.989 | 5.961 | 5.932 | 1% | 32.53 | 23.48 | 5.628 .. 6.350 |
| C2b | HOLDOUT Live dated flag | 262 | 52 | **5.038** | 5.038 | 4.882 | 4.760 | 5% | 16.03 | 18.06 | 4.422 .. 5.654 |
| C2b | HOLDOUT Live restriction only | 262 | 52 | **5.038** | 5.038 | 4.882 | 4.760 | 5% | 16.03 | 18.06 | 4.422 .. 5.654 |
| C2b | HOLDOUT 2y restriction only | 437 | 88 | **4.966** | 4.966 | 4.874 | 4.779 | 3% | 16.05 | 11.94 | 4.359 .. 5.572 |
| C2b | HOLDOUT 2y undated etb | 437 | 88 | **4.966** | 4.966 | 4.874 | 4.779 | 3% | 16.05 | 11.94 | 4.359 .. 5.572 |
| C2c | DEV 2y (280), restriction only | 1,677 | 280 | **5.989** | 5.989 | 5.961 | 5.932 | 1% | 32.53 | 23.48 | 5.628 .. 6.350 |
| C2c | DEV 2y (280), undated etb | 1,418 | 280 | **5.064** | 5.064 | 5.036 | 5.007 | 1% | 28.28 | 19.81 | 4.713 .. 5.415 |
| C2c | HOLDOUT Live dated flag | 249 | 52 | **4.788** | 4.788 | 4.647 | 4.520 | 5% | 14.62 | 15.00 | 4.146 .. 5.431 |
| C2c | HOLDOUT Live restriction only | 262 | 52 | **5.038** | 5.038 | 4.882 | 4.760 | 5% | 16.03 | 18.06 | 4.422 .. 5.654 |
| C2c | HOLDOUT 2y restriction only | 437 | 88 | **4.966** | 4.966 | 4.874 | 4.779 | 3% | 16.05 | 11.94 | 4.359 .. 5.572 |
| C2c | HOLDOUT 2y undated etb | 394 | 88 | **4.477** | 4.477 | 4.391 | 4.302 | 3% | 15.14 | 11.17 | 3.897 .. 5.057 |
| C2d | DEV 2y (280), restriction only | 1,369 | 280 | **4.889** | 4.889 | 4.860 | 4.831 | 1% | 28.23 | 19.05 | 4.550 .. 5.229 |
| C2d | DEV 2y (280), undated etb | 1,361 | 280 | **4.861** | 4.861 | 4.832 | 4.802 | 1% | 27.96 | 18.74 | 4.520 .. 5.202 |
| C2d | HOLDOUT Live dated flag | 223 | 52 | **4.288** | 4.288 | 4.137 | 4.000 | 5% | 13.63 | 11.00 | 3.672 .. 4.905 |
| C2d | HOLDOUT Live restriction only | 224 | 52 | **4.308** | 4.308 | 4.157 | 4.020 | 5% | 13.78 | 11.06 | 3.695 .. 4.920 |
| C2d | HOLDOUT 2y restriction only | 395 | 88 | **4.489** | 4.489 | 4.402 | 4.326 | 3% | 15.26 | 11.12 | 3.912 .. 5.065 |
| C2d | HOLDOUT 2y undated etb | 391 | 88 | **4.443** | 4.443 | 4.356 | 4.279 | 3% | 15.18 | 11.16 | 3.870 .. 5.017 |
| C3-step-a | DEV 2y (280), restriction only | 1,980 | 280 | **7.071** | 7.071 | 7.029 | 6.989 | 1% | 33.34 | 25.70 | 6.656 .. 7.487 |
| C3-step-a | DEV 2y (280), undated etb | 1,980 | 280 | **7.071** | 7.071 | 7.029 | 6.989 | 1% | 33.34 | 25.70 | 6.656 .. 7.487 |
| C3-step-a | HOLDOUT Live dated flag | 292 | 52 | **5.615** | 5.615 | 5.490 | 5.400 | 4% | 16.31 | 14.83 | 4.941 .. 6.290 |
| C3-step-a | HOLDOUT Live restriction only | 292 | 52 | **5.615** | 5.615 | 5.490 | 5.400 | 4% | 16.31 | 14.83 | 4.941 .. 6.290 |
| C3-step-a | HOLDOUT 2y restriction only | 484 | 88 | **5.500** | 5.500 | 5.425 | 5.360 | 2% | 19.75 | 17.04 | 4.954 .. 6.046 |
| C3-step-a | HOLDOUT 2y undated etb | 484 | 88 | **5.500** | 5.500 | 5.425 | 5.360 | 2% | 19.75 | 17.04 | 4.954 .. 6.046 |
| C3-step-b | DEV 2y (280), restriction only | 1,710 | 280 | **6.107** | 6.107 | 6.068 | 6.040 | 1% | 33.90 | 29.40 | 5.754 .. 6.460 |
| C3-step-b | DEV 2y (280), undated etb | 1,710 | 280 | **6.107** | 6.107 | 6.068 | 6.040 | 1% | 33.90 | 29.40 | 5.754 .. 6.460 |
| C3-step-b | HOLDOUT Live dated flag | 261 | 52 | **5.019** | 5.019 | 4.882 | 4.780 | 5% | 15.00 | 14.15 | 4.363 .. 5.675 |
| C3-step-b | HOLDOUT Live restriction only | 261 | 52 | **5.019** | 5.019 | 4.882 | 4.780 | 5% | 15.00 | 14.15 | 4.363 .. 5.675 |
| C3-step-b | HOLDOUT 2y restriction only | 439 | 88 | **4.989** | 4.989 | 4.920 | 4.860 | 3% | 18.17 | 16.50 | 4.451 .. 5.527 |
| C3-step-b | HOLDOUT 2y undated etb | 439 | 88 | **4.989** | 4.989 | 4.920 | 4.860 | 3% | 18.17 | 16.50 | 4.451 .. 5.527 |
| C3-step-c | DEV 2y (280), restriction only | 1,710 | 280 | **6.107** | 6.107 | 6.068 | 6.040 | 1% | 33.90 | 29.40 | 5.754 .. 6.460 |
| C3-step-c | DEV 2y (280), undated etb | 1,433 | 280 | **5.118** | 5.118 | 5.075 | 5.047 | 1% | 30.86 | 22.97 | 4.793 .. 5.443 |
| C3-step-c | HOLDOUT Live dated flag | 246 | 52 | **4.731** | 4.731 | 4.627 | 4.540 | 4% | 14.71 | 12.60 | 4.100 .. 5.361 |
| C3-step-c | HOLDOUT Live restriction only | 261 | 52 | **5.019** | 5.019 | 4.882 | 4.780 | 5% | 15.00 | 14.15 | 4.363 .. 5.675 |
| C3-step-c | HOLDOUT 2y restriction only | 439 | 88 | **4.989** | 4.989 | 4.920 | 4.860 | 3% | 18.17 | 16.50 | 4.451 .. 5.527 |
| C3-step-c | HOLDOUT 2y undated etb | 381 | 88 | **4.330** | 4.330 | 4.253 | 4.186 | 3% | 17.41 | 14.28 | 3.842 .. 4.817 |
| C3 | DEV 2y (280), restriction only | 1,365 | 280 | **4.875** | 4.875 | 4.832 | 4.802 | 1% | 29.56 | 20.97 | 4.552 .. 5.198 |
| C3 | DEV 2y (280), undated etb | 1,361 | 280 | **4.861** | 4.861 | 4.817 | 4.788 | 1% | 29.45 | 20.94 | 4.537 .. 5.184 |
| C3 | HOLDOUT Live dated flag | 225 | 52 | **4.327** | 4.327 | 4.235 | 4.140 | 4% | 13.43 | 10.11 | 3.695 .. 4.959 |
| C3 | HOLDOUT Live restriction only | 228 | 52 | **4.385** | 4.385 | 4.294 | 4.200 | 4% | 13.89 | 10.49 | 3.766 .. 5.003 |
| C3 | HOLDOUT 2y restriction only | 375 | 88 | **4.261** | 4.261 | 4.184 | 4.116 | 3% | 17.29 | 13.44 | 3.778 .. 4.744 |
| C3 | HOLDOUT 2y undated etb | 372 | 88 | **4.227** | 4.227 | 4.149 | 4.081 | 3% | 16.96 | 13.38 | 3.739 .. 4.716 |
| C4-step-a | DEV 2y (280), restriction only | 1,876 | 280 | **6.700** | 6.700 | 6.667 | 6.633 | 1% | 30.40 | 19.94 | 6.268 .. 7.132 |
| C4-step-a | DEV 2y (280), undated etb | 1,876 | 280 | **6.700** | 6.700 | 6.667 | 6.633 | 1% | 30.40 | 19.94 | 6.268 .. 7.132 |
| C4-step-a | HOLDOUT Live dated flag | 315 | 52 | **6.058** | 6.058 | 5.922 | 5.780 | 4% | 17.36 | 13.65 | 5.374 .. 6.742 |
| C4-step-a | HOLDOUT Live restriction only | 315 | 52 | **6.058** | 6.058 | 5.922 | 5.780 | 4% | 17.36 | 13.65 | 5.374 .. 6.742 |
| C4-step-a | HOLDOUT 2y restriction only | 493 | 88 | **5.602** | 5.602 | 5.506 | 5.407 | 3% | 15.71 | 11.48 | 4.904 .. 6.301 |
| C4-step-a | HOLDOUT 2y undated etb | 493 | 88 | **5.602** | 5.602 | 5.506 | 5.407 | 3% | 15.71 | 11.48 | 4.904 .. 6.301 |
| C4-step-b | DEV 2y (280), restriction only | 1,684 | 280 | **6.014** | 6.014 | 5.978 | 5.946 | 1% | 30.61 | 21.46 | 5.629 .. 6.399 |
| C4-step-b | DEV 2y (280), undated etb | 1,684 | 280 | **6.014** | 6.014 | 5.978 | 5.946 | 1% | 30.61 | 21.46 | 5.629 .. 6.399 |
| C4-step-b | HOLDOUT Live dated flag | 280 | 52 | **5.385** | 5.385 | 5.275 | 5.180 | 4% | 17.32 | 14.30 | 4.775 .. 5.994 |
| C4-step-b | HOLDOUT Live restriction only | 280 | 52 | **5.385** | 5.385 | 5.275 | 5.180 | 4% | 17.32 | 14.30 | 4.775 .. 5.994 |
| C4-step-b | HOLDOUT 2y restriction only | 451 | 88 | **5.125** | 5.125 | 5.034 | 4.942 | 3% | 15.63 | 11.63 | 4.482 .. 5.768 |
| C4-step-b | HOLDOUT 2y undated etb | 451 | 88 | **5.125** | 5.125 | 5.034 | 4.942 | 3% | 15.63 | 11.63 | 4.482 .. 5.768 |
| C4-step-c | DEV 2y (280), restriction only | 1,684 | 280 | **6.014** | 6.014 | 5.978 | 5.946 | 1% | 30.61 | 21.46 | 5.629 .. 6.399 |
| C4-step-c | DEV 2y (280), undated etb | 1,422 | 280 | **5.079** | 5.079 | 5.043 | 5.011 | 1% | 26.49 | 18.03 | 4.703 .. 5.454 |
| C4-step-c | HOLDOUT Live dated flag | 267 | 52 | **5.135** | 5.135 | 5.020 | 4.920 | 4% | 15.32 | 11.84 | 4.478 .. 5.792 |
| C4-step-c | HOLDOUT Live restriction only | 280 | 52 | **5.385** | 5.385 | 5.275 | 5.180 | 4% | 17.32 | 14.30 | 4.775 .. 5.994 |
| C4-step-c | HOLDOUT 2y restriction only | 451 | 88 | **5.125** | 5.125 | 5.034 | 4.942 | 3% | 15.63 | 11.63 | 4.482 .. 5.768 |
| C4-step-c | HOLDOUT 2y undated etb | 397 | 88 | **4.511** | 4.511 | 4.414 | 4.326 | 3% | 14.90 | 10.23 | 3.918 .. 5.105 |
| C4 | DEV 2y (280), restriction only | 1,393 | 280 | **4.975** | 4.975 | 4.939 | 4.906 | 1% | 26.62 | 17.46 | 4.609 .. 5.341 |
| C4 | DEV 2y (280), undated etb | 1,383 | 280 | **4.939** | 4.939 | 4.903 | 4.870 | 1% | 26.27 | 17.15 | 4.571 .. 5.308 |
| C4 | HOLDOUT Live dated flag | 242 | 52 | **4.654** | 4.654 | 4.529 | 4.420 | 5% | 13.75 | 8.94 | 3.990 .. 5.317 |
| C4 | HOLDOUT Live restriction only | 244 | 52 | **4.692** | 4.692 | 4.569 | 4.460 | 5% | 14.02 | 9.15 | 4.036 .. 5.348 |
| C4 | HOLDOUT 2y restriction only | 398 | 88 | **4.523** | 4.523 | 4.425 | 4.349 | 3% | 14.89 | 10.20 | 3.928 .. 5.118 |
| C4 | HOLDOUT 2y undated etb | 394 | 88 | **4.477** | 4.477 | 4.379 | 4.302 | 3% | 14.89 | 10.23 | 3.888 .. 5.067 |
| M4 LR8 | DEV 2y (280), restriction only | 83 | 280 | **0.001** | 0.001 | 0.001 | 0.000 | 29% | 1.02 | 0.90 | −0.001 .. 0.003 |
| M4 LR8-strict | DEV 2y (280), restriction only | 83 | 280 | **0.001** | 0.001 | 0.001 | 0.001 | 25% | 1.30 | 1.15 | −0.001 .. 0.003 |
| M4 LR8 | DEV 2y (280), undated etb | 83 | 280 | **0.001** | 0.001 | 0.001 | 0.000 | 29% | 1.02 | 0.90 | −0.001 .. 0.003 |
| M4 LR8-strict | DEV 2y (280), undated etb | 83 | 280 | **0.001** | 0.001 | 0.001 | 0.001 | 25% | 1.30 | 1.15 | −0.001 .. 0.003 |
| M4 LR8 | HOLDOUT Live dated flag | 10 | 52 | **0.001** | 0.002 | 0.001 | 0.000 | 38% | 1.26 | 1.18 | −0.001 .. 0.003 |
| M4 LR8-strict | HOLDOUT Live dated flag | 10 | 52 | **0.001** | 0.002 | 0.001 | 0.001 | 33% | 1.38 | 1.29 | −0.001 .. 0.004 |
| M4 LR8 | HOLDOUT Live restriction only | 1 | 52 | **−0.000** | −0.000 | −0.001 | −0.001 | n/a | −1.00 | −1.06 | −0.001 .. 0.000 |
| M4 LR8-strict | HOLDOUT Live restriction only | 1 | 52 | **−0.000** | −0.000 | −0.001 | −0.001 | n/a | −1.00 | −1.06 | −0.001 .. 0.000 |
| M4 LR8 | HOLDOUT 2y undated etb | 29 | 88 | **0.004** | 0.004 | 0.003 | 0.003 | 22% | 2.07 | 2.36 | 0.000 .. 0.008 |
| M4 LR8-strict | HOLDOUT 2y undated etb | 29 | 88 | **0.005** | 0.005 | 0.004 | 0.003 | 22% | 2.18 | 2.43 | 0.000 .. 0.009 |
| C5 | DEV 2y (280), restriction only | 10,498 | 280 | **1.076** | 1.048 | 1.018 | 0.967 | 6% | 8.05 | 7.59 | 0.815 .. 1.338 |
| C5 | DEV 2y (280), undated etb | 10,498 | 280 | **1.076** | 1.048 | 1.018 | 0.967 | 6% | 8.05 | 7.59 | 0.815 .. 1.338 |
| C5 | HOLDOUT Live dated flag | 2,038 | 52 | **0.770** | 0.736 | 0.679 | 0.593 | 14% | 3.67 | 3.84 | 0.358 .. 1.181 |
| C5 | HOLDOUT Live restriction only | 2,047 | 52 | **0.769** | 0.733 | 0.678 | 0.591 | 14% | 3.66 | 3.84 | 0.358 .. 1.180 |
| C5 | HOLDOUT 2y undated etb | 3,466 | 88 | **0.922** | 0.894 | 0.849 | 0.792 | 9% | 5.32 | 4.75 | 0.582 .. 1.262 |
| C6a | DEV 2y (280), restriction only | 1,171 | 251 | **79.719** | 79.590 | 79.638 | 79.556 | 0% | 49.54 | 46.85 | 76.565 .. 82.873 |
| C6a | HOLDOUT all restriction only | 585 | 129 | **73.127** | 75.214 | 72.918 | 72.704 | 1% | 26.83 | 22.10 | 67.785 .. 78.470 |
| C6a | HOLDOUT Live-53 restriction only | 237 | 48 | **67.494** | 72.152 | 66.802 | 66.081 | 3% | 13.86 | 11.69 | 57.952 .. 77.035 |
| C6a | HOLDOUT 2y restriction only | 348 | 81 | **76.466** | 77.299 | 76.172 | 75.870 | 2% | 23.82 | 20.33 | 70.174 .. 82.757 |
| C6b | DEV 2y (280), restriction only | 1,171 | 251 | **94.735** | 94.193 | 94.714 | 94.693 | 0% | 98.26 | 91.07 | 92.846 .. 96.625 |
| C6b | HOLDOUT all restriction only | 585 | 129 | **93.365** | 94.701 | 93.313 | 93.260 | 1% | 61.66 | 53.86 | 90.397 .. 96.333 |
| C6b | HOLDOUT Live-53 restriction only | 237 | 48 | **89.859** | 92.405 | 89.643 | 89.418 | 2% | 30.13 | 27.10 | 84.014 .. 95.704 |
| C6b | HOLDOUT 2y restriction only | 348 | 81 | **95.443** | 96.264 | 95.386 | 95.327 | 1% | 59.18 | 63.51 | 92.282 .. 98.604 |
| C7 | DEV 2y (280), restriction only | 1,171 | 43 | **−0.300** | −0.320 | −0.317 | −0.331 | n/a | −3.77 | −4.22 | −0.456 .. −0.144 |
| C7 | HOLDOUT all restriction only | 585 | 25 | **−0.172** | −0.337 | −0.274 | −0.311 | n/a | −1.28 | −2.06 | −0.436 .. 0.092 |
| C7 | HOLDOUT Live-53 restriction only | 237 | 14 | **−0.279** | −0.304 | −0.345 | −0.400 | n/a | −2.10 | −3.28 | −0.540 .. −0.019 |
| C7 | HOLDOUT 2y restriction only | 348 | 11 | **−0.036** | −0.363 | −0.266 | −0.298 | n/a | −0.14 | −0.19 | −0.542 .. 0.469 |

### Lane C trade rows (engine: bar study; R after the named cost level; 'mean' = avg R per trade, 'pooled' column here = mean of per-session means; w/o best day / top 2 = sessions ranked by total R; best-day share n/a when the total is <= 0)

| row | block | S950 | cost | n | sessions | mean | pooled | w/o best day | w/o top 2 | best-day share | day t | carry t | 95% interval |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| C-T1 | DEV 2y (280), undated etb | all | LR8 | 10,581 | 280 | **−0.080** | −0.088 | −0.087 | −0.093 | n/a | −2.87 | −2.79 | −0.148 .. −0.028 |
| C-T1 | HOLDOUT Live dated flag | all | LR8 | 2,048 | 52 | **−0.095** | −0.103 | −0.113 | −0.131 | n/a | −1.54 | −1.62 | −0.233 .. 0.028 |
| C-T1 | HOLDOUT Live restriction only | all | LR8 | 2,048 | 52 | **−0.095** | −0.103 | −0.113 | −0.131 | n/a | −1.54 | −1.62 | −0.233 .. 0.028 |
| C-T1 | HOLDOUT 2y undated etb | all | LR8 | 3,495 | 88 | **−0.022** | −0.032 | −0.037 | −0.051 | n/a | −0.69 | −0.82 | −0.122 .. 0.059 |
| C-T1 | DEV 2y (280), undated etb | all | LR8-strict | 10,581 | 280 | **−0.150** | −0.158 | −0.157 | −0.164 | n/a | −5.13 | −5.05 | −0.219 .. −0.098 |
| C-T1 | HOLDOUT Live dated flag | all | LR8-strict | 2,048 | 52 | **−0.153** | −0.161 | −0.171 | −0.190 | n/a | −2.38 | −2.50 | −0.293 .. −0.029 |
| C-T1 | HOLDOUT Live restriction only | all | LR8-strict | 2,048 | 52 | **−0.153** | −0.161 | −0.171 | −0.190 | n/a | −2.38 | −2.50 | −0.293 .. −0.029 |
| C-T1 | HOLDOUT 2y undated etb | all | LR8-strict | 3,495 | 88 | **−0.080** | −0.090 | −0.095 | −0.109 | n/a | −1.94 | −2.35 | −0.180 .. 0.001 |
| C-T1 | DEV 2y (280), undated etb | all | at the quote | 10,581 | 280 | **−0.284** | −0.290 | −0.291 | −0.297 | n/a | −9.44 | −9.25 | −0.351 .. −0.230 |
| C-T1 | HOLDOUT Live dated flag | all | at the quote | 2,048 | 52 | **−0.289** | −0.294 | −0.307 | −0.325 | n/a | −4.39 | −4.39 | −0.425 .. −0.163 |
| C-T1 | HOLDOUT Live restriction only | all | at the quote | 2,048 | 52 | **−0.289** | −0.294 | −0.307 | −0.325 | n/a | −4.39 | −4.39 | −0.425 .. −0.163 |
| C-T1 | HOLDOUT 2y undated etb | all | at the quote | 3,495 | 88 | **−0.209** | −0.218 | −0.224 | −0.237 | n/a | −4.78 | −5.90 | −0.308 .. −0.129 |
| C-T1 | DEV 2y (280), undated etb | all | gross (no costs; for scale only) | 10,581 | 280 | **−0.009** | −0.018 | −0.016 | −0.023 | n/a | −0.59 | −0.56 | −0.078 .. 0.042 |
| C-T1 | HOLDOUT Live dated flag | all | gross (no costs; for scale only) | 2,048 | 52 | **−0.031** | −0.039 | −0.049 | −0.067 | n/a | −0.59 | −0.63 | −0.168 .. 0.090 |
| C-T1 | HOLDOUT Live restriction only | all | gross (no costs; for scale only) | 2,048 | 52 | **−0.031** | −0.039 | −0.049 | −0.067 | n/a | −0.59 | −0.63 | −0.168 .. 0.090 |
| C-T1 | HOLDOUT 2y undated etb | all | gross (no costs; for scale only) | 3,495 | 88 | **0.043** | 0.032 | 0.028 | 0.014 | 36% | 0.70 | 0.83 | −0.058 .. 0.122 |
| C-T1 | DEV 2y (280), undated etb | up | LR8 | 3,073 | 82 | **−0.092** | −0.104 | −0.115 | −0.133 | n/a | −1.89 | −2.29 | −0.211 .. 0.004 |
| C-T1 | HOLDOUT Live dated flag | up | LR8 | 835 | 21 | **−0.121** | −0.138 | −0.167 | −0.219 | n/a | −1.38 | −1.42 | −0.335 .. 0.058 |
| C-T1 | HOLDOUT Live restriction only | up | LR8 | 835 | 21 | **−0.121** | −0.138 | −0.167 | −0.219 | n/a | −1.38 | −1.42 | −0.335 .. 0.058 |
| C-T1 | HOLDOUT 2y undated etb | up | LR8 | 960 | 25 | **0.063** | 0.055 | 0.010 | −0.043 | 85% | 0.52 | 0.82 | −0.153 .. 0.263 |
| C-T1 | DEV 2y (280), undated etb | up | LR8-strict | 3,073 | 82 | **−0.160** | −0.171 | −0.183 | −0.200 | n/a | −3.10 | −3.88 | −0.279 .. −0.063 |
| C-T1 | HOLDOUT Live dated flag | up | LR8-strict | 835 | 21 | **−0.180** | −0.197 | −0.226 | −0.279 | n/a | −1.95 | −1.99 | −0.395 .. 0.001 |
| C-T1 | HOLDOUT Live restriction only | up | LR8-strict | 835 | 21 | **−0.180** | −0.197 | −0.226 | −0.279 | n/a | −1.95 | −1.99 | −0.395 .. 0.001 |
| C-T1 | HOLDOUT 2y undated etb | up | LR8-strict | 960 | 25 | **0.006** | −0.002 | −0.047 | −0.100 | n/a | −0.02 | −0.03 | −0.210 .. 0.206 |
| C-T1 | DEV 2y (280), undated etb | flat | LR8 | 4,462 | 115 | **−0.078** | −0.076 | −0.094 | −0.108 | n/a | −1.57 | −1.73 | −0.170 .. 0.019 |
| C-T1 | HOLDOUT Live dated flag | flat | LR8 | 542 | 13 | **−0.217** | −0.223 | −0.295 | −0.364 | n/a | −1.66 | −3.16 | −0.488 .. 0.041 |
| C-T1 | HOLDOUT Live restriction only | flat | LR8 | 542 | 13 | **−0.217** | −0.223 | −0.295 | −0.364 | n/a | −1.66 | −3.16 | −0.488 .. 0.041 |
| C-T1 | HOLDOUT 2y undated etb | flat | LR8 | 1,516 | 37 | **−0.070** | −0.069 | −0.091 | −0.112 | n/a | −1.29 | −1.16 | −0.175 .. 0.036 |
| C-T1 | DEV 2y (280), undated etb | flat | LR8-strict | 4,462 | 115 | **−0.152** | −0.150 | −0.168 | −0.182 | n/a | −3.09 | −3.48 | −0.245 .. −0.055 |
| C-T1 | HOLDOUT Live dated flag | flat | LR8-strict | 542 | 13 | **−0.283** | −0.289 | −0.362 | −0.431 | n/a | −2.12 | −3.99 | −0.556 .. −0.022 |
| C-T1 | HOLDOUT Live restriction only | flat | LR8-strict | 542 | 13 | **−0.283** | −0.289 | −0.362 | −0.431 | n/a | −2.12 | −3.99 | −0.556 .. −0.022 |
| C-T1 | HOLDOUT 2y undated etb | flat | LR8-strict | 1,516 | 37 | **−0.127** | −0.126 | −0.148 | −0.169 | n/a | −2.35 | −2.12 | −0.232 .. −0.021 |
| C-T1 | DEV 2y (280), undated etb | down | LR8 | 3,046 | 83 | **−0.071** | −0.090 | −0.090 | −0.108 | n/a | −1.55 | −1.56 | −0.205 .. 0.024 |
| C-T1 | HOLDOUT Live dated flag | down | LR8 | 671 | 18 | **0.037** | 0.026 | −0.013 | −0.058 | n/a | 0.22 | 0.32 | −0.204 .. 0.257 |
| C-T1 | HOLDOUT Live restriction only | down | LR8 | 671 | 18 | **0.037** | 0.026 | −0.013 | −0.058 | n/a | 0.22 | 0.32 | −0.204 .. 0.257 |
| C-T1 | HOLDOUT 2y undated etb | down | LR8 | 1,019 | 26 | **−0.029** | −0.062 | −0.070 | −0.109 | n/a | −0.67 | −0.69 | −0.241 .. 0.118 |
| C-T1 | DEV 2y (280), undated etb | down | LR8-strict | 3,046 | 83 | **−0.137** | −0.157 | −0.157 | −0.175 | n/a | −2.68 | −2.71 | −0.272 .. −0.042 |
| C-T1 | HOLDOUT Live dated flag | down | LR8-strict | 671 | 18 | **−0.015** | −0.026 | −0.064 | −0.109 | n/a | −0.22 | −0.32 | −0.257 .. 0.206 |
| C-T1 | HOLDOUT Live restriction only | down | LR8-strict | 671 | 18 | **−0.015** | −0.026 | −0.064 | −0.109 | n/a | −0.22 | −0.32 | −0.257 .. 0.206 |
| C-T1 | HOLDOUT 2y undated etb | down | LR8-strict | 1,019 | 26 | **−0.090** | −0.122 | −0.131 | −0.170 | n/a | −1.32 | −1.39 | −0.301 .. 0.058 |
| C-T2 | DEV 2y (280), undated etb | all | LR8 | 10,498 | 280 | **−0.079** | −0.087 | −0.086 | −0.092 | n/a | −2.84 | −2.75 | −0.147 .. −0.027 |
| C-T2 | HOLDOUT Live dated flag | all | LR8 | 2,038 | 52 | **−0.093** | −0.101 | −0.111 | −0.129 | n/a | −1.52 | −1.61 | −0.232 .. 0.030 |
| C-T2 | HOLDOUT Live restriction only | all | LR8 | 2,047 | 52 | **−0.095** | −0.103 | −0.113 | −0.131 | n/a | −1.54 | −1.63 | −0.234 .. 0.028 |
| C-T2 | HOLDOUT 2y undated etb | all | LR8 | 3,466 | 88 | **−0.017** | −0.028 | −0.032 | −0.046 | n/a | −0.59 | −0.71 | −0.119 .. 0.064 |
| C-T2 | DEV 2y (280), undated etb | all | LR8-strict | 10,498 | 280 | **−0.149** | −0.157 | −0.156 | −0.162 | n/a | −5.08 | −4.99 | −0.217 .. −0.096 |
| C-T2 | HOLDOUT Live dated flag | all | LR8-strict | 2,038 | 52 | **−0.151** | −0.159 | −0.169 | −0.188 | n/a | −2.36 | −2.48 | −0.291 .. −0.027 |
| C-T2 | HOLDOUT Live restriction only | all | LR8-strict | 2,047 | 52 | **−0.153** | −0.161 | −0.171 | −0.190 | n/a | −2.39 | −2.50 | −0.293 .. −0.029 |
| C-T2 | HOLDOUT 2y undated etb | all | LR8-strict | 3,466 | 88 | **−0.075** | −0.085 | −0.090 | −0.104 | n/a | −1.82 | −2.20 | −0.176 .. 0.006 |
| C-T2 | DEV 2y (280), undated etb | all | at the quote | 10,498 | 280 | **−0.283** | −0.289 | −0.290 | −0.296 | n/a | −9.41 | −9.19 | −0.350 .. −0.229 |
| C-T2 | HOLDOUT Live dated flag | all | at the quote | 2,038 | 52 | **−0.287** | −0.293 | −0.305 | −0.323 | n/a | −4.37 | −4.38 | −0.424 .. −0.161 |
| C-T2 | HOLDOUT Live restriction only | all | at the quote | 2,047 | 52 | **−0.289** | −0.294 | −0.307 | −0.325 | n/a | −4.40 | −4.39 | −0.426 .. −0.163 |
| C-T2 | HOLDOUT 2y undated etb | all | at the quote | 3,466 | 88 | **−0.204** | −0.214 | −0.219 | −0.233 | n/a | −4.65 | −5.71 | −0.304 .. −0.124 |
| C-T2 | DEV 2y (280), undated etb | all | gross (no costs; for scale only) | 10,498 | 280 | **−0.009** | −0.017 | −0.016 | −0.022 | n/a | −0.56 | −0.54 | −0.077 .. 0.043 |
| C-T2 | HOLDOUT Live dated flag | all | gross (no costs; for scale only) | 2,038 | 52 | **−0.029** | −0.038 | −0.047 | −0.065 | n/a | −0.57 | −0.61 | −0.167 .. 0.091 |
| C-T2 | HOLDOUT Live restriction only | all | gross (no costs; for scale only) | 2,047 | 52 | **−0.031** | −0.039 | −0.049 | −0.067 | n/a | −0.60 | −0.64 | −0.168 .. 0.090 |
| C-T2 | HOLDOUT 2y undated etb | all | gross (no costs; for scale only) | 3,466 | 88 | **0.047** | 0.036 | 0.032 | 0.017 | 33% | 0.78 | 0.92 | −0.055 .. 0.127 |
| C-T2 | DEV 2y (280), undated etb | up | LR8 | 3,046 | 82 | **−0.093** | −0.104 | −0.116 | −0.133 | n/a | −1.91 | −2.31 | −0.211 .. 0.003 |
| C-T2 | HOLDOUT Live dated flag | up | LR8 | 829 | 21 | **−0.120** | −0.138 | −0.165 | −0.218 | n/a | −1.37 | −1.42 | −0.335 .. 0.059 |
| C-T2 | HOLDOUT Live restriction only | up | LR8 | 834 | 21 | **−0.122** | −0.140 | −0.168 | −0.220 | n/a | −1.39 | −1.43 | −0.337 .. 0.058 |
| C-T2 | HOLDOUT 2y undated etb | up | LR8 | 954 | 25 | **0.063** | 0.055 | 0.010 | −0.043 | 85% | 0.52 | 0.82 | −0.154 .. 0.264 |
| C-T2 | DEV 2y (280), undated etb | up | LR8-strict | 3,046 | 82 | **−0.161** | −0.171 | −0.183 | −0.200 | n/a | −3.13 | −3.90 | −0.279 .. −0.064 |
| C-T2 | HOLDOUT Live dated flag | up | LR8-strict | 829 | 21 | **−0.178** | −0.197 | −0.225 | −0.278 | n/a | −1.94 | −1.99 | −0.395 .. 0.002 |
| C-T2 | HOLDOUT Live restriction only | up | LR8-strict | 834 | 21 | **−0.181** | −0.198 | −0.227 | −0.280 | n/a | −1.96 | −2.00 | −0.397 .. 0.000 |
| C-T2 | HOLDOUT 2y undated etb | up | LR8-strict | 954 | 25 | **0.006** | −0.001 | −0.047 | −0.100 | n/a | −0.01 | −0.02 | −0.210 .. 0.208 |
| C-T2 | DEV 2y (280), undated etb | flat | LR8 | 4,431 | 115 | **−0.076** | −0.073 | −0.092 | −0.106 | n/a | −1.49 | −1.65 | −0.168 .. 0.023 |
| C-T2 | HOLDOUT Live dated flag | flat | LR8 | 541 | 13 | **−0.216** | −0.222 | −0.294 | −0.363 | n/a | −1.64 | −3.14 | −0.486 .. 0.043 |
| C-T2 | HOLDOUT Live restriction only | flat | LR8 | 542 | 13 | **−0.217** | −0.223 | −0.295 | −0.364 | n/a | −1.66 | −3.16 | −0.488 .. 0.041 |
| C-T2 | HOLDOUT 2y undated etb | flat | LR8 | 1,505 | 37 | **−0.067** | −0.067 | −0.088 | −0.110 | n/a | −1.22 | −1.09 | −0.174 .. 0.040 |
| C-T2 | DEV 2y (280), undated etb | flat | LR8-strict | 4,431 | 115 | **−0.150** | −0.146 | −0.166 | −0.180 | n/a | −3.00 | −3.37 | −0.242 .. −0.051 |
| C-T2 | HOLDOUT Live dated flag | flat | LR8-strict | 541 | 13 | **−0.281** | −0.287 | −0.360 | −0.430 | n/a | −2.10 | −3.97 | −0.554 .. −0.019 |
| C-T2 | HOLDOUT Live restriction only | flat | LR8-strict | 542 | 13 | **−0.283** | −0.289 | −0.362 | −0.431 | n/a | −2.12 | −3.99 | −0.556 .. −0.022 |
| C-T2 | HOLDOUT 2y undated etb | flat | LR8-strict | 1,505 | 37 | **−0.124** | −0.123 | −0.144 | −0.166 | n/a | −2.26 | −2.02 | −0.230 .. −0.016 |
| C-T2 | DEV 2y (280), undated etb | down | LR8 | 3,021 | 83 | **−0.069** | −0.091 | −0.089 | −0.107 | n/a | −1.56 | −1.56 | −0.205 .. 0.023 |
| C-T2 | HOLDOUT Live dated flag | down | LR8 | 668 | 18 | **0.039** | 0.028 | −0.011 | −0.056 | n/a | 0.24 | 0.34 | −0.203 .. 0.259 |
| C-T2 | HOLDOUT Live restriction only | down | LR8 | 671 | 18 | **0.037** | 0.026 | −0.013 | −0.058 | n/a | 0.22 | 0.32 | −0.204 .. 0.257 |
| C-T2 | HOLDOUT 2y undated etb | down | LR8 | 1,007 | 26 | **−0.018** | −0.052 | −0.059 | −0.098 | n/a | −0.56 | −0.57 | −0.233 .. 0.130 |
| C-T2 | DEV 2y (280), undated etb | down | LR8-strict | 3,021 | 83 | **−0.136** | −0.157 | −0.155 | −0.173 | n/a | −2.69 | −2.70 | −0.272 .. −0.043 |
| C-T2 | HOLDOUT Live dated flag | down | LR8-strict | 668 | 18 | **−0.013** | −0.023 | −0.062 | −0.107 | n/a | −0.20 | −0.29 | −0.256 .. 0.209 |
| C-T2 | HOLDOUT Live restriction only | down | LR8-strict | 671 | 18 | **−0.015** | −0.026 | −0.064 | −0.109 | n/a | −0.22 | −0.32 | −0.257 .. 0.206 |
| C-T2 | HOLDOUT 2y undated etb | down | LR8-strict | 1,007 | 26 | **−0.078** | −0.111 | −0.119 | −0.158 | n/a | −1.20 | −1.24 | −0.293 .. 0.071 |
| C-T3 | DEV 2y (280), undated etb | all | LR8 | 83 | 71 | **−0.179** | −0.191 | −0.235 | −0.286 | n/a | −1.23 | −1.17 | −0.497 .. 0.115 |
| C-T3 | HOLDOUT Live dated flag | all | LR8 | 10 | 8 | **−0.414** | −0.468 | −0.552 | −0.645 | n/a | −2.32 | −2.69 | −0.863 .. −0.073 |
| C-T3 | HOLDOUT Live restriction only | all | LR8 | 1 | 1 | **0.634** | 0.634 | n/a | n/a | 100% | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT 2y undated etb | all | LR8 | 29 | 26 | **−0.559** | −0.518 | −0.663 | −0.753 | n/a | −2.54 | −2.98 | −0.918 .. −0.119 |
| C-T3 | DEV 2y (280), undated etb | all | LR8-strict | 83 | 71 | **−0.290** | −0.303 | −0.348 | −0.398 | n/a | −1.90 | −1.81 | −0.614 .. 0.009 |
| C-T3 | HOLDOUT Live dated flag | all | LR8-strict | 10 | 8 | **−0.507** | −0.562 | −0.658 | −0.750 | n/a | −2.76 | −3.20 | −0.962 .. −0.163 |
| C-T3 | HOLDOUT Live restriction only | all | LR8-strict | 1 | 1 | **0.614** | 0.614 | n/a | n/a | 100% | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT 2y undated etb | all | LR8-strict | 29 | 26 | **−0.674** | −0.627 | −0.779 | −0.870 | n/a | −3.01 | −3.54 | −1.035 .. −0.218 |
| C-T3 | DEV 2y (280), undated etb | all | at the quote | 83 | 71 | **−0.369** | −0.388 | −0.424 | −0.475 | n/a | −2.48 | −2.31 | −0.696 .. −0.081 |
| C-T3 | HOLDOUT Live dated flag | all | at the quote | 10 | 8 | **−0.621** | −0.695 | −0.767 | −0.859 | n/a | −3.10 | −3.32 | −1.134 .. −0.256 |
| C-T3 | HOLDOUT Live restriction only | all | at the quote | 1 | 1 | **0.456** | 0.456 | n/a | n/a | 100% | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT 2y undated etb | all | at the quote | 29 | 26 | **−0.755** | −0.723 | −0.860 | −0.936 | n/a | −3.63 | −4.82 | −1.114 .. −0.333 |
| C-T3 | DEV 2y (280), undated etb | all | gross (no costs; for scale only) | 83 | 71 | **−0.075** | −0.087 | −0.131 | −0.182 | n/a | −0.57 | −0.55 | −0.387 .. 0.213 |
| C-T3 | HOLDOUT Live dated flag | all | gross (no costs; for scale only) | 10 | 8 | **−0.324** | −0.375 | −0.447 | −0.538 | n/a | −1.92 | −2.23 | −0.758 .. 0.007 |
| C-T3 | HOLDOUT Live restriction only | all | gross (no costs; for scale only) | 1 | 1 | **0.651** | 0.651 | n/a | n/a | 100% | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT 2y undated etb | all | gross (no costs; for scale only) | 29 | 26 | **−0.440** | −0.405 | −0.543 | −0.631 | n/a | −2.04 | −2.34 | −0.795 .. −0.016 |
| C-T3 | DEV 2y (280), undated etb | up | LR8 | 27 | 23 | **0.074** | 0.017 | −0.095 | −0.252 | n/a | 0.05 | 0.07 | −0.652 .. 0.686 |
| C-T3 | HOLDOUT Live dated flag | up | LR8 | 6 | 4 | **−0.341** | −0.412 | −0.581 | −0.716 | n/a | −1.58 | 0.00 | −0.923 .. 0.098 |
| C-T3 | HOLDOUT Live restriction only | up | LR8 | 1 | 1 | **0.634** | 0.634 | n/a | n/a | 100% | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT 2y undated etb | up | LR8 | 6 | 6 | **−0.021** | −0.021 | −0.501 | −0.843 | n/a | −0.04 | 0.00 | −1.167 .. 1.124 |
| C-T3 | DEV 2y (280), undated etb | up | LR8-strict | 27 | 23 | **−0.015** | −0.076 | −0.187 | −0.343 | n/a | −0.22 | −0.30 | −0.747 .. 0.594 |
| C-T3 | HOLDOUT Live dated flag | up | LR8-strict | 6 | 4 | **−0.423** | −0.492 | −0.684 | −0.817 | n/a | −1.89 | 0.00 | −1.002 .. 0.019 |
| C-T3 | HOLDOUT Live restriction only | up | LR8-strict | 1 | 1 | **0.614** | 0.614 | n/a | n/a | 100% | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT 2y undated etb | up | LR8-strict | 6 | 6 | **−0.101** | −0.101 | −0.577 | −0.909 | n/a | −0.18 | 0.00 | −1.233 .. 1.030 |
| C-T3 | DEV 2y (280), undated etb | flat | LR8 | 31 | 27 | **−0.342** | −0.297 | −0.457 | −0.539 | n/a | −1.34 | −2.41 | −0.731 .. 0.136 |
| C-T3 | HOLDOUT Live dated flag | flat | LR8 | 1 | 1 | **−1.085** | −1.085 | n/a | n/a | n/a | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT Live restriction only | flat | LR8 | 0 | 0 | **n/a** | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| C-T3 | HOLDOUT 2y undated etb | flat | LR8 | 11 | 11 | **−0.417** | −0.417 | −0.633 | −0.816 | n/a | −1.22 | −2.26 | −1.085 .. 0.251 |
| C-T3 | DEV 2y (280), undated etb | flat | LR8-strict | 31 | 27 | **−0.489** | −0.442 | −0.606 | −0.693 | n/a | −1.91 | −3.47 | −0.895 .. 0.011 |
| C-T3 | HOLDOUT Live dated flag | flat | LR8-strict | 1 | 1 | **−1.131** | −1.131 | n/a | n/a | n/a | 0.00 | 0.00 | n/a |
| C-T3 | HOLDOUT Live restriction only | flat | LR8-strict | 0 | 0 | **n/a** | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| C-T3 | HOLDOUT 2y undated etb | flat | LR8-strict | 11 | 11 | **−0.541** | −0.541 | −0.762 | −0.956 | n/a | −1.51 | −2.70 | −1.244 .. 0.162 |
| C-T3 | DEV 2y (280), undated etb | down | LR8 | 25 | 21 | **−0.249** | −0.283 | −0.399 | −0.481 | n/a | −1.13 | −0.95 | −0.773 .. 0.208 |
| C-T3 | HOLDOUT Live dated flag | down | LR8 | 3 | 3 | **−0.336** | −0.336 | −0.551 | −1.160 | n/a | −0.82 | 0.00 | −1.143 .. 0.470 |
| C-T3 | HOLDOUT Live restriction only | down | LR8 | 0 | 0 | **n/a** | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| C-T3 | HOLDOUT 2y undated etb | down | LR8 | 12 | 9 | **−0.957** | −0.973 | −0.985 | −1.108 | n/a | −11.20 | −14.70 | −1.143 .. −0.803 |
| C-T3 | DEV 2y (280), undated etb | down | LR8-strict | 25 | 21 | **−0.340** | −0.372 | −0.490 | −0.575 | n/a | −1.46 | −1.24 | −0.870 .. 0.127 |
| C-T3 | HOLDOUT Live dated flag | down | LR8-strict | 3 | 3 | **−0.467** | −0.467 | −0.691 | −1.340 | n/a | −1.07 | 0.00 | −1.322 .. 0.388 |
| C-T3 | HOLDOUT Live restriction only | down | LR8-strict | 0 | 0 | **n/a** | n/a | n/a | n/a | n/a | n/a | n/a | n/a |
| C-T3 | HOLDOUT 2y undated etb | down | LR8-strict | 12 | 9 | **−1.081** | −1.081 | −1.108 | −1.112 | n/a | −12.82 | −23.67 | −1.247 .. −0.916 |
