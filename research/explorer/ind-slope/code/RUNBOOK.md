Educational only — not financial advice

# I9 slope / trend runbook: everything after 16:05 ET, in order

Prepared blind. Every dry run so far used the 40-name sample with outcome labels (or R) shuffled within day; no real skill number exists.
Steps 0-6 read no outcome and may be re-run. **Steps 7-17 are scoring steps: run each ONCE, in this order, on the committed `PREREG.md` and code.**
A bug fix after a scoring step means a re-run recorded in `AMENDMENTS.md` with both numbers.
Sources are never mixed: T1 / T2 / T4 = **2-year backtest** bars; forward check = Live guesses + 2-year backtest inputs; T3 = **Live** (LR8 costs), **Live Graveyard** (separate) and the **2-year screen, 200 Hunch names** (separate, screen costs).

```bash
export MCF_ROOT=/home/user/MCF WT=/home/user/MCF/.wt-research
export D=/tmp/claude-0/-home-user-MCF/4e4d724d-1b91-5240-9d3c-4a9f19580b04/scratchpad/data     # scratch, never in git
export C=$WT/research/explorer/ind-slope/code RES=$WT/research/explorer/ind-slope/results
export PYTHONDONTWRITEBYTECODE=1 END=2026-12-30                                              # END = the last session of the plan (pack, Live window, rule lists)
export PACK=$D/pack_slope T2OUT=$D/t2_slope GUESSES=$D/hunch/guesses
unset DRY SAMPLE                                                                             # the real run; the scripts refuse a sample pack without DRY=1
```

Machine: 4 cores, 15 GB. Times are estimates scaled from the sample and from I5's runbook unless marked "measured".

| # | Step | Scoring? | Configs | Time | Peak memory | May run next to |
|---|---|---|---|---|---|---|
| 0 | Self-tests, journals, Live guesses (no market data) | no | 0 | 5 min | 1 GB | step 1 |
| 1 | Full 1-min fetch, 200 names, 2025-03-03..2026-12-30 (**after 16:05 ET**) | no | 0 | 30-60 min | under 1 GB | step 0 only (no second Alpaca pull) |
| 2 | T3 Live bar fetch (**after 16:05 ET**, after step 1 has finished) | no | 0 | 15-20 min | under 1 GB | step 3 |
| 3 | Pack build, 3 workers | no | 0 | 20-30 min | about 10 GB | step 2 |
| 4 | Forward pack | — | 0 | not needed | — | — |
| 5 | Input checks: pack check, parity | no | 0 | 10-15 min | 3-4 GB | step 6 |
| 6 | T3 prep without R: readings at entry + cut-off check; screen frames + context | no | 0 | 12-18 min + 3-5 min | 1.5 GB + 2 GB | step 5 |
| 7 | **T1** each reading alone, 3 workers | **yes** | 21 | 5-8 min | 4-5 GB | step 9 (one core) |
| 8 | **T1 added**, 3 workers | **yes** | 73 | 7-12 min | 4-5 GB | step 9 (one core) |
| 9 | **T3 Live**: first R load, then score | **yes** | 36 | 3-5 min | 1.5 GB | steps 7, 8 or 11 |
| 10 | **T3 screen**: signals (first screen R), input check, score | **yes** | 12 | 8-16 min with `WORKERS=1` | 1.5 GB | step 11 (the fourth core) |
| 11 | **T2 fit**, 5 versions x 16 months, 3 threads | **yes** | 5 | 75-95 min (93 min measured at 2 threads on random arrays) | 3-4 GB | steps 9, 10 only. Never T1 or T4 |
| 12 | **T2 score** (gate first) | **yes** | 6 | 3-6 min | 2 GB | nothing |
| 13 | **Forward check** | **yes, once** | 2 | under 1 min | 1 GB | nothing |
| 14 | STRONG safeguard refit — only if step 12 prints the trigger AND T1 has a reading at t >= 3.73 | conditional | 2 | 30-50 min | 3-4 GB | step 15 must wait |
| 15 | **T4** readings, 3 workers | **yes** | 60 | 8-15 min | 4-5 GB | not next to steps 11, 14 |
| 16 | **T4 models** | **yes** | 4 | 1-2 min | 2 GB | step 15 |
| 17 | Charts | no | 0 | under 1 min | under 1 GB | anything |

