# RANK15-1220: can a live sessions-and-trades score rank setups once they reach 15 sessions?

*Educational only — not financial advice.*

**Owner ask (2026-12-20):** "Create a different way. Maybe sessions and trades based. Thinking a minimum of 15 sessions
and not sure how many trades." Pre-registered in PREREG.md (commit d17c94cff4, before any scoring). Research only:
display-only ranking; no config, rule, lineup or leaderboard change; nothing deployed.

**Data:** Live only (journal run 1), all 10 accounts incl. Graveyard (record follows the setup), 2026-10-06..2026-12-18,
identical signals once, R = LR8 after costs (`cost_r_lr8`), the factory_1218 / rookie_1219 lot file (46,192 lots, 294
setups). Session = active day (>= 1 closed trade). No Shadow, no Session replay, no simulator, locked block never read.
The two baselines that use a prior read the factory_1218 2-year backtest feature file (not re-run).
**Test:** inputs = each setup's first 15 sessions (20 as a check); outcome = all its later sessions. Panel = setups with
>= 5 later sessions: **84 setups at 15** (later avg R −0.134/trade; 20% later positive; only 9.5% later positive w/o best
day), **61 at 20**, 101 in the >= 3-later-session sensitivity. Bootstrap = 2,000 resamples of setups; Δ vs C3-BAR2 on the
same resamples. **Configurations tried:** 19 scores × 2 outcomes × 2 ages × 9 trade minimums + 1 panel sensitivity
(= 685 accuracy cells), plus 1 post-hoc volume check (labelled).

## The answer in plain words
1. **No live sessions-and-trades score predicts which setups will do better per trade later.** At 15 sessions every
   purely live score's rank correlation with later avg R per trade sits between −0.12 and +0.04, all ranges straddle 0.
   That repeats rookie_1219: an early live record does not carry forward in this data.
2. **"R per session" looks predictable (trimmed session mean ρ +0.37, median session R +0.34, total R +0.29, all clearly
   above 0 and above C3-BAR2) — but it is almost all trade VOLUME, not skill.** Busy setups lose more R per session later
   (early trades/session vs later R/session ρ −0.54). Once trades per session is held fixed, the session scores keep
   ~nothing (partial ρ: trimmed +0.06, median +0.03, total R −0.08; volume_check_posthoc.csv, post-hoc). So these scores
   mostly sort "busy losers" to the bottom; they do not find winners (top 10 by trimmed session mean: later −0.162R/trade
   vs panel −0.134).
3. **The best of the 19 on the pre-registered test is the blend: session mean + the composite_1219 short-backtest prior**
   (ρ +0.14 [−0.09, +0.36] at 15 sessions — NOT beyond noise; Δ vs C3-BAR2 +0.24 [−0.04, +0.51]). At 20 sessions it does
   clear noise: ρ +0.30 [+0.05, +0.52], Δ vs C3-BAR2 +0.44 [+0.18, +0.70], top 10 later +0.084R/trade vs panel −0.136. It
   is also the only score with information beyond volume (partial ρ +0.15 at 15, +0.31 at 20). Be clear what that means:
   its edge comes from the 2-year backtest of SHORT setups (the live sessions get ~10% weight), not from the live
   sessions-and-trades record the owner asked about. It is 1 of 19 scores, so part of its lead may be selection luck.
4. **Today's C3-BAR2 shrunk score is slightly backwards** at both ages (−0.10 at 15, −0.14 at 20 vs later avg R): ranking by
   early per-trade average picks setups that then mean-revert. Several session-based scores beat it at 20 sessions (median
   session R Δ +0.29 [+0.08, +0.50], shrunk session mean τ 0.2 Δ +0.29 [+0.05, +0.52]) without beating noise themselves.
