Educational only — not financial advice

# KQ-16 setup-mix check for pooled Live cuts — data and tool inventory

Run 2027-01-01-09 KQ, area KQ-16. This step is an inventory only: counts, coverage, paths and commands. No average R
by any group was computed or looked at, and 0 configurations were tried. Nothing outside this run folder was changed.
Journals, config and the ledger were read, never written. The locked block 2024-11-01..2025-02-28 was not touched
(every input starts 2026-10-06).

## In plain words
1. Everything the study needs is on disk in the scratch folder and loads: 49,368 Live lots counted once, 316 setups,
   61 sessions 2026-10-06..2026-12-31, with stop width, entry time, quote spread, side and market-adjusted R on every
   lot (spread on all but 3).
2. The panel matches earlier work exactly where it can be checked: 24,865 arena lots before ARENA and 6,966 since
   ARENA to 12-24 (STRENGTHS), 33 sessions to 11-19, 530 core Primary lots of which 428 were entered before 13:00
   (PROT-08), and 132 Primary spread-gate blocks to 11-19 (PROT-01).
3. Two standing cuts cannot be reproduced exactly, only re-measured under a stated definition: the tide table
   (STRENGTHS section 6; its day-tag script is not in the repo and my tag gives 6 / 5 / 6 up / flat / down sessions
   against its 5 / 7 / 5) and the stop terciles (PROT-10; the finder script is not in the repo).
4. The spread-gate cut (PROT-01) compares Live lots with what-if rows (signals not taken, simulated outcome). That is
   two sources in one gap. It has to be labelled as such and kept out of the Live-only table.
5. No shared helper exists yet. The pieces to reuse are `mcf/analytics/robust.py` (day t, w/o top days) and the KQ-10
   loader. The helper itself is the next step's job.

## 1. What exists already (tools and results this area extends)

| Piece | Where | What it does | How to run |
|---|---|---|---|
| Live loader, LR8 basis, duplicate key | `research/kestrel/runs/2026-12-31-KQ-partial-pooling/code/build_panel.py` `load()` (copy of `fable_review_1226/analysis/load.py`) | run 1 / kind `paper` closed lots of the 10 journals; `r = mcf.costs.cost_r_lr8(T, cfg)`; session date = ET date of the entry fill; `dup` = repeat of `setup|symbol|date|HH:MM` | `python build_panel.py <dbdir> <outdir> [<packdir>]` from a code-branch checkout |
| Market-adjusted R | same file `add_madj()`, helpers `madj_copy.py` (= `mcf/analytics/madj.py` on the code branch, corrected 12-27) | `mkt_rb = side x beta x SPY return (entry minute -> exit minute, 1-minute closes, forward-filled) x entry / abs(entry - stop)`; `r_adjb = r - mkt_rb`; `r_adj1` with beta 1. Beta = per symbol, fit on the prior <= 10 sessions' 5-minute log returns (>= 3 sessions, >= 150 paired returns), shrunk 50% to the prior (signed ETF leverage in `ETF_BETA`, else 1.0), bounded -4..+4; never the lot's own day | needs the bar packs |
| Robustness columns | `mcf/analytics/robust.py` (code branch) | `day_t(day_means)` = mean of per-session mean R over its standard error (0 with <= 2 days); `wo_top_days(days, k=2)` = avg R per lot without the k best sessions by total R, input `{date: [lots, total R]}`; `day_t_daily(days)` | pure Python, import from the code checkout |
| Cost basis | `mcf/costs.py` `cost_r_lr8(df, cfg)` / `with_cost_r(df)` | rows dated before 2026-11-12 are re-costed with the LR8 model (`lot_costs`), later rows keep the booked `pnl_adj`; rows without `pnl_adj` (what-if) keep `r_multiple`. Needs columns side, entry, stop, shares, pnl, exit, date (raises if missing) | `load_config()` must run with cwd = code checkout |
| Setup tags, day tags | `research/kestrel/runs/2026-12-31-KQ-partial-pooling/data/setup_tags.csv` (316), `day_tags.csv` (61), `setup_session.csv` (4,775) | definitions only; `day_type3` = 09:50 drift tag (c3score bands) | in git |
| Strengths cuts | `research/kestrel/fable_review_1226/analysis/s1_strengths.py`, `out/s1_strengths_out.txt`, `out/madj_out_1227.txt` | `rob()` = n, days, total, avg, w/o best day, best-day share, w/o top 2 days, day t; pooled cuts only (weeks, account, family x side, exit reason, time x side, hold bucket) | `python s1_strengths.py <lots.parquet>` |
| Within-setup precedents | `research/tod_1216/tables/p1_setup_bucket.csv`, `research/deepdive_1209/REPORT.md`, `kestrel/runs/2026-12-27-KQ-vol-forecast/SKEPTIC_2.md` | one cut each, no shared code | read only |

