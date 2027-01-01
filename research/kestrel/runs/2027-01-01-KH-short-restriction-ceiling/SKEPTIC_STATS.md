Educational only — not financial advice

# KH-16 How much of the day's big down-moves can a short seller take? — SKEPTIC, statistics

Run 2027-01-01-14 KH, lane H (Move Hunt), area KH-16. Written 2027-01-01 (market holiday) after the single
holdout run. Job: try to break the result. Where my numbers and the run's disagree, mine are meant to win.
RESEARCH ONLY: nothing re-tuned, no definition changed, no order, no config, no commit. Alpaca requests: 0.
MarcoFlow: 0. Locked block 2024-11-01..2025-02-28 not read (only the run's panel files, all dated from 2025-04-07).

Sources. Every number here is a **bar study**. DEV = 2-year history bars, 2025-04-07..2026-05-21 (280 sessions,
survivor-biased). HOLDOUT = 2026-06-01..2026-12-23: 88 sessions on **2-year history bars** + 53 on **Live session
bars** (52 with a dated borrow flag). Trade rows: engine "bar study" (KH-04 bar-return event study with costs),
LR8 via the panel's `ts_R_lr8` column (built from `mcf.costs`), "at the quote" beside. Not Live trades, not a
2-year backtest, not a 2-year screen. Rule-change context: none applies to a bar study; the only seam is the bar
tier at 2026-10-06.

Code: `code/skeptic_stats_01_rederive.py` .. `05_extras.py`. Tables: `skeptic_stats/`. Everything below the
re-derivation is **post hoc and descriptive**: 174 extra statistic rows (01: 14, 02: 90, 03: 24, 04: 35, 05: 11)
plus 62 balance lines. None can be a finalist or a lead without a new pre-registration.

## In plain words (what broke first)

1. **The arithmetic holds.** Every headline cell re-derives to the printed digit with separate code. A FAIL,
   B FAIL and C PASS are what the frozen rules give.
2. **Lane C's PASS is a true level and a weak test.** 16.6% of the flagged movers could not be shorted at 09:51.
   But the "5 points" it was tested against is lower than the share of ALL liquid names that cannot be shorted
   that minute (7.9%). Against its own 10-point bar the result is t 2.08, which does not clear the gate.
3. **The PASS is carried by funds, not by stocks.** 12 of the 13 names lost to the borrow flag are inverse or
   leveraged funds and unknown-class products (SOXS, SDS, SH, SPDN, UVIX, BOIL, BSP three times), flagged not
   borrowable day after day. On common stocks alone the loss is 9.2 points (t 1.93 against 5): under the bar and
   under the gate, and no higher than for the rest of the same list (9.0).
4. **Lane B's "nothing" is right, but it is not as clean as written.** The matched controls are calmer names
   (8.0% daily range against 9.7%), a quarter of them trip the line themselves inside the 30 minutes, and the
   zero is two timing effects of about ±0.045 cancelling each other. Set against the same design where no rule
   exists, the trip still shows nothing of its own.
5. **Lane A's FAIL is solid**, but "95% takeable" is an average of very different days: more than half the
   sessions have nothing blocked, five sessions hold 43% of all the blocked size, and the worst day is 33%.
6. Day 2 is not "the same as nothing": DEV and holdout together give a small continuation (−0.024, t −2.2). Not
   established, not excluded, far under its bar.

## 1. Re-derivation (own code, `skeptic_stats/01_rederive.csv`)

| cell | claimed | mine | sessions | t day / carry | other intervals (mine) |
|---|---|---|---|---|---|
| A1 Live | 4.66 | 4.6601 | 53 | −0.35 / −0.31 vs 5 | bootstrap 2.93..6.62; studentised bootstrap 3.03..7.15 |
| A2 Live | 6.11 | 6.1102 | 53 | 1.03 / 0.86 vs 5 | 4.30..9.08 |
| A3 Live | −0.36 | −0.3555 | 52 | −0.38 / −0.36 | |
| A12 (A1, 2-year bars) | 3.66 | 3.6602 | 88 | −2.85 / −4.22 vs 5 | 2.82..4.75 |
| B1 all | −0.0025 | −0.00248 | 111 (1,544 trips) | −0.15 / −0.16 | −0.043..+0.026 |
| B1 2-year / Live | +0.0053 / −0.0152 | same | 69 / 42 | 0.26 / −0.56 | |
| B2 all | −0.0150 | −0.01504 | 138 | −0.89 / −1.04 | |
| C1 Live, dated flag | 16.63 | 16.6297 (51 of 300 names) | 52 | 3.66 / 3.69 vs 5 | studentised bootstrap 11.15..24.58; pooled 17.0, session-bootstrap 11.6..22.9 |
| C1 restriction only, Live | 10.82 | 10.8247 (38 of 300) | 52 | 2.42 / 2.05 vs 5 | 6.66..16.81 |
| C1 restriction only, 2-year | 8.03 | 8.0314 | 87 | 2.39 / 2.77 vs 5 | |
| C-T2 short form, LR8 | −0.093R | −0.0932R | 2,038 trades / 52 | day t −1.52 | w/o best day −0.111, w/o top 2 −0.129, best-day share n/a (total −189.9R); at the quote −0.287R (t −4.37) |

No disagreement. Lag-1 autocorrelation of every per-session series is between −0.10 and +0.14: the Newey-West
t adds little and the day t is the right one.

## 2. Findings

### Lane C (the only PASS)

**F1. The null of 5 points is below the base rate. Severity: weakens (the PASS as a test).**
On the same 52 sessions, at the same 09:51 entry:

| group | not takeable | of which restricted / borrow flag |
|---|---|---|
| all liquid names (60,761 name-sessions) | **7.93%** | 3.23 / 5.63 |
| all 50 names of the frozen list, movers or not (2,600) | **11.89%** | 9.12 restricted |
| list names that are not flagged movers (2,259) | 11.32% | |
| **C1: flagged movers with 1R left (300)** | **16.63%** | 10.82 restricted |

Any random handful of liquid names "beats" 5 points. Corrected tests of C1: against its own **bar of 10: t 2.08**
(one-sided p 0.021; over the 8 gated tests 0.17); against the same-session universe rate 7.93: +8.70, t 2.86;
against the rest of its own list: **+5.36, t 1.79**; median paired difference −2.1, positive in 46% of sessions.
Claimed: "t 3.66 / 3.69, PASS". Mine: the level is 16.6% (interval about 11..24); the claim that movers lose more
than the list they come from is not shown.

**F2. The PASS is carried by funds. Severity: breaks the sentence "research short lists overstate capture by a
material amount" for common stocks; the frozen arithmetic is untouched.**
- The 13 borrow-only losses (`skeptic_stats/03_c1_borrow_only_names.csv`): 12 are not common stock (SOXS, SDS,
  SPDN, SSPC, BOIL, UVIX, SH, SKYD, IHI, BSP x 3) and 1 is (USAR). 11 of the 13 carried the same failing flag
  the session before (in the universe 89% of failing flags also failed the day before). None is an unknown flag.
  This is a standing property of those products, not that morning's borrow. A falling inverse fund is the same
  bet as buying its twin.
- By class: **common 251 names, 28 lost: 9.24 points per session (pooled 11.16), t 1.93 against 5, −0.35
  against 10.** Not common: 49 names, 23 lost (46.9%).
- Common movers against the common names of the same list: 9.24 against 8.99, **+0.25, t 0.13**.
- Claimed 16.63 PASS. Mine for a stock short list: 9.2 points, almost all of it the restriction (27 of 28),
  under the bar and under the gate.

**F3. Half the sessions lose nothing; the pass needed luck to clear. Severity: weakens.**
26 of 52 sessions are zero, median 3.85, five sessions are 50% or more; without the top 5 sessions 10.85. With a
standard error of 3.18 the chance of passing when the truth is exactly 10 was 18%: a pass needed an estimate of
12.95 or more, so the printed 16.6 is biased upward given that it passed. Printed "MDE 7.9"; at the run's own
gate it is 10.6. The steadier number is the restriction-only share, which repeats on three blocks: DEV 9.26,
holdout 2-year bars 8.03, Live 10.82. First 26 sessions 18.6, last 26 14.6. The second borrow source covers 15
sessions (77 names, 4 lost, 5.2% pooled): it cannot confirm the flag part.

**F4. M4 was never testable. Severity: cosmetic.**
C-T1 has 2,048 trades and C-T2 2,038: the dropped row (C-T3) is **10 trades in 8 sessions**, because C-T1 already
used KH-06's own shortable filter. "M4 not shown" says nothing about whether restricted rows are the best paper
shorts.

**F5. Multiple testing. Severity: weakens.**
Rows scored in this run: 80 registered, 128 on DEV, 318 written by the holdout script, 174 here. C1's raw
one-sided p against 5 is 0.0003: 0.0024 over the 8 gated tests (passes), 0.024 over 80, 0.096 over the 318
holdout rows, 0.13 over all 446. It passes only inside the pre-registered family and only against the soft null.
Every other gated cell has p 0.15 or more. At the 3.2 surprise line about 0.4 false hits are expected among 318
rows.

### Lane B (FAIL stands)

**F6. The controls are calmer names. Severity: weakens.**
Matching in ATR units across percent lines puts a −10% name beside a −7..−9.5% name with a smaller daily range:
atr14 / price 9.74% for trips against 7.98% for controls (0.39 standard deviations, day t 13.4; DEV 9.42 against
7.76, t 19.2). The pair value falls with that gap (slope −0.085 per log unit, t −2.66; DEV −0.111, t −3.58).
Fall size, pre-trip speed, crossing-bar range, minute and dollar volume are balanced
(`skeptic_stats/02_lane_b_balance.csv`).

**F7. A quarter of the "unrestricted" controls are restricted inside the window. Severity: weakens.**
26.3% of control rows trip within 30 minutes (HOLDOUT.md prints the per-session 18.0%) and 51.2% later that day.
The contrast is diluted by roughly 15-25%, so the ±0.034 interval is nearer ±0.04..0.046 for the real effect:
inside ±0.05, barely. Splitting does not rescue it: controls that do not trip +0.024 (t 1.47), controls that do
−0.093 (t −3.42); both are picked on the future path and the no-rule placebo shows the same pattern.

**F8. The zero is two timing effects cancelling. Severity: weakens.**
Controls may cross up to 30 minutes either side of the trip. Controls that cross at or before it: **−0.045**
(t −2.44 / −2.23; DEV −0.045, t −3.11). Slope on the minute gap: −0.140 per 30 minutes (t −6.50; DEV −0.121,
t −7.33). The same sign appears where no rule exists (placebo −0.019, mirror −0.031). Each half is as large as
the 0.05 bar.

**F9. Against its no-rule twins the trip adds nothing. Severity: confirms the FAIL.**
Pair value adjusted to equal atr%, overshoot, start slip and minute:

| design | HOLDOUT | DEV |
|---|---|---|
| trip at −10% (rule) | +0.014 (t 1.79) | +0.016 (t 2.15) |
| +10% mirror (no rule) | +0.020 (t 2.13) | +0.032 (t 3.79) |
| −7% placebo (no rule) | +0.006 (t 1.25) | +0.008 (t 1.53) |

Plunge bars (the trip bar overshoots the line by 0.5% of price or more, which no control bar may do): 79 of
1,544 trips; without them −0.0056 (t −0.32). Far controls +0.004, near controls −0.004.

**F10. "A real nothing, not a weak test" is too strong. Severity: weakens the wording.**
The printed MDE (0.040) is for a 5% one-sided test. At the run's own gate (t 2.50) the 80% MDE is **0.054**, over
the 0.05 bar; power at the bar was 72% (Live tier alone: 0.091 and 26%). The stronger statement is the two
blocks together: **B1 = −0.0008, interval −0.021..+0.019, 330 sessions**.

**F11. "The tiers disagree in sign" is noise. Severity: cosmetic.** +0.0053 against −0.0152: difference −0.021,
t −0.60.

**F12. Day 2 is not a clean nothing. Severity: weakens.**
B2: DEV −0.0298, holdout −0.0150, not different (t 0.67). Together **−0.0237 (t −2.17; interval −0.045..−0.002;
407 sessions)**: a small continuation on the day after a trip, under the gate and a quarter of its 0.10 bar.

**F13. "The design tilt is gone" is not shown. Severity: cosmetic.**
Mirror B25: DEV +0.039, holdout +0.009, difference t −1.84; together +0.025 (t 3.12). Placebo B24 together
+0.012 (t 2.19). The ladder bounce repeats exactly (B7 −0.028 both blocks, together t −5.5; B8 t −5.3); B13
together −0.019 (t −1.77).

### Lane A (FAIL stands)

**F14. No interval reaches the bar. Severity: confirms.** Studentised bootstrap upper end 7.15 against the
printed 6.54. Chance of passing a true 10 was 99.7%.

**F15. "95% takeable" is an average of unlike days and of one regime. Severity: weakens the wording.**
Live tier: 28 of 53 sessions zero, median 0, 9 sessions at 10 points or more, the top 5 sessions hold 43% of the
summed blocked share, maximum 33.3. The blocked share follows yesterday: correlation 0.44 with the number of
carried names and 0.41 with the previous session's trips; none with the size of the day's list (0.01) or the
09:50 state (down 3.9, flat 4.6, up 5.3). On the same bar tier DEV and holdout differ: A1 5.05 against 3.66
(t −2.20), A2 6.72 against 4.80 (t −2.53). Honest range of the mean: about 3.7 to 5.1 points blocked.

**F16. A15 is a one-way check. Severity: cosmetic.**
The 16.7x ratio shows proxy-restricted names carry short-exempt volume; it does not count misses. My check on
liquid names (13 sessions, 15,309 name-days): 559 proxy-restricted, 53% of them with an exempt share of 5% or
more; 273 other names reach 5% too, but 252 of those never came within 5% of the prior close (REGN, PG, DASH:
ordinary exempt activity) and only 6 had a low within 2% above the line. No sign of missed trips.

## 3. Minimum detectable effect at the run's own gate (`skeptic_stats/04_mde.csv`)

| cell | standard error | MDE as printed (2.49 x se) | 80% MDE at t 2.50 | bar above null | power at the bar |
|---|---|---|---|---|---|
| A1 Live | 0.96 | 2.39 | 3.21 | 5 | 99.7% |
| A3 Live | 0.92 | 2.30 | 3.09 | 3 | 77% |
| B1 all | 0.0162 | 0.040 | 0.054 | 0.05 | 72% |
| B1 Live only | 0.0271 | 0.068 | 0.091 | 0.05 | 26% |
| B2 all | 0.0170 | 0.042 | 0.057 | 0.10 | 100% |
| C1 Live | 3.18 | 7.92 | 10.63 | 5 | 18% |

## 4. What the NOTES may and may not say

**May say**
1. Lane A FAIL: on the liquid ATR-ranked top-25 down list about 4.7% of size is blocked at the ideal entry
   (Live session bars, 53 sessions; 3.7 on 2-year bars; 5.1 on DEV), and no interval reaches 10.
2. The blocked share is zero on most days and concentrated after mass-trip days (up to 33%).
3. The cut is a matter of definition: 4.7% (ATR-ranked liquid), 25% (%-ranked), 35% (wider %-ranked), 42% of a
   whole-day %-ranked fall after the trip.
4. Lane B FAIL: no stall or continuation of 0.05 atr14 or more at the line; DEV and holdout together −0.001
   (interval −0.021..+0.019); the trip looks like its no-rule twins.
5. Lane C, as a level: about one in six flagged movers with room left (51 of 300; interval about 11..24%) was
   not takeable at 09:51; restriction alone about 8-11% on three blocks.
6. On common stocks the loss is about 9% and almost all restriction; the borrow part is inverse / leveraged
   funds with a standing flag.
7. The proxy agrees with short-exempt volume (16.7x, 13 sessions) and a look outside it finds no missed trips.
8. The short form stays negative after costs (−0.093R LR8, 2,038 trades, 52 sessions, w/o best day −0.111,
   w/o top 2 −0.129, day t −1.52; −0.287R at the quote).

**May not say**
1. "Lane C PASS" without the three qualifiers: the null is under the universe base rate (7.9%); against the
   10-point bar t is 2.08; on common stocks it is 9.2 (t 1.93).
2. "Research short lists overstate capture by a material amount" as a general statement, or that flagged
   movers are harder to short than the rest of their list (+5.4 points, t 1.79; common stocks +0.25, t 0.13).
3. "16.6%" as a correction factor for stock short capture, or the borrow part as a morning borrow shortage.
4. "M4 not shown" as evidence that restricted rows are not the best paper shorts (10 trades).
5. "A real nothing, not a weak test" from the holdout alone, or "18% of controls trip" without the pooled 26%
   (51% by the close).
6. "The tiers disagree" (t −0.60) or "the design tilt is gone" (t −1.84; together still +0.025).
7. "Day 2 is the same / nothing": together −0.024 (t −2.17), small and unsettled.
8. "A short seller can take 95% of the down-moves" without the list definition, the regime range (94.9-96.3)
   and the bad-day figure (67%).
9. Any of the 174 rows of this file as a result, a lead or a setup idea: all post hoc.
