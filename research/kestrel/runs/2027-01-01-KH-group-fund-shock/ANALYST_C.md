Educational only — not financial advice

# KH-15 Analyst C — anatomy and use of the fund-shock tag (DEV-score only)

Written 2027-01-01 (market holiday). Rows 8-11 of PREREG (C1 coverage, C2 lead time, C3 tradability, C4 the one
descriptive trade form) plus an independent rebuild of the DEV-score P0. Every number is a **bar study on 2-year
history bars** (DEV-score, 175 good sessions 2025-09-09..2026-05-21, survivor-biased tier): not Live trades, not a
2-year backtest, not a Session replay. Every R carries the engine label **"KH-04 bar-return event study with
costs"** (the builder's `tf_*` columns; no new simulator) and has LR8 costs in. Only `*_dev` files were opened; no
`locked/` file, no other analyst's file. Alpaca 0, MarcoFlow 0, downloads 0. 7 groups (CHINA dropped by the
builder's floor; HOME kept on the literal reading).

**Configurations scored by me: 9** = 4 registered (rows 8-11) + 5 post-hoc (section 7; cannot be finalists).
The P0 rebuild and its 7 by-group lines are second calculations of registered cells (rows 1, 12-18), not new ones.

**Measured power line (first, as registered).** Per-session sd of the P0 paired difference = **3.55 points** on 171
sessions with an event. MDE at 80% power and bar 2.15: **0.89 point on 141 sessions**, 0.81 on 171. The +1.0 floor
sits just above the MDE.

**In plain words.**
1. **My P0 rebuild is negative.** Tagged members hit 5.16% of the time, their own-move-matched controls 5.68%:
   **−0.75 point** (30,202 units, 171 sessions, day t −2.76). The tag does not beat the stock's own tape on DEV; it
   is slightly worse.
2. **The trade form loses on both sides and every cost line**: long −0.120R, borrowable short −0.037R after LR8;
   −0.233R pooled at the quote. Tagged trades do no better than matched controls (long −0.056R, short −0.026R).
3. **Coverage is small.** 15.9% of the day's 50 are group members at all (8.0 a session). A fund-only shock tags
   3.7% of the 50 before their move starts (1.9 a session) and 5.6% while it is running (2.8 a session).
4. **The list is wide for what it finds**: 182 tagged rows (116 different names) a session for 9.3 hits.
5. **What is real**: the tag lands before a day-list move 1.9x as often as the same members at ordinary minutes
   (+1.95 points of the 50, day t 3.9), hits have most of their move left (median 72 minutes to the extreme, 3% of
   it gone two minutes later), and the names are liquid and borrowable. None of that survives the own-move match.
6. **Lane finalist: none.** Rows 8-11 go to the holdout as measurements only (section 8).

## 1. Failures and problems first

- **P0 rebuild fails H3 on DEV** (needs P0 − PB1 >= +0.5 with day t >= 2.0; P0 itself is −0.75, day t −2.76,
  carry t −2.53). PB1 is analyst B's cell and was not rebuilt here. On my number the run cannot reach PASS or
  PROMISING whatever the holdout shows.
- **C4 fails everywhere.** No side, cost line or reading of the side rule has avg R above zero for tagged members,
  and the tagged-minus-control difference is negative on both sides after LR8.
- **The spread eats the trade.** Median round trip is 0.03R after LR8 but **0.18R at the quote** (`hs_x` proxy);
  only 36% of tagged names are at or under the 0.15R cost filter at the quote.
- **Half-spreads are a proxy**, not quotes: an 11:21 sample by price bucket x dollar-volume third (median cell
  7.2 bp half-spread). No quote was pulled. C3 is "proxy only".
- **"Inside the move" beats "before the move"**: more day-list movers are tagged after their move began (2.8 a
  session) than before (1.9). The shock is often the members' own move (24% of tagged units, and 31% of tagged
  hits, moved 3 sigma or more in the shock minute).
- **Clock.** 28% of events sit in 09:50-09:59 and 50% before 10:30; 59% of the day list's moves start before
  10:30. The registered C4 side rule drops the 09:50-09:59 shocks (30% of units).