5. **Trade minimum:** it barely matters. With 15 sessions, almost every setup already has 20-30 trades (84 of 84 panel
   setups ≥ 20, 80 ≥ 30). Raising the bar shrinks coverage fast (≥ 60: 73% of the panel, 23 of 35 current setups; ≥ 90:
   48%, 16; ≥ 120: 42%, 11) and does not sharpen live-only rankings. The pre-registered rule mechanically picks **≥ 60
   trades** for the blend (ρ +0.30 [+0.02, +0.55] vs +0.14 with no minimum) — but that bump is NOT confirmed at 20 sessions
   (+0.29 with ≥ 60 vs +0.30 with none) and is non-monotonic (≥ 45 +0.20, ≥ 90 +0.20, ≥ 120 +0.06), so treat it as noise.
   **My read: 15 sessions + 30 trades** (keeps 95% of setups, matches the existing W1-BAR / FOOTRACE-EXIT bars, nothing
   measurably lost); ≥ 60 is the strict pre-registered pick. Per-session rates (≥ 2, ≥ 3/session) behave like ≥ 30 / ≥ 45-60.
6. **Recommendation:** if the owner wants a display-only ranking page at 15 sessions, use the blend score with a 30-trade
   minimum (or 60, per the pre-registered rule), and label it "not yet a forecast — no score cleared noise at 15 sessions";
   re-test monthly as more setups pass 20 sessions, where the blend did clear noise. Do not use pure-live session totals as
   "who is better": they mostly measure how busy a setup is. % green sessions (owner guardrail: never pick books by
   green %) did not win anything (per-trade ρ −0.02) and is reported only as a metric.

## Accuracy by score, 15 sessions (84 setups)
ρ = Spearman rank correlation with the later result [95% bootstrap range]; AUC = how well the score separates setups
whose later avg R w/o best day was > 0 (0.5 = coin flip; only 8 such setups); top-10 overlap = of the score's top 10, how
many were in the true later top 10; top-10 later avg R vs panel −0.134.

