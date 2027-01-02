Educational only — not financial advice

# KQ-20 error bar for avg R per lot — data and tool inventory

Run 2027-01-01-22 KQ, area KQ-20. This step is an inventory only: row counts, session counts, paths, columns and
commands. No interval, standard error, t, false-alarm rate or variance share was computed, and 0 configurations were
tried. Nothing outside this run folder was changed; journals, config and the ledger were read, never written. The
locked block 2024-11-01..2025-02-28 was not touched (every input starts 2026-10-06). Source of every count below:
**Live** (journal run 1, kind `paper`), R after LR8 costs. Rule-change note: the ARENA rulebook (12-02) sits inside
the window; counts are shown before and since it.

## In plain words
1. The study needs one thing: every Live lot's session date and its R after LR8 costs. That already sits in git in
   two places, and a fresh rebuild from the journals today gives the same lots and the same R.
2. 61 Live sessions exist, 2026-10-06..2026-12-31: 40 before ARENA, 21 since. No session has been added since the
   last Q run (01-01 was a holiday; the 10 journal files are byte-identical to the 12-31 copies).
3. Arena (Testing A-H + Setup Generator, one pool): 32,905 lots counted once, 316 setups. Graveyard (separate):
   16,463 lots, 136 setups, 50 sessions from 10-21.
4. The dominant session is confirmed as published: 11-25 has 2,278 arena lots (6.9% of arena lots, 9.2% of the
   pre-ARENA lots) and sums to −1,202.4R. With the Graveyard's 500 lots it is 2,778 lots, which is the other figure
   seen in earlier notes.
5. Python here has numpy 2.5 and pandas 3.0 only. scipy installs in 3 s into the scratch folder. `mcf.costs` is only
   needed to REBUILD the panel; scoring can run on the committed CSV with numpy + pandas (+ scipy for t quantiles).

## 1. What is committed vs what must be rebuilt

`K = research/kestrel/runs` in the worktree.

| File (in git) | Rows | Sessions | Use for KQ-20 |
|---|---|---|---|
| `K/2027-01-01-KQ-setup-mix/data/study_lots.csv.gz` (sha256 31a34cc3…) | 49,368 lots counted once (duplicates already dropped) | 61, 10-06..12-31 | **primary input, no rebuild needed**. Columns used: `acct`, `id`, `strategy` (setup id), `symbol`, `date` (ET session), `hm` (entry minute of day), `side_lbl`, `graveyard`, `arena_era`, `r` (LR8 after costs, 5 decimals), `r_gross`. Other columns (thirds, tide, spread) belong to KQ-16 and are not needed |
| `K/2026-12-28-KQ-shared-day-t/data/lots.csv.gz` (sha256 9e6fa7b6…) | 47,843 raw (47,822 with `dup == 0`) | 57, 10-06..12-24 | KQ-02's exact panel: the panel its 11-13% false-alarm figures were measured on. Needed to reproduce KQ-02's anchor before anything new is scored. 36 columns incl. `lot_id`, `setup`, `family_group`, `origin`, `half_day`, `short_pack`, `overnight`, `dup` |
| `K/2026-12-28-KQ-shared-day-t/data/sessions.csv` | 57 | to 12-24 | per-session `arena_lots`, `arena_setups`, `arena_sum_r`, `gy_lots`, `gy_sum_r`, `n_accts`, `half_day`, `short_pack` |
| `K/2026-12-31-KQ-changepoint-decay/data/sessions.csv` | 60 | to 12-30 | same plus enabled-setup counts; one session short |
| `K/2026-12-31-KQ-partial-pooling/data/setup_session.csv` | 4,775 setup x session cells | 61 | `n_lots`, `sum_r`, `n_lots_arena`, `sum_r_arena` per setup-session: enough for any session-total method without lot rows |
| `K/2026-12-31-KQ-partial-pooling/data/day_tags.csv` | 61 | 61 | `arena_era`, `half_day`, `short_pack`, `weekday`, 09:50 tags (description only) |
| `K/2026-12-31-KQ-changepoint-decay/data/rule_changes.csv` | 309 | — | ledger entries by effective date (to 12-30) |
| `K/2026-12-28-KQ-shared-day-t/results/*` | — | — | KQ-02's published rates (`c_pl1/2/3_arena_{ALL,PRE,POST}_tests.csv`, `i_placebo_book.csv`, `s1_placebo.csv`, `s2_rerun.csv`) = the anchors a new harness must reproduce |

