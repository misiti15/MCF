Educational only — not financial advice

# KH-15 HOLDOUT — a group fund's shock as a "this group is in play" tag: scored once

Run 2027-01-01-09 KH, lane H, area KH-15. Research only: no trade, no setup, no config, no proposal.
**Bar study**: HOLDOUT 2026-06-01..2026-12-23, 141 good sessions (139 with a scored event) = 88 sessions of
**2-year history bars** (to 2026-10-05) + 53 of **Live session bars** (from 2026-10-06). Hit rates in percentage
points ("top 50 movers of the next 90 minutes", base rate 4.28%); lane C's one trade form in R after LR8 (engine
"KH-04 bar-return event study with costs"). Not Live trades, not a 2-year backtest, not a Session replay.
DEV-score (2025-09-09..2026-05-21, 175 sessions, 2-year history bars) is shown beside and never pooled.

**Overall verdict: FAIL — no lift over the own state (effects above the printed MDE of 0.74 point are ruled
out).** Tagged members hit LESS often than matched stocks on both blocks (a measurement, not a "fade" claim).
Lane A: FAIL (H5). Lane B: FAIL. Lane C: measured, no verdict. Cell-level INFRA: PB2 / H4 (floor missed).

## 1. Failures first

1. **P0 (primary, row 1) is negative again.** Members of a group whose fund just made a 3-sigma fund-only
   minute were among the next 90 minutes' 50 movers **4.78%** of the time; same-minute stocks outside the group
   with the same own state **5.22%** (ratio 0.92). Per-session mean **−0.68 point** (27,669 units, 872 events,
   139 sessions); w/o best day −0.75, w/o top 2 −0.80 (without the 1 / 2 days that help the minus sign most:
   −0.62 / −0.57); best-day share n/a (total below zero; highest day 2026-11-25); **day t −2.75, carry t −2.23**;
   37% of sessions above zero, median session −1.04. Bar needed: +1.0 point with both t >= +2.15.
   - 2-year history bars (88 sessions): −0.73, day t −2.25, carry −1.80. Live session bars (51): −0.59, day t
     −1.57, carry −1.42. DEV-score: −0.75, day t −2.76.
2. **The matcher placebo is not clean on this block.** PB1 (a unit's nearest control against its other
   controls) = −0.32 point (day t −1.47, carry −1.49; DEV-score −0.03). It is −0.65 (day t −2.44, carry −3.05)
   on the 2-year-history tier and +0.25 (t 0.71) on the Live tier. **P0 net of PB1 = −0.37 point** (w/o best
   −0.44, w/o top 2 −0.51, day t −1.14, carry −1.02; tiers −0.09 / −0.85; DEV-score −0.72, t −2.24). So the
   size of the minus on the holdout is uncertain (−0.4 to −0.7); what is certain is that there is no plus.
3. **A1 (row 2) fails: the tag does not beat random minutes of the same session either.** +0.04 point (tagged
   members 4.33% at the shock minute, 4.29% at control minutes, minute base 4.28%); 868 events (4 dropped, no
   control minute), 28,161 units, 139 sessions; w/o best day −0.02, w/o top 2 −0.08; best-day share 149%
   (2026-09-15); day t 0.16, carry t 0.14; 48% of days above zero. Tiers +0.15 (t 0.45) / −0.15 (t −0.37).
   DEV-score −0.01 (t −0.03). The prior "very likely positive against random minutes" was wrong on both blocks.
   Labelled sensitivities (not the verdict): after-only control minutes +0.20 (t 0.69); before-only −0.69
   (t −1.37); without HOME −0.05 (t −0.18).
4. **Not one group, the wrong way round (H7 fails).** P0 > 0 in 2 of 7 groups (needs 5): BIO +1.76 (day t 3.22,
   carry 2.48, w/o best +1.54, w/o top 2 +1.40, best-day share 13%), ENER +0.76 (t 1.18, 39% one day). Negative:
   SEMI −2.44 (t −4.33 / −6.12), GOLD −2.47 (t −3.22 / −4.08), BANK −1.66 (t −2.99 / −2.59), HOME −1.25
   (t −2.35 / −2.74), SOFT −0.78 (t −1.80). Pooled P0 without its best group (BIO): −1.07 (t −4.17).
5. **The bigger the fund shock, the worse (D1, row 7).** Fund |z| >= 4: −1.72 point (6,315 units, 192 events,
   99 sessions; w/o best −1.83, w/o top 2 −1.94; day t −3.29, carry −3.21; both tiers −1.68 / −1.80). DEV-score
   was +0.48 (t 0.63): opposite sign, so this is not a stable finding either way. No dose response in favour.
6. **Joint SPY-jolt minutes (J1, one row): −0.56** (40,455 units, 129 sessions, day t −1.98, carry −1.87;
   DEV −0.63). **Bitcoin apart (BT): −0.50** (3,370 units, 100 sessions, t −0.71; DEV +0.50). **PB2 (INFRA
   cell, information only): −0.61** (8,471 units against a floor of 14,131; day t −1.88) — H4 has no verdict.
7. **Lane C trade form loses after costs.** Long + borrowable short pooled: **−0.030R after LR8** (18,099
   trades, 134 sessions, w/o best −0.034, w/o top 2 −0.037, best-day share n/a, day t −2.01, carry −2.17);
   −0.081R LR8-strict (t −4.70); −0.176R at the quote (t −9.42); gross +0.019R (t 0.67). Long −0.090R (8,283
   trades, w/o best −0.098, w/o top 2 −0.106, day t −2.17, carry −2.47). Borrowable short +0.020R a trade (9,816
   trades, w/o best +0.011, w/o top 2 +0.002, best-day share 47%) but the day t is −0.49 (the per-session mean
   is below zero: the plus sits in a few heavy days). Tagged minus same-side matched controls after LR8: long
   −0.037R (t −1.11), short +0.034R (t 1.17; w/o best +0.026, w/o top 2 +0.020, 23% one day). Nothing.
8. **(iv) shrank.** Tagged members are 2.89% of the ~50 movers at a shock minute against 2.75% of the ranked
   names: +0.14 point (day t 0.92; DEV-score +0.32, t 2.37). 43% of events have no hit at all.

## 2. What held up (kept in proportion)

- **B2, quiet members (row 3), is positive on both blocks but under the bar.** Members that had NOT moved
  (own shock-minute move under 1 sigma and a below-median 30-minute range): 3.59% against 2.69% for matched
  controls, **+0.76 point** (3,312 units, 729 events, 138 sessions; w/o best day +0.62, w/o top 2 +0.49,
  best-day share 19%, 2026-11-06; day t 1.75, carry t 1.81; median session 0.00, 37% of sessions above zero).
  Tiers +0.73 (t 1.32) / +0.82 (t 1.15). DEV-score +0.56 (t 0.84, 105% one day, w/o best day −0.03). H6
  (B2 > 0 on both blocks) holds as written, but B2 misses the 2.15 verdict bar, its hit rate (3.6%) is below the
  minute's base rate (4.3%), and it is a subset of a failed primary. It changes no verdict.