| score | ρ later avg R/trade | Δ vs C3-BAR2 | ρ later R/session | Δ vs C3-BAR2 | AUC (later w/o best day > 0) | top-10 overlap | top-10 later avg R |
|---|---|---|---|---|---|---|---|
| total R (= R/session at fixed S) | +0.01 [-0.22, +0.24] | +0.11 [+0.00, +0.22] | +0.29 [+0.06, +0.50] | +0.29 [+0.16, +0.42] | 0.61 | 1 | -0.209 |
| avg R per trade | -0.12 [-0.35, +0.12] | -0.02 [-0.09, +0.05] | -0.09 [-0.31, +0.13] | -0.09 [-0.17, -0.02] | 0.47 | 1 | -0.172 |
| session mean (per-session avg R) | -0.09 [-0.31, +0.13] | +0.01 [-0.22, +0.24] | +0.10 [-0.11, +0.31] | +0.11 [-0.11, +0.34] | 0.46 | 0 | -0.192 |
| median session R | +0.01 [-0.20, +0.23] | +0.11 [-0.11, +0.34] | +0.34 [+0.12, +0.52] | +0.33 [+0.12, +0.54] | 0.62 | 1 | -0.153 |
| % green sessions (metric only) | -0.02 [-0.23, +0.19] | +0.08 [-0.12, +0.30] | +0.27 [+0.06, +0.46] | +0.27 [+0.08, +0.48] | 0.55 | 0 | -0.170 |
| avg R w/o best day | -0.12 [-0.35, +0.12] | -0.02 [-0.13, +0.09] | -0.16 [-0.38, +0.06] | -0.16 [-0.29, -0.03] | 0.44 | 1 | -0.172 |
| avg R w/o top 2 days | -0.11 [-0.34, +0.13] | -0.01 [-0.15, +0.14] | -0.20 [-0.41, +0.02] | -0.20 [-0.36, -0.03] | 0.43 | 1 | -0.153 |
| day t | -0.06 [-0.27, +0.15] | +0.04 [-0.16, +0.26] | +0.25 [+0.04, +0.43] | +0.24 [+0.05, +0.45] | 0.53 | 0 | -0.168 |
| trimmed session mean | +0.04 [-0.19, +0.27] | +0.14 [-0.01, +0.30] | +0.37 [+0.16, +0.56] | +0.37 [+0.22, +0.53] | 0.62 | 1 | -0.162 |
| session-mean lower bound | -0.09 [-0.29, +0.12] | +0.01 [-0.24, +0.28] | -0.06 [-0.28, +0.15] | -0.05 [-0.31, +0.22] | 0.40 | 0 | -0.151 |
| shrunk session mean tau=0.03 | -0.01 [-0.24, +0.22] | +0.09 [-0.18, +0.36] | +0.12 [-0.10, +0.35] | +0.12 [-0.15, +0.41] | 0.47 | 2 | -0.162 |
| shrunk session mean tau=0.05 | -0.05 [-0.27, +0.18] | +0.05 [-0.18, +0.30] | +0.10 [-0.12, +0.32] | +0.10 [-0.14, +0.35] | 0.46 | 2 | -0.128 |
| shrunk session mean tau=0.08 | -0.06 [-0.28, +0.16] | +0.04 [-0.18, +0.27] | +0.10 [-0.13, +0.31] | +0.10 [-0.12, +0.34] | 0.48 | 1 | -0.172 |
| shrunk session mean tau=0.12 | -0.06 [-0.27, +0.16] | +0.04 [-0.17, +0.27] | +0.11 [-0.11, +0.31] | +0.11 [-0.11, +0.34] | 0.48 | 1 | -0.145 |
| shrunk session mean tau=0.2 | -0.07 [-0.28, +0.15] | +0.03 [-0.19, +0.27] | +0.11 [-0.10, +0.31] | +0.11 [-0.11, +0.35] | 0.48 | 1 | -0.133 |
| shrunk session mean, tau by 5-fold CV | -0.08 [-0.28, +0.14] | +0.03 [-0.22, +0.28] | +0.12 [-0.10, +0.33] | +0.12 [-0.13, +0.39] | 0.45 | 1 | -0.139 |
| C3-BAR2 shrunk (baseline) | -0.10 [-0.33, +0.14] | +0.00 [+0.00, +0.00] | -0.00 [-0.22, +0.23] | +0.00 [+0.00, +0.00] | 0.50 | 2 | -0.164 |
| composite_1219 winner (baseline) | +0.13 [-0.11, +0.35] | +0.23 [-0.02, +0.47] | +0.12 [-0.10, +0.33] | +0.12 [-0.11, +0.35] | 0.44 | 3 | -0.120 |
| blend: session mean + short-backtest prior | +0.14 [-0.09, +0.36] | +0.24 [-0.04, +0.51] | +0.19 [-0.02, +0.39] | +0.19 [-0.07, +0.45] | 0.44 | 4 | -0.060 |

## Check: 20 sessions (61 setups), panel later avg −0.136

