Educational only — not financial advice

# KM-04 — dispatch: dedup check and build recipe (2027-01-01, run 2027-01-01-00 KM, Kestrel-M v4)

Dispatcher + build scout only: **no model fitted, no score computed, no outcome crossed with a feature.** Code read,
about four Alpaca GET request pages (5-minute SIP bars, NVDA / AAOI, 2025-03-03 onward) and a `git fetch --depth 1` of the ten
journal branches. Counts from the journals are lot / setup counts only, fenced at 2026-12-24. The locked block
2024-11-01..2025-02-28 was never requested or read. Nothing committed.

## 1. Dedup verdict: NOT a dup — KM-04 stands (well under half covered)

Searched: REGISTRY.md (all lanes), explorer/TOPICS.md, explorer/INDICATORS.md, backlog.jsonl / BACKLOG.md titles,
research/ folder names and NOTES / REPORT headlines for pretrain / transfer / meta-label / lab trades as labels /
2-year trades → Live lots. No study trains on 2-year-backtest trades and scores on Live lots. Nearest prior work:

| prior | what it did | why it does not cover KM-04 |
|---|---|---|
| `steady_1201/round5` (REGISTRY P02) | meta-label gate (HGB + LR, 11-21 inputs) trained AND scored on the 2-year bench | never scored on a Live lot; a gate / book question, not a ranker |
| `steady_1201/model` (P03) | bars → trades model, frozen, 0 / 8 | not the live setups' lots |
| `src_value` (P10, SRCV1) | per-SETUP 2-year records vs later Live records | setup level, not trade labels |
| `replay2y` | live-code replay on 7 sessions of the 2-year history | engine check, no model |
| Kestrel-M v0..v3 (P12, KM-01..03) | Live-only training, 47,822 lots | PLAN.md section 2 names the 2-year source as "v1: no — no bar cache"; never built |

No rule-26 topic (report-only scorer; no gate, filter, size or setup change can come out of it). KM-10 (shadow lots as
labels) is the neighbouring open row and stays separate.

### Prior numbers a pre-registration should cite (source-labelled)
- **Live, Kestrel-M** (47,822 lots, 306 setups, 57 sessions 2026-10-06..12-24; OOS 36 sessions from 11-04, 34,811
  lots; covered OOS lots avg −0.131R, day t −4.14): v0 per-session rank corr +0.015 (t 0.59), top-decile gap +0.003R
  (t 0.05), Brier skill −4.5%; v1 +0.027 (t 1.24); v2 AUC 0.598 = geometry alone 0.600; v3 inside-setup rank skill
  +0.018 / +0.023 (t 1.40 / 1.92), geometry + cost control +0.043 (t 4.51), gap +0.030R (t 2.49, one family).
  Detectable rank skill at 36 sessions ≈ 0.035 (4 in 5); 0.027 needs 60-70 sessions (V3_RESULTS.md).
- **2-year backtest, round5 bench, LIVE-L costs** (raw pool, active setups): FIT 137,987 trades, gross +0.113, cost
  0.121, net −0.007R; CHECK 244,298, gross +0.061, net −0.051R; T2 (2023-01..2024-09, selection-clean) 179,393,
  gross +0.019, cost 0.139, net −0.121R; per-setup gross correlation FIT vs T2 0.08; walk-forward AUC 0.485-0.526;
  best gates +0.03..+0.04R over a random gate, mostly by picking cheaper trades (round5/REPORT.md).
- **2-year backtest vs later Live, setup level** (src_value): Spearman +0.04 [−0.47, +0.60] (15 setups), optimistic
  by +0.06..+0.09R, weight 0 (SRCV1). 2-year screen: −0.02 [−0.25, +0.22], optimistic +0.16R, sign hit 34%.
- **2-year replay vs Live** (replay2y): 79.4% match, 34.8% extra trades, pair bias +0.031R (optimistic). The lab
  bench itself has never been matched to Live lot by lot.
