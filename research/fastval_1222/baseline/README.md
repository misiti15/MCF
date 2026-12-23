# FASTVAL baseline: 24 live setups that every fast-evaluation method is scored against

*Educational only — not financial advice. Research only: no order, config, setup or exit was touched. Locked block
2024-11-01..2025-02-28 never read. Built 2026-12-22 from the 10 account journals (snapshot taken 12-22 15:46 ET, cut at
session 2026-12-21).*

## What is where

| file | what |
|---|---|
| `setups.csv` | the 24 baseline setups: sessions, trades, avg R, avg R w/o best day, best-day share, side, family, accounts, coverage of the replay window, `split` |
| `split.json` | 16 CALIBRATION / 8 HOLD-OUT setups (seed 20261222, rule written inside). **Never tune, fit or select on the hold-out.** Score it once per method, after your PREREG.md |
| `live_trades.parquet` (+ `.csv.gz`) | every closed live lot of the 24 (journal run 1, all accounts incl. Graveyard, 2026-10-06..12-21; 7,875 lots): setup, symbol, side, date, signal_time, entry_time, entry, stop, target, exit_time, exit, exit_reason, `r` (R after costs, one LR8 basis via `mcf.costs.with_cost_r`), cost_r (raw − r), r_raw, shares, pnl, pnl_adj, mae_r, mfe_r, slip_bps, account. Times are UTC strings |
| `live_signals.parquet` | every live signal of the 24 (run 1; submitted / skipped / rejected + reason; 32,268 rows) |
| `_all_live.parquet` | all live lots of ALL setups (46,547), same columns, for context only |
| `score_method.py` | **the scorer every approach must use** (below) |
| `diag.py` | mismatch diagnostics: missing / extra trades by cause, matched-pair R gap by part |
| `tools/` | today's tools scored: `*_scores.json`, predictions (`replay_aslive_pred.parquet`, `shadow_pred.parquet`), covers, `mismatch_causes_calibration.json`, `matched_gap_by_exit.json`, `live_noise_ceiling.json`, `bt2y_scores.json` |
| `scripts/` | how each file was built (`build_live.py`, `pick.py`, `split.py`, `write_baseline.py`, `tool_*.py`, `run_diag.py`, `gap_by_exit.py`, `noise_ceiling.py`) |
| `CURRENT_TOOLS.md` | today's tools against the viability bar + where mismatches come from |
| `_code/`, `_res/` | read-only copies (git archive) of `mcf/`, `config/` (code branch) and the research files used |

## How the 24 were picked (configurations: 1 pick rule, 1 split rule)
All setups with >= 15 live sessions (130), ranked by percentile(sessions) + percentile(live trades), good and bad alike;
greedy with family caps (RW 4, CWT14 4, MF 3, GEN 3, L3 2, ST 2, NS 2, others 1) and one member per parent (no
parent + -FD / -WB twin pair), then filled to 24 without caps. Required: >= 6 non-Graveyard live sessions and >= 20
non-Graveyard live lots inside 11-17..12-17, so today's Session replay and Shadow can be measured on every one (this
excludes setups whose recent life is all in the Graveyard: CWT14-failbrk-orl-p05-long, heat_fade_*, CWT12-coil-k4-long,
LIQ-*, ...). Result: 9 long / 15 short, 9 with live avg R > 0, 18-49 sessions, 42-1,356 lots.

| setup | split | side | family | sessions | trades | avg R | w/o best day | accounts |
|---|---|---|---|---|---|---|---|---|
| RW3-gapdn-rsi5pop-flowsell-short-FD | calibration | short | RW | 49 | 368 | +0.066 | +0.002 | primary,testing |
| RW7-gapdn-bounce-early-short-FD | calibration | short | RW | 48 | 1356 | -0.033 | -0.066 | testing,testingf |
| L3-gap-slope-fromopen-FD | calibration | short | L3 | 46 | 620 | +0.038 | -0.015 | primary,testing |
| RW6-ns2-up3-short-FD | calibration | short | RW | 43 | 340 | +0.088 | -0.031 | graveyard,livelab,testing |
| MF3-open-flowsell-rsi5hi | calibration | short | MF | 34 | 176 | -0.076 | -0.114 | livelab,primary,testing |
| L3-gap-slope-rsi5hi-FD | calibration | short | L3 | 33 | 590 | -0.346 | -0.393 | graveyard,primary,testing,testing2 |
| ST7-rsi50dn-long-pm-t1s1-FD | calibration | long | ST | 33 | 87 | -0.120 | -0.173 | primary,testing,testing2 |
| MF4-h40-open-flowsell | calibration | short | MF | 30 | 203 | -0.255 | -0.332 | graveyard,primary,testing,testing2 |
| NM-AR-AM-gapdown-capitulation-long | calibration | long | NM | 29 | 157 | -0.212 | -0.317 | graveyard,testing2 |
| NS5-sma50-flush-oversold-long | calibration | long | NS | 29 | 87 | -0.031 | -0.098 | graveyard,primary,testing |
| GEN-261019-10-FlowShiftge0p42-SMA50dge1p7-PM-BRoplt0p5-t1s1-short | calibration | short | GEN | 26 | 278 | +0.079 | +0.040 | gen,testingf |
| CWT09-gapdn-vwaploss-g10-short | calibration | short | CWT09 | 24 | 48 | +0.120 | -0.025 | livelab,testing,testing2 |
| CWT05-flush-m05-v5-long | calibration | long | CWT05 | 24 | 42 | -0.020 | -0.060 | explore1,primary,testing,testing2 |
| CWT14-failbrk-pdl-p10-lowvol-long-WB3 | calibration | long | CWT14 | 23 | 316 | -0.090 | -0.161 | graveyard,primary,testingf |
| ULT-05-withgap-cont-long | calibration | long | ULT | 18 | 662 | -0.032 | -0.054 | primary,testinge |
| GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short | calibration | short | GEN | 18 | 407 | +0.108 | +0.060 | gen,testing,testingd |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | **holdout** | short | RW | 49 | 355 | +0.064 | +0.012 | primary,testing |
| RW1-gapdn-bounce-flowsell-short-FD | **holdout** | short | RW | 38 | 373 | -0.143 | -0.175 | graveyard,testing,testing2 |
| ST4-emadn-long-am-t1s05-FD | **holdout** | long | ST | 34 | 105 | -0.302 | -0.408 | explore1,graveyard,testing |
| NS4-pm-vwap-reclaim-oversold-short | **holdout** | short | NS | 28 | 86 | -0.020 | -0.092 | primary,testing2,testingd |
| L3-gap-slope-lowdist-FD | **holdout** | short | L3 | 27 | 334 | -0.370 | -0.469 | graveyard,primary,testing |
| CWT14-failbrk-orl-p10-long-WB5 | **holdout** | long | CWT14 | 21 | 448 | +0.016 | -0.004 | testingd |
| GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long | **holdout** | long | GEN | 20 | 365 | +0.205 | +0.008 | gen,testingd |
| MF2-open-rsimidhi-flowsell-FD-WB3 | **holdout** | short | MF | 18 | 72 | -0.254 | -0.572 | graveyard,primary,testing2 |

