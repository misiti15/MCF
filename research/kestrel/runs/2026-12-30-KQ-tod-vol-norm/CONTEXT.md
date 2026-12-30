Educational only — not financial advice

# KQ-04 CONTEXT — what MCF already has, for the pre-registration author (run 2026-12-30-16 KQ, lane Q)

Read-only scout. Nothing scored, no R computed, no config or code touched. Code read at `/home/user/MCF`
(HEAD bd92cf4f = tip of `origin/claude/intraday-trading-system-witis4`). Setup census = config as of session
2026-12-23 (`mcf.config.load_config(asof="2026-12-23")` per account), scratch scripts in `/home/user/kq04-scratch/`.

**In plain words (5 lines).**
1. No live trigger is scaled by the clock. Thresholds are raw % of price, daily-ATR14 units, or ratios of the last
   few bars; the same number is used at 10:00 and at 14:00.
2. The only clock-aware pieces in the code are volume-by-minute (`ctx.rvol`) and a 14-day move-by-minute band for
   index ETFs (`avg_move`); neither feeds the lab setups that make up the arena.
3. Earlier work split RESULTS by entry time (tod_1216, bdi/timeofday); KQ-01 measured how much the clock explains
   of the next hour's RANGE. Nobody rescaled a trigger and asked what move follows it.
4. Data is there: 451 full sessions of 1-minute packs 2025-03-03..2026-12-23; a 5-minute rebuild takes minutes.
5. No untouched block is left before 2026-12-28. KQ-01's holdout can be reused for a NEW statistic only (section 4).

## 1. Trigger quantities: formulas, units, use

Where the code is:
- `mcf/research/heat.py heat_frame` (base 5-min frame), `mcf/research/setup_lab.py extra_features`,
  `mcf/research/arena/indicators.py compute` (Generator / arena library), `mcf/strategies/lab_context.py` (market
  context), `mcf/strategies/setups.py LabStrategy` (live frame = `heat_frame(prior 60 five-min bars + today)`,
  `atr_d` = `ctx.atr`), `mcf/features.py` (`atr`, `vwap`, `rsi`, `cum_volume_profile`), `mcf/data/priors.py`
  (ATR14, 14-session cumulative-volume profile, `avg_move`), `mcf/layers.py` (old rule layers).
- Decision = close of a complete 5-minute bar, bar closes 09:50..15:00 only. R = 0.25 x ATR14 (PROT-27) for all
  199 (none overrides `r_atr_frac`; stop = 1R or 0.5R by exit geometry, a few structural stops). ATR14 = simple
  mean of the last 14 daily true ranges, sessions before today.

Census: 261 enabled seats; 199 unique setups outside the Graveyard (Testing A-H + Setup Generator), 189 with a lab
module (130 with a Generator `CONDS` list, 59 hand-built), 10 built-ins (5 index-dip, 2 beginner, 2 in-play, 1 ORB
copy). No `type: heat` or `type: rule` setup is enabled. Counts = setups whose mask uses the column (Generator:
parsed from `CONDS`; hand-built: module code without docstring / LAYERS text, so +- a few).

