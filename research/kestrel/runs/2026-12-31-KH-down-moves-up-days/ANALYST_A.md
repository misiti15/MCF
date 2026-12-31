Educational only — not financial advice

# KH-06 ANALYST A — lane A (WHO): rankers at 09:50 and 10:30 for the down-movers. DEV only.

Run 2026-12-31-02 KH, area KH-06. Written 2026-12-31 about 03:30 ET (market closed). RESEARCH ONLY: nothing is
changed, nothing is proposed. **Source of every number: bar study on 2-year history bars, DEV-score
2025-09-09..2026-05-21 (175 sessions); rankers fitted on DEV-fit 2025-04-07..2025-08-29 (100 sessions).** Not Live
trades, not a 2-year backtest. Recall only: this lane has no trade, so no R and no cost enters (lane C carries the
trade form with LR8). Only `universe06_dev.parquet` and `build/sessions.csv` were opened; the holdout files,
`catalyst06_holdout.parquet` and `build/daytype_holdout.csv` were NOT opened. Alpaca / MarcoFlow requests: 0.

Unit of every difference: percentage points of recall@50 per session (4 points = one more of the 25 down-movers in
the 50-name list). Columns: n = eligible name-sessions scored; avg = mean of the per-session values; "w/o best" /
"w/o top 2" = the mean without the best one / two sessions; best-day share = best session / sum (blank when the sum
is not positive); day t = day-clustered t; carry t = Newey-West, 5 session lags. DEV bar 3.14 on both t.

## 1. In plain words (failures first)

1. **The primary cell FAILS on DEV, with the wrong sign.** Adding the 12 side facts (gap sign, weakness against
   SPY and the sector fund, yesterday's drop, VWAP, distance from the low) to the nine side-free facts makes the
   50-name list hold FEWER of the day's 25 down-movers: **A1 = −1.37 points** (28.07% against 29.44%; day t −2.74,
   carry t −2.45; better on 29% of sessions, worse on 47%). W1 needs DEV A1 > 0 at t >= 3.14, so **the WHO verdict
   is FAIL whatever the holdout shows.**
2. **Every gated sibling says the same, except the % label.** 10:30 leg A2 −1.17 (t −2.47); up-state mornings A3
   −1.77 (52 sessions, t −1.79); against KH-04's frozen list A4 −1.74 (t −3.23); common stocks A5 −2.55 (t −4.65).
   Only A6 (both rankers refitted on the %-of-price list) is positive: +1.76 (t 3.25), a list that is mostly an
   "ATR% is high" list (59.7% recall, `atr_pct` weight 12).
3. **Nothing special about up mornings.** The loss is there on up-state, flat-state and down-state sessions
   (−1.77 / −0.70 / −1.85) and on ex-post up, flat and down days (−0.81 / −1.49 / −1.94, description only).
4. **Mechanism M1 is not supported in its registered form ("weak names are the ones that fall").** Down-movers sit
   at BOTH ends of every side fact: the 50 weakest names by `rs_spy` hold 15.5% of the down list, the 50 STRONGEST
   hold 17.2% (post-hoc row); `gap_s` 12.8% weakest against 17.9% strongest. Random is 4.5%. A straight-line
   model can not use a fact that works at both ends, and it takes weight away from `or20` (2.37 -> 1.79).
5. **The list is a "who moves" list, not a "which side" list.** The down-fitted rankers catch MORE of the UP list
   (30.1% / 31.8%) than of the down list (28.1% / 29.4%). NC1 (the mirror) = −1.67, the same loss as A1.
   Post-hoc: of top-50 names on exactly one list, 47.9% (RDN950) and 47.0% (RSF950) are on the DOWN list: under
   a coin flip. 4.65 names a session are on both 25-lists.
6. What does hold: every ranker is 6.3 to 6.9 times random (about 7.0 to 7.8 of the 25 down-movers in 50 names,
   precision 14-16% against a 2.2% base rate), and the one fixed tree setting turns A1 positive (+0.91, t 1.93:
   under every bar). The side facts carry "who" information through their SIZE, which the side-free facts already
   hold: a post-hoc folded version (distance from the middle) is +0.18 against the baseline (t 0.44): no lift.
7. Holdout path of the script (`holdout` argument, tier rows DA8, stored-catalogue row DA16) is written but has
   NOT been executed: analyst A may not read the holdout.