- **Two groups carry the ceiling**: ENER and HOME + SEMI are 9.3 of the 15.9 points. GOLD is 0.85% of the day's 50.
- **One-day checks.** No row leans on a single session except two by-group trade lines that are positive only
  because of one day (SEMI long 54%, BANK short 81% best-day share).
- Class and borrow flags are an undated December 2026 snapshot (PREREG caveat).

## 2. P0 rebuild (row 1, second calculation)

Own M0 scores from `frozen/m0_devfit.json` (largest difference from the builder's column 1e-16), own bins from the
raw facts (0 mismatches), own pandas-merge matcher: **139,919 pairs, all 139,919 identical to the builder's**.

| cell | n units | sessions | avg (pts) | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| **P0 tagged minus matched controls** | 30,202 | 171 | **−0.75** | −0.82 | −0.87 | n/a (total < 0) | **−2.76** | −2.53 |

Levels: tagged 5.16%, controls 5.68% (ratio 0.91), minute base rate 4.43%. Units without a control 881 (2.83%).
Best session 2026-05-18. 37% of sessions are positive. Analyst B's number governs; the freeze should check this
one against it (within 0.2 point).

By group (second calculation of rows 12-18; B owns them):

| group | n | sessions | avg (pts) | w/o best | w/o top 2 | best-day share | day t | carry t | tagged % | control % |
|---|---|---|---|---|---|---|---|---|---|---|
| BIO | 2,428 | 103 | +1.07 | +0.81 | +0.65 | 25% | 1.61 | 1.93 | 6.80 | 5.44 |
| ENER | 8,616 | 123 | −0.09 | −0.26 | −0.40 | n/a | −0.17 | −0.15 | 5.86 | 5.60 |
| HOME | 5,449 | 112 | −0.17 | −0.43 | −0.56 | n/a | −0.35 | −0.32 | 4.57 | 4.72 |
| BANK | 3,937 | 113 | −0.65 | −0.88 | −1.04 | n/a | −1.25 | −1.39 | 5.05 | 4.91 |
| SEMI | 3,473 | 63 | −1.29 | −1.53 | −1.66 | n/a | −2.21 | −2.75 | 5.10 | 6.43 |
| SOFT | 2,995 | 90 | −1.30 | −1.65 | −1.95 | n/a | −1.79 | −1.75 | 3.91 | 5.56 |
| GOLD | 3,304 | 117 | −2.37 | −2.74 | −3.06 | n/a | −2.68 | −2.68 | 4.39 | 7.93 |

1 of 7 groups positive (H7 needs 5). BIO's +1.07 is under every bar and is not a lead.

**List width and absolute hit rate (a session, 171 sessions):** 6.6 events, 182 tagged rows, 116 different names,
9.3 hits on 8.1 different names. One hit costs about 19 tagged rows.

## 3. C1 — coverage of the day's 50 (row 8)

One value a session = share of that session's 50 day-list rows (25 up + 25 down). 175 sessions.

| cell | rows (all sessions) | a session | avg % of the 50 | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| (i) member of one of the 7 groups (ceiling) | 1,393 | 7.96 | **15.92** | 15.78 | 15.64 | 1.4% | 26.7 | 23.4 |
| tagged by any fund-only shock that session (level) | 920 | 5.26 | 10.51 | 10.35 | 10.19 | 2.2% | 17.3 | 14.4 |
| (ii) tagged before the move (m_dec − 90 <= t <= m_dec) | 328 | 1.87 | **3.75** | 3.67 | 3.58 | 2.7% | 11.1 | 9.6 |
| (iii) tagged inside the move (m_dec < t < m_ext) | 491 | 2.81 | **5.61** | 5.48 | 5.36 | 2.9% | 12.9 | 11.9 |
| (ii) or (iii) | 685 | 3.91 | 7.83 | 7.66 | 7.54 | 2.8% | 15.0 | 12.9 |
| every tag at or after the extreme (level) | 105 | 0.60 | 1.20 | 1.07 | 0.95 | 11.4% | 5.0 | 4.5 |

The t values on shares only say the share is not zero; they are not a lift.

**Expected (ii) from the lane-A control minutes** (same members, the 6 nearest ordinary minutes; tag instances =
event x day-list row; 1,088 of 1,120 events have control minutes):

| cell | actual a session | expected a session | ratio | avg difference (pts of the 50) | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|
| (ii) before the move | 2.08 | 1.10 | 1.89x | **+1.95** | +1.86 | +1.77 | 5.4% | 3.94 | 4.25 |
| (iii) inside the move — POST-HOC | 3.35 | 1.79 | 1.87x | +3.12 | +2.73 | +2.56 | 13.2% | 4.94 | 5.19 |

This is the random-minute comparison (lane A's kind of evidence): real, and it is the volatility-clustering
reading, because the own-move match in section 2 removes it.

**(iv) Of the ~50 movers of the next 90 minutes at a shock minute, the share that are tagged members** (per event,
then a session; 1,120 events, 171 sessions): **2.78%** (w/o best 2.72, w/o top 2 2.68, best-day share 2.6%, day t
19.1, carry t 16.0) = 1.43 hits an event of 49.7 movers. Tagged members are 2.46% of the ranked names, so the
excess is **+0.32 point** (w/o best +0.27, w/o top 2 +0.24, best-day share 15.5%, day t 2.37, carry t 2.02).
44% of events have no hit at all.

**Which groups** (breakdown of row 8, counted post-hoc):

| group | day-list rows a session (% of the 50) | tagged before a session | tagged inside a session | before, % of the group's movers | events | tagged an event | hits an event | hit rate % |
|---|---|---|---|---|---|---|---|---|
| ENER | 1.72 (3.44) | 0.53 | 0.85 | 30.9 | 221 | 41.0 | 2.40 | 5.86 |
| HOME | 1.55 (3.10) | 0.38 | 0.50 | 24.4 | 158 | 34.8 | 1.58 | 4.53 |
| SEMI | 1.39 (2.79) | 0.25 | 0.31 | 17.6 | 90 | 39.0 | 1.97 | 5.04 |
| BIO | 1.29 (2.58) | 0.29 | 0.32 | 22.6 | 143 | 17.2 | 1.17 | 6.79 |
| SOFT | 0.79 (1.59) | 0.17 | 0.22 | 21.6 | 122 | 24.9 | 1.02 | 4.09 |
| BANK | 0.79 (1.58) | 0.17 | 0.31 | 21.7 | 173 | 23.1 | 1.17 | 5.05 |
| GOLD | 0.42 (0.85) | 0.09 | 0.30 | 20.3 | 213 | 16.5 | 0.69 | 4.19 |

The rest of the day's 50: 58.6% other common stocks, 25.5% funds / leveraged funds / other classes (clones stay in
the ranking, as registered). If HOME is ruled out the ceiling is 12.8% and "before" about 3.0%.

## 4. C2 — lead time (row 9)

Tagged hits: 1,597 units (1,607 hit sides), 165 sessions. Matched-control hits: 7,954 sides, 170 sessions. One
value a session = the session mean.

| cell | tagged hits | matched-control hits | tagged minus control (a session) | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|
| minutes from t + 1 to the extreme (pooled median 72 / 72; quartiles 48-85 / 51-85) | 64.9 | 65.2 | −0.15 | −0.42 | −0.60 | n/a | −0.16 | −0.14 |
| share of the move made at the open of t + 2 (pooled median 1.6% / 1.4%) | 2.7% | 1.9% | +0.7 pt | +0.6 | +0.5 | 14% | 1.67 | 1.75 |
| share made at the open of t + 6 (pooled median 8.5% / 7.8%) | 10.2% | 9.2% | +0.9 pt | +0.6 | +0.4 | 35% | 1.12 | 1.30 |
| size of the hit's move, ATR | 0.81 | 0.84 | −0.021 | −0.024 | −0.028 | n/a | −1.60 | −1.45 |

Plain reading: a tagged hit is not late. About 90% of its move is still ahead five minutes after the shock, and
only 3.7% of hits reach their extreme within 15 minutes. But that is true of any stock that goes on to be a
mover: matched-control hits look the same, and tagged hits are slightly smaller.

## 5. C3 — tradability (row 10; half-spread proxy only, no quotes pulled)

| cell | n | sessions | LR8 round trip <= 0.15R | at the quote <= 0.15R | median LR8 / quote (R) | median price | median ATR % | median half-spread | spread gate pass (proxy) | borrowable (`etb`) | median ADV20 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **tagged names** | 31,083 | 171 | **98.9%** | **35.8%** | 0.03 / 0.18 | $82 | 3% | 7.2 bp | **86.4%** | 99.3% | $228M |
| **tagged hits** | 1,597 | 165 | 98.6% | 29.4% | 0.03 / 0.19 | $88 | 3% | 7.2 bp | 82.7% | 99.4% | $224M |
| matched controls (level) | 139,919 | 171 | 99.1% | 31.8% | 0.03 / 0.20 | $95 | 3% | 7.2 bp | 76.5% | 99.4% | $240M |
| matched-control hits (level) | 7,897 | 170 | 99.0% | 25.9% | 0.04 / 0.22 | $97 | 3% | 7.2 bp | 71.0% | 99.3% | $229M |

Costs are taken at the reference price (known at the decision). Spread gate = spread (2 x half-spread) <= 30 bp
and <= 25% of the 1R stop. Per-session form of the two gate shares for tagged names: LR8 <= 0.15R 98.9% (w/o best
98.9, w/o top 2 98.9, best-day share 0.6%); spread gate 86.1% (86.0 / 85.9, 0.7%); for tagged hits 98.5% and
83.2%. Day t is not meaningful for a share near 100%.

By group (post-hoc breakdown), spread gate pass / at-the-quote <= 0.15R: SOFT 97.7% / 64.4%, SEMI 97.1% / 58.4%,
GOLD 94.0% / 61.3%, ENER 89.9% / 32.5%, BIO 85.1% / 21.7%, BANK 80.6% / 16.4%, HOME 67.2% / 15.1%.

Plain reading: liquid, borrowable names, a little better on the spread proxy than their matched controls. Fees are
small; the spread is the cost. Hits are no cheaper to trade than the rest of the list.

## 6. C4 — the one descriptive trade form (row 11; not the gate)

Side = the sign of the member's own last-30-minute move; entry at the open of bar t + 2; 1R = 0.25 x ATR14; 1R stop
on 1-minute bars; no target; exit at the close of the last bar starting <= t + 90. **Registered reading used: side
from t − 30 only** (`tf_side_src` = `c_t30`), so shocks at 09:50-09:59 are dropped (9,198 of 31,083 units); side
zero or missing 184. Left: 10,136 long, 11,475 short (11,398 borrowable). Controls = the unit's matched controls
with a valid trade on the **same side** by the same rule (shorts: borrowable on both sides of the comparison);
units with no same-side control are dropped from the difference (1,156 long, 1,423 short).

Tagged members, avg R a trade:

| side / cost line | n | sessions | avg R | w/o best day | w/o top 2 | best-day share | day t | carry t | stopped |
|---|---|---|---|---|---|---|---|---|---|
| long, before costs | 10,136 | 170 | −0.067 | — | — | — | — | — | 31.7% |
| **long, LR8** | 10,136 | 170 | **−0.120** | −0.129 | −0.135 | n/a | −4.08 | −4.43 | 31.7% |
| long, LR8-strict | 10,136 | 170 | −0.180 | −0.188 | −0.195 | n/a | −5.86 | −6.39 | |
| long, at the quote | 10,136 | 170 | −0.280 | −0.288 | −0.295 | n/a | −9.23 | −9.99 | |
| short (borrowable), before costs | 11,398 | 168 | +0.014 | — | — | — | — | — | 29.1% |
| **short (borrowable), LR8** | 11,398 | 168 | **−0.037** | −0.052 | −0.066 | n/a | −2.23 | −2.81 | 29.1% |
| short, LR8-strict | 11,398 | 168 | −0.093 | −0.109 | −0.122 | n/a | −3.69 | −4.63 | |
| short, at the quote | 11,398 | 168 | −0.191 | −0.207 | −0.219 | n/a | −6.26 | −7.67 | |
| all shorts (no borrow cut), LR8 | 11,475 | 168 | −0.039 | −0.054 | −0.067 | n/a | −2.28 | −2.87 | |
| long + borrowable short, before costs | 21,534 | 170 | −0.024 | −0.031 | −0.037 | n/a | −1.37 | −1.31 | 30.4% |
| long + borrowable short, LR8 | 21,534 | 170 | −0.076 | −0.083 | −0.089 | n/a | −3.69 | −3.53 | |
| long + borrowable short, LR8-strict | 21,534 | 170 | −0.134 | −0.141 | −0.147 | n/a | −6.17 | −5.93 | |
| long + borrowable short, at the quote | 21,534 | 170 | −0.233 | −0.240 | −0.245 | n/a | −10.53 | −9.99 | |

Best-day share is "n/a" wherever total R is at or below zero. Average charge a trade: 0.053R (LR8), 0.111R
(LR8-strict), 0.209R (at the quote).

**Tagged minus matched controls (the registered cell; one value a session):**

| side / cost line | n units | sessions | tagged R | control R | avg difference | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|
| **long, LR8** | 8,980 | 170 | −0.120 | −0.061 | **−0.056** | −0.062 | −0.068 | n/a | −1.96 | −2.05 |
| **short (borrowable), LR8** | 9,975 | 168 | −0.037 | −0.022 | **−0.026** | −0.035 | −0.042 | n/a | −0.85 | −0.97 |
| long, LR8-strict | 8,980 | 170 | −0.180 | −0.120 | −0.055 | −0.061 | −0.066 | n/a | −1.88 | −1.96 |
| short, LR8-strict | 9,975 | 168 | −0.093 | −0.081 | −0.023 | −0.033 | −0.039 | n/a | −0.75 | −0.85 |
| long, at the quote | 8,980 | 170 | −0.280 | −0.243 | −0.036 | −0.041 | −0.047 | n/a | −1.24 | −1.27 |
| short, at the quote | 9,975 | 168 | −0.191 | −0.203 | −0.001 | −0.012 | −0.018 | n/a | −0.05 | −0.05 |
| all shorts, LR8 | 10,053 | 168 | −0.039 | −0.022 | −0.026 | −0.036 | −0.043 | n/a | −0.87 | −1.00 |

(Tagged and control R are per-trade averages of all valid trades on that side; the difference is the per-session
mean over units that have a same-side control.)

Plain reading: following a tagged member's own 30-minute move after its group fund jolts loses, and loses a bit
more than following the same move in a matched stock outside the group. Scale agrees with KH-03 (−0.061R to
−0.100R). No setup card, no backlog line, no verdict.

POST-HOC, the builder's reading (09:50-09:59 shocks included, side from the 09:30 open): long −0.106R (14,484
trades, 171 sessions, w/o best −0.114, w/o top 2 −0.120, day t −3.79), short −0.035R (16,128 / 170, −0.048 /
−0.059, day t −1.82) after LR8; tagged minus controls long −0.032R (day t −1.24), short −0.006R (day t −0.21).
At the quote: long −0.266R, short −0.189R; the short difference +0.017R is one day (best-day share 106%, w/o best
−0.001R). Same answer.