**Planned configurations: T1 94 + T2 13 (15 with the safeguard) + T3 48 + T4 64 = 219 (221).** Each script prints its own count; dropped or failed ones stay counted.
Wall time after the pack exists: about 2 h 15 to 3 h (budget 3 h 30). With the fetch and build: about 3 h 15 to 4 h 30 from 16:05 ET.

## 0. Self-tests, journals, Live guesses (any time; no Alpaca request)

```bash
python $C/build_slope.py --selftest                       # made-up bars: hand re-computation, flat price = 0, late first trade, no look-ahead
python $C/t3_entry.py --selftest && python $C/t3_live.py selftest $RES
bash $C/t3_refresh_journals.sh $D/journals                # git fetch + git show of the mcf-data* branches; Graveyard in its own folder
git -C $MCF_ROOT fetch origin mcf-data-hunch
mkdir -p $D/hunch && git -C $MCF_ROOT archive origin/mcf-data-hunch guesses | tar -x -C $D/hunch --wildcards 'guesses/2026-12-*'
python $C/fetch_live.py plan $D/journals $D/live1         # request count only (expected: at most 2,706)
```
- The two T3 lists are already in `results/` (`t3_live_rules.csv` 314 setups, `t3_live_rule_changes.csv` 182 rows), written before any R. Re-run them only if the journals show a setup that is not in the list (`RUNBOOK_T3_LIVE.md` steps 1-2); a new setup is classed blind, before step 9.
- `END=2026-12-30` holds for the Live window too: trades of 12-31 are dropped and counted. Say so next to the Live numbers ("Live to 2026-12-30").

## 1. Full fetch (only after 16:05 ET; the script refuses inside 09:25-16:05 ET on weekdays at start)

```bash
RPM=180 THREADS=8 python $WT/research/explorer/ind-vwap/code/fetch.py $D/bars1 2025-03-03 2026-12-30 2>&1 | tee $D/fetch_bars1.log
```
- Alpaca GET only, one parquet per symbol, resumable (existing files are skipped). About 3,700-4,000 requests (estimate). Expect `DONE 200`; a name without a file goes in the notes.
- Starts after the locked block (2024-11-01..2025-02-28) and refuses anything inside it.
- **Do not run step 2 at the same time:** 180 + 150 requests a minute is over the account's limit. The fetcher only checks the clock at its start, so start it after 16:05 ET and never before 09:25 ET of a later session.

## 2. T3 Live bars (after step 1 has printed DONE; refuses 09:25-16:05 ET, at start and before every request)