Not in git and not needed here: the journals, the 1-minute bar packs, `lots.parquet` (the earlier runs' scratch
folder is gone). Market-adjusted R, bars and SPY are not part of this question, so **no bar download is needed**.

### Checked today (rebuild vs committed)
Fresh rebuild from the journals (section 3) against the committed panels:

| Check | Result |
|---|---|
| journal sha256, 10 files, vs `K/2026-12-31-KQ-partial-pooling/data/hashes.json` | all 10 identical (branch tips moved on 2027-01-01 21:22 UTC, `journal.db` unchanged) |
| rebuild vs KQ-16 `study_lots.csv.gz` | 49,368 of 49,368 lots in both, 0 on one side; date, setup, graveyard flag, era flag equal on 100%; max abs R difference 0.00005 (rounding: 4 vs 5 decimals) |
| rebuild vs KQ-02 `lots.csv.gz` (`dup == 0`) | 47,822 of 47,822 in both, R identical on all; the 1,546 extra lots are the 4 sessions 12-28..12-31 |
| open Live lots | 0 in every journal |

## 2. Counts (Live, lots counted once)

| Pool | Lots | Sessions | Setups | Before ARENA (10-06..12-01) | Since ARENA (12-02..12-31) |
|---|---|---|---|---|---|
| Arena (Testing A-H + Setup Generator) | 32,905 | 61 | 316 | 24,865 lots / 40 sessions | 8,040 lots / 21 sessions |
| Graveyard (separate, never a headline) | 16,463 | 50 (from 10-21) | 136 | 12,035 lots / 29 sessions | 4,428 lots / 21 sessions |
| KQ-02's window (to 12-24), arena | 31,831 | 57 | 306 | 24,865 / 40 | 6,966 / 17 |

Raw rows 49,389; 21 exact duplicates (key `setup|symbol|date|HH:MM`, all Testing H + Testing G, 10-09..10-20; the
Testing G copy is the one dropped; 16 of the 21 copies have a different R). Arena sides: short 16,903, long 16,002.

Arena lots per session (the cluster sizes the intervals have to live with):

| Window | Sessions | min | 25% | median | 75% | max | largest 3 | largest 1 / 3 as share of lots |
|---|---|---|---|---|---|---|---|---|
| whole | 61 | 16 | 356 | 469 | 690 | 2,278 | 11-25 2,278; 11-17 1,178; 11-20 1,089 | 6.9% / 13.8% |
| before ARENA | 40 | 16 | 377 | 581 | 804 | 2,278 | same three | 9.2% / 18.3% |
| since ARENA | 21 | 143 | 305 | 414 | 469 | 607 | 12-17 607; 12-16 575; 12-03 545 | 7.5% / 21.5% |
| Graveyard, whole | 50 | 106 | 190 | 321 | 392 | 910 | 11-12 910; 11-16 749; 11-13 747 | 5.5% / 14.6% |