- **LIVE-L vs LR8** (primshorts_1126): live 0.122R / trade, LR8 0.079, LIVE-L 0.108 on odd-day validation.
- PLAN.md section 2: the 2-year source gets weight ≤ 0.2, its own column, and a 2-year-trained model is scored on
  Live only.

## 2. Build path as found

### a. Live side (v3 builder, reuse unchanged)
- `research/kestrel/model/v3_build_dataset.py pull <journal dir> <cache>` then `build <journal dir> <cache> <out>`.
  Journals = `<branch>.db` per account (`mcf-data` → `journal.db`). Output 47,822 rows × 71 columns (ids, the 30 v0
  inputs, 5 `*_dec`, `r` = LR8 on `trades.meta`, `r_gross`, audit columns, `twin_key`). GEOD (8) + STATE (16) are
  the v3 inputs.
- Pull = v2's paced pull: 24 daily requests + 57 session files, ≥ 293 pages, 2.6 s sleep per page, **52 minutes**
  (2026-12-31 log). **No cache survives** (scratch was empty). Build itself: minutes.
- **Journals are already staged** (this dispatch): `/home/user/kestrel_scratch/km04/journals/` (ten files, 255 MB,
  54 s, fetched ~05:45 UTC 2027-01-01 by `git ls-remote` sha + `git fetch --depth 1 origin <sha>` +
  `git show <sha>:journal.db`; do not use `FETCH_HEAD`, parallel agents share the worktree). They hold sessions
  after 12-24; the builder's SQL fence leaves them unread. `v3.load_trades` on them gives 47,822 lots / 306 setups /
  57 sessions / 2,380 symbols = the published v2 / v3 counts.

### b. 2-year-backtest side (round5 bench)
- **No frames or bars are stored anywhere** (`/home/user/MCF/research/history2y/data`, `headtail.parquet`,
  `data/cache_hist` absent). `bench.py open` cannot run. Everything must be rebuilt from Alpaca 5-minute SIP bars
  the way `t2fetch.py` / `t2build.py` did (pass A context over the universe, pass B chunks of 40 symbols through
  `bench.run_frame`). Probe: t2fetch.fetch + `t2build.frame_of` + `bench.signals` run in this worktree (AAOI,
  42 sessions: fetch 0.7 s, 83 KB parquet, frame 0.12 s, 59 columns, no module error).
- **`t2build.py` cannot be used as is**: the window `T2`, an assert `date <= 2024-09-13` and
  `round5/out/inventory.csv` are hard-coded. `t2fetch.py` takes `R5START` / `R5END` but drops the bar `vw` column
  (`mcf.data.bars.normalize` keeps OHLCV only), which `v0.intraday_feats` needs. → new v4 files that IMPORT
  `bench` (`run_frame`, `market_table`, `walk`, `GEOMS`, `load_mod`) and copy the t2 logic. Set `G21SCR` before
  importing bench (gates1021/common.py makes a directory at import).
- **Coverage (counts only, Live lots fenced at 12-24):**

| inventory | setups with Live lots | Live lots | OOS lots (from 11-04) | also symbol in the lab universe |
|---|---|---|---|---|
| round5 `out/inventory.csv` (assignments 12-02; 136 active + 31 Graveyard covered) | 163 | 23,414 (49.0%) | 19,980 (57.4%) | 19,260 (40.3%) / OOS 16,256 (46.7%) |
| **extended: every Live-traded setup through bench's own coverage test on today's config** | **208** | **39,990 (83.6%)** | **28,746 (82.6%)** | 34,454 (72.0%) / OOS 24,098 (69.2%) |
| not coverable | 98 | 7,832 | 6,065 | geom S 12 setups / 2,599 lots; type heat 4 / 2,063; no config block 50 / 1,686 (late GEN, all OOS); daily context 2 / 909; allow-list 11 / 330; classic 19 / 245 |

  110 Live-traded setups are not in the 12-02 assignments (moved / retired / later GEN), 48 of them are lab setups
  whose module still loads: hence the extended inventory. 125 of the 208 use `context:` columns, so pass A must
  run over the FULL lab universe. 86.5% of Live lots are in lab-universe symbols (1,226 of the 2,380 traded).
