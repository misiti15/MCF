Educational only — not financial advice

# KH-06 Big DOWN moves on SPY-up days — HOLDOUT (scored once)

Run 2026-12-31-02 KH, lane H (Move Hunt), area KH-06. Holdout run 2026-12-31 03:32-03:34 ET (market closed) from
the frozen commit `b9199cb0` (`FROZEN.md`, `frozen/manifest.json`), started by `code/freeze_holdout.py holdout`
with the exclusive marker `holdout/RUN_ONCE.json`. The three frozen scripts ran once each, exit code 0, **no
crash, no fix, no re-fit, no re-windowing, no second try**. Alpaca requests: 0. MarcoFlow: 0. Locked block
2024-11-01..2025-02-28 not read (asserted).

Sources. DEV = bar study on 2-year history bars, DEV-score 2025-09-09..2026-05-21 (175 sessions). HOLDOUT = bar
study, 2026-06-01..2026-12-23, 141 sessions: 88 on 2-year history bars (to 2026-10-05) + 53 on Live session bars
(from 2026-10-06). Trade rows: engine "KH-04 bar-return event study with costs" (short at the 09:51 open, 1R =
0.25 x ATR14, 1R stop, 90-minute exit), per-session mean R. Not Live trades, not a 2-year backtest. No setup or
rule change applies to a bar study; the only seam inside the window is the bar tier at 2026-10-06, shown on
every gated row.

Statistics: per-session values; "w/o best" drops the highest session, "w/o top 2" the two highest; t = day-
clustered t / carry t (Newey-West, 5 lags). Best-day share is not defined when the total is negative ("n/a").
HOLDOUT bar 2.54 on both t; lane-B row bar 3.03.

## 1. Verdicts (failures first)

| lane | cell | verdict | one line |
|---|---|---|---|
| WHO | A1 | **FAIL** | side-aware facts find fewer of the 25 biggest down-movers than the side-free facts: −0.79 points of recall@50 (t −1.52 / −1.40); DEV −1.37. W1, W2, W3 all fail |
| WHICH WAY | B1 | **FAIL** | a bad-earnings mark does not say down: marked names are on the UP list a little more often (20.5%) than the DOWN list (17.8%); −4.67 points, t −1.80 / −2.19, under the 5-point floor and the 2.54 bar |
| CAPTURE | C1 | **FAIL** | shorting the shortable top 50 at 09:51: −0.109R after LR8-strict (t −2.83 / −2.94), −0.240R at the quote, and 0.032R worse than a matched random short |

Run verdict: WHO FAIL / WHICH WAY FAIL / CAPTURE FAIL. Nothing goes to the backlog from this run. INFRA: none
(141 sessions; 47 up-state sessions, floor 30; 66 sessions with >= 3 bad-earnings marks and 836 marked
name-sessions, floors 60 / 600; 44 live-ingested headline sessions, floor 35; 5,585 C1 events, floor 1,500, 0%
dropped, 0% without a control).

What did hold, as measurement only (not a verdict):
- The list still finds movers: 6.3 of the 25 down-movers in 50 names (precision 12.6% against a base of 2.1%, 5.9x
  random), but 12.1% of the same 50 names are on the UP list. It says who moves, not which way.
- Own earnings is the strongest single "who" mark: 11.1% of down-movers against 3.3% of matched controls;
  22.8% of names with earnings land in the down 25 (base 2.1%). The UP list carries it just as often (11.06%).
- On ex-post up days (description, known only at the close) the down-movers have less fall left at the entry:
  37.8% still have >= 1 ATR to go, against 58.4% on down days (−20.6 points, t −3.30 / −4.12; DEV −23.7).

## 2. Lane A — WHO (points of recall@50; n = eligible name-sessions)

