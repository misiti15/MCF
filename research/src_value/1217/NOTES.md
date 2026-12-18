# SRC-VALUE re-run 2026-12-17: which non-live source predicts LATER live results?

*Educational only. Not financial advice. Research only, and no config change. Pre-registered in [PREREG.md](PREREG.md),
which was committed before any result was looked at. Script: `research/src_value/score.py --split 2026-12-01
--live-until 2026-12-17 --replay-runs <weekly calibrated replay> --out research/src_value/1217`. Source names follow
docs/GLOSSARY.md. Files: `src_value.csv` (all rows incl. families), `per_setup.csv`, `summary.json`.*

## Method

- The method is unchanged from research/src_value/NOTES.md:
  - Live R = pnl_adj / risk (LR8), pooled over every account.
  - Bias is shrunk with K=20.
  - Bootstrap CIs use 2,000 resamples of setups, seed 20261117.
  - Weight rule: 0 unless the Spearman CI's low end is above 0 AND the sign-hit CI's low end beats the naive bar.
- Later live now runs to 2026-12-17.
- The forward sources are scored on a split. Each source's 11-17..12-01 record is compared with live trades from
  12-02..12-17:
  - Shadow
  - calibrated Session replay
  - the replay's extra trades, meaning the trades live did not take
  - live itself as the benchmark
- **The split coincides with ARENA (12-02).** ARENA brought one rulebook, the −2R per-setup stop everywhere and
  SHOCK-V, and HALT-SCALE followed on 12-03. Live avg R rose from about −0.21 to about −0.02 across the split.
  So the forward rows' *level* biases (about −0.11) mostly measure that change, not the source. Their **rank and sign
  columns** are the comparable ones.
- **Configurations: 18.** That is 9 source variants × min later-live 10 / 20, and every one is reported. The
  pre-registration said 20 because it counted the replaced 11-17 "Shadow, no later live" row twice.

## Results (all 18 configurations)

| Source (variant) | min later-live n | setups | later live trades | src avg R | later live avg R | sign hit [95% CI] | naive bar | bias, shrunk [CI] | Spearman [CI] | weight |
|---|---|---|---|---|---|---|---|---|---|---|
| 2-year screen (avg R) | 10 | 85 | 11,572 | +0.065 | -0.131 | 28% [19, 38] | 69% | +0.146 [+0.10, +0.19] | -0.055 [-0.28, +0.17] | 0.0 |
| 2-year screen (avg R) | 20 | 80 | 11,500 | +0.064 | -0.116 | 28% [18, 36] | 70% | +0.144 [+0.10, +0.19] | -0.071 [-0.30, +0.15] | 0.0 |
| 2-year screen (valid R) | 10 | 85 | 11,572 | +0.046 | -0.131 | 29% [20, 39] | 69% | +0.130 [+0.08, +0.17] | -0.012 [-0.25, +0.22] | 0.0 |
| 2-year screen (valid R) | 20 | 80 | 11,500 | +0.044 | -0.116 | 29% [19, 39] | 70% | +0.127 [+0.08, +0.18] | -0.063 [-0.29, +0.17] | 0.0 |
| 2-year backtest (exp R) | 10 | 15 | 2,171 | -0.028 | -0.125 | 73% [47, 93] | 93% | +0.079 [+0.04, +0.13] | +0.057 [-0.56, +0.56] | 0.0 |
| 2-year backtest (exp R) | 20 | 15 | 2,171 | -0.028 | -0.125 | 73% [47, 93] | 93% | +0.079 [+0.03, +0.12] | +0.057 [-0.56, +0.56] | 0.0 |
| 2-year backtest (unseen exp R) | 10 | 15 | 2,171 | -0.064 | -0.125 | 80% [60, 100] | 93% | +0.049 [-0.00, +0.10] | -0.093 [-0.64, +0.43] | 0.0 |
| 2-year backtest (unseen exp R) | 20 | 15 | 2,171 | -0.064 | -0.125 | 80% [60, 100] | 93% | +0.049 [-0.01, +0.10] | -0.093 [-0.62, +0.43] | 0.0 |
| Session replay (snapshot) | 10 | 80 | 19,448 | -0.107 | -0.115 | 68% [57, 78] | 81% | +0.006 [-0.05, +0.06] | +0.074 [-0.18, +0.31] | 0.0 |
| Session replay (snapshot) | 20 | 76 | 19,393 | -0.126 | -0.123 | 68% [58, 79] | 83% | +0.002 [-0.06, +0.06] | +0.075 [-0.18, +0.32] | 0.0 |
| Shadow (to 2026-12-01) | 10 | 126 | 6,967 | -0.233 | -0.015 | 56% [47, 64] | 52% | -0.121 [-0.18, -0.07] | +0.058 [-0.11, +0.23] | 0.0 |
| Shadow (to 2026-12-01) | 20 | 94 | 6,511 | -0.186 | -0.034 | 55% [46, 65] | 52% | -0.106 [-0.17, -0.04] | +0.064 [-0.13, +0.26] | 0.0 |
| Live earlier (to 2026-12-01), benchmark | 10 | 126 | 6,967 | -0.215 | -0.015 | 53% [44, 62] | 52% | -0.109 [-0.16, -0.06] | +0.108 [-0.07, +0.28] | 0.0 |
| Live earlier (to 2026-12-01), benchmark | 20 | 94 | 6,511 | -0.164 | -0.034 | 55% [46, 66] | 52% | -0.090 [-0.16, -0.02] | +0.117 [-0.08, +0.31] | 0.0 |
| Session replay calibrated (to 2026-12-01) | 10 | 118 | 6,293 | -0.210 | -0.014 | 52% [43, 62] | 50% | -0.117 [-0.17, -0.06] | +0.113 [-0.07, +0.30] | 0.0 |
| Session replay calibrated (to 2026-12-01) | 20 | 87 | 5,856 | -0.187 | -0.033 | 54% [44, 64] | 51% | -0.114 [-0.19, -0.04] | +0.147 [-0.07, +0.35] | 0.0 |
| Session replay calibrated, extra only (to 2026-12-01) | 10 | 62 | 3,870 | +0.157 | -0.004 | 39% [26, 52] | 52% | +0.104 [-0.01, +0.21] | -0.108 [-0.37, +0.17] | 0.0 |
| Session replay calibrated, extra only (to 2026-12-01) | 20 | 48 | 3,668 | +0.134 | -0.008 | 40% [27, 54] | 50% | +0.104 [-0.03, +0.24] | -0.002 [-0.30, +0.30] | 0.0 |

