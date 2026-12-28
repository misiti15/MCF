Educational only — not financial advice

# A18 scout 1: how polling is recorded, and how to read it (2026-12-28)

Read-only. All numbers are **Live** operational records (poll logs, journals, GitHub job records), sessions 2026-12-02..12-24
(17 sessions, 12-24 a half day), 10 accounts. No signals or R were counted here: this is the map, not the census.
Configurations tried: 0 (two gap thresholds, 150 s and 240 s, were used only to list gaps).

## 1. Where polling is recorded

Account key -> data branch: primary (Testing H) `mcf-data`, testing (G) `mcf-data-testing`, testing2 (A) `mcf-data-testing2`,
explore1 (B) `mcf-data-explore1`, livelab (C) `mcf-data-livelab`, testingd / testinge / testingf `mcf-data-testingd|e|f`,
gen `mcf-data-gen`, graveyard `mcf-data-graveyard` (`mcf/report/intraday.py` BRANCH).

| Source | Path on each branch | What it gives | Size |
|---|---|---|---|
| **Poll log (the one to use)** | `polls/<YYYY-MM-DD>/<HHMMSS>.jsonl.gz` | one JSON line per poll, every poll | ~17 chunks x ~170 kB per account-session; 4,949 chunks, 847 MB for the window (50 MB per session, all accounts) |
| Journal | `journal.db` (SQLite, whole history in one file) | `signals.ts` = the poll's time for every decision row; `orders.created_at`; `trades` | 11-77 MB per branch, 255 MB for the ten |
| Status | `status.json` | only the latest status (overwritten); `health.polls` = poll count of the running job | ~50 kB |
| Intraday P/L | `intraday/<day>.jsonl` | one line per status push, minute resolution (`t` HH:MM) | 30-160 kB per day |
| Quote log | `quotes/<day>/<HHMMSS>.jsonl.gz` | decision quotes, only when a quote was fetched | < 1 MB per branch |
| Branch commits | commit messages `status <day> HH:MM ET (trading\|handover\|closed)` and `job HH:MM done <day>` | push times and the hand-over marker | GitHub commits API; a depth-1 fetch does not carry them |
| Job record | GitHub Actions, `trade.yml` runs -> jobs -> step "Trade" | job and Trade-step start / end per account | 79 runs, 790 account jobs (370 with a Trade step that ran, 12-02..12-24) |

Poll logs exist from 2026-10-22. They stay on the branch tip, so one depth-1 fetch sees every session.

### Poll record schema (`mcf/execution/runner.py` `poll_record`, `_log_poll`, `flush_poll_log`)

`t` poll time ET HH:MM:SS (the start of the runner step, before the bar fetch) · `ms` wall time of the bar fetch ·
`lms` time spent writing the previous record (**exactly 0.0 on the first poll of a new runner process**) · `n` watchlist size ·
`got` symbols with a bar · `fresh` symbols whose newest bar is the last completed minute · `lm` that minute (HH:MM) ·
`exp` minutes 09:30..lm · `late` {HHMM: [symbols]} newest bar older than lm · `miss` {k: [symbols]} symbols k bars short ·
`none` / `none_n` symbols with no bar · `stale` · `mtm` {rr realized R after costs, rs by setup, ur open R, pos open lots, idx}.

Chunks are written about every 10 minutes and forced at hand-over and at the close; a chunk is never rewritten. The chunk
file name is the flush time, not a poll time.

## 2. Parsing recipe (tested)

```bash
S=/tmp/claude-0/-home-user-MCF/917e4822-6846-502e-b03a-aae23d37cc17/scratchpad/a18/polls
# poll timestamps of one account and session, straight from the branch (no working-tree checkout):
for f in $(git -C $S/repo.git ls-tree -r --name-only origin/mcf-data-explore1 polls/2026-12-14); do
  git -C $S/repo.git show origin/mcf-data-explore1:$f | gunzip; done | python3 -c "
import sys,json
for l in sys.stdin:
    x=json.loads(l); print(x['t'], x['lm'], x['ms'], x['fresh'], x['lms']==0)"
```