Arena / Graveyard lots by session (month-day arena/graveyard):
10-06 44/0 | 10-07 16/0 | 10-08 48/0 | 10-09 107/0 | 10-12 586/0 | 10-13 1036/0 | 10-14 690/0 | 10-15 806/0 |
10-16 742/0 | 10-19 804/0 | 10-20 483/0 | 10-21 349/347 | 10-22 381/281 | 10-23 361/274 | 10-26 318/193 |
10-27 576/392 | 10-28 471/298 | 10-29 619/401 | 10-30 452/361 | 11-02 443/395 | 11-03 315/422 | 11-04 472/507 |
11-05 932/344 | 11-06 708/623 | 11-09 454/512 | 11-10 665/629 | 11-11 367/394 | 11-12 883/910 | 11-13 687/747 |
11-16 754/749 | 11-17 1178/374 | 11-18 952/179 | 11-19 698/368 | 11-20 1089/378 | 11-23 965/267 | 11-24 880/393 |
11-25 2278/500 | 11-27 490/182 | 11-30 356/236 | 12-01 410/379 | 12-02 462/278 | 12-03 545/391 | 12-04 382/309 |
12-07 444/148 | 12-08 338/109 | 12-09 482/334 | 12-10 425/137 | 12-11 482/221 | 12-14 417/217 | 12-15 414/161 |
12-16 575/193 | 12-17 607/383 | 12-18 469/369 | 12-21 217/117 | 12-22 305/246 | 12-23 259/190 | 12-24 143/153 |
12-28 177/106 | 12-29 211/110 | 12-30 327/144 | 12-31 359/112

Anchor (already published by KQ-02, re-read here only to confirm the panel): 11-25 arena = 2,278 lots, 89 setups,
sum −1,202.4R (Live, R after LR8). No other R figure was computed in this step.

Accounts trading per session: 1 account on 3 sessions (10-06..10-08), 2-5 on 19, 7 on 5, all 10 on 34. Arena setups
per session: median 60. Weekdays with no session: 11-26 and 12-25 (holidays); no data gap inside any account between
its first and last lot.

## 3. Rebuild recipe (from nothing; about 30 seconds, no bars, no Alpaca calls)

Tracked files in the worktree are not touched: the code branch is cloned into scratch and run from there.

```
W=/tmp/claude-0/-home-user-MCF/1eff6e13-5dc6-5c9d-a32f-a4255dd6a3e1/scratchpad/kq
S=/tmp/claude-0/-home-user-MCF/1eff6e13-5dc6-5c9d-a32f-a4255dd6a3e1/scratchpad/kq-scratch
K=$W/research/kestrel/runs
mkdir -p $S && cd $W
bash $K/2026-12-31-KQ-changepoint-decay/code/fetch_journals.sh $S          # 15 s; 10 journals -> $S/db, tips -> $S/tips.txt
git clone -q --depth 1 --single-branch --branch claude/intraday-trading-system-witis4 \
    "$(git remote get-url origin)" $S/code                                  # 7 s; tip 7c36631f (2027-01-02 03:15 UTC)
pip install -q --target $S/pylib scipy                                      # 3 s; scipy 1.18.1 (pyarrow only if packs are used)
cd $S/code && PYTHONPATH=$S/pylib python3 $K/2026-12-31-KQ-partial-pooling/code/build_panel.py $S/db $S/out   # 9 s
cd $S && sha256sum db/*.db          # compare with $K/2026-12-31-KQ-partial-pooling/data/hashes.json
```

State of the scratch folder now (1.2 GB, limit 4 GB): `$S/db/` (10 journals, 255 MB), `$S/code/` (code checkout,
745 MB, clean), `$S/pylib/` (scipy), `$S/out/lots.csv.gz` (49,389 rows incl. 21 `dup == 1`, 36 columns, sha256
4a862592…), `$S/out/sessions.csv` (61 rows), `setup_day.csv`, `setups.csv`, `build_log.txt`,
`session_counts.csv` (arena / Graveyard lots per session).

- The fetch is a depth-1, blob-less, no-checkout clone per data branch and `git show HEAD:journal.db`. Never a plain
  `git fetch origin mcf-data-*` in the worktree (whole history, > 10 minutes a branch) and never a checkout.
- `build_panel.py` must run with cwd = the code checkout (`load_config()` and `mcf.research.shadow_calib.BRANCHES`
  read relative paths). It imports `mcf.config`, `mcf.costs.cost_r_lr8`, `mcf.research.shadow_calib`; no
  `pip install -e` is needed (numpy, pandas, PyYAML are in the session Python). Third argument (pack folder)
  omitted: the market-adjusted columns stay empty and `exit_after_pack` / `split_basis` read 0. Everything else is
  identical.
- Scoring scripts do not need the code checkout at all: `pd.read_csv(study_lots.csv.gz)` + numpy.