- **Universe:** `research/lab_symbols.txt`, 1,226 symbols (today's list: survivorship).
- **Windows outside the locked block and strictly before the first Live session (2026-10-06):**
  - **P1 = 2025-03-03..2026-10-05** (bars; 401 sessions). Frames start 2025-03-17 (10 sessions of ATR warm-up,
    probe); daily windows (ATR14, ADV20, vol20) are full from ~2025-03-31. **Use lab trades from 2025-04-01**
    (~380 sessions). Selection-contaminated (setups were found / promoted on this period: round5 FIT / CHECK).
  - **P0 = 2023-01-03..2024-10-31**, bars from 2022-10-03 (round5 T2 + Oct 2024; ~460 sessions).
    Selection-clean, older regime.
  - Expected lab trades (round5 densities, 134 setups: 812-885 / session in 2025-26, 420 in 2023-24): P1 ≈ 320k,
    P0 ≈ 195k with the round5 inventory; roughly +40% with the extended one. Live training folds hold 13k-40k lots.
- **Requests / time / disk (probe: key limit 10,000 requests / minute; a page returned 2,000-2,563 bars ≈ 10-21
  sessions, 0.25-0.55 s):** ≈ 20-40 pages per symbol per 400 sessions → P1 ≈ 30k pages, P0 ≈ 40k pages. With 6
  workers and a 0.2 s sleep (≈ 600-900 pages / minute, < 10% of the limit): **P1 ≈ 35-50 min, P0 ≈ 45-65 min.**
  At v2's pace (23 pages / minute) it would take 20+ hours: the paced puller cannot be used for this. Disk (zstd
  float32, RTH only, 6 columns): ≈ 1.0 MB per symbol per 400 sessions → **P1 ≈ 1.2 GB, P0 ≈ 1.6 GB**; daily bars
  < 50 MB; lab trades < 200 MB; Live cache ≈ 0.1 GB; journals 0.26 GB → **≈ 3.4 GB total** (limit 5 GB).
  Frame build: ≈ 1.2 s per symbol per pass → pass A ≈ 10 min, pass B ≈ 20-30 min per block on 3 processes
  (4 cores, 15 GB RAM; a 40-symbol chunk ≈ 1M rows ≈ 0.3 GB).
- **Bench engine and cost (state both on every lab number):** entry at the signal bar's close, stop = geom ×
  0.25 × daily ATR, 5-minute walk, stop first, target, flat 15:55, no slots / latch / halt / burst brake; gross R in
  stop units. Cost = **LIVE-L** (`research/steady_1201/round4/common.livel(price, w_bps, kind == 1)`, cells
  `research/primshorts_1126/cells_live.json`: a / stop-width-bps + b by price band; stop cell for stop exits,
  market cell for target and flat). LIVE-L contains the measured live entry slippage vs the decision-bar close, so
  lab net R (bar-close entry − LIVE-L) is the counterpart of Live LR8 R on paper fills. Not LR8: `cost_r_lr8` needs
  journal fills.

### c. Feature parity (v3's 24 inputs + the 6 v0-only ones)