Calibration: 16 setups, 5,737 lots, 6 long. Hold-out: 8 setups, 2,138 lots, 3 long, 3 with avg R > 0, one per family.

Rule changes inside the live window (they shape the live record; a faithful method models them or scores where they do
not bind): 10-20 per-setup −2R latch (Primary only), 10-30 cost filter 0.15R (testing), 11-12 LR8 costs (re-costed
here, one basis), 11-17 SPYEXIT / TSZ1 half-size testing lots (R comparable), 11-20 burst brake everywhere, **12-02 ARENA
U2** (−2R per-setup latch on closed R in every account, 400 slots, −20R account halt, SHOCK-V, cost filter 0.15R).
Graveyard runs KILL-FLAT / foot-race benching. Setups moved between accounts (column `accounts`).

## How to score a method (must use `score_method.py`)

```python
import sys; sys.path.insert(0, "<this folder>")
import score_method as SM
m = SM.score(pred_df, cover=cover_df, which="calibration", scope="all",
             seconds_per_setup_session=<your measured wall seconds per setup per session>)
# pred_df: setup, symbol, entry_time (tz-aware, or naive = New York), r (R after LR8 costs or harsher) [+ account]
# cover_df: the sessions you simulated: column date (+ account if you simulated per account)
# which: "calibration" while building; "holdout" ONCE after PREREG; scope: "all" and "clean" (see below)
m_level = SM.score_setup_level(per_setup_df)   # methods that only give a per-setup avg R (setup, avg_r)
tab, parts, rows = __import__("diag").diagnose(pred_df, pred_signals_df_or_None, cover_df, which="calibration")
```

Metrics returned: live_trades, pred_trades, matched, **match** (matched / live), **extra** (unmatched pred / live),
**r_bias** (mean pred − live R on matched pairs, session-clustered 95% CI), trade_r_corr, level_bias_trade_weighted,
**setup_pearson / setup_spearman / setup_sign_agree** (per-setup avg R over ALL trades in scope, setups with >= 10 live
and >= 10 pred lots), setup_mean_abs_err, setup_level_bias, per_setup rows, and `bars`:

- **B1** match >= 95% (same setup + symbol + session, entry within 2 min, one-to-one, nearest first) and extra <= 2%
- **B2** |r_bias| <= 0.01R and not significantly optimistic (CI lower bound <= 0)
- **B3** setup_pearson >= 0.90 and setup_sign_agree >= 90%
- **B4** seconds_per_setup_session × 60 <= 3,600 (a new setup over 60 past sessions in <= 1 h here)

`scope="clean"` drops setup-days where live skipped that setup for an ACCOUNT-RESOURCE reason (−2R latch incl. open
marks, account halt, burst brake, max positions / lot cap, twin / opposite side / already in symbol, rejects); 55-60% of
live lots sit on such setup-days, so "clean" is the fair first test for a method that does not model the account book;
"all" is the full test. Shortability (ETB), spread / quote, cost filter and size limits are market-state checks a
method is expected to model and are NOT excluded by "clean".

Self-check: `python -I score_method.py` scores live against itself (100% / 0% / 0.000 / 1.00).

## A ceiling every approach must know (tools/live_noise_ceiling.json)
Live does not predict ITSELF on other sessions: on the 16 calibration setups, avg R on odd vs even sessions Pearson
**+0.18** (sign agree 50%), first half vs second half **−0.12** (57%). Median day-clustered SE of a setup's live avg R =
**0.117R** against a 0.135R spread between setups. So B3 (0.9) is reachable only as **same-session fidelity**; no
method can reach it by predicting a different window. The value of a fast method is many more faithful sessions per
setup (SE ≈ 0.6 / √active days: 60 sessions ≈ 0.08R), not foresight. Prior study agrees (research/factory_1218,
shadow_seq: split-half reliability ≈ 0; first-30-trade records do not rank later live).

Educational only — not financial advice.