| # | quantity (column) | exact formula | unit | clock-aware? | setups (GEN / hand) |
|---|---|---|---|---|---|
| 1 | move from the open (`fromOpen`; `fromOpen_atr`; `ret_since950_atr`) | `(close / day_open - 1) x 100`; `(close - open) / ATR14`; `(close - close_0950) / ATR14` | raw %; ATR14 | no | 35 (2 / 33); 4 (4 / 0); 10 (10 / 0) |
| 2 | gap (`gap`; `from_pc_atr`) | `(day_open / prev_close - 1) x 100`; `(close - prev_close) / ATR14` | raw %; ATR14 | fixed at the open | 35 (9 / 26); 6 (6 / 0) |
| 3 | RSI (`rsi` = RSI14, `rsi5`; `rsi2`, `rsi7`; `rsiSlope`) | MarcoFlow simple RSI on 5-min closes: mean gain / mean loss over n changes (14 and 5 run across the overnight join; 2 and 7 are in-day); slope = RSI14 change over 3 bars | 0-100, unit-free | self-scaling ratio, not clock-scaled | 35 (8 / 27); 28 (6 / 22); 4; 4; 12 |
| 4 | trend spreads (`sma50_dist_pct`, `sma20_slope_pct`, `macd_hist`, `sma20_dist_pct`, `emaDiff_chg3`, `emaDiff`, `macdPct`) | `close / SMA50 - 1`; `SMA20 / SMA20[-5] - 1`; `macdPct - EMA9(macdPct)` with `macdPct = (EMA12 - EMA26) / close`; `close / SMA20 - 1`; 3-bar change of `(EMA9 - EMA21) / EMA21`; all x 100 | raw % of price | no | 26; 24; 20; 15; 14; 13; 6 |
| 5 | distance from VWAP (`vwapDistPct`; `vwap_atr`; `vwapReclaim`) | `(close - VWAP) / VWAP x 100`, VWAP = cumulative typical price x volume from 09:30; `(close - VWAP) / ATR14`; side change over 3 bars | raw %; ATR14; category | no | 20 (0 / 20); 4 (4 / 0); 7 (7 / 0) |
| 6 | 5-min momentum (`ret3_atr`, `ret3`, `ret1`, `ret12`) | `(close - close[-3]) / ATR14`; `(close / close[-k] - 1) x 100` for k = 3, 1, 12 bars | ATR14; raw % | no | 15 (13 / 2); 13; 9; 4 |
| 7 | flow proxies (`buyPressure`, `flow3`, `flow_shift`) | `sum(sign(close - open) x volume) / sum(volume)` over 19 / 3 bars; `flow3 - flow9prev` | share -1..1 | self-scaling | 22 (3 / 19); 15 (9 / 6); 7 |
| 8 | bar range / range expansion (`atr_d_pct`, `day_vs_prev_range`, `bar_range_atr`, `range_exp`, `compress6_atr`) | `ATR14 / close x 100`; `today's range so far / yesterday's range`; `(high - low) / ATR14`; `bar range / mean range of the prior 6 in-day bars` (empty before 10:20); `6-bar high-low / ATR14` | ATR14; local ratio | only `range_exp` (adapts to the last 30 min) | 14; 13; 6; 5; 4 (all GEN but 5 of `atr_d_pct`) |
| 9 | relative volume (`volumeRatio`, `rvol_day`) | `bar volume / mean of the last 20 five-min bars` (the window reaches into yesterday's close until about 11:10); mean `volumeRatio` since 09:50 | ratio | local, NOT minute-matched | 9 (1 / 8); 6 (6 / 0) |
| 10 | opening range and levels (`orb_fail_up` / `_dn`; `or_high` / `or_low_dist_atr`; `dist_pdl` / `pdh_atr`; `dist_hod` / `lod_atr`; `new_lod` / `new_hod`) | OR = 09:30-09:50 high / low; `(close - level) / ATR14`; fail = closed beyond the OR earlier today, now back inside | binary; ATR14 | no | 13 / 3; 6 / 5; 14 / 11; 7 / 7; 7 / 2 |
| 11 | market context (`spy_fo`, `breadth`, `qqq_fo`, `breadth_open`) | SPY / QQQ `(close / open - 1) x 100` at the same bar; share of names above VWAP / above their open | raw %; share | no | 56 (35 / 21); 45; 29; 29 |
| 12 | heat score (`heat`) | sum of 7 clipped pieces (e.g. `momentum x 8` clipped +-20, `vwapDistPct x 12` clipped +-12, RSI steps) + bonus, clipped +-100 | points, built on raw % | no | 6 (0 / 6) |

Read-outs the design needs:
- **Unit classes (189 module setups):** 129 use at least one raw-% move quantity on the stock, 90 at least one
  ATR14-unit quantity (56 both), 73 raw % with no ATR unit at all, 85 a raw-% SPY / QQQ filter. 26 use neither
  (RSI / flow / binary events only).
- **Generator thresholds are pooled quantiles.** `mcf/research/generator/screen.py quantile_table` takes the
  5/10/20/30 and 70/80/90/95% points of each indicator from ONE random sample of 400,000 train rows over all bar
  closes 09:50-15:00. So `Ret15mATR >= 0.16` or `BarRngATR >= 0.14` is the same cut in the OPEN window as in LATE.
  Examples in live modules: `ret3_atr` -0.069 / +0.07..+0.20; `bar_range_atr` 0.087..0.18; `range_exp` 1.1..1.9.
- **Every lab setup carries a time window, none a time scale.** Windows (bar close): 14:00-15:00 23 setups, 13:00-15:00
  22, 09:50-15:00 21, 10:30-12:00 21, 09:50-11:00 20, 09:50-10:30 18, 11:30-14:00 16, 11:00-13:00 16. 36 setups
  have a window of 3 hours or more (27 of them use a raw-% trigger): that is where a fixed cut meets the widest
  spread of volatility.
- **Already time-aware (and not in the lab frame):** `DayContext.rvol()` = cumulative volume / the 14-session
  average cumulative volume at the same minute (`mcf/data/priors.py _profile`; used by `orb20`, in-play ranks, old
  `rule` layers). `Prior.avg_move` = 14-session mean of `|close / open - 1|` per minute, index ETFs only, feeding
  `noise_band_momentum` (disabled everywhere). The arena library says it itself: "true rvol-by-time-of-day is not
  available". No time-of-day volatility profile for single stocks was found in `mcf/` (grep; only the synthetic
  data generator has one).