POST-HOC, by group after LR8 (registered reading; `analyst_c/c4_by_group.csv`): 11 of 14 group-sides negative.
The three positives are SOFT short +0.129R (1,085 trades, 65 sessions, w/o best +0.093, w/o top 2 +0.068,
best-day share 32%, day t 1.52), SEMI long +0.102R (978 / 38, +0.052 / +0.016, 54% one day, day t 0.54) and BANK
short +0.070R (1,381 / 87, +0.014 / −0.037, 81% one day, day t 0.72). None is near the 3.1 surprise bar; none is a
lead.

## 7. Configurations counted

| # | cell | status |
|---|---|---|
| 1 | C1 coverage (i)-(iv) with its levels and the expected (ii) | registered (row 8) |
| 2 | C2 lead time | registered (row 9) |
| 3 | C3 tradability | registered (row 10) |
| 4 | C4 trade form, registered side reading, LR8 / LR8-strict / at-the-quote lines, all shorts beside | registered (row 11) |
| 5 | expected (iii) "inside the move" at control minutes | POST-HOC |
| 6 | C4 with the builder's 09:50-09:59 side from the open (LR8 and quote) | POST-HOC |
| 7 | C1 by group | POST-HOC breakdown |
| 8 | C3 by group | POST-HOC breakdown |
| 9 | C4 by group | POST-HOC breakdown |
| — | P0 rebuild + 7 by-group lines | second calculation of rows 1, 12-18 (not new) |