## 2. MDE line (printed before any cell mean)

| | sessions | sd of noise difference (RSF950 + one shuffled feature, median of 20 seeds) | sd of the real A1 difference | MDE from noise sd | MDE from real sd |
|---|---|---|---|---|---|
| all sessions | 175 | 1.40 | 6.61 | 0.26 | **1.24** |
| `S950` up-state | 52 | 1.25 | 7.15 | 0.43 | **2.47** |

MDE = 2.49 x sd / sqrt(sessions), points of recall@50. The noise feature moved mean recall by +0.14 (range −0.07
to +0.34 over 20 seeds). The +2.0 floor of A1 was detectable on all sessions; A3 could only confirm about 2.5
points or more. On the HOLDOUT (141 / 47 sessions) the same sds give about 1.39 / 2.60.

## 3. Gated cells (DEV-score, 2-year history bars)

| cell | what | n | sessions | side-aware | baseline | avg | w/o best | w/o top 2 | best-day share | day t | carry t | sessions better | DEV reading |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1 = P0-WHO** | recall@50 of D25_950, RDN950 − RSF950 | 197,597 | 175 | 28.07 | 29.44 | **−1.37** | −1.52 | −1.64 | n/a | −2.74 | −2.45 | 29% | **FAIL (needs > 0, t >= 3.14)** |
| A2 | 10:30: RDN1030 − RSF1030 on D25_1030 | 195,140 | 175 | 30.22 | 31.38 | −1.17 | −1.29 | −1.39 | n/a | −2.47 | −2.03 | 25% | does not hold |
| A3 | A1 on `S950` up-state sessions | 60,186 | 52 | 25.46 | 27.23 | −1.77 | −2.27 | −2.56 | n/a | −1.79 | −1.99 | 27% | W6 DEV part fails |
| A4 | RDN950 − KH04F (frozen, in-sample on DEV-score) | 197,597 | 175 | 28.07 | 29.81 | −1.74 | −1.89 | −2.03 | n/a | −3.23 | −2.86 | 30% | W5 part: negative |
| A5 | A1 over common-stock down-movers (18.9 a session) | 197,597 | 175 | 28.14 | 30.69 | −2.55 | −2.65 | −2.75 | n/a | −4.65 | −4.02 | 24% | W4 DEV part fails |
| A6 | A1, both refitted on the % label | 197,597 | 175 | 59.66 | 57.90 | +1.76 | +1.63 | +1.53 | 8% | 3.25 | 3.26 | 43% | > 0 (W5 DEV part holds) |

Best session of A1: 2025-11-14 (+24); worst 2025-11-04 (−20); median 0. The shock stretch is in DEV-fit only.
A4's baseline was fitted by KH-04 on all 280 DEV sessions, so it is in-sample here, which favours it (PREREG).

## 4. Descriptive rows (no gate; none can be a finalist)

**DA1 levels.**

| ranker | target | recall@25 | recall@50 | recall@100 | hits in 50 a session | precision@50 | base rate | random recall@50 | times random | day t of (recall@50 − random) |
|---|---|---|---|---|---|---|---|---|---|---|
| RDN950 (F9 + S12) | D25_950 | 18.8 | 28.07 | 40.2 | 7.02 | 14.0% | 2.24% | 4.48 | 6.3 | 21.3 |
| RSF950 (F9) | D25_950 | 20.1 | 29.44 | 40.0 | 7.36 | 14.7% | 2.24% | 4.48 | 6.6 | 19.8 |
| KH04F (frozen two-sided) | D25_950 | 20.4 | 29.81 | 40.3 | 7.45 | 14.9% | 2.24% | 4.48 | 6.7 | 20.2 |
| RDN1030 | D25_1030 | 20.3 | 30.22 | 41.7 | 7.55 | 15.1% | 2.27% | 4.53 | 6.7 | 23.2 |
| RSF1030 (F9 + T3) | D25_1030 | 21.3 | 31.38 | 41.4 | 7.85 | 15.7% | 2.27% | 4.53 | 6.9 | 22.8 |

