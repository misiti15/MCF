Educational only — not financial advice

# I5 Test 3 runbook (relative strength at entry: Live, Live Graveyard, 2-year screen)

Everything here is prepared blind. Until step 5 no script reads R. Steps 1-4 may be re-run freely; steps 5-6 and 9-10 are scoring and run once.
All numbers stay labelled by source: Live (LR8 costs), Live Graveyard, 2-year screen (screen costs). Never pooled.

```bash
WT=/tmp/claude-0/-home-user-MCF/84094052-9dda-526c-94ab-2d9cac001fc1/scratchpad/wt
C=$WT/research/explorer/ind-rs/code
RES=$WT/research/explorer/ind-rs/results
S=/tmp/claude-0/-home-user-MCF/84094052-9dda-526c-94ab-2d9cac001fc1/scratchpad/data
B1=$S/bars1            # the coordinator's 1-min pull of Hunch's 200 names (code/fetch.py layout), through the last complete session
export MCF_ROOT=/home/user/MCF PYTHONDONTWRITEBYTECODE=1
export END=2026-12-30  # the last COMPLETE Live session (2026-12-29 if the journals are not re-extracted)
```

## Before anything (no market data, no R; safe at any hour)
```bash
python $C/rs_entry.py --selftest        # reading at entry: identities, anchor rules, no look-ahead, on made-up bars (2 s)
python $C/t3_live.py selftest           # the whole Live scoring path on made-up trades with a planted slope (30 s)
```

## Live and Live Graveyard

| # | Step | Command | Time | Disk |
|---|---|---|---|---|
| 0 | Re-extract the journals after the close (12-30 was partial). Wait for the end-of-day journal commits (check the times printed) | `bash $C/refresh_journals.sh $S/journals` | 1 min | 0.25 GB (replaces the files there) |
| 1 | Fetch 1-min bars for every traded symbol-day + SPY + QQQ. **Only after 16:05 ET** (the script refuses 09:25-16:05) | `python $C/fetch_live.py $S/journals $S/live1` | 5-10 min | about 0.3 GB |
| 2 | Leveraged / inverse symbol list, before R (1 read-only GET of asset names) | `ASSETS=1 python $C/t3_levinv.py $S/journals $RES` | 5 s | - |
| 3 | Readings at entry, blind (SQL reads ids, setup, side, date, symbol, signal time only) | `python $C/t3_entry.py $S/journals $S/live1 $B1 $S/t3live` | 2-3 min | 10 MB |
| 4 | Read the coverage it prints: trades without bars, signals before 09:51, no 09:50 anchor, reading age | (same output; also `$S/t3live/t3_entry_coverage.csv`) | - | - |
| 5 | **First R load:** join R after costs (LR8, `with_cost_r`) to the readings. Refuses if the rule list or the leveraged list is missing | `python $C/t3_live.py features $S/journals $S/t3live $RES` | 1 min | 10 MB |
| 6 | Score Live and Live Graveyard (separate rows of the same tables) | `python $C/t3_live.py test $S/t3live $RES \| tee $S/t3live/t3_live.log` | 2-4 min | - |

What step 1 fetches (counted on the 13:15 ET snapshot; the full 12-30 session adds a few hundred symbol-days):
- 24,658 symbol-days: 24,591 traded (Live 17,966; Graveyard adds 6,625) plus SPY and QQQ on all 60 days; 2,393 symbols.
- Nothing is cached. About 440 calls of 60 symbols, about 1,300 requests with paging.
- `fetch_live.py` skips days already on disk, so delete `$S/live1/2026-12-30.parquet` if it was fetched from the partial journals.