New in this run folder: `code/make_lots.py` (data only) adds the cut columns to the KQ-10 loader and writes the scratch
panel described below.

### The standing pooled cuts to re-read, and where each comes from

| Cut | Quoted figure | Population as published | Inputs now in the panel | Reproducible? |
|---|---|---|---|---|
| Before vs since ARENA | -0.173 vs -0.027R per lot | Live arena, 10-06..12-01 (24,865 lots) vs 12-02..12-24 (6,966 lots) | `arena_era`, `graveyard` | yes: both lot counts match |
| Tide cells | shorts on down days +0.238R, longs on up days +0.134R | Live arena since ARENA to 12-24; SPY 09:50 -> close, +-0.25% | `tide3`, `spy_0950_close_pct`, `side_lbl` | no: tag script not in the repo (see gaps) |
| Stop-width terciles (PROT-10) | -0.187 / -0.074 / -0.045; 40 of 64 setups better wide; day-paired t 2.60 | short lots, Live, 10-06..11-19 (33 sessions), all accounts | `stop_pct` = abs(entry - stop) / entry | definition must be re-stated (finder script not in the repo) |
| Before vs from 13:00 (PROT-08) | +0.207 vs -0.148 | the 3 gap-down core setups in Primary to 11-19, n = 428 before 13:00 | `hm` (entry minute of day, ET) | yes: 428 of 530 core Primary lots match |
| Spread gate (PROT-01) | blocked -0.41R vs taken -0.12R, t -4.16 | Primary to 11-19: 132 what-if blocks vs Live taken lots | `whatif.parquet` `why_class` + Live lots | count matches (132); two sources |
| RW3 without RSI5 > 80 (PROT-09) | -0.148 on 488 | RW3S vs RW3 on 13 shared sessions | setup ids | already a within-pair cut, not a pooled one |

Source of the PROT figures: `research/whatworks_1120/REPORT.md` section 2 rows 1, 8, 9, 10 and `docs/PROTECTED.md`.
They are protected items: re-measured only, never proposed for change.

## 2. Live journals

- Branches (10): `mcf-data` (Testing H, key primary), `mcf-data-testing` (G), `-testing2` (A), `-explore1` (B),
  `-livelab` (C), `-testingd`, `-testinge`, `-testingf`, `-gen` (Setup Generator), `-graveyard` (Graveyard, kept
  separate). One file each: `journal.db` (SQLite). Tips used: 2026-12-31 20:59-21:01 UTC, hashes in
  `data/journal_tips.txt` and `data/hashes.txt`.
- Fetch (17 s, read-only, depth-1 blob-less clone per branch; never a plain `git fetch origin mcf-data-*`):
  `bash research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code/fetch_journals.sh $S`
- Tables: `runs` (1 = paper = Live, 2 = whatif = signals not taken, 3 = shadow), `trades`, `signals`, `orders`.
- `trades` columns: id, run_id, symbol, strategy, side (+1 / -1), date, signal_time, entry_time, entry, stop, target,
  exit_time, exit, exit_reason, r_multiple, mae_r, mfe_r, success, shares, pnl, meta, broker_order_id, slip_bps,
  pnl_adj.