## Reading

- **No source earns weight.** All 18 Spearman CIs include 0, so the weight is 0 for every source. This is unchanged from 11-17.
- **Live does not predict live over two weeks either.**
  - Live 11-17..12-01 ranks setups for 12-02..12-17 with Spearman **0.11–0.12** [−0.08, +0.31].
  - Its sign hit is 53–55% against a naive 52%.
  - Two weeks of anything is too short to rank setups. That is the honest ceiling for every off-live source here.
- **Calibrated Session replay is on par with live at that job.** Spearman **0.11–0.15** [−0.07, +0.35], sign hit
  52–54%. It is no better than live and no worse.
- **Shadow** is slightly lower: Spearman 0.06. On the same window its level is close to live. Shadow −0.233 vs
  live −0.215 on the same setups, which is ~0.02R below live, as fills B intends.
- **The replay's extra trades are the rosy part.**
  - These are trades the replay took and live did not. They averaged **+0.157R**, while those setups ran about 0
    live afterwards.
  - Their sign was right only **39%** of the time, against a naive bar of 52%. Spearman −0.11 / 0.00.
  - So replay results on days or names that live skipped say **nothing** about later live results.
- **The 2-year screen is still clearly optimistic.** About +0.13..+0.15R per trade, sign right 28% against a naive
  69%. **The 2-year backtest** is optimistic by +0.05..+0.08R and has only 15 setups. **The October replay
  snapshot**: its level is about right (+0.006R) and it has no rank skill (0.07).

## Proposal

None. Every source stays separate and comparison-only at weight 0. Re-measure monthly as RUN.md says.

## Rule changes inside the windows (research/ledger.jsonl)

| date | change |
|---|---|
| 11-17 | SPYEXIT / TSZ1 |
| 11-18 | quotes recorded, SRCV1 |
| 11-19 | C3 batch |
| 11-20 | footrace / RETIRE-R3 |
| 11-23 | burst brake |
| 12-02 | **ARENA** (the split) |
| 12-03 | HALT-SCALE-1202 |
| 12-07..12-10 | seat fills |
| 12-15 | Gen batch / moves |

Live R is pooled across accounts, including the Graveyard.

Educational only — not financial advice.
