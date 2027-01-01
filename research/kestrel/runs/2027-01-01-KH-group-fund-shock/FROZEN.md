Educational only — not financial advice

# KH-15 FROZEN — what is scored on the HOLDOUT, fixed before any holdout file is opened

Run 2027-01-01-09 KH, lane H, area KH-15 (a group fund's shock as a "this group is in play" tag). Research only.
Bar study: 2-year history bars (HOLDOUT sessions 2026-06-01..2026-10-05, 88 sessions) and Live session bars
(2026-10-06..2026-12-23, 53 sessions). Hit rates, no direction; lane C's one trade form in R after LR8 (engine
"KH-04 bar-return event study with costs"). Not Live trades, not a 2-year backtest, not a Session replay.
This file, `code/holdout.py`, `code/freeze_holdout.py`, `frozen/m0_alldev.json`, `frozen/freeze_sha256.json` and
`holdout/devcheck/` are committed and pushed BEFORE the holdout run.

## 1. Status at the freeze (failures first)

1. **PASS and PROMISING are already out of reach.** H3 needs DEV-score (P0 − PB1) >= +0.5 point with day t >= 2.0.
   Measured on DEV-score: **−0.72 point, day t −2.24** (P0 −0.75, 30,202 units, 171 sessions; PB1 −0.03). The
   holdout can only return FAIL (with its wording) or INFRA for a cell.
2. **PB2 / H4 is an INFRA cell** in both blocks (builder count: 8,496 holdout units against a floor of 14,131).
   It is printed for information; H4 gets no verdict; no other exclusion reading replaces it.
3. **A1 (row 2) is −0.01 point on DEV-score** (day t −0.03): the "positive against random minutes" prior did not
   hold there. Nothing is changed because of it.
4. Lane C has no candidate: rows 8-11 are measurements.
5. Nothing in PREREG.md was changed (sha256 `c18fccf5aa87`, equal to PREREG.sha256). The primary cell P0 is
   exactly the registered one. No analyst changed it.

Configurations scored on DEV-score so far (counted): lane A 30, lane B 37, lane C 9 = **76** (19 registered
cells scored: rows 1-5, 6-7, 8-11, 12-16, 18-20; row 17 CHINA dropped, not scored; the rest post-hoc or
description lines). Finalists: 0.

## 2. Rulings made at the freeze (before the read)

- **Groups = 7**: SEMI, BIO, GOLD, ENER, BANK, HOME, SOFT. **CHINA dropped** by the group floor (median 5 tagged
  members, 0 holdout events), not replaced.
- **HOME is kept.** The PREREG floor reads "presence floor met on < 80% of scored sessions"; over all 316 scored
  sessions it is met on 86.4% (DEV-score 94.9%, HOLDOUT 75.9%). The text does not say "in either block", all
  three analysts worked with 7 groups, and the ruling is made without any holdout outcome. The registered
  "P0 without HOME" leave-one-out row (lane B) and the "A1 pooled without HOME" line (lane A) are printed beside
  as labelled sensitivities and are never the verdict number. Lane C runs on the 7 groups only.