- `signals` columns: id, run_id, day, ts, symbol, strategy, side, ref_price, stop, target, entry_type, entry_price,
  bar_index, status, reason, qty, broker_order_id, info. Run 1 statuses: submitted 49,386, skipped 86,857, rejected
  2,200.
- `trades.meta` = a JSON object followed by optional `;flags` (`costs=lr8`, `touch_fill`, `spy_exit`,
  `exit_parts=...`). Parse only up to the last `}`. Keys: bid, ask, spread_bps, cap_qty on 49,365 of 49,368 lots;
  quote_age_s 45,293 (October 7,361 of 11,436); stop_cost_r 19,437 (from 10-30, only where the cost filter ran);
  spreadfloor_shadow from late November.

| Account (key) | Live lots (raw) | First session | Sessions with lots |
|---|---|---|---|
| Testing H (primary) | 2,487 | 2026-10-06 | 61 |
| Testing G (testing) | 5,773 | 2026-10-09 | 58 |
| Testing A (testing2) | 8,196 | 2026-10-12 | 57 |
| Setup Generator (gen) | 6,092 | 2026-10-19 | 52 |
| Graveyard | 16,463 | 2026-10-21 | 50 |
| Testing B (explore1) | 1,817 | 2026-11-05 | 39 |
| Testing C (livelab) | 1,682 | 2026-11-05 | 39 |
| Testing D | 2,178 | 2026-11-12 | 34 |
| Testing E | 2,299 | 2026-11-12 | 34 |
| Testing F | 2,402 | 2026-11-12 | 34 |

All last sessions are 2026-12-31; no open run-1 lot in any journal. Total 49,389 raw, 21 exact duplicates (all
primary + testing, 10-09..10-20), 49,368 counted once.

| Month | Sessions | Arena lots | Graveyard lots |
|---|---|---|---|
| 2026-10 | 19 | 8,889 | 2,547 |
| 2026-11 | 20 | 15,566 | 9,109 |
| 2026-12 | 22 | 8,450 | 4,807 |

Arena = Testing A-H + Setup Generator: 32,905 lots (24,865 before ARENA in 40 sessions, 8,040 since in 21).
Graveyard 16,463. Sessions with all 10 accounts trading: 34 of 61.

## 3. Bars

- **Live-session 1-minute packs**: GitHub release assets `bars-2026-10` / `-11` / `-12`, file `1min-YYYY-MM-DD.parquet`,
  columns symbol (categorical), ts (UTC, microseconds), open, high, low, close, volume; 4,698-5,244 symbols a session
  (median 5,155), about 14 MB each. All 61 sessions are now on disk (894 MB); the 12-31 pack has been published since
  the KQ-10 build. Download took 8 s.
- **Short packs**: 12-02 ends 12:02 ET, 12-15 ends 10:43 ET. Full-session SPY closes for both are patched from 2
  Alpaca GETs (`spy-2026-12-02.parquet`, `spy-2026-12-15.parquet`), so market-adjusted R and the tide tag are complete.
  Stock bars after those times are missing (only the next sessions' beta fits lose a little).
- **SPY 1-minute, all 61 sessions** also pulled directly: 6 Alpaca GETs (SIP, split-adjusted), 23,762 regular-hours
  bars, `spy_1min_2026-10-06_2026-12-31.parquet`. Pack SPY closes equal Alpaca's on the session checked (12-30, max
  difference 0.0 over 390 bars).
- **Symbol-days needed**: none beyond the packs. The cuts use journal fields (stop, entry time, quote) plus SPY. Stock
  bars matter only for the betas in market-adjusted R, and those are already computed (49,368 of 49,368 lots).
- Per-pack facts: `data/pack_inventory.csv`. Per-session SPY 09:50 -> close move: `data/spy_days.csv`.

## 4. Scratch panel built and test-loaded