Or simply read the table already built (47,057 polls, 170 account-sessions):

```python
import pandas as pd
P = pd.read_csv(f"{S}/polls.csv.gz")          # account, day, t, s (seconds after midnight ET), gap_s, lm, ms, lms, fresh, ...
x = P[(P.account == "explore1") & (P.day == "2026-12-14")].sort_values("s")
```

In the repo the same reader exists twice: `mcf.execution.runner.read_poll_log(dir, day)` (from a folder) and
`mcf.replay.livecal.poll_log(branch, day)` (from a branch via `git show`; returns ts, fetch seconds, late symbols).
Scripts in this folder: `build_polls.py` (chunks -> table), `build_jobs.py` (job records -> table), `gap_table.py` (gaps).

**What a poll at `t` can decide on:** bars up to minute `lm` (= the minute before `t`). A minute M was "seen while newest"
only if some poll has `lm == M`. Lab setups decide when a 5-minute bucket closes (lm ending in 4 or 9).

## 3. Hand-over and job start / end

- **From the poll log alone:** a record with `lms == 0` is the first poll of a new runner process. Every account has exactly
  2 such records on each of the 16 full sessions (job 1 start + the hand-over) and 1 on 12-24 (one job covered the half day).
  The hand-over gap = that poll's `s` minus the previous poll's `s`.
- **From GitHub:** `gh api repos/misiti15/MCF/actions/workflows/trade.yml/runs?created=2026-12-02..2026-12-25` then
  `.../actions/runs/<id>/jobs?per_page=100&filter=all`; job name `session (<account>)`, step `Trade` has `started_at` /
  `completed_at`. 2 trading jobs per account per full session. 12-22..12-24 show a third job of under 2 minutes after the
  close (no polls). On 12-25 (holiday) jobs ran and exited.
- **From the branch:** the old job's last commit is `status ... (handover)` followed by `job HH:MM done <day>`.
- All three agree on all 160 hand-overs: the previous Trade step's end and the next one's start both fall inside the poll gap.

What the hand-over looks like (Testing B, 12-14): last poll 14:25:25, old Trade step ends 14:28:37, new one starts 14:29:20,
first poll 14:29:23 with a 16 s fetch (normal is 5-6 s). So about 3 of the ~4 minutes pass in the OLD job after its last poll.

| Hand-over gap, last poll -> next poll | n | median | p90 | max |
|---|---|---|---|---|
| All accounts, 16 sessions | 160 | 201 s | 275 s | 406 s |
| By account (median) | 16 each | Testing D 150, C 154, G 178, H 182, B 183, Generator 202, F 215, E 242, A 245, Graveyard 253 | | |

Hand-over time of day moves with the morning start: 14:15-14:32 on 9 sessions, 14:55-15:08 on 3 (12-15, 12-16, 12-21),
15:17-15:37 on 4 (12-03, 12-04, 12-17, 12-18). Sum of the 160 gaps: 31,469 s (8.7 hours), of which a normal poll gap would
have used about 1-3 minutes each anyway.

Late first poll (also dead air, A11 counted its triggers): 12-03 first poll 10:03-10:04, 12-04 09:46-09:48, 12-17 and 12-18
09:53-09:55, 12-21 09:34-09:36; 09:30 on the other 12 sessions.

## 4. Normal cadence (09:50-15:50, hand-over polls left out)

The runner aims at one poll a minute (sleep to the next minute + 3 s), but the step after a 5-minute close runs long, so the
usual rhythm is three polls per five minutes: e.g. 09:58:02, 09:59:23, 10:00:18, then 10:03:03.

