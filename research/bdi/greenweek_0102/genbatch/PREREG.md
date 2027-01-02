# GW6 genbatch — PREREG (written 2027-01-02 before any per-setup / per-feature scoring)

Educational only — not financial advice.

Question: why did the GEN 12-05 batch make money in Live since ARENA while the October batches and the 12-20+ seat
fills lost? Is it explained by something known at pick time (repeatable by the generator) or by a few lucky days?

Already known before this file (REVIEW.md, reproduced exactly from the journals): Live A–H since 2026-12-02, LR8 cost
basis: 12-05 batch +114.1R / 765 lots (19 setups); October batches (GEN-2610*) −62.8R / 2,342 (57 setups);
12-20+ fills −30.3R / 179 (18 setups). Nothing else was scored before this file.

## Data
- Outcome: Live, accounts A–H (Gen account excluded, as in REVIEW.md; Gen account shown separately as a check),
  sessions 2026-12-02..2026-12-31, run_id 1, closed trades, R = `with_cost_r` (LR8). Journals from the mcf-data*
  branches as of 2027-01-01 21:2x UTC.
- Pick-time record: the generator run reports (research/generator/runs/*.json, genx_1205/batch0*/run.json,
  genfill_1221/*.json, genextra_1229/*.json on claude/intraday-trading-system-witis4): side, window, geometry,
  gate (SPY/QQQ/breadth), n conditions, min ADV, 2-year screen train/valid/all exp R, t, days, trades/day,
  score, excess, exp_up/exp_down (tape split), max overlap. Deflated-screen scores (DSR, PBO, DEFL, Z) from
  research/accel_1222/r2/deflatedscreen/scores.csv where present (computed later, from pick-time data only).
- Generator code: same screen / ranking / pick rules for every batch (no change to screen.py ranking between
  10-19 and 12-29 except ACCEL-K12 speed-up with identical picks). The pick-rule differences are the long quota
  (none 10-19..10-26; ≥5 of 10 from 10-27; ≥2 of 5 on 12-05; 5 of 5 long in the 12-20+ fills).
- Pick-time best-day share of the 2-year screen is NOT in the run reports; recomputing it needs the full screen
  (8-9 GB RAM, bar packs) — out of scope tonight; stated as a gap.

## Q1 Luck test (batch and per setup)
For each batch group: total R, lots, avg R, avg R w/o best day, w/o top 2 days, best-day share, day-clustered t
(mcf/analytics/robust.py), and R without the single best setup. Per 12-05 setup: the same five numbers.
Verdict rule: 12-05 is "1–2 lucky days" if avg R w/o top 2 days ≤ 0 OR day t < 1.5; "broad" if w/o top 2 > 0
AND day t ≥ 2 AND ≥ 50% of its setups with ≥ 5 active days are positive w/o best day.

## Q2 Same-day / same-side control (tape vs pick)
Per session and side, R per lot of 12-05 picks vs October picks traded the same session on the same side. Paired
mean difference (12-05 minus Oct) per side, day-clustered t. If the 12-05 edge disappears within side×day, the
result is the tape + side mix, not the pick.

## Q3 Pick-time features vs Live outcome (all GEN picks with ≥ 10 Live A–H lots since 12-02)
Outcome per setup = shrunk avg R  n/(n+150)·avg + 150/(n+150)·(−0.10) (C3-BAR2 shrink). Features (K = 14):
side(short=1), window in {LAM, LUNCH} (=1), geometry hold/holdtr (=1 vs target geometries), n_conds, gate is
tape-down (SPYlt/QQQlt/BRlt = 1), log min_adv, screen train exp R, valid exp R, all-t, trades/day, score,
valid−train decay (valid exp − train exp), exp_down − exp_up (tape dependence toward down tapes), max overlap.
Spearman rho per feature over all picks; pass bar for a "known-at-pick-time" explanation: |rho| ≥ 0.30 with
Bonferroni p < 0.05/14 over all picks AND the same sign with |rho| ≥ 0.15 inside the October group alone (so it
is not just "which batch"). DSR/PBO/DEFL reported as extra descriptive columns (not counted in the K=14 test).
Configs: 14 features + 1 paired test + 3 batch luck rows = 18 scored configurations.

## What would count
- PASS (repeatable): Q1 "broad" AND (Q2 edge survives within side×day OR a Q3 feature passes).
- PROMISING: a Q3 feature passes but Q1 says 1–2 days (or vice versa).
- FAIL: Q1 "lucky days" and no Q3 feature passes → no generator change proposed from this study.
Any proposal touching pick basis = owner decision; GEN without mechanism is guarded (rule 26).
WK-06 (tradability-masked pick list) is referenced, not redone.