Scratch root `S=/tmp/claude-0/-home-user-MCF/db7e5a58-55f3-50b2-831a-cb27a4342ec2/scratchpad/kq` (2.3 GB, not in git,
kept for the later steps):

| Path | What |
|---|---|
| `$S/db/` | the 10 journals (`journal.db` = mcf-data, `mcf-data-<acct>.db`) |
| `$S/code/` | depth-1 checkout of `claude/intraday-trading-system-witis4` at affd70e0 (run scripts with this as cwd) |
| `$S/pylib/` | pyarrow 27, scipy 1.18, numpy 2.6 (`pip install --target`; the session Python has neither pyarrow nor scipy) |
| `$S/packs/` | 61 packs + 2 SPY patches |
| `$S/out/lots.parquet` | 49,389 Live lots (use `~dup`), 62 columns, 11 MB |
| `$S/out/whatif.parquet` | 88,498 what-if rows (run 2, NOT Live) with `why` / `why_class` |
| `$S/out/spy_days.csv`, `make_lots_log.txt` | copies in `data/` |
| `$S/out/lots.csv.gz`, `setup_day.csv`, `setups.csv`, `sessions.csv` | plain `build_panel.py` output (same counts as KQ-10) |

`lots.parquet` columns: acct, id, strategy, symbol, side, side_lbl, date, entry_time, exit_time (ET), hm (entry
minute of day), hold (minutes), entry, stop, target, exit, exit_reason, shares, r (LR8 after costs), r_gross,
r_multiple (journal raw), pnl, pnl_adj, dup, k, fam, graveyard, arena_era, half_day, stop_pct, tgt_r, bid, ask,
spread_bps, spread_frac (= (ask - bid) / abs(entry - stop)), stop_cost_r, quote_age_s, meta_flags, mae_r, mfe_r,
slip_bps, spy_ret, beta_used, mkt_rb, r_adjb, r_adj1, split_basis, exit_after_pack, family_group, is_gen, side_def,
mech, info_source, copy_group, copy_kind, window_from, window_to, day_type3, gap_tag, drift_pct, gap_pct,
spy_0950_close_pct, tide3.

Coverage (lots counted once): stop_pct 49,368; spread_bps / spread_frac 49,365; tgt_r 37,559 (the rest have no
target); mae_r 48,084; r_adjb 49,368; tags and day tags 49,368. Entry hours (ET): 09:50-09:59 3,014; 10h 17,837; 11h
10,732; 12h 6,146; 13h 5,734; 14h 5,442; 15h 463. Entries from 13:00: 11,639. Entries before 09:50: 0. Sides: long
26,099, short 23,269. Setups with >= 30 lots: 214 (107 of them short). 537 taken lots have spread_frac > 0.25 (the
gate reads the decision-time quote, the lot stores the quote at the fill).

What-if rows for the spread gate ("spread is #% of stop distance"): 5,051 over 10-06..12-31 (Graveyard 2,002; Testing
A 849; Setup Generator 659; Testing G 463; Testing F 235; Testing H 213; B 183; D 164; E 152; C 131). To 11-19:
Testing H (then Primary) 132, all accounts 3,238 (the report says 3,274).

### Commands (rebuild from nothing, about 4 minutes)

```
S=/tmp/claude-0/-home-user-MCF/db7e5a58-55f3-50b2-831a-cb27a4342ec2/scratchpad/kq
W=/home/user/MCF-research; K=$W/research/kestrel/runs; RUN=$K/2027-01-01-KQ-setup-mix; KQ10=$K/2026-12-31-KQ-partial-pooling
cd $W && bash $K/2026-12-31-KQ-changepoint-decay/code/fetch_journals.sh $S                 # 17 s
git clone -q --depth 1 --single-branch --branch claude/intraday-trading-system-witis4 "$(git remote get-url origin)" $S/code
pip install -q --target $S/pylib pyarrow scipy; export PYTHONPATH=$S/pylib
python $KQ10/code/fetch_packs.py $S/packs <owner/repo> $(cut -d, -f1 $KQ10/data/day_tags.csv | tail -n +2)   # 61 packs + 2 SPY patches
cd $S/code && python $RUN/code/make_lots.py $S/db $S/packs $S/out $KQ10                  # 2.5 min (beta fits)
```

