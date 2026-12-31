Educational only — not financial advice

# KQ-07 change-point detection for setup decay — the Live panel (builder note)

Run 2026-12-31 KQ, area KQ-07. This step is DATA ONLY: descriptive counts and distribution facts. No change-point
statistic, no rolling-rule firing, no forward-R split, 0 configurations tried. Nothing outside this run folder was
changed; journals, snapshots and the ledger were read, never written. Nothing was committed by this stage.

## In plain words (problems first)
1. **The panel is short for a sequential monitor.** 60 sessions in all. Only **80 arena setups** reach the rule-26
   floor (>= 15 active sessions and >= 30 lots); 51 reach 20 sessions, **10 reach 30**. Since ARENA (12-02) alone:
   10 setups have >= 15 active sessions, 2 have >= 20.
2. **A big rule change sits in the middle.** ARENA (session 12-02) splits the window 40 / 20 sessions. Only 27 arena
   setups have >= 8 active sessions on both sides. Arena avg R per lot is −0.173 before and −0.030 since: a detector
   that fires at 12-02 has found the rulebook, not decay (or recovery).
3. **Setups do not sit still.** 67 of the 83 arena setups with >= 15 active sessions changed account at least once;
   135 ids went to the Graveyard (other rules) and 11 came back; 49 ids had their config block changed under the same
   id (27 of them among the 83); 66 ids are copies (-FD / -WB) of another id.
4. **A session's mean is noisy and gappy.** Median 3 lots per arena setup-day, 922 of 3,532 are a single lot; sd of the
   per-session mean is 0.95R at 1 lot and 0.45R at 20+ lots. The long-record setups trade on a median 58% of the
   sessions between their first and last lot.
5. Good news: no usable serial dependence inside a setup (lag-1 about −0.05 to +0.01), and the panel matches KQ-02 and
   decay_1222 to the lot. Market-adjusted R is filled on every lot.

## Files

| File | Rows | Size | What |
|---|---|---|---|
| `data/setup_day.csv` | 4,701 | 1.34 MB | setup × session × pool with >= 1 closed Live lot (accounts pooled inside a pool, duplicates once) |
| `data/setup_idle.csv` | 6,305 | 0.98 MB | setup × session × pool with NO lot although the session's setup snapshot lists it enabled (6,263) or benched (42) |
| `data/setups.csv` | 449 | 109 KB | setup × pool: labels, lots, active / enabled / benched sessions, account path, copy and config-change facts |
| `data/sessions.csv` | 60 | 14 KB | session: flags, counts, arena / Graveyard day means, enabled setups, ledger entries effective |
| `data/rule_changes.csv` | 309 | 62 KB | ledger entries by effective date (trading-branch ledger, commit 1739ed7de, titles cut to 200 characters) |
| `data/build_log.txt` | — | 13 KB | every printed count (source of the numbers here) |
| `data/hashes.json` | — | 2 KB | sha256 of the files above, the 10 journal tips, the scratch lot file |
| `/tmp/kq07/panel/lots.parquet` | 48,918 | 2.2 MB | lot level (scratch, NOT in git), duplicates kept and flagged `dup` |
| `code/kq07_load.py` | — | — | `load_setup_day()` and friends: the one loader every later stage imports (checks the hashes) |
| `code/kq07_build.py` | — | — | builds all of the above (second run byte-identical) |
| `code/fetch_journals.sh`, `fetch_packs.py`, `build_panel.py`, `madj_copy.py` | — | — | KQ-02's scripts, copied unchanged |

Loader:

```
import sys; sys.path.insert(0, "research/kestrel/runs/2026-12-31-KQ-changepoint-decay/code")
from kq07_load import load_setup_day, load_sessions, load_setups, load_rule_changes, load_lots, eligible
P = load_setup_day()                                   # arena, active sessions only: 3,532 rows, 314 series
P = load_setup_day(pool="all", join_pools=True)        # one series per setup id incl. its Graveyard time: 4,701 rows
P = load_setup_day(idle=True)                          # + enabled-but-no-lot sessions (n_lots 0, mean_r NaN): 9,028 rows
E = eligible(P)                                        # series with >= 15 active sessions and >= 30 lots (80 arena)
```

