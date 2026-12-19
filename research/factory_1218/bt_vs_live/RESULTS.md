# FAC1218 — 2-year backtest / 2-year screen vs Live: can a backtest tell us how a brand-new setup will do live?

*Educational only — not financial advice. Research only: no setup, exit, config or account change. Source names per docs/GLOSSARY.md.*

Run 2026-12-18/19 (after the close). Live = closed live lots (journal run 1) of all 10 accounts, 2026-10-06..12-18, 46,192 lots,
LR8 R after costs (`mcf.costs.cost_r_lr8`), identical signals once (c20.read_journals logic). Graveyard trades are included in a
setup's pooled record (as SRC-VALUE 11-17). Universe: the 202 setups with >= 30 live trades.

## Answer first

1. **The 2-year backtest has a little real ranking skill — but only for SHORTS.** Rerun tonight on 125 of the 202 setups
   (all fixed-target lab setups), backtest avg R vs live avg R: Spearman **+0.23 [95% CI +0.03, +0.41]**. Split by side:
   **shorts +0.47 [+0.24, +0.66] (72 setups)**, **longs −0.04 [−0.31, +0.24] (53)**. A long's backtest tells us nothing about its live result.
2. **Fixed haircut: live ≈ backtest − 0.14R** (mean over setups −0.138 [−0.17, −0.10]); longs −0.19, shorts −0.10; opening
   entries (09:50-10:30) −0.23; high-frequency setups −0.18. Same size as the 11-17 SRC-VALUE (+0.06..+0.16 optimism).
3. **The 2-year screen (Generator) has no skill at all**: 83 GEN setups, Spearman −0.10 [−0.32, +0.13], haircut −0.18R, "screen
   positive → live positive" 28% vs a 30% base rate. Screen and backtest agree with each other (ρ 0.89 on 34 shared GEN setups)
   and BOTH fail on GEN (ρ −0.09 / −0.12) — the problem is the selection (best ~10 of ~2,000-3,000 tries a night = winner's
   curse), not the engine.
4. **Best single backtest features** (Spearman with live avg R): avg R **at 2× costs +0.29** [+0.10, +0.46], avg R **w/o best day
   +0.28** [+0.09, +0.45], recent-year half (2025-10..2026-10) +0.26, VALID +0.22, TRAIN +0.23, day-t +0.21. **Cost per trade in R
   is the strongest single warning: −0.33** [−0.50, −0.14] (setups whose costs eat a big share of R do worse live). Not
   predictive: last-3-month backtest (+0.04), best-day share (+0.04), green-day %, win rate, sample size (−0.16).
   GEN screen features (t, TRAIN/VALID agreement, vs-random excess, regime split): every one within ±0.16, CIs span 0.
5. **Calibrated mapping (backtest → expected live avg R, after costs)** — best model in leave-one-out tests is
   "side + side × backtest" (M4: 28% lower prediction error than a constant; M5 with 2×-cost backtest 25%):

   | backtest avg R | expected live avg R — SHORT [95% CI] | expected live avg R — LONG [95% CI] |
   |---|---|---|
   | −0.10 | −0.16 [−0.19, −0.11] | −0.15 [−0.17, −0.13] |
   | −0.05 | −0.10 [−0.13, −0.07] | −0.15 [−0.17, −0.13] |
   | 0.00 | −0.04 [−0.07, −0.01] | −0.15 [−0.18, −0.12] |
   | +0.05 | +0.02 [−0.03, +0.06] | −0.15 [−0.19, −0.10] |
   | +0.10 | +0.07 [+0.01, +0.14] | −0.15 [−0.21, −0.08] |
   | +0.15 | +0.13 [+0.05, +0.21] | −0.15 [−0.22, −0.06] |

   (CI = uncertainty of the expected value, bootstrap of setups; a single setup's 30-trade live record will scatter far wider:
   median live SE ±0.13R.) Pooled one-line version: **live ≈ −0.096 + 0.52 × backtest** (slope CI 0.13..0.97).
   **Reading: a short needs a 2-year backtest above ≈ +0.04R just to break even live; a long cannot be cleared by a backtest at all.**