- **Coverage is real but it is the random-minute kind of evidence.** Per session, of the day's 50: members of
  the 7 groups 17.69% (8.8 rows; w/o best 17.44, w/o top 2 17.27; DEV 15.92%); tagged before the move 4.74%
  (2.4 rows; 4.56 / 4.40; DEV 3.75%); tagged inside the move 6.07% (3.0 rows; DEV 5.61%); any tag that session
  11.83%. "Before the move" against the lane-A control minutes: 2.49 tag instances a session against 0.93
  expected (2.7x), +3.12 points (w/o best +2.96, w/o top 2 +2.80, best-day share 6%, day t 5.37, carry t 4.85;
  tiers +3.58 / +2.36; DEV +1.95, t 3.94). This compares shock minutes with quiet-fund minutes on the DAY list;
  the own-state match (P0) and the event label (A1) both remove it.
- **List width**: 6.3 events, 203 tagged rows, 138 different names and 9.7 hits a session = 21 tagged rows a
  hit. Unit hit rate 4.78% against a 4.28% base. Not a cheap watch list.
- **Tradability (proxy only, no quotes pulled)**: tagged names LR8 round trip <= 0.15R 98.7%; at the quote
  <= 0.15R 43.6% (median 0.16R); spread-gate proxy pass 88.9% (controls 82.7%); borrowable 99.4%; median price
  $85, half-spread 5.4 bp, ADV20 $203M. Tagged hits: 98.5% / 31.9% / 86.5% / 99.0%.
- **Lead time**: tagged hits reach their extreme 66.3 minutes after t + 1, matched-control hits 66.2 (difference
  +0.27 min, day t 0.24); share of the move made at the open of t + 2: 2% both; at t + 6: 10% vs 9% (t 1.46).
  Tagged hits are not late and not early.

## 3. Why P0 is negative (labelled post-hoc rows, frozen before the read, no verdict weight)

- **X11: it is group membership, not the tag.** Members of the same 7 groups at the same event minutes while
  their OWN fund is quiet run **−0.80 point** under their matched controls (61,155 units, 129 sessions, day t
  −4.53, carry −4.22; tiers −0.71 / −0.96; DEV-score −0.67, t −4.91). Tagged minus untagged, paired by session:
  **+0.16 point** (w/o best +0.09, w/o top 2 +0.03, 41% one day, day t 0.50; DEV −0.06). The tag adds nothing
  to plain membership.
- **X15 / X16: the own tape is the better list.** Against the minute's base rate (4.30%): tagged members +0.21
  point (day t 0.89; DEV +0.41, t 1.81); their matched controls +0.90 point (day t 5.68; DEV +1.16, t 5.98).

## 4. Conditions and verdict (PREREG section 8, FROZEN section 4)

Bars at 138 degrees of freedom: verdict **2.15** (one-sided 5%, Bonferroni over P0, A1, B2; day t AND carry t);
lead 1.66; descriptive surprise |t| >= 3.08 (two-sided 5%, Bonferroni over the 20 registered configurations).
Measured power on the holdout: sd of the per-session P0 2.92 points -> **MDE 0.74 point**.

| condition | needs | measured | result |
|---|---|---|---|
| H1 | holdout P0 − PB1 >= +1.0, ratio >= 1.20, both t >= 2.15 | −0.37 (P0 −0.68), ratio 0.92, t −2.75 / −2.23 | **fails** |
| H2 | P0 > 0 w/o best day and w/o top 2, best-day share < 50% | −0.75 / −0.80, share n/a | **fails** |
| H3 | DEV-score P0 − PB1 >= +0.5, day t >= 2.0 | −0.72, t −2.24 | **failed before the freeze** |
| H4 | PB2 under half of P0 | PB2 −0.61 on 8,471 units (floor 14,131) | **INFRA, no verdict** |
| H5 | A1 > 0, both t >= 2.15 | +0.04, t 0.16 / 0.14 | **fails** |
| H6 | B2 > 0 on both blocks | +0.76 (t 1.75) / +0.56 (t 0.84) | holds as written (under the bar) |
| H7 | P0 > 0 in >= 5 of 7 groups; pooled > 0 without the best group | 2 of 7; −1.07 without BIO | **fails** |

- **Lane A (row 2): FAIL.** No lift over random same-session minutes on either block.
- **Lane B (rows 1, 3-7, 12-20): FAIL — no lift over the own state (effects above the MDE of 0.74 point are
  ruled out).** Added as measured: P0 is below zero with |day t| and |carry t| above 2.15 on both blocks (−0.68 /
  −0.75 point), i.e. tagged members hit less often than matched stocks; net of the matcher placebo the holdout
  minus is −0.37 (t −1.14), and X11 says it is membership of these groups, not the shock. No "fade" is claimed.
  The wording "real against random minutes, but it is the member's own move" does NOT apply: A1 is not positive.
- **Lane C (rows 8-11): measured, no verdict.** Ceiling 17.7% of the day's 50, 4.7% tagged before the move,
  21 tagged rows a hit, trade form −0.030R after LR8 (−0.176R at the quote).
- **PB2 / H4: INFRA (cell).** Run-level INFRA: none.
- **Overall = the P0 verdict: FAIL.** M1 (group news reprices members that have not moved) is falsified on the
  primary; M0 (the member's own tape already says it) is the reading; M2 (SPY minute / clock) is not needed.
- **Descriptive surprises by the 3.08 bar (leads for a new pre-registration only, none in the hoped
  direction):** G SEMI −2.44 (t −4.33 / −6.12; DEV −1.29, t −2.21) and G GOLD −2.47 (t −3.22 / −4.08; DEV −2.37,
  t −2.68), both negative on both blocks and both explained by X11; D1 −1.72 (t −3.29 / −3.21) with the
  opposite sign on DEV-score. G BIO +1.76 clears on day t (3.22) but not on carry t (2.48); DEV +1.07 (t 1.61).
  No use as a filter, gate, watch-list switch or sizing input is proposed (rule 26, ask first).

## 5. Integrity of the run

- One run, no re-run, no bug fix: `holdout/RUN_ONCE.json` has one entry (2027-01-01 15:29 UTC, `--bugfix` empty).
  `code/holdout.py` sha256 `80b9617082f7` = `frozen/freeze_sha256.json`; FROZEN.md, the script, the M0 refit and
  the DEV reproduction check were committed and pushed (0017dfb5) before the run.
- The same code path reproduced every analyst DEV-score number before the freeze (`holdout/devcheck/`): P0
  −0.749 / t −2.757, PB1 −0.027, B2 +0.559, J1 −0.631, D1 +0.479, BT +0.499, X11 −0.672, A1 −0.0073, C1 15.92 /
  3.75 / 5.61, C4 −0.1205R / −0.0366R.
- Holdout counts equal the builder's (BUILD.md): 872 fund-only events, 28,262 P0 units (18,299 + 9,963 by
  tier), 2.10% without a matched control, B2 3,312 units on 138 sessions, D1 192 events, 4 events without a
  lane-A control minute, 139 sessions with an event (88 + 51).