n = 197,597 (09:50) / 195,140 (10:30) name-sessions, 175 sessions, median 1,141 / 1,130 eligible names; w/o best
and w/o top 2 of each level-minus-random are within 0.5 point of the mean, best-day share 1-2%.
Levels by state, recall@50 of D25_950 (RDN950 / RSF950 / KH04F): `S950` up 25.5 / 27.2 / 27.4; flat 30.6 / 31.3 /
31.6; down 27.3 / 29.2 / 29.9. By EX-POST type (description): up 27.6 / 28.4 / 28.7; flat 31.8 / 33.3 / 33.8;
down 19.8 / 21.7 / 21.8 (on down days the down list is the tide and is hardest to pick from 09:50 facts).

Coefficients (DEV-fit): RSF950 `or20` 2.37, `rvol20` 1.55, `gap` 0.78, `pdv` 0.73, rest under 0.25. RDN950 keeps
those (`or20` 1.79, `rvol20` 1.53, `gap` 0.69, `pdv` 0.69) and adds `pd_drop` +1.02, `lo_d` +0.92, `vw_s` −0.81,
`ssr_f` +0.61, `pd_ret` −0.46, `rs_sec` −0.41, `ru5` +0.38, `rs_spy` +0.36, `mo_s` −0.28, `tide` −0.21, `sec_mv`
−0.17, `gap_s` +0.10 (a positive weight on a signed rank = STRONGER names score higher). Full tables:
`analyst_a/dev_fit_coefs.json`.

**Other rows (all: difference RDN − RSF in points unless stated).**