6. **Honest weight:** this is skill on *ranking shorts and on the level*, not a substitute for live. With it, the top quarter of
   setups (by M4 prediction, out-of-sample) averaged −0.02R live vs −0.14R for all; 8 of 13 setups the model called positive
   were positive live (62% vs an 18% base rate). That is the most any non-live source has shown so far (11-17: all ρ ≈ 0).

## Data and method

| source | what | setups with >= 30 live trades |
|---|---|---|
| **2-year backtest (rerun 12-18)** | `research/bdi/1104/bt_all.py` engine unchanged (copy `bt_run.py`, inventory = every config file, any enabled state): lab frames 2024-10, 2025-03..2026-10 (locked block 2024-11-01..2025-02-28 never read; asserted), entries per live config (window, min_adv, refire, prefilter), stop-first walk on 5-min bars, 15:55 flatten, research production costs (1¢ + 1 bp, tod multiplier, tier ×3, +2¢ stop), uncapped signals. Dates cut at **2026-10-05** so every live trade is out of sample. 1,227,262 backtest trades. | **125** covered (not covered: geom hold 30, holdtr 25, S 11, heat 4, classic 3, symbol lists 3) |
| 2-year backtest (bt_lab1104 lists, 11-04, from `research/preval_1107`) | mean + n only | 82 |
| 2-year backtest (history2y rescore) | old 31-setup rescore | 15 |
| **2-year screen** | Generator picks `research/generator/runs/*.json` (train ≤ 2025-12, valid 2026-01..; vs-random excess; regime) | **83** (GEN) |
| 2-year replay sample (`research/replay2y`, 7 sessions) | bonus comparison | 95 |

Live per setup: n, sessions, avg R, avg R w/o best day, best-day share, day-clustered t, SE of avg R (day-clustered).
Metrics: Spearman (bootstrap 2,000 setups), mean haircut (live − source), sign hit rate vs base rate, weighted slope,
random-effects calibration (weights 1/(SE² + τ²)), leave-one-out CV of 8 pre-listed models.
**Configurations tried:** 5 sources × up to 6 variants (all-period / VALID / TRAIN / recent / w/o best day / 2× costs) = 16 source rows,
19 backtest + 19 screen features, 8 CV models, 2 side-split mappings. All reported below / in the CSVs.

## Source comparison (all setups with >= 30 live trades)

| source | setups | live trades | src avg R | live avg R | Spearman vs live [CI] | vs live w/o best day | haircut live−src [CI] | src>0: n, live>0 | live>0 if src≤0 | base live>0 | slope |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **2-year backtest (rerun)** | 125 | 30,673 | −0.006 | −0.143 | **+0.23 [+0.03, +0.41]** | +0.03 | **−0.138 [−0.17, −0.10]** | 55: 29% | 10% | 18% | +0.25 |
|   VALID 2026-01..10-05 | 125 | | +0.002 | | +0.22 [+0.04, +0.39] | +0.05 | −0.146 | 62: 24% | 13% | 18% | +0.25 |
|   TRAIN 2024-10..2025-12 | 125 | | −0.018 | | +0.23 [+0.04, +0.40] | +0.01 | −0.125 | 50: 30% | 11% | 18% | +0.20 |
|   last 3 months (07..10-05) | 125 | | +0.025 | | +0.04 [−0.16, +0.22] | −0.01 | −0.169 | 74: 24% | 10% | 18% | +0.04 |
|   avg R w/o best day | 125 | | −0.032 | | +0.28 [+0.09, +0.45] | +0.09 | −0.112 | 40: 28% | 14% | 18% | +0.44 |
|   **avg R at 2× costs** | 125 | | −0.084 | | **+0.29 [+0.11, +0.45]** | +0.10 | **−0.059 [−0.10, −0.02]** | 21: 33% | 15% | 18% | +0.30 |
|   live mostly outside Graveyard | 97 | 18,439 | +0.009 | −0.132 | +0.19 [−0.03, +0.39] | +0.02 | −0.141 | 52: 31% | 16% | 24% | +0.26 |
|   live n ≥ 100 | 81 | 28,089 | −0.026 | −0.175 | +0.21 [−0.00, +0.42] | −0.03 | −0.149 | 26: 19% | 11% | 14% | +0.19 |
| 2-year backtest (bt_lab1104, 11-04) | 82 | 26,256 | −0.012 | −0.150 | +0.11 [−0.14, +0.34] | −0.11 | −0.138 [−0.18, −0.10] | 33: 21% | 14% | 17% | +0.10 |
| 2-year backtest (rescore) | 15 | 2,269 | −0.028 | −0.166 | +0.18 [−0.40, +0.64] | +0.04 | −0.139 | 4: 0% | 0% | 0% | −0.15 |
| **2-year screen (GEN)** all-period | 83 | 12,642 | +0.064 | −0.119 | **−0.10 [−0.32, +0.13]** | −0.11 | **−0.183 [−0.24, −0.13]** | 79: 28% | 75% (4) | 30% | −0.07 |
|   screen VALID | 83 | | +0.042 | | −0.04 [−0.27, +0.20] | +0.02 | −0.161 | 77: 29% | 50% | 30% | −0.86 |
| 2-year replay sample (7 sessions) | 95 | 23,786 | −0.135 | −0.143 | +0.17 [−0.02, +0.36] | +0.02 | **−0.008 [−0.09, +0.07]** | 29: 24% | 18% | 20% | +0.05 |