```bash
python $C/fetch_live.py run $D/journals $D/live1 2>&1 | tee $D/fetch_live1.log
```
- At most 2,706 GET requests (1-min raw bars of 24,838 symbol-days, the two prior sessions' 5-min bars, daily bars from 2026-08-24), one thread, 150 a minute. Resumable.

## 3. Pack build (next to step 2)

```bash
python $C/build_slope.py $D/bars1 $PACK 3 2>&1 | tee $D/build_slope.log
```
- One line per chunk (14 chunks), then `DONE 437 sessions 2025-04-04 2026-12-30 | readings 15 | ... share of name-days without a 09:50 anchor: x` (the session count and that share go in the notes).
- If memory is tight: 2 workers (30-45 min, about 7 GB). Disk: about 2.8 GB.

## 4. Forward pack: not needed

The main pack runs to 12-30, so the sessions 12-28..12-30 are rows of its December fold (fitted before 2026-12-01). `t2_forward.py` reads them from there. Nothing to build.

## 5. Input checks (no outcome)

```bash
PACK_NAME=pack_slope BARS_NAME=bars1 python $C/check_sample.py $D $C 6 20 126 2>&1 | tee $D/check_full.log     # coverage, near-duplicates (1.0M random rows), warm-up, cut-off test
python $C/t2.py parity 2>&1 | tee $D/t2_parity.log                                                          # pack inputs through the frozen live v2 against the Live p_v2
```
- `check_sample.py` must end with `grids that differed after a cut: none` for the 13 new readings, the control and `raw_p950`. Its coverage and near-duplicate tables (`$D/pack_slope_coverage.csv`, `_neardup.csv`) go in the notes; on the sample `s_pema21` was a near-duplicate of v2's `rsi14` (0.98).
- It rebuilds the last 3 sessions four times (about 2 min each, one worker). Stop here if a cut-off cell differs.
- Parity on the sample: corr 0.994, same side 96.5%. A much lower figure on the full pack = stop and look at the build.

## 6. T3 preparation that reads no R (next to step 5)

```bash
WORKERS=2 python $C/t3_entry.py $D/journals $D/live1 $D/t3live 2>&1 | tee $D/t3_entry.log && python $C/t3_entry.py --cutcheck $D/live1
WORKERS=2 python $C/t3_screen_build_frames.py $D/t3screen b1 $D/bars1
WORKERS=2 python $C/t3_screen_build_frames.py $D/t3screen b2 $D/bars1
python $C/t3_screen_build_context.py $D/t3screen
```
- `t3_entry.py` selects ids, setup, side, date, symbol and signal time only. The coverage table it prints (trades without bars, split drops, signals outside 09:50..15:00) goes in the notes.
- The screen needs no request of its own: it reads `$D/bars1` (blocks 2025-12-01..2026-03-31 and 2026-07-01..2026-09-15). `$D/t3screen` must be a new folder (the dry run used `$D/t3screen_dry`).

## 7-8. T1 (scoring; 3 workers; not next to the T2 fit)

```bash
python $C/t1.py       $PACK $RES $D/t1_slope 3 2>&1 | tee $D/t1.log         # 21 configs
python $C/t1_added.py $PACK $RES $D/t1_slope 3 2>&1 | tee $D/t1_added.log   # 73 configs; same three folders
```
- Holm over 15 (first step |t| >= 2.96), queue bar t >= 3.73, the 20 x 15 bar next to it. `t1_summary.csv` holds the numbers every T1-pass sentence must carry; `t1_scoreboard.txt` the scoreboard cell and the three fixed labels.
- Late run only: `SKIP_REF_EXTRA=1` on `t1_added.py` is the PREREG's cut no. 2 (64 scored, 9 dropped, still 73 counted).

## 9. T3 Live (scoring; one core; may run next to step 7, 8 or 11)

```bash
python $C/t3_live.py features $D/journals $D/t3live $RES        # FIRST R load (LR8, with_cost_r); refuses without the two lists
python $C/t3_live.py test $D/t3live $RES 2>&1 | tee $D/t3_live.log   # 36 configs
```
- 24 main slopes (6 readings x USES / NOT x Live, Live Graveyard; the 4 Live primaries carry Holm over 4 and the wording) + 8 primary checks + 4 subgroups. Live and Live Graveyard are separate tables.
- Quote the rule changes of `results/t3_live_rule_changes.csv` next to every Live number (the script prints the key dates).

## 10. T3 2-year screen (scoring; on the fourth core next to step 11)

```bash
WORKERS=1 python $C/t3_screen_build_signals.py $D/t3screen $RES 2>&1 | tee $D/t3_screen_signals.log   # first step that puts screen R next to a reading
python $C/t3_screen_check.py $D/t3screen $D/bars1                                                   # inputs only: hand re-computation, cut-off tests
python $C/t3_screen.py $D/t3screen $RES 2>&1 | tee $D/t3_screen.log                                    # 12 configs
```
- `EXTRA=1` on the last line would add 8 rows marked [added] and counted. Leave it off.
- **If it does not fit:** it should (about 10-20 min in all, no request). If the frames cannot be built or the run is late, the only honest smaller version is the PREREG's cut no. 3: the screen is reported as **"not run"** with the reason, and its 12 configurations stay counted as dropped. Do not score a part of the months or a part of the names: the scored months (2026-01, 02, 03, 08, 09-01..15) are fixed, and a subset would be a new, unplanned test.

## 11. T2 fit (scoring; 3 threads; only steps 9-10 next to it)

```bash
python $C/t2.py fit 2>&1 | tee -a $D/t2_fit.log     # 5 versions x 16 months; resumable: after a kill, run the same line again
```
- Must end with `fit complete (DONE_fit written)`. PLACEBO's session swap is saved in `$T2OUT/order_<month>.json`.
- If the trees cannot finish in the time given: the PREREG's fallback (logistic-only versions, verdict at most WEAK) has no switch in the code; it would be an amendment.

## 12. T2 score (scoring; the gate comes first)

```bash
python $C/t2.py score 2>&1 | tee $D/t2_score.log    # 6 configs
```
- **Gate:** FULL over the base rate on the rows to 12-24 must be within +-0.0005 points of I1's +0.3136%. On a FAIL the script now prints the gate line only and stops; no other T2 number is printed or written. Look for a build bug. Only if the cause is shown to be refetched bars: record it in `AMENDMENTS.md`, run `GATE_REFETCHED=1 python $C/t2.py score`, and carry both FULL numbers in every T2 sentence.
- Writes `t2_gate.txt`, `t2_paired.csv`, `t2_splits.csv`, `t2_hits.csv`, `t2_hit_gaps.csv`, `t2_months.csv`, `t2_folds.csv`, `t2_verdict.csv`.
- The T1 half of the verdict (a reading at t >= 3.73 for STRONG, Holm over 15 for WEAK) is read from `t1_main.csv` by hand.

## 13. Forward check (scored once, no verdict weight)

```bash
python $C/t2_forward.py 2>&1 | tee $D/t2_forward.log    # 2 configs (line a: 12-10..12-24; line b: 12-28..12-30, values and sign only)
```
- Writes `results/forward_sessions.txt` before scoring and refuses a second run with another list.

## 14. STRONG safeguard (conditional; outside the 3.5 hours)

```bash
python $C/t2.py safeguard PLUS FULL       # or: safeguard FULL NOSLOPE — the pair that step 12 named
python $C/t2.py score                     # again; adds the refit row
```
- Only if step 12 prints "STRONG SAFEGUARD TRIGGERED" and `t1_main.csv` has a reading with `pass_queue_bar`. 2 configurations. If both pairs trigger, the third refit is marked [added].

## 15-17. T4 and charts (after the T2 fit has finished)

```bash
python $C/t4.py        $PACK $D/t4_slope $RES 3 2>&1 | tee $D/t4.log          # 60 configs
python $C/t4_models.py $PACK $T2OUT $RES       2>&1 | tee $D/t4_models.log   # 4 configs
python $C/charts.py $RES $WT/research/explorer/ind-slope/charts              # 0 configs
```

## What may run in parallel on the 4 cores

| Window | Cores 1-3 | Core 4 |
|---|---|---|
| Fetch (30-60 min) | step 1 (network, about one core) | step 0 |
| Build (20-30 min) | step 3, 3 workers | step 2 (network) |
| Checks (12-18 min) | step 6, 2 workers | step 5 |
| T1 (12-20 min) | steps 7 then 8, 3 workers | step 9 |
| T2 fit (75-95 min) | step 11, 3 threads | step 10 with `WORKERS=1`, then idle |
| Finish (15-25 min) | step 12, 13, then 15 with 3 workers | step 16, 17 |

## Before the write-up

- `git status` in `$WT`: only `research/explorer/ind-slope/` changes; no parquet, pack, pickle or scratch file; CSV results under 300 KB each.
- Every number carries its source name, the configuration count (219 or 221, plus anything [added]), and for T1 / T2 the day-clustered t, the day-and-ticker t, and the values without the best day and without the top 2 days.
- Open points to say with the result: `s_pema21` nearly duplicates v2's `rsi14`; NOSLOPE understates what v2 gets from slope (the back door, NOSLOPE-W); the Live window ends 12-30 and is classed by today's rules; Hunch's own inputs back-fill the bars before a name's first trade (v2's behaviour, left as built).