| cell | row | n | sessions | lhs | rhs | avg | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DA2 | A1 at recall@25 | 197,597 | 175 | 18.77 | 20.07 | −1.30 | −1.47 | −1.60 | n/a | −2.44 | −2.61 |
| DA2 | A1 at recall@100 | 197,597 | 175 | 40.16 | 40.00 | +0.16 | 0.00 | −0.12 | 100% | 0.31 | 0.30 |
| DA3 | A1, `S950` up | 60,186 | 52 | 25.46 | 27.23 | −1.77 | −2.27 | −2.56 | n/a | −1.79 | −1.99 |
| DA3 | A1, `S950` flat | 75,065 | 69 | 30.61 | 31.30 | −0.70 | −1.00 | −1.19 | n/a | −0.94 | −0.87 |
| DA3 | A1, `S950` down | 62,346 | 54 | 27.33 | 29.19 | −1.85 | −2.11 | −2.38 | n/a | −2.04 | −2.17 |
| DA3 | A2, `S1030` up | 75,296 | 67 | 29.61 | 30.63 | −1.01 | −1.27 | −1.48 | n/a | −1.19 | −1.14 |
| DA3 | A2, `S1030` flat | 64,331 | 59 | 31.73 | 33.49 | −1.76 | −2.14 | −2.32 | n/a | −2.52 | −3.46 |
| DA3 | A2, `S1030` down | 55,513 | 49 | 29.22 | 29.88 | −0.65 | −0.92 | −1.11 | n/a | −0.74 | −0.64 |
| DA4 | A1, EX-POST up (description) | 62,789 | 54 | 27.56 | 28.37 | −0.81 | −1.28 | −1.69 | n/a | −0.85 | −0.82 |
| DA4 | A1, EX-POST flat | 94,801 | 86 | 31.77 | 33.26 | −1.49 | −1.65 | −1.81 | n/a | −2.04 | −1.93 |
| DA4 | A1, EX-POST down | 40,007 | 35 | 19.77 | 21.71 | −1.94 | −2.35 | −2.55 | n/a | −2.05 | −1.52 |
| DA4 | A2, EX-POST up | 62,036 | 54 | 30.30 | 30.44 | −0.15 | −0.38 | −0.62 | n/a | −0.19 | −0.21 |
| DA4 | A2, EX-POST flat | 93,548 | 86 | 32.65 | 34.47 | −1.81 | −2.07 | −2.29 | n/a | −2.35 | −2.42 |
| DA4 | A2, EX-POST down | 39,556 | 35 | 24.11 | 25.26 | −1.14 | −1.41 | −1.70 | n/a | −1.58 | −1.76 |
| DA5 | A1, `BR950` true (breadth > 55%) | 71,697 | 64 | 25.75 | 26.94 | −1.19 | −1.59 | −1.94 | n/a | −1.28 | −1.31 |
| DA5 | A1, `BR950` false | 125,900 | 111 | 29.41 | 30.88 | −1.48 | −1.60 | −1.72 | n/a | −2.54 | −2.22 |
| DA5 | A2, `ORH1030` true | 68,719 | 62 | 30.71 | 31.29 | −0.58 | −0.85 | −1.07 | n/a | −0.72 | −0.68 |
| DA5 | A2, `ORH1030` false | 126,421 | 113 | 29.95 | 31.43 | −1.49 | −1.68 | −1.80 | n/a | −2.56 | −2.36 |
| DA6 | A1 without `tide`, no leveraged / inverse rows | 190,331 | 175 | 29.43 | 30.81 | −1.39 | −1.53 | −1.61 | n/a | −2.97 | −2.67 |
| DA7 | `rs_spy`, 50 weakest, minus random | 197,597 | 175 | 15.52 | 4.48 | +11.04 | 10.76 | 10.49 | 3% | 12.7 | 11.1 |
| DA7 | `rs_sec`, 50 weakest, minus random | 197,597 | 175 | 13.65 | 4.48 | +9.17 | 8.98 | 8.80 | 3% | 11.7 | 9.6 |
| DA7 | `gap_s`, 50 weakest, minus random | 197,597 | 175 | 12.82 | 4.48 | +8.35 | 8.05 | 7.81 | 4% | 10.1 | 7.8 |
| DA7 | `mo_s`, 50 weakest, minus random | 197,597 | 175 | 14.90 | 4.48 | +10.43 | 10.19 | 10.05 | 3% | 14.0 | 10.6 |
| DA9 | A1 refitted without 2025-04-07..04-11 | 197,597 | 175 | 28.32 | 29.92 | −1.60 | −1.72 | −1.80 | n/a | −3.32 | −3.20 |
| DA10 | A1 without `hist_gap` rows | 194,624 | 175 | 28.05 | 29.70 | −1.65 | −1.79 | −1.90 | n/a | −3.36 | −3.08 |
| DA11 = NC1 | UP list, RDN950 − RSF950 as fitted on the down target | 197,597 | 175 | 30.13 | 31.79 | −1.67 | −1.79 | −1.87 | n/a | −3.22 | −2.72 |
| DA11 beside | UP list, F9 + S12 refitted on y_up950 − F9 refitted | 197,597 | 175 | 29.67 | 30.88 | −1.21 | −1.33 | −1.41 | n/a | −2.89 | −3.14 |
| DA12 = NC2 | today's top 50 on the NEXT session's D25_950 | 197,597 | 174 | 9.61 | 9.06 | +0.55 | 0.49 | 0.44 | 12% | 1.82 | 1.91 |
| DA13 | A1, both rankers as the one fixed tree setting | 197,597 | 175 | 32.25 | 31.34 | +0.91 | 0.76 | 0.60 | 17% | 1.93 | 1.87 |
| DA14 | A1 over down-movers absent from the last 20 packs | 4,526 | 68 | 56.70 | 50.52 | +6.32 | 4.93 | 3.48 | 23% | 1.91 | 1.89 |
| DA14 | A1 over surviving down-movers | 193,071 | 175 | 27.42 | 28.96 | −1.54 | −1.69 | −1.79 | n/a | −3.05 | −2.74 |
| DA17 | A1 on sector-mapped names only | 148,372 | 175 | 32.26 | 32.90 | −0.64 | −0.73 | −0.82 | n/a | −1.33 | −1.21 |

Notes on the rows.
- **DA7.** Each single side fact alone, weakest first, is 2.9 to 3.5 times random but 13.9 to 16.6 points BELOW
  the nine side-free facts. The single facts are "big early move" proxies, not side readers (see the post-hoc
  other-end rows).
- **NC1 / W7.** W7 as written ("the mirror gains less than half of A1") is true only trivially: both are losses
  (−1.67 against −1.37). The honest reading: the side facts change the UP list and the DOWN list alike.
- **NC2.** Today's list holds 9.6% (RDN) / 9.1% (RSF) of TOMORROW's down list, twice random: about a third of the
  same-day recall is "the same volatile names every day", as KH-04 found.
- **DA13.** The tree lifts both rankers (RDN +4.18, RSF +1.90 over their logistic forms) and its side-aware
  minus side-free difference is +0.91 (t 1.93, under 3.14 and under the +2.0 floor). One fixed setting, no search.