Notes: the rerun covers more (and later) live data than the 11-04 lists, which explains the higher ρ than bt_lab1104 (+0.11).
The 2-year replay sample is level-unbiased (haircut ≈ 0) but only 7 sessions per setup — the level property is worth keeping in mind
for the factory (see last section).

## Haircut breakdown (2-year backtest rerun; `bt_haircut_breakdown.csv`)

| group | setups | backtest avg R | live avg R | haircut [CI] | ρ within group | live > 0 |
|---|---|---|---|---|---|---|
| **short** | 72 | −0.017 | −0.119 | −0.102 [−0.15, −0.06] | **+0.47** | 26% |
| **long** | 53 | +0.009 | −0.177 | −0.186 [−0.24, −0.14] | −0.04 | 8% |
| CWT | 22 | −0.094 | −0.179 | −0.085 [−0.12, −0.05] | +0.06 | 0% |
| GEN (fixed-target) | 38 | +0.062 | −0.111 | −0.173 [−0.26, −0.09] | −0.05 | 29% |
| L3 | 8 | −0.054 | −0.436 | −0.382 [−0.49, −0.24] | +0.36 | 13% |
| NM | 9 | +0.153 | +0.000 | −0.153 [−0.30, −0.02] | +0.13 | 56% |
| other (MF/NS/RW/ST/heat/...) | 48 | −0.041 | −0.131 | −0.090 [−0.12, −0.06] | +0.15 | 13% |
| entry 09:50-10:30 (median live entry, ET) | 19 | +0.027 | −0.205 | −0.232 [−0.35, −0.13] | +0.07 | 11% |
| 10:30-12:00 | 51 | −0.026 | −0.135 | −0.109 [−0.16, −0.06] | +0.38 | 12% |
| 12:00-14:00 | 40 | −0.017 | −0.158 | −0.141 [−0.21, −0.08] | +0.03 | 23% |
| 14:00+ | 15 | +0.052 | −0.054 | −0.106 [−0.18, −0.04] | +0.39 | 40% |
| live trades/session: low third | 42 | −0.002 | −0.112 | −0.111 [−0.18, −0.04] | +0.12 | 19% |
| mid third | 41 | −0.002 | −0.123 | −0.121 [−0.18, −0.07] | +0.31 | 29% |
| high third | 42 | −0.014 | −0.194 | −0.181 [−0.24, −0.13] | +0.26 | 7% |
| geom t1s1 / t05s1 / t1s05 / t05s05 | 65 / 44 / 12 / 4 | | | −0.14 / −0.11 / −0.08 / −0.57 | | |