| cell | DEV-score (175 sessions) | HOLDOUT (141 sessions) | w/o best | w/o top 2 | best-day share | t day / carry | 2-year history bars (88) | Live session bars (53) | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|
| **A1** RDN950 − RSF950, n 164,756 | −1.37 (28.07 vs 29.44), t −2.74 / −2.45 | **−0.79** (25.25 vs 26.04) | −0.89 | −0.98 | n/a | −1.52 / −1.40 | −0.59 (t −0.95) | −1.13 (t −1.20) | >= +2.0, t 2.54 | **MISS** |
| A2 the same at 10:30, n 162,777 | −1.17, t −2.47 / −2.03 | −0.94 (26.55 vs 27.49) | −1.03 | −1.12 | n/a | −1.97 / −2.18 | −1.18 (t −1.90) | −0.53 (t −0.71) | same | MISS ("10:30 leg does not hold") |
| A3 A1 on S950 up-state, n 55,394 | −1.77 (52 sessions), t −1.79 / −1.99 | −1.62 (47 sessions; 26.72 vs 28.34) | −1.83 | −2.04 | n/a | −1.78 / −2.11 | −0.48 (25 sessions) | −2.91 (22 sessions) | > 0, also w/o best | MISS |
| A4 RDN950 − frozen KH-04 score | −1.74, t −3.23 / −2.86 | −0.96 (25.25 vs 26.21) | −1.06 | −1.15 | n/a | −1.80 / −1.82 | −0.55 | −1.66 | >= +2.0, t 2.54 | MISS |
| A5 common-stock movers only | −2.55, t −4.65 / −4.02 | −0.80 (140 sessions; 26.96 vs 27.77) | −0.91 | −1.02 | n/a | −1.28 / −1.17 | −0.44 (87) | −1.41 | > 0, t 2.54 | MISS |
| A6 % label | +1.76, w/o best +1.63, w/o top 2 +1.53, share 8%, t 3.25 / 3.26 | **+2.87** (61.39 vs 58.53) | +2.71 | +2.59 | 6% | 5.08 / 4.38 | +4.41 (t 6.65 / 6.09) | +0.30 (t 0.33 / 0.55; w/o best 0.00) | > 0 | holds overall; not on Live session bars |

Conditions: W1 fail (HOLDOUT A1 < +2.0 and negative; DEV A1 negative). W2 fail. W3 fail (negative on both tiers).
W4 fail (A5 −0.80; DA6 without tide / leveraged funds −0.41, t −0.83). W5 fail (A6 holds on both blocks, A4
−0.96). W6 fail (A3 negative on both blocks). W7 not meaningful: NC1, the same rankers on the UP list, is −1.42
(t −3.00 / −2.89; DEV −1.67), a larger loss than A1's, so there is no down-side gain to be side-specific about.
**WHO = FAIL.**

A6 in plain words: with moves measured in % instead of ATR, the side-aware facts add +2.9 points, but the whole
gain is on the 2-year history bars (+4.41); on the 53 Live session bars it is +0.30. It was registered only as a
units check (W5), it cannot produce a verdict, and the tier gap makes it a lead at most.

Descriptive rows (HOLDOUT; DEV beside):
- Levels: RDN950 25.2% recall@50, 6.31 of 25, precision 12.6% vs base 2.15% (DEV 28.1%, 7.0 of 25); RSF950 26.0%;
  frozen KH-04 score 26.2%; 10:30: RDN1030 26.6%, RSF1030 27.5%. Median eligible names 1,163.
- By decision-time state S950: up −1.62 (47), flat +0.40 (50, t 0.44, best-day share 60%), down −1.27 (44).
  10:30 by S1030: up −0.86 (42), flat −0.80 (55), down −1.18 (44). No up-morning effect (DEV the same).
- By ex-post day type (description only): up −0.88 (32 sessions, level 29.4% vs 30.3%), flat −0.06 (70), down
  −2.05 (39, level 17.7% vs 19.8%).
- Breadth BR950 true −0.78 (46) / false −0.80 (95); SPY above its opening-range high at 10:30 −0.25 (32) / −1.14 (109).
- Recall@25 −1.28 (t −2.72 / −2.37); recall@100 +0.60 (t 1.23).
- Single facts, 50 weakest names minus random: rs_spy +7.6, rs_sec +5.6, gap_s +5.9, mo_s +8.5 points; the 50
  STRONGEST names do as well or better (+10.9, +8.5, +9.1, +9.0; post-hoc). Down-movers sit at both ends.