- **Trigger values are not journaled.** Signals store price, stop, target and quote fields; the indicator reading
  at the decision bar must be rebuilt from bars (decision bar = last complete 5-min bar at `signal_time`).

## 2. What is already known (do not repeat)

**research/tod_1216/NOTES.md** (Live, 23,630 lots, 139 setups, 2026-10-06..12-16, 51 sessions, LR8 costs in; the
ARENA rulebook from 12-02 sits inside the window; 5 scored configs):
- By entry time, pooled: open-10:30 -0.170R (4,693 lots), 10:30-12:30 -0.125 (11,076), 12:30-close -0.054 (7,861).
- Same setup, midday vs its other hours: -0.038R per trade (day t -1.36). Clearly worse at midday: 0 of 139 setups.
  A per-setup time cutoff "gained" +159R out of sample, 92% from one losing setup. Ride to 15:55: -0.004R (t -0.85).
- It split RESULTS by clock; no trigger was rescaled.

**research/bdi/timeofday/NOTES.md** (2-year backtest lab frames, 426 open sessions, 30 setups, 210 runs):
- Expectancy differs by bucket for 1 of 30 setups after Benjamini-Hochberg (RW6G1, q 0.090). One stable pattern:
  13:05-14:00 is bad for the NS2 / RW6 lineage (-0.21 to -0.23R, t -2.9 to -4.1).
- Best bucket picked on one half: +0.105R in sample, +0.015R +- 0.014 out of sample. "The session regime moves
  expectancy by ~0.45R; time of day by ~0.02R." Again results by clock, fixed triggers.

**KQ-01 (research/kestrel/runs/2026-12-27-KQ-vol-forecast/NOTES.md; 2-year history bars + Live session bars):**
- Typical next-60-min range is 0.40 / 0.30 / 0.23 / 0.18 / 0.19 x ATR14 at 09:50 / 10:30 / 11:30 / 13:00 / 14:30.
  One scale per decision time removes 22.3% of the forecast error (gate t 18.1, better on 96.5% of 115 days).
- Of the 39.6% gain of the best forecast over one-constant ATR14: clock 54%, the stock's own usual range for that
  hour 12%, opening range 13%, slope 2%, HAR 19%.
- A fitted level goes stale (frozen ATR14 scale at 0.82 of realised on the holdout, 0.62 at 13:00; one session,
  2025-04-09, = 13% of the 13:00 scale). A level from the previous 20 sessions fixed it.
- 1-minute bars are too noisy (27% have high = low); 5-minute bars over 60 minutes beat every 1-minute version.
- Live lots: next-hour range = 1.26R at 09:50-10:29 entries, 0.77R at 13:00-14:29. No usable R effect; a pooled
  "active hour" gap (-0.059R) was setup mix (-0.013R inside setups).
- Scope: unsigned RANGE of the next hour at 5 fixed times, all stocks. Not covered: signed moves, moves
  conditional on a trigger, any 5-minute bucket other than those 5 times, trigger frequency by clock.

