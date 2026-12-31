Educational only — not financial advice

# KH-05 ANALYST B — WHICH WAY (DEV only)

Run 2026-12-30 KH, lane B of PREREG.md. Written 2026-12-30 evening ET, market closed. RESEARCH ONLY.
Source of every number: **bar study on 2-year history bars**, DEV-score 2025-09-09..2026-05-21 (175 sessions);
ranker fitted on DEV-fit 2025-04-07..2025-08-29 (100 sessions), 5-session inner purge not scored. Not Live
trades, not a 2-year backtest. Only `universe12_dev.parquet` was opened; no un-suffixed or `*_holdout` file, no
other analyst's file. Alpaca requests 0. No trade form here (lane C); the moves below are before costs, in ATR
units (x 4 = R at 1R = 0.25 ATR), with the cost lines beside for scale.

## In plain words (failures first)

1. **No direction. B1 does not meet its DEV condition.** The 50 names the 12:00 ranker picks move, SPY-hedged
   and against matched names, **−0.007 ATR (−0.03R)** from the 12:01 open to the close relative to their morning
   direction: day t **−0.89**, carry t −0.92, against a bar of 2.79. The lean is a hair towards reversal and is
   indistinguishable from zero.
2. **It is also far too small to matter.** The size floor is 0.05 ATR (0.20R); the result is one seventh of it.
   The median at-the-quote round trip on these names is 0.17R (17 bp), LR8-strict 0.07R, LR8 0.03R.
3. **The test could have seen a tradable lean.** Minimum detectable effect 0.0105 ATR (0.04R), well under the
   0.05 floor: this is a real "nothing", not an underpowered one.
4. Nothing in the 11 descriptive rows changes that. The largest |t| among full-sample rows is 1.5. The FOMC row
   (6 sessions, +0.075 ATR) and the leveraged-fund row (323 events, −0.057 ATR) are small-sample description.
5. **Lane finalist: none on merit.** PREREG has no finalist selection: B1 is still scored once on the holdout
   as registered, but with the DEV part of Y1 failed the WAY verdict is already **FAIL** whatever the holdout
   shows, and the trade verdict follows as FAIL ("no direction to trade"): no holdout R is to be computed.
   DEV sign for the freeze record: **reversal (negative)**.

## Counts and INFRA floors (checked before any mean)

| item | value | floor | result |
|---|---|---|---|
| top-50 rows, DEV-score | 8,750 on 175 sessions | | |
| dropped: no entry bar / zero morning side / no exit bar | 0 / 8 / 0 = 0.09% | <= 10% | pass |
| without a matched control | 0 of 8,742 (all have 5 controls) | <= 20% | pass |
| **B1 events** | **8,742** | >= 6,000 | pass |
| entry minute | 12:01 on 8,595; 12:02 119; 12:03 17; 12:04 6; 12:05 5; before 12:01: 0 | | |
| control distance in `mv_950` | median 0.026 ATR, 90th percentile 0.22 ATR | | |

Hand check: session 2026-01-15 rebuilt with separate loop code from the saved coefficients gives 50 events and
e = −0.01286, equal to the script's value.

## MDE line (printed before any cell mean)

Placebo = each event's nearest control against its other four, on the event's side: sd of the per-session mean
0.0559 ATR over 175 sessions, **MDE 0.0105 ATR = 0.042R** (80% power, one-sided 5%). Not underpowered for the
0.05 ATR floor. Median cost of the events: at the quote 17.1 bp = 0.17R (11:21 half-spread sample of KH-04
extrapolated to 12:01 and to the exit); LR8-strict 6.0 bp = 0.07R; LR8 2.4 bp = 0.03R. Median ATR 3.7% of price.
Caveat: the placebo itself has mean +0.009 ATR with day t 2.18 (the nearest control continued slightly more
than the other four). It is one seventh of the floor and below the 2.79 bar; it says the matching leaves noise of
about 0.01 ATR, the same size as the B1 result.

## The gated cell

Multiple-testing bar on DEV: **|day t| >= 2.79** (sqrt(2 ln 49), all 48 configurations, B1 counted twice), and
the carry t (Newey-West, 5 session lags) must clear it too. "w/o best day" drops the session that helps the
sign of the average most (the conservative reading for a two-sided cell).

| cell | n | sessions | effect e (ATR) | in R | w/o best day | w/o top 2 days | best-day share | day t | carry t | sessions > 0 | meets DEV condition |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **B1 = P0-WAY** top 50 of R1200, 12:01 open to CLOSE, excess over matched controls | 8,742 | 175 | **−0.0069** | −0.028 | −0.0056 | −0.0044 | 19% | **−0.89** | −0.92 | 45% | **NO** (t bar 2.79; size floor 0.05 ATR not met either) |