| score | ρ later avg R/trade | Δ vs C3-BAR2 | ρ later R/session | Δ vs C3-BAR2 | AUC (later w/o best day > 0) | top-10 overlap | top-10 later avg R |
|---|---|---|---|---|---|---|---|
| total R (= R/session at fixed S) | +0.00 [-0.25, +0.23] | +0.14 [+0.01, +0.29] | +0.29 [+0.01, +0.52] | +0.29 [+0.15, +0.45] | 0.70 | 1 | -0.193 |
| avg R per trade | -0.14 [-0.38, +0.13] | +0.01 [-0.06, +0.07] | -0.08 [-0.33, +0.19] | -0.07 [-0.16, -0.00] | 0.56 | 1 | -0.193 |
| session mean (per-session avg R) | +0.12 [-0.12, +0.34] | +0.26 [+0.02, +0.50] | +0.24 [+0.00, +0.44] | +0.24 [-0.00, +0.48] | 0.77 | 2 | -0.105 |
| median session R | +0.15 [-0.09, +0.37] | +0.29 [+0.08, +0.50] | +0.39 [+0.14, +0.59] | +0.38 [+0.17, +0.59] | 0.81 | 3 | -0.062 |
| % green sessions (metric only) | +0.03 [-0.22, +0.25] | +0.17 [-0.08, +0.43] | +0.24 [-0.02, +0.47] | +0.24 [-0.01, +0.49] | 0.74 | 2 | -0.102 |
| avg R w/o best day | -0.06 [-0.32, +0.20] | +0.08 [-0.07, +0.24] | -0.14 [-0.38, +0.13] | -0.13 [-0.29, +0.03] | 0.58 | 1 | -0.155 |
| avg R w/o top 2 days | -0.02 [-0.29, +0.24] | +0.12 [-0.07, +0.30] | -0.19 [-0.43, +0.09] | -0.18 [-0.37, +0.01] | 0.56 | 1 | -0.173 |
| day t | +0.11 [-0.14, +0.34] | +0.24 [+0.00, +0.48] | +0.33 [+0.09, +0.52] | +0.33 [+0.10, +0.55] | 0.78 | 2 | -0.105 |
| trimmed session mean | +0.08 [-0.16, +0.31] | +0.22 [+0.06, +0.39] | +0.35 [+0.09, +0.57] | +0.35 [+0.19, +0.52] | 0.79 | 2 | -0.162 |
| session-mean lower bound | +0.15 [-0.12, +0.37] | +0.29 [+0.00, +0.55] | +0.07 [-0.16, +0.29] | +0.08 [-0.22, +0.35] | 0.70 | 3 | -0.042 |
| shrunk session mean tau=0.03 | +0.06 [-0.19, +0.29] | +0.20 [-0.06, +0.45] | +0.17 [-0.12, +0.43] | +0.16 [-0.13, +0.45] | 0.64 | 1 | -0.198 |
| shrunk session mean tau=0.05 | +0.09 [-0.15, +0.33] | +0.23 [-0.01, +0.47] | +0.19 [-0.06, +0.43] | +0.19 [-0.06, +0.45] | 0.69 | 2 | -0.165 |
| shrunk session mean tau=0.08 | +0.13 [-0.12, +0.35] | +0.27 [+0.03, +0.50] | +0.21 [-0.04, +0.44] | +0.21 [-0.04, +0.46] | 0.76 | 2 | -0.118 |
| shrunk session mean tau=0.12 | +0.14 [-0.10, +0.36] | +0.28 [+0.04, +0.52] | +0.23 [-0.02, +0.44] | +0.23 [-0.02, +0.47] | 0.78 | 3 | -0.029 |
| shrunk session mean tau=0.2 | +0.15 [-0.10, +0.37] | +0.29 [+0.05, +0.52] | +0.24 [-0.00, +0.44] | +0.24 [-0.00, +0.48] | 0.78 | 3 | -0.049 |
| shrunk session mean, tau by 5-fold CV | +0.09 [-0.15, +0.30] | +0.23 [-0.02, +0.47] | +0.17 [-0.08, +0.38] | +0.17 [-0.09, +0.42] | 0.77 | 3 | +0.004 |
| C3-BAR2 shrunk (baseline) | -0.14 [-0.39, +0.11] | +0.00 [+0.00, +0.00] | -0.01 [-0.27, +0.25] | +0.00 [+0.00, +0.00] | 0.58 | 1 | -0.196 |
| composite_1219 winner (baseline) | +0.20 [-0.05, +0.43] | +0.34 [+0.11, +0.59] | +0.31 [+0.03, +0.55] | +0.31 [+0.07, +0.57] | 0.69 | 3 | -0.011 |
| blend: session mean + short-backtest prior | +0.30 [+0.05, +0.52] | +0.44 [+0.18, +0.70] | +0.39 [+0.13, +0.60] | +0.39 [+0.12, +0.67] | 0.79 | 5 | +0.084 |

## Accuracy by trade minimum (minimum applied to the first 15 sessions)

