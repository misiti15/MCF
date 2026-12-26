Educational only — not financial advice

# Kestrel-M v0 — results (2026-12-26): **no lift. Ship bar NOT met (0 of 5).**

Source: **Live** only — 47,822 closed lots, all ten journals incl. Graveyard (as data), run 1, LR8 R after costs,
identical signals once; 306 setups, 57 sessions 2026-10-06..12-24. Bars: Alpaca SIP (GET only), 5-minute RTH bars on
every traded symbol-day (24,112) + daily bars. Plan and bar: PLAN.md (pre-registered, commit 2177897f96; addendum A
before the re-run). **Configurations: 6** (2 model fits + 1 ablation + 3 baselines; 20 random seeds as a range).
No 2-year-backtest source in v0 (no bar cache in this container). Report only; nothing reads it at run time.

## In plain English
1. Out of sample (36 sessions, 11-04..12-24, 34,811 lots), the model's score has **no useful relation to a trade's R
   after costs**: per-session rank correlation +0.015 (day t 0.59), about what random scores give (−0.012..+0.009).
2. Its top 10% of trades each day earned **−0.067R per lot vs −0.106R for the rest** (gap +0.003R, t 0.05; −0.024R
   without the best session). The top decile still loses money (−0.101R w/o best session).
3. It does **not** beat the setup's own running record (paired t 0.38) or the shrunk record (t 0.39) — and those two
   baselines are themselves no better than random (per-session rank corr +0.002 / +0.001), which agrees with DECAY-1222.
4. The win-probability half finds **win RATE but not R**: its top decile wins 49-53% vs 42% in the bottom decile, yet
   the high-p trades average −0.16 to −0.28R (small wins, full losses). It is over-confident (Brier skill −4.5%,
   day t −2.0).
5. This agrees with the earlier meta-label gate (research/steady_1201/round5: 0/8, walk-forward AUC 0.49-0.53).
6. **A look-ahead leak was caught and fixed before any conclusion** (below). The honest v0 = the tradeable features MCF
   records at entry do not, by themselves, sort its trades into winners and losers after costs.

## Ship bar (PLAN.md §7) — 0 of 5
| test | needed | v0 | pass |
|---|---|---|---|
| 1. per-session Spearman of r_hat | > 0, day t ≥ 2 | +0.015, t 0.59 (58% of sessions > 0) | no |
| 2. top-decile − rest gap | ≥ +0.10R, t ≥ 2, > 0 w/o best | +0.003R, t 0.05, −0.024 w/o best | no |
| 3. beats both setup baselines | paired t ≥ 1.5 | +0.013 / +0.014 rank corr, t 0.38 / 0.39 | no |
| 4. p_win Brier skill | > 0 | −0.045 (day t −2.05) | no |
| 5. top decile best-session share | < 50% of positive R | top decile R is negative (−236R) | no |

## Out-of-sample table (36 sessions, 34,811 lots; OOS avg −0.128R per lot)
| score | pooled Spearman | per-session Spearman (t) | top-decile avg R | w/o best session | rest avg R | gap (t) |
|---|---|---|---|---|---|---|
| **r_hat (model)** | +0.004 | +0.015 (0.59) | −0.067 | −0.101 | −0.106 | +0.003 (0.05) |
| p_win (model) | −0.008 | +0.012 (0.56) | −0.175 | −0.185 | −0.101 | −0.045 (−1.40) |
| r_hat without setup-form features (diagnostic) | +0.025 | +0.027 (1.12) | −0.130 | −0.165 | −0.104 | −0.023 (−0.48) |
| setup running avg (baseline) | +0.009 | +0.002 (0.12) | −0.150 | −0.197 | −0.100 | −0.048 (−1.01) |
| shrunk avg, C3-BAR2 form (baseline) | +0.006 | +0.001 (0.06) | −0.124 | −0.179 | −0.104 | −0.017 (−0.28) |
| random, 20 seeds (range) | −0.009..+0.009 | −0.012..+0.009 | −0.143..−0.098 | | | −0.018..+0.033 |

Calibration of r_hat by decile (predicted → realised R): bottom −0.57 → −0.15; top +0.31 → −0.09. The model spreads its
predictions widely but the realised R is flat at −0.08..−0.18 in every decile.
Calibration of p_win (predicted → realised hit): 0.26 → 0.42, 0.52 → 0.49, 0.75 → 0.49.

## Void first run (bug, not a configuration) — the leak
The first run scored per-session Spearman +0.61 (t 22.7) and a top-decile gap of +1.1R: impossible. A permutation
audit put almost all of it on `spread_bps`. Cause: **`trades.meta` is rewritten at some exits** — a lot that hits its
target loses its entry-quote fields — so "spread missing" meant "target hit" (missing +0.58R vs present −0.48R).
Fix (addendum A): decision-time quote fields come from the `signals` row of the same broker order. After the fix no
feature moves the score by more than 0.03 in the audit. Every future study: **never read entry-time features from
`trades.meta`; use `signals.info`.** (void run kept out of git; numbers above are the fixed run only.)

## Skeptic checks done here
- Look-ahead: bars used only if they closed at or before the entry minute; daily data through the prior close; setup
  form only from lots closed before entry; feature-missingness vs outcome checked (stop_cost_r exists from 10-30 only:
  −0.121 vs −0.150, a date effect; tgt_r missing = setups without a target, set at entry).
- Not a pass by construction: OOS avg R −0.128; nothing was tuned on the test blocks; 1-session purge.
- Limits: 36 OOS sessions, one market stretch (11-04..12-24), rules changed inside it (ARENA 12-02: −2R per-setup stop
  everywhere, 1R = 0.125% equity; ledger 2026-12-02-arena-*); the record is paper fills.

## What v1 should try (lane M, REGISTRY M-rows)
1. Predict **move, not R**: the stop/target geometry (R) hides whatever the entry knows (p_win found win rate, not R).
   Target the after-entry move in ATR over 30/60 min, signed by side, then ask if setups pick better moments.
2. Per-setup **relative** scoring (rank within the setup, not across setups) — the cross-setup mix may swamp it.
3. Add the 2-year-backtest trades as a separate down-weighted source once a bar cache exists (needs ~2-4 GB).
4. Re-score v0 frozen on sessions from 12-28 (once, after ≥ 20 sessions) to confirm the null.

Files: `PLAN.md`, `build_dataset.py`, `train.py`, `v0_results.json` (all metrics, reliability tables).