**Indicator Explorer.** Row I8 "ATR-scaled range and intraday volatility (incl. range expansion)" in
`research/explorer/INDICATORS.md` is `open`; no `*I8*` folder exists under `research/explorer/` (done: `ind-vwap`;
claimed with PREREG only: `ind-rsi`, `ind-rvol`, `ind-or`, `ind-rs`). I8 is the Explorer's row, not Kestrel's, and
its fixed test is different: next 3-minute bar up/down on Hunch's universe, lift by time of day reported, readings
not rescaled. `ind-vwap` (298 configs, WEAK) scored "distance in 3-min ATR" and "daily-ATR distance" as fixed
readings; it noted the fresh VWAP cross is strongest 12:03-14:00 and near nothing 09:51-10:30.

**Also adjacent:** `research/ultimate_1119/round3/ULT-27` (same-half-hour return persistence, FAIL, 6 configs) is a
return-direction study, not a scale study. Fable review 2026-12-26: Live R by time of day is "nothing stable".

**NOT covered by anyone (KQ-04's room):**
1. A per-symbol or pooled 5-minute volatility profile across the whole session 09:30-16:00, walk-forward.
2. How often each fixed trigger fires by clock, and what forward move (signed and absolute, in ATR14 and in
   profile units) follows the same trigger value at 10:00 vs 14:00.
3. Whether dividing a trigger by the profile (or cutting it at per-time quantiles) makes that forward move the same
   across the clock, and whether it changes which Live lots count as "strong" readings.
4. Volume triggers against a minute-matched profile inside the lab frame (I3 `ind-rvol` is claimed for the
   next-bar test only).

## 3. Data

**1-minute bar packs** (GitHub release assets of the MCF repo, public read; `code/build_panel.py` of KQ-01):
- Tags: `bars2y-YYYY-MM` = "2-year history bars" (2025-03..2026-10, sessions to 2026-10-05; also 2024-09 / 2024-10,
  before the locked block; no tag exists for 2024-11..2025-02) and `bars-YYYY-MM` = "Live session bars"
  (2026-10-06 onward). Assets per session: `1min-<day>.parquet` (13-16 MB) and `1day-<day>.parquet` (about 4.3 MB).
  A month is 0.30-0.44 GB; 2025-03..2026-12 is about 6.6 GB of 1-minute packs.
- Schema: `symbol, ts (UTC), open, high, low, close, volume`, 09:30-15:59 ET, about 1.1M rows a session, SIP,
  split-adjusted; footer key `mcf_pack` (session, tier, universe list, fetched_at).
- How KQ-01 lists and reads: `list` = one `gh api repos/<repo>/releases/tags/<tag>` per month -> `meta/assets.json`;
  `download` = curl of `releases/download/<tag>/<name>`, size checked; `reduce` per session in 3 shards, raw pack
  deleted after; `assemble` = calendar + trailing features; `assert_unlocked` on every date. Its `LAST_DAY` is 12-24.
- Sessions: 458 packs 2025-03-03..2026-12-24, none missing (`build/sessions.csv` of KQ-01). **451 full sessions
  to 2026-12-23**: 398 on 2-year history bars (to 2026-10-05) + 53 on Live session bars. By KQ-01 block: warm-up
  21, 2025-04-01..12-31 187, 2026-01-02..06-30 123, 2026-07-01..12-23 120. Symbols per session 4,032-5,311
  (median 4,773). Not full, drop them:
  half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24; short packs 2026-12-02 (ends 12:02 ET,
  6.2 MB) and 2026-12-15 (ends 10:43 ET, 3.3 MB), still short today.
- **`bars-2026-12` now also holds 2026-12-28 and 2026-12-29 packs.** A builder must cap at 2026-12-23 in code.
- Traps on file (research/kestrel/KNOWLEDGE.md): the packs are a trailing volatility screen (a name is in a day's
  pack when its prior-14-session mean true range is about 1%+; quiet names absent, in-and-out names span gaps);
  1-8 inactive names per session (survivorship); the 2026-10-06 tier change is a change of universe build (show
  both tiers); price-basis breaks for BITI, DXD, QID, RWM, SNDK, BITO (2026-02-02, 10-06, 11-18; ratios fine,
  cents not); minute-built dollar volume = 0.79 of daily; DST weeks not specifically checked by KQ-01.
- 1day packs for sessions before 2025-05-20 were never opened by KQ-01 (their history would reach into the locked
  block); it used the `1day-2025-05-20` pack as a donor and a footer check (`min(ts) >= 2025-03-01`) before any read.
  Daily bars start 2025-03-03, so ATR14 exists from late March 2025; KQ-01 scored nothing before 2025-04-01.

**Live closed lots** (read-only `git show origin/<branch>:journal.db`, sqlite; branches in
`mcf/research/shadow_calib.py BRANCHES`): `mcf-data` (Testing H), `mcf-data-testing` (G), `-testing2`, `-explore1`,
`-livelab`, `-testingd`, `-testinge`, `-testingf`, `-gen`, and `-graveyard` (kept apart).
- Table `trades`, `run_id = 1`, run kind `paper`, `exit_time IS NOT NULL`: `strategy` (setup id), `symbol`, `side`,
  `date`, `signal_time`, `entry_time`, `entry`, `stop`, `target`, `exit`, `exit_time`, `exit_reason`, `shares`,
  `pnl`, `pnl_adj`, `r_multiple`. Stop distance = `|entry - stop|`. R after LR8 costs = `mcf.costs.with_cost_r(df)`
  (or `cost_r_lr8(df, cfg)`), never the raw `r_multiple`.
- Size: 47,822 closed lots 2026-10-06..12-24 over 57 sessions in all ten journals; 31,828 in the nine arena
  journals after counting identical signals once (key `strategy|symbol|date|signal HH:MM`, first branch keeps it).
- **The look-ahead trap: `trades.meta`.** The journal rewrites a lot's `meta` at some exits (target fills keep only
  exit info; keys `touch_fill`, `exit_parts` exist only after certain exits), so "field missing" meant "hit its
  target" and gave Kestrel-M a false +0.61 rank correlation (research/kestrel/model/PLAN.md addendum A;
  research/kestrel/fable_review_1226/REVIEW.md focus 4, about 70 scripts read it unchecked). **Safe alternative:
  `signals.info` of the same `broker_order_id`** (insert-only, written at the decision); check with
  `research/kestrel/fable_review_1226/tools/meta_audit.py` and `meta_static.py`. `stop` / `target` equal the signals
  row on 47,819 of 47,819 lots, so they are safe. Parsed `trades.meta` is still the right input for the COST of
  multi-part exits (KNOWLEDGE 2026-12-30), which `with_cost_r` on the trades frame handles.
