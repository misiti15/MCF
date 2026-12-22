Educational only — not financial advice.

# DECAY-1222 — how much of a live record holds up afterwards?

Owner approval: chat 2026-12-22 ("Yes do both"). Report only: C3-BAR2, the C20 rank, config and rules are unchanged.
Pre-registration: `PREREG.md` (commit 6b931210f0, pushed before scoring). Scripts: `load.py`, `score.py` (pre-registered),
`extra.py`, `post_arena.py`, `mix_cand.py` (checks **added after scoring**, labelled below). Data: `rows.csv`,
`results.json`. Source: Live (all 10 journals incl. Graveyard, run 1, closed lots, LR8 R after costs, identical signals
once): 46,526 lots, 298 setups, 54 sessions 10-06..12-21.

## The short answer
- **Before ARENA, a setup's past live avg R told us almost nothing about its next 15 sessions.** Slope −0.06
  (95% bootstrap by setup −0.21 to +0.09), R² 0.002, rank correlation −0.05. Every past measure tried (avg, w/o best
  day, day t, C3-BAR2 shrunk, C20, best-day share) was just as flat.
- Setups that **looked good** at a Friday cutoff (avg > 0 and w/o best day > 0; 60 cases) went from **+0.24R to
  −0.05R** per trade; 40% stayed positive. About 80% of that drop happened **inside** each day type (up / flat /
  down); only ~20% was the future having more up days.
- **The best-fitting shrink on the full window is "ignore the record"** (k = infinite, prior −0.095R): every setup is
  predicted at about −0.10R. The current pair (k = 150, prior −0.10) has the right prior but trusts the record too much
  (error 0.118 vs 0.106 for the flat guess; the flat guess wins in all 5 leave-one-cutoff-out tests).
- **After ARENA (12-02) there is a first sign of the record mattering** (added after scoring, 2 cutoffs, ~13 future
  sessions): slope **+0.28** (clustered SE 0.14), fitted k ≈ **530** (80% range 120-1,650), prior ≈ **0.0**; the
  good-looking cases went **+0.24 → +0.18R**, 69% stayed positive (32 cases). Too young to build a rule on.
- **Both windows say k = 150 is too soft.** The prior is the open question (−0.10 before ARENA, ~0 after).

## Key table — share of the past that survives (H = 15 sessions, future avg R per trade, pre-registered)

| Past record | cases | setups | past avg | future avg | slope (survives) | ± SE (clustered) |
|---|---:|---:|---:|---:|---:|---:|
| all | 540 | 175 | −0.129 | −0.097 | **−0.06** | 0.08 |
| 20-40 trades | 151 | 89 | −0.112 | −0.085 | +0.14 | 0.12 |
| 40-80 trades | 153 | 87 | −0.188 | −0.071 | −0.35 | 0.16 |
| 80-150 trades | 90 | 62 | −0.092 | −0.093 | −0.08 | 0.18 |
| 150+ trades | 146 | 62 | −0.106 | −0.140 | −0.01 | 0.15 |
| < 10 sessions | 241 | 108 | −0.172 | −0.045 | −0.01 | 0.09 |
| 10-15 sessions | 104 | 79 | −0.103 | −0.096 | +0.07 | 0.17 |
| 15-25 sessions | 148 | 75 | −0.088 | −0.157 | −0.35 | 0.18 |
| 25+ sessions | 47 | 34 | −0.088 | −0.178 | −0.33 | 0.41 |

No bin is clearly above zero; bigger records did **not** hold up better. Session-equal-weighted outcome: all-rows
slope +0.05 (SE 0.06). 20-session window (cutoffs 10-30..11-20, 418 cases): slope −0.15 (SE 0.09).
94 more cases had < 5 future trades (archived / benched / rare); their past avg (−0.18) was worse than the fitted
cases (−0.13), so the quiet ones are not hiding winners.

**Which past measure predicts best** (H15, all 540): none does. Slope / rank corr: avg −0.06 / −0.05;
w/o best day −0.15 / −0.09; day t +0.01 / +0.01; C3-BAR2 shrunk −0.24 / −0.09; C20 −0.07 / −0.02; best-day share
−0.00 / −0.03. Top-vs-bottom quintile of past avg: future −0.07 vs −0.05 (top 37% positive, bottom 42%).

## Shrink fit: n/(n+k)·avg + k/(n+k)·prior

| Fit | k | prior | error (MSE) | error with k=150, −0.10 |
|---|---:|---:|---:|---:|
| trades, full window (pre-registered main) | **∞** (95% of 500 bootstrap draws) | **−0.095** (80%: −0.12 to −0.07) | 0.1063 | 0.1181 |
| sessions instead of trades | ∞ | −0.095 | 0.1063 | 0.1073 |
| w/o best day instead of avg | ∞ | −0.095 | 0.1056 | 0.1222 |
| weighted by future trades | ∞ | −0.120 | 0.0728 | 0.0865 |
| post-ARENA future only (added after scoring) | **530** (80%: 120-1,650) | **0.000** (80%: −0.05 to +0.075) | 0.1114 | 0.1222 |

Middle option k = 500, prior −0.10: error 0.110 (full) / 0.119 (post-ARENA) — beats k = 150 in both.

## Day-type mix check (SPY 09:50 bucket)
- All 540 cases: past −0.129 → future −0.097 (no average decay; the population as a whole improved a bit).
- Good-looking cases (60): decay 0.30R = **0.06 mix** (future had 30% up-day trades vs 19% before) + **0.23 within
  day type** (added after scoring). Within type: up days +0.08 → −0.38, flat +0.09 → +0.04, down +0.30 → +0.08.
  So the drop is mostly real, not just the day mix.

