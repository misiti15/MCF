# COMP1219 — one combined score from all testing: does it judge setups faster?

*Educational only — not financial advice. Research only: no setup, exit, config, rule or account was changed; no orders.
Pre-registered in `PREREG.md` (commit b0946ec00c, pushed before any scoring). R = LR8 R after costs. Source names per
docs/GLOSSARY.md. Locked block 2024-11-01..2025-02-28 never read.*

## The short answer

1. **Yes, a combined score ranked the most-vetted setups better than live-only — but the gain is modest and the
   uncertainty is wide.** On the 61 setups with at least 25 live days, the best formula's ranking of their LATER live
   results (days 16 onward) had a rank correlation of **+0.36 at 5 live days, +0.30 at 10, +0.22 at 15**. Today's
   live-only score (C3-BAR2 shrunk) got **+0.04, −0.08, −0.20** on the same days. The difference beats noise at 5, 10
   and 15 days (bootstrap ranges below all above 0). It was the best of 32 formulas, so some of that edge is luck of the
   pick, but it also came out #1 on the three check panels (≥ 20 days, ≥ 30 days, and with mined/tuned setups removed).
2. **The winning formula, in plain words:** "For a short with a 2-year backtest, expect live ≈ −0.10 + 0.52 × backtest
   (never above +0.05R). For everything else, expect the average of the setups on the same side (long or short) so far.
   Then nudge that by the setup's own live average — but only a little: 2% weight at 5 days, 4% at 10, 6% at 15, 11% at
   30." (Empirical Bayes with a short-only backtest prior and a small true spread, τ = 0.04R.)
3. **Why live-only does so badly:** a setup's first 5-15 live days told us *nothing* about its next 10-30 days in this
   window. Live-only's rank correlation was +0.10 after 1 day and drifted to about −0.20 by 15 days (good starters
   faded, bad starters recovered). That matches FAC1218 (split-half reliability ≈ 0, next-window ρ −0.02).
4. **Live days saved:** live-only never reached the winner's level at ANY age from 1 to 15 days, so on this data
   the winner at 5 days beats live-only at 15 days — **at least 10 live days saved, not measurable beyond that.**
   "Live-only at 30 days" cannot be scored on a held-out outcome yet (only 6 setups have ≥ 40 live days); an honest
   answer to "how many days to match 30 days of live" needs about 6 more weeks of data.
5. **What it does NOT do:** it does not find winners. 82% of these 61 setups lost money later; every formula's sign
   call ("will it be positive?") was right ~80% of the time, which is just the base rate of "say negative". The
   keep-vs-graveyard call reached balanced accuracy 0.56-0.58 (0.50 = coin flip). This is a better *ordering* tool,
   not a verdict tool.
6. **Replay match (separate section below):** the four biggest fixable causes are shortability (539 trades), the
   live "open-mark" −2R latch that replay does not copy (453), one day with no recorded quotes (421, all on 11-17) and
   two days with data gaps (285 of 315 "no signal" trades on 12-16 and 12-03). Fixing the latch alone would take
   Testing H's extra trades from 31.8% to 14.6%.

## Setup panel and method (as pre-registered)

- **Most-vetted panel (P25):** every setup with ≥ 25 active live days, 2026-10-06..12-18: **61 setups** (34 shorts,
  27 longs; 51 have a 2-year backtest, 21 a parent record, 3 a 2-year screen). Good and bad both: 11 (18%) were positive
  over their later days, 50 negative. Checks: P20 (≥ 20 days, 84 setups), P30 (≥ 30 days, 26), P25 without mined/tuned
  (58: GEN / -WB / ULT / RQ removed).
- **Time split:** inputs = the setup's first k active live days (k = 0, 5, 10, 15) + pre-live sources; outcome = the
  same setup's active days 16..end (median 14 days, 156 trades). Same outcome for every formula and age.
  Time-honest priors: side / family averages use only OTHER setups' trades dated up to the k-th day.
- **Formulas tried: 32 per age** (3 live-only baselines, 3 fixed-weight blends, 20 empirical-Bayes versions = 5 priors ×
  τ 0.04 / 0.07 / 0.11 / estimated, 6 ridge regressions with leave-one-setup-out and leave-family-out CV). 4 ages × 4
  panels = **512 scored cells**; plus S1 (2) and the replay diagnosis. All in `scores.csv`.