- DA9 (no 2025-04-07..11 in the fit) −0.45; DA10 (no history-gap rows) −0.71; DA17 (sector-mapped only) +0.22
  (t 0.41, best-day share 59%); DA13 (one fixed tree setting) +0.57 (t 1.24 / 1.26; DEV +0.91); NC2 next-session
  carry +0.17 (t 0.58, best-day share 50%; DEV +0.55).
- DA16, stored Live Move Hunt catalogue (33 sessions, 307 down rows decided from 09:50): 20.0% found by RDN950
  against 26.7% by RSF950 (−6.70, t −1.94 / −1.66).
- Post-hoc, counted: PH1 −0.87; PH2 −2.30 (t −2.51 / −2.99, 47 sessions); PH3 (RSF950 − KH-04 score) −0.17.

## 3. Lane B — ANATOMY / WHICH WAY (points; HOLDOUT only for B1)

**B1 = P0-WAY** (sessions with >= 3 bad-earnings marks; value = (marked in D25_950 − marked in U25_950) / marked x 100).

| row | marked name-sessions | sessions | mean | w/o best (sign-aware) | w/o top 2 | best-day share | t day / carry | result |
|---|---|---|---|---|---|---|---|---|
| **B1** all | 836 (779 in scored sessions) | 66 | **−4.67** | −3.82 | −3.10 | 19% | −1.80 / −2.19 | **MISS** (bar: abs t 2.54, abs 5 points) |
| B1, 2-year history bars | | 38 | −5.53 | −4.48 | −3.67 | 21% | −1.68 / −1.98 | |
| B1, Live session bars | | 28 | −3.51 | −1.41 | +0.46 | 61% | −0.83 / −1.07 | sign flips w/o top 2 |
| B1m mirror (good-earnings: in U25 − in D25) | 877 (822) | 61 | −6.17 | −5.03 | −3.98 | 20% | −1.80 / −1.74 | same meaning (reversal) |
| P1 placebo (calendar shifted 5 sessions) | 877 (814) | 58 | +0.43 | −0.15 | −0.60 | n/a | 0.55 / 0.58 | inside +/- 2 |

Levels: a bad-earnings name is in the down 25 on 17.8% of marks and in the up 25 on 20.5% (base 2.15%); a
good-earnings name is in the up 25 on 24.5% and the down 25 on 26.4%. Conditions: Y1 fail (t), Y2 holds, Y3 holds
(negative on both tiers), Y4 fail (4.67 < 5), Y5 holds (both read "reversal"), Y6 holds. **WHICH WAY = FAIL.**
Plain words: earnings names are very likely to be one of the day's 50 biggest movers (about 4 in 10), but the
side of the first reaction does not tell which list. The lean is toward a bounce, not a continuation, and it is
not significant. Description beside: S950 up-state −4.73 (26 sessions, t −1.09); ex-post up days −9.78 (16
sessions, t −1.66, description only).