Columns are listed in the `load_setup_day` docstring. Scratch kept for later stages in `/tmp/kq07/panel/`:
`lots.parquet`, `db/` (the 10 journals, 250 MB), `kq02style/` (the KQ-02-format panel), `ledger_trading.jsonl`.
Bar packs (0.8 GB) and branch clones were deleted; rebuild commands are at the top of `code/kq07_build.py`.

## Source and basis
- **Source: Live** (paper) only: `trades` rows of run 1, kind `paper`, with an exit time, from `journal.db` at the tip
  of the 10 data branches (all tips 2026-12-30 21:00Z, hashes in `data/hashes.json`). Shadow (run 3) and what-if
  (run 2) are never read. No open run-1 lot exists.
- **Window: 2026-10-06..2026-12-30, 60 sessions.** 12-30 is the latest complete session (12-31 had not opened).
- **R after costs**: `mcf.costs.cost_r_lr8`, one LR8 basis over the whole window (rules 31-32), called as KQ-02 /
  fable_review_1226 / decay_1222 call it. `r_gross` = before costs.
- **Identical signals counted once**: same setup | symbol | session | entry HH:MM in two accounts = one lot (21 such
  pairs, all Testing H + Testing G, 10-09..10-20; the Testing H copy is kept).
- **Market-adjusted R** (`mean_r_madj`; KQ-09 method, `build_panel.py add_madj`): lot R minus side × beta × SPY's move
  over the holding minutes × entry / |entry − stop|. Filled on 48,918 of 48,918 lots, 4,701 of 4,701 setup-days. Bars:
  the 60 Live 1-minute packs; SPY for the two short packs (12-02, 12-15) from 2 Alpaca data GETs outside market hours.
- **Session date** = ET date of the entry fill. **Pool**: `arena` = Testing A–H + Setup Generator; `graveyard` kept
  separate and labelled (`graveyard` = 1).
- **Enabled / benched / config hash** (new in this build): from the per-session setup snapshot the live job writes to
  each data branch (`setups/<date>.json`): `enabled` = the setup's switch at the start of the session, `benched` = it
  is named in the snapshot's rotation block, `cfg` = hash of the setup's block without the on/off switches.

## Reconciliation (Live, LR8 after costs, lots counted once)

| Published figure | Published | This build, same cut | Diff |
|---|---|---|---|
| KQ-02: raw lots / counted once, 10-06..12-24 | 47,843 / 47,822 | 47,843 / 47,822 | 0 |
| KQ-02: setups / sessions | 306 / 57 | 306 / 57 | 0 |
| KQ-02: lot by lot (`lot_id`), R and market-adjusted R | — | all 47,843 ids present, max R difference 0.0000 | 0 |
| KQ-02: arena before ARENA lots / avg R | 24,865 / −0.173 | 24,865 / −0.173 | 0 |
| decay_1222: lots / setups / sessions, 10-06..12-21 | 46,526 / 298 / 54 | 46,526 / 298 / 54 | 0 |

No gap. What is new here is only the three sessions 12-28, 12-29, 12-30: **+1,075 lots** (715 arena at −0.063R,
360 Graveyard at −0.247R), **+8 setup ids** with a first Live lot (all `GEN-*` ids), totals 48,918 raw / 48,897 counted
once / 314 setups / 60 sessions.

## Counts

| Cut (lots counted once) | Lots | Sessions | Setups | Setup-days | Avg R | Avg R w/o best day | Best-day share | Day t | Avg R w/o top 2 days | Avg R market-adjusted |
|---|---|---|---|---|---|---|---|---|---|---|
| Arena, whole window | 32,546 | 60 | 314 | 3,532 | −0.139 | −0.144 | n/a (total < 0; best day 12-15 +89.5R) | −6.28 | −0.150 | −0.138 |
| Arena, before ARENA (10-06..12-01) | 24,865 | 40 | 249 | 2,342 | −0.173 | −0.182 | n/a (best 11-12 +66.7R) | −7.05 | −0.192 | −0.160 |
| Arena, since ARENA (12-02..12-30) | 7,681 | 20 | 208 | 1,190 | −0.030 | −0.044 | n/a (best 12-15 +89.5R) | −1.42 | −0.051 | −0.068 |
| Graveyard, whole (from 10-21) | 16,351 | 49 | 135 | 1,169 | −0.137 | −0.146 | n/a (best 11-10 +48.2R) | −5.82 | −0.150 | −0.129 |
| Graveyard, since ARENA | 4,316 | 20 | 76 | 495 | −0.114 | −0.128 | n/a (best 12-08 +48.0R) | −2.36 | −0.141 | −0.110 |

