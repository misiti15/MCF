# P2 shared pack: top-20 study set, Live trades + 2-year backtest trades with entry-time features

*Educational only — not financial advice. Built 2026-12-10 (UTC) for Part 2 (owner 12-09: "Part 2 a and b. All must be
done to make progress."). Read-only toward trading: no config, no orders, Alpaca market-data GETs only. Paper results.*

## Files
| file | what |
|---|---|
| `setups.csv` | the study set (58 setups): id, display name, side, family, accounts (now / traded live / assigned since 10-15), card/board top-20 flags + peak ranks, Live record (all live dates 10-06..12-09, dedup, LR8) with avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t; THEN (11-11..11-27) vs NOW (11-30..12-08) avg R (from dd1209 top20_union.csv); module + spec source (config file); `in_bt` y/n + `bt_engine_geom` + reason if not; FIT / VALIDATE backtest summary (n, avg R, avg R w/o best day, day t; raw signals and book-proxy rows). |
| `live_trades.csv.gz` | every **Live** trade (journal run 1) of the 58 setups, 10-06..12-09 (8,637 lots, all accounts; `dup_first` = identical-signal dedup as C20). R = `r_lr8` (LR8 after costs). Entry-time features below. |
| `bt_trades.csv.gz` | every **2-year backtest** signal of the 57 module setups (orb20_a excluded), open months 2024-10, 2025-03..2026-10 (locked block 2024-11-01..2025-02-28 never read), with the same feature names. `sim_split` FIT / VALIDATE. |
| `ref/etb_rate.parquet` | easy-to-borrow share per symbol (bench10 input), for the short-borrow flag. |
| `../scripts/` | `setups_csv.py`, `live_fetch.py` + `live_build.py`, `bt_build.py` + `bt_post.py`, `score.py` (gate scorer). Re-runnable. |

## Sources and engine labels (GLOSSARY terms; never mix them in one number)
- **Live** = journal run 1 of each account (dd1209 data pack `trades_all.parquet`, fetched 12-09 ~12:36 ET; 12-09 is a
  PARTIAL session, `window = D1209_partial`). `window`: `pre_1102` (10-06..10-30), `LIVE_OOS_1102_1208` (the final
  out-of-sample check), `D1209_partial`. `then_now`: THEN 11-11..11-27 / NOW 11-30..12-08.
- **2-year backtest (5-min lab engine)**: signals = the TOP-10 benchmark harness's signal stage
  (`research/ultimate_1119/top10/bench10.py` `signals()`: live module `mask`, YAML window / min_adv / prefilter, refire
  chain or first hit, decision-bar close entry, struct stops from the module's `stop_price`/`target_price`) on the lab
  frames (`research/history2y/data/frames`, ~1,220 symbols, context columns spy_fo/qqq_fo/breadth joined), config and
  modules from the witis4 snapshot `dd1209/scout/code` (6d1a20cb, 12-09). Exits = the Setup Generator's existing
  5-minute path simulator `mcf.research.generator.data.sim` (stop checked first in a bar, then target, holdtr trail 1R
  behind once +1R, flat at the symbol-day's last row incl. the 15:05-15:55 tail rows of `headtail.parquet`); YAML
  `time_stop_min` = path cut ceil(min/5) bars after entry. **Not** bench10's 1-minute walk: `data/cache_hist/1Min`
  and `data/cache_fresh` (T2 2023-24) are not on this machine, so there is no T2 here and no 1-minute fills.
- **Costs** (both): LR8. Live = `r_lr8` (mcf.costs.cost_r_lr8 re-costing before 11-12, booked pnl_adj after).
  Backtest = the LR8 research basis used by bench10 / generator: entry (1c + 1 bp) x time-of-day multiplier, exit
  1c + 1 bp except target fills, +2c on stops, x3 on the extended tier (|gap| >= 20% or price < $5), shorts −1.2 bp of
  entry notional borrow. R per |entry − stop| (geometric setups: 0.25 x prior-day ATR).
- **Book**: the backtest rows are RAW signals (no lot cap / latch: the 5-min engine returns no exit time). Flags:
  `price_ge5`, `etb_ok` (shorts need >= 90% ETB), `cf_pass_015` (stop_cost_r <= 0.15R, the arena cost filter),
  `own_sym_sig_no_today` (<= 3 lots / symbol proxy), `book_proxy_ok` = all four. Use `--book` in score.py. The ARENA
  −2R per-setup closed-R stop, 400 slots and per-setup caps are NOT applied; high-frequency setups (L3-fromopen,
  RW7, GEN-261027-01, ...) fire far more often raw than live - judge them per trade, or cap with `own_sig_no_today`.

## Splits (fixed, pre-registered by the P2 lead)
- `FIT` = backtest sessions 2024-10-01..2024-10-31 + 2025-03-03..2025-08-29 (before 2025-09-01; fit gates here only).
- `VALIDATE` = 2025-09-01..2026-10-31 (unseen for fitting; verdict 1).
- Live `LIVE_OOS_1102_1208` (dedup `dup_first`) = final out-of-sample check (verdict 2). Note rule changes inside it:
  LR8 11-12, C3-NS5 epoch 1 11-19, foot race + burst brake 11-20, ARENA epoch 4 12-02 (1R = 0.125%, −2R per-setup
  stop everywhere), HALT-SCALE 12-03, ROT-B5 12-09 (column `rule_epoch`).
- FIT is short (7 months incl. the April-2025 tariff crash: many GEN 'hold' rows show very large R that month) -
  report each split separately and the avg R w/o best day / top-2 days.

## Entry-time feature columns (same names in both files unless noted; all known at the decision bar)
| column | live (Alpaca 5-min + daily bars, SIP) | backtest (lab frames) |
|---|---|---|
| `tod` | decision 5-min bar close (signal time floored to 5 min) | frame bar close |
| `symbol`, `side` (+1/−1), `price` | sig_ref_price (else fill) | decision-bar close |
| `gap_pct` | day open / prior close − 1 (%) | frame `gap` |
| `atr_d`, `atr_pct` | 14-day mean true range of PRIOR days | frame `atr_d`, `atrPct` |
| `adv20_usd` | 20 prior days' mean $ volume | frame `adv20` |
| rel volume | `rel_vol_tod` = cum volume to the bar / (20d avg volume x elapsed/390) (approx); `fr_volumeRatio` where frames exist | `fr_volumeRatio`, `fr_volumeSurge` |
| `vwap_dist_pct`, `from_open_pct` | from 5-min bars (bar vwap x volume) | frame `vwapDistPct`, `fromOpen` |
| `or_range_atr` | 09:30-09:50 high − low / atr_d | 09:35-09:50 head rows + 09:50 bar |
| `stock_from0950_pct` | close vs the 09:50 close (tod >= 950) | same |
| `spy_from0930_pct`, `qqq_from0930_pct` | index bar close vs day open | context `spy_fo`, `qqq_fo` |
| `spy_from0950_pct`, `qqq_from0950_pct` | vs the 09:50 close | from `spy_fo` / its 09:50 value |
| `spy_gap_pct`, `spy_drift0950_pct`, `spy_daytype_0950` | mcf.report.c3score.day_type bands (gap ±0.30%, drift ±0.20%) | same, from lab daily + context |
| `spy_or_range_pct` | SPY 09:30-09:50 high/low − 1 (%) | SPY head rows + 09:50 bar |
| `spy_rv20`, `qqq_rv20` | VIX-like proxy: 20-day realized vol (annualized %), prior days | same, lab daily |
| breadth | `fr_breadth`, `fr_breadth_open` where the frames exist (to 12-03) | `fr_breadth`, `fr_breadth_open` |
| `fr_rsi`, `fr_rsi5`, `fr_heat`, `fr_momentum`, `fr_sma20_dist_pct`, `fr_sma50_dist_pct`, `fr_dist_hod_atr`, `fr_dist_lod_atr`, `fr_pricePosition` | lab frame row at (symbol, date, tod), 10-06..12-03 only (~73% of live lots) | frame |
| crowding | `arena_open_same_dir` / `_opp_dir` / `_same_symbol` = Live lots OPEN across all non-Graveyard accounts at the fill instant (all setups, raw lots) | proxy `studyset_same_dir_sigs_prev60m` (study-set signals same side in the prior 60 min) - NOT comparable to live |
| own day state | `own_closed_r_today` (setup's closed LR8 R before this entry, dedup), `own_open_lots`, `own_entries_today_before` | `own_sig_no_today`, `own_sym_sig_no_today` only (no exit times) |
| tenure | `session_no_since_first_live`, `account_since` | — |
Live-only extras: fills/slippage/meta from dd1209 (`sig_vs_fill_bps`, `meta_spread_bps`, `mae_r`, `mfe_r`, ...),
`entry_vs_bar_close_bps`, `day_range_so_far_atr`, `bar_found`.

## Re-running a setup with an extra condition
1. **Entry gate (no re-simulation)** - a pandas `query` on the feature columns, scored per setup on FIT / VALIDATE
   (2-year backtest) and LIVE (Live), each separately, BASE vs GATED, with the Remedies count (improved / worse and by
   how much):
   ```
   cd /home/user/MCF && python /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/scripts/score.py \
       --gate "spy_from0950_pct > -0.3 and or_range_atr < 1.0" --setups L3-gap-slope-fromopen-FD --book --out <your>.csv
   ```
   NaN features are gated OUT. Fit the threshold on FIT only; write the spec + pass bar to a file before scoring
   VALIDATE / LIVE.
2. **Exit / window / geometry change (Workbench copy, re-simulated)** - same harness with overrides, written to a
   separate work dir (one month ~3-5 min; 3 workers ~25 min for all 21 months; keep `P2_WORKERS` <= 3, RAM is shared):
   ```
   cd /home/user/MCF && P2_OVERRIDES='{"L3-gap-slope-fromopen-FD": {"geom": "holdtr", "time_stop_min": 60}}' P2_WORKERS=3 \
     python /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/scripts/bt_build.py <setups.csv with a `setup` column> <workdir> [2025-03 ...]
   ```
   Overridable: `geom` (t1s1 t05s1 t1s05 t05s05 hold holdtr, or keep the module's S), `window`, `time_stop_min`,
   `min_adv`, `refire`, `prefilter` (`gap_le:x` / `gap_ge:x`). Then run `bt_post.py`-style concatenation (edit its
   input/output paths) and `score.py`. A new mask = a new module file + a YAML-like block; add it to the
   `load_cfg()` lookup or point `P2_CODE` at a copy of the code snapshot that holds it.

## Caveats
- 5-min engine fills are optimistic/pessimistic in different ways vs 1-min live fills (stop/target same-bar ordering =
  stop first; no slippage beyond LR8). Treat backtest levels as relative evidence; Live wins when they disagree.
- Backtest universe = lab frames (~1,220 liquid names); live universe is wider. ETB from 26 snapshots (Nov 2026).
- GEN modules were generated on the same 2-year history (their FIT/VALIDATE numbers are in-sample for the generator's
  own search: arena split train <= 2025-12). Treat GEN backtest results as screen-contaminated.
- The 11-20 cluster (+201R for the card union) sits inside LIVE; always read LIVE w/o best day / top-2 days.