- **DA14 survivorship.** P(down list) is 2.14% for names absent from the last 20 packs against 2.22% for
  survivors (97 against 4,278 down-movers): no sign in DEV that dead names fill the down list. For those 97
  names the side-aware list does better (56.7% against 50.5% pooled; 68 sessions, t 1.91): a lead at most.
- **DA15 composition (share of names, mean of sessions; December 2026 class snapshot).**

| group | common stock | plain fund | leveraged / inverse | class unknown |
|---|---|---|---|---|
| all eligible | 70.4% | 9.8% | 3.7% | 16.1% |
| D25_950, all sessions | 75.6% | 5.6% | 4.4% | 14.4% |
| D25_950, EX-POST up days (54) | 72.2% | 4.1% | 6.7% | 16.9% |
| D25_950, EX-POST flat (86) / down (35) | 78.2% / 74.3% | 6.0% / 7.1% | 3.1% / 4.2% | 12.7% / 14.4% |
| D25_950, `S950` up (52) / flat (69) / down (54) | 72.8% / 76.8% / 76.7% | 5.4% / 5.7% / 5.8% | 4.9% / 4.0% / 4.5% | 16.8% / 13.5% / 13.0% |
| top 50 of RDN950 | 80.5% | 3.5% | 2.4% | 13.6% |
| top 50 of RSF950 | 81.8% | 3.5% | 2.0% | 12.7% |

  Index clones are a small part of the down list on ex-post up days: 6.7% leveraged / inverse (1.7 of 25 names)
  against 3.7% of the universe. M2 ("the tide") is true but small: DA6 without them is unchanged (−1.39).
- DA8 (tier) and DA16 (stored catalogue) are holdout-pass rows; not run.

## 5. Post-hoc rows (exploratory, counted, never finalists)

| cell | row | n | sessions | lhs | rhs | avg | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| DA7x | `rs_spy`, 50 STRONGEST, minus random | 197,597 | 175 | 17.21 | 4.48 | +12.74 | 12.49 | 12.31 | 2% | 14.0 | 10.5 |
| DA7x | `rs_sec`, 50 strongest, minus random | 197,597 | 175 | 14.19 | 4.48 | +9.72 | 9.48 | 9.33 | 3% | 12.9 | 10.1 |
| DA7x | `gap_s`, 50 strongest, minus random | 197,597 | 175 | 17.87 | 4.48 | +13.40 | 13.04 | 12.75 | 3% | 12.5 | 10.4 |
| DA7x | `mo_s`, 50 strongest, minus random | 197,597 | 175 | 13.21 | 4.48 | +8.74 | 8.56 | 8.40 | 3% | 12.0 | 8.9 |
| PH1 | A1 over down-movers that are not leveraged / inverse | 197,597 | 175 | 28.45 | 29.97 | −1.53 | −1.66 | −1.78 | n/a | −3.12 | −2.63 |
| PH2 | RDN950 − KH04F on `S950` up-state sessions | 60,186 | 52 | 25.46 | 27.38 | −1.92 | −2.43 | −2.64 | n/a | −1.95 | −1.91 |
| PH3 | baseline check: RSF950 − KH04F | 197,597 | 175 | 29.44 | 29.81 | −0.37 | −0.46 | −0.51 | n/a | −1.44 | −1.52 |
| PH4 | IN-SAMPLE: A1 scored on the 100 fit sessions | 94,088 | 100 | 34.80 | 35.12 | −0.32 | −0.97 | −1.10 | n/a | −0.35 | −0.34 |
| PH5 | folded side facts (2 x abs(rank − 0.5)) + F9 − RSF950 | 197,597 | 175 | 29.62 | 29.44 | +0.18 | 0.07 | −0.02 | 62% | 0.44 | 0.48 |
| PH5 beside | folded − signed RDN950 | 197,597 | 175 | 29.62 | 28.07 | +1.55 | 1.40 | 1.29 | 10% | 2.77 | 2.56 |
| PH6 | top 50 of RDN950: one-list names on the DOWN list, minus 50% | 1,620 | 175 | 47.93 | 50 | −2.07 | −2.37 | −2.67 | n/a | −1.24 | −1.07 |
| PH6 | top 50 of RSF950: the same | 1,707 | 175 | 46.95 | 50 | −3.05 | −3.36 | −3.67 | n/a | −1.82 | −1.67 |
| PH6 beside | RDN950 − RSF950 down share | | 175 | −2.07 | −3.05 | +0.98 | 0.41 | 0.22 | 58% | 0.89 | 0.90 |

