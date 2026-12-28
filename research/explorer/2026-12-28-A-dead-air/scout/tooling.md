Educational only — not financial advice

# A18 scout 2: tooling inventory for "cost of dead air" (2026-12-28)

Read-only scouting. No study number is produced here. 0 configurations scored. Smoke tests are marked **[smoke]**.
Paths are relative to `/home/user/MCF` unless absolute. `A18S` = `/tmp/claude-0/-home-user-MCF/917e4822-6846-502e-b03a-aae23d37cc17/scratchpad/a18`.
`MAIN` = `origin/claude/intraday-trading-system-witis4` (the code branch). The working tree is the research branch.

## Six things to know first

1. **A11's saved files do NOT list every un-evaluated trigger moment.** Git holds only the per-account totals (10 rows) and the 26 hit rows behind
   the 15 missed lab days. The row-level table (1,554 of 24,739 moments) was scratch `t2/traced_DAY.parquet` and is deleted. It must be rebuilt (section A).
2. **A complete rebuild kit exists:** `research/explorer/2026-12-26-A-gen-parity/build/` (A13). It reproduced A11 exactly (1,554 of 24,739, equal in all 9 accounts).
3. **The environment is bare.** System Python 3.13 has no pyarrow / numba / alpaca-py / scipy. A venv with them is at `A18S/venv` (566 MB) **[smoke: imports OK]**.
   Use `A18S/venv/bin/python` with `PYTHONPATH=/home/user/MCF`. Do not `pip install -e` (it writes into the repo).
4. **The local clone is shallow and has no data branches.** `MAIN` history starts 2026-12-17 (54 commits). `harness.config_at()` needs a commit before each
   session's 09:30, so an as-live Session replay of 12-02..12-16 fails here ("no config commit"). Fix in a scratch clone only (section B).
5. **The research branch's `mcf/replay` is behind `MAIN`** (half-day clock fix of 12-26, 14 files differ under mcf/replay, mcf/execution, mcf/strategies).
   `research/ledger.jsonl` here stops at 12-02 (267 rows; `MAIN` has 306) and `docs/live/assignments.json` here is as of 12-02. Read both from `MAIN`.
6. **The hand-over gap is hard to tell from an ordinary slow poll. [smoke, one account-day]** Testing B 12-14: the hand-over gap is 238 s (14:25:25 -> 14:29:23).
   The gap after an ordinary 5-minute decision poll that day has a median of 182.5 s (68 polls, max 238 s), and 41 of 224 gaps are 180 s or more.
   So the hand-over added about 1 minute over what happens after every decision poll. The 19.5-minute gap is confirmed: 10:08:03 -> 10:27:32 (1,169 s).
   The study must compare each hand-over with that account's ordinary post-decision gap, or it will charge A11's "slow poll" leak to the hand-over.

## A. Offline trigger recompute (which seated setup triggered where, and was it looked at)