| minimum | panel setups (share) | current setups qualifying (of 35 with ≥ 15 sessions) | blend ρ later avg R/trade | trimmed session mean ρ later avg R/trade | C3-BAR2 ρ later avg R/trade | blend ρ later R/session | trimmed ρ later R/session | C3-BAR2 ρ later R/session |
|---|---|---|---|---|---|---|---|---|
| none | 84 (100%) | 35 | +0.14 [-0.10, +0.36] | +0.04 [-0.20, +0.28] | -0.10 [-0.35, +0.15] | +0.19 [-0.04, +0.40] | +0.37 [+0.14, +0.58] | -0.00 [-0.23, +0.25] |
| >=20 trades | 84 (100%) | 34 | +0.14 [-0.10, +0.36] | +0.04 [-0.18, +0.28] | -0.10 [-0.33, +0.14] | +0.19 [-0.03, +0.40] | +0.37 [+0.15, +0.57] | -0.00 [-0.22, +0.22] |
| >=30 trades | 80 (95%) | 34 | +0.13 [-0.12, +0.36] | +0.00 [-0.23, +0.23] | -0.14 [-0.38, +0.11] | +0.22 [-0.02, +0.43] | +0.35 [+0.12, +0.56] | -0.04 [-0.27, +0.20] |
| >=45 trades | 69 (82%) | 30 | +0.20 [-0.05, +0.45] | +0.09 [-0.16, +0.34] | -0.09 [-0.35, +0.19] | +0.30 [+0.07, +0.52] | +0.33 [+0.08, +0.57] | -0.09 [-0.34, +0.18] |
| >=60 trades | 61 (73%) | 23 | +0.30 [+0.02, +0.55] | +0.04 [-0.23, +0.32] | -0.13 [-0.42, +0.18] | +0.38 [+0.11, +0.62] | +0.31 [+0.05, +0.57] | -0.11 [-0.37, +0.17] |
| >=90 trades | 40 (48%) | 16 | +0.20 [-0.18, +0.52] | +0.08 [-0.27, +0.42] | +0.00 [-0.38, +0.38] | +0.43 [+0.10, +0.70] | +0.43 [+0.12, +0.67] | -0.04 [-0.39, +0.32] |
| >=120 trades | 35 (42%) | 11 | +0.06 [-0.34, +0.45] | -0.01 [-0.37, +0.34] | +0.00 [-0.42, +0.38] | +0.31 [-0.07, +0.67] | +0.40 [+0.06, +0.67] | -0.05 [-0.44, +0.33] |
| >=2/session | 80 (95%) | 31 | +0.13 [-0.10, +0.36] | +0.00 [-0.22, +0.23] | -0.14 [-0.37, +0.10] | +0.22 [-0.00, +0.43] | +0.35 [+0.13, +0.56] | -0.04 [-0.26, +0.19] |
| >=3/session | 69 (82%) | 23 | +0.20 [-0.06, +0.44] | +0.09 [-0.17, +0.34] | -0.09 [-0.35, +0.18] | +0.30 [+0.05, +0.52] | +0.33 [+0.08, +0.56] | -0.09 [-0.33, +0.16] |

At 20 sessions (same columns):

