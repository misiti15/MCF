Educational only — not financial advice

# KH-08 Move-rich days — BUILD (session table; nothing scored)

Research only. Built 2026-12-31 during market hours from stored bar packs. **0 Alpaca requests, 0 MarcoFlow
requests, 0 Live journal reads, 0 forecast configurations run, 0 feature-vs-target statistics.** The only outcome
numbers in this file are the target distribution on DEV and purge sessions (allowed by the task). **No HOLDOUT
target value or summary is printed anywhere** (PREREG 10.1).

Source label of every number: **2-year history bars + Live session bars (bar-built counts)**; DEV is 100% 2-year
tier, the HOLDOUT is 88 2-year tier + 53 Live tier sessions.

## 1. What was built, in 10 lines

1. `build/sessions.csv`: **426 rows, 100 columns, one row per good session** 2025-04-07..2026-12-23.
2. Rows per split: **DEV 280** (DEV-fit 100, DEV-innerpurge 5, DEV-score 175), **PURGE 5**, **HOLDOUT 141** (88 + 53). Matches PREREG section 3 exactly.
3. HOLDOUT rows carry every 09:50 fact but their 24 target / description columns and 16 lag columns are **blank**; those 40 columns for the 141 HOLDOUT rows are in `build/holdout_targets.csv` (not to be opened before `FROZEN.md`).
4. **T2 was built (not the T2b fallback):** the SPY-removed move on 1-minute closes, for every eligible common stock, from a second pass over the packs.
5. **VIXY is kept:** usable first-20-minute bars on 426 of 426 sessions (rule: >= 95%). Model inputs = 34.
6. Thresholds (DEV-fit only, `build/thresholds.json`): **X1 = 0.86 ATR, X2 = 0.76 ATR, X3 = 4.19%, X_or = 0.86 ATR, X_or (common) = 0.82 ATR**.
7. Name-level table behind it: 472,227 eligible name-sessions, the same row count as KH-04 (same reduce, same code).
8. Feature coverage: every one of the 37 fact columns is non-missing on all 426 rows; every lag is non-missing on all 426 rows.
9. Look-ahead test: 4 packs re-downloaded, every bar from 09:50 on removed, all 26 bar-built session facts rebuilt: 0 differences. Name-level T1 / T2 / % moves recomputed with separate loop code on 20 name-days: max difference 2e-16.
10. Scratch 0.79 GB (under 2 GB, untracked, no raw pack left). Pack downloads: 457 (pass 1) + 431 (pass 2) + 4 (checks), all GitHub release assets.

## 2. Files