| Account | polls per full session (median) | gap p50 | p90 | p99 | in-job gaps > 300 s | minutes never the newest bar |
|---|---|---|---|---|---|---|
| Testing H (primary) | 297 | 59 s | 159 | 184 | 0 | 22.6% |
| Testing G (testing) | 301 | 59 | 158 | 187 | 0 | 23.6% |
| Testing A (testing2) | 275 | 60 | 184 | 302 | 42 | 32.0% |
| Testing B (explore1) | 277 | 60 | 172 | 220 | 1 | 28.7% |
| Testing C (livelab) | 337 | 60 | 125 | 179 | 0 | 14.8% |
| Testing D | 316 | 60 | 137 | 185 | 0 | 19.7% |
| Testing E | 286 | 60 | 170 | 205 | 1 | 26.6% |
| Testing F | 275 | 60 | 172 | 205 | 0 | 27.7% |
| Setup Generator | 274 | 59 | 179 | 228 | 1 | 29.6% |
| Graveyard | 256 | 63 | 204 | 293 | 25 | 38.8% |

- Polls by minute of the 5-minute cycle (minute mod 5): 0: 11,743 · 1: 1,975 · 2: 7,018 · 3: 11,106 · 4: 11,633. The minute
  right after a 5-minute close is polled about one time in six (A11's "thin minute" leak).
- **So "dead air" has three layers, and the census must keep them apart:** (a) the built-in ~2.7-minute pause after each
  5-minute close, every account, all day; (b) 160 hand-overs; (c) abnormal in-job gaps: 70 gaps over 300 s (Testing A 42,
  Graveyard 25, B / E / Generator 1 each), by session 12-21: 22, 12-10: 16, 12-03: 14, 12-02: 8, others 1-3. Only one exceeds
  600 s.
- Fetch time: median 4.6-6.0 s, p90 6.8-7.8 s.

### Sanity example (1 account, 1 day): Testing B, 12-14

249 polls (other days 205-321). Poll 10:08:03 had a 40.1 s fetch and 0 fresh symbols; the next poll is 10:27:32:
**1,169 s (19.5 minutes)**, inside one job (job 08:54-14:28, no `lms == 0`, GitHub "success"). Minutes 10:08..10:25 were never
the newest bar: 18 minutes, including four 5-minute closes (10:09, 10:14, 10:19, 10:24). The journal agrees: run 1 has no
signal row between 10:05:20 and 10:30:19. The same day's hand-over gap was 238 s (14:25:25 -> 14:29:23).

## 5. Cheapest way to fetch

Do not fetch the data branches into /home/user/MCF (the repository is ~21 GB and other agents share it). Tested recipe:

```bash
git init --bare repo.git && cd repo.git && git remote add origin https://github.com/misiti15/MCF
git fetch --depth 1 --filter=blob:none origin +refs/heads/mcf-data-explore1:refs/remotes/origin/mcf-data-explore1   # < 1 s, < 1 MB for all ten
# sizes and blob ids without downloading anything (one call per branch, not truncated):
gh api "repos/misiti15/MCF/git/trees/mcf-data-explore1?recursive=1" --jq '.tree[]|select(.type=="blob")|[.size,.path,.sha]|@tsv'
# then one batched download of just the blobs wanted (4,998 blobs, 901 MB on disk, 55 s):
git -c fetch.negotiationAlgorithm=noop fetch origin --no-tags --no-write-fetch-head --filter=blob:none --stdin < blob_ids.txt
```

Trap: `git ls-tree -l` (sizes) or `git show` on a blob that is not there downloads blobs one at a time; it took over two
minutes for a fraction of the list. Take sizes from the trees API. `gh release download` is blocked here (GraphQL); use the
public URL with curl. pyarrow is not in the system Python; a shared venv with it is at
`/tmp/claude-0/-home-user-MCF/917e4822-6846-502e-b03a-aae23d37cc17/scratchpad/a18/venv/bin/python` (another scout made it).

## 6. What is in the shared scratch folder

`/tmp/claude-0/-home-user-MCF/917e4822-6846-502e-b03a-aae23d37cc17/scratchpad/a18/polls/` (1.2 GB in total):

| File | Content |
|---|---|
| `repo.git/` (901 MB) | bare blobless depth-1 clone of the ten data branches at their 2026-12-28 09:26 ET tips, holding every `polls/2026-12-02..24` chunk, each `journal.db` and `status.json`. Other paths download on demand, one by one. Can be deleted once the tables are enough |
| `polls.csv.gz` (1.5 MB) | one row per poll, 47,057 rows: account, day, t, chunk, k, ms, lms, n, got, fresh, lm, exp, n_late, n_short, none_n, stale, rr, ur, npos, s, gap_s, first_in_chunk. Per-symbol `late` / `miss` lists are only in the raw chunks |
| `journals/<account>.db` (244 MB) | the ten journals (runs: 1 = paper/Live, 2 = whatif, 3 = shadow) as of the tips above. Open read-only |
| `trade_runs.tsv`, `jobs/<run>.json`, `trade_jobs.csv` | GitHub run list, raw job records, one row per account job (ET) |
| `gaps.csv` (420 rows), `gaps_150s.csv` | every hand-over plus every in-job gap >= 240 s (or >= 150 s, which is mostly the normal rhythm) |
| `tree_sizes.tsv` | branch, size, path, blob id of every file on the ten branches |
| `branch_tips.txt` | the commit each branch was read at |
| `packs_check/` (9.5 MB) | the published 1-minute packs of 12-02 and 12-15, as downloaded today |

In git (this folder): `trade_jobs_1202_1224.csv` (370 rows), `gaps_ge240s_and_handovers.csv` (420 rows), the three scripts.

## 7. Recorded 1-minute bars

- **Where:** GitHub Release assets, not a branch. Release `bars-2026-12`, assets `1min-<day>.parquet` (about 15 MB a
  session, 8.7 MB for 12-24) and `1day-<day>.parquet` (4.3 MB). Public URL
  `https://github.com/misiti15/MCF/releases/download/bars-2026-12/1min-2026-12-14.parquet`. Columns symbol, ts, open, high,
  low, close, volume; regular hours; that day's full live universe (about 5,200 names).
- **Code:** `mcf/replay/store.py` (`fetch_pack`, `pull_packs`, `read_pack`; cache in `data/replay/packs/`, or under
  `MCF_REPLAY_STORE`), `mcf/replay/packs.py` (`build`). `MCF_REPLAY_PACKS=0` turns the download off. The `research-data`
  branch holds no bars (earnings, FINRA short volume, factor files only).
- **12-02 and 12-15 are still half-day files on the Release.** Checked today: 12-02 ends 12:02 ET (6.2 MB, 465,785 rows),
  12-15 ends 10:43 ET (3.3 MB, 233,960 rows); neither asset has been touched since it was uploaded (12-02 17:04Z, 12-15 15:44Z).
- The "rebuilt full packs on 12-27" were built **locally** by the weekly Session replay run
  (`python -m mcf.replay.packs build`, Alpaca GETs; its NOTES say "The packs on the Release were not changed"). They are not
  on any branch or release. A17 has only its PREREG and AMENDMENTS in git so far; its plan is to rebuild them with A2's
  recipe (that morning's universe, as-traded prices: `research/explorer/2026-12-23-A-input-capsule/t1_capsule/fix_bars.py`).
- **Consequence for the census:** on 12-02 the hand-overs (14:15-14:21) and on 12-15 (14:55-15:01) fall after the published
  pack ends, so those 20 hand-over gaps, and every gap after 12:02 / 10:43 on those two days, have no recorded bars until a
  full pack exists. A rebuild means a bulk Alpaca pull, which this run should not do while the market is open. The other 15
  sessions, including Testing B's 12-14 gap, are covered by full packs.

## Limits

- `t` is when the runner step began. The decision on a symbol comes later in the same step (A2: 16 / 54 / 110 s lag at
  p10 / p50 / p90), so a gap in `t` slightly understates how stale a late decision was.
- Journals and poll logs were read at the branch tips of 2026-12-28 09:26 ET; they are append-only for past sessions.
- Job records were not checked against the job logs (A2 did that for earlier dates).
- Rule changes in the window: ARENA 12-02, HALT-SCALE-1202 from 12-03, lineup changes 12-07, 12-09, 12-15, 12-17, 12-21.
- Measurement only. Nothing here proposes a speed or latency project (rule 26).
