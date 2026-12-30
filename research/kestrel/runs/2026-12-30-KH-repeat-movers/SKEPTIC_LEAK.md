Educational only — not financial advice

# KH-04 Repeat movers — SKEPTIC (look-ahead and data)

Written 2026-12-30 after the single holdout run. Role: try to break the result in either direction (a false PASS
or a false FAIL) through look-ahead, universe, price basis, survivorship, holed files, locked-block reads and the
rebuilt-vs-stored catalogue.

Source of every number: a **bar study** on **2-year history bars** (to 2026-10-05) and **Live session bars**
(from 2026-10-06). DEV = 2025-04-07..2026-05-21 (280 sessions), HOLDOUT = 2026-06-01..2026-12-23 (141 sessions:
88 + 53 by tier). Not Live trades, not a 2-year backtest. Alpaca requests: 0. MarcoFlow requests: 0. Three raw
packs were downloaded from the public GitHub release and deleted after the check. Nothing dated
2024-11-01..2025-02-28 was read (earliest stamp in any file: 2025-03-03 14:30 UTC).

**In plain words.**
1. **Nothing broke.** I rebuilt the whole study with my own code from the per-session pack summaries and got the
   same 472,227 rows and the same numbers to the last digit: A1, A5, A6, A4 and B1, on DEV and on the HOLDOUT.
2. **No look-ahead found.** My rebuild only ever reads a name's earlier rows, and it matches the builder exactly.
   The step from raw packs to the summaries also matches on 3 sessions the builder did not check (0 differences).
3. **The provisional verdict stands: WHO = FAIL — absorbed, WHICH WAY = FAIL.** Repeat movers are real
   (6.52% against 3.98% on the HOLDOUT, 1.64 times the base rate, day t 11.6), they add nothing to the 09:50
   ranker (−0.19 points, t −0.74), and they carry no direction (−0.0019 ATR, t −0.57).
4. **Three data facts are new** and none changes a number: the pack universe is itself a trailing volatility
   screen; the 2-year packs were pulled at more than one date, so a few funds change price basis mid-history; and
   dead names repeat MORE often than survivors, so the survivor-biased tier understates the repeat rate.

## 1. What I tried to break, and what happened

