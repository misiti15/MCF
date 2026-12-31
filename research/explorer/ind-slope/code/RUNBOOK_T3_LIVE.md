Educational only — not financial advice

# I9 Test 3 Live runbook (slope / trend at entry: Live and Live Graveyard)

Prepared blind. No script reads R before step 6. Steps 0-5 may be re-run freely; steps 6-7 are the scoring and run once.
All numbers are labelled by source: Live (run kind paper, LR8 costs) and Live Graveyard, never pooled. The 2-year screen is the other runbook.

```bash
WT=/home/user/MCF/.wt-research; C=$WT/research/explorer/ind-slope/code; RES=$WT/research/explorer/ind-slope/results
S=<scratch>/data            # never in git
export MCF_ROOT=/home/user/MCF PYTHONDONTWRITEBYTECODE=1 END=2026-12-30     # END = the last COMPLETE Live session
```

| # | Step | Command | Time | Configs |
|---|---|---|---|---|
| a | Self-tests, any hour, no data | `python $C/t3_entry.py --selftest; python $C/t3_live.py selftest $RES` | 10 s | 0 |
| 0 | Journals from the mcf-data* branches (git fetch + git show, read only). After the close | `bash $C/t3_refresh_journals.sh $S/journals` | 2-3 min | 0 |
| 1 | USES list, before R. Already written (`results/t3_live_rules.csv`); re-run only if step 0 shows new setups | `python $C/t3_live_rules.py rules $S/journals $S/bars1 $RES/t3_live_rules.csv` | 4-15 min | 0 |
| 2 | Rule-change list, before R. Already written; re-run if END moves | `python $C/t3_live_rules.py changes $WT/research/explorer/ind-rs/results/t3_live_rule_changes.csv $RES/t3_live_rule_changes.csv $END` | 2 s | 0 |
| 3 | Request count (no API call) | `python $C/fetch_live.py plan $S/journals $S/live1` | 2 s | 0 |
| 4 | **After 16:05 ET only** (refuses 09:25-16:05): 1-min bars of every traded symbol-day, prior 5-min bars, daily bars | `python $C/fetch_live.py run $S/journals $S/live1` | 15-20 min | 0 |
| 5 | Readings at entry, blind; then the cut-off check on real bars | `WORKERS=2 python $C/t3_entry.py $S/journals $S/live1 $S/t3live; python $C/t3_entry.py --cutcheck $S/live1` | 12-18 min | 0 |
| 6 | **First R load** (LR8, `with_cost_r`). Refuses without the two lists | `python $C/t3_live.py features $S/journals $S/t3live $RES` | 1 min | 0 |
| 7 | Score Live and Live Graveyard | `python $C/t3_live.py test $S/t3live $RES \| tee $S/t3live/t3_live.log` | 2-4 min | 36 |

- Step 4: at most about 2,700 requests (1,329 for the 1-min bars, 1,329 for the prior 5-min bars, 48 daily), one thread, 150 a minute (`RPM`). Resumable: existing files are skipped.
- Step 1 keeps the hand-read rows: they live in `code/t3_live_rules_hand.json`, so a re-run never loses them. A setup that is neither a generator / ST module nor in that file comes out "NEEDS A HAND READ" (unknown, left out, counted).
- Step 7 = 24 main slopes (6 readings x USES / NOT x Live, Live Graveyard; the 4 primary ones carry `p_holm4` and the wording) + 8 primary checks (one-per-bet, same-bar same-side) + 4 subgroups (x1, x2 on USES-with, USES-against). Splits and the USES-minus-NOT contrast are not counted.
- Dry run (blind): `DRY=1` on steps 6-7 shuffles R within day, writes `t3_trades_DRY.pkl` and puts its tables in `$S/<scratch>/dry_results/`, never in `results/`.
- Sample pull inside market hours: `SAMPLE=1 python $C/fetch_live.py run $S/journals $S/live_sample` (60 symbol-days, 12 requests, 20 a minute, hard cap 30).
