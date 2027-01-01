Educational only — not financial advice

# KH-15 ANALYST B — does the group tag say more than the member's own tape? (DEV-score only)

**In plain words.**
1. **No lift. The sign is the wrong way.** A stock tagged by its group fund's shock is one of the next 90 minutes'
   50 biggest movers **5.16%** of the time. Stocks outside the group, at the same minute, with the same own move
   so far, are **5.69%**. Matched lift P0 = **−0.75 points a session (day t −2.76, carry t −2.53)**, 30,202 tagged
   rows, 1,120 events, 171 sessions.
2. Read net of the matcher placebo (PB1 −0.03): **−0.72 points, day t −2.24**. The registered DEV condition H3
   needs **+0.5 points with day t >= 2.0**. It fails, so **PASS and PROMISING are already out of reach**, whatever
   the holdout shows. The holdout is still scored once, as registered.
3. **Quiet members (B2) show nothing**: +0.56 points a session but day t 0.84, and it is one day: −0.03 without the
   best day, −0.15 without the top 2 (3,829 rows, 170 sessions). M1 ("members that have not moved yet still have
   their move to make") is not supported.
4. **Why negative (post-hoc, counted, a reading not a result).** The shortfall is not the tag. Members of the
   same 7 groups at minutes when their own fund is QUIET run **−0.67 points** under their matched controls (day t
   −4.91, 70,503 rows, 167 sessions). Tagged minus untagged, paired by session: **−0.06 points, day t −0.21**.
   Sector-type stocks are simply less often top-50 movers than equal-looking stocks in no group (gold miners
   most: −2.4 points tagged, −2.5 untagged). **The tag adds zero on top of membership and the own move.**
5. The shortfall grows with the member's own shock-minute move: own move under 1 sigma +0.06 points (t 0.18);
   3 sigma or more **−1.82 points** (t −2.63; tagged 6.97% against 8.58%). A 3-sigma minute that arrives with the
   whole group is worth less than a 3-sigma minute a stock makes alone.
6. What is kept, honestly: against the minute's plain base rate (4.43%) tagged members are a little above
   (+0.41 points a session, ratio 1.16, day t 1.82). Their own-move twins outside the group are further above
   (+1.16 points, ratio 1.28, day t 5.98). **The own tape is the better list; the group tag is the worse one.**
7. Configurations scored here: **14 registered + 23 post-hoc = 37.** None is a finalist.

Source of every number: **bar study on 2-year history bars**, DEV-score block (175 good sessions 2025-09-09..
2026-05-21; 171 with an event). Not Live trades, not a 2-year backtest, not a Session replay. No R, no trade, so
no cost line applies to lane B (costs are lane C's rows 10-11). Files opened: `units15_dev`, `pool15_dev`,
`shocks15_dev`, `ctrl15_dev` (builder pairs, compared only) — the loader asserts block = dev and the date range.
No `*_holdout*` / `locked/` file, no other analyst's file. Alpaca 0, MarcoFlow 0, downloads 0. Rule changes inside
the window: none apply (no live rule is involved in a bar study).
Code: `analyst_b/b_common.py` (8fc46865ff5a), `b_score.py` (6ef7690d6171), `b_posthoc.py` (7ca78254f6fe). Tables
`analyst_b/01_registered_rows.csv`, `02_P0_per_session.csv`, `03_fairness.csv`, `04_posthoc_rows.csv`; prints
`main_output.txt`, `posthoc_output.txt`; counts `configs_registered.json`, `configs_posthoc.json`.

**Statistics (PREREG section 8).** One value a session = the mean over that session's units of [y(unit) − mean y
of its matched controls], in percentage points. "w/o best day" / "w/o top 2" = the mean of the session values
without the 1 / 2 sessions that help the SIGN of the mean most (for a negative mean those are the most negative
days). Best-day share = that session's value over the sum of all session values. Day t = `mcf.analytics.robust
.day_t`; carry t = Newey-West, 5 session lags. "pooled" = the plain mean over units, shown beside. DEV verdict bar
2.16 (3 verdict cells, measured 171 sessions), lead bar 1.66, surprise bar for descriptive rows |t| >= 3.1.

## 0. Failures and limits first

- **MDE line (measured).** sd of the per-session P0 value 3.55 points, 171 sessions: smallest detectable lift at
  80% power and the 2.15 bar = **0.81 points on DEV-score, 0.89 points at 141 holdout sessions**. The +1.0 floor
  sits just above it, as the PREREG said.
- **P0 is negative on DEV-score** (−0.75, t −2.76). H3 fails. The one-sided tests of the PREREG look for a
  positive lift only; a negative P0 is "FAIL — no lift over the own state", not a finding to trade the other way.
- **B2 is one day**: best day 2026-04-17 is 105% of the total; without it the mean is negative.
- **PB2 is an INFRA cell** (builder: 9,760 units against a floor of 15,542). Scored for information only: −0.52
  points, day t −1.50, 9,723 rows with a control, 144 sessions. H4 has no verdict. With P0 negative, "PB2 under
  half of P0" has no meaning anyway.
- **The matcher leaves the controls a different kind of stock.** 84.7% of P0's control rows are stocks in no
  group. The match is fair on the own move (section 2) but "member of a sector group" is itself a trait that
  lowers the hit rate (point 4). This is the main reason P0 is below zero, and it also means a positive P0 on the
  holdout would have to beat a standing −0.7 point handicap.
- **Clock.** 30% of units sit at 09:50-09:59; the shortfall is after 10:00 (−1.01, t −3.01), not in the first ten
  minutes (+0.05, t 0.08). Post-hoc.
- **CHINA was dropped by the group floor before any score** (row 17 is counted as registered, not scored).
  **HOME needs a ruling** (86.4% of all scored sessions meet the presence floor, 75.9% of HOLDOUT sessions). It
  changes nothing: P0 without HOME is −0.76 (t −2.53).
- 2.83% of P0 units have no matched control (881 of 31,083; floor 20%): dropped, counted.
- Class flags are a December 2026 snapshot; 13.8% of E(s) rows have no class and are never members or controls.

## 1. Registered rows (DEV-score; points of hit rate; one value a session)

| # | cell | n units | events | sessions | tagged hit % | control hit % | ratio | mean | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | **P0 = B1 matched lift** | 30,202 | 1,120 | 171 | 5.16 | 5.69 | 0.91 | **−0.75** | −0.61 | −0.55 | 19% | **−2.76** | −2.53 |
| 4 | PB1 matcher placebo | 29,063 | 1,119 | 171 | 5.83 | 5.67 | 1.03 | −0.03 | +0.02 | +0.06 | n/a | −0.14 | −0.17 |
| 1−4 | **P0 net of PB1** (paired by session) | 30,202 | — | 171 | — | — | — | **−0.72** | −0.60 | −0.51 | 17% | **−2.24** | −2.17 |
| 3 | B2 quiet members | 3,829 | 888 | 170 | 2.19 | 2.14 | 1.02 | +0.56 | −0.03 | −0.15 | 105% | 0.84 | 0.90 |
| 5 | PB2 rotated map (INFRA cell) | 9,723 | 383 | 144 | 3.91 | 4.40 | 0.89 | −0.52 | −0.44 | −0.37 | 15% | −1.50 | −1.39 |
| 6 | J1 joint SPY-jolt minutes | 44,445 | 1,630 | 163 | 3.79 | 4.46 | 0.85 | −0.63 | −0.56 | −0.52 | 12% | −2.31 | −2.13 |
| 7 | D1 dose, fund \|z\| >= 4 | 6,835 | 242 | 116 | 6.51 | 5.91 | 1.10 | +0.48 | +0.03 | −0.19 | 95% | 0.63 | 0.68 |
| 12 | G SEMI (SMH) | 3,473 | 90 | 63 | 5.10 | 6.43 | 0.79 | −1.29 | −1.14 | −0.99 | 13% | −2.21 | −2.75 |
| 13 | G BIO (XBI) | 2,428 | 143 | 103 | 6.80 | 5.44 | 1.25 | +1.07 | +0.81 | +0.65 | 25% | 1.61 | 1.93 |
| 14 | G GOLD (GDX) | 3,304 | 213 | 117 | 4.39 | 7.93 | 0.55 | −2.37 | −2.11 | −1.95 | 12% | −2.68 | −2.68 |
| 15 | G ENER (XLE) | 8,616 | 221 | 123 | 5.86 | 5.60 | 1.05 | −0.09 | +0.20 | +0.30 | n/a | −0.17 | −0.15 |
| 16 | G BANK (KRE) | 3,937 | 173 | 113 | 5.06 | 4.91 | 1.03 | −0.65 | −0.57 | −0.49 | 14% | −1.25 | −1.39 |
| 17 | G CHINA (KWEB) | dropped by the group floor, not scored | | | | | | | | | | | |
| 18 | G HOME (XHB) | 5,449 | 158 | 112 | 4.57 | 4.72 | 0.97 | −0.17 | −0.10 | −0.02 | 46% | −0.35 | −0.32 |
| 19 | G SOFT (IGV) | 2,995 | 122 | 90 | 3.91 | 5.56 | 0.70 | −1.30 | −1.12 | −0.98 | 15% | −1.79 | −1.75 |
| 20 | BT bitcoin apart (fund-only IBIT) | 3,246 | 214 | 113 | 6.07 | 5.72 | 1.06 | +0.50 | +0.19 | −0.08 | 62% | 0.62 | 0.63 |

- Best day named: P0 2025-12-30 (the most negative session; for a negative mean "best" = the day that helps the
  sign most). B2 2026-04-17. D1 2025-12-29. "n/a" = the total is so near zero that one day exceeds it.
- P0 per session: median −1.08 points, 37% of sessions above zero. Pooled over units −0.53 points.
- The hit rates in the table are pooled over units; the "mean" column is the per-session mean. For BANK and ENER
  the two disagree in sign (pooled +0.15 / +0.26): small, and noise either way.
- **H7 arithmetic (P0 with one group left out):** without SEMI −0.70 (t −2.45), BIO −1.06 (−3.27), GOLD −0.35
  (−1.43), ENER −1.04 (−3.57), BANK −0.75 (−2.51), HOME −0.76 (−2.53), SOFT −0.61 (−2.15). Negative in every
  case. P0 > 0 in **1 of 7** groups on DEV-score (BIO); H7 needs 5.
- No descriptive row reaches the surprise bar (|t| >= 3.1). GOLD (−2.68) and SEMI (−2.21 / carry −2.75) are the
  largest; BIO is the only positive group (+1.07, t 1.61) and BIO members are also +0.92 above their controls
  when XBI is quiet (section 3), so it is the group, not the tag.
- J1 (joint SPY-jolt minutes) looks like P0 (−0.63, t −2.31): nothing special on the market's own jolts. Not
  analysed further (KH-14 fence).
- D1 (bigger shocks): +0.48 but t 0.63 and 95% one day. No dose response.

## 2. Matching fairness (P0 units against the mean of their own controls)

Own matcher written apart from the builder's: **528,866 of 528,866 pairs identical** to `ctrl15_dev.parquet`.
Controls a unit: 5 for 25,869 units, 1-4 for 4,333. 103,702 distinct control rows serve 30,202 units.

| fact (percentile among the minute's ranked names) | tagged mean | control mean | standardised gap |
|---|---|---|---|
| `z1` own shock-minute move (in the match) | 0.701 | 0.689 | +0.05 |
| `z1` raw, in own sigmas | 2.06 | 1.96 | +0.07 |
| `rng_30` (in the match) | 0.567 | 0.571 | −0.01 |
| `rvol_sofar` (in the match) | 0.535 | 0.537 | −0.01 |
| M0 own-state score (in the match) | 0.0699 | 0.0678 | +0.03 |
| `rng_sofar` / `mv_open` / `rvol_5` / `vwap_dist` | 0.570 / 0.536 / 0.543 / 0.530 | 0.576 / 0.540 / 0.544 / 0.536 | −0.02 / −0.01 / 0.00 / −0.02 |
| `atr_pct` | 0.543 | 0.493 | **+0.27** |
| `gap` | 0.521 | 0.479 | **+0.18** |
| `ladv` | 0.516 | 0.541 | **−0.12** |
| `prng` / `rr5` / `pdv` | 0.525 / 0.521 / 0.534 | 0.513 / 0.513 / 0.522 | +0.05 / +0.03 / +0.05 |
| `or20` / `rvol20` / `fo20` | 0.574 / 0.522 / 0.536 | 0.576 / 0.522 / 0.536 | −0.01 / 0.00 / 0.00 |

- All 16 facts, percentile and raw, are in `03_fairness.csv`. The seven so-far facts and the score are matched
  within 0.07 sd. Three 09:50 facts are not: tagged members are higher-ATR%, bigger-gap, slightly less liquid
  names than their controls. M0 carries those facts and is matched; the gap that is left FAVOURS the tagged side
  (M0 0.0699 against 0.0678).
- Taking that M0 gap out makes P0 more negative: **−0.97 points, day t −3.53** (post-hoc X14). So the negative
  sign is not a matching accident on the own state; it is the membership trait of section 3.

## 3. Post-hoc rows (exploratory, each counted, none can be a finalist)

| id | row | n units | sessions | tagged hit % | control hit % | mean | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|
| X1 | P0, own move `z1` 0-1 sigma | 8,139 | 171 | 4.67 | 4.40 | +0.06 | −0.04 | −0.12 | n/a | 0.18 | 0.20 |
| X2 | P0, `z1` 1-2 | 8,313 | 171 | 4.39 | 4.78 | −0.62 | −0.56 | −0.50 | 10% | −1.78 | −1.68 |
| X3 | P0, `z1` 2-3 | 7,108 | 171 | 4.91 | 5.51 | −0.91 | −0.77 | −0.67 | 16% | −2.00 | −1.97 |
| X4 | P0, `z1` 3+ | 6,642 | 169 | 6.97 | 8.58 | −1.82 | −1.39 | −1.23 | 24% | −2.63 | −3.11 |
| X5 | P0, events 09:50-09:59 | 9,157 | 142 | 5.10 | 5.17 | +0.05 | −0.25 | −0.42 | n/a | 0.08 | 0.09 |
| X6 | P0, events 10:00-14:24 | 21,045 | 170 | 5.18 | 5.91 | −1.01 | −0.84 | −0.78 | 18% | −3.01 | −2.69 |
| X7 | P0, first half (to 2026-01-15) | 13,579 | 85 | 5.39 | 6.02 | −1.00 | −0.72 | −0.60 | 28% | −2.32 | −2.07 |
| X8 | P0, second half (from 2026-01-16) | 16,623 | 86 | 4.96 | 5.41 | −0.51 | −0.41 | −0.33 | 20% | −1.51 | −1.48 |
| X9 | PB2 with the exclusion read as t − 30..t only | 15,035 | 163 | 4.18 | 4.30 | −0.13 | −0.08 | −0.04 | 36% | −0.49 | −0.48 |
| X10 | PB2 with no exclusion | 23,623 | 171 | 4.28 | 4.55 | −0.21 | −0.16 | −0.13 | 21% | −0.93 | −0.69 |
| **X11** | **members of the other kept groups at fund-only event minutes, own fund quiet 30 minutes either side** | 70,503 | 167 | 3.61 | 4.40 | **−0.67** | −0.65 | −0.62 | 4% | **−4.91** | −4.47 |
| — | **P0 minus X11, paired by session (tag net of plain membership)** | 30,202 | 167 | — | — | **−0.06** | +0.07 | +0.14 | n/a | **−0.21** | −0.19 |
| — | P0 minus X9, paired | 30,202 | 163 | — | — | −0.61 | −0.46 | −0.38 | 25% | −1.71 | −2.06 |
| — | P0 minus registered PB2, paired (INFRA cell) | 30,202 | 144 | — | — | −0.34 | −0.17 | −0.03 | 51% | −0.83 | −0.92 |
| X12 | P0, controls = stocks in no group | 30,028 | 171 | 5.15 | 5.86 | −0.96 | −0.82 | −0.75 | 15% | −3.40 | −3.08 |
| X13 | P0, controls = members of other groups only | 22,790 | 171 | 5.17 | 5.23 | −0.48 | −0.28 | −0.19 | 42% | −1.27 | −1.42 |
| X14 | P0 minus the M0 gap left by the match | 30,202 | 171 | 5.16 | 5.69 | −0.97 | −0.83 | −0.77 | 15% | −3.53 | −3.21 |
| X15 | tagged members against the minute's base rate (4.43%) | 30,202 | 171 | 5.16 | 4.43 | +0.41 | +0.36 | +0.31 | 14% | 1.82 | 1.55 |
| X16 | their matched controls against the same base rate | 30,202 | 171 | 5.69 | 4.43 | +1.16 | +1.04 | +1.00 | 11% | 5.98 | 5.23 |

X11 by group (7 more rows, counted): the same group's members, fund quiet, against their matched controls; and
tagged minus untagged on sessions that have both.

| group | untagged members vs controls: n / mean / day t | tagged (row 12-19) mean | tagged minus untagged: sessions / mean / w/o best / w/o top 2 / day t |
|---|---|---|---|
| SEMI | 15,600 / −1.12 / −4.26 | −1.29 | 41 / +0.50 / +0.27 / +0.05 / 0.60 |
| BIO | 6,932 / +0.92 / 2.01 | +1.07 | 80 / −0.77 / −0.55 / −0.36 / −0.88 |
| GOLD | 5,177 / −2.46 / −4.90 | −2.37 | 71 / +0.96 / +0.41 / −0.11 / 0.82 |
| ENER | 12,646 / −0.63 / −1.50 | −0.09 | 87 / +0.41 / +0.16 / −0.06 / 0.52 |
| BANK | 8,463 / −0.87 / −2.11 | −0.65 | 75 / −0.24 / −0.03 / +0.18 / −0.33 |
| HOME | 12,770 / −1.11 / −4.07 | −0.17 | 87 / +1.17 / +0.81 / +0.56 / 1.64 |
| SOFT | 8,915 / −0.40 / −0.87 | −1.30 | 59 / −0.39 / −0.09 / +0.15 / −0.37 |

Readings (post-hoc, for the skeptics to break):
- **The group pattern of P0 is the group pattern of plain membership**: GOLD −2.4 tagged and −2.5 untagged, SEMI
  −1.3 / −1.1, BIO +1.1 / +0.9. Tagged minus untagged is within noise in every group (largest: HOME +1.17, t 1.64,
  1 of 7 looks at a lead bar that is not corrected).
- **Who the controls are matters**: against stocks in no group P0 is −0.96 (t −3.40); against members of other
  groups only it is −0.48 (t −1.27). Same story as X11.
- **The member is the shock, and that is the weak part**: the shortfall rises with the member's own shock-minute
  move (X1-X4). A member that itself jumped 3 sigma with its fund goes on to be a top-50 mover 6.97% of the time;
  an outside stock with the same jump, 8.58%.
- X9 / X10 (the two other readings of PB2's exclusion) are near zero (−0.13, −0.21) and do not agree with X11's
  −0.67. The difference: PB2 tags only the "next" group in the cycle at each event; X11 uses every quiet group and
  has 5-7 times the rows. X11 is the better-powered membership control, but it is post-hoc; the paired
  "P0 minus X9" is −0.61 (day t −1.71). On neither reading is the tag's own contribution above zero.
- Stable sign across the two halves of DEV-score (−1.00, −0.51).

## 4. What this says about the mechanisms (DEV-score only)

- **M1 (group news, members still have their move to make): not supported.** P0 negative; B2 (quiet members)
  zero without its best day; no dose response (D1).
- **M0 (the own tape already says it): supported, and stronger than the prior.** The prior was 0 to +1 point.
  Measured −0.75, and after taking out plain membership about 0.
- **M2 (market minute, clock): not the story.** Joint and fund-only minutes look the same; the first ten minutes
  show nothing either way.
- Optimistic salvage, stated as a lead only: the useful fact found here is the reverse one — **a sharp own move
  in a stock that is NOT moving with a group fund is the stronger "who" signal** (controls 1.28x base, 8.6% at
  3 sigma). That is KH-02 / SX4 "lone mover" territory, already measured there; it is not a new claim of this run
  and nothing is proposed.

## 5. Frozen specification recommended for the holdout — lane B (no choices left open)

Everything as in PREREG sections 4-8 and the builder's files; the rulings below close the open points.

1. **Groups: 7** — SEMI, BIO, GOLD, ENER, BANK, HOME, SOFT. CHINA dropped (group floor). **HOME kept** on the
   literal reading of the floor ("< 80% of scored sessions": 86.4%); the row "P0 without HOME" (H7 arithmetic) is
   printed beside P0 so the per-block reading is visible. No other group change.
2. **Units.** P0 = `tag_kind == "fund_only"` and `is_event` and `group` in the 7. J1 = `tag_kind == "joint"`,
   same filters. BT = `tag_kind == "btc"` and not `joint` and `is_event`. D1 = P0 units with |`fund_z`| >= 4.0.
   B2 = P0 units with `z1` < 1.0 and `rng_30_pr` < 0.5. G rows = P0 by `group` (7 rows; CHINA printed as dropped).
3. **Controls.** `stage2_kh15.match_units(units, pool, ok_col="pool_ok", score="m0")` with `m0` from
   `frozen/m0_alldev.json` (M0 refitted on all 280 DEV sessions): same session, minute and `bin`, pool row not in
   the unit's tagged group, 5 nearest by |M0 difference|, ties A-Z, fewer than 5 -> all, none -> unit dropped and
   counted. `pool_ok_strict` is not used.
4. **Per-session value** = mean over the session's units of [y − mean y of its controls]. Every row prints: n
   units, events, sessions, tagged and control hit rates (pooled over units), ratio, mean of session values,
   w/o best day, w/o top 2 days (the days that help the sign of the mean most), best-day share, best day named,
   day t (`robust.day_t`), carry t (Newey-West, 5 lags), and the 88 / 53 tier halves beside.
5. **PB1** = for P0 units with >= 2 controls, y of the control ranked 1 minus the mean y of its controls ranked
   2-5, one value a session. **H1 and H3 are read on the per-session paired difference P0 − PB1** (mean, and its
   own day t printed beside; the t bars of H1 apply to P0 itself as written).
6. **PB2** = `tag_kind == "rot"`, `is_event`, not `rot_excl` (the symmetric 30-minute reading in the files), both
   `group` and `src_group` in the 7. It is an **INFRA cell** in both blocks: printed for information, **H4 gets
   no verdict**, and no other reading of the exclusion replaces it in a verdict.
7. **H7** = count of the 7 group rows with P0 > 0 (needs 5) and the pooled P0 with its best group left out (the
   7 leave-one-out rows printed).
8. **Verdict logic, stated before the read.** H3 has FAILED on DEV-score (P0 − PB1 = −0.72 points, day t −2.24;
   bar +0.5 with t >= 2.0). PASS and PROMISING need H3, so **the run verdict for lane B can only be FAIL or
   INFRA**; the holdout P0 decides the wording ("no lift over the own state" if |P0| < 1.0 with t under 1.66;
   "real against random minutes, but it is the member's own move" if lane A's H5 holds). A negative holdout P0
   is reported as measured and is not a tradable "fade the tag" claim. The one-sided bars are not flipped.
9. **Two labelled post-hoc rows are recommended beside the registered ones on the holdout** (descriptive,
   counted, no verdict weight): **X11** = pool rows with `group` in the 7 at the (session, t) of P0 events,
   the row's group not an event group at that minute, and no shock of that group's fund in the block's shocks
   file within |t' − t| <= 30; matched with the same `match_units` call; per-session value as in 4; and
   **"P0 minus X11"** paired by session. **X15 / X16** = tagged members' and matched controls' hit rate minus
   `n_y1` / `n_ranked` of the minute. Nothing else post-hoc is carried to the holdout.
10. Code to reuse at the freeze: `analyst_b/b_common.py` (`stat`, `lift_rows`, `lift_stat`, `nw_t`) and the cell
    definitions in `b_score.py`; the X11 construction in `b_posthoc.py`. My matcher (`b_common.match`) reproduces
    the builder's pairs exactly, so either may be called.

## 6. Counts

- Registered configurations scored on DEV-score by this lane: **14** (P0, B2, PB1, PB2, J1, D1, 7 group rows,
  BT). Registered and not scored: 1 (CHINA, dropped). The H7 leave-one-out rows and "P0 − PB1" are arithmetic on
  those rows.
- Post-hoc, exploratory: **23** (X1-X16 = 16, plus the 7 per-group X11 rows). The paired differences against X9,
  PB2 and X11 are arithmetic on scored rows.
- **Total 37.** Finalists from this lane: **0**.
- Requests: Alpaca 0, MarcoFlow 0, GitHub 0, bar downloads 0. Holdout files opened: 0.