| # | attack | result |
|---|---|---|
| 1 | Is any flag, rank, floor, ATR or feature built with today's or later data? | **No.** Own symbol-by-symbol rebuild that can only see earlier rows: 0 mismatches on eligibility, target, the five lag flags, CNT5, `lag_last`, `last_side`, the matching bins and the valid-exit flag over 472,227 rows; ATR14, ADV20, the nine baseline features, beta, the hedged move and the excess agree to 1e-10 or better (`skeptic_leak/rebuild_vs_builder.json`). |
| 2 | Is the raw-pack reduce step right (bars before 09:50 only in features, lists capped at the 15:54 bar, entry at 09:51 or later)? | **Yes.** Three raw packs (2025-12-11 DEV, 2026-08-18 HOLDOUT on 2-year history bars, 2026-12-10 HOLDOUT on Live session bars), every pack symbol (4,843-5,192 a session), 19 fields each, own per-symbol loops: **0 differences** (`skeptic_leak/rawcheck.json`). Bar stamps are bar starts (first 09:30:00, last 15:59:00, no seconds). |
| 3 | Is the universe chosen with today's volume or today's move? | **No, but the packs are pre-screened.** A name is in a day's pack when its mean true range over the PRIOR 14 sessions is about 1.0% or more. Tested on IVV / VOO / VTI with SPY as the stand-in: a window ending the day before explains presence on 99.5% / 99.3% / 98.2% of 457 sessions; a window that includes the day itself does worse (97.3% / 97.3% / 96.4%), later windows worse again. So the screen is known before the open. |
| 4 | Do names drop out of the packs in a way that biases the rates? | **No.** 461 of 471,133 eligible name-sessions (0.10%) are missing from the next session's pack. 6.0% of names with ATR% at 1.00-1.05% drop out, 0.01% of names above 1.5% (those 143 rows are low-priced names such as JBLU, OPEN, NIO). This is the screen of row 3 and explains the builder's `hist_gap` rows. |
| 5 | Split adjustment as of the pull date | **Real, small, already screened.** See section 3. Names affected on the HOLDOUT: 573 of 164,756 rows (0.35%). |
| 6 | Half-days and holed bar files | **Clean.** The 6 excluded sessions are the only ones where liquid names have a short day (their median is 74-216 bars against 385-390 on every good session). No good session has a hole in the 09:51-11:28 window: the worst minute still holds 89% of the session's usual names (`skeptic_leak/morning_coverage.csv`). |
| 7 | Locked-block reads | **None.** No `2024` tag, no `1day` pack, no Alpaca or MarcoFlow call in any KH-04 script; footer minimum 2025-03-03 on all 457 packs; `moves.csv` starts 2026-10-29 and the earnings calendar is asserted >= 2025-03-01. |
| 8 | Was the holdout opened before the freeze? | **No sign of it.** Analysts A, B and C read only `*_dev.parquet` (asserted in code). Frozen weights were written 20:38:07 UTC, the freeze commit is 20:39:18, the holdout files 20:39:29. The script hash equals the committed one. The frozen weights equal my own fit on the 280 DEV sessions to 9 decimals. I cannot see the push time from here (11 seconds separate commit and run). |
| 9 | Could A1 be a false FAIL (repeat flags switched off by a bug)? | **No.** In the B+R ranker each lag flag has a real weight (+0.16 to +0.28, odds about 1.2-1.3 times), but the opening 20 minutes dominate (opening range 2.21, opening volume 1.40, gap 0.83). The repeat names are already the ones that open loud. |
| 10 | Could B1 be a false FAIL (sign or hedge chain broken)? | **No.** Sanity run with the future on purpose: signing the same hedged 90-minute move by TODAY's catalogue side gives +0.50 ATR (t 34) on the HOLDOUT, so the chain shows an effect when one exists. |
| 11 | Could A5 be a false PASS (the same event in flag and target, name type, a few names)? | **No.** Flag lists end at the 15:54 bar of an earlier session and the target starts at 09:50 today. Recency, not name type: a membership 21-25 sessions ago with none in the last 5 gives 1.01 times the base rate on the HOLDOUT (1.04 on DEV). The 20 most frequent repeat names are 4.3% of repeat rows. |
| 12 | Survivorship | **Bias runs against the result, not for it.** See section 4. |
| 13 | Rebuilt catalogue against the stored one | **Carries over.** See section 5. |

## 2. Primary numbers, rebuilt (own code) — old -> new

Nothing changed. "Old" = HOLDOUT.md / FROZEN.md, "new" = `skeptic_leak/rebuild_cells.csv`. A cells in percentage
points, B1 in ATR units. Rankers are my own logistic fits (L2, C = 1.0).

| cell | block | n | sessions | avg old -> new | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| A1 = P0-WHO | DEV | 197,597 | 175 | −0.03 -> −0.029 | −0.090 | −0.139 | n/m | −0.13 |
| A1 = P0-WHO | HOLDOUT | 164,756 | 141 | −0.19 -> −0.190 | −0.251 | −0.310 | n/m | −0.74 |
| A1 | HOLDOUT, 2-year history bars | 102,872 | 88 | −0.20 -> −0.197 | −0.295 | −0.392 | n/m | −0.58 |
| A1 | HOLDOUT, Live session bars | 61,884 | 53 | −0.18 -> −0.177 | −0.306 | −0.399 | n/m | −0.46 |
| A5 | DEV | 51,414 | 280 | +2.16 -> +2.162 (6.50% vs 4.34%) | +2.127 | +2.093 | 1.9% | 13.68 |
| A5 | HOLDOUT | 26,658 | 141 | +2.54 -> +2.537 (6.52% vs 3.98%) | +2.469 | +2.400 | 3.4% | 11.57 |
| A5 | HOLDOUT, 2-year history bars | 16,858 | 88 | +2.16 -> +2.161 (6.16% vs 4.00%) | +2.056 | +1.989 | 6.0% | 8.95 |
| A5 | HOLDOUT, Live session bars | 9,800 | 53 | +3.16 -> +3.162 (7.11% vs 3.95%) | +2.988 | +2.813 | 7.3% | 7.66 |
| A6 matched | DEV | 51,414 | 280 | +1.36 -> +1.358 | +1.315 | +1.274 | 3.5% | 7.24 |
| A6 matched | HOLDOUT | 26,658 | 141 | +1.83 -> +1.830 | +1.742 | +1.653 | 5.5% | 6.79 |
| A4 % label | DEV | 197,597 | 175 | +0.29 -> +0.289 | +0.213 | +0.171 | 26.7% | 1.21 |
| A4 % label | HOLDOUT | 164,756 | 141 | +1.17 -> +1.169 | +1.111 | +1.062 | 5.7% | 4.39 |
| B1 = P0-WAY | DEV | 51,385 | 280 | +0.0004 -> +0.0004 | −0.0000 | −0.0004 | n/m | 0.14 |
| B1 = P0-WAY | HOLDOUT | 26,640 | 141 | −0.0019 -> −0.0019 | −0.0029 | −0.0036 | n/m | −0.57 |
| B1 | HOLDOUT, 2-year history bars | 16,845 | 88 | −0.0004 -> −0.0004 | −0.0020 | −0.0031 | n/m | −0.08 |
| B1 | HOLDOUT, Live session bars | 9,795 | 53 | −0.0044 -> −0.0044 | −0.0059 | −0.0071 | n/m | −0.91 |
| own hedged move, no control | HOLDOUT | 26,640 | 141 | −0.0034 -> −0.0034 | −0.0046 | −0.0053 | n/m | −0.93 |
| own raw move | HOLDOUT | 26,640 | 141 | −0.0040 -> −0.0040 | −0.0054 | −0.0063 | n/m | −0.97 |