- Second trap: journal `mfe_r` / `mae_r` count pre-fill prints of the entry minute and are empty on 2.7% of lots:
  rebuild excursions from 1-minute bars after the entry minute.
- The journals' tips now contain sessions from 2026-12-28: filter `date <= 2026-12-23` and assert it. Lots on
  2026-12-02 after 12:02 and on 2026-12-15 after 10:43 have no pack bars.
- Rule changes inside 10-06..12-23 (research/ledger.jsonl): 10-23 ST-A, 10-29 -2R latch, 10-30 cost filter, 11-12
  LR8, 11-17 half-size testing lots, 11-23 burst brake, **12-02 ARENA-U2**, 12-03 HALT-SCALE. Arena avg R per lot
  -0.172 before 12-02, -0.027 from it: split every table there.
- Helpers: `mcf/analytics/robust.py` (day t, w/o best day, w/o top 2 days), `mcf/analytics/madj.py`, `mcf/costs.py`.

## 4. Can KQ-01's holdout serve as KQ-04's once-scored holdout?

- The block: packs 2026-07-01..12-24; 5 sessions purged (07-01, 07-02, 07-06, 07-07, 07-08); scored once on 115
  sessions 2026-07-09..12-23 (62 on 2-year history bars, 53 on Live session bars). REGISTRY row KQ-15 calls it
  "spent" for range forecasts.
- What was looked at on it: the error (QLIKE) of 3 finalist forecasts and 5 baselines for the unsigned next-60-min
  range at 09:50 / 10:30 / 11:30 / 13:00 / 14:30, by time, liquidity third, tier, month and price; the skeptics'
  post-hoc reads on the same rows (73 counted over validation and holdout: re-levelled baselines, regime splits,
  traded-row subsets); the median next-hour range / (0.25 x ATR14) by decision time; and descriptive Live cuts
  (R after LR8 costs by realised and forecast range) on lots 2026-10-06..12-24.