Loader for the later stages (committed file, no scratch dependency):

```python
import pandas as pd
L = pd.read_csv(K + "/2027-01-01-KQ-setup-mix/data/study_lots.csv.gz")     # already counted once
arena = L[L.graveyard == 0]; gy = L[L.graveyard == 1]
# session sufficient statistics for a ratio-of-sums mean: n_d = lots, T_d = sum r, Q_d = sum r^2
sess = arena.groupby("date").r.agg(n="size", T="sum", Q=lambda x: (x * x).sum())
# windows: ALL 2026-10-06..2026-12-31 (61), PRE ..2026-12-01 (40), POST 2026-12-02.. (21); KQ-02 window ends 2026-12-24 (57 / 40 / 17)
```

Suggestion for the build stage: copy a slim panel (`date, acct, id, strategy, graveyard, arena_era, r`) or the
per-session table into this run folder's `data/` with its sha256, so the run stands alone.

## 4. Reusable code

| Piece | Where | What it gives |
|---|---|---|
| Live loader, LR8 basis, duplicate key | `K/2026-12-31-KQ-partial-pooling/code/build_panel.py` (= KQ-02's, = `fable_review_1226/analysis/load.py`) | run 1 / kind `paper` closed lots; `r = cost_r_lr8(T, cfg)`; session = ET date of the entry fill |
| Placebo worlds PL1 / PL2 / PL3 | `K/2026-12-28-KQ-shared-day-t/code/c_placebo.py`, `c_common.py` (`Panel`, `slot_stats`, `multinomial_counts`, `stationary_idx`, `boot_t`) | PL1 = one ±1 per session times every lot's R (true mean 0 by construction); PL2 = D sessions redrawn with replacement, the real panel's average as the truth; PL3 = PL2 in stationary blocks of mean length 3. K = 2,000 worlds, inner B = 999; seeds 2026122821 / 22. Rejections stored as +1 / −1 (too high / too low), so one-sided rates are already separable |
| Day bootstrap tool | `K/2026-12-28-KQ-shared-day-t/code/shared_day_boot.py` (`draw_counts`, `unit_arrays`, `boot_from_arrays`, `shared_day_boot`) | whole-session redraw from per-session sufficient statistics; three estimators (lot-weighted, setup-day, day-weighted); null-centred bootstrap-t p and c95. A percentile / bootstrap-t base to extend to BCa |
| Independent rebuild, numpy + pandas only | `K/2026-12-28-KQ-shared-day-t/code/s1_rebuild.py`, `s2_check.py`, `i_checks.py` (`world()`) | second implementations of CR1 and the placebo worlds; typed-in t quantiles (no scipy) |
| Made-up panels | `K/2026-12-28-KQ-shared-day-t/code/a_syn.py` | 50 setups x 57 sessions, Poisson lots, true mean 0, common session shock (rho 0 / 0.2), 2,000 panels. Has NO dominant session: the panel asked for in CLAIM.md ("one session the size of 11-25") must be added to it |
| Delete-one-session jackknife | `K/2027-01-01-KQ-setup-mix/code/analyst_a/setup_mix.py` `jackknife(n, s)` | written for gaps between two flag groups; the delete-one loop over session sums is reusable, the statistic is not |
| Rule 38 columns | `mcf/analytics/robust.py` on the code branch (copy: `K/2027-01-01-KQ-setup-mix/code/analyst_a/robust_copy.py`) | `day_t`, `wo_top_days(days, k)`, `day_t_daily`; pure Python. Avg R w/o best day and best-day share are computed inline in earlier runs (`s1_strengths.py` `rob()`) |
| Cost basis | `mcf/costs.py` `cost_r_lr8(df, cfg)` / `with_cost_r(df)` | rows before 2026-11-12 re-costed with LR8, later rows keep the booked `pnl_adj` |

Not in the repo (must be written, and counted as configurations when scored): BCa interval for a ratio-of-sums mean
(acceleration from the delete-one-session values), bootstrap-t with a per-draw linearised or jackknife SE,
CR2 / CR3 cluster SEs with a small-cluster degrees-of-freedom rule, winsorised session totals, the dominant-session
made-up panel.

KQ-02 figures the new harness should reproduce first, on KQ-02's own 57-session panel (published, Live resampled
sessions, arena book, lot-weighted average, 5% target): day bootstrap PL1 / PL2 0.35% / 12.05%; session-clustered
CR1 t 3.6% / 13.2%; whole-day sign flip 12.0%; two-way t 3.5% / 5.9% (5.7% / 0.2% by side). Files:
`K/2026-12-28-KQ-shared-day-t/NOTES.md` lines 42-65 and 161, `results/i_placebo_book.csv`.