- **What this rebuild covers:** eligibility, ATR14, ADV20, the break hold, coverage, both top-25 lists, the %
  label, the five lag flags, counts, side, all nine features and their percentiles, bins, betas, the SPY leg, the
  matched controls and the excess, the ranker fits. This closes the gap FROZEN.md flagged ("the raw-pack rebuild
  of PREREG section 8 was never done") for everything after the reduce step, and section 1 row 2 closes it for
  the reduce step on 3 sessions (the builder did 12 others).
- **What it does not cover:** the trade form R numbers (T-CONT). I did not rebuild them; a costs skeptic is
  working on those files in parallel.

## 3. Price basis (split adjustment as of the pull date)

- **What the packs show.** BITI, DXD, QID and RWM jump by exactly 2x / 4x on 2026-02-02, back by 0.5x / 0.25x on
  2026-10-06, and 2x / 4x again on 2026-11-18. SNDK jumps 8x on 2026-10-06 and back on 2026-11-18. BITO 0.5x on
  10-06 and 2x on 11-18. So the 2-year history packs were pulled on more than one date (the Feb-Oct 2026 packs
  already carry the 2026-11-18 splits, the earlier ones do not), and the Live session bars are on the price of
  the day.
- **Is it look-ahead?** A little: a 2-year bar's price level depends on splits that happened later. Ratios (ATR
  units, % moves, dollar volume) are not touched; the $5 price floor and the seams are.
- **How it is handled.** Every jump of 1.5x or more drops the name for that session and the next 14, which is
  exactly the 14 true ranges ATR14 needs. The one thing that slips through is opening volume against its 20-day
  mean (`rvol20`) for about 5 sessions after each hold, for those 6 names.
- **Size.** Names with such a seam have 573 eligible HOLDOUT rows of 164,756 (0.35%). Seam jumps between 1.1x
  and 1.5x on 2026-10-06: 3 names.
- **Check (post-hoc).** Without every name that ever had a 1.5x overnight jump (149 eligible names) and without
  `hist_gap` rows: A5 HOLDOUT +2.35 points (ratio 1.60, t 11.1; 25,006 repeat rows, 141 sessions; w/o best day
  +2.28, w/o top 2 +2.21, best-day share 3.6%), DEV +2.05 (ratio 1.48, t 13.0). B1 HOLDOUT −0.0019 ATR
  (t −0.56), DEV +0.0004 (t 0.14). No change.
- **Not measurable here:** a name that was below $5 at the time and later did a reverse split looks like a $5+
  name in the 2-year tier. The Live session tier does not have this problem, and there A5 is stronger (ratio
  1.80) and A1 the same (−0.18 points).

## 4. Survivorship

- **In the build:** names that later vanished are in the packs while they traded. 111 names eligible on DEV are
  gone from the last 20 packs (6,621 rows, 2.2% of DEV rows).