| file | what | in git |
|---|---|---|
| `build/sessions.csv` | the session table (analysts' view; HOLDOUT targets and lags blank) | yes (228 KB) |
| `build/holdout_targets.csv` | 141 HOLDOUT rows x the 40 hidden columns | yes (39 KB); **holdout script only** |
| `build/thresholds.json` | X1, X2, X3, X_or, X_or_common and the median fit count at each | yes |
| `build/columns.json` | column groups (ident, targets, lags, 09:50 facts, aux, hidden) | yes |
| `build/check_build.json` | every check below | yes |
| `code/build_kh08.py` | builder (stages list / reduce / universe / resid / table) | yes |
| `code/load_kh08.py` | loader + `model_inputs(target, vixy)` | yes |
| `code/check_build.py` | checks | yes |
| `scratch/` | reduced packs, `universe_kh08.parquet` (name level), `day_table_full.parquet` | no |

**How to load.**
```python
import sys; sys.path.insert(0, "research/kestrel/runs/2026-12-31-KH-move-rich-days/code")
from load_kh08 import load, model_inputs
d = load()                      # analysts A / B / C: HOLDOUT targets and lags are NaN
X = model_inputs("T1")          # 34 input names; model_inputs("T2") swaps in the common-stock P and A facts
# d = load(holdout=True)        # the ONE holdout script, after FROZEN.md is committed
```
Python note: the machine's Python has no `pyarrow`, `scipy` or `sklearn`. The CSV loader needs only pandas;
analyst B's Poisson / tree models need `scikit-learn` installed in a scratch virtualenv first.

**Re-run** (10 minutes: pass 1 6.5 min in 4 shards, universe 30 s, pass 2 3.5 min, table 10 s, checks 1 min):
```
C=research/kestrel/runs/2026-12-31-KH-move-rich-days/code
python $C/build_kh08.py list
for i in 0 1 2 3; do python $C/build_kh08.py reduce --shard $i/4 & done; wait
python $C/build_kh08.py universe
for i in 0 1 2 3; do python $C/build_kh08.py resid --shard $i/4 & done; wait
python $C/build_kh08.py table && python $C/check_build.py
```

## 3. Sessions

| block (`block8`) | dates | rows | tier |
|---|---|---|---|
| DEV-fit | 2025-04-07..2025-08-29 | 100 | 2y |
| DEV-innerpurge | 2025-09-02..09-08 | 5 | 2y |
| DEV-score | 2025-09-09..2026-05-21 | 175 | 2y |
| PURGE | 2026-05-22..05-29 | 5 | 2y |
| HOLDOUT | 2026-06-01..2026-12-23 | 141 | 88 2y + 53 live |

- `split` = DEV / PURGE / HOLDOUT; `scored` = 1 for DEV-score and HOLDOUT; `shock` = 1 for 2025-04-07..04-11.
- Excluded (no row): half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27; short packs 2026-12-02, 2026-12-15.
- 25 warm-up good sessions (2025-03-03..04-04) have no row. Their bars feed ATR14 / ADV20 / beta history.
- 457 pack sessions read; 16 weekdays have no pack and all 16 are exchange holidays (list in `check_build.json`).
- Locked block rows: 0. Sessions after 2026-12-23: 0 (the builder refuses any pack outside 2025-03-03..2026-12-23).

## 4. Targets exactly as built

**Eligible name-session** (KH-04, unchanged, all known at 09:50): >= 20 prior daily bars, prior close >= $5,
ATR14 / prior close >= 1%, minute-summed ADV20 >= $75M, no >= 50% open-vs-prior-close price break in the last 15
sessions, and >= 15 of the 20 bars 09:30..09:49 present with one in 09:45..09:49. `n_elig` = count that session.

**Move (T1, T3, T4)** = KH-04 `catalogue_raw(m_start=20)`: decision minutes 09:50, 09:55, .., 15:00; decision
price = the name's last 1-minute close before the decision minute (the 09:49 bar's close for 09:50); window = the
name's bars starting at the decision minute up to 89 minutes later, capped at the 15:54 bar, at least 5 bars; up
move = highest high − decision price, down move = decision price − lowest low; best decision point per name and
side. `mv_*_atr` = that / ATR14. `pmv_*` = best move as a fraction of the decision price (own best decision point).

| column | definition as built |
|---|---|
| `N1` (T1, primary) | eligible names with max(`mv_u_atr`, `mv_d_atr`) >= **0.86** |
| `N2` (T2, co-primary) | eligible COMMON stocks (classes.csv `kind` = STOCK, classified, not leveraged / inverse) with max(`adj_u`, `adj_d`) >= **0.76**. adj(t, s) = (ln(P_s / P_t) − beta × ln(SPY_s / SPY_t)) × P_t / ATR14 on 1-minute closes: P_t and SPY_t = last close before the decision minute; s = each of the name's own bars in the same 90-minute window (>= 5 bars); SPY_s = SPY's last close at or before minute s; `beta` = KH-04 60-session daily beta (>= 30 pairs, else 1.0; clipped −3..4) |
| `N3` (T3) | eligible names with max(`pmv_u`, `pmv_d`) × 100 >= **4.19** (%) |
| `N4` (T4) | eligible names with max(`mv_u_atr`, `mv_d_atr`) / 0.25 − `cost_lr8_R` >= 2. `cost_lr8_R` = LR8 round trip per share (`K3.lr8_parts` = `mcf.costs` rates by date: entry 1 bp + SEC + TAF + CAT, market exit max($0.01, 1 bp)) at the first bar open 09:51..09:55, divided by 1R = 0.25 ATR14. A label on bars, not a trade result |
| `y1`..`y4` | ln(1 + N) |
| `share1`, `share3`, `share4` | N / `n_elig`; `share2` = N2 / `n_elig_common` |
| `share1_pct_names_with_move` | N1 / (names with a measurable move); equal to `share1` on every row (0 names lack a move) |
| description only | `N1_up`, `N1_dn` (side counts at X1; a name can be in both), `N2_up`, `N2_dn`, `N1_x15` (>= 1.29), `N1_x2` (>= 1.72), `N1_nohistgap`, `mv25_up_atr`, `mv25_dn_atr` (25th-ranked move per side) |

