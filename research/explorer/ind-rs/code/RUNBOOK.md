Educational only — not financial advice

# I5 runbook: fetch, build, Test 1, Test 2, Test 4 (relative strength vs SPY / QQQ)

Test 3 has its own file (`RUNBOOK_T3.md`). Everything here was prepared blind and dry-run on a 40-name, 32-session sample only (`DRY=1`); no skill number exists yet.
Steps 1-4 read no outcome and may be re-run. Steps 5-9 are scoring: run each once, in this order, on the committed `PREREG.md` and code.
All numbers from these steps are **2-year backtest** bars, except the forward check (Live guesses + 2-year backtest inputs).
Times are estimates for 4 cores / 15 GB and the full pack (2025-03-03 to 2026-12-24, 200 names, 434 pack sessions, 332 test sessions, about 10.4M rows). The boosted-tree time was measured at full size on random numbers (35-40 s a version); the rest is scaled from the sample.

```bash
WT=/tmp/claude-0/-home-user-MCF/84094052-9dda-526c-94ab-2d9cac001fc1/scratchpad/wt
C=$WT/research/explorer/ind-rs/code
RES=$WT/research/explorer/ind-rs/results
D=/tmp/claude-0/-home-user-MCF/84094052-9dda-526c-94ab-2d9cac001fc1/scratchpad/data     # scratch, never in git
export MCF_ROOT=/home/user/MCF
LAST=2026-12-30        # the last COMPLETE session at fetch time
```

| # | Step | Time | Peak memory |
|---|---|---|---|
| 1 | Fetch 1-min bars (after 16:05 ET) | 30-60 min | under 1 GB |
| 2 | Build the main pack (3 workers) | 20-35 min | about 10 GB (3-4 GB a worker) |
| 3 | Build the forward pack | 2-4 min | 3-4 GB |
| 4 | Input checks (no outcome) | 5 min | 3 GB |
| 5 | T1 alone (71 configurations) | 45-60 min | 3-4 GB |
| 6 | T1 over `ret1` (21) and own-leg tables (13) + described cells | 8-12 min + 6-10 min | 4-5 GB (3 workers) |
| 7 | T2 fit (13 versions x 16 months) / bounce (3 x 16) | 2-3 h / 40-60 min | 4-5 GB |
| 8 | T2 score / forward check | 5 min / 4-6 min | 3-4 GB |
| 9 | T4 readings / models, then charts | 12-20 min / 2 min / under 1 min | 4 GB |

Do not run step 5-6 or step 9 next to the T2 fit (the trees use all 4 cores). Total about 5-7 hours.

## 1. Fetch (only after 16:05 ET; the script refuses inside 09:25-16:05 ET on weekdays)