| minimum | panel setups (share) | current setups qualifying (of 35 with ≥ 15 sessions) | blend ρ later avg R/trade | trimmed session mean ρ later avg R/trade | C3-BAR2 ρ later avg R/trade | blend ρ later R/session | trimmed ρ later R/session | C3-BAR2 ρ later R/session |
|---|---|---|---|---|---|---|---|---|
| none | 61 (100%) | – | +0.30 [+0.07, +0.51] | +0.08 [-0.16, +0.32] | -0.14 [-0.38, +0.12] | +0.39 [+0.16, +0.59] | +0.35 [+0.09, +0.57] | -0.01 [-0.27, +0.27] |
| >=20 trades | 61 (100%) | – | +0.30 [+0.07, +0.52] | +0.08 [-0.16, +0.31] | -0.14 [-0.38, +0.10] | +0.39 [+0.16, +0.60] | +0.35 [+0.10, +0.57] | -0.01 [-0.26, +0.24] |
| >=30 trades | 61 (100%) | – | +0.30 [+0.06, +0.52] | +0.08 [-0.16, +0.32] | -0.14 [-0.38, +0.10] | +0.39 [+0.15, +0.59] | +0.35 [+0.10, +0.57] | -0.01 [-0.26, +0.25] |
| >=45 trades | 58 (95%) | – | +0.31 [+0.05, +0.53] | +0.08 [-0.17, +0.31] | -0.15 [-0.38, +0.11] | +0.40 [+0.15, +0.61] | +0.34 [+0.09, +0.57] | -0.03 [-0.27, +0.26] |
| >=60 trades | 54 (89%) | – | +0.29 [+0.01, +0.53] | +0.03 [-0.22, +0.28] | -0.20 [-0.44, +0.07] | +0.43 [+0.17, +0.63] | +0.33 [+0.05, +0.56] | -0.05 [-0.31, +0.23] |
| >=90 trades | 46 (75%) | – | +0.26 [-0.06, +0.54] | -0.05 [-0.31, +0.22] | -0.27 [-0.52, +0.02] | +0.47 [+0.19, +0.69] | +0.26 [-0.02, +0.52] | -0.13 [-0.39, +0.17] |
| >=120 trades | 36 (59%) | – | +0.14 [-0.20, +0.45] | +0.01 [-0.30, +0.31] | -0.20 [-0.52, +0.15] | +0.42 [+0.10, +0.67] | +0.30 [-0.01, +0.57] | -0.10 [-0.44, +0.26] |
| >=2/session | 60 (98%) | – | +0.31 [+0.07, +0.53] | +0.06 [-0.18, +0.29] | -0.17 [-0.41, +0.09] | +0.40 [+0.16, +0.61] | +0.35 [+0.09, +0.57] | -0.02 [-0.27, +0.25] |
| >=3/session | 54 (89%) | – | +0.29 [+0.02, +0.53] | +0.03 [-0.21, +0.28] | -0.20 [-0.44, +0.07] | +0.43 [+0.18, +0.63] | +0.33 [+0.07, +0.55] | -0.05 [-0.31, +0.24] |

## Top 10 current setups, >= 15 sessions and >= 60 trades, by the blend score (display only)
Full list (23 setups) in current_rank.csv; the >= 20-trade list (34 setups) in current_rank_ge20.csv, both with the rank
under the trimmed session mean and under C3-BAR2. Whole live record to 12-18; "1 day" = best day ≥ 50% of total R; a blank
best-day share means total R ≤ 0.

| # | setup | account | sessions | trades | total R | avg R | w/o best day | best-day share | day t | w/o top 2 | blend | rank: trimmed / C3-BAR2 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | Testing G | 17 | 395 | +47.7 | +0.121 | +0.072 | 46% | 1.81 | +0.054 | -0.024 | 1 / 3 |
| 2 | ST6-volspikeup-short-mid-t1s1-FD | Testing C | 18 | 69 | -5.9 | -0.085 | -0.148 |  | 1.03 | -0.196 | -0.071 | 19 / 20 |
| 3 | RW6-ns2-up3-short-FD | Testing C | 42 | 337 | +28.7 | +0.085 | -0.036 | 133% **1 day** | 0.61 | -0.089 | -0.076 | 8 / 4 |
| 4 | NM-ETF-late-dip-di-long | Testing H | 26 | 67 | -1.2 | -0.018 | -0.070 |  | 2.25 | -0.097 | -0.078 | 7 / 17 |
| 5 | GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short | Testing F | 25 | 267 | +23.0 | +0.086 | +0.046 | 51% **1 day** | 0.32 | +0.003 | -0.079 | 3 / 5 |
| 6 | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4 | Testing D | 16 | 101 | +9.6 | +0.095 | +0.016 | 86% **1 day** | 0.51 | -0.070 | -0.082 | 5 / 9 |
| 7 | GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short | Testing F | 16 | 108 | -10.3 | -0.096 | -0.312 |  | -1.04 | -0.423 | -0.088 | 23 / 21 |
| 8 | ULT-05-withgap-cont-long | Testing H | 17 | 649 | -20.3 | -0.031 | -0.053 |  | 0.03 | -0.070 | -0.094 | 20 / 13 |
| 9 | RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | Testing H | 48 | 347 | +21.6 | +0.062 | +0.009 | 87% **1 day** | 0.20 | -0.021 | -0.101 | 6 / 7 |
| 10 | NM-MF3-qqqdn-gapdn-FD | Testing A | 23 | 117 | +6.7 | +0.057 | -0.045 | 167% **1 day** | -0.77 | -0.108 | -0.101 | 13 / 11 |