## ARENA (12-02) and other rule changes in the window
ARENA-U2 (12-02, ledger `2026-12-02-arena-*`): one rulebook, uniform 1R = 0.125%, −2R per-setup stop on closed R in
every non-Graveyard account, SHOCK-V. Also inside the window: LR8 cost model 11-12 (all rows here on one LR8 basis),
the per-setup −2R latch in testing from 10-23, Primary epoch 1 (C3-NS5) 11-19, many moves/archives (Graveyard
included in the data so moved setups keep their record). By cutoff (H15): 10-30 slope −0.05, 11-06 −0.14, 11-13
−0.35, 11-20 −0.14, **11-27 +0.21 (SE 0.10)** — the only cutoff whose window is all post-ARENA.

## The old Primary book (11-16 cutoff, setups that traded in Primary 11-10..11-16)
L3-gap-slope-fromopen-FD +0.26 (LR8; journal +0.27, 371 trades, 22 sessions) → −0.25 (journal −0.21, 249 trades);
L3-gap-slope-rsi5hi-FD +0.11 → −0.49; RW3-gapdn +0.20 → −0.05; ST7-rsi50dn +0.15 → −0.41; RW5-heat30 +0.12 → +0.03.
Rich, mature records did not protect against the drop.

## Today's top 10 (docs/live/primary_candidates.json, asof 12-21)

| # | trades | sess | avg | w/o best | best share | C3-BAR2 now | full-window fit | k 500 / −0.10 | post-ARENA fit (530 / 0) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 GEN-261023-06 short | 39 | 14 | 0.720 | 0.346 | 54% | +0.069 | −0.095 | −0.041 | +0.049 |
| 2 GEN-261020-10 short | 260 | 12 | 0.308 | 0.139 | 61% | +0.159 | −0.095 | +0.040 | +0.101 |
| 3 GEN-261028-06 short | 29 | 6 | 0.496 | 0.150 | 77% | −0.003 | −0.095 | −0.067 | +0.026 |
| 4 GEN-261026-03 short | 58 | 15 | 0.336 | 0.117 | 70% | +0.022 | −0.095 | −0.055 | +0.033 |
| 5 NM-RWN3 spyup short | 29 | 11 | 0.277 | 0.096 | 73% | −0.039 | −0.095 | −0.079 | +0.014 |
| 6 GEN-261205-23 short | 31 | 5 | 0.264 | 0.140 | 69% | −0.038 | −0.095 | −0.079 | +0.015 |
| 7 GEN-261205-16 long | 27 | 5 | 0.245 | 0.303 | 59% | −0.047 | −0.095 | −0.082 | +0.012 |
| 8 NM-RWR4 short | 45 | 12 | 0.199 | 0.182 | 58% | −0.031 | −0.095 | −0.075 | +0.016 |
| 9 NM-RWN5-WB3 short | 35 | 3 | 0.323 | 0.011 | 100% | −0.020 | −0.095 | −0.072 | +0.020 |
| 10 GEN-261205-04 short | 96 | 4 | 0.345 | 0.161 | 75% | +0.074 | −0.095 | −0.028 | +0.053 |

Plain words: on the pre-ARENA evidence, expect these ten to land near **−0.1R** each, whatever their record says. On
the thin post-ARENA evidence, expect roughly **+0.01 to +0.10R** — a small edge, a fraction of the +0.20 to +0.72
they show now. Either way their current avg R is mostly luck plus regression to the mean; nobody should read +0.5R
as the future. Only #2 (260 trades) stays positive under the middle option.

## Configurations counted
Pre-registered: 5 cutoffs × 2 windows (15 / 20; 20 needs 4 cutoffs) × 2 outcomes; 8 past measures; 9 bins; 4 shrink
variants; 1 day-type split; per-cutoff ARENA split. Added after scoring (10): quintile tables (4 measures),
Graveyard / non-Graveyard split (non-Graveyard slope −0.04), post-ARENA slope + shrink fit, 11-27 alone, winsorised
lots (−2..+3R; slope −0.07), good-looking cases by trade bin, old Primary book, day-type split of the good-looking
cases. Nothing was dropped.

## Caveats
- Cutoffs overlap (same setup up to 5 times): errors are clustered / bootstrapped by setup.
- The pool is mostly negative setups (arena + Graveyard), so "regression to the mean" here pulls toward about −0.1R.
- Post-ARENA is ~13-15 sessions and 2 cutoffs; it is the window that matters now but it is the weakest evidence.
- Pre-ARENA accounts ran different rules (stops, sizes); some of the pre-ARENA noise may be rule noise, not setup noise.

## Decision
Pre-registered trigger met (k = 150 outside the bootstrap region; lower error for the fitted pair) → OPEN decision
**DECAY-SHRINK** (research/owner_inbox/2026-12-22.md, docs/live/decisions.json). Recommendation: keep the formula
for now (promotions are on hold anyway), read every young record as worth at most a quarter of its face value, and
re-run this same script around 01-06 with three all-post-ARENA cutoffs (11-27, 12-04, 12-11) to settle k (~500?)
and the prior (−0.10 vs 0). Changing the shrink is a rule-23 / protected-type change and needs the owner's yes.

Charts: `past_vs_future.png`, `slope_by_bin.png`.