- **Best day.** "w/o best day" and "w/o top 2 days" remove the 1 / 2 sessions with the HIGHEST value (the H2
  reading); best-day share = highest session value / sum of session values, "n/a" when the sum is <= 0. Because
  the DEV-score P0 is negative, every row also prints `wo_helper1` / `wo_helper2` = the mean without the 1 / 2
  sessions that help the SIGN of the mean most (analyst B's convention). For R per trade (C4) the house form is
  used: avg per trade without the best session(s) by total R.
- **One-sided bars are not flipped.** A negative P0 is reported as measured; no "fade the tag" claim is made.
  In the FAIL wordings the t is read with its sign.
- **The `btc` tag_kind includes joint IBIT shocks**: row 20 uses `tag_kind == "btc"` and not `joint`.
- **C4 side reading**: the registered strict one (`tf_side_src == "c_t30"`, shocks 09:50-09:59 dropped). The
  builder's side-from-the-open reading is not scored on the holdout.
- **M0 for the holdout** = `frozen/m0_alldev.json`: the same plain logistic regression refitted on all 280 DEV
  sessions (2,963,609 grid rows, 139,104 positives, 62 iterations; largest coefficient change against the
  DEV-fit model 0.137). sha256 `27dcf456babd`. It never sees a fund, a group, a shock or a holdout row.

## 3. The cells (all from `code/holdout.py --block holdout`, sha256 `80b9617082f7`)

Files read: `locked/units15_holdout`, `pool15_holdout`, `shocks15_holdout`, `ctrlmin15_holdout`,
`daycat15_holdout` (.parquet). Units = rows with `is_event` (>= 8 tagged members). Matched controls =
`stage2_kh15.match_units(units, pool, ok_col="pool_ok", score="m0")`: same session, minute and bin (z1 bin x
rng_30 tercile x rvol_sofar tercile), pool row not in the unit's tagged group, 5 nearest by |M0 difference|,
ties A-Z, fewer than 5 -> all, none -> unit dropped and counted. `pool_ok_strict` is not used.

Every row prints: n (units / events / trades), sessions, mean of the per-session values, w/o best day, w/o top 2
days, best-day share and the best day, day-clustered t (`mcf.analytics.robust.day_t`, ONE value a session),
carry t (Newey-West, 5 session lags), levels beside; and the same row on the **two tiers** (88 sessions of
2-year history bars, 53 of Live session bars). DEV-score numbers are shown beside, never pooled.

**Lane B (own-state lift), per-session value = mean over the session's units of [y − mean y of its controls],
in points.**

| row | cell | definition | role |
|---|---|---|---|
| 1 | **P0 = B1** | `tag_kind == "fund_only"`, group in the 7 | **PRIMARY** |
| 3 | B2 quiet members | P0 units with `z1` < 1.0 and `rng_30_pr` < 0.5 | verdict cell (wording) |
| 4 | PB1 matcher placebo | P0 units with >= 2 controls: y of control rank 1 − mean y of controls rank 2-5 | placebo; size read on the per-session paired P0 − PB1 |
| 5 | PB2 rotated map | `tag_kind == "rot"`, not `rot_excl`, group and src_group in the 7 | INFRA cell, information only |
| 6 | J1 joint minutes | `tag_kind == "joint"`, group in the 7 | descriptive |
| 7 | D1 dose | P0 units with \|fund_z\| >= 4.0 | descriptive |
| 12-16, 18, 19 | G by group | P0 inside each of the 7 groups (17 CHINA: dropped) | descriptive; H7 |
| — | H7 arithmetic | pooled P0 with each group left out (7 lines) | arithmetic on rows 12-19 |
| 20 | BT bitcoin apart | `tag_kind == "btc"`, not joint | descriptive (both blocks already read by KH-03) |
| X11 | post-hoc, labelled | pool rows with group in the 7 at the (session, t) of P0 events, own group not an event group at that minute, no shock of its fund in the block's shocks file within 30 minutes either side; same matcher; plus "P0 minus X11" paired by session | description only, no verdict weight |
| X15 / X16 | post-hoc, labelled | tagged members' / matched controls' hit rate minus the minute's base rate (`n_y1 / n_ranked`) | description only |

**Lane A (row 2, A1, verdict cell).** Events = `shocks15` rows with `tag_kind == "fund_only"`, `is_event`, group
in the 7. Control rows = the event's `ctrlmin15` rows with `n_members > 0`; events with none are dropped and
counted. Event value = 100 x [n_hits_t / n_tagged − mean over its control rows of (n_hits / n_members)]. Session
value = plain mean of its event values; sessions without a scored event have no value. Levels beside: hit rate
at t, at control minutes, the minute base rate, both ratios, events / tagged names / hits a session.
Fixed description lines: clock thirds by event bar start 20-111 / 112-203 / 204-294; the 7 groups; pooled with
each group left out; A1 levels on joint minutes and on bitcoin (not joint). Two fixed labelled post-hoc
sensitivity lines, never the verdict: control minutes before-only and after-only. No other line.

**Lane C (rows 8-11, measurements).** Units = P0 units (with or without a control); matched pairs as above.
- C1 (row 8): per session, share of the 50 day-list rows that are (i) members of the 7 groups; "any tag that
  session"; (ii) tagged with m_dec − 90 <= t <= m_dec; (iii) tagged with m_dec < t < m_ext; expected (ii) from
  the lane-A control minutes in tag instances ((actual − expected) / 50 a session); (iv) per event tagged hits /
  n_y1 averaged a session, and (iv) minus the tagged share of ranked names; list width a session.
- C2 (row 9): hit sides (up and down apart) of units and of their matched controls: minutes from t + 1 to the
  extreme, share of the move made at the open of t + 2 and t + 6, move in ATR; tagged minus control, one value a
  session.
- C3 (row 10): LR8 round trip <= 0.15R, at-the-quote <= 0.15R, medians (price, ATR %, half-spread, ADV20),
  spread-gate proxy (2 x hs_x <= 30 bp and <= 25% of the stop), `etb` share; tagged names, tagged hits, controls
  beside. "Proxy only": no quotes pulled.
- C4 (row 11): `tf_valid` and `tf_side_src == "c_t30"`; long and short apart; shorts need `etb` (all shorts
  beside); controls = matched controls with a valid trade on the same side; R after LR8 primary, LR8-strict and
  at-the-quote beside; per-trade levels in the house form, tagged minus control one value a session; and the
  pooled long + borrowable short level on four cost lines (gross, LR8, LR8-strict, quote).
- Not scored on the holdout: by-group lines of C1 / C3 / C4, expected (iii), the side-from-the-open reading.

## 4. Bars and verdict logic (fixed before the read)

- **Verdict bar** = Student t, one-sided 5% Bonferroni over the 3 verdict cells P0, A1, B2 (1.67% each), at
  (sessions − 1) degrees of freedom of the row (2.15 at 139 sessions); day t AND carry t must clear it.
- Lead bar = one-sided 5% uncorrected (1.66). Descriptive surprise bar = two-sided 5% Bonferroni over the 20
  registered configurations (|t| >= 3.1; 3.07 at DEV's session count) — a lead for a new pre-registration only.
  The post-hoc rows (X11, X15, X16, the two A1 sensitivity lines) carry no bar and no verdict weight.
- Conditions as in PREREG section 8: H1 (holdout P0 − PB1 >= +1.0, ratio >= 1.20, both t >= bar), H2 (P0 > 0
  w/o best day and w/o top 2, best-day share < 50%), H3 (DEV: FAILED), H4 (INFRA), H5 (A1 > 0, both t >= bar),
  H6 (B2 > 0 on both blocks; DEV-score B2 = +0.56, day t 0.84, 105% one day), H7 (P0 > 0 in >= 5 of 7 groups
  and pooled P0 > 0 without its best group).
- **Run verdict = the P0 verdict = FAIL**, with the wording set by the holdout numbers, in this order:
  1. H5 holds on the holdout and P0 fails: "FAIL — real against random minutes, but it is the member's own move".
  2. Holdout P0 > 0 with day t and carry t >= the bar but P0 − PB1 under +1.0: "FAIL — real but too small".
  3. |P0| < 1.0 with t under 1.66: "FAIL — no lift over the own state (effects above the printed MDE are ruled
     out)". If P0 is negative with |t| above the bar on both blocks this is added in plain words ("tagged
     members hit LESS often than matched stocks"), as a measurement, not a claim.
  4. Otherwise plain "FAIL".
- Lane words: lane A = H5 (holds / FAIL); lane B = the P0 verdict; lane C = "measured, no verdict".
- Power (measured on DEV-score): sd of the per-session P0 3.55 points -> MDE 0.89 point on 141 sessions; A1 sd
  3.34 -> MDE about 0.84.

## 5. Procedure

1. `code/holdout.py --block dev` (already run: `holdout/devcheck/`) reproduces the analysts' DEV-score numbers
   from the same code path that scores the holdout: P0 −0.749 (day t −2.757, 30,202 units, 171 sessions), PB1
   −0.027, P0 − PB1 −0.722 (t −2.242), B2 +0.559, PB2 −0.515, J1 −0.631, D1 +0.479, BT +0.499, X11 −0.672
   (t −4.912), A1 −0.0073 (1,088 events; 32 dropped), C1 (i) 15.92%, (ii) 3.75%, (iii) 5.61%, (ii) minus
   expected +1.95, C4 long −0.1205R / short −0.0366R after LR8 (10,136 / 11,398 trades). M0 recomputed from
   `frozen/m0_devfit.json` equals the stored column (max difference 1.4e-16). No locked file is opened by
   `--block dev`.
2. Commit + push this file and the code. THEN `code/holdout.py --block holdout` once. The script refuses to run
   if its sha256 differs from `frozen/freeze_sha256.json`, and refuses a second run unless a bug fix is declared
   (`--bugfix "<reason>"`, written to `holdout/RUN_ONCE.json` and to HOLDOUT.md). A crash before any cell is
   printed may be fixed and disclosed; after the first cell is printed the run is final.
3. HOLDOUT.md + `holdout/*.csv`, commit + push.

Requests at the freeze: Alpaca 0, MarcoFlow 0, downloads 0. Locked block 2024-11-01..2025-02-28 not read; no
session after 2026-12-23 opened; no holdout file opened.