## 5. Sessions and rule changes inside the window

61 sessions: 19 in October, 20 in November, 22 in December. 40 before ARENA (10-06..12-01), 21 since
(12-02..12-31). Next session 2027-01-04; 30 ARENA-era sessions are reached on 2027-01-14 if no session is missed.

Ledger: the research-branch copy `research/ledger.jsonl` stops at 267 entries (12-02); the code-branch copy
(`$S/code/research/ledger.jsonl`) has 312: 259 effective 10-06..12-01, 10 on 12-02 (the ARENA set), 40 on
12-03..12-31, 3 dated after the window (01-04 rotation block 9 and seat fills, 01-05 earnings fix). Read dates after
12-02 from the code-branch copy only. Entries effective inside the 4 newest sessions: 12-28 late-start change,
rotation block 8, weekly Setup Generator batch; 12-29 a Graveyard move and a Setup Generator batch; 12-30 a Setup
Generator batch.

Changes that alter how a session's lots are produced (every table carries "ARENA 12-02 inside the window" and the
before / since split; full list in `K/2027-01-01-KQ-setup-mix/DATA.md` section 5):

| Effective | Change | Why it matters for an error bar |
|---|---|---|
| 10-12..10-14 | full-day windows in Testing, per-lot stacking, re-entry | lots per session jump from under 110 to 586-1,036 |
| 10-20 / 10-23 / 10-29 | −2R per-setup stop: on, then off in Testing / Setup Generator (ST-A), on in Primary | bounds a setup's session total in some accounts only |
| 11-12 | LR8 cost model, loss stops after costs | one cost basis is used throughout (journals not rewritten) |
| 11-17 | half-size testing lots | none for R (R is per unit of risk) |
| 11-23 | burst brake: 30 entries per setup per 10 minutes, all accounts | caps pile-ups from then on; 11-25 happened with it on |
| **12-02** | **ARENA**: −2R per-setup stop on closed R everywhere, 400 slots, SHOCK-V, 26 setups change account | session sizes since are 143-607 lots; nothing like 11-25 has occurred under this rulebook |
| 12-03 | fixed −20R halt removed in Testing A-H; −2R stop counts open R | |
| 12-07 / 12-14 / 12-21 | Friday reviews move setups to the Graveyard | the arena's setup list changes weekly |

## 6. Gotchas

1. **Unit of R.** `r` = the lot's result after LR8 costs divided by its own risk (entry-to-stop distance x shares).
   It is trade R, not account R, and not dollars: half-size lots (11-17) and the 0.125% risk unit (12-02) do not
   change it. "Avg R per lot" = sum of `r` / lots = a ratio of two session sums, which is why session sizes matter.
2. **Live only.** Journal `runs`: 1 = paper = Live, 2 = what-if (signals not taken, simulated), 3 = shadow. The
   journals hold 31,889 shadow and 88,498 what-if rows next to the 49,389 Live rows; the loader keeps run 1 with
   kind `paper` and a non-null exit. The committed panels hold Live rows only.
3. **Graveyard rows are in the panels** (`graveyard == 1`, 16,463 lots). Filter them out for the arena; report them
   separately or not at all. All 136 Graveyard setup ids also have arena lots (moves), so "setup" alone does not say which
   pool a lot is in.
4. **Duplicates.** `study_lots.csv.gz` is already counted once. KQ-02's `lots.csv.gz` and a fresh rebuild carry the
   21 duplicates with `dup == 1`: filter `dup == 0`.