Backtest buckets (`bt_bucket_table.csv`): live avg R by backtest bucket ≤ −0.10: −0.20 · −0.10..−0.05: −0.20 · −0.05..0: −0.13 ·
0..+0.05: −0.08 · > +0.05: −0.12 (mean of setups). Monotone up to +0.05, then the >+0.05 bucket falls back — that bucket is
mostly longs (15 of 27), and **longs with a backtest > +0.05 were the worst live group: −0.25R, 1 of 15 positive**.
Shorts with a backtest > +0.05: 12 setups, 8 of 12 positive live (simple mean +0.05; trade-weighted −0.12 because
L3-gap-slope-rsi5hi-FD-WB4's 281 lots at −0.44 dominate).

## Which backtest features predict live (`bt_features.csv`, `screen_features.csv`)

Spearman with live avg R [95% CI] (also vs live w/o best day and live day-t):

| feature | ρ live avg | ρ live w/o best day | ρ live day-t |
|---|---|---|---|
| avg R at 2× costs | **+0.29 [+0.10, +0.46]** | +0.10 | +0.38 |
| avg R w/o best day | **+0.28 [+0.09, +0.45]** | +0.09 | +0.39 |
| recent half (2025-10..2026-10-05) | +0.26 [+0.05, +0.42] | +0.05 | +0.42 |
| min(TRAIN, VALID) | +0.24 [+0.05, +0.42] | +0.03 | +0.36 |
| all-period avg R | +0.23 [+0.04, +0.42] | +0.03 | +0.40 |
| TRAIN | +0.23 | +0.01 | +0.38 |
| VALID | +0.22 | +0.05 | +0.36 |
| shrunk (C3-BAR2 formula on backtest n) | +0.23 | +0.01 | +0.39 |
| day-clustered t | +0.21 [+0.04, +0.37] | −0.02 | +0.47 |
| older half (2024-10..2025-09) | +0.19 [−0.01, +0.38] | +0.04 | +0.31 |
| TRAIN & VALID both > 0 | +0.18 [−0.02, +0.36] | −0.04 | +0.32 |
| best-day share | +0.04 | +0.05 | +0.03 |
| last 3 months only | +0.04 [−0.15, +0.22] | −0.01 | +0.28 |
| green-day % / win rate / target-hit share | +0.06 / +0.07 / −0.10 | | |
| backtest trades per day (sample size) | −0.16 [−0.34, +0.00] | −0.02 | −0.40 |
| **cost per trade (R)** | **−0.33 [−0.50, −0.14]** | −0.30 | −0.19 |

2-year screen features on 83 GEN setups (no feature's CI clears 0 except one negative): all-period −0.10, t −0.04, TRAIN/VALID agree −0.16,
vs-random excess (min) +0.03, regime up/down min +0.04, flat-day avg **−0.25 [−0.44, −0.02]**, sample size +0.14, Generator score +0.06.
Regime split (asked "2025-26 vs 2023-24"): the 2-year history starts 2024-10, so the split used is older half vs recent half — the
recent half predicts a little better (+0.26 vs +0.19), but the last 3 months alone predict nothing (+0.04).

Note: ρ against live "w/o best day" is ~0 for every source — the backtest predicts the live *average* (which includes the
big days) but not the big-day-stripped number. Live records of ~22 sessions are still noisy; median live SE is ±0.13R per setup,
while the true setup-to-setup spread left after the backtest is only ≈ 0.04R — most of what separates setups on the live
leaderboard today is still noise.

## Leave-one-out model check (`cv_models.csv`, 125 setups; weights 1/(SE² + 0.04²))

| model | LOO error vs constant | LOO Spearman | live avg R, top quarter by prediction | top quarter live > 0 | predicted > 0: n, live > 0 |
|---|---|---|---|---|---|
| M0 constant (−0.14) | 0% | – | – | – | 0 |
| M1 backtest avg | −6% | +0.21 | −0.118 | 31% | 4, 25% |
| M2 backtest avg at 2× costs | −10% | +0.27 | −0.117 | 34% | 5, 20% |
| M3 backtest avg + cost/R | −6% | +0.28 | −0.092 | 34% | 5, 20% |
| **M4 side + side × backtest avg** | **−28%** | +0.20 | **−0.018** | **44%** | **13, 62%** |
| M5 side + side × backtest at 2× costs | −25% | +0.29 | −0.009 | 44% | 12, 58% |
| M6 backtest w/o best day | −10% | +0.26 | −0.082 | 31% | 6, 17% |
| M7 side only | −9% | (n/a) | – | – | 0 |

M4 fit: live = −0.152 + 0.108·short + 1.114·(short × backtest) − 0.018·(long × backtest).
Side mapping (random-effects, `bt_to_live_mapping_by_side.csv`): shorts a −0.042, b +1.14 (τ 0.02); longs a −0.152, b −0.01.

## Caveats (read before using any number)

- **One live window** (10-06..12-18, ~50 sessions) — the short/long split may partly be this quarter's tape (shorts did better live:
  −0.12 vs −0.18). The 2-year history was a mostly rising market, which is one plausible reason long backtests overstate (drift
  rides along in the backtest, not in live). Re-check monthly with the SRC-VALUE job; do not hard-code the long verdict yet.
- **Selection:** the live setups were already filtered partly on backtests (narrow range, winner's curse). That depresses ρ; a
  random sample of brand-new setups would likely show a wider spread and a somewhat higher ρ — and a bigger haircut for data-mined ones.
- **Engine ≠ live**: uncapped signals (no slots / latch / burst brake / cost filter), research cost model (not LR8), no spread
  skips, survivorship (today's 1,226 lab names). 77 of 202 setups (hold / holdtr / S exits, heat, classic, symbol lists) are not
  covered by this engine; their only 2-year number is the GEN screen (no skill).
- Live pooled across accounts incl. Graveyard (the outside-Graveyard subset gives the same picture, ρ +0.19).
- Rule changes inside the live window (research/ledger.jsonl): 11-12 LR8 cost model (applied to every row here), 11-17 SPYEXIT/TSZ1,
  12-02 ARENA one rulebook (−2R per-setup stop everywhere, 1R = 0.125% equity), plus GY foot race benching from 11-20. Live R spans these.

## What this means for the "setup factory" (owner goal 12-18)

What can work, concretely, from these numbers:
1. **Use the backtest as a calibrated prior, not a pass/fail.** Expected live = side mapping above; for a short, backtest +0.10 →
   expected live ≈ +0.07 [+0.01, +0.14]. That number can seed a Bayesian record that live trades then update (C3-BAR2's shrink
   currently shrinks toward −0.10 for everyone; a side-aware prior of −0.04 + 1.14·bt for shorts / −0.15 for longs is
   measurably better: −28% error out of sample). Proposal for SRC-VALUE: test whether this prior shortens the time to a
   confident verdict, without changing any minimum (owner decision; non-live weight stays 0 until approved).
2. **Score backtests at 2× costs and w/o best day by default**: both beat the plain average (ρ +0.29 / +0.28, haircut halves to −0.06).
3. **Triage cheap red flags before any live seat:** cost per trade > ~0.10R, opening-window entries (haircut −0.23), very high
   frequency (−0.18), long side with a backtest that only looks good (> +0.05 longs went 1 of 15 live). Shorts with backtest
   > +0.05 are the best seat-fillers we can identify off-live (8 of 12 positive).
4. **Do NOT trust the Generator screen as a quality signal**: it predicts nothing for GEN picks (ρ −0.10). The fix is in
   selection, not the engine: deflate each pick by the number of tries (the best of 3,000 regresses hard), and re-test the
   pick on a held-out period the search never saw before it earns a seat.
5. **Level check from replay**: the 2-year replay sample is unbiased on level (haircut −0.01) — once the replay engine passes
   its overlap bar, it is the better source for the *level*; the backtest for the *short-side ranking*.

## Files (this folder)

`RESULTS.md` (this) · `bt_vs_live.csv` (125 setups: every backtest feature + live record) · `bt_vs_live_pred.csv` (+ LOO predictions) ·
`bt_per_setup.csv` · `bt_features.csv` · `bt_haircut_breakdown.csv` · `bt_bucket_table.csv` · `bt_to_live_mapping.csv` (pooled) ·
`bt_to_live_mapping_by_side.csv` · `mapping.json` · `cv_models.csv` · `screen_vs_live.csv` / `screen_features.csv` (83 GEN) ·
`prior_bt_vs_live.csv` · `live_per_setup.csv` (202 setups) · `setups.csv` (backtest coverage) · `bt/sig_<month>.parquet`
(1.23M backtest trades, 21 MB) · scripts `live.py`, `livestats.py`, `bt_run.py`, `ana_*.py`, `cv.py`, `map2.py`.

Educational only — not financial advice.