Day t = t of the per-session mean R. Rule changes inside these windows: LR8 cost model booked from 11-12 (all rows
here re-costed on one LR8 basis); per-setup −2R latch in testing from 10-23; ARENA from 12-02 (1R halved to 0.125% of
equity, −2R per-setup stop on closed R everywhere outside the Graveyard, cost filter 0.15R); 309 ledger entries in all
(`data/rule_changes.csv`; busiest effective days 11-17: 29, 11-19: 27, 10-12: 23, 11-12: 17, 10-21: 15, 12-02: 10).

Lots per account (raw): Testing H 2,429 (60 sessions) · G 5,756 (57) · A 8,128 (56) · B 1,796 (38) · C 1,644 (38) ·
D 2,143 / E 2,272 / F 2,334 (33 each) · Setup Generator 6,065 (51) · Graveyard 16,351 (49). All 10 accounts trade
from 11-12 (33 sessions); before that 1 to 7 accounts.

## The population a sequential monitor could run on

Active session = a session with >= 1 closed Live lot of the setup.

| Series definition | Series | >= 8 active | >= 15 | >= 20 | >= 30 | >= 30 lots | >= 15 active AND >= 30 lots | >= 20 AND >= 30 lots | >= 30 AND >= 30 lots |
|---|---|---|---|---|---|---|---|---|---|
| Arena (setup id, arena lots only) — default | 314 | 180 | 83 | 52 | 10 | 213 | **80** | **51** | **10** |
| Graveyard (setup id, Graveyard lots only) | 135 | 63 | 27 | 15 | 1 | 87 | 26 | 15 | 1 |
| Pools joined (setup id, arena + its Graveyard time) | 314 | — | 145 | 110 | 31 | — | 142 | 109 | 31 |
| Copies joined to the parent id (`copy_of`) | 260 | — | 120 | 87 | 35 | — | 117 | — | — |

- Arena, since ARENA only: 54 setups with >= 8 active sessions, **10 with >= 15**, 2 with >= 20.
- Arena, both sides of 12-02: 27 setups with >= 8 active before AND >= 8 since; 15 with >= 15 before AND >= 8 since.
  Graveyard: 4 and 1.
- Active sessions per arena setup: median 9; 4 setups have >= 40. Lots per arena setup-day: median 3; 922 single-lot
  days; 1,519 with >= 5 lots.
- The 83 arena setups with >= 15 active sessions are active on a median 58% of the sessions from first to last lot
  (lowest 30%); median span 39 sessions. A monitor run on active sessions only skips the quiet ones; `idle=True`
  gives them back (below).
- Joining pools more than doubles the >= 30-session group (10 → 31) but mixes two rulebooks inside one series.

## Enabled, idle and benched sessions
- Enabled setup × pool × sessions: 10,960; with lots 4,697; **idle 6,263** (arena 5,496, Graveyard 767). An idle
  session is not a zero-R session: no signal, a full account, a latch or a halt all look the same here.
- **Benched: 42 setup-sessions, all Graveyard, 11-18..11-25** (rotation 30, foot race 12). No lot exists in a benched
  setup. The rotation block is in the snapshots only from 11-18; earlier whole-session rotations (ROLL1 11-04,
  spotlight 11-12) show as `enabled` = 0, not as benched. Arena family-cap benches: none recorded.
- Snapshots exist for every account-session with lots except Testing H on 10-06 (the first session; 44 lots, 4
  setup-days marked `snapshot` = 0). 34 enabled setup ids never had a Live lot (in `setup_idle.csv`, `ever_traded` = 0).

## Distribution of the per-session mean R (setup-day `mean_r`)