Engine label: **offline trigger recompute** (each setup's own `mask()` on recorded 1-minute bars), set against **Live** poll logs. No R.

### A1. What A11 saved in git (`research/explorer/2026-12-26-A-no-signal-day/`)

| File | Rows | Columns | Use for A18 |
|---|---|---|---|
| `t2_trace/never_evaluated_by_account.csv` | 9 accounts + ALL | account, moments, never_evaluated, before_first_poll, thin_name, no_poll_on_last_minute, bar_late_or_absent, stale, pct | totals only; no timestamp, setup or symbol |
| `t2_trace/missed_lab_hits.csv` | 26 | date, account, setup, symbol, adv_musd, bar_close, emit, own_last_minute, poll_on_4th, deciding_minute, poll_on_D, prev_poll, next_poll, why, quote_rows_setup_name, quote_rows_setup | joinable to gap windows, but only the silent-day cases |
| `t2_trace/missed_days_final.csv` | 18 | date, account, setup, symbol, adv_musd, bar_close, deciding_minute, prev_poll, next_poll, code, quote_rows_setup, kind, later_hits | the 18 missed setup-days (15 lab + 3 coded) |
| `t2_trace/evaluated_not_journaled.csv` | 11 | date, account, setup, symbol, tod, emit, geom_ok, side, nosig, cm, own_last_minute, D, poll, poll_on_4th, poll_on_D, ok, cause, short, exp, thin, row, journaled, held_at_poll, final_bars, bar_gap | 3 of the 11 sit after the 12-14 Testing B gap |
| `t4_coded/trace_not_journaled.csv`, `verify_t3_t4/coded_not_journaled.csv` | 30 each | setup, date, symbol, deciding_bar / bar, poll_on_it, next_poll, cause ... | hand-coded setups (BEG-GNG, orb20_a, BEG-ORB ...) |
| `t1_classes/classes.csv.gz` | 1,512 | one row per silent lab setup-day with its class | not moment-level |

Account totals (never_evaluated / moments): explore1 129 / 2,252; gen 175 / 3,774; livelab 144 / 1,896; primary 417 / 5,794; testing 126 / 1,806;
testing2 273 / 2,756; testingd 96 / 2,099; testinge 86 / 2,137; testingf 108 / 2,225; ALL 1,554 / 24,739 (6.28%).
Causes: thin name 1,244; before first poll 183; no poll on the bucket's last minute 126; bar late 1. **Only the 126 + part of the 183 are "dead air" in A18's sense**;
testing2 holds 123 of the 126.

### A2. The rebuilt row-level tables (what the study needs)

After the rebuild, scratch holds:
- `t1/hits_DAY.parquet`: date, account, setup, symbol, tod (5-minute bar START, HHMM int), emit (the row a live runner would emit after refire / first-hit rules), geom_ok, side, nosig. 58,112 rows; 24,739 with emit.
- `t2/traced_DAY.parquet`: the hit columns plus cm (bucket close, minutes since midnight), own_last_minute, D (deciding minute), poll (clock second of the deciding poll), poll_on_4th, poll_on_D, prev_poll, next_poll, ok, cause, short, exp.
  `ok == False` = never evaluated. Causes: `M2a before the first poll`, `M2b thin name ...`, `M2c no poll on the bucket's last minute`, `M1 ...`, `M4 poll flagged stale`.
- Join key to a gap window: `(account, date)` and `D` (deciding minute) inside the gap, or `prev_poll` / `next_poll` equal to the gap's edges.

Decision rule the tracer uses (and the live code, `mcf/strategies/setups.py:384 lab_decision_buckets`): a 5-minute bucket is decided only by the poll whose newest bar of that
name is the bucket's 4th minute (or, for a name with no trade in that minute, its first later bar). There is no catch-up. **[smoke]** on SPY 12-14: newest bar 10:09 -> bucket 10:05;
newest bar 10:10, 10:26 or 10:27 -> nothing. So Testing B's 19.5-minute gap lost the buckets closing 10:10, 10:15, 10:20, 10:25 for every liquid name.
Note: `research/ops/blocked_audit.md` (12-24 method note) says a bucket is only "late", not lost, if any poll lands in the next 5 minutes. The code and the smoke test say
that holds only for thin names. The study should state which rule it uses; the tracer follows the code.

### A3. Rebuild commands (A13 kit; logic unchanged, paths need editing)

The kit hard-codes `/home/user/mcf-research` (4 files) and reads `A11_S` for scratch. Copy it, never edit it in place:

```bash
A18S=/tmp/claude-0/-home-user-MCF/917e4822-6846-502e-b03a-aae23d37cc17/scratchpad/a18
S=$A18S/rebuild; K=$A18S/kit; PY=$A18S/venv/bin/python
mkdir -p $S/{uni,packs_all,pri,frames,five,t1,t2,build_tmp} && cp -r /home/user/MCF/research/explorer/2026-12-26-A-gen-parity/build $K
sed -i 's#/home/user/mcf-research#/home/user/MCF#g' $K/pop.py $K/t1_classes/*.py $K/t2_trace/tracer.py
cp $K/pins.txt $K/pop.py $S/                       # pop.py is imported from scratch (`from pop import d`)
export A11_S=$S PYTHONPATH=/home/user/MCF OMP_NUM_THREADS=1
bash $K/fetch_branches.sh $S                       # setups/, earnings/, polls/ of 9 accounts x 17 sessions (blobless depth-1 fetch, read-only)
$PY $K/get_packs.py $S                             # public release assets: 1min 11-09..12-24, 1day 12-02..12-24
$PY $K/get_inputs.py $S                            # universe.csv of each morning (gh api, GET) + FULL 12-02 / 12-15 minute bars from ALPACA (see caveat)
for d in 02 03 04 07 08 09 10 11 14 15 16 17 18 21 22 23 24; do $PY $K/build_frames.py $S 2026-12-$d; done
$PY $K/build_frames.py $S five && bash $K/run_all.sh $S        # patch, fill, recompute, calibrate, classes, validate (edit run_all.sh: python3 -> $PY)
cd $K/t2_trace && $PY run_trace.py && cd .. && $PY check_trace.py   # needs $S/hits.parquet (concat of t1/hits_*.parquet, made by calibrate.py) and mkdir $S/t2
```

- **Alpaca caveat:** `get_inputs.py` refetches all minute bars for 12-02 and 12-15 (about 5,200 symbols in 100-symbol pages, 4 threads). That is a bulk pull and the market is open.
  Do not run that part today. Options: (1) run it after 16:05 ET; (2) take the two full packs A17 is building (ask its run; do not touch its folder);
  (3) drop 12-02 and 12-15 (and say so; 12-03 and 12-16 warm-up then use the partial packs, which A2 showed matters).
- **Disk:** A11's scratch peaked at 6.8 GB, A2's at 5.9 GB. A18 has 4 GB shared, 0.6 GB already used by the venv. Poll logs are about 50 MB per session for all accounts
  (about 0.9 GB for 17), minute packs about 16 MB each (33 of them), frames are the big part. Build only the sessions that contain a gap of interest, delete `frames_v1/`, `pri_v1/` and `build_tmp/` as you go.
- **Memory / time:** `tracer.polls` caches 9 account-days; one process per day, at most 2 processes. `frame()` holds 2 days: loop by day, not by account.
- **Not covered:** 195 hand-coded setup-days (IDX, BEG-GNG, orb20_a, BEG-ORB, SR-...) are not in `hits`; A11 `t4_coded/` has separate code. Graveyard is out of A11 and A13 entirely.
- **Limit:** the recompute and Live share the same trigger code and universe file. It finds 99.7% of Live's setup + name + day signals (18,616 of 18,677).

### A4. Gap windows (the other side of the join)

- **Poll log** = data branch `polls/<day>/<HHMMSS>.jsonl.gz` (one file per ~10-15 minutes; 27 files for Testing B 12-14). One JSON line per poll:
  `t` (clock HH:MM:SS ET), `ms` (fetch time), `lms`, `n`, `got`, `fresh`, `lm` (newest minute HH:MM), `exp`, `late` {HHMM: [symbols]}, `miss`, `none_n`, `none`, `stale`, `mtm`. **[smoke: 249 polls, 09:30:01 -> 15:54:12]**
- Reader already in the repo: `mcf.replay.livecal.poll_log(branch, day)` -> tuple of (ts ET, fetch seconds, {symbol: last bar HHMM}); A11 `t2_trace/tracer.py polls(a, d)`.
- **Hand-over times:** `research/explorer/2026-12-23-A-input-capsule/t2_inputs/job_log_facts.csv` (550 rows, 11-17..12-23, 10 accounts): `day, acc, hm` = job start HHMM ET; the 2nd (and on 12-22 / 12-23 3rd)
  row per account-day is the successor job. 12-24 is missing (GitHub jobs API, `t2_inputs/fetch_jobs.py`, GET only). Hand-overs moved: about 14:18-14:29 most days, 15:36 on 12-03, 15:20 on 12-04, 14:58 on 12-15 / 12-16, 15:25 on 12-17 / 12-18, 15:07 on 12-21.
  A2's all-account figure: hand-over gap median 213 s, p90 265 s, max 395 s (225 account-sessions, 11-17..12-23, Graveyard out).
- **Already counted per account-day:** `research/ops/blocked12{03,07,10,14,17,21,24}_results.json` -> `coverage[<display name>][<day>]`: polls, first, last, max_gap_min, max_gap_at, gaps_over_3, stale_polls, decision_polled
  (and from 12-24 decision_missed, bucket_lost, bucket_late). Text in `research/ops/blocked_audit.md` (e.g. 12-14: Testing B 73 / 77 decision minutes; Testing A lost 14:30 and 14:40 on 12-11 and 12-14; 12-17: Testing A at the 15:23 hand-over; Graveyard 12-15 15:00 bucket).
  The audit calls these losses "not priceable (no signal row)". A18's job is to price them.
- A2 `t3_clock/` is a clock for the QUOTE fetch after a decision (lag p50 54 s), not a poll clock. It is not needed for counting missed polls.

## B. Turning a missed trigger into R (existing engines only, LR8 in)

| Engine (glossary name) | Entry point | Inputs | Calibration to Live | Weight |
|---|---|---|---|---|
| **Session replay**, as-live, calibrated | `python -m mcf.replay run --account A --dates D --as-live --universe live --live-cal research/replay_cal/params_v2.json --fills costs`; in code `harness.account_config(A, D, as_live=True)` -> `harness.session_inputs(cfg, D, universe="live", branch)` -> `livecal.Calibrator(params, branch, D)` -> `harness.run_session(..., hook=cal, shortable=livecal.shortable_for(...))`; R via `research/replay_cal/score.py lots()` (LR8 on the replay's own fills) | session minute pack + daily pack, frozen `setups/<day>.json`, `earnings/`, `universe.csv`, `polls/`, `quotes/` from the data branch, config commit before 09:30 | Weekly recheck 12-24 (`MAIN:research/replay_cal/weekly/2026-12-24/`, 27 sessions x 9 accounts): match 97.3%, extra 9.2%, R bias +0.024R [+0.019, +0.028] (rosier than Live), daily corr 0.99. Per account match / extra: H 96.3 / 21.9, G 96.0 / 10.7, A 96.7 / 12.5, Gen 98.5 / 3.8, C 95.8 / 9.4, B 98.1 / 7.6, D 98.5 / 7.4, E 98.0 / 4.8, F 96.5 / 10.7 | **0 in force.** `config/effective_sessions.json` still carries the 11-17 measurement (87.1% / 26.2%) -> below 95% -> 0. The 12-24 run reaches the 0.2 "partial" match bar but not 0.35 (extra > 2%, optimistic); the config was not changed (owner proposal). SRCV1: never toward any minimum |
| **FASTSIG / FASTSIG-KA** (fastval_1222; one setup alone) | `research/fastval_1222/r2/fastsig/fs_lib.py run_one(setup, account, day, out_dir, prune, cached, book, keep_from)`; KA scripts `research/fastval_1222/r4/knownanswer/scripts/` (ka_lib.py, drive_ka.py); A2's port `research/explorer/2026-12-23-A-input-capsule/t4_replay/scripts/` | a `git archive` code copy (`wt/`), a replay store (`rstore`), frame cache, SIP quotes (Alpaca GET per decision) | fastval hold-out: signals 98.2% match / 1.24% extra, lots 89.6% / 11.6%, setup bias -0.006R (upper +0.011) after a fixed -0.036R haircut. A2 (5 sessions): 94.2% / 9.0% (K2), 0.016R below Live per matched trade | **0** (A2 claims none; SRCV1) |
| **What-if** (journal run kind `whatif`) | `PaperRunner.what_if(day)` -> `mcf.backtest.engine.simulate(Signal, bars_1min, flatten, Costs.from_cfg(cfg["costs"]))` | a journaled signal row (stop, target, bar index) + that name's 1-minute bars | Backtest costs only (1 bp + 1c a side, +2c on stops; `cost_r_lr8` leaves rows without `pnl_adj` unchanged, so this is NOT LR8). `mcf/report/missed_whatif.py livel_r` adds the LIVE-L extras. Never scored against Live as an engine | 0 |

- The store / scratch paths in `fs_lib.py` (`/tmp/claude-0/-home-user/9c6fc50d.../rstore`, `wt/`) are gone. FASTSIG needs a rebuild of its caches before it runs; 12 Live setups cannot run in it (orb20_a, intraday_momentum ...).
- What-if cannot price a never-evaluated trigger directly: there is no signal row. You would have to build the `Signal` yourself (`LabStrategy._signal(ctx, bars, d5, f, i)`, setups.py:592) and call `simulate`.
  That is close to a one-off simulator and ignores the book. Prefer the Session replay route below.

### B1. Recommended route: one engine, two poll tapes (no new simulator)

The calibrated Session replay already replays the live poll schedule: `Calibrator.polls` is the tuple from `poll_log()`, and `_install_polls` moves the replay clock from live poll to live poll,
so the replay inherits every live gap ("outages and late polls = no decisions in between", `mcf/replay/livecal.py` docstring). Therefore:

- **Arm L (as published):** the live poll tape.
- **Arm F (gap filled):** the same tape with polls inserted only inside the chosen gap windows. Research-side only: build the `Calibrator`, replace `cal.polls` with the edited tuple before passing it as `hook=` (no `mcf/` edit).
- **Missed signals and R = trades and signals in F that are not in L**, matched with `research/replay_cal/score.py match()` (setup + symbol + minute), R from `lots()` (LR8).
  The real runner applies slots, the -2R per-setup stop, the cost filter, the burst brake, twin block, SHOCK-V and the halt in both arms, so the difference is already book-corrected (section C).
- Report L vs Live first (port check against `MAIN:research/replay_cal/weekly/2026-12-24/daily.csv`, as A17 pre-registered: within 2% in total, 5% per day), otherwise the difference is INFRA only.
- Apply the replay haircut from `config/effective_sessions.json`: measured optimism + `haircut_extra_r` 0.02 = about 0.044R per extra trade at the 12-24 bias.
- Each fill rule for arm F (cadence, fetch seconds, which windows) is one configuration. Pre-register it and count it. Arm F must not be described as a proposal (rule 26): it is the yardstick only.
- Cost: about 10-35 CPU-minutes and 1.5 GB RAM per account-session with the full universe (`MAIN:research/replay_weekly/RUN.md`); 4 cores, 15 GB here -> pick the account-sessions with a real gap, do not run all 153.

Setup for a replay clone (scratch only; never `git checkout` in /home/user/MCF):

```bash
C=$A18S/code; git clone -q --no-checkout --shared /home/user/MCF $C && cd $C
git remote set-url origin "$(git -C /home/user/MCF remote get-url origin)"
git fetch -q --shallow-since=2026-11-10 origin claude/intraday-trading-system-witis4:refs/remotes/origin/main && git checkout -q origin/main
git fetch -q --depth 1 origin '+refs/heads/mcf-data*:refs/remotes/origin/mcf-data*'      # harness reads origin/mcf-data[-<account>] with `git show`
export MCF_REPLAY_STORE=$A18S/rstore PYTHONPATH=$C; cd $C
$PY -m mcf.replay run --account explore1 --dates 2026-12-14 --as-live --universe live --live-cal research/replay_cal/params_v2.json --fills costs --jobs 1 --label a18-L --out $A18S/runs
```
(Not run here: too costly for a scout. The depth-1 data-branch fetch and `git archive` of one account-day took 11 s and 4.7 MB **[smoke]**; pack fetch `store.fetch_pack(date)` took 0.8 s for 15.6 MB, 5,200 symbols, 1,235,249 rows, 09:30-15:59 **[smoke]**.)

Known engine faults to carry (A2 / A17): **F1** the published 12-02 and 12-15 minute packs stop at 12:02 and 10:43 ET, and damage 12-03 / 12-16 through the look-back;
**F2** `harness.config_at()` skips `config/account_primary.yaml`, so Testing H replays from 12-02 use 77 slots and 0.25% risk instead of 400 and 0.125% (its extra is 21.9%). Fix F2 in the research-side wrapper (merge the file yourself) or leave Testing H out and say so.
`mcf.replay.packs build` rebuilds a full pack but is a bulk Alpaca pull: not during market hours.

## C. The repo's "corrected what-if"

`mcf/report/c3score.py:135 whatif_corrected(w, key=("symbol", "date"), haircut=0.05)` -> dict(raw_n, raw_r, n, r, dropped_unfillable, dropped_dupes, haircut_r). **[smoke: 3 rows -> 1 kept, 1 unfillable, 1 duplicate]**

It corrects three things, in this order:
1. **Unfillable rows dropped:** skip reason matching `spread | borrow | ETB | shortable | halt | through stop/target | reject | no quote | price below minimum | buying_power | broker code 4xxxxxxx | missed`.
2. **First signal per name-day only** (sorted by entry_time): repeats on the same symbol and day are dropped. This is a crude stand-in for "already in symbol" / stacking.
3. **Each remaining R loses its quoted spread in R** (`spread_bps x entry / |entry - stop|`) **and a flat 0.05R haircut.**

It does NOT model: seats / slots, the -2R per-setup daily stop, the cost filter (0.15R), the burst brake (30 entries in 10 minutes), twin block, SHOCK-V, the account halt, or any shrinkage.
Input columns: symbol, date, entry, stop, shares, pnl_adj or pnl (or r_multiple for journal what-if rows), optional reason or meta (`status=..;why=..`), spread_bps, entry_time.
Used by `mcf/report/daily_review.py`, `research/bdi/*/giveback/*.py`, `research/bdi/1212/caps.py`, tests `tests/test_c3_epoch_rot_score.py`, `tests/test_w8_dataquality.py`.

How to apply it to missed signals:
- Build one row per missed signal with the columns above (R from the engine of section B, quoted spread from the replay's quote or 0), give `reason=""` (a gap is not an unfillable skip), key `("symbol", "date")`
  per account, call `whatif_corrected`, and always print raw next to corrected.
- If the R comes from the arm F minus arm L replay difference, the book rules are already in. Then use `whatif_corrected` only as the report format (spread is already in replay fills: pass spread_bps = 0)
  and say that the 0.05R haircut is stacked on, or replaced by, the 0.044R replay haircut. Choose one before scoring and write it down.
- Never write "the gap cost us X R" from the raw sum. Say: "corrected what-if, Session replay, n signals, R, after: unfillable out, first per name-day, spread, haircut; book rules by the replay runner".
- `mcf/report/missed_whatif.py` (TOP30 missed log) is a second what-if reporter: skipped Live signals of the top-30 setups with what-if R after LIVE-L costs. It needs a signal row, so it never sees a gap.

Record statistics for any setup cited: `mcf/analytics/robust.py` `day_t(day_means)`, `by_day(rows[date, trades, total R])`, `wo_top_days(days, k)`, `day_t_daily(days)` (`days` = {date: [trades, total R]}). **[smoke: day_t OK]**
Costs: `mcf.costs.cost_r_lr8(df, cfg)`, `with_cost_r(df)`; Live rows in `research/explorer/2026-12-24-A-seat-use/data/trades.csv.gz` already carry LR8 R.

## D. Seats live 12-02..12-24 and rule changes

- **Authoritative seat source:** each account's data branch `setups/<day>.json` (the frozen `strategies` block that traded; fetched by `fetch_branches.sh` into `S/live/<account>/setups/`).
- **Ready table in git:** `research/explorer/2026-12-24-A-seat-use/data/setup_sessions.csv.gz` (10,280 rows, 10-06..12-24): date, account, setup, seated, trades, r (LR8), seat_inferred, 18 `sig_*` skip counts, signals, active, family, arena.
  In the window: 3,827 seated rows, 0 inferred, 17 sessions, 224 distinct non-Graveyard setups. A13's `pop.py` turns it into the 3,010 non-Graveyard seats (195 coded, 2,815 lab) with the frozen block attached.
- Also there: `signals_arena.csv.gz` (29,580 Live signal rows 12-02..12-24, non-Graveyard: date, ts, symbol, setup, side, status, reason, ref_price, bucket, account) and `trades.csv.gz` (47,822 Live trades with LR8 r).
- Seats per account and session (not inferred):

| Session | B explore1 | Gen | Graveyard | C livelab | H primary | G testing | A testing2 | D | E | F |
|---|---|---|---|---|---|---|---|---|---|---|
| 12-02 | 19 | 24 | 34 | 19 | 16 | 17 | 19 | 19 | 18 | 18 |
| 12-03, 12-04 | 19 | 29 | 40 | 18 | 15 | 17 | 18 | 18 | 17 | 17 |
| 12-07, 12-08 | 25 | 33 | 40 | 18 | 15 | 17 | 15 | 17 | 25 | 15 |
| 12-09 | 25 | 33 | 44 | 18 | 14 | 17 | 15 | 16 | 23 | 15 |
| 12-10, 12-11 | 25 | 31 | 44 | 18 | 14 | 17 | 16 | 17 | 23 | 15 |
| 12-14 | 25 | 31 | 45 | 18 | 13 | 16 | 15 | 17 | 23 | 15 |
| 12-15, 12-16 | 25 | 28 | 52 | 22 | 13 | 13 | 17 | 17 | 22 | 19 |
| 12-17, 12-18 | 25 | 28 | 51 | 23 | 13 | 14 | 18 | 19 | 22 | 20 |
| 12-21..12-24 | 24 | 27 | 60 | 23 | 13 | 18 | 14 | 22 | 22 | 19 |

- **Ledger entries effective in the window** (read `git show MAIN:research/ledger.jsonl`; 306 rows; key `effective`):

| Effective | Id | What |
|---|---|---|
| 12-02 | 2026-12-02-arena-u2-rules, -shock-v, -map, -top30-priority, -retire-primary-ondeck | ARENA: one rulebook (1R = 0.125%, 400 slots, -2R per-setup stop on closed R, -20R halt, SHOCK-V, cost filter 0.15R), 26 moves, TOP30 priority |
| 12-02 | 2026-12-02-sr-steady1201-live-test | 3 SR- setups start (B, C and one more) |
| 12-03 | 2026-12-03-halt-scale-1202 | -2R stop on closed + open R; fixed -20R halt replaced by 2.5R x setups (not Gen / Graveyard) |
| 12-03 | 2026-12-03-rot-b4, -gen-weekly-1202 | 6 to Graveyard, 2 moves; 5 new Generator setups |
| 12-07 | 2026-12-07-l3-copies-gy, -friday-review-1204, -seatfill-1204 (+ -fix), -gy-archive-1206, -seatfill-1206, 2026-12-04-gen-extra-1204 | Friday moves, 10 + 6 seat fills in B and E, 5 more Generator setups |
| 12-09 | 2026-12-09-rot-b5 | 4 copies to Graveyard; Testing A shadow lane grows to 46 setups |
| 12-10 | 2026-12-10-seatfill-1209 | 2 Generator setups to testing accounts |
| **12-11** | **2026-12-11-ops-poll-a1210-shadow-deadline** | **Poll timing, Testing A:** the shadow lane added 1-2 minutes to every other decision poll; 7 decision minutes missed on 12-10 (6 slow cycle + 1 hand-over). Lane now yields |
| 12-14 | 2026-12-14-friday-review-1211 | 2 to Graveyard, 2 retired |
| **12-15** | **2026-12-15-ops-poll-a1214-shadow-cut** | **Poll timing, Testing A hand-over:** the successor job's first decision poll took 382 s on 12-11 and 12-14, so 14:40 was never polled. Lane now cut at 200 s |
| 12-15 | 2026-12-15-genmove-1214, -rot-b6, -gen-batch-10 | 2 Generator setups to C, 7 to Graveyard, 10 new GEN setups in A, F, C |
| 12-17 | 2026-12-17-st1-revive, -wbdeploy-1216 | 1 revival to G, 5 Workbench copies in A, C, D, F |
| 12-21 | 2026-12-21-friday-review-1218, -rot-b7, -origvar-1218, -gen-weekly-1220, -gen-fill-1221 | 8 + 6 to Graveyard, 1 + 5 + 9 new setups |
| 12-24 | 2026-12-24-accel-*, -fastval-1222, -inv-1214-close | research / reporting only; 12-24 is a half day (close 13:00, flatten 12:55) |
| after | 2026-12-24-accel-latestart (from 12-28), 2026-12-28-rot-b8, -gen-weekly-1227 | late-start alert only; next rotation |

- The two OPS-POLL entries mean Testing A's dead air before 12-11 and at the hand-over before 12-15 had a cause that is already fixed. Report Testing A before and after those dates apart.
- Late starts (not hand-overs, but dead air before the first poll): all accounts about 10:03 on 12-03, 09:45 on 12-04, 09:52-09:55 on 12-17 / 12-18, 09:34 on 12-21 (`job_log_facts.csv`; A11's 183 "before the first poll").
- Other operational facts in the window: universe built after the open on 12-03, 12-04, 12-17, 12-18, 12-21; 12-24 connect timeouts at 11:09-11:11 in one account (blocked_audit.md 12-24).

## E. Smoke tests run (all cheap, nothing scored)

| Test | Result |
|---|---|
| venv imports (pyarrow 27.0, numba 0.68.1, pandas 3.0.5, numpy 2.5.3, alpaca-py, scipy) | OK. Versions are newer than whatever A11 used; watch for pandas 3 differences in the kit's dense code |
| Blobless depth-1 fetch of `mcf-data-explore1`, `git archive` of setups / earnings / polls for 12-14 | 11 s, 4.7 MB, 27 poll files |
| Poll log parse, Testing B 12-14 | 249 polls; gap 10:08:03 -> 10:27:32 = 1,169 s; hand-over 14:25:25 -> 14:29:23 = 238 s; median gap after a decision poll 182.5 s; 136 of 360 minutes 09:50-15:49 never the newest bar |
| `store.fetch_pack(2026-12-14)` + `read_pack` | 15.6 MB, 5,200 symbols, 1,235,249 rows, columns symbol, ts, open, high, low, close, volume |
| `lab_decision_buckets` on SPY around the gap | newest bar 10:09 -> [10:05]; 10:08, 10:10, 10:26, 10:27 -> [] |
| `whatif_corrected` on 3 toy rows | raw 3 / +0.5R -> kept 1, 1 unfillable, 1 duplicate, spread and 0.05R taken off |
| `robust.day_t` | OK (`wo_top_days` wants {date: [trades, total R]}) |

Left in scratch for the next agent: `A18S/venv/`, `A18S/scout2/packs_all/1min-2026-12-14.parquet`, `A18S/scout2/build_tmp/x/` (Testing B 12-14 setups, earnings, polls), `A18S/scout2/ledger_main.jsonl`.

## F. Could not be done / open points

- The Session replay and the full A13 rebuild were not run (cost, and the 12-02 / 12-15 refetch is a bulk Alpaca pull during market hours). The commands above are read from the code, not executed end to end.
- The kit was written against older library versions; the first full run may need small fixes. Check it against A11's table with `check_trace.py` before using any row.
- Graveyard has no recompute (A11 / A13 left it out) and FASTSIG never covered it. The Session replay can run it (`--graveyard` in the weekly job), uncalibrated.
- Hand-over times for 12-24 are not in `job_log_facts.csv`.
- The 12-24 audit's "late, not lost" rule disagrees with `lab_decision_buckets` for liquid names; settle it before counting.