- **PH4** rules out drift between fit and score as the cause: the side-aware logistic is no better at recall@50
  on the very rows it was fitted on. It improves the fit over all 1,100 names, not the order of the top 50.
- **PH3:** refitting the nine facts on the down target is not better than KH-04's frozen two-sided weights
  (−0.37, t −1.44): the down list and the two-sided list are picked by the same facts. The PREREG worry about a
  handicapped baseline (deviation 2) did not materialise.
- **PH5 / PH6:** with side removed the extra facts neither help nor hurt; with side kept the list's down share
  moves by +1.0 point of 100 (t 0.9). No side reading at 09:50 from these 12 facts in a linear list.

## 6. What it means for the question (optimistic reading, honest numbers)

- **Known at 09:50 / 10:30 about the day's big down-movers: WHO, not WHICH SIDE.** A 50-name list holds 7 to 8 of
  the 25 (28-31%; precision 14-16% against a 2.2% base rate), on up-state mornings 25-27%. That is the side-free
  Move Hunt list again; it holds slightly more of the UP list.
- **Salvage / next step (leads only, each needs its own pre-registration):** (a) the tree form, where side-aware
  beat side-free by +0.91 (t 1.9) and both beat the logistic by 2-4 points: this is KH-21's open learner
  question, not answered here; (b) dated facts (earnings mark, headline) are lane B's holdout-only reading and
  are the remaining candidate for "which side"; (c) names later gone from the packs (+6.3, 97 movers, t 1.9).
- No day-type switch, gate, hedge or sizing use is proposed (rule 26); KH-10, KH-16, KH-08 are not answered.

## 7. Configurations and files

- **Registered lane-A configurations run on DEV: 28 of 30** (A1-A6; DA1-DA7, DA9-DA15, DA17 = 22 of 24; DA8 and
  DA16 are holdout-pass only). 49 registered rows printed, plus the 20-seed noise placebo of the MDE line.
- **Post-hoc configurations: 10** (DA7x four other-end rows; PH1-PH6), 13 rows. Labelled, cannot be finalists.
- **Total tried by analyst A: 38.** One DEV run of each script; nothing was re-run after seeing a number, no
  threshold or feature was changed. Logistic fits: 16 on DEV-fit + 16 on all 280 DEV sessions (frozen) + 20
  noise + 2 post-hoc; tree fits: 2.
- Frozen for the holdout pass (fitted on all 280 DEV sessions, no threshold exists in this lane):
  `analyst_a/frozen_coefs.json` (sha256 of file `ad0c971a119d…`; of the coefficient block `b7d9a707e572…`):
  RDN950, RSF950, RDN1030, RSF1030, the % pair, the up pair, and the DA6 / DA9 / DA10 / DA17 refits. The tree of
  DA13 is refitted deterministically (random_state 0) by the script.
- Scripts: `code/analyst_a_who.py` (sha256 `399eecdc44ba…`; argument `dev` or `holdout`; `holdout` refits on all
  DEV, asserts equality with the frozen file, then scores the HOLDOUT once incl. DA8 and DA16),
  `code/analyst_a_posthoc.py` (`decbc6e34a7e…`; post-hoc rows, same argument).
  Run: `/home/user/kh06-scratch/venv/bin/python code/analyst_a_who.py dev` (2.8 minutes).
- Outputs in `analyst_a/`: `dev_rows.csv` (every row with all statistics), `dev_per_session.csv`,
  `dev_results.json` (MDE, levels, DA14), `dev_fit_coefs.json`, `dev_da15_composition.csv`,
  `dev_posthoc_rows.csv`, `dev_posthoc_folded_coefs.json`, `frozen_coefs.json`.

Caveats: survivor-biased 2-year history tier (likely understates down-moves); fund class and borrow flags are an
undated December 2026 snapshot (13.8% of rows unknown: not common, not leveraged); 23% of rows have no sector
fund (`rs_sec`, `sec_mv` ranked 0.5 there; DA17 on mapped names: −0.64, t −1.33); KH04F is in-sample on DEV-score;
the holdout has been scored by KH-02..KH-05 for other targets. Rule changes: none apply (bar study, no Live
record in the window). Not committed, not pushed (shared worktree).