| Cut | n | mean | median | sd | excess kurtosis | skew | p1 / p99 | min / max |
|---|---|---|---|---|---|---|---|---|
| Arena, all setup-days | 3,532 | −0.101 | −0.103 | 0.699 | 12.5 | +1.43 | −1.30 / +1.68 | −2.68 / +8.40 |
| Arena, setups with >= 15 active | 1,959 | −0.091 | −0.070 | 0.688 | 10.6 | +1.19 | −1.30 / +1.61 | −2.68 / +7.65 |
| Arena, before ARENA | 2,342 | −0.115 | −0.114 | 0.722 | 16.3 | +1.86 | −1.32 / +1.72 | −2.06 / +8.40 |
| Arena, since ARENA | 1,190 | −0.073 | −0.073 | 0.652 | 1.0 | +0.31 | −1.23 / +1.54 | −2.68 / +3.33 |
| Arena, setup-days with >= 3 lots | 2,091 | −0.119 | −0.119 | 0.515 | 1.1 | +0.34 | −1.17 / +1.22 | −1.71 / +3.08 |
| Arena, market-adjusted | 3,532 | −0.117 | −0.099 | 0.565 | 7.2 | +0.63 | — | — |
| Graveyard, all | 1,169 | −0.145 | −0.124 | 0.696 | 67.9 | +4.32 | −1.35 / +1.52 | −1.55 / +11.55 |

- **The fat tail is a few single-lot days.** Pooled kurtosis is 12.5, but inside a setup the median is −0.6 (IQR −0.95
  to +0.30; 5% of setups above 3), and with >= 3 lots it is 1.1. The mean is bounded below near −1.1R (the stop plus
  costs) and open above: right skew.
- **Noise shrinks with lots, slower than 1/√n**: sd 0.95 (1 lot, 922 days) · 0.80 (2) · 0.58 (3-4) · 0.52 (5-9) ·
  0.48 (10-19) · 0.45 (20+, 448 days). Lots inside a session are not independent (KQ-02).
- Within-setup sd of the per-session mean (83 setups): median 0.62 (IQR 0.50-0.74). Sd across setups of the setup's
  own mean: 0.14. A setup's sessions vary about 4 times more than setups differ from each other.
- **Per-session SUM R** is far wilder: sd 10.5R, kurtosis 132, min −219R, max +121R. Sessions at or below −2R: 676 of
  2,342 before ARENA (29%), 227 of 1,190 since (19%): the −2R per-setup stop cuts the left tail from 12-02.
- **Lag-1 autocorrelation within a setup** (setup-demeaned, arena): setups with >= 15 active sessions −0.050 pooled
  (median per setup −0.016; 1,876 pairs), calendar-adjacent pairs only −0.075 (1,348 pairs); >= 20 active −0.025;
  >= 30 active −0.018. With the arena-day mean removed −0.054; market-adjusted −0.067. Small and slightly negative,
  part of which is the usual downward bias of a demeaned short series (about −1/n).
- **Arena-day mean** (equal weight over setups), 60 sessions: sd 0.138, lag-1 −0.011 (lot-weighted: sd 0.147, lag-1
  +0.205). Since ARENA, 20 sessions: lag-1 −0.486 (20 points: weak evidence).
- **Cross-setup same-day correlation** (pairs with >= 10 common active sessions; 83 setups, 1,637 pairs): mean +0.021,
  median +0.019, 20% of pairs above 0.3. **Same side +0.172** (752 pairs), **opposite side −0.108** (885),
  parent-and-copy pairs +0.77 (7). Market-adjusted: mean +0.011. Day means of longs and of shorts correlate −0.57.
  The arena-day mean explains 2.8% of setup-day variance over all setups, but 14.7% among longs and 15.2% among
  shorts: the shared day is a side effect, and it mostly cancels when sides are pooled.

## The 5 largest |arena-day mean| sessions (equal weight over setups)

| Session | Setup-mean | Lot-mean | Market-adjusted setup-mean | Setups | Lots | Longs mean (setups) | Shorts mean (setups) | Note |
|---|---|---|---|---|---|---|---|---|
| 2026-10-06 Tue | −0.573 | −0.155 | −0.518 | 4 | 44 | −0.108 (1) | −0.578 (2) | first session, 1 account |
| 2026-10-29 Thu | −0.393 | −0.260 | −0.331 | 75 | 619 | −0.367 (32) | −0.416 (42) | both sides down |
| 2026-10-07 Wed | −0.378 | −0.357 | −0.445 | 4 | 16 | −0.139 (1) | −0.592 (2) | second session, 1 account |
| 2026-12-29 Tue | −0.357 | −0.219 | −0.315 | 24 | 211 | −0.527 (8) | −0.272 (16) | since ARENA; only 24 setups traded |
| 2026-10-15 Thu | −0.322 | −0.402 | −0.286 | 49 | 806 | +0.122 (19) | −0.679 (29) | shorts only |