```bash
RPM=180 THREADS=8 python $WT/research/explorer/ind-vwap/code/fetch.py $D/bars1 2025-03-03 $LAST
```
- GET only, one parquet per symbol, resumable (existing files are skipped; delete a symbol's file to refetch it). Starts after the locked block; refuses anything inside it.
- Expect `DONE 200`. If a name has no file, say so in the notes.
- Live guesses for the input check and the forward check (from git, no API call):
```bash
mkdir -p $D/guesses; for f in $(git -C $MCF_ROOT ls-tree --name-only origin/mcf-data-hunch guesses/ | grep 2026-12); do git -C $MCF_ROOT show origin/mcf-data-hunch:$f > $D/guesses/$(basename $f); done
```
  (run `git -C $MCF_ROOT fetch origin mcf-data-hunch` first so the last session's final file is there; add January files to the `grep` if `$LAST` is in January.)

## 2. Main pack (T1, T2, T4): sessions to 2026-12-24 only

```bash
END=2026-12-24 python $C/build_rs.py $D/bars1 $D/pack_rs 3
```
- Prints one line per chunk, then `DONE 434 sessions ... | readings 15 | share of name-days without a 09:50 anchor: x` (that share goes in the notes; in this number a name without any bars also counts, `t1_counts.csv` has it for names with bars only).
- If memory is tight use 2 workers (about 30-50 min).

## 3. Forward pack (only for the forward check)

```bash
ONLY_LAST=1 END=$LAST python $C/build_rs.py $D/bars1 $D/pack_rs_fwd 1
```
- `ONLY_LAST=1` builds the last 3 sessions only. On 2026-12-30 these are 12-28, 12-29, 12-30 = every session after 12-24. **If `$LAST` is later than 2026-12-30, three sessions no longer cover them all:** build the forward pack without `ONLY_LAST` instead (`END=$LAST python $C/build_rs.py $D/bars1 $D/pack_rs_fwd 3`, 20-35 min); `t2_forward.py` reads only its sessions after 12-24.

## 4. Input checks, no outcome

```bash
python $C/build_rs.py --selftest                                  # made-up bars: identities, anchor rules, no look-ahead
# only if I1's pack is on disk (it is not in $D today):  python $C/build_rs.py --parity $D/pack_rs <I1_PACK>        (add --addon only as the PREREG's fallback)
PACK=$D/pack_rs T2OUT=$D/t2_rs RES=$RES python $C/t2.py r2        # R-squared of each of the 6 removed inputs on the kept ones -> results/t2_r2.csv
PACK=$D/pack_rs T2OUT=$D/t2_rs RES=$RES GUESSES=$D/guesses python $C/t2.py parity    # pack inputs through the frozen live model vs the real p_v2 -> results/t2_parity.csv
```
- Without I1's pack the gate is the FULL number in step 8 (within +-0.0005 points of +0.3136%).

## 5. T1: each reading alone

```bash
python $C/t1.py $D/pack_rs $RES $D/t1_rs 2>&1 | tee $D/t1_rs.log
```
- 15 readings x 3 labels (next bar, first-minute "bounce", changed closes "tie") + 6 reference rows x 3 + 8 controls = 71, plus the ticker-rate second baseline for each reading that passes Holm (up to 15).
- Writes `t1_main.csv` (Holm over 15 inside each label, queue bar t >= 3.73 and the 20 x 15 bar, day-and-ticker t, without best day / top 2 days), `t1_time.csv`, `t1_daytype.csv`, `t1_nameclass.csv`, `t1_lastmin.csv`, `t1_bins.csv`, `t1_over_ticker.csv`, `t1_counts.csv` (`rs_hilo` events on untraded bars; name-days without an anchor).

## 6. T1: over the last bar, and "relative or just strong?"

```bash
python $C/t1_ret1.py  $D/pack_rs $RES $D/t1_rs 3 2>&1 | tee $D/t1_ret1.log     # -> t1_over_ret1.csv, t1_scoreboard.txt (label "WEAK (last bar only)", scoreboard cell)
python $C/t1_added.py $D/pack_rs $RES $D/t1_rs 3 2>&1 | tee $D/t1_added.log    # -> t1_over_ownleg.csv (13 tables), t1_cells.csv (32 / 160 / 96 described cells)
```

## 7. T2: on top of Hunch v2 (resumable; a killed run continues where it stopped)

```bash
export PACK=$D/pack_rs T2OUT=$D/t2_rs RES=$RES
python $C/t2.py fit    2>&1 | tee -a $D/t2_fit.log       # 13 versions x 16 months; writes $T2OUT/DONE_fit when every file exists
python $C/t2.py bounce 2>&1 | tee -a $D/t2_bounce.log    # FULL, NO-RS, PLUS on the first-minute label; writes DONE_bounce
```
- Versions: FULL, NO-RS, NO-RS-PAIR, NO-RS-RANK, PLUS, OWN950, PLACEBO, PLUS-WRONGMKT (trees + logistic), L-FULL, L-950, L-open, L-recent, L-event (logistic only).
- The placebo's session order of each month is saved in `$T2OUT/order_<month>.json`; PLUS-WRONGMKT uses the same order through `build_rs.wrongmkt`.
- Optional split over two shells (not faster on 4 cores, only for a restart plan): `PART=0 PARTS=2 python $C/t2.py fit` and `PART=1 PARTS=2 ...`.

## 8. T2: score and forward check

```bash
python $C/t2.py score 2>&1 | tee $D/t2_score.log         # needs DONE_fit and DONE_bounce
FPACK=$D/pack_rs_fwd GUESSES=$D/guesses python $C/t2_forward.py 2>&1 | tee $D/t2_forward.log
```
- `score` prints the gate line first (`results/t2_gate.txt`). If it fails: stop, look for a build bug; if none, carry both FULL numbers in every T2 sentence (PREREG "Data").
- Writes `t2_paired.csv` (primary: PLUS over FULL, FULL over NO-RS, PLUS over PLACEBO; described pairs; bounce and tie versions; each with the day-and-ticker t and "without top 2 days"), `t2_splits.csv` (time, day type, name class, last-minute-traded), `t2_months.csv`, `t2_hits.csv`, `t2_hit_gaps.csv`, `t2_folds.csv`. It prints the "another day's market leg" qualifier and the placebo control line when they apply.
- `t2_forward.py` is scored once. It writes `results/forward_sessions.txt` before any forward row is scored and stops if that file already holds another list. Line (a) = 12-10..12-24 with a t(10) interval; line (b) = one value and its sign per session after 12-24. It refits the December FULL and PLUS, checks them against the saved December predictions (max abs difference printed; 3e-08 in the dry run) and prints whether the live model changed after 12-24.

## 9. T4: stability, then charts

```bash
python $C/t4.py $D/pack_rs $D/t4_rs $RES 3 2>&1 | tee $D/t4.log            # 15 readings x (h2, h3, bar 2 alone, bar 3 alone) -> t4_months.csv, t4_horizon.csv
python $C/t4_models.py $D/pack_rs $D/t2_rs $RES 2>&1 | tee $D/t4_models.log # PLUS over FULL, FULL over NO-RS at h = 2, 3 -> t4_models_months.csv, t4_models_horizon.csv
python $C/charts.py $RES $WT/research/explorer/ind-rs/charts               # skill.png, cells.png; set TITLE1 / TITLE2 to the plain-words finding
```

## Code test (never a result)

```bash
python $C/fetch_sample.py $D/sample_bars1                                   # 40 names, 2026-11-10..12-24, 123 requests at 24 a minute; hard cap 150
ONLY_LAST=1 END=2026-12-24 python $C/build_rs.py $D/sample_bars1 $D/sample_pack 1
python $C/check_sample.py $D $C 6 9 20 45                                    # NaN-only, SPY / QQQ rows, point-in-time rebuild
END=2026-12-24 python $C/build_rs.py $D/sample_bars1 $D/sample_pack8 1      # 8 sessions for the t-scripts
DRY=1 python $C/t1.py $D/sample_pack8 $D/dry/res $D/dry/t1                   # DRY=1 on every t-script, with a scratch results dir, never $RES
```
`DRY=1` gives the sample sessions made-up month labels (two small folds), shrinks the trees to 5 rounds and prints "ran" in place of numbers. Without `DRY=1` the scripts refuse a pack that ends after 2026-12-24.

## Things to know
- The reading lists are read from the pack's `meta.json` (keys `rs`, `rs_cat`, `rs_ref`, `rs_ctl`, `own_leg`, `no_rs`, `t2`); no script types them again.
- Holm is always over 15, also in the own-leg table (13 tests) — the strict side.
- OWN950 puts `ctl_own950` in both halves of the model, as PLUS does with the 13 readings.
- The described `rs_spy950` deciles are cut on each fold's training rows.
- `ielib.py` is I1's file, unchanged. `rslib.py` holds the I5 additions (Holm, day-and-ticker t, name classes, the joint table).
- Model predictions and big arrays go to `$D/t1_rs`, `$D/t2_rs`, `$D/t4_rs` (never in git); only the CSV / TXT tables go to `results/`.