**Thresholds** (median over the 100 DEV-fit sessions of the per-session count; 0.01 grid; tie -> higher X):

| threshold | X | median fit count at X − 0.01 / X / X + 0.01 |
|---|---|---|
| X1 (ATR) | 0.86 | 53 / 50 / 49.5 |
| X2 (ATR, SPY removed) | 0.76 | 53.5 / 50 / 48.5 |
| X3 (%) | 4.19 | 50 / 50 / 48.5 (tie with 4.18 -> the higher) |
| X_or (opening range, ATR) | 0.86 | 51.5 / 49.5 / 47.5 |
| X_or common stocks | 0.82 | 52 / 51 / 48.5 |

**Target distribution, DEV and purge only** (count per session; 2-year history bars):

| block | n | N1 mean / sd / min / median / max | N2 | N3 | N4 |
|---|---|---|---|---|---|
| DEV-fit | 100 | 102.1 / 166.2 / 0 / 50 / 1,038 | 70.8 / 76.1 / 1 / 50 / 467 | 79.4 / 138.7 / 18 / 50 / 1,009 | 397.0 / 221.9 / 23 / 379.5 / 1,047 |
| DEV-fit w/o shock week | 95 | 76.8 / 85.5 / 0 / 50 / 494 | 64.4 / 60.2 / 1 / 49 / 434 | 53.7 / 28.2 / 18 / 47 / 213 | 370.1 / 186.2 / 23 / 370 / 795 |
| DEV-innerpurge | 5 | 164.8 / 149.1 / 85 / 98 / 430 | 125.0 / 39.4 / 96 / 109 / 194 | 55.6 / 40.9 / 23 / 41 / 127 | 579.8 / 151.3 / 463 / 506 / 838 |
| DEV-score | 175 | 126.5 / 114.4 / 3 / 91 / 598 | 94.9 / 66.5 / 4 / 80 / 387 | 114.8 / 61.5 / 14 / 100 / 387 | 567.3 / 219.2 / 60 / 563 / 1,113 |
| PURGE | 5 | 89.6 / 54.2 / 34 / 78 / 152 | 90.0 / 46.4 / 47 / 82 / 162 | 140.4 / 42.9 / 102 / 124 / 200 | 548.6 / 196.6 / 346 / 558 / 757 |
| HOLDOUT | 141 | not summarised | — | — | — |

Shares (N / eligible), DEV-score: share1 mean 11.3% (0.3%..62.3%), share2 12.1% (0.6%..50.7%), share3 10.0%,
share4 50.3%. y = ln(1 + N), DEV-score: y1 mean 4.51 sd 0.87; y2 4.34 sd 0.72; y3 4.62 sd 0.52; y4 6.25 sd 0.49.
Full table (also shares, y, side counts, 25th move) in `check_build.json` `target_distribution_dev_only`.

## 5. The 09:50 facts and the look-ahead audit (which bars each one reads)

"Bars 09:30..09:49" = 1-minute bars whose START time is 09:30..09:49 (the last one closes at 09:50:00). "Prior"
= completed good sessions before this one (minute-built daily bars, 09:30..15:59 bars only). Nothing reads a bar
starting 09:50 or later on the row's own session.