| class | columns | how on lab trades |
|---|---|---|
| **identical** (same function, same data kind) | `side`; `gap_pct`, `gap_atr`, `atr_pct_prior`, `log_adv`, `ret5d_prior` (`v0.daily_feats` on Alpaca DAILY bars of the lab universe — pull them; do not rebuild daily from RTH 5-minute bars); `from_open_atr`, `range_pos`, `range_so_far_atr`, `or_pos`, `rvol_so_far`, `spy_vs_open`, `spy_vs_0950` (`v0.intraday_feats` on 5-minute bars WITH `vw`, entry_time = signal bar close: the same last closed bar a Live lot entered ~1 min later sees) |
| **approximate** | `mins_from_open` (5-minute grid vs fill time; 09:50-15:00 only, Live has 90 lots after 15:05); `log_price_dec` (bar close vs decision quote); `stop_pct_dec`, `stop_atr_dec` (lab = pure geom × 0.25 ATR; Live carries the stop-floor / spread-floor rules of the window — ledger context); `tgt_r_dec` (nominal geometry; hold / holdtr = missing, as Live lots without a target); `dist_vwap_atr_dec` (bar close vs reference price); family code (use `shadow_calib.family_of` on both, not `bench.family`) |
| **impossible** (leave out of every lab-trained fit) | `spread_bps`, `stop_cost_r` (decision-time quote; no historical quotes in the frames; `spreads_by_symbol.csv` is a 2026 per-symbol median, not point in time); `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` (crowding: the bench has no slots, latch, halt, accounts or the 98 uncovered setups; also a session-path column, V3 correction); the six running-record columns `setup_*_prior` / `fam_*_prior` (a lab record under LIVE-L is not the Live record; v3 already dropped them); fill-built v0 columns (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`: no fill in the bench; use the `*_dec` twins); journal `mfe_r` labels |

  → a common input set of **19** (24 − `spread_bps`, `stop_cost_r`, 3 crowding). The two quote columns are exactly
  where v3's only signal sat (entry friction), so the Live-only comparison arm must be re-fitted on the same 19.
  The two SPY columns and the clock are session-path columns (V3 correction) — fine for the pooled per-session
  measure, not for a within-cell one.

## 3. Recipe (recommended: FULL build, P1 first, P0 second; everything before 09:20 ET = 14:20 UTC)

New files only (`research/kestrel/model/v4_*`, run folder); v0-v3 and round5 files are imported, never edited.
`S=/home/user/kestrel_scratch/km04`, `cd /home/user/MCF-research`, `export G21SCR=$S/g21`.

1. `v4_fetch_bars.py` (copy of round5/t2fetch.py; keep `vw`; env start / end; `assert END <= "2024-11-01" or
   START >= "2025-03-01"`; honour 429 + `X-Ratelimit-Reset`; 0.2 s sleep; hard stop 14:20 UTC; resumable per symbol):
   `python research/kestrel/model/v4_fetch_bars.py $S/bars_p1 2025-03-03 2026-10-06 6` (end exclusive → last bar
   10-05), then `... $S/bars_p0 2022-10-03 2024-11-01 6`. Log pages / 429s / `_notok.txt`. ~40 + ~55 min, 2.8 GB.
2. Daily bars, same script or a 30-line one: Alpaca `1Day`, lab universe + SPY, the same two spans, 100 symbols per
   request → `$S/daily_p1.parquet`, `$S/daily_p0.parquet` in v0's `daily.parquet` format (~250 pages, 5 min).
3. Live side in parallel (independent of 1-2): `python research/kestrel/model/v3_build_dataset.py pull
   $S/journals $S/live_cache` (52 min, paced) then `build $S/journals $S/live_cache $S/ds_v3.parquet`; check
   47,822 / 306 / 57 and the fence.
4. `v4_inventory.py` → `runs/2027-01-01-KM-2y-pretrain/inventory_v4.csv`: every strategy name in the fenced Live
   lots (names only) through bench's coverage test on `config/default.yaml` + `config/account_*.yaml`
   (expect 208 covered; record today's commit; drop `pod-thrasher-intraday-breadth-thrust-stocks-long-live` as
   round5 did).
5. `v4_lab_trades.py <bars dir> <out dir> <first> <last> 3` (t2build pass A / pass B with the window as an
   argument, inventory_v4, `bench.run_frame`): `$S/lab_p1` with 2025-04-01..2026-10-05, `$S/lab_p0` with
   2023-01-03..2024-10-31. Assert no date in the locked block and none ≥ 2026-10-06. Add `net = gross −
   livel(entry, w_bps, kind == 1)`. ~30-40 min per block.
6. `v4_build_dataset.py`: lab rows → v3 column names by `v0.daily_feats` (step 2 tables) and `v0.intraday_feats`
   (step 1 bars, symbol chunks; SPY bars in every chunk), `*_dec` geometry from the lab stop / target, `source` =
   "2-year backtest" / "Live", block = P0 / P1 → `$S/ds_v4_lab.parquet`; Live rows = `ds_v3.parquet` untouched.
   Build checks (counts, missingness per column and source, feature distributions Live vs lab WITHOUT outcomes,
   parity of `atr_pct_prior` vs frame `atr_d`, a 5-name re-run of round5's parity) → `BUILD_CHECKS.md`.
7. PREREG before any score (coordinator): arms on the SAME 19 inputs and the same 36 OOS sessions — Live-only
   (v0 settings), lab-only frozen (can also be read on all 57 Live sessions), lab + Live with lab weight ≤ 0.2;
   P0-only vs P1-only as the selection check; shuffled-target nulls; matched subset (covered setup AND lab symbol,
   24,098 OOS lots) beside all OOS lots; Holm over the primaries; V3's corrections (win-rate gap, |R| rank,
   order-neutral form, session-clustered t).

### Cheapest honest fallback (only if the pull stalls)
- **P1 only** (skip P0): ~40 min pull, 1.2 GB, ≈ 320k-450k lab trades — still 8-30 times a Live training fold.
  Cost: no selection-clean block, so "lab labels are selection-inflated" cannot be separated from "no transfer".
- **Fewer months, not fewer symbols.** A symbol subsample changes the `breadth` / `breadth_open` context of 125
  setups and the universe gap rank, i.e. the signals themselves; if unavoidable, keep the context symbols, take
  every 2nd symbol alphabetically and say that breadth is a half-universe estimate.
- **Power is set by the Live test side** (36 OOS sessions → detectable rank skill ≈ 0.035; 57 sessions for a
  frozen lab-only fit ≈ 0.028), not by the lab row count: halving the lab rows costs little; losing setups or
  months costs coverage of rare setups and regimes.

## 4. Risks
1. **The two inputs that carried v3's signal cannot be built** (`spread_bps`, `stop_cost_r`): the transfer test is
   on 19 inputs; a "no lift" may mean "no quote data", and the Live-only arm must be re-fitted on the 19.
2. **Label mismatch:** bench exits (bar-close entry, stop first, flat 15:55, no latch / scaled / breakeven exits,
   no slots) vs Live paper fills; LIVE-L vs LR8. Never one number across sources.
3. **LIVE-L was calibrated on Live trades 10-14..11-25** (inside the Live window, 15 OOS sessions): a cost-level
   leak by price band, not a per-lot outcome leak. Report a gross-label arm or a from-12-01 read beside it.
4. **Selection:** P1 overlaps the period the setups were chosen on (gross +0.11 / +0.06R vs +0.02R on T2); P0 is
   clean but 2023-24 and today's universe (survivorship; 55 symbols had no T2 bars).
5. **Today's config on history:** inventory_v4 uses the 2027-01-01 setup blocks (windows, prefilters, geoms) for
   every year, and for Live lots traded under earlier blocks (ledger changes inside 10-06..12-24).
6. **Coverage:** 16.4% of Live lots (17.4% OOS) have no lab counterpart setup; 13.5% of lots are in symbols
   outside the lab universe. A lab-trained model still scores them (no setup identity in the inputs); report both.
7. **Context parity:** lab breadth is over 1,226 symbols; Live context is over the live universe.
8. **Split adjustment as of the pull date**; half-days (2 in the Live window) end the bench walk at the last bar.
9. **Time / pacing:** bulk pulls must end by 14:20 UTC; the fetch is resumable; back off on 429; keys never
   printed. Disk ≈ 3.4 GB of 5 GB: delete `bars_p0` before `bars_p1` if short.
10. **Shared worktree:** no `FETCH_HEAD`, no `git add -A`; scratch probe files are in
    `/home/user/kestrel_scratch/km04_probe/` (4 small scripts, one 83 KB parquet, a counts CSV) and can be deleted.