Notes for steps 3-6:
- `$B1` is needed only for the described reading `rs_open_univ` (median of Hunch's 200 names at the same minute). With `none` in its place that reading stays missing; nothing else changes. `$B1` must reach `$END`.
- Setups that appear in the re-extracted journals but not in `results/t3_live_rules.csv` are left out and counted ("UNCLASSIFIED" in `t3_live_coverage.csv`). To class them first, blind: `python $C/t3_live_rules.py $S/journals $RES/t3_live_rules.csv $RES/t3_live_rules.csv` is NOT safe (it rewrites hand-read rows); write to a new file and add only the new setups by hand.
- Step 6 writes `t3_live_coverage.csv`, `t3_live_main.csv` (20 slopes; the 4 primary ones carry `p_holm4` and the wording), `t3_live_primary_checks.csv` (4 one-per-bet, 4 same-bar, 4 without leveraged / inverse), `t3_live_subgroups.csv` (8), `t3_live_splits.csv`, `t3_live_thirds.csv`.
- Every slope row carries: day-clustered t ("day t"), p from t with (days - 1) df, day-and-ticker t, best day and its share, slope without the best day, without the top 2 days, without 2026-11-25. Splits: before / from 12-02, to 12-24 only, long / short.
- "Too few to test" is flagged per row (fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 sessions); the row is still printed and counted.
- Rule changes inside the window: `results/t3_live_rule_changes.csv` (quote next to every Live number).

## 2-year screen: the pre-registered form (Hunch's 200 names)

Nothing is downloaded: the 1-min bars come from `$B1` (it must hold 2025-12-01 to 2026-09-15). Months as I1: scored 2026-01, 02, 03, 08 and 09-01..15; 2025-12 and 2026-07 are warm-up. The locked block is never read.

| # | Step | Command | Time (4 cores) | Disk |
|---|---|---|---|---|
| 7a | Frames, tail bars and relative-strength legs, block 1 (Dec-Mar) | `python $C/t3_screen_build_frames.py $S/screen b1 hunch200 $B1` | 2-4 min | |
| 7b | Same, block 2 (Jul-Sep 15) | `python $C/t3_screen_build_frames.py $S/screen b2 hunch200 $B1` | 1-3 min | frames about 0.15-0.2 GB in all |
| 8 | Daily table and context (breadth of the 200 names) | `python $C/t3_screen_build_context.py $S/screen` | 1 min | 1 MB |
| 9 | **Puts screen R next to the readings:** signals of every Live lab setup | `python $C/t3_screen_build_signals.py $S/screen $RES $B1` | 7-12 min | 20 MB |
| 10 | Score | `python $C/t3_screen.py $S/screen $RES \| tee $S/screen/t3_screen.log` | 1-2 min | - |

- Whole screen: about 0.25 GB at rest, under 0.35 GB at the peak (a few temporary 1-min files), about 15-20 minutes.
- Label on every number: "2-year screen, 200 Hunch names" (the scripts write it). Differences from I1's screen, to say next to the results: 200 names instead of about 1,226; breadth and `disp_prev` are computed on those 200; setups with a symbol list outside the 200 cannot fire; the same-minute "average stock" control of I1 is not built.
- Step 10 scores 10 slopes (5 readings x USES / NOT) with the same statistics as Live. `EXTRA=1` adds one-per-bet and same-bar rows for the two primary readings, marked [added]; they would be 8 extra configurations, so leave it off unless the coordinator wants them counted.
- If `$B1` does not reach back to 2025-12-01 or step 7 fails: the screen is "not run", with the reason (PREREG).

## 2-year screen: full lab universe (I1's form) - only if at least 2.5 GB is free under the 5 GB cap

Not the pre-registered form; it would be reported next to the 200-name screen as [added]. Bars come from the repo's public release packs on GitHub (no Alpaca call).
```bash
python $C/t3_screen_build_packs.py $S/screen_lab b1          # 83 sessions, about 1.2 GB downloaded, about 0.65 GB kept in stage/
python $C/t3_screen_build_frames.py $S/screen_lab b1 lab     # about 8-10 min
rm -rf $S/screen_lab/stage
python $C/t3_screen_build_packs.py $S/screen_lab b2          # 53 sessions, about 0.75 GB downloaded, about 0.4 GB kept
python $C/t3_screen_build_frames.py $S/screen_lab b2 lab     # about 5-6 min
rm -rf $S/screen_lab/stage
python $C/t3_screen_build_context.py $S/screen_lab
python $C/t3_screen_build_signals.py $S/screen_lab $RES $B1  # about 40-60 min
python $C/t3_screen.py $S/screen_lab $RES                    # overwrites results/t3_screen_*.csv: copy the 200-name files first
```
Disk: about 1.7-2.2 GB at the peak, about 1.1-1.5 GB at rest. Time: about 1.5 hours. Estimated from a made-up-bar run (123 bytes per frame row, 0.004 s per symbol-day) and the pack sizes on GitHub (about 14 MB per session); not measured on real bars.

## Counted configurations (T3 = 50, as planned)
- 30 = 5 readings x USES / NOT x (Live, Live Graveyard, screen): `t3_live_main.csv` (20) + `t3_screen_main.csv` (10).
- 12 = for the 4 primary Live slopes: one-per-bet, same-bar, without leveraged / inverse (`t3_live_primary_checks.csv`).
- 8 = x1 and x2 on explicit-only, MARKET_ONLY, `loose_divergence`, NOT from 12-02 (`t3_live_subgroups.csv`).
- Splits, day removals and other t-statistics of the same samples are not extra configurations.

## Reading rules the scripts apply (PREREG T3; one gap filled, blind)
- Price = close of the last 1-min bar whose minute had ended by the signal time; SPY and QQQ at the same instant.
- 09:50 anchor = last 1-min close of 09:45..09:49; none = no since-09:50 reading that day. Signals before 09:51:00 have no x1 (counted).
- 15-minute leg = last close against the last 1-min close at or before signal time minus 15 minutes, same session.
- `rs_open_univ`: the plan did not say which names count at 1-min resolution. Filled before any R: Hunch's 200 names that printed in the 3 clock minutes ended by the signal, each at its last close; from `$B1`.
- Screen decision row at hh:mm uses 1-min bars that started before hh:mm; the 09:50 row has no x1, as on Live.