Read with care: the blend lifts short setups whose 2-year backtest was good, so ST6-volspikeup (−5.9R live) and
GEN-261022-07 (−10.3R live) rank high on their backtest, not their live record. Only GEN-261029-06 is near the top under
all three rankings. Nothing here is a promotion call (promotion hold still on; C3-BAR2 / path-to-live gates unchanged).

## Caveats
- **Survivorship:** the panel is setups that lasted 20+ sessions (15 + 5). The foot race, FOOTRACE-EXIT and RETIRE-R3
  removed weaker setups earlier, so the panel is a pre-filtered, mostly negative group (later avg −0.13R; only 8 of 84
  later positive w/o best day). Rare / low-rep setups are hardly represented.
- **One quarter, ~10 weeks:** outcome windows are short (median 12 later sessions at 15, 9 at 20; range 5-33) and fall in different calendar weeks
  for different setups; market regime is not controlled.
- **Rule changes inside the window** (records straddle them): LR8 cost basis 11-12 (re-costed here, one basis),
  BRAKE-BURST 11-23, ARENA-U2 12-02 (one rulebook, uniform 1R = 0.125%, −2R per-setup daily stop everywhere, truncating
  some later days), HALT-SCALE 12-03, 12-15 / 12-17 account moves (GENMOVE-1214, ROT-B6, GEN-BATCH-10, ST1-REVIVE,
  WBDEPLOY-1216). Trade R is unaffected by sizing; the −2R stop changes later-day shapes after 12-02.
- **Multiple comparisons:** 19 scores × 9 minimums × 2 ages; the best cell is partly luck. The blend is the composite_1219
  winner's form, so it is not independent of that study.
- **Leakage:** many -FD setups were designed with the same 2-year backtest the blend uses (flagged in composite_1219).
- **Rules this would touch (none changed):** C3-BAR2 (≥ 15 active days, W1-BAR ≥ 30 trades, shrunk n/(n+150) score —
  slightly backwards here as a ranker); FOOTRACE-EXIT (≥ 15 days AND ≥ 30 trades); GY foot race nightly ranking (shrunk
  total R + avg R w/o best day); REPS2-LANE / owner: no new leaderboard columns — a ranking would be its own display page,
  not a leaderboard column.

## Files
PREREG.md; score.py (scoring, panels, trade minimums); current_and_charts.py (current list, coverage, volume check,
charts); scores_S15.csv, scores_S20.csv, scores_S15-later3.csv; by_trade_min_all.csv; panel_S15.csv, panel_S20.csv,
panel_S15-later3.csv; current_rank.csv, current_rank_ge20.csv, current_coverage_by_trade_min.csv;
volume_check_posthoc.csv; summary.json; accuracy_by_score.png; accuracy_by_trade_min.png.
Rerun: `python research/rank15_1220/score.py --live <factory_1218 live_trades.parquet> --features <prelive/features.csv>
--status <rookie_1219 status.json> --out research/rank15_1220`, then current_and_charts.py with the same arguments.