- What was NOT looked at: any signed return, any return or range conditional on a trigger value, trigger counts by
  clock, 5-minute buckets outside those 5 times, anything "normalised trigger vs raw trigger".
- **Verdict for the author:** usable as a once-scored block for a statistic that is new (forward move after a
  trigger, raw vs clock-scaled), provided the pre-registration (a) says the block was scored once before for range
  forecasts, (b) claims nothing out of sample about the SHAPE of the clock itself (ratio of next-hour range to ATR14
  by time is already known there), (c) fits every profile and cut on sessions to 2026-06-30 with the same 5-session
  purge, and (d) keeps Live R read-outs descriptive: Live lots 10-06..12-24 have been cut by entry time in
  tod_1216, the Fable review and KQ-01, so no Live R number by clock is a first look.
- **Reserved:** every session on or after 2026-12-28 (KQ-15 frozen forward re-score of the range forecasts, KQ-17
  stale-level study). 2026-12-24 is a half-day. So the last usable session is 2026-12-23 and no clean block exists.

## 5. Build estimate (per symbol x session x 5-min bucket, 09:30-16:00, 2025-03-03..2026-12-23)

- KQ-01 pattern, measured: reduce 458 sessions in about 6 minutes with 3 parallel workers (6.62 GB downloaded,
  528M one-minute bars), assemble 75 s, peak scratch 4.0 GB, 1.5 GB kept.
- Timed today on one pack (2025-06-02, deleted after): download 13 MB in under 1 s; read 0.06 s; group to 5-minute
  OHLCV 0.2 s; 291,334 bucket rows for 4,276 symbols (68 buckets per symbol on average; the median symbol has all
  78); 4.2 MB as zstd parquet with float32 open / high / low / close / volume + bar count.
- Whole window, 451 full sessions at a median 4,773 symbols: about 145M rows, about 2.1 GB on disk (3.5 GB in RAM
  as one frame: build profiles per month or as a [session, symbol, 78] array). Cut to the ~3,050 names passing
  KQ-01's static filter (price >= $2, 20-day median dollar volume >= $5M, ATR14 >= 1% of price): about 95M rows,
  1.4 GB. Raw packs deleted as it goes: peak scratch under 3 GB.
- Estimated wall time: 5-10 minutes for download + reduce with 3-4 workers (4 cores, 15 GB RAM, 59 GB disk free),
  plus 1-2 minutes for ATR14 from the 1day packs (donor / footer rule) and trailing profiles.
- Environment: `pyarrow` is not installed (`pip install --target <scratch>/pylib pyarrow`: 186 MB, 3 s); pandas
  3.0.5 and numpy 2.5.3 are. `/home/user/kq01-scratch` is gone: only the builder code can be reused.
- Live read-out: ten journals by `git show` (seconds). Rebuilding trigger readings at each lot's decision bar needs
  the lab frame (`heat_frame` + `extra_features` + `arena.indicators.compute`) per symbol-day with 60 prior 5-min
  bars: roughly 20,000 symbol-days on 53 full Live sessions; estimated at a few minutes, not timed.

## 6. Cautions for the design (rules and prior runs)

- Report-only. Rule 26: no gate on a proven setup, no per-setup live filter, no time-of-day on/off switch. A
  rescaled trigger is at most a NEW setup idea (PROPOSALS.md), never an edit of a live one. PROT-27 untouched.
- Walk-forward profiles: earlier sessions + today's bars up to the decision minute. Use a trailing level (frozen
  scales went stale) and say how the shock sessions 2025-04-03..04-11 enter it (median vs mean).
- Clock effects that are not volatility: in-day rolling readings are empty early (`range_exp` before 10:20, `z12` /
  Bollinger before 10:45, ADX7 before 10:55); frame-level rolling readings (`volumeRatio`, `rsi`, `atrPct`,
  `pricePosition`) reach into yesterday's close until about 11:10.
- Pooled time-of-day cuts are often setup mix (KQ-01 skeptic 2): show pooled, inside setup, inside setup x time.
  Count every profile variant, bucket width, trigger and horizon as a configuration; both bar tiers separately.