5. **Two windows are in play.** KQ-02's rates were measured on 57 sessions (to 12-24); the record now has 61. A
   reproduction of KQ-02 must use its file; the new bands use 61. Say which on every table.
6. **Tiny early sessions.** 10-06, 10-07, 10-08 have 44, 16 and 48 arena lots from one account (4 setups on the
   first two). They get full weight in a day-weighted average and almost none in the per-lot one, and a leave-one-out
   step over them barely moves the estimate.
7. **Half days** 11-27 (490 arena lots) and 12-24 (143): 13:00 close, flagged `half_day` in KQ-02's file and
   `day_tags.csv`; not flagged in `study_lots.csv.gz` (join on date).
8. **Short bar packs** 12-02 and 12-15 concern bars only. The sessions were full and their lots are complete; no
   effect here.
9. **Session date** = ET date of the entry fill. 24 lots closed on a later calendar day (12 arena: 10-12 and 11-13)
   and 56 same-day exits came after 16:00 (all before ARENA); each is counted in its entry session.
10. **Large single lots.** 21 lots with abs(R) > 5 (13 arena), range −12.38 .. +16.63. Any winsorising in this study
    is of SESSION totals as an interval device; lot-level clipping would be a different thing and is not the claim.
11. **Sessions are not exchangeable across the 12-02 change** by design (rulebook, lot counts, setup list). Whole-
    session redraws over the whole window mix the two; that is KQ-21's question, and here only a labelled split.
12. **Setup list drifts.** 249 arena setups traded before ARENA, 210 since (244 with the Graveyard). A session's lot count depends on how many
    setups and accounts were live that day (1 account on the first 3 sessions, 10 from 11-12).
13. **Times** in the journals are UTC strings in mixed formats; the panels already carry ET (`hm`, `entry_time`).
14. **Environment.** Session Python 3.13: numpy 2.5.3, pandas 3.0.5; no scipy, pyarrow, statsmodels, arch, numba or
    matplotlib. `pip install --target $S/pylib scipy` works (PYTHONPATH, nothing installed system-wide). 4 cores,
    15 GB RAM. pandas 3 warns about mixed types in `dup_accts` when reading KQ-02's file (harmless; pass
    `low_memory=False`).
15. **Other holdouts.** KQ-10's registered holdout (12-02..12-31, by mechanism group) and KQ-16's unfinished cuts
    are not touched by a book-level interval, but do not average R by `mech` / `family_group` on that block here.
16. **Prior knowledge of the outcome.** The arena's per-lot averages before and since ARENA (to 12-24) are already
    published (KQ-02 build log, STRENGTHS). The band's centre is therefore known; what the PREREG can still fix in
    advance is the interval methods, the worlds, the pass band and the one-sided rates.

## 7. Recommended build recipe for the next stage

1. Inputs: `study_lots.csv.gz` (61 sessions) for the bands; KQ-02's `lots.csv.gz` (57 sessions, `dup == 0`) for the
   reproduction of its published rates before anything new is read.
2. Reduce each pool x window to per-session `(n_d, T_d, Q_d)`; every method on the list (delete-one-session
   jackknife, CR2 / CR3, BCa, bootstrap-t, winsorised session totals) works from those, so worlds are cheap
   (2,000 worlds x 999 inner draws on 61 sessions runs in seconds with numpy).
3. Worlds: PL1 / PL2 / PL3 as in `c_placebo.py` (reuse the seeds scheme, new seeds), plus the made-up panel with one
   11-25-sized session added to `a_syn.py`'s design. Record too-high and too-low rejections separately.
4. Pre-register before any scoring: estimator (sum R / lots), pool (arena; Graveyard as a separate line), windows
   (whole 61, before ARENA 40; since ARENA 21 printed as "cannot tell yet"), interval list, world list, K and B,
   pass band for each bar, and the count of interval x window x world cells.
5. Every table: source label (Live; Live, resampled sessions; made-up panel), the ARENA 12-02 note, and for the
   book the rule 38 columns (avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2 days).
