# FT2 shared dataset — "call it at session 15 / 20, check it at session 33" (built 2026-12-20)

*Educational only — not financial advice. Research only: no config / rule / setup change, no orders, no PRs.*
Source names per docs/GLOSSARY.md (Live, Shadow, Session replay, 2-year backtest, 2-year replay). R = LR8 R per trade after
costs (`mcf.costs.cost_r_lr8`; journals never rewritten). Locked block 2024-11-01..2025-02-28: never read (no source
here touches it; the point-in-time backtest/replay columns were built with it excluded).

## The question (owner, 12-20)
For ANY setup — good or bad — after its first **k = 15 or 20 live sessions** (plus its backtests and any Session replay /
shadow up to that point), call what its **next sessions up to 33 (and 35)** will look like:
**REMOVE / CONTINUE / LEVERAGE**. Score how often the call is right, and how close the predicted avg R is.

## Plain-words summary of the panel
- Setups with **>= 33 live sessions: 16** (TRAIN 10 / TEST 6). With **>= 35: 9** (TRAIN 7 / TEST 2). Robustness panel
  **>= 28: 36** (TRAIN 21 / TEST 15; future window = sessions k+1..28).
- Tier counts on the future record (all setups in the panel, TRAIN + TEST):

| call made at | future window | REMOVE | CONTINUE | LEVERAGE |
|---|---|---|---|---|
| session 15 | 16..33 (16 setups) | 12 | 4 | **0 (empty)** |
| session 20 | 21..33 (16) | 14 | 1 | 1 |
| session 15 | 16..35 (9) | 7 | 2 | **0 (empty)** |
| session 20 | 21..35 (9) | 8 | 0 | 1 |
| session 15 | 16..28 (36) | 28 | 3 | 5 |
| session 20 | 21..28 (36) | 26 | 4 | 6 |
| (secondary) full 1..33 | contains the inputs | 13 | 3 | 0 |

  **LEVERAGE is empty or near-empty on the 33/35 panels** — no setup old enough to have 33 sessions earned a LEVERAGE
  future record. The definitions are kept anyway (pre-registered); the 28 panel has a few.
- **Replay / shadow cannot help these setups yet.** Session replay (as-live cache) and shadow start 2026-11-17. The
  setups old enough for a 33-session label reached their 15th session between 10-28 and 11-18, so only **1 of 16** has
  any Session replay or shadow on or before session 15 (2 / 3 of 16 by session 20). What CAN be used at k: early live
  record, 2-year backtest rerun (12 of 16), 2-year replay sample (14 of 16), older backtest list (10), parent record (7).
  The first setups with replay inside their first 15 sessions (19 setups started >= 11-17 already have >= 15 sessions)
  reach 33 sessions around early-to-mid January at the earliest.
- **Survivor caveat:** the panel is setups that lasted 33 sessions. Setups archived/retired earlier never reach the
  panel, so it is not "every new setup"; their records follow them into Graveyard, which keeps most bad setups in.

## Comparison bars (stated in plain words; scored on TRAIN here, TEST locked)
- **B1 "record so far"**: take the first k sessions and apply the same tier thresholds.
- **B2 "most common tier"**: call every setup the most common TRAIN tier (REMOVE in every panel) and predict the TRAIN
  median future avg R.
- **B3 "today's C3-BAR2 shrunk score"**: n/(n+150)·avg + 150/(n+150)·(−0.10) on the first k sessions, cut with the same
  thresholds (<= −0.05 REMOVE; > +0.03 and avg > 0 LEVERAGE; else CONTINUE).

TRAIN (10 setups, >= 33 panel), future record:

| bar | call at | right calls | hit rate | right when truly REMOVE | right when truly CONTINUE | avg R error (MAE) | rank corr |
|---|---|---|---|---|---|---|---|
| B1 record so far | 15 | 6/10 | 60% | 6/7 | 0/3 | 0.200 | −0.20 |
| B2 most common tier | 15 | 7/10 | 70% | 7/7 | 0/3 | 0.098 | n/a |
| B3 shrunk score | 15 | 6/10 | 60% | 6/7 | 0/3 | 0.134 | −0.22 |
| B1 record so far | 20 | 6/10 | 60% | 6/8 | 0/1 (LEV 0/1) | 0.245 | −0.44 |
| B2 most common tier | 20 | 8/10 | 80% | 8/8 | 0/1 (LEV 0/1) | 0.111 | n/a |
| B3 shrunk score | 20 | 6/10 | 60% | 6/8 | 0/1 (LEV 0/1) | 0.170 | −0.48 |

Plain words: on TRAIN, "just call everything REMOVE" is right 70-80% of the time, and the record so far is right only
60% and ranks the future slightly *backwards* (negative rank corr, CIs span zero). That is the bar a new method has to
beat — and it has to get CONTINUE / LEVERAGE setups right, not only REMOVE ones. Full table with 28 / 35 panels and
bootstrap CIs: `baselines_train.csv` (future) and `baselines_train_full.csv` (full 1..W record, secondary).