| group | column | definition as built | reads |
|---|---|---|---|
| P | `y1_l1` (`y2_`, `y3_`, `y4_`) | y of the previous good session | prior sessions' counts (complete at 15:55 the day before) |
| P | `y*_m5` | mean y of the previous 5 good sessions (>= 1) | prior |
| P | `y*_m20` | mean y of the previous 20 good sessions (>= 5, else `m5`) | prior |
| P | `y*_med60` | median y of the previous 60 good sessions (>= 20, else all so far); B0 / tercile cut-offs only | prior |
| A | `a20` | ln(1 + `a20_n`); `a20_n` = eligible names with `or20` >= 0.86; `or20` = (high − low of bars 09:30..09:49) / ATR14 | bars 09:30..09:49; ATR14 prior |
| A | `or20_med` | median `or20` over eligible names | same |
| A | `rvol20_med` | median of volume 09:30..09:49 / its mean over the prior 20 sessions | bars 09:30..09:49; prior |
| A | `rvol20_sh2` | share of eligible names with that ratio >= 2 | same |
| A | `fo20_sd` | cross-sectional sd of (09:49 close − first open) / ATR14 | bars 09:30..09:49; prior |
| A (T2) | `a20_c`, `or20_med_c`, `rvol20_med_c`, `rvol20_sh2_c`, `fo20_sd_c` | the same five on eligible common stocks (`a20_c` bar 0.82) | same |
| G | `gap_n3` | ln(1 + `gap_n3_n`); names with abs(first open 09:30..09:49 / prior close − 1) >= 3% | first bar 09:30..09:49; prior close |
| G | `gap_sd` | cross-sectional sd of that gap (%) | same |
| I | `spy_absgap` | abs(SPY first open / prior close − 1) × 100 | SPY first bar; prior close |
| I | `spy_absret20` | abs(SPY 09:49 close / first open − 1) × 100 (`spy_ret20_signed` kept as aux) | SPY bars 09:30..09:49 |
| I | `spy_or20` | SPY (high − low of 09:30..09:49) / SPY ATR14 | SPY bars 09:30..09:49; prior |
| I | `spy_atr_pct` | SPY ATR14 / prior close × 100 | prior |
| I | `spy_tr_prev` | SPY true range of the prior session / prior close × 100 | prior |
| I | `spy_tr5` | mean SPY true range of the prior 5 sessions / prior close × 100 | prior |
| I | `spy_ret_prev` | SPY prior close / the close before it − 1, × 100, SIGNED | prior |
| I | `qqq_or20`, `qqq_absret20` | as SPY | QQQ bars 09:30..09:49; prior |
| I | `vixy_absgap`, `vixy_absret20` | as SPY | VIXY bars 09:30..09:49; prior close |
| B | `br_oneside` | abs(`br950_share` − 0.5); `br950_share` = share of eligible names with 09:49 close > first open | bars 09:30..09:49 |
| U | `ln_nelig` (`ln_nelig_c`) | ln(`n_elig`) (ln of eligible common stocks) | prior + first-20 coverage |
| C | `dow_tue`..`dow_fri` | weekday flags (Monday = all zero) | calendar |
| C | `month_end`, `month_first` | last / first trading day of the month (pack-day calendar, half-days count as trading days) | calendar |
| C | `opex_fri` | Friday with day-of-month 15..21 | calendar |
| C | `first_fri` | Friday with day-of-month 1..7 (payrolls PROXY) | calendar |
| C | `fomc` | date in the list of `research/regime_switch/base.py:15` (asserted equal at build) | fixed list |
| C | `after_gap_day` | previous trading day is more than 1 weekday back (holiday) or was a half-day | calendar |
| C | `earn_season` | week 3..6 of the calendar quarter, week = (days since the quarter's first day) // 7 + 1 (`week_of_quarter` kept as aux) | calendar |

Counts: P 3 + A 5 + G 2 + I 11 + B 1 + U 1 + C 11 = **34 model inputs** per target (`model_inputs()`).

**Audit results (`check_build.json`).**

| check | result |
|---|---|
| Cut test: 4 packs re-downloaded (2025-07-07 after a half-day, 2026-02-10, 2026-08-12, 2026-11-10), every bar from 09:50 on deleted, first-20 facts recomputed for all 4,301..5,165 symbols | 0 changed cells; 0 moves computable from the cut pack |
| The 26 bar-built session facts (A, A common, G, I, B, U) rebuilt from the CUT pack + prior-session columns with separate code | max relative difference 3.3e-06 (CSV rounding); 0 facts differ by more than 1e-5 |
| Lags rebuilt with pandas shift / rolling from an independent recount | max difference 1.8e-15; `y1_l1` of row i = `y1` of row i − 1 on every row |
| N1..N4 and `n_elig` recounted from the name-level table with separate code | 0 of 426 sessions differ |
| Name-level moves recomputed with plain loops from the raw pack, 10 common stocks × 2 DEV sessions | `mv_u_atr`, `mv_d_atr`, `pmv_*`: 0; `adj_u`, `adj_d`: <= 2e-16 |
| SPY 09:30..09:49 return and 09:50 breadth vs the KH-06 session table, 426 sessions | max difference 4.0e-06 pct points / 5.0e-07 |
| Rebuilt top-25 names vs the stored Live Move Hunt catalogue (names only, 20 shared sessions to 12-23) | median 86% of the rebuilt 09:35 list is in the stored list (min 74%); 85% of stored names decided from 09:50 are in the rebuilt 09:50 list |
| HOLDOUT cells in `sessions.csv` | 0 non-blank among 141 × 40 hidden cells; `load(holdout=True)` reproduces the full table |

Not audited here (the leak skeptic's job): the calendar flags against an outside calendar; the eligibility
columns of KH-04 (audited in that run's BUILD.md).

## 6. Deviations from PREREG (all flagged before any score)

| # | deviation | why / effect |
|---|---|---|
| B1 | Table is named `build/sessions.csv` (the task's name), not `build/day_table.csv` | name only |
| B2 | Persistence lags of HOLDOUT rows are hidden together with the targets (16 lag columns) | a lag of a HOLDOUT row IS a HOLDOUT target; without this the hiding would be empty. Analysts need no HOLDOUT lag before the freeze |
| B3 | PREREG says no count exists in the warm-up. Counts DO exist for the last 5 warm-up sessions (2025-03-31..04-04; the KH-04 universe starts at good session 21) and are used ONLY as lag history | `y*_l1` is defined from the first DEV-fit session; `y*_m5` is full from 2025-04-07, `y*_m20` uses 5..19 sessions until 2025-04-28, `y*_med60` uses fewer than 20 sessions until 2025-04-28 and fewer than 60 until 2025-06-25 |
| B4 | Gap facts after a half-day use the half-day's last close as the prior close (3 DEV sessions, 1 HOLDOUT session). After the 2 short-pack sessions (rows 2026-12-03, 2026-12-16: `gap_2sess` = 1) the gap spans 2 sessions | the KH-04 prior close steps over not-good sessions, which would have inflated the gap count on 4 rows |
| B5 | `X_or` for the common-stock `a20_c` is set by the same median-50 rule on common stocks (0.82) | PREREG says "recomputed on common stocks" without naming the bar |
| B6 | T4 cost uses the 09:49 close when a name has no bar opening 09:51..09:55 (132 of 472,227 name-sessions) | KH-04's `cost_lr8_R` is undefined there |
| B7 | Extra columns beyond PREREG, description / audit only: `N2_up`, `N2_dn`, `share*`, `ln_nelig_c`, `after_excluded`, `gap_2sess`, the `n_*` population counts and the 7 aux columns | none is a model input |
| B8 | T2b not built | T2 succeeded (0 eligible common stocks lack a residual move) |
| — | Target distribution is summarised for DEV and purge only, although the task allows every split | PREREG 10.1 is stricter (no HOLDOUT target summary before the freeze); the stricter rule was kept |

No change to: the split, the eligibility rule, the move definition, the threshold rule, the fact list, the 59
configurations (none run).

## 7. Traps handled and known caveats

- **Fixed-length list trap:** counts are threshold counts over ALL eligible names, never rows of `moves.csv`.
- **Stale ATR after the shock week (big, read this):** on 2025-04-07 and 04-09 N1 is 1,038 and 1,036 (99% of names). ATR14 then holds the shock for 14 sessions, so 2025-04-14..04-28 show N1 = 0..3. This is the "units decide the answer" trap of the dispatch in plain sight: T1 is self-normalising, T3 (%) is not. The shock week and its echo sit inside DEV-fit (first training window); `shock` flags only the 5 shock sessions, not the echo.
- **One session has N1 = 0** (2025-04-28): y1 = ln(1 + 0) = 0 is defined; Poisson fits are unaffected.
- **Universe grows:** `n_elig` median 1,037.5 on DEV, 1,163 on the HOLDOUT; common stocks 737.5 -> 867. Every count has its share beside it; `ln_nelig` is a model input.
- **Class snapshot:** `kind` is a December 2026 snapshot. Unclassified names are 15.4% of eligible name-sessions on DEV and 10.9% on the HOLDOUT; they are in T1 / T3 / T4 and out of T2. So T2's population is more complete late than early (part of the rise in `n_elig_common`).
- **Survivorship (2-year tier):** of 1,246 names eligible in 2025-04-07..05-30, 64 (5.1%) are absent from the 2026-10-05 pack and 38 (3.0%) from the 2026-12-23 pack. The 2-year packs hold names that existed when they were built, so early counts miss some names that died.
- **Tier seam 2026-10-06:** pack symbols median 4,740 (2y) vs 5,141 (live); eligible median 1,087 vs 1,161. `tier` is a column; the HOLDOUT must be shown by tier.
- **`hist_gap` names** (1.26% of eligible name-sessions): counted in N1; `N1_nohistgap` is the count without them.
- **Price-break hold:** a name whose open is >= 50% away from its prior close is out for 15 sessions (KH-04 rule; splits and basis breaks at the seam).
- **Prior-session facts step over not-good sessions:** ATR14, `spy_tr_prev`, `spy_ret_prev`, lags. On the 6 rows after an excluded session (`after_excluded` = 1) "previous session" is 2 trading days back (the gap facts are fixed for the 4 half-day cases, B4).
- **Daily bars are minute-built from 09:30..15:59 bars:** no auction prints; ATR14 and true ranges are slightly smaller than exchange daily bars. Same basis for every session.
- **VIXY** has thin bars (minimum 264 of 390 regular-session bars, median 378.5); its first 20 minutes always hold >= 15 bars.
- **FOMC list ends 2026-10-28:** 13 flagged sessions (9 DEV, 4 HOLDOUT). A December 2026 meeting, if there was one, is not flagged (the repo list is used as is; nothing typed from memory).
- **`opex_fri` / `first_fri` are date arithmetic:** when the Friday is a holiday (2025-04-18, 2026-04-03, 2026-07-03) no session is flagged that month.
- **T2 decision price** is the name's last close before the decision minute, SPY's is SPY's; a name with no bar in the minute before has a slightly older price than SPY. Eligible names are liquid; not corrected.
- **T1 uses highs / lows, T2 uses closes** (PREREG D6): X1 and X2 are not comparable sizes; each has its own median-50 bar.
- **`N1_up` + `N1_dn` can exceed `N1`** (a name can clear the bar on both sides; it counts once in N1).
- **HOLDOUT re-use:** unchanged from PREREG; the 141 sessions were scored on other targets by KH-04 / 05 / 06 and KQ-01.
- **Hidden cells make the count columns floats** in `sessions.csv` (NaN on HOLDOUT rows).

## 8. Rule checks

- No orders, config, setup, exit, rule, workflow, ledger, backlog, `docs/live/*` or owner-inbox change. No PR, no message.
- No day-type switch, sizing tilt, trade cap or R-by-bucket table was built; the table holds counts, facts and flags only.
- Costs: the only cost use is the T4 label (LR8, `mcf.costs` rates by date).
- Writes only inside this run folder; `scratch/` is untracked (`.gitignore` in the run folder).
