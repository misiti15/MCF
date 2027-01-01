Educational only — not financial advice

# KH-15 ANALYST A — the shock tag against random minutes of the same session (row 2, A1), DEV-score only

Run 2027-01-01-09 KH. Research only. **Bar study on 2-year history bars**, DEV-score block 2025-09-09..2026-05-21
(175 good sessions). Not Live trades, not a 2-year backtest, not a Session replay. No R, no trade, no costs apply
(hit rates only). Files opened: `shocks15_dev`, `units15_dev`, `ctrlmin15_dev`, `pool15_dev` (post-hoc lines only).
No `*_holdout*` file, no `locked/` file, no other analyst's file was opened. Code: `analyst_a/a1_common.py`,
`a1_run.py`, `a1_posthoc.py`; outputs `a1_results.json`, `a1_rows.csv`, `a1_posthoc_rows.csv`, `a1_per_session.csv`.

All differences are percentage points of hit rate (share of tagged members that are among the 50 biggest movers of
the next 90 minutes), ONE value per session = the mean over that session's events. "Day t" = day-clustered t
(`mcf/analytics/robust.py day_t`), "carry t" = Newey-West, 5 session lags.

## 1. Failures first

1. **A1 fails on DEV-score: the tag adds nothing over the same members at ordinary minutes of the same session.**
   −0.01 point (4.78% at the shock minute against 4.79% at the control minutes), day t −0.03, carry t −0.03,
   171 sessions, 1,088 events. Without the best day −0.06, without the top 2 days −0.11. The prior ("very likely
   positive") was wrong on this block. H5 needs A1 > 0 with t >= 2.15 on the holdout; DEV gives no sign of it.
2. **The registered control is biased against the tag, by more than the PREREG said.** Control minutes placed
   BEFORE the shock (at least 31 minutes earlier) have a 90-minute window that contains the shock minute itself,
   so they collect the shock's own move. Post-hoc split: against before-only controls −1.20 points (day t −2.46);
   against after-only controls +0.17 (day t 0.67). A post-hoc control with no window overlap at all (section 4,
   PH9) gives +0.28 points, day t 0.93. None of these is close to the +1.0 point size floor or the 2.15 bar.
3. **Precision against the base rate is small.** Tagged members hit 4.78% against a minute base rate of 4.45%:
   ratio 1.07, +0.33 point (post-hoc t 1.45). The same members at control minutes sit at +0.34 point over base:
   the whole edge over base is "these groups move a bit more than the average stock", not the shock.
4. **The lift that exists sits with members that are themselves the shock** (post-hoc, PH8): members with an own
   shock-minute move of 3 sigma or more hit 7.06% (+2.29 points over the event's control rate, day t 4.33);
   members under 2 sigma hit 4.35-4.55%, below their control rate (−0.23 and −0.50).
5. **Late shocks look worse, not better.** Clock thirds: 09:50-11:21 +0.37 (t 1.34); 11:22-12:53 −0.65 (t −1.02);
   12:54-14:24 −0.87 (t −1.00). 77% of events are in the first third.
6. **No group clears anything.** Best: GOLD +0.79 (t 1.14, best day 46% of the total, positive on 27% of days),
   BANK +0.56 (t 1.23), SEMI +0.44 (t 0.92). BIO −0.37, ENER −0.12.
7. **List width against hits:** 178 tagged names a session for 9.1 hits; 44% of events have zero hits; the tagged
   hits are 2.8% of the ~50 movers at the shock minute.
8. 32 of 1,120 fund-only events have no control minute and are dropped (18 of them GOLD), as registered.
9. Bitcoin group (apart): IBIT fund-only events +0.17 (t 0.22, 201 events); best day is 174% of the total.

## 2. Power (measured)

- Sd of the per-session value 3.34 points (PREREG guess 3-4). 171 sessions with a scored event of 175.
- Verdict bar at 170 degrees of freedom: **2.15** (one-sided 5% over 3 cells); lead bar 1.65.
- MDE at 80% power: **0.76 point** on DEV-score (171 sessions); about **0.84 point** on 141 holdout sessions if
  the sd is the same. Effects of +0.8 point or more against random minutes are ruled out on DEV-score.

## 3. Registered numbers (1 configuration: row 2; the rest is its registered description)

Counts: 1,120 fund-only events in the 7 kept groups (CHINA dropped at the build), 1,088 scored, 30,419 tagged member
rows. Control minutes per event: 6 for 1,018 events, 1-5 for 70. Events a session: mean 6.4, median 6. Tagged names
a session: mean 178, median 166. Hits a session: 9.1. Check: tagged counts and hit counts in `shocks15_dev` against
`units15_dev`: 0 mismatches on 3,183 events.

| cell | events | units | sessions | hit rate at t | at control minutes | minute base | A1 (pts) | w/o best day | w/o top 2 | best day (share) | day t | carry t | days > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| **A1 pooled, fund-only (row 2)** | 1,088 | 30,419 | 171 | 4.78% | 4.79% | 4.45% | **−0.01** | −0.06 | −0.11 | 2026-02-23 (total <= 0: n/a) | **−0.03** | −0.03 | 54% |
| clock 09:50-11:21 | 833 | 23,284 | 166 | 4.76% | 4.39% | 4.45% | +0.37 | +0.29 | +0.25 | 2026-02-23 (20%) | 1.34 | 1.38 | 57% |
| clock 11:22-12:53 | 161 | 4,454 | 101 | 5.45% | 6.10% | 4.49% | −0.65 | −0.91 | −1.09 | 2025-10-02 (n/a) | −1.02 | −1.16 | 35% |
| clock 12:54-14:24 | 94 | 2,681 | 64 | 5.50% | 6.37% | 4.44% | −0.87 | −1.28 | −1.61 | 2025-10-06 (n/a) | −1.00 | −0.98 | 36% |
| SEMI | 87 | 3,397 | 60 | 4.64% | 4.20% | 4.51% | +0.44 | +0.29 | +0.16 | 2026-05-06 (35%) | 0.92 | 1.24 | 53% |
| BIO | 140 | 2,413 | 102 | 6.42% | 6.79% | 4.48% | −0.37 | −0.64 | −0.79 | 2025-10-20 (n/a) | −0.54 | −0.60 | 39% |
| GOLD | 195 | 3,199 | 111 | 4.11% | 3.32% | 4.53% | +0.79 | +0.44 | +0.21 | 2025-10-16 (46%) | 1.14 | 1.16 | 27% |
| ENER | 220 | 9,020 | 122 | 5.07% | 5.19% | 4.45% | −0.12 | −0.23 | −0.31 | 2026-02-26 (n/a) | −0.26 | −0.27 | 45% |
| BANK | 171 | 3,942 | 111 | 3.72% | 3.17% | 4.49% | +0.56 | +0.39 | +0.26 | 2026-05-15 (31%) | 1.23 | 1.24 | 33% |
| HOME | 158 | 5,500 | 112 | 4.43% | 4.02% | 4.47% | +0.42 | +0.21 | +0.07 | 2025-10-21 (49%) | 0.98 | 0.99 | 43% |
| SOFT | 117 | 2,948 | 88 | 4.38% | 4.26% | 4.43% | +0.12 | −0.26 | −0.50 | 2025-11-04 (317%) | 0.17 | 0.17 | 36% |

- Hit rates in the table are the mean of per-session event means. Unit-weighted (all tagged rows): 5.13% at the
  shock minute against 4.85% at the control minutes.
- Clock thirds are equal-width thirds of the 09:50..14:24 window (bar starts 20-111, 112-203, 204-294).
- Pooled A1 with one group left out (arithmetic): without SEMI −0.04, BIO +0.05, GOLD −0.19, ENER +0.11,
  BANK −0.04, HOME +0.03, SOFT +0.04. Nothing turns it into a lift.
- No row reaches the 3.1 surprise bar for descriptive rows.

A1 levels beside lane B's rows 6 and 20 (those rows are lane B's; levels only):

| cell | events | units | sessions | hit rate at t | at control minutes | base | A1 (pts) | w/o best | w/o top 2 | best day (share) | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| J1 joint SPY-jolt minutes (7 groups) | 1,495 | 41,145 | 163 | 4.11% | 3.79% | 4.43% | +0.31 | +0.18 | +0.09 | 2025-12-05 (42%) | 1.24 | 1.20 |
| BT bitcoin, IBIT fund-only | 201 | 3,089 | 109 | 6.27% | 6.10% | 4.47% | +0.17 | −0.13 | −0.32 | 2026-04-08 (174%) | 0.22 | 0.24 |

Joint minutes tag members at a hit rate BELOW the base rate (4.11% against 4.43%): on a market jolt the group's
members are not the names that move most. Not analysed further (KH-14 fence).

## 4. Post-hoc lines (exploratory, counted, none can be a finalist)

| # | line | events | sessions | avg (pts) | w/o best | w/o top 2 | best day (share) | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|
| PH1 | pooled without HOME (the per-block presence reading) | 930 | 170 | +0.03 | −0.02 | −0.07 | 2026-02-23 (173%) | 0.12 | 0.13 |
| PH2 | control minutes before the shock only | 244 | 123 | −1.20 | −1.31 | −1.41 | 2026-04-01 (n/a) | −2.46 | −2.90 |
| PH3 | control minutes after the shock only | 1,030 | 170 | +0.17 | +0.12 | +0.07 | 2025-09-16 (30%) | 0.67 | 0.65 |
| PH4 | without 09:50-09:59 events | 774 | 170 | −0.35 | −0.42 | −0.47 | 2025-12-15 (n/a) | −1.20 | −1.31 |
| PH5 | without 10:00-10:05 and 14:00-14:05 events | 976 | 169 | +0.05 | −0.01 | −0.05 | 2026-02-23 (110%) | 0.18 | 0.20 |
| PH6 | both sides net of their minute's base rate | 1,088 | 171 | −0.01 | −0.06 | −0.11 | 2026-02-23 (n/a) | −0.03 | −0.04 |
| PH7 | unit-weighted session value | 1,088 | 171 | −0.04 | −0.09 | −0.13 | 2026-02-23 (n/a) | −0.14 | −0.15 |
| PH8a | members with own shock-minute move 0-1 sigma (26% of units), against the event's all-member control rate | 1,014 | 171 | −0.23 | −0.35 | −0.44 | 2025-10-16 (n/a) | −0.59 | −0.61 |
| PH8b | 1-2 sigma (27%) | 1,057 | 171 | −0.50 | −0.60 | −0.69 | 2025-11-10 (n/a) | −1.27 | −1.27 |
| PH8c | 2-3 sigma (23%) | 1,066 | 171 | +0.45 | +0.33 | +0.24 | 2025-12-15 (26%) | 1.05 | 1.04 |
| PH8d | 3 sigma or more (24%) | 1,003 | 170 | **+2.29** | +2.14 | +2.01 | 2026-03-17 (7%) | **4.33** | 5.10 |
| PH9 | control with no window overlap: the same group's members at other funds' event minutes of the same session, 91+ minutes away, own fund quiet within 30 minutes | 771 | 156 | +0.28 | +0.19 | +0.13 | 2025-10-16 (33%) | 0.93 | 0.77 |
| PH10 | PH9, control minutes before only | 94 | 60 | +0.96 | +0.60 | +0.32 | 2025-10-06 (38%) | 1.20 | 1.79 |
| PH11 | PH9, control minutes after only | 688 | 153 | +0.38 | +0.29 | +0.20 | 2025-10-16 (25%) | 1.12 | 0.94 |
| PH12 | tagged members' hit rate minus the minute's base rate | 1,088 | 171 | +0.33 | +0.27 | +0.22 | 2025-10-06 (17%) | 1.45 | 1.24 |
| PH13 | the same members at the registered control minutes minus those minutes' base | 1,088 | 171 | +0.34 | +0.26 | +0.18 | 2026-01-20 (25%) | 1.33 | 1.35 |
| PH14 | bitcoin, all IBIT shocks (joint included) | 388 | 149 | −0.43 | −0.57 | −0.69 | 2026-04-10 (n/a) | −0.87 | −0.84 |

Caveats on these lines: PH8 compares a sub-set of members with the control rate of ALL the event's members (the
control file holds counts, not names), so a member that is always jumpy is in both PH8d's numerator and the
general rate; it is a description, and lane B's matched test is the proper one. PH9's control minutes are other
funds' shock minutes (median 1 such minute an event), not random minutes. PH8d clears the 3.1 surprise bar but it
is the M0 reading (the member's own move), not a lead for the tag.

## 5. Reading

- Against random same-session minutes the tag is worth **0 points on the registered control and at most about
  +0.3 point on a control without window overlap**, on a 4.5% base. Day t is under 1.5 on every version.
- The registered control leans against the tag (before-minutes swallow the shock). Even with that removed the
  lift is a third of the size floor and not significant.
- What lift there is belongs to the quarter of members that made a 3-sigma move in the shock minute: their own
  tape already says so. This is the M0 reading, seen from lane A.
- As a watch list: about 178 names a session for about 9 hits (5.1% unit precision against 4.45% base). Not a
  cheap list.
- Optimistic side, stated honestly: the first clock third is +0.37 (t 1.34) and four groups are +0.4 to +0.8 with
  t near 1. None is a result; a morning-only or four-group cut would be a post-hoc pick and is not proposed.

## 6. Configurations

- Registered and scored by this lane: **1** (row 2, A1). Its registered descriptions: 10 lines (3 clock thirds,
  7 groups). A1 levels beside lane B's rows 6 and 20: 2 lines.
- Post-hoc, exploratory: **17** lines (PH1-PH7, PH8a-d, PH9-PH14).
- Total lines scored: 30. Alpaca requests 0, MarcoFlow 0, downloads 0.

## 7. Frozen specification recommended for the holdout, lane A (no choices left open)

Row 2 exactly as registered, computed by `code/holdout.py` from `locked/shocks15_holdout.parquet` and
`locked/ctrlmin15_holdout.parquet` only:

1. Events = rows of `shocks15` with `tag_kind == "fund_only"`, `is_event` true (>= 8 tagged members) and `group` in
   SEMI, BIO, GOLD, ENER, BANK, HOME, SOFT (CHINA dropped; **HOME kept** on the literal "80% of scored sessions"
   reading, 86.4%; the without-HOME line is printed beside as a labelled sensitivity, never the verdict number).
2. Control rows = `ctrlmin15` rows of the event with `n_members > 0` (the builder's 6 nearest grid minutes:
   5-minute grid 09:50..14:20, fund bars at t' and t' − 1, fund |z| < 2, no 3-sigma shock of the fund within 30
   minutes, |t' − t| >= 31). Events with no control row are dropped and counted.
3. Event value = 100 x [`n_hits_t` / `n_tagged` − mean over its control rows of (`n_hits` / `n_members`)].
4. Session value = the plain mean of its event values. Sessions with no scored event have no value (not zero).
5. Printed: events, units (sum of `n_tagged`), sessions, mean, w/o best day, w/o top 2 days, best day and its share
   (n/a when the total is <= 0), day t (`robust.day_t`), carry t (Newey-West, 5 lags, date order); levels beside:
   hit rate at t, at the control minutes, the minute base rate (`n_y1` / `n_ranked`), the two ratios, events and
   tagged names a session, hits a session; the 88 / 53 tier halves; DEV-score beside (−0.01, t −0.03), never pooled.
6. Bar for H5: A1 > 0 with day t AND carry t >= the one-sided 1.67% Student bar at (sessions − 1) degrees of
   freedom (2.15 at 139 sessions).
7. Description lines, fixed: clock thirds by event bar start 20-111, 112-203, 204-294; the 7 groups; the pooled
   mean with each group left out; A1 levels for joint minutes (`tag_kind == "joint"`, 7 groups) and for the bitcoin
   group (`tag_kind == "btc"` and not `joint`).
8. Two labelled sensitivity lines, fixed now so they are not a second look, and never the verdict: before-only and
   after-only control minutes (PH2 / PH3 definitions). No other line.

Expected holdout reading from DEV: H5 fails (A1 about 0). If P0 also fails, the PREREG wording "real against
random minutes, but it is the member's own move" would NOT apply; the plain "FAIL — no lift" wording would.