## Files
| file | what |
|---|---|
| `inputs_k15.csv`, `inputs_k20.csv` | one row per setup with >= k live sessions (129 / 84 rows; panel flags `panel28/33/35`, `split`). NO labels. Columns below |
| `labels_train.csv` | TRAIN labels for every setup with >= 28 sessions (columns below) |
| `split.csv` | setup, group, split, panel28/33/35 for all 294 setups |
| `live_lots_open_k15/k20.parquet` | live lots (run 1). TRAIN groups: full record to 12-18. TEST groups: each setup cut at its own k-th live session (members with < k sessions: at the group's earliest TEST k-date) |
| `shadow_lots_open_k15/k20.parquet` | shadow lots (run 3, fills B), same cut |
| `replay_lots_open_k15/k20.parquet` | Session replay lots (rruns/aslive: calibrated params_v2, as traded per account, 9 accounts, Graveyard not replayed, 11-17..12-18; LR8 on replay fills; identical signals once), same cut |
| `baselines_train.csv`, `baselines_train_full.csv` | B1/B2/B3 scored on TRAIN |
| `summary.json` | counts |
| `scripts/build.py`, `scripts/score.py` | builder; scorer (use it — same metrics for every approach) |
| `LOCKED/` | **approach agents never open**: labels_test.csv, full lots, baselines_test*.csv. Scored once by the synthesis agent |

## inputs_k{k}.csv columns (all point-in-time at the k-th live session `k_date`)
- `lv_*` = live record over sessions 1..k: n, days, avg, tot, wo_best, wo_top2, day_t, best_share, green, tps, win, mae,
  mfe, gross_avg, cost_r, slip_bps_med, spread_bps_med, target_share, stop_share, cal_days, avg_first_half,
  avg_second_half, avg_last5, day_sd, worst_day_r, best_day_r, n_accounts, share_after_1202 (share of the k sessions
  under ARENA-U2's −2R per-setup stop).
- `rp_*` = Session replay on dates <= k_date (n, days, avg, wo_best, tot, first) and `rp_same_*` = replay vs live on the
  sessions both traded (days, live_n, n, live_avg, avg). `sh_*` / `sh_same_*` = the same for shadow. NaN/0 = no coverage.
- `b1_tier`, `b1_pred_avg`, `b3_shrunk`, `b3_tier`, `b3_pred_avg` = the comparison bars.
- Everything from f96 `features.csv` (point-in-time at live start): identity/design, `pl_*` design + parent-before-start
  + 2-year screen, `bt18_*` 2-year backtest rerun (cut before live), `bt1104_*`, `rp2y_*` 2-year replay sample,
  `prerp_*` pre-admission replay, `preshadow_*`, and early-live `e1..e5_*` (inside the first k sessions, so allowed).
  See f96/shared/README.md for their definitions.
- Not included on purpose: f96 `features_concurrent.csv` (whole-window replay aggregates 11-17..12-18 that run past day k).

## labels columns (TRAIN in labels_train.csv; TEST in LOCKED)
Per k in {15, 20} and W in {28, 33, 35} (filled when the setup has >= W sessions):
`k{k}_w{W}_fut_{n,days,avg,wo_best,tot,wo_top2,day_t,best_share,green,tier}` over sessions k+1..W (the FUTURE record =
the primary target), `k{k}_w{W}_fut_end`; `k{k}_date`. Secondary, clearly labelled: `w{W}_full_*` = sessions 1..W (it
CONTAINS the inputs). Plus side, group, split, live_start, sessions_total, trades_total, panel28/33/35.
`wo_best` = avg R per trade without the best session (`robust.wo_top_days(k=1)`).

## Tiers (pre-registered, owner 12-20, on the future record)
- **REMOVE**: avg R w/o best day <= −0.05
- **LEVERAGE**: avg R w/o best day > +0.03 AND avg R > 0
- **CONTINUE**: everything else

## Split (fixed seed 20261220)
Groups = twins/copies together (f96 rule: GEN-<date>-<nn>; otherwise name with -WB<n>/-FD/-RQa/-R2A/-lowvol stripped,
first token; RW6G1->RW6, NS3V1->NS3, RW3S->RW3; heat_fade_*/exhaustion_short = heat). Stage 1: groups with a >= 33
setup, stratum = majority side x majority k15->33 tier (tie -> rarer tier); within a stratum, groups that were already
held out in F96 go first, then seeded-random; add while <= 35%·n + 0.5, then a largest-remainder top-up to round(35%·16)
= 6. Stage 2: same over the remaining groups with a 28-32 setup (k15->28 tier). Everything else TRAIN.
TEST groups: **heat, L3, MF3, NS2, NS5, RW5, ST4, ST7** (>= 33 TEST: 6 setups, 5 short / 1 long).
Caveats: with 6 TEST setups, tier stratification is coarse (TEST has one CONTINUE at k15->33); related mechanisms with
different prefixes (MF1/MF3/MF4/MF5 "flowsell", RW1/RW7 gap-down bounce) can sit on opposite sides; all setups share the
same calendar, so TRAIN futures and TEST futures cover the same market days (a regime signal can leak through dates).

## Rule changes inside the windows (affect labels)
LR8 cost basis from 11-12 (all R here re-costed to LR8, one basis); BRAKE-BURST 11-23; **ARENA-U2 12-02** (−2R per-setup
daily stop everywhere, 1R = 0.125% of equity); HALT-SCALE 12-03; account moves 12-15 / 12-17. Most future windows
(sessions 16..33) straddle 12-02, so the future record runs under a tighter per-setup stop than the first 15 sessions.

## Rebuild
`git worktree add --detach <ft2>/wt_code origin/claude/intraday-trading-system-witis4` (code at 1d9d15f806), then
`python ft2/shared/scripts/build.py` (reads f96/shared and rruns/aslive), then score baselines with scripts/score.py.
The worktree was removed after the build.