- **Direction of the bias (post-hoc, DEV, pooled rates):** names that are gone: 9.64% of repeat rows are movers
  against a 5.75% base (ratio 1.68; 1,431 repeat rows); names still there: 6.36% against 4.24% (ratio 1.50;
  49,983 repeat rows). The gone names also carry a repeat flag more often (21.6% of their rows against 17.3%).
- **Reading:** dead names move more and repeat more. The names never pulled into the 2-year packs are missing
  from both the flag and the target, so the 2-year tier most likely UNDERSTATES the repeat rate. That fits the
  tiers: ratio 1.54 on 2-year history bars, 1.80 on Live session bars (the true daily universe).
- **Still missing:** names never pulled into the 2-year packs at all; the round-9 symbol list was not found.
  The pack universe itself is "ATR% about 1% or more over the prior 14 sessions", so quiet names are absent by
  construction (they could not be eligible anyway: the study's own floor is ATR14 / price >= 1%).

## 5. Rebuilt catalogue against the stored Live Move Hunt catalogue (post-hoc, HOLDOUT, Live session bars)

The builder found 59.9% name overlap. I asked the sharper question: does the REBUILT repeat flag (known at prior
closes) predict the STORED list of the day? 20 sessions with the stored `all` set, names inside E(s) (827 of the
930 stored name-days are eligible names).

| flag | target | n flagged | sessions | rate vs base | ratio | points | w/o best day | w/o top 2 | best-day share | day t |
|---|---|---|---|---|---|---|---|---|---|---|
| any of the last 5 rebuilt lists | stored list, any decision time | 3,624 | 20 | 6.78% vs 3.43% | 1.98 | +3.36 | +3.07 | +2.75 | 13.3% | 5.26 |
| yesterday's rebuilt list | stored list, any decision time | 889 | 20 | 11.21% vs 3.43% | 3.27 | +7.78 | +6.93 | +6.03 | 15.3% | 4.92 |
| any of the last 5 rebuilt lists | stored moves decided 09:50 or later | 3,624 | 20 | 2.95% vs 1.37% | 2.16 | +1.58 | +1.27 | +1.03 | 24.0% | 3.38 |
| yesterday's rebuilt list | stored moves decided 09:50 or later | 889 | 20 | 5.29% vs 1.37% | 3.87 | +3.93 | +2.86 | +2.38 | 30.9% | 2.96 |

- The measurement carries over to the stored catalogue, with a ratio a little higher than on the rebuilt one.
- 20 sessions only; 62% of stored moves are decided before 09:50 (rows 1-2 include them and are not a 09:50
  decision).

## 6. What stands

- **WHO = FAIL — absorbed.** Unchanged. A5 is a clean measurement (no look-ahead, not name type, not a price-basis
  or survivorship artefact, holds on both tiers and on the stored catalogue). A1 is a clean zero on both blocks
  and both tiers.
- **On the PASS-or-FAIL reading the freeze stage asked about:** from this lens I support "FAIL — absorbed". The
  reading was fixed in FROZEN.md before the run; a PASS would propose a ranker feature, and the ranker test (A1)
  is the one that failed. The rate itself (A5) is reported as a fact, not as a pass.
- **WHICH WAY = FAIL.** Unchanged. B1 is zero on DEV, HOLDOUT, both tiers, with or without the control or hedge.
- **Caveats that stay:** the 2-year tier is survivor-biased and on a mixed price basis; borrow flag and fund
  class are a December 2026 snapshot; no spread data; the trade form was not rebuilt by this skeptic.

## 7. Extra looks (all post-hoc, labelled, none can pass a gate)

| # | look | rows | result |
|---|---|---|---|
| PH1 | pipeline sanity, signed by today's side (uses the future on purpose) | 1 x 2 blocks | DEV +0.535 ATR (t 42.8; 11,316 / 280), HOLDOUT +0.499 (t 34.1; 6,036 / 141). Not a result. |
| PH2 | membership 21-25 sessions ago: any / none in the last 5 / REP5 without it | 3 x 2 | HOLDOUT ratios 1.16 (t 4.2; 25,073) / 1.01 (t 0.3; 20,427) / 1.60 (t 10.5; 22,012). DEV 1.17 / 1.04 / 1.42. |
| PH3 | pre-open ranker (5 facts known before 09:30) with and without the repeat flags, recall@50 | 1 x 2 | DEV −0.53 points (t −1.39; 175 sessions; w/o best −0.65, w/o top 2 −0.75). HOLDOUT +1.20 (t 2.78; 141; +1.08 / +0.99; best-day share 10.8%; 12.33% vs 11.13%). By tier +0.76 (t 1.57) and +1.93 (t 2.36). Sign flips between blocks. |
| PH4 | clean-names cut: A5 and B1 | 2 x 2 | section 3: no change. |
| PH5 | rebuilt flag against the stored catalogue | 4 | section 5. |
| PH6 | gone names against surviving names, pooled rate | 1 (DEV) | section 4. |
| PH8 | top-20 names' share of repeat rows | 1 x 2 | 3.9% DEV, 4.3% HOLDOUT. |

- **Count: 13 post-hoc row definitions** (22 block-rows), on top of the scorer's 3. The frozen cells were
  re-computed, not re-chosen. Holdout runs of new gated cells: 0.
- No outcome was used in the pack, seam, coverage and drop-out counts (sections 1 rows 3-6, section 3 first
  three bullets).

## 8. Leads worth their own pre-registered test

1. **Repeat flags in a % -ranked target (A4) and beyond "usual suspects" (A3).** HOLDOUT +1.17 points (t 4.39,
   both tiers positive) and +0.53 (t 2.23), DEV +0.29 (t 1.21) and +0.08 (t 0.34). *Why new:* KH-04 registered
   the ATR target as primary; no study has asked whether catalogue history helps find the biggest % movers.
   *Caution:* neither cleared the DEV bar; the DEV rankers were fitted on 100 sessions and the HOLDOUT rankers on
   280, so part of the gap may be the fit, not the period. A fair test refits walk-forward.
2. **Pre-open watchlist ranker (PH3).** +1.20 points on the HOLDOUT but −0.53 on DEV. *Why new:* K4 / K6 and
   OV-06 rank at 09:50 or by yesterday's range; none used catalogue membership before the open. *Caution:* the
   sign flips, a pre-open list finds half as many movers as the 09:50 ranker (12% against 24%), and the system
   never enters before 09:50. Value would be in which names to watch, not in a trade.
3. **Survivorship size on Move Hunt rates.** Gone names repeat at 1.68 times their base against 1.50. *Why new:*
   KNOWLEDGE rates the 2-year tier survivor-biased but gives no direction or size for any Move Hunt number. A
   small study on Live session bars only (from 2026-10-06, growing daily) would give it.
4. **Data note for KNOWLEDGE (not a test).** Bar packs hold only names whose mean true range over the prior 14
   sessions is about 1% or more (index funds go in and out); the 2-year packs were pulled on more than one date,
   so BITI / DXD / QID / RWM change price basis on 2026-02-02, 10-06 and 11-18 (SNDK and BITO on 10-06 and
   11-18). Any study that needs quiet names or a continuous price series must handle both.

## 9. Files

All under `/home/user/MCF/.kh_wt/research/kestrel/runs/2026-12-30-KH-repeat-movers/`:
- `code/skeptic_leak_packs.py`, `skeptic_leak_packs2.py`, `skeptic_leak_packs3.py` — pack universe, churn, the trailing-screen test
- `code/skeptic_leak_seams.py` — overnight price jumps by session
- `code/skeptic_leak_rebuild.py` — own rebuild from the per-session summaries (about 4 minutes)
- `code/skeptic_leak_score.py` — comparison with the builder's table and the re-scored cells
- `code/skeptic_leak_rawcheck.py` — reduce step against 3 raw packs
- `code/skeptic_leak_posthoc.py` — the post-hoc looks
- `skeptic_leak/rebuild_vs_builder.json`, `rebuild_cells.csv`, `own_ranker_coefs.json`, `rawcheck.json`,
  `posthoc.csv`, `pack_sessions.csv`, `pack_churn.csv`, `overnight_jumps_by_session.csv`,
  `overnight_jumps_ge1p9.csv`, `morning_coverage.csv`

Scratch (not in git): `/home/user/kh04-scratch/skeptic_leak_daily_all.parquet`,
`/home/user/kh04-scratch/skeptic_leak_universe.parquet`. The disclaimer line at the top of each table was added
after the scripts ran (the scripts write plain tables). No commit, no push, no change to REGISTRY, KNOWLEDGE,
config, ledger or backlog by this stage.