- Estimated τ (method of moments on setups outside the panel): 0.13 pooled (0.18 in 11-17..12-18; too few setups
  in the October epoch to estimate). The estimated-τ versions did worse than τ = 0.04 — consistent with CHALLENGE C2
  (true persistent spread is small; the measured spread is mostly regime/epoch noise).
- Rule changes inside the window that affect live R (rule-change context): LR8 cost basis 11-12 (all R here re-costed on
  one basis), shadow mode from 11-17, GY foot race benching from 11-19, ARENA U2 rulebook 12-02 (−2R per-setup latch in
  every account truncates some later days). The outcome days sit mostly after 11-17, so the early record (October-November)
  and the outcome (late November-December) straddle the ARENA change — one reason early live may not carry forward.

## Accuracy by age: live-only vs the top 3 composites (P25, 61 setups)

ρ = rank correlation with later live avg R [95% bootstrap by setup]; Δρ = vs today's live-only (C3-BAR2) on the same
resamples; ρ w/o = vs later live avg R without its best day; MAE in R; GY bal = balanced accuracy of "graveyard if score
< −0.10" vs truth "later avg ≤ 0 and w/o best day ≤ 0"; band = share of setups whose later avg fell inside the formula's
80% band (target 80%).

| formula | live days | ρ [CI] | Δρ vs live-only [CI] | ρ w/o best day | MAE | sign right | GY bal | 80% band |
|---|---|---|---|---|---|---|---|---|
| Live raw avg (B0) | 5 | −0.05 [−0.33, +0.22] | −0.09 [−0.23, +0.05] | −0.02 | 0.242 | 62% | 0.49 | – |
| | 10 | −0.12 [−0.39, +0.16] | −0.03 [−0.13, +0.07] | −0.00 | 0.228 | 66% | 0.53 | – |
| | 15 | −0.21 [−0.46, +0.06] | −0.01 [−0.09, +0.07] | −0.12 | 0.228 | 66% | 0.49 | – |
| **Live-only C3-BAR2 shrunk (today)** | 5 | +0.04 [−0.23, +0.30] | 0 | +0.06 | 0.145 | 82% | 0.49 | – |
| | 10 | −0.08 [−0.34, +0.18] | 0 | +0.02 | 0.159 | 75% | 0.53 | – |
| | 15 | −0.20 [−0.46, +0.06] | 0 | −0.12 | 0.162 | 75% | 0.49 | – |
| **#1 EB short-backtest prior, τ 0.04** | 0 | +0.00 [−0.28, +0.28] | – | +0.05 | 0.138 | 82% | 0.46 | 79% |
| | 5 | **+0.36 [+0.15, +0.53]** | **+0.32 [+0.05, +0.57]** | +0.37 | 0.132 | 82% | 0.56 | 77% |
| | 10 | **+0.30 [+0.03, +0.54]** | **+0.37 [+0.10, +0.64]** | +0.35 | 0.134 | 82% | 0.58 | 77% |
| | 15 | +0.22 [−0.06, +0.48] | **+0.41 [+0.19, +0.65]** | +0.28 | 0.134 | 82% | 0.57 | 77% |
| #2 same, τ 0.07 | 0 | +0.00 [−0.28, +0.28] | – | +0.05 | 0.138 | 82% | 0.46 | 80% |
| | 5 | +0.32 [+0.09, +0.53] | +0.28 [+0.06, +0.49] | +0.34 | 0.133 | 82% | 0.51 | 82% |
| | 10 | +0.18 [−0.09, +0.44] | +0.26 [+0.06, +0.47] | +0.27 | 0.138 | 82% | 0.49 | 79% |
| | 15 | +0.07 [−0.21, +0.33] | +0.26 [+0.10, +0.44] | +0.17 | 0.139 | 82% | 0.48 | 79% |
| #3 EB backtest prior (both sides), τ 0.04 | 0 | +0.22 [−0.05, +0.49] | – | +0.14 | 0.133 | 80% | 0.54 | 79% |
| | 5 | +0.23 [−0.04, +0.47] | +0.19 [−0.15, +0.53] | +0.20 | 0.136 | 80% | 0.52 | 75% |
| | 10 | +0.14 [−0.12, +0.39] | +0.22 [−0.09, +0.52] | +0.15 | 0.139 | 80% | 0.54 | 75% |
| | 15 | +0.10 [−0.17, +0.37] | +0.29 [+0.01, +0.57] | +0.13 | 0.139 | 80% | 0.53 | 77% |

