Educational only — not financial advice

# WK-07 disk reclaim (age-gated) + WK-03a journal size alarm — 2027-01-02

## Result
| | `df -h /` (size, used, avail, use%) |
|---|---|
| Task start (11:08 UTC) | 252G, 61G, 8.2G, 89% |
| Just before deleting (11:19 UTC; other weekend agents had added ~5 GB) | 252G, 66G, 3.8G, 95% |
| After deleting + `git worktree prune` | 252G, 49G, 21G, 71% |
| After `git gc` (.git 7.7 GB -> 3.2 GB, 5,789 packs -> 7) | 252G, 46G, 23G, 67% |
| At the time of this note | /dev/vda        252G   48G   22G  69% / |

Freed: about 19 GB (17 GB deleted + 4.5 GB from the repack, less what other agents wrote meanwhile). The 30 GB goal is
NOT met yet: `wbt` (13 GB) was 6.8 days old by newest file and was left (see Kept). With it gone free space would be ~36 GB.

## Rule applied to every candidate
Delete only when ALL hold: newest file older than 7 days; no unpushed commits (HEAD confirmed as an ancestor of a GitHub
branch with `gh api repos/.../compare/<branch>...<sha>` = "behind", ahead 0 — the local repo is shallow, so
`git log --not --remotes` is not reliable here); no process with its cwd or an open file inside (/proc scan, `ps`).
Never touched: gw_*, wk_*, earnfix*, hk0102, rev35x, anything modified in the last 24 h, research/history2y, /home/user/MCF.

## Deleted (17 GB)
| Item | Size | Newest file | Check |
|---|---|---|---|
| worktree s/804116598332/scratchpad/cons_night | 522M | 2026-12-05 | HEAD b3d4e01f on research branch, clean |
| worktree .../dash1204 | 485M | 2026-12-04 | HEAD 0ce7ba09 on code branch, clean |
| worktree .../mech1204 | 521M | 2026-12-04 | HEAD 5a07cece on research branch, clean |
| worktree .../ptl | 485M | 2026-12-04 | HEAD 6226aa7f on code branch, clean |
| worktree .../pyr5 | 522M | 2026-12-05 | HEAD e3d8ee02 on research branch, clean |
| worktree .../witis4 | 474M | 2026-12-05 | HEAD b1388c68 on code branch, clean |
| worktree .../genx/out | ~5M | 2026-12-04 | HEAD 9a38d487 on research branch, clean |
| .../bench_cache | 8.1G | 2026-12-05 | cache, no git |
| .../wbtop30 (separate clone) | 1.6G | 2026-12-04 | HEAD 5e2a7f60 + local branch 095de08c both on research branch, clean, no stash of its own |
| .../r6out | 876M | 2026-12-05 | outputs, no git |
| scratchpad/scd | 1.6G | 2026-12-05 | data pulls, no git |
| scratchpad/g05 | 888M | 2026-12-08 | run outputs, no git |
| /tmp/srcv-c597u0qv, srcv-rlr77zgz, srcv-tr5mh57f | 485M | 2026-12-18/19 | journal copies |
| /tmp/tmp*.db (10 files) | 220M | 2026-12-17 | test temp databases |

pcfix, rnotes1217, wt-spy, wt_open (named in the task) no longer existed.

## Kept (listed, not deleted)
| Item | Size | Reason |
|---|---|---|
| s/804116598332/scratchpad/wbt | 13G | newest file 2026-12-26 16:47 UTC = 6.8 days (< 7). Hand check done: the only files newer than 12-05 are 5 `.pyc` caches; prereg / results_v1 / results_gy / screen / split / parity are byte-identical to files on the research branch (research/workbench/wb_top30_1204/). Local-only: blocks_gy.json, blocks_live.json, results_partial.json (112 KB, intermediates). Safe to delete from 2027-01-02 16:47 UTC. |
| worktree .../genx/wt | ~190M | uncommitted work: 6 modified tracked files and 7 files not on the code branch (GEN-261205-02, -09, -10, -12, -15, -25 modules + research/generator/runs/2026-12-05.json; 11 ledger / registry lines). The other 19 GEN-261205 modules are on the code branch. Someone should decide whether the 6 unseated modules matter. |
| scratchpad/ifvg | 271M | modified 2027-01-02 01:32 UTC (< 24 h) |
| /tmp/srcv-ushxwt7q, /tmp/mcf-journals-j16ukhky, /tmp/mcf-journals-o4ypk_w_ | 510M | 2026-12-27 12:1x UTC = 6.0 days (< 7); eligible from 2027-01-03 12:15 UTC |
| s/804116598332/scratchpad/pk (519M), j1204 (125M) | 644M | 28 days old, no git, but not named in the task: left for the owner of that scratch |
| every wk_*, gw_*, rev35x worktree, research/history2y | — | active / excluded |

## git gc
`git worktree prune` ok. `git gc`: the repack finished (7.34 GiB -> 3.03 GiB); its final prune step stopped with
"Failed to traverse parents of commit 267b914c" — an old reflog entry of origin/mcf-data-borrow whose parent 2b39074b
was already missing before this run (gc printed "reflog ... references pruned commits" first; shallow repo). Nothing was
pruned by that step. `git fsck --connectivity-only --no-reflogs`: exit 0, no errors; all 12 worktrees resolve HEAD.

## WK-03a journal size alarm + nightly free-space line
PR https://github.com/misiti15/MCF/pull/357 (branch claude/wk07-03a-0102, commit 1bc4c27a; not merged). Not a live path:
new read-only `mcf/report/ops_health.py`, step 7 in research/reps2/nightly.py, one never-failing step at the end of
eod.yml. Tests: 1294 passed, 12 skipped.

Sizes today (Live journals on the state branches, MB = 1,000,000 bytes): graveyard 80.1, testing2 32.5, gen 28.2,
primary 26.9, testing 25.2, testingf 17.1, testinge 16.8, testingd 15.0, explore1 13.4, livelab 11.9.
Graveyard at the ASSUMED 1.5 MB / session (top of the 0.8–1.5 measured in December; measured growth replaces it after
two nightly runs): warn (85 MB) in ~4 sessions (about 2027-01-08), fault (92 MB) in ~8 (about 2027-01-14), 100 MB in 14
(about 2027-01-21). So the WK-03b archive decision is needed within about two weeks.

## Measured next week
- Ops line in each nightly block: size + projected date per night; journal_sizes.jsonl has a row per night; no rejected state push.
- Free space >= 20 GB on Friday 01-08 (>= 30 GB once wbt is removed).