- Baseline / control beside it: the events' own hedged move −0.0074 ATR (t −0.87); the matched controls on the
  event's side −0.0005 ATR (t −0.15). The controls are flat, so the excess is the events' own small drift.
- PREREG's literal wording ("highest day dropped") gives −0.0103 and −0.0120: still nowhere near the bar.
- Largest sessions: +0.587 (2026-01-30), +0.279 (2025-12-10, an FOMC day), +0.206; lowest −0.226, −0.215, −0.201.

## Descriptive rows (no gate; none can be a finalist)

Effect in ATR; + = continuation of the 09:50-12:00 move. Share rows are in share points (0.01 = 1 point).

| row | n | sessions | effect | w/o best day | w/o top 2 days | best-day share | day t | carry t | note |
|---|---|---|---|---|---|---|---|---|---|
| DB1 continuation share − 50% | 8,742 | 175 | −0.0067 | −0.0052 | −0.0036 | 24% | −0.83 | −0.90 | level 49.3% |
| DB1 control share (event's side) − 50% | 8,742 | 175 | +0.0001 | −0.0008 | −0.0016 | n/a | 0.02 | 0.02 | level 50.0% |
| DB1 continuation share − control share | 8,742 | 175 | −0.0068 | −0.0053 | −0.0038 | 22% | −0.85 | −0.92 | |
| DB2 90-minute horizon, excess | 8,740 | 175 | +0.0035 | −0.0012 | −0.0021 | 135% | 0.55 | 0.58 | sign flips without one day |
| DB2 beside: own hedged, 90 minutes | 8,740 | 175 | +0.0029 | −0.0024 | −0.0034 | 182% | 0.40 | 0.43 | |
| DB3 own hedged move to CLOSE | 8,742 | 175 | −0.0074 | −0.0058 | −0.0044 | 22% | −0.87 | −0.93 | |
| DB3 own raw move to CLOSE | 8,742 | 175 | −0.0008 | +0.0019 | +0.0040 | n/a | −0.07 | −0.08 | sign flips without one day |
| DB3 beside: control hedged, event's side | 8,742 | 175 | −0.0005 | +0.0006 | +0.0015 | n/a | −0.15 | −0.17 | |
| DB3 beside: control raw, event's side | 8,742 | 175 | +0.0006 | −0.0006 | −0.0018 | n/a | 0.13 | 0.12 | |
| DB4 controls signed by their OWN morning move | 8,742 | 175 | −0.0020 | −0.0004 | +0.0008 | 81% | −0.34 | −0.39 | no universe-wide lean |
| DB4 event own hedged − controls' own-signed | 8,742 | 175 | −0.0054 | −0.0039 | −0.0024 | 28% | −0.70 | −0.72 | |
| DB4 beside: every eligible name outside the top 50, own-signed | 180,462 | 175 | +0.0006 | +0.0001 | −0.0004 | 83% | 0.22 | 0.25 | the whole universe is flat |
| DB5 morning move small (median 0.22 ATR) | 2,967 | 175 | +0.0016 | −0.0004 | −0.0025 | 127% | 0.17 | 0.18 | |
| DB5 morning move middle (0.52 ATR) | 2,808 | 175 | −0.0158 | −0.0132 | −0.0108 | 17% | −1.35 | −1.20 | |
| DB5 morning move large (0.97 ATR) | 2,967 | 175 | −0.0067 | −0.0041 | −0.0015 | 39% | −0.48 | −0.51 | no dose-response |
| DB6 morning up, excess | 4,404 | 175 | −0.0136 | −0.0103 | −0.0070 | 25% | −1.24 | −1.17 | |
| DB6 morning up, own hedged | 4,404 | 175 | −0.0182 | −0.0146 | −0.0112 | 20% | −1.55 | −1.39 | largest full-sample \|t\| |
| DB6 morning up, own raw | 4,404 | 175 | −0.0063 | −0.0029 | +0.0005 | 54% | −0.40 | −0.38 | |
| DB6 morning down, excess | 4,338 | 175 | −0.0013 | +0.0011 | +0.0032 | n/a | −0.11 | −0.11 | |
| DB6 morning down, own hedged | 4,338 | 175 | +0.0042 | −0.0002 | −0.0034 | 106% | 0.33 | 0.37 | |
| DB6 morning down, own raw | 4,338 | 175 | +0.0035 | −0.0014 | −0.0058 | 141% | 0.21 | 0.22 | |
| DB7 without leveraged / inverse funds (events and pool) | 8,419 | 175 | −0.0056 | −0.0042 | −0.0030 | 24% | −0.74 | −0.72 | same answer |
| DB7 beside: leveraged / inverse fund events only | 323 | 119 | −0.0574 | −0.0453 | −0.0373 | 22% | −1.79 | −2.23 | 323 events, under 3 a session; below the bar |
| DB8 FOMC sessions | 300 | 6 | +0.0752 | +0.0344 | +0.0091 | 62% | 1.62 | 3.27 | 6 sessions; carried by 2025-12-10 |
| DB8 other sessions | 8,442 | 169 | −0.0098 | −0.0085 | −0.0073 | 14% | −1.26 | −1.34 | |
| DB10 entry 12:05..12:09 | 8,741 | 175 | −0.0063 | −0.0050 | −0.0039 | 21% | −0.81 | −0.83 | same as 12:01 |
| DB11 list names in the top 50: list side = morning side − 50% | 2,374 | 175 | −0.0082 | −0.0053 | −0.0025 | 35% | −0.58 | −0.73 | level 49.2% |
| DB11 list names outside the top 50 | 5,439 | 175 | +0.0173 | +0.0149 | +0.0129 | 15% | 1.54 | 1.51 | level 51.7% |
| DB11 all afternoon-list names | 7,813 | 175 | +0.0117 | +0.0092 | +0.0071 | 21% | 1.16 | 1.17 | level 51.2% |

"n/a" = best-day share is not meaningful when the total is about zero (the largest session exceeds the sum).
DB9 (by bar tier) is a holdout-pass row and was not scored; all of DEV-score is on 2-year history bars.

**What the rows say.**
- The afternoon move of a flagged name is a coin flip against its morning direction: 49.3% continue (controls
  50.0%), and of the flagged names that do make the afternoon list 49.2% move on the morning side (DB11).
  The ranker finds WHO, not WHICH WAY — the same answer as KH-04 at 09:50 and every earlier direction test.
- No lean elsewhere either: all 180,462 eligible names outside the top 50 drift +0.0006 ATR in their own
  morning direction (DB4), so there is nothing universe-wide that the ranked names inherit or lose.
- No dose-response with the size of the morning move (DB5), no difference between a 12:01 and a 12:05 entry
  (DB10), no difference with or without leveraged funds (DB7). At 90 minutes the sign is the other way and
  flips without one day (DB2).
- Two rows worth a sentence, neither a lead: (a) leveraged / inverse fund events fade (−0.057 ATR, carry t
  −2.2), but that is 323 events, one cut out of 30 printed rows, below the bar and before costs; the fund-shock
  areas (KH-10/11/15) own that question. (b) FOMC sessions lean to continuation (+0.075 ATR) on 6 sessions with
  62% of it from one day; PREREG fixes this as description, never a switch. The holdout has 5 more such days.

## Optimistic reading (what can be salvaged)

- The WHO half is untouched by this: lane B only says the 12:00 list is direction-free. A list of names likely to
  move in the afternoon is still useful to setups that bring their own direction (a breakout or a fade trigger
  after 12:00 on a flagged name); that is lane A's and lane C's K-rows to quantify.
- A clean, well-powered zero (MDE 0.04R) is worth recording: "continue or fade the morning move after lunch on
  the day's active names" does not need to be asked again on this universe without a new mechanism.

## Honest limits

- DEV-score is 175 sessions on one bar tier (2-year history bars: survivor-biased, itself a trailing-volatility
  screen). Borrow and fund class are a December 2026 snapshot.
- The SPY hedge uses a 60-session beta; raw and hedged moves agree here (both about zero).
- Costs are not in these moves (they are a direction measurement); with any of the three cost lines a −0.03R
  gross lean is a loss. No rule or config change falls inside the reading of this window: nothing here is a
  setup result.

## Configurations

Registered lane B = 12 (1 gated + 11 descriptive). **Scored on DEV: 11** (B1, DB1-DB8, DB10, DB11; 30 printed
rows including the "beside" lines). DB9 waits for the holdout pass. **Post-hoc / exploratory: 0.** The literal
"highest day dropped" figures for B1 are a second reading of the same cell, not a new configuration.

## Files

- `code/analyst_b_way12.py` (reuses KH-04's `fit_lr`, the `match_controls` logic with KH-05's registered keys,
  the skeptic's `nw_t`, `mcf.analytics.robust.day_t`; no simulator).
- `analyst_b/00_funnel.json`, `01_mde.csv`, `02_B1_gated.csv`, `02_B1_per_session.csv`,
  `03_descriptive_DB1_DB11.csv`, `configs.json`, `r1200_devfit_coefs.json` (DEV-fit ranker, for analyst C's
  rebuild check: B1 within 0.002 ATR, n within 1%), `main_output.txt`.
- Re-run: `/home/user/kh05-scratch/venv/bin/python research/kestrel/runs/2026-12-30-KH-afternoon-movers/code/analyst_b_way12.py --data /home/user/kh05-scratch --out research/kestrel/runs/2026-12-30-KH-afternoon-movers/analyst_b`
- Nothing was committed or pushed by this step.