- M0 for the holdout = `frozen/m0_alldev.json` (all 280 DEV sessions, sha256 `27dcf456babd`); the holdout `m0`
  column was empty before the run (asserted).
- **Configurations**: 76 scored on DEV-score by the analysts (A 30, B 37, C 9; 19 of the 20 registered cells,
  row 17 CHINA dropped). The holdout scored only cells frozen in FROZEN.md (97 rows x 3 parts = 291 printed
  lines: all, 2-year history bars, Live session bars); **no new configuration was added at the holdout**.
  Finalists: 0.
- Honest status of the block: its sessions were scored once each by KH-02..KH-06 and KH-10 for other targets;
  for the 7 pooled groups this is the first read. Bitcoin (row 20) was already read on both blocks by KH-03.
- Caveats: class file is an undated December 2026 snapshot; members are refitted monthly point in time; HOME
  kept on the literal floor reading (HOLDOUT presence 75.9%; P0 without HOME −0.62, day t −2.35; A1 without HOME
  −0.05); best-day figures remove the HIGHEST session (for negative rows the table files also carry
  `wo_helper1` / `wo_helper2`); C3 is a half-spread proxy, no quotes pulled; tier halves have 51 sessions or
  fewer and are noisy.
- Requests: Alpaca 0, MarcoFlow 0, downloads 0. Locked block 2024-11-01..2025-02-28 not read; no session after
  2026-12-23 opened.

Files: `holdout/rows_A.csv`, `rows_B.csv`, `rows_C.csv` (every row, all three parts), `holdout/per_session.csv`
(P0, B2, PB1, P0 − PB1, A1 per session), `holdout/results.json`, `holdout/holdout_run.log`, `holdout/tables.md`
(the tables below), `holdout/make_tables.py`, `holdout/devcheck/` (DEV reproduction).

## 6. Every frozen cell (HOLDOUT all, the two tiers, DEV-score beside)

"w/o best day" / "w/o top 2" remove the highest session(s); best-day share is "n/a" when the total is <= 0.
For C4 per-trade rows the house form is used (avg per trade without the best session(s) by total R).