**BA: what marks a down-mover against matched controls** (09:50; share of D25 vs share of controls; 141 sessions
unless stated; "marked" = abs t >= 3.03 on both t AND at least 2 points, the matcher's own residual).

| fact | D25 | controls | diff | w/o best | best-day share | t day / carry | precision vs base | DEV diff (t) | marked |
|---|---|---|---|---|---|---|---|---|---|
| F1 own earnings (no DEV leg) | 11.1% | 3.3% | +7.80 | +7.47 | 5% | 8.71 / 5.14 | 22.8% vs 2.14% | — | yes (placebo P2 +2.48, so about +5 net) |
| F3 headline, live-ingested (44 sessions) | 41.6% | 30.5% | +11.07 | +10.51 | 7% | 6.55 / 4.96 | 3.4% vs 2.12% | — | yes |
| F3 headline, back-filled (97; not a substitute) | 37.4% | 30.0% | +7.41 | +7.16 | 4% | 5.88 / 4.59 | 3.1% | — | shown apart |
| F5 gap up | 8.5% | 2.9% | +5.65 | +5.42 | 5% | 7.72 / 5.79 | 9.5% | +7.95 (10.6) | yes |
| F4 gap down | 5.8% | 2.8% | +2.98 | +2.82 | 6% | 5.98 / 5.45 | 6.6% | +4.37 (6.6) | yes (placebo +1.39) |
| F9 weaker than sector | 14.4% | 11.9% | +2.45 | +2.22 | 10% | 2.92 / 2.39 | 3.6% | +4.01 (4.7) | no |
| F7 run-up | 4.9% | 3.2% | +1.65 | +1.48 | 11% | 3.29 / 3.56 | 3.8% | +4.55 (5.0) | no (under 2 points) |
| F14 restricted | 3.7% | 2.4% | +1.36 | +1.24 | 10% | 3.84 / 4.24 | 2.7% | +1.51 (3.9) | no (under 2 points) |
| F2 peer earnings | 7.5% | 10.4% | −2.90 | −2.61 | n/a | −3.58 / −2.72 | 1.55% | — | no (carry t) |
| F8 sector down while SPY up | 15.3% | 16.5% | −1.23 | −1.00 | n/a | −1.30 / −1.26 | 2.20% | −0.73 (−1.1) | no |
| F6 heavy drop yesterday | 3.4% | 2.5% | +0.93 | +0.78 | 16% | 2.32 / 1.84 | 3.0% | +0.11 (0.3) | no |
| F11 at the low | 20.1% | 22.3% | −2.28 | −2.01 | n/a | −2.07 / −2.45 | 1.57% | −1.16 (−1.1) | no |
| F10 under VWAP, F12 not common, F13 leveraged, F15 not easy to borrow | | | +1.48, +0.17, +1.37, +1.16 | | | all under 2.5 | | | no |

10:30 rows marked: F1 +6.85 (8.68 / 5.29), F3 live-ingested +9.23 (6.17 / 4.68), F5 +5.84 (9.21 / 7.09), F4
+2.33 (5.24 / 5.52), F11 at the low +4.44 (4.06 / 4.02; DEV +4.32). F2 peer-map sub-row −1.65 (t −2.51 / −2.10).
Full table with tiers, w/o top 2 and precision: `holdout/analyst_b/holdout_BA_marked.csv`.

**BB: D25 against U25 (which way).** 0 of 32 rows marked. Largest: not easy to borrow −2.84 at 09:50 (t −2.36 /
−2.85; DEV −3.52), restricted at 10:30 −1.33 (t −2.63 / −2.13), leveraged / inverse −2.10 (t −2.25 / −2.43). Own
earnings 11.09% vs 11.06% (+0.03, t 0.05); gap down 5.8% vs 6.2% (−0.45); sector down while SPY up 15.3% vs
13.8% (+1.56, t 1.51); headline, live-ingested 41.6% vs 41.0% (+0.55, t 0.25). **No price, sector, earnings or
headline fact separates the down list from the up list.**

**BC (S950 up-state vs other sessions): 0 of 16 marked** (largest F13 −2.29, t −2.25 / −2.51). **BD (ex-post up
vs down days, description): 0 of 16 marked** (F8 sector-down-while-SPY-up 22.9% of D25 on up days vs 10.1% on
down days, +12.8, t 2.49 / 2.65, which is true by construction of the fact; gap up +6.7, t 2.60 / 2.78).

**BT timing (ex-post description):** share of a day-down name's open-to-low fall already made by 09:49: 37.2% on
up days vs 24.0% on down days (+13.2, t 4.17 / 4.14); by 10:29: 54.8% vs 44.3% (+10.5, t 2.82 / 4.34). D25_950
names with >= 1 ATR of fall left after the 09:51 open: 37.8% vs 58.4% (−20.6, t −3.30 / −4.12; DEV 49% vs 73%);
D25_1030 after 10:31: 24.6% vs 36.9% (−12.3, t −1.97 / −2.12).

**P2 (control against control) is not clean** on the holdout either: F1 +2.48 (t 5.04 / 3.33), F4 +1.39 (3.54 /
3.22), F7 −0.99 (−3.38 / −2.97), F5 +0.82 (2.31 / 2.23). BA differences under about 2.5 points are matcher residual.

## 4. Lane C — CAPTURE (per-session mean R; engine "KH-04 bar-return event study with costs")

| row | n trades / sessions | DEV-score (6,358 / 175) | HOLDOUT | w/o best | w/o top 2 | best-day share | t day / carry | 2-year history bars (3,495 / 88) | Live session bars (2,090 / 53) | bar | result |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **C1** short, LR8-strict | 5,585 / 141 | −0.182 (t −4.91 / −5.17) | **−0.109** | −0.119 | −0.127 | n/a | −2.83 / −2.94 | −0.090 (t −1.94) | −0.142 (t −2.07) | >= +0.05, t 2.54 | **MISS** (T1, T3) |
| C1 before costs | | −0.051 | +0.013 | +0.003 | −0.005 | 43% | 0.33 / 0.34 | | | | |
| C1 LR8 | | −0.117 | −0.051 | −0.061 | −0.069 | n/a | −1.34 / −1.38 | | | | |
| C1 at the quote | | −0.306 | −0.240 | −0.249 | −0.257 | n/a | −6.26 / −6.38 | −0.219 | −0.275 | > 0 | MISS (T2) |
| C1 shadow fills B | | −0.439 | −0.366 | −0.375 | −0.383 | n/a | −9.46 / −9.57 | | | | |
| C1 excess over matched random short, LR8-strict | | −0.055 (t −1.88 / −1.95) | **−0.032** | −0.038 | −0.045 | n/a | −1.14 / −1.09 | −0.001 (t −0.03) | −0.082 (t −1.91) | >= +0.05, t 2.54 | **MISS** (T4) |
| matched random short itself | | −0.127 | −0.078 | −0.091 | −0.101 | n/a | −2.16 / −2.71 | −0.089 | −0.060 | | |

**CAPTURE = FAIL** (T1-T4 all fail, on DEV and on the holdout). Stop rate 53%; costs about 0.12R strict.

Other trade forms (LR8-strict; descriptive):
- C2, 10:31 entry: −0.079R (5,404 trades, t −1.97 / −1.81; DEV −0.184); excess +0.012 (t 0.49 / 0.45; DEV
  −0.071); Live session bars −0.205R (t −3.64).
- C3, side-free list: −0.125R (5,625 trades, t −3.57 / −3.55; DEV −0.192); excess −0.028.
- C4, top 10: −0.107R (1,410 trades, t −2.15 / −1.90; DEV −0.156); excess −0.067; Live session bars −0.239R with
  excess −0.227 (t −3.11 / −3.27).
- C1 on S950 up-state mornings (1,837 trades, 47 sessions): −0.072R (t −0.95 / −1.02; DEV −0.203), excess −0.013.
- Ex-post day type (description only, known at the close): up days C1 −0.389R (1,238 trades, 32 sessions, t −6.70
  / −7.45) with the random short at −0.335R; flat −0.064R; down days +0.038R (best-day share 68%, t 0.50) with
  the random short at +0.086R. The short side loses on up days whatever is picked, and the list is no better
  than random on any day type.

Capture rows (HOLDOUT; DEV beside):
- K1: 6.31 of 25 down-movers in the top 50 (5.9x random; DEV 7.0); side-free list 6.51; 10:30 6.64; top 100 9.14.
- K2 funnel: 25 -> 6.31 on the list -> 5.50 common -> 5.00 shortable with a valid trade -> 4.43 with >= 1R of
  fall left (DEV 7.02 -> 5.41 -> 4.85 -> 4.26). Without a list 18.2 of 25 are shortable with room (DEV 17.0).
- K3: precision 12.6% in D25 (base 2.15%); 12.1% of the same names are on the UP list. Shortable events: 12.6%
  down, 11.6% up.
- K4: list names restricted at the entry 8.4% against 3.0% of all eligible names (+5.4 points, t 9.0 / 6.8); cost
  of the trades taken 0.12R LR8-strict, 0.25R at the quote, 0.38R shadow fills B.
- Post-hoc PH1 (hindsight, not tradable): events that did make D25 +0.80R after LR8-strict (705 trades, 53%
  stopped); the other 4,880 −0.247R.
- Rebuild of A1 by analyst C on the holdout: −0.794 points (t −1.52 / −1.40), identical to analyst A.

## 5. Answer to the area question, in plain words

1. **What was known at 09:50 / 10:30 about the day's big down-movers?** That they are "in play": earnings
   since the prior close, a fresh headline, a gap in either direction, a restricted or run-up name, and at 10:30
   a name sitting at its low. Each mark covers 4-15% of the down list (headlines about 40%), so most down-movers
   carry none of the rarer marks.
2. **How precise?** A 50-name list catches about 6 of the 25 (precision about 13% against a base of 2%); own
   earnings alone has a precision of 23%.
3. **Does it say DOWN?** No. Every one of these marks is as common on the up list. Side-aware facts (relative
   strength vs SPY and sector, sector move, VWAP side, gap side) make the down list slightly worse, on DEV and on
   the holdout, on all mornings and on up-state mornings.
4. **On up days specifically?** No fact is more telling on up-state mornings (decision-time) or on ex-post up
   days (description). The one robust up-day finding is timing: on up days more of a down-mover's fall is already
   done by 09:50 / 10:30, so less is left to capture.
5. **R if traded?** Negative after costs in every form, and no better than a matched random short.

## 6. Configurations tried (whole run so far)

- Registered: 138 (A 30, B 100, C 8), all now scored. DEV scored 113 of them (25 had no DEV leg).
- Post-hoc, counted, never finalists: 45 on DEV (A 10, B 33, C 2); 8 of them re-printed by the frozen scripts on
  the holdout (A 7, C 1). Rebuild of A1 / A2 by analyst C: 1.
- **Distinct configurations: 184** (138 registered + 45 post-hoc + 1 rebuild). Scorings: 159 on DEV + 147 on the
  holdout (138 + 8 + 1) = 306. Holdout passes: 1. Finalists carried to the holdout by selection: none (all gated
  cells were always scored).
- By-tier rows for A3, A4, A6, NC1 and C1 come from `freeze_holdout.py report`, which only splits the
  already-scored per-session values (`holdout/tier_split_*.txt`); they are not new scorings.

## 7. Files

- `holdout/RUN_ONCE.json`, `holdout/logs/*.log` (full printed output of the three scripts), `holdout/side_by_side.csv`.
- `holdout/analyst_a/holdout_rows.csv`, `holdout_per_session.csv`, `holdout_results.json`, `holdout_da15_composition.csv`.
- `holdout/analyst_b/holdout_B1.csv`, `holdout_{BA,BB,BC,BD}_marked.csv`, `holdout_BT.csv`, `holdout_P2.csv`,
  `holdout_BA_F2_peermap.csv`, `holdout_MDE.csv`, `holdout_match_counts.csv`, `holdout_meta.json`.
- `holdout/analyst_c/C1_C4_trade_forms_holdout.csv`, `K1..K4_*_holdout.csv`, `per_session_holdout.csv`,
  `configs_holdout.json`, `mde_and_counts_holdout.json`, `posthoc_holdout.csv`, `rebuild_A1_holdout.csv`.

## 8. Left for the skeptics

- A6 (% label) clears the bar overall but only on the 2-year history bars tier (+4.41 vs +0.30 on Live session
  bars): tier artefact, unit effect or decay?
- The matcher placebo P2 is not clean for F1, F4 and F7; the earnings calendar on the 97 earlier sessions rests on
  back-filled stamps (BUILD flag 5), which could inflate F1 and B1's marked counts.
- C1's excess is −0.001 on 2-year history bars and −0.082 on Live session bars; quote costs use the 11:21 table
  and understate 09:51.
- W7 is vacuous when A1 is negative; the frozen script prints it as "true".
- Rule 26: nothing here is proposed as a day-type switch, a gate on proven setups, a hedge or a sizing tilt.