## 8. Frozen specification recommended for the holdout (lane C; nothing left open)

Lane C has **no finalist and no candidate**. Rows 8-11 are scored once on the HOLDOUT as measurements, printed
beside the DEV-score numbers above, never pooled, with the 88 / 53 tier halves.

- **Groups:** the 7 kept groups (SEMI, BIO, GOLD, ENER, BANK, HOME, SOFT); HOME kept on the literal "scored
  sessions" reading (86.4%), as the builder did. If the freeze rules HOME out, the same specification runs on the
  other 6 and nothing else changes. No 6-group line is printed beside a 7-group line.
- **Units:** `tag_kind == "fund_only"` and `is_event` and group in the kept list.
- **Matched pairs:** `stage2_kh15.match_units` on `pool_ok`, with M0 refitted on all 280 DEV sessions (identical
  to my matcher on DEV, 139,919 of 139,919 pairs).
- **C1:** per session, share of the 50 day-list rows that are (i) members of a kept group; (ii) tagged with
  m_dec − 90 <= t <= m_dec; (iii) tagged with m_dec < t < m_ext; the level "any tag that session"; expected (ii)
  from the control minutes in tag instances (events with >= 1 control minute, each control minute weighted
  1 / its event's count), reported as (actual − expected) / 50 a session; (iv) per event tagged hits / `n_y1`,
  averaged a session, with the tagged share of `n_ranked` beside. Code `analyst_c/c1_coverage.py` with the input
  file names switched.
- **C2:** hit sides (`y_up`, `y_dn` separately) of units and of their matched controls: `m_ext` − (t + 1),
  `shr2`, `shr6`, move in ATR; session means, pooled medians, tagged minus control a session.
- **C3:** `cost_lr8_R_ref` <= 0.15, `cost_quote_R_ref` <= 0.15, medians of `c_ref`, `atr_pct`, `hs_x_bp`,
  `adv20`; spread gate proxy = 2 x `hs_x_bp` <= 30 and 2 x `hs_x_bp` x `c_ref` / 10,000 <= 0.25 x `one_r`; `etb`
  share; tagged names and tagged hits, matched controls beside. "Proxy only" unless the costs skeptic pulls quotes.
- **C4:** `tf_valid` and `tf_side_src == "c_t30"` only; long and short apart; shorts need `etb` (unit and
  control), the all-shorts line beside; controls = matched controls with a valid trade on the same side;
  `tf_R_lr8` primary, `tf_R_strict` and `tf_R_quote` beside; per-trade levels in the house form and the
  tagged-minus-control difference one value a session. Code `analyst_c/c234_use.py`. The builder's "side from the
  open" reading and every by-group trade line are **not** scored on the holdout.
- **Statistics:** n, sessions, avg, w/o best day, w/o top 2 days, best-day share, day t, carry t (Newey-West, 5
  lags) on every row; descriptive bar |t| >= 3.1 for a surprise, which would only be a lead.
- **Wording fixed now:** whatever the holdout shows, lane C reports "coverage x%, list width n, trade form R" and
  no use as a filter, gate, watch-list switch or sizing input is proposed (rule 26, ask first).

## 9. Files

`analyst_c/common.py`, `c0_p0_rebuild.py`, `c1_coverage.py`, `c234_use.py`; outputs `c0_p0_rebuild.json`,
`c0_p0_by_group.csv`, `c1_coverage.csv`, `c1_by_group.csv`, `c1_extra.json`, `c2_leadtime.csv`, `c2_extra.json`,
`c3_tradability.csv`, `c3_session_stats.csv`, `c4_trade_form.csv`, `c4_by_group.csv`, `c4_extra.json`. Scratch
only: `/home/user/kh15-scratch/analyst_c_pairs_dev.parquet` (my matched pairs). Re-run:
`cd analyst_c && /home/user/kh15-scratch/venv/bin/python c0_p0_rebuild.py && ... c1_coverage.py && ... c234_use.py`.