Do NOT run `fetch_spy.py ... 2026-12-31` after the packs: it overwrites the real 12-31 pack with a SPY-only file
(it was written before that pack existed). Loader for later steps:
`T = pd.read_parquet(S + "/out/lots.parquet"); U = T[~T.dup]`.

## 5. Sessions and rule changes inside the window

61 sessions, 2026-10-06..2026-12-31: 40 before ARENA (10-06..12-01), 21 since (12-02..12-31). Half-days 11-27 and
12-24 (13:00 close). 09:50 drift tag (`day_type3`): flat 32, up 16, down 13. SPY 09:50 -> calendar close beyond
+-0.25% (`tide3`, this run's definition): flat 22, up 20, down 19; since ARENA up 7, flat 6, down 8.

Rule and config changes (from `research/ledger.jsonl`; the research-branch copy stops at 2026-12-02 with 267 entries,
so dates after that are read from the code branch copy, 311 entries):

| Effective | Change |
|---|---|
| 10-12 | full-day (FD) windows in Testing |
| 10-13 / 10-14 | per-lot stacking, same-setup re-entry, refire |
| 10-20 | twin cap; per-setup daily loss limit -2R |
| 10-23 | per-setup stop latches for the day; ST-A (no -2R stop in Testing / Gen) |
| 10-26 / 10-28 | Gen caps 80 -> 200 slots; Primary position size and slots |
| 10-29 | -2R latch in Primary (ST-P) |
| 10-30 | CF cost filter (stop-exit cost > 0.15R) in Testing 1 / 2 |
| 11-12 | LR1 half-day flatten, LR3 loss stops after costs, LR8 cost model (reports use one LR8 basis throughout) |
| 11-17 | TSZ1 half-size testing lots |
| 11-19 | C3 rules (epochs, EXIT100, rotation caps), DQ-P4 fill marks |
| 11-20 | stop-price rounding away from price; FOOTRACE-EXIT |
| 11-23 | BRAKE-BURST (30 entries per setup per 10 minutes), watchdog act mode |
| 11-30 | ETF-STOP50 (one setup) |
| **12-02** | **ARENA**: one rulebook (1R = 0.125% of equity, 400 slots, -2R per-setup stop everywhere, SHOCK-V), 26 setups change account (ARENA-MAP), TOP30 priority |
| 12-03 | HALT-SCALE-1202 (fixed -20R halt removed in Testing A-H), -2R stop counts open R |
| 12-07 / 12-14 / 12-21 | Friday reviews: 4, 2 and 8 arena setups to the Graveyard; L3 copies to the Graveyard (12-07) |
| 12-03, 12-09, 12-15, 12-21, 12-28 | rotation blocks 4-8; 12-15 and 12-17 account moves; seat fills and Setup Generator batches through December |

Every figure in the study must carry "ARENA 12-02 inside the window" and be shown before and since it. The whatworks
cuts (PROT-01, 08, 09, 10) are 10-06..11-19 figures: their own window holds the 10-12..11-17 changes above.

## 6. Gaps and gotchas

1. **Tide tag not reproducible.** STRENGTHS section 6 reports 5 down / 7 flat / 5 up sessions and cell counts 1,409 /
   673, 1,289 / 1,140, 717 / 1,738. With SPY's 09:49 close to the calendar close I get 6 down / 5 flat / 6 up and
   1,681 / 883, 904 / 561, 830 / 2,107 on the same 6,966 lots. Four sessions sit within 0.06 points of the band (12-02
   -0.20, 12-09 -0.26, 12-11 +0.29, 12-24 +0.23), and its script is not in `analysis/` or `tools/`. The re-read must
   state its own tag before any R is seen and say that the published cells are re-measured, not reproduced.
2. **Whatworks finder scripts are not in the repo** (`research/whatworks_1120/` holds the report and four side
   studies). PROT-10's tercile variable and breakpoints and PROT-01's "same basis" spread adjustment have to be
   re-stated. The anchors that do match: 33 sessions, 530 core Primary lots, 428 before 13:00, 132 blocks.
3. **PROT-01 mixes sources.** Blocked = what-if rows (simulated fills, `r_multiple`, no `pnl_adj`, so `cost_r_lr8`
   leaves them uncharged); taken = Live after LR8 costs. Report it as "what-if vs Live", separately from the Live
   cuts; a raw what-if sum is never a "rule cost us R" figure.
4. **Half-days.** SPY keeps printing after 13:00 on 11-27 (388 bars to 15:59) and 12-24 (364 bars). A close taken
   from the last bar is wrong on those days; `make_lots.py` uses the calendar close (13:00).
5. **Time zones.** Journal entry / exit times are UTC strings in mixed formats; what-if and signals rows carry a
   -05:00 / -04:00 offset. Convert with `utc=True, format="mixed"`, then to America/New_York. `hm` is ET.
6. **October quote fields are thinner**: quote_age_s on 64% of October lots, stop_cost_r almost absent before 10-30.
   bid / ask / spread_bps are complete.
7. **Spread on a taken lot is the fill-time quote**, not the decision-time quote the gate read (537 taken lots show
   more than 25% of stop).
8. **One session dominates**: 11-25 has 2,778 lots and 107 setups. 80 lots exit after their session's last SPY bar
   (10-06, 10-07, 10-12, 11-13), 24 lots closed on a later day, 56 same-day exits after 16:00 (all before ARENA), 21
   lots with abs(R) > 5.
9. **Split basis**: 78 lots in 7 symbols (10-09..11-18) have a fill more than 25% off the pack bar. Journal R is
   unaffected; only the betas near those days are.
10. **Setup mix changes with time by design**: 249 setups traded before ARENA and 244 since, and 135 ids also have
    Graveyard lots. A "before vs since ARENA" gap inside setups exists only for setups present on both sides, so the
    helper must report how many lots the inside-setup view keeps.
11. **KQ-10's holdout** (12-02..12-31, mechanism-group x level figures) is registered as scored once. The `mech`,
    `info_source` and `family_group` columns are in the panel for description only; KQ-16 must not average R by them
    on that block.
12. **Graveyard** lots are in the panel with `graveyard = 1`; arena and Graveyard are reported separately.
13. **Environment**: no pyarrow or scipy in the session Python (use `$S/pylib`); `load_config()` and
    `mcf.research.shadow_calib` need cwd = the code checkout; `cost_r_lr8` loops over pre-11-12 rows (about 10 s).

## 7. Recommended build recipe for the next step

1. Load `lots.parquet` (`~dup`), keep arena and Graveyard apart, and carry `arena_era` on every table.
2. Helper input: a lot table, a binary or ordered cut column, the R column (`r`, and `r_adjb` as a second view). It
   returns the gap three ways: pooled; inside setup (setup-centred lot R, or the lot-weighted mean of per-setup gaps
   over setups with lots on both sides); inside setup x time bucket (`hm` buckets as in tod_1216). Each with lots
   kept, setups kept, per-session series, day-clustered t (`robust.day_t`), w/o best day, best-day share and w/o top
   2 days (`robust.wo_top_days`), before and since 12-02.
3. Pre-register, before any R: the cut list (section 1 table), each cut's definition (tercile breakpoints pooled vs
   per setup, the tide tag, the time buckets, minimum lots per setup per side), the 11-19 and 12-24 as-published
   windows plus the full window as a separate row, and the count of cut x view x window cells for the multiple-testing
   bar.
4. Placebo for the helper: shuffle the cut label inside (setup, session) and confirm the inside-setup gap centres on 0.