By lot-weighted mean the five are 11-25 (−0.528), 11-04 (−0.507), 10-15 (−0.402), 10-07 (−0.357), 11-10 (−0.268). All
ten are losing days. Of the first five, only 10-29 and 12-29 are full-arena days on which both sides lost.

## Half-days, data gaps, thin sessions
- **Half-days (13:00 ET close): 11-27** (490 arena lots, 53 setups, last entry 12:53) and **12-24** (143 lots, 35
  setups, last entry 12:52). Column `half_day`.
- **Short bar packs, session full: 12-02** (pack ends 12:02 ET) and **12-15** (10:43 ET). R is not affected;
  market-adjusted R uses the patched full-session SPY. Column `short_pack`.
- **Thin sessions:** 10-06 / 10-07 / 10-08 / 10-09 (44 / 16 / 48 / 107 arena lots; start-up, 1-2 accounts) and the
  year-end stretch 12-21..12-30 (143-327 arena lots, 24-55 setups traded against a usual 60-80, while 182-199 were
  enabled). 12-29 is the thinnest full session since October (24 setups, 211 lots).
- **No missing session inside any account** between its first and last lot. Weekday holidays with no session: 11-26,
  12-25 (a 12-25 snapshot exists on the branches and is ignored). Longest calendar gap: 4 days (12-24 → 12-28).
- Overnight flattens (24 lots entered 10-12 / 11-13), 21 lots with |R| > 5 (max +16.63, min −12.38) and 78
  split-basis lots are kept as booked, as in KQ-02 (flags in `lots.parquet`).

## Version restarts and other breaks inside one id
- **Copies with their own id: 66 of 314** (-FD 35, -WB<n> 19, -FD-WB<n> 12); 51 have a parent that also traded Live.
  314 ids → 260 parents; 42 parents have 2+ ids, 11 have 3+ (max 4). Workbench copies: 31, first lots 11-17..12-29.
  A copy is a new setup with its own record (owner 2026-11-18); `copy_of` only links them.
- **Parent and copy overlap in time**: on 480 parent-days two or more ids of one parent both traded; parent-and-copy
  per-session means correlate +0.77. Joining copies to the parent would double-count those days.
- **Config changed under the same id: 68 changes on 49 ids** (27 of the 83 arena setups with >= 15 active sessions),
  mostly October (10-14: 14, 10-19: 7, 10-21: 6, 10-12 / 10-16 / 10-20: 5 each, 11-11: 5). Column `cfg_change`, days
  in `setups.csv cfg_change_days`. The hash covers the setup's own block only; account-wide rule changes (exits,
  sizing, latch, cost filter) are in `rule_changes.csv`, not in the hash. No ledger title names an in-place
  "modify" of a tuned setup; these are the earlier owner-directed block edits (full-day windows 10-12, etc.).
- **Account moves under the same id**: 155 ids traded in more than one account set over time; 67 of the 83 long-record
  arena setups. Path in `setups.csv acct_path`. Different accounts meant different sizing and rules before 12-02.
- **Graveyard**: 135 ids have lots in both pools (134 started in the arena; 124 ended in the Graveyard, 11 came
  back). Never both on one session.

## What a later stage must carry
- Name ARENA (12-02) and the LR8 / latch / lineup changes next to any figure that spans them; a break at 12-02 is the
  rulebook. `arena_era` and `rule_changes.csv` are there for that.
- Rule 26: no verdict below 15 active sessions and 30 lots (`eligible()`); the study measures a monitoring tool and is
  report-only.
- Idle sessions are not zero-R observations; decide in the pre-registration how gaps are treated.
- Same-side setups share the day (+0.17), so alarms from many setups on one day are not independent events.
- All numbers above are Live, LR8 after costs. Nothing here is Shadow, Session replay or 2-year data.

## Not done / limits
- No detector, no rolling average, no before / after split of any setup (by design).
- No per-setup stat lines: no single setup is cited for performance here.
- `enabled` is the start-of-session switch; mid-session halts, latches and burst brakes are not in the panel.
- The research branch's ledger copy ends at 12-02; `rule_changes.csv` comes from the trading branch
  (`origin/claude/intraday-trading-system-witis4`, read-only).
- Not committed (stage rule): the run folder is untracked in the worktree until a later stage commits it.