Base rates (P25): later avg > 0 in 18%; "bad" (later avg ≤ 0 and w/o best day ≤ 0) in 82%. At 0 live days live-only
has no ranking (constant −0.10).

**Robustness (mean ρ over 5/10/15 days; rank of the winner among 32):** P25 +0.29 (#1); P20 +0.20 (#1, but its Δ vs
live-only CIs include 0 at every age: +0.03 / +0.15 / +0.21); P30 +0.24 (#1, n 26, CIs include 0); P25 without
mined/tuned +0.25 (#1, Δ CIs exclude 0 at 5/10/15). Ridge regressions (the "fit the equation to the vetted setups"
option) did **not** help: best mean ρ +0.07, several negative — 61 setups are too few to fit 13 weights.

**Where the edge comes from (post-hoc look, not pre-registered):** (a) shorts did better than longs later (−0.11 vs
−0.16R; side alone ρ +0.25); (b) inside shorts, the 2-year backtest ranked later live at ρ +0.41 (31 shorts) while
inside longs it was −0.12 (20 longs) — the FAC1218 finding again, now on a held-out later period; (c) the setup's own
live record added nothing (inside shorts, raw early live vs later: −0.11 to −0.17). The winner's k = 0 version scored
0.00 only because the time-honest side average did not exist yet for the 10-06..10-13 starters (no earlier trades), so
longs and shorts got the same −0.10 start; a static side split would have worked from day 0.

**Leakage and survivorship caveats.** Most panel setups are -FD full-day rebuilds designed with the same 2-year backtest
(flagged; there is no clean pre-design period to re-test them). The panel is survivors: the foot race seats leaders and
FOOTRACE/RETIRE removed others before 25 days, so this says nothing yet about rare/low-rep setups. One live quarter, one
regime shift (ARENA 12-02). Best of 32 formulas: expect the true edge to be smaller than shown.

## S1 — can Session replay stand in for live days? (pre-registered)

39 setups with ≥ 5 days in both halves. Early record 11-17..12-03 → later live 12-04..12-18.
Session replay early (−0.02R corrected): ρ +0.09 [−0.23, +0.40]; live early: ρ +0.10 [−0.22, +0.42]; replay vs live on
the same early days ρ +0.87. Replay is as good (and as useless) as the live record it mirrors for predicting the next
two weeks. Shadow showed the same in FAC1218 (ρ −0.03 vs −0.02). These mirrors can add same-day *activity* data, not
independent forecasting skill.

## How to raise replay match further (D1, read-only)

Weekly Session replay run 12-18 vs live journals, 11-17..12-17 (12-18 left out: the local journal copy was synced at
13:01 ET). Reproduces the weekly scorecard: pooled match **94.6%**, extra **10.6%**; Testing H (primary) **88.5%**,
extra **31.8%**. Every unmatched trade is classed by what the OTHER side did with the same signal (same setup /
symbol / side / decision minute). `replay_fixes.csv`, `replay_unmatched.csv`, chart `replay_mismatch_causes.png`.

"Practice matching at a higher percentage" means: when the replay is run on a day that already happened, it should take
the same trades live took (match), and not take trades live did not (extra). The weekly tier needs ≥ 98% match, ≤ 2%
extra and no rosiness before replay days could earn any weight.

| rank | cause | missing (live took, replay didn't) | extra (replay took, live skipped) | trades | pooled match → if fixed | pooled extra → if fixed | fix |
|---|---|---|---|---|---|---|---|
| 1 | Shortability (ETB) | 155 | 384 | 539 | 94.6 → 95.6% | 10.6 → 8.0% | Log the live borrow (ETB/shortable) answer per symbol per session and have replay read it instead of its own list |
| 2 | Per-setup −2R latch | 77 | 376 | 453 | → 95.1% | → 8.0% | 340 of the extras are live's "setup daily loss limit **(open)**" (latch on open marks): replay must mark open lots at live's poll times and latch the same way. Testing H: 155 of its 286 extras → extra 31.8% → 14.6% |
| 3 | Spread / quote at decision | 102 | 319 | 421 | → 95.2% | → 8.4% | 420 are on 11-17, the day before live quotes were recorded: drop 11-17 from scoring (or mark it uncalibrated) |
| 4 | No signal that day | 147 | 168 | 315 | → 95.5% | → 9.4% | 285 are on 12-16 and 12-03: rebuild those session packs in full (like 12-02 / 12-15 were) |
| 5 | Signal > 5 min apart | 52 | 159 | 211 | → 94.9% | → 9.5% | refire / cooldown state carried over from earlier in the day and the poll schedule; Testing H 68 of these |
| 6 | Order sent, no fill | 95 | 0 | 95 | → 95.2% | – | all on 11-27 (half-day close): replay fill/cancel at the early close |
| 7 | Burst brake | 27 | 56 | 83 | | → 10.2% | brake count depends on matched entries — mostly follows from 1-2 |
| 8 | Decision minute 1-5 min apart | 43 | 38 | 81 | | | bar timing; small |
| 9 | Max positions / slots | 58 | 11 | 69 | | | follows from upstream mismatches |
| 10 | Account halt | 31 | 13 | 44 | | | open-mark halt, same fix as 2 |
| – | Small: opposite side 22, liquidity cap 18, broker rejects 17, other 11 | | | 68 | | | |

Fixes 1-4 together touch about 1,730 of 2,379 unmatched trades. If each fixed trade became a match, pooled match would
be roughly 97-98% and extra roughly 2-3% — close to the 98% / 2% tier, but that is an upper bound (fixes interact).
Rosiness: the latch extras were net **+31R** (replay kept trading after live stopped), which is one direct source of the
+0.021R optimism; shortability extras were −37R, quote extras −45R.

## What adopting this would change (owner decision; nothing changed here)

| recommendation | rule it would touch |
|---|---|
| Show the winning composite as a **ranking / seat-order** column on the factory page or Decision Desk (not the leaderboard) | REPS2-LANE "no new leaderboard column"; GY foot race ordering (shrunk live score) |
| Use it in place of, or beside, the C3-BAR2 shrunk estimate for ordering candidates | C3-BAR2 (shrunk estimate n/(n+150)·avg + 150/(n+150)·(−0.10) is the required column) |
| Let the short backtest move a setup up the queue before live days accrue | SRCV1 (non-live sources weight 0 toward minimums) — ordering only would keep SRCV1 intact for minimums |
| Never use it for kills or passes before 15 days / 30 trades | rule 26 guardrails ("early-kill verdicts < 15 active days / 30 trades", "replay/2-year 'meets parent' as a pass") — unchanged |
| Replay fixes 1-4 (logging ETB, open-mark latch, drop 11-17, rebuild 12-03 / 12-16 packs) | none (housekeeping to the replay engine / scoring); effective-session weights stay 0 until the tier is met |

Re-check: rerun `score.py` monthly with the newer outcome days; the claim stands only if the winner keeps beating
live-only on setups whose later days were not in this study.

## Files
`PREREG.md`, `score.py` (formulas + scoring), `replay_diag.py`, `s1_and_fixes.py`, `charts.py`; outputs `scores.csv`,
`live_curve.csv`, `predictions_P25.csv`, `panel_P25_rows.csv`, `summary.json`, `s1_replay_substitute.csv`,
`replay_fixes.csv`, `replay_causes*.csv`, `replay_totals.csv`, `replay_unmatched.csv`; charts
`accuracy_vs_live_days.png`, `replay_mismatch_causes.png`. Inputs: `research/factory_1218` study files,
`research/replay2y/per_setup.csv`, weekly replay run 12-18 (scratch), live journals (read-only).

Educational only — not financial advice.