### Lane B — lift over the member's own state (points of hit rate)

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share (day) | day t | carry t | tagged / control | 2-year history bars: avg (day t, sessions) | Live session bars: avg (day t, sessions) | DEV-score: avg (day t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 P0 = B1 matched lift (7 groups, fund-only) PRIMARY | 27,669 / 872 ev | 139 | -0.68 | -0.75 | -0.80 | n/a (2026-11-25) | -2.75 | -2.23 | 4.78% / 5.22% | -0.73 (-2.25, 88) | -0.59 (-1.57, 51) | -0.75 (-2.76) |
| 3 B2 quiet members (z1 < 1 and rng_30 below the minute median) | 3,312 / 729 ev | 138 | +0.76 | +0.62 | +0.49 | 19% (2026-11-06) | +1.75 | +1.81 | 3.59% / 2.69% | +0.73 (+1.32, 88) | +0.82 (+1.15, 50) | +0.56 (+0.84) |
| 4 PB1 matcher placebo (first control against its other controls) | 26,737 / 872 ev | 139 | -0.32 | -0.41 | -0.46 | n/a (2026-11-11) | -1.47 | -1.49 | 4.88% / 5.28% | -0.65 (-2.44, 88) | +0.25 (+0.71, 51) | -0.03 (-0.14) |
| 1-4 P0 net of PB1 (paired by session; the H1 / H3 size) | 27,669 | 139 | -0.37 | -0.44 | -0.51 | n/a (2026-11-25) | -1.14 | -1.02 |  | -0.09 (-0.21, 88) | -0.85 (-1.62, 51) | -0.72 (-2.24) |
| 5 PB2 rotated-map placebo (INFRA cell: floor missed, information only) | 8,471 / 257 ev | 109 | -0.61 | -0.69 | -0.77 | n/a (2026-07-31) | -1.88 | -1.65 | 3.64% / 4.20% | -0.48 (-1.21, 72) | -0.85 (-1.54, 37) | -0.52 (-1.50) |
| 6 J1 joint SPY-jolt minutes | 40,455 / 1,209 ev | 129 | -0.56 | -0.68 | -0.77 | n/a (2026-07-08) | -1.98 | -1.87 | 3.73% / 4.29% | -0.36 (-0.89, 79) | -0.88 (-2.42, 50) | -0.63 (-2.31) |
| 7 D1 dose, fund |z| >= 4 | 6,315 / 192 ev | 99 | -1.72 | -1.83 | -1.94 | n/a (2026-09-30) | -3.29 | -3.21 | 4.18% / 5.65% | -1.68 (-2.48, 66) | -1.80 (-2.25, 33) | +0.48 (+0.63) |
| 12 G SEMI | 2,881 / 61 ev | 48 | -2.44 | -2.75 | -2.88 | n/a (2026-06-16) | -4.33 | -6.12 | 2.81% / 4.95% | -2.43 (-2.30, 21) | -2.44 (-4.14, 27) | -1.29 (-2.21) |
| 13 G BIO | 3,076 / 130 ev | 91 | +1.76 | +1.54 | +1.40 | 13% (2026-09-22) | +3.22 | +2.48 | 7.61% / 5.54% | +1.13 (+1.71, 63) | +3.17 (+3.40, 28) | +1.07 (+1.61) |
| 14 G GOLD | 2,042 / 128 ev | 90 | -2.47 | -2.92 | -3.13 | n/a (2026-08-04) | -3.22 | -4.08 | 2.11% / 4.65% | -2.51 (-2.27, 56) | -2.41 (-2.60, 34) | -2.37 (-2.68) |
| 15 G ENER | 7,692 / 171 ev | 105 | +0.76 | +0.47 | +0.28 | 39% (2026-08-31) | +1.18 | +0.98 | 6.37% / 5.43% | +0.40 (+0.52, 74) | +1.60 (+1.43, 31) | -0.09 (-0.17) |
| 16 G BANK | 2,785 / 153 ev | 94 | -1.66 | -1.91 | -2.05 | n/a (2026-06-15) | -2.99 | -2.59 | 3.77% / 5.53% | -0.80 (-1.04, 58) | -3.06 (-4.29, 36) | -0.65 (-1.25) |
| 18 G HOME | 4,186 / 112 ev | 76 | -1.25 | -1.59 | -1.74 | n/a (2026-11-25) | -2.35 | -2.74 | 3.82% / 5.29% | -2.00 (-3.67, 48) | +0.03 (+0.02, 28) | -0.17 (-0.35) |
| 19 G SOFT | 5,007 / 117 ev | 88 | -0.78 | -0.95 | -1.11 | n/a (2026-07-20) | -1.80 | -1.79 | 4.17% / 4.88% | -0.76 (-1.46, 62) | -0.84 (-1.05, 26) | -1.30 (-1.79) |
| H7 arithmetic: P0 without SEMI | 24,788 / 811 ev | 139 | -0.41 | -0.47 | -0.53 | n/a (2026-11-25) | -1.52 | -1.21 | 5.01% / 5.25% | -0.60 (-1.77, 88) | -0.09 (-0.20, 51) | -0.70 (-2.45) |
| H7 arithmetic: P0 without BIO | 24,593 / 742 ev | 139 | -1.07 | -1.14 | -1.20 | n/a (2026-11-25) | -4.17 | -3.66 | 4.42% / 5.18% | -1.10 (-3.25, 88) | -1.01 (-2.63, 51) | -1.06 (-3.27) |
| H7 arithmetic: P0 without GOLD | 25,627 / 744 ev | 139 | -0.49 | -0.56 | -0.62 | n/a (2026-11-25) | -1.86 | -1.49 | 4.99% / 5.27% | -0.53 (-1.53, 88) | -0.42 (-1.05, 51) | -0.35 (-1.43) |
| H7 arithmetic: P0 without ENER | 19,977 / 701 ev | 138 | -0.89 | -0.99 | -1.07 | n/a (2026-11-25) | -3.42 | -3.61 | 4.16% / 5.14% | -0.80 (-2.49, 87) | -1.05 (-2.35, 51) | -1.04 (-3.57) |
| H7 arithmetic: P0 without BANK | 24,884 / 719 ev | 138 | -0.54 | -0.61 | -0.68 | n/a (2026-11-25) | -1.93 | -1.62 | 4.89% / 5.19% | -0.70 (-1.85, 88) | -0.26 (-0.66, 50) | -0.75 (-2.51) |
| H7 arithmetic: P0 without HOME | 23,483 / 760 ev | 139 | -0.62 | -0.68 | -0.74 | n/a (2026-12-14) | -2.35 | -1.87 | 4.95% / 5.21% | -0.63 (-1.82, 88) | -0.61 (-1.48, 51) | -0.76 (-2.53) |
| H7 arithmetic: P0 without SOFT | 22,662 / 755 ev | 139 | -0.68 | -0.79 | -0.86 | n/a (2026-08-31) | -2.32 | -1.90 | 4.91% / 5.30% | -0.63 (-1.60, 88) | -0.76 (-1.79, 51) | -0.61 (-2.15) |
| 20 BT bitcoin apart (fund-only IBIT shocks; both blocks already read by KH-03) | 3,370 / 219 ev | 100 | -0.50 | -0.93 | -1.18 | n/a (2026-11-12) | -0.71 | -0.77 | 4.96% / 5.11% | -0.07 (-0.10, 65) | -1.30 (-0.89, 35) | +0.50 (+0.61) |
| X11 POST-HOC: members of the 7 groups at fund-only event minutes, own fund quiet +-30 min | 61,155 / 628 ev | 129 | -0.80 | -0.86 | -0.93 | n/a (2026-10-02) | -4.53 | -4.22 | 3.36% / 4.35% | -0.71 (-2.95, 84) | -0.96 (-4.16, 45) | -0.67 (-4.91) |
| X11 POST-HOC: P0 minus X11 (paired by session) | 27,669 | 129 | +0.16 | +0.09 | +0.03 | 41% (2026-11-25) | +0.50 | +0.42 |  | +0.01 (+0.03, 84) | +0.43 (+0.90, 45) | -0.06 (-0.21) |
| X15 POST-HOC: tagged members minus the minute's base rate | 27,669 / 872 ev | 139 | +0.21 | +0.17 | +0.12 | 21% (2026-09-11) | +0.89 | +0.74 | 4.78% / 4.30% | +0.29 (+0.99, 88) | +0.07 (+0.18, 51) | +0.41 (+1.81) |
| X16 POST-HOC: matched controls minus the minute's base rate | 27,669 / 872 ev | 139 | +0.90 | +0.84 | +0.81 | 7% (2026-07-23) | +5.68 | +5.24 | 5.22% / 4.30% | +1.03 (+5.02, 88) | +0.67 (+2.74, 51) | +1.16 (+5.98) |

### Lane A — tag minute against random same-session minutes (points)

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share (day) | day t | carry t | tagged / control | 2-year history bars: avg (day t, sessions) | Live session bars: avg (day t, sessions) | DEV-score: avg (day t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 2 A1 fund-only tag minute against random same-session minutes (VERDICT CELL) | 28,161 / 868 ev | 139 | +0.04 | -0.02 | -0.08 | 149% (2026-09-15) | +0.16 | +0.14 | 4.33% / 4.29% | +0.15 (+0.45, 88) | -0.15 (-0.37, 51) | -0.01 (-0.03) |
| A1 clock third 09:50-11:21 (description) | 23,804 / 732 ev | 139 | +0.11 | +0.02 | -0.07 | 80% (2026-09-15) | +0.37 | +0.36 | 4.37% / 4.26% | +0.23 (+0.60, 88) | -0.10 (-0.22, 51) | +0.36 (+1.34) |
| A1 clock third 11:22-12:53 (description) | 2,826 / 87 ev | 56 | +0.35 | +0.21 | +0.08 | 41% (2026-11-03) | +0.66 | +0.52 | 5.27% / 4.92% | -0.35 (-0.48, 35) | +1.52 (+2.28, 21) | -0.65 (-1.02) |
| A1 clock third 12:54-14:24 (description) | 1,531 / 49 ev | 40 | -1.11 | -1.43 | -1.64 | n/a (2026-10-06) | -1.27 | -1.15 | 4.88% / 5.99% | -1.35 (-1.29, 23) | -0.77 (-0.51, 17) | -0.87 (-1.00) |
| A1 group SEMI (description) | 2,863 / 60 ev | 47 | +0.09 | -0.13 | -0.28 | 242% (2026-06-16) | +0.22 | +0.29 | 2.53% / 2.44% | +0.24 (+0.34, 21) | -0.02 (-0.05, 26) | +0.44 (+0.92) |
| A1 group BIO (description) | 3,105 / 130 ev | 91 | -0.65 | -0.89 | -1.01 | n/a (2026-09-22) | -0.95 | -0.79 | 7.05% / 7.70% | -0.53 (-0.65, 63) | -0.90 (-0.74, 28) | -0.37 (-0.54) |
| A1 group GOLD (description) | 2,147 / 126 ev | 88 | +0.35 | -0.10 | -0.32 | 129% (2026-08-04) | +0.49 | +0.64 | 2.13% / 1.78% | +0.38 (+0.37, 56) | +0.30 (+0.35, 32) | +0.79 (+1.14) |
| A1 group ENER (description) | 7,962 / 171 ev | 105 | +0.37 | +0.02 | -0.18 | 95% (2026-08-31) | +0.53 | +0.52 | 6.00% / 5.64% | -0.12 (-0.13, 74) | +1.52 (+1.52, 31) | -0.12 (-0.26) |
| A1 group BANK (description) | 2,801 / 152 ev | 93 | +0.34 | +0.13 | -0.04 | 62% (2026-06-15) | +0.61 | +0.53 | 3.36% / 3.02% | +1.15 (+1.41, 58) | -1.00 (-1.67, 35) | +0.56 (+1.23) |
| A1 group HOME (description) | 4,228 / 112 ev | 76 | +0.74 | +0.43 | +0.29 | 43% (2026-11-25) | +1.58 | +1.90 | 3.90% / 3.17% | +0.32 (+0.70, 48) | +1.45 (+1.47, 28) | +0.42 (+0.98) |
| A1 group SOFT (description) | 5,055 / 117 ev | 88 | +0.35 | +0.27 | +0.20 | 24% (2026-10-26) | +0.91 | +0.95 | 3.97% / 3.62% | +0.46 (+1.15, 62) | +0.09 (+0.10, 26) | +0.12 (+0.17) |
| A1 pooled without SEMI (arithmetic) | 25,298 / 808 ev | 139 | +0.06 | -0.01 | -0.07 | 115% (2026-09-15) | +0.23 | +0.20 | 4.48% / 4.42% | +0.20 (+0.56, 88) | -0.17 (-0.38, 51) | -0.04 (-0.14) |
| A1 pooled without BIO (arithmetic) | 25,056 / 738 ev | 139 | +0.08 | +0.02 | -0.04 | 80% (2026-09-15) | +0.26 | +0.26 | 3.81% / 3.73% | +0.01 (+0.03, 88) | +0.19 (+0.47, 51) | +0.05 (+0.17) |
| A1 pooled without GOLD (arithmetic) | 26,014 / 742 ev | 139 | +0.03 | -0.03 | -0.09 | 206% (2026-09-15) | +0.11 | +0.10 | 4.72% / 4.69% | +0.13 (+0.37, 88) | -0.15 (-0.35, 51) | -0.19 (-0.72) |
| A1 pooled without ENER (arithmetic) | 20,199 / 697 ev | 138 | +0.20 | +0.11 | +0.03 | 44% (2026-11-25) | +0.72 | +0.65 | 4.15% / 3.95% | +0.42 (+1.24, 87) | -0.18 (-0.39, 51) | +0.11 (+0.39) |
| A1 pooled without BANK (arithmetic) | 25,360 / 716 ev | 138 | +0.11 | +0.02 | -0.04 | 79% (2026-11-25) | +0.41 | +0.39 | 4.50% / 4.39% | +0.15 (+0.46, 88) | +0.03 (+0.08, 50) | -0.04 (-0.13) |
| A1 pooled without HOME (arithmetic) = labelled sensitivity for the HOME ruling | 23,933 / 756 ev | 138 | -0.05 | -0.11 | -0.16 | n/a (2026-09-15) | -0.18 | -0.16 | 4.32% / 4.37% | +0.07 (+0.20, 88) | -0.27 (-0.65, 50) | +0.03 (+0.12) |
| A1 pooled without SOFT (arithmetic) | 23,106 / 751 ev | 139 | -0.12 | -0.20 | -0.27 | n/a (2026-08-31) | -0.40 | -0.33 | 4.30% / 4.41% | +0.11 (+0.29, 88) | -0.51 (-1.10, 51) | +0.04 (+0.14) |
| A1 levels, joint SPY-jolt minutes (beside row 6) | 37,801 / 1,122 ev | 129 | +0.34 | +0.22 | +0.17 | 34% (2026-07-08) | +1.08 | +0.99 | 4.17% / 3.83% | +0.24 (+0.50, 79) | +0.49 (+1.71, 50) | +0.31 (+1.24) |
| A1 levels, bitcoin fund-only IBIT (beside row 20) | 3,043 / 196 ev | 95 | +0.66 | +0.24 | +0.04 | 64% (2026-11-12) | +0.91 | +1.04 | 4.41% / 3.75% | +0.66 (+0.81, 62) | +0.65 (+0.46, 33) | +0.17 (+0.22) |
| A1 SENSITIVITY (post-hoc, not the verdict): control minutes BEFORE the shock only | 4,700 / 147 ev | 85 | -0.69 | -0.83 | -0.94 | n/a (2026-07-22) | -1.37 | -1.36 | 4.66% / 5.44% | -0.92 (-1.50, 55) | -0.28 (-0.32, 30) | -1.20 (-2.46) |
| A1 SENSITIVITY (post-hoc, not the verdict): control minutes AFTER the shock only | 27,311 / 842 ev | 139 | +0.20 | +0.11 | +0.05 | 44% (2026-11-25) | +0.69 | +0.64 | 4.41% / 4.24% | +0.23 (+0.63, 88) | +0.13 (+0.30, 51) | +0.17 (+0.67) |

### Lane C — coverage, lead time, tradability, the one trade form

| cell | n | sessions | avg | w/o best day | w/o top 2 | best-day share (day) | day t | carry t | tagged / control | 2-year history bars: avg (day t, sessions) | Live session bars: avg (day t, sessions) | DEV-score: avg (day t) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 8 C1 (i) members of the 7 groups (ceiling) | 1,247 | 141 | +17.69 | +17.44 | +17.27 | 2% (2026-07-08) | +23.81 | +23.06 |  | +18.45 (+19.30, 88) | +16.42 (+14.06, 53) | +15.92 (+26.75) |
| 8 C1 level: any tag that session | 834 | 141 | +11.83 | +11.63 | +11.45 | 2% (2026-11-03) | +15.71 | +12.50 |  | +12.80 (+13.47, 88) | +10.23 (+8.42, 53) | +10.51 (+17.34) |
| 8 C1 (ii) tagged before the move (m_dec - 90 <= t <= m_dec) | 334 | 141 | +4.74 | +4.56 | +4.40 | 4% (2026-07-20) | +10.34 | +8.06 |  | +5.30 (+8.49, 88) | +3.81 (+6.04, 53) | +3.75 (+11.06) |
| 8 C1 (iii) tagged inside the move (m_dec < t < m_ext) | 428 | 141 | +6.07 | +5.96 | +5.84 | 3% (2026-07-08) | +12.59 | +10.64 |  | +6.57 (+10.58, 88) | +5.25 (+6.93, 53) | +5.61 (+12.93) |
| 8 C1 (ii) actual minus expected at the lane-A control minutes (tag instances / 50) | 351 / 872 ev | 141 | +3.12 | +2.96 | +2.80 | 6% (2026-07-20) | +5.37 | +4.85 |  | +3.58 (+4.45, 88) | +2.36 (+3.04, 53) | +1.95 (+3.94) |
| 8 C1 (iv) share of the ~50 next-90-minute movers at a shock minute that are tagged members | 1,346 / 872 ev | 139 | +2.89 | +2.86 | +2.83 | 2% (2026-07-08) | +17.70 | +13.62 |  | +2.95 (+14.51, 88) | +2.79 (+10.10, 51) | +2.78 (+19.05) |
| 8 C1 (iv) minus the tagged share of ranked names | 1,346 / 872 ev | 139 | +0.14 | +0.11 | +0.08 | 24% (2026-07-08) | +0.92 | +0.74 |  | +0.17 (+0.85, 88) | +0.10 (+0.39, 51) | +0.32 (+2.37) |
| 9 C2 lead: tagged hit sides | 1,355 | 129 | +66.32 | +66.14 | +65.97 | 1% (2026-12-09) | +67.96 | +77.91 |  | +67.04 (+57.92, 84) | +64.96 (+36.55, 45) | +64.90 (+70.27) |
| 9 C2 lead: matched-control hit sides | 6,764 | 139 | +66.17 | +66.04 | +65.92 | 1% (2026-11-11) | +109.54 | +111.64 |  | +66.94 (+97.66, 88) | +64.83 (+57.37, 51) | +65.22 (+119.30) |
| 9 C2 lead: tagged minus control hit sides | 1,355 | 129 | +0.27 | +0.01 | -0.23 | 96% (2026-10-02) | +0.24 | +0.26 |  | +0.24 (+0.18, 84) | +0.34 (+0.16, 45) | -0.15 (-0.15) |
| 9 C2 shr2: tagged hit sides | 1,355 | 129 | +0.02 | +0.02 | +0.02 | 8% (2026-12-23) | +5.16 | +5.15 |  | +0.02 (+4.15, 84) | +0.02 (+3.03, 45) | +0.03 (+7.17) |
| 9 C2 shr2: matched-control hit sides | 6,764 | 139 | +0.02 | +0.02 | +0.02 | 3% (2026-09-28) | +12.55 | +13.42 |  | +0.02 (+10.05, 88) | +0.02 (+7.47, 51) | +0.02 (+11.64) |
| 9 C2 shr2: tagged minus control hit sides | 1,355 | 129 | -0.00 | -0.01 | -0.01 | n/a (2026-12-23) | -1.16 | -1.12 |  | -0.00 (-0.80, 84) | -0.01 (-0.87, 45) | +0.01 (+1.67) |
| 9 C2 shr6: tagged hit sides | 1,355 | 129 | +0.10 | +0.10 | +0.10 | 2% (2026-09-09) | +14.91 | +15.58 |  | +0.10 (+11.53, 84) | +0.10 (+9.46, 45) | +0.10 (+13.41) |
| 9 C2 shr6: matched-control hit sides | 6,764 | 139 | +0.09 | +0.08 | +0.08 | 2% (2026-06-24) | +19.98 | +23.06 |  | +0.09 (+15.95, 88) | +0.09 (+11.93, 51) | +0.09 (+28.02) |
| 9 C2 shr6: tagged minus control hit sides | 1,355 | 129 | +0.01 | +0.01 | +0.01 | 13% (2026-06-09) | +1.46 | +1.50 |  | +0.01 (+1.02, 84) | +0.01 (+1.12, 45) | +0.01 (+1.12) |
| 9 C2 move_atr: tagged hit sides | 1,355 | 129 | +0.77 | +0.76 | +0.75 | 2% (2026-12-18) | +45.13 | +37.99 |  | +0.77 (+43.04, 84) | +0.76 (+21.24, 45) | +0.81 (+49.40) |
| 9 C2 move_atr: matched-control hit sides | 6,764 | 139 | +0.78 | +0.77 | +0.77 | 1% (2026-11-05) | +58.00 | +40.42 |  | +0.79 (+52.63, 88) | +0.77 (+29.35, 51) | +0.84 (+55.63) |
| 9 C2 move_atr: tagged minus control hit sides | 1,355 | 129 | -0.01 | -0.02 | -0.02 | n/a (2026-12-18) | -0.59 | -0.54 |  | -0.01 (-0.61, 84) | -0.01 (-0.21, 45) | -0.02 (-1.60) |
| 11 C4 after LR8 long: tagged | 8,283 | 133 | -0.090 | -0.098 | -0.106 | n/a (2026-10-23) | -2.17 | -2.47 |  | -0.105 (-2.14, 85) | -0.065 (-0.85, 48) | -0.120 (-4.08) |
| 11 C4 after LR8 long: matched controls, same side | 39,841 | 134 | -0.020 | -0.030 | -0.039 | n/a (2026-11-04) | -1.80 | -2.10 |  | -0.047 (-1.98, 85) | +0.025 (-0.65, 49) | -0.061 (-3.08) |
| 11 C4 after LR8 long: tagged minus matched controls | 7,471 | 133 | -0.037 | -0.048 | -0.056 | n/a (2026-06-11) | -1.11 | -1.19 |  | -0.042 (-0.97, 85) | -0.027 (-0.54, 48) | -0.056 (-1.96) |
| 11 C4 after LR8 short: tagged | 9,816 | 133 | +0.020 | +0.011 | +0.002 | 47% (2026-08-19) | -0.49 | -0.58 |  | +0.028 (-0.05, 84) | +0.008 (-0.66, 49) | -0.037 (-2.23) |
| 11 C4 after LR8 short: matched controls, same side | 40,392 | 134 | -0.026 | -0.037 | -0.047 | n/a (2026-11-17) | -1.67 | -1.61 |  | -0.003 (-0.25, 85) | -0.067 (-2.34, 49) | -0.022 (-2.24) |
| 11 C4 after LR8 short: tagged minus matched controls | 8,674 | 133 | +0.034 | +0.026 | +0.020 | 23% (2026-11-04) | +1.17 | +1.26 |  | +0.024 (+0.70, 84) | +0.051 (+0.97, 49) | -0.026 (-0.85) |
| 11 C4 after LR8-strict long: tagged | 8,283 | 133 | -0.140 | -0.149 | -0.156 | n/a (2026-10-23) | -3.44 | -3.88 |  | -0.156 (-3.23, 85) | -0.113 (-1.52, 48) | -0.180 (-5.86) |
| 11 C4 after LR8-strict long: matched controls, same side | 39,841 | 134 | -0.071 | -0.081 | -0.089 | n/a (2026-11-04) | -3.62 | -4.22 |  | -0.098 (-3.74, 85) | -0.026 (-1.52, 49) | -0.120 (-5.50) |
| 11 C4 after LR8-strict long: tagged minus matched controls | 7,471 | 133 | -0.039 | -0.051 | -0.059 | n/a (2026-06-11) | -1.18 | -1.27 |  | -0.046 (-1.04, 85) | -0.028 (-0.57, 48) | -0.055 (-1.88) |
| 11 C4 after LR8-strict short: tagged | 9,816 | 133 | -0.031 | -0.040 | -0.049 | n/a (2026-08-19) | -1.87 | -2.25 |  | -0.024 (-1.27, 84) | -0.043 (-1.37, 49) | -0.093 (-3.69) |
| 11 C4 after LR8-strict short: matched controls, same side | 40,392 | 134 | -0.077 | -0.087 | -0.098 | n/a (2026-11-17) | -3.52 | -3.36 |  | -0.052 (-1.77, 85) | -0.118 (-3.43, 49) | -0.081 (-4.50) |
| 11 C4 after LR8-strict short: tagged minus matched controls | 8,674 | 133 | +0.031 | +0.024 | +0.018 | 25% (2026-11-04) | +1.08 | +1.15 |  | +0.020 (+0.59, 84) | +0.051 (+0.95, 49) | -0.023 (-0.75) |
| 11 C4 at the quote (LR8 + 2 x hs_x) long: tagged | 8,283 | 133 | -0.236 | -0.244 | -0.252 | n/a (2026-10-23) | -5.89 | -6.57 |  | -0.250 (-5.29, 85) | -0.212 (-2.86, 48) | -0.280 (-9.23) |
| 11 C4 at the quote (LR8 + 2 x hs_x) long: matched controls, same side | 39,841 | 134 | -0.179 | -0.186 | -0.194 | n/a (2026-11-25) | -7.47 | -8.68 |  | -0.204 (-7.52, 85) | -0.136 (-3.34, 49) | -0.243 (-10.56) |
| 11 C4 at the quote (LR8 + 2 x hs_x) long: tagged minus matched controls | 7,471 | 133 | -0.032 | -0.043 | -0.051 | n/a (2026-06-11) | -0.98 | -1.05 |  | -0.039 (-0.89, 85) | -0.020 (-0.41, 48) | -0.036 (-1.24) |
| 11 C4 at the quote (LR8 + 2 x hs_x) short: tagged | 9,816 | 133 | -0.126 | -0.135 | -0.143 | n/a (2026-08-19) | -4.44 | -5.40 |  | -0.122 (-3.64, 84) | -0.133 (-2.59, 49) | -0.191 (-6.26) |
| 11 C4 at the quote (LR8 + 2 x hs_x) short: matched controls, same side | 40,392 | 134 | -0.188 | -0.199 | -0.209 | n/a (2026-11-17) | -7.63 | -7.21 |  | -0.164 (-5.28, 85) | -0.228 (-5.66, 49) | -0.203 (-9.25) |
| 11 C4 at the quote (LR8 + 2 x hs_x) short: tagged minus matched controls | 8,674 | 133 | +0.041 | +0.033 | +0.027 | 20% (2026-11-04) | +1.42 | +1.51 |  | +0.026 (+0.77, 84) | +0.067 (+1.25, 49) | -0.001 (-0.05) |
| 11 C4 after LR8, all shorts beside (no etb cut) short: tagged | 9,880 | 133 | +0.020 | +0.010 | +0.001 | 48% (2026-08-19) | -0.51 | -0.60 |  | +0.028 (-0.06, 84) | +0.007 (-0.68, 49) | -0.039 (-2.28) |
| 11 C4 after LR8, all shorts beside (no etb cut) short: matched controls, same side | 40,679 | 134 | -0.026 | -0.037 | -0.048 | n/a (2026-11-17) | -1.67 | -1.61 |  | -0.003 (-0.28, 85) | -0.066 (-2.30, 49) | -0.022 (-2.25) |
| 11 C4 after LR8, all shorts beside (no etb cut) short: tagged minus matched controls | 8,738 | 133 | +0.033 | +0.025 | +0.019 | 24% (2026-11-04) | +1.14 | +1.22 |  | +0.024 (+0.72, 84) | +0.048 (+0.90, 49) | -0.026 (-0.87) |
| 11 C4 long + borrowable short pooled, gross: tagged | 18,099 | 134 | +0.019 | +0.015 | +0.011 | 22% (2026-11-04) | +0.67 | +0.73 |  | +0.016 (+0.14, 85) | +0.023 (+0.93, 49) | -0.024 (-1.37) |
| 11 C4 long + borrowable short pooled, after LR8: tagged | 18,099 | 134 | -0.030 | -0.034 | -0.037 | n/a (2026-07-10) | -2.01 | -2.17 |  | -0.033 (-2.02, 85) | -0.025 (-0.64, 49) | -0.076 (-3.69) |
| 11 C4 long + borrowable short pooled, after LR8-strict: tagged | 18,099 | 134 | -0.081 | -0.085 | -0.088 | n/a (2026-07-10) | -4.70 | -5.04 |  | -0.085 (-4.20, 85) | -0.075 (-2.21, 49) | -0.134 (-6.17) |
| 11 C4 long + borrowable short pooled, at the quote: tagged | 18,099 | 134 | -0.176 | -0.180 | -0.184 | n/a (2026-07-10) | -9.42 | -9.74 |  | -0.181 (-8.08, 85) | -0.169 (-4.94, 49) | -0.233 (-10.53) |

Levels (no per-session statistic):

- HOLDOUT all — 8 C1 list width a session (levels): n 28,262.00, events 872.00, sessions 139.00, events_per_session 6.27, names_per_session 138.37, hits_per_session 9.68, rows_per_session 203.32, rows_per_hit 21.00
- HOLDOUT all — 10 C3 tagged names: n 28,262.00, sessions 139.00, lr8_le_015R_pct 98.66, quote_le_015R_pct 43.57, median_lr8_R 0.03, median_quote_R 0.16, median_price 85.27, median_atr_pct 0.04, median_hs_bp 5.43, spread_gate_pass_pct 88.93, etb_pct 99.39, median_adv20_musd 203.42
- HOLDOUT all — 10 C3 tagged hits: n 1,346.00, sessions 129.00, lr8_le_015R_pct 98.51, quote_le_015R_pct 31.87, median_lr8_R 0.03, median_quote_R 0.18, median_price 86.28, median_atr_pct 0.03, median_hs_bp 5.43, spread_gate_pass_pct 86.48, etb_pct 98.96, median_adv20_musd 194.12
- HOLDOUT all — 10 C3 matched controls (beside): n 129,276.00, sessions 139.00, lr8_le_015R_pct 99.28, quote_le_015R_pct 38.41, median_lr8_R 0.03, median_quote_R 0.18, median_price 99.08, median_atr_pct 0.03, median_hs_bp 5.43, spread_gate_pass_pct 82.65, etb_pct 99.33, median_adv20_musd 228.99
- HOLDOUT all — 10 C3 matched-control hits (beside): n 6,705.00, sessions 139.00, lr8_le_015R_pct 99.36, quote_le_015R_pct 30.14, median_lr8_R 0.04, median_quote_R 0.20, median_price 103.20, median_atr_pct 0.03, median_hs_bp 6.52, spread_gate_pass_pct 78.69, etb_pct 99.46, median_adv20_musd 211.94
- 2-year history bars — 8 C1 list width a session (levels): n 18,299.00, events 562.00, sessions 88.00, events_per_session 6.39, names_per_session 142.27, hits_per_session 9.91, rows_per_session 207.94, rows_per_hit 20.99
- 2-year history bars — 10 C3 tagged names: n 18,299.00, sessions 88.00, lr8_le_015R_pct 98.63, quote_le_015R_pct 42.73, median_lr8_R 0.03, median_quote_R 0.17, median_price 85.01, median_atr_pct 0.03, median_hs_bp 5.43, spread_gate_pass_pct 88.87, etb_pct 99.33, median_adv20_musd 208.24
- 2-year history bars — 10 C3 tagged hits: n 872.00, sessions 84.00, lr8_le_015R_pct 98.05, quote_le_015R_pct 31.08, median_lr8_R 0.04, median_quote_R 0.19, median_price 87.02, median_atr_pct 0.03, median_hs_bp 5.43, spread_gate_pass_pct 86.70, etb_pct 98.74, median_adv20_musd 206.67
- 2-year history bars — 10 C3 matched controls (beside): n 83,723.00, sessions 88.00, lr8_le_015R_pct 99.19, quote_le_015R_pct 38.45, median_lr8_R 0.03, median_quote_R 0.18, median_price 98.74, median_atr_pct 0.03, median_hs_bp 5.43, spread_gate_pass_pct 83.13, etb_pct 99.34, median_adv20_musd 229.54
- 2-year history bars — 10 C3 matched-control hits (beside): n 4,283.00, sessions 88.00, lr8_le_015R_pct 99.28, quote_le_015R_pct 30.31, median_lr8_R 0.03, median_quote_R 0.20, median_price 100.61, median_atr_pct 0.03, median_hs_bp 6.52, spread_gate_pass_pct 80.50, etb_pct 99.56, median_adv20_musd 215.33
- Live session bars — 8 C1 list width a session (levels): n 9,963.00, events 310.00, sessions 51.00, events_per_session 6.08, names_per_session 131.63, hits_per_session 9.29, rows_per_session 195.35, rows_per_hit 21.02
- Live session bars — 10 C3 tagged names: n 9,963.00, sessions 51.00, lr8_le_015R_pct 98.72, quote_le_015R_pct 45.10, median_lr8_R 0.03, median_quote_R 0.16, median_price 85.87, median_atr_pct 0.04, median_hs_bp 5.43, spread_gate_pass_pct 89.03, etb_pct 99.51, median_adv20_musd 196.55
- Live session bars — 10 C3 tagged hits: n 474.00, sessions 45.00, lr8_le_015R_pct 99.37, quote_le_015R_pct 33.33, median_lr8_R 0.03, median_quote_R 0.18, median_price 83.03, median_atr_pct 0.03, median_hs_bp 6.52, spread_gate_pass_pct 86.08, etb_pct 99.37, median_adv20_musd 171.24
- Live session bars — 10 C3 matched controls (beside): n 45,553.00, sessions 51.00, lr8_le_015R_pct 99.46, quote_le_015R_pct 38.34, median_lr8_R 0.03, median_quote_R 0.18, median_price 99.66, median_atr_pct 0.03, median_hs_bp 5.43, spread_gate_pass_pct 81.77, etb_pct 99.32, median_adv20_musd 228.00
- Live session bars — 10 C3 matched-control hits (beside): n 2,422.00, sessions 51.00, lr8_le_015R_pct 99.50, quote_le_015R_pct 29.85, median_lr8_R 0.04, median_quote_R 0.20, median_price 106.53, median_atr_pct 0.03, median_hs_bp 6.52, spread_gate_pass_pct 75.47, etb_pct 99.30, median_adv20_musd 202.07
- DEV-score — 8 C1 list width a session (levels): n 31,083.00, events 1,120.00, sessions 171.00, events_per_session 6.55, names_per_session 116.24, hits_per_session 9.34, rows_per_session 181.77, rows_per_hit 19.46
- DEV-score — 10 C3 tagged names: n 31,083.00, sessions 171.00, lr8_le_015R_pct 98.88, quote_le_015R_pct 35.79, median_lr8_R 0.03, median_quote_R 0.18, median_price 82.14, median_atr_pct 0.03, median_hs_bp 7.16, spread_gate_pass_pct 86.35, etb_pct 99.29, median_adv20_musd 227.62
- DEV-score — 10 C3 tagged hits: n 1,597.00, sessions 165.00, lr8_le_015R_pct 98.56, quote_le_015R_pct 29.37, median_lr8_R 0.03, median_quote_R 0.19, median_price 87.65, median_atr_pct 0.03, median_hs_bp 7.16, spread_gate_pass_pct 82.65, etb_pct 99.37, median_adv20_musd 224.05
- DEV-score — 10 C3 matched controls (beside): n 139,919.00, sessions 171.00, lr8_le_015R_pct 99.12, quote_le_015R_pct 31.80, median_lr8_R 0.03, median_quote_R 0.20, median_price 94.69, median_atr_pct 0.03, median_hs_bp 7.16, spread_gate_pass_pct 76.53, etb_pct 99.36, median_adv20_musd 240.13
- DEV-score — 10 C3 matched-control hits (beside): n 7,897.00, sessions 170.00, lr8_le_015R_pct 99.00, quote_le_015R_pct 25.93, median_lr8_R 0.04, median_quote_R 0.22, median_price 96.64, median_atr_pct 0.03, median_hs_bp 7.16, spread_gate_pass_pct 71.00, etb_pct 99.28, median_adv20_musd 229.30
