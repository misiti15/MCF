Educational only — not financial advice

# KH-10 News before 09:50 as a "who is in play" tag — SKEPTIC: LEAK (look-ahead and data)

Run 2026-12-31-20 KH, lane H, area KH-10. Written after the single HOLDOUT run (commit `708b1eb6`). **Every
number: bar study on Live session bars with live-ingested Alpaca news stamps** (16 DEV sessions 2026-10-20..11-10,
24 HOLDOUT sessions 2026-11-16..12-23). Not Live trades, not a 2-year backtest, not a Session replay. No trade,
no R, no cost line (LR8 would apply to any trade number; none appears). Direction is not asked. RESEARCH ONLY:
nothing outside this run folder and scratch was written; no git add / commit / push by this skeptic.

Job: try to break the result. Where my numbers differ from the run's, mine win.

**In plain words.**
1. I rebuilt everything with my own code from the raw files: the headline marks from the raw news pull, the
   price facts and the mover lists from the raw one-minute bar packs (downloaded again). **Every gated number
   comes out the same to the third decimal.** Nothing in the result is a build error.
2. I found **no look-ahead**. No headline used is stamped after 09:35:47; no price fact reads a bar from 09:50
   on; the mover lists read only bars from 09:50 on. No back-filled item is used.
3. The open question was the 09:30-09:35 news batch (2,222 of 12,406 headline rows rest only on it). The evidence
   says it was in the feed by 09:50, and it does not matter: **with only items stamped before 09:00, or only the
   prior evening, every cell still fails.** Stricter stamps make the tag a little worse, not better.
4. Two real data faults, both working AGAINST the tag (they cannot create a false lift, and removing them does
   not rescue it): about one headline row in seven carries an item that does not name the company, many of them
   a foreign company with the same ticker (Roche under ROP, VINCI under DG, Canaccord under CF); and the
   Thanksgiving items are attached to no scored session.
5. One number in HOLDOUT.md is weaker than printed: the results-headline row (DC3, +20.71) has its own
   matcher placebo of +12.28; net of it the lift is +8.43 with t 1.71 / 1.29 on 154 rows. It is a lead for
   KH-29 at most, as HOLDOUT.md already says.
6. Amendment 1 was legitimate: made on counts only, 34 minutes after the build and before any analyst file
   existed; neither part changes a number.
7. **Recommended run verdict: unchanged. Lane A FAIL (no lift over the price facts), lane B FAIL, lane C FAIL.**

Extra configurations by this skeptic: **20** (all "exploratory, post-hoc (skeptic)", scored on the already-read
HOLDOUT, none can be a finalist). Run total so far: 81 + 20 = **101** (before the other two skeptics).
Requests: **Alpaca 0, MarcoFlow 0**; GitHub 40 pack downloads (public release assets `bars-2026-10..12`, the 40
scored sessions only). Locked block 2024-11-01..2025-02-28 not read (earliest daily row 2025-03-03). No bar pack
after 2026-12-23 opened.

**Disclosure (my own slip).** The first run of my news script loaded the stored forward news-log files
`research/steady_1201/newslog/data/news_2026-12-24..12-31.csv` (headline logs, no prices) and printed their item
counts by fetch time. Nothing from them entered a number. The script now reads log files to 2026-12-23 only;
all counts below are from that version.

## 1. Verdict per claim

| # | claim (HOLDOUT.md / BUILD.md) | verdict | my number |
|---|---|---|---|
| 1 | A1 added recall@50 = −0.74 points (21.63% vs 22.37%, 239 vs 247 movers), t −0.95 / −1.05: FAIL | **stands** | −0.741; w/o best −1.057; w/o top 2 −1.384; day t −0.945; carry t −1.049; 7 sessions up; c / b refitted by my own Newton fit = 0.468539 (frozen 0.468539) |
| 2 | A2 re-order = −1.11, t −1.41 / −1.45: FAIL | **stands** | −1.105; −1.508; −1.788; t −1.415 / −1.449 |
| 3 | B1 matched precision = +0.73 (5.10% vs 4.37%), t 2.02 / 1.77; PB1 +0.48; net +0.25: FAIL | **stands** | +0.730 (5.101 vs 4.370), n 6,906, 0 unmatched; w/o best +0.585; w/o top 2 +0.473; share 23%; t 2.021 / 1.773. PB1 +0.476. Net +0.254 (w/o top 2 −0.153; share 80%; t 0.44 / 0.40) |
| 4 | C1 non-results headlines = +0.24, net of PB1 −0.24: FAIL | **stands** | +0.240 (4.443 vs 4.204), n 6,752; w/o best +0.154; w/o top 2 +0.067; share 38%; t 0.731 / 0.629. Net of B1's PB1 −0.236. Against its OWN control-vs-control placebo (+0.226): +0.013 |
| 5 | `hl_strict` guards: DA5 −1.27, DB5 +0.40 | **stands** | −1.273 (t −1.50 / −1.91); +0.397 (t 1.42 / 1.38); DB5 net of its own placebo −0.393 |
| 6 | "Nothing stamped or measured at / after 09:50 enters a feature" | **stands** | 0 of 17,694 attached items on eligible names at or after 09:50; latest stamp 09:35:47 (14.2 minutes old at 09:50). Price facts rebuilt from a frame holding ONLY bars stamped before 09:50: largest relative gap 2e-15 over 47,043 rows |
| 7 | "The 09:30 batch is the whole first-20-minutes window; 2,222 rows rest only on it; visibility unproven" | **stands, and now bounded** (section 3) | 3,784 of 3,784 such items stamped 09:30:00-09:35:47; 977 DEV + 1,245 HOLDOUT rows rest only on them |
| 8 | "No back-filled item attached" | **stands** | 8,425 items stamped before 2026-10-18 21:00 ET = exactly the id block 122,417,274..122,438,048 of this pull; 0 attached. 2026-10-19 is in no scored file |
| 9 | "Every item single-symbol, one source, `updated_at` = `created_at`" | **stands** | 40,696 of 40,696; fiscal.ai only; 0 edited |
| 10 | The target `y` and `s9` use nothing they should not | **stands** | `y` rebuilt from bars stamped from 09:50 only (+ the last close before the decision minute): 0 of 47,043 rows differ (721 DEV / 1,113 HOLDOUT movers); `y_pct` 0 differ; `s9` rank 0 differ. `s9` weights are KH-04's, fitted on 2025-04-07..2026-05-21 |
| 11 | DC3 results headline +20.71 (t 4.35 / 5.35), "marks movers strongly" | **weakened** | +20.712 reproduced, but its own control-vs-control placebo is **+12.277**; net **+8.435** (w/o best +6.594, w/o top 2 +5.051, share 25%, t 1.709 / 1.291, n 154, 23 sessions). 37 of the 154 rows rest on a headline that does not name the company, about 28 of them a different company (section 5) |
| 12 | Season shift explains the failure ("the weight was fitted where the tag meant results today") | **corrected** | The weight is not the cause: no weight helps. Fixed c / b 0.10: −0.085; 0.25: −0.362; 0.47 (frozen): −0.741; 1.00: −3.295; the weight fitted ON the HOLDOUT (in-sample, upper bound, c / b 0.167): −0.717. The tag adds no recall at any weight on these 24 sessions |
| 13 | Amendment 1 (floor wording; target `y`) was made before any score, on counts only | **stands** (section 6) | weight fitted without 2026-10-30: c / b 0.479, A1 −0.741 (identical list changes) |
| 14 | News re-pull risk bounded only between two pulls on 2026-12-31 | **improved** (section 4) | 2,080 of 2,080 pre-09:50 items on logged symbols, sessions 2026-12-02..12-23, were in the stored same-day log with the same stamp, headline and symbol; 0 of 3,607 logged items missing from the re-pull |
| 15 | Survivorship: universe from the stored packs, `classes.csv` as a flag only | **stands** | packs hold 4,698-5,244 symbols a session; 369 symbols of the first scored pack are gone from the last, 14 of them DEV-eligible names (161 name-sessions, 33 with a headline): names that leave are kept. 0 eligible names outside the news pull |

Nothing is withdrawn. Two rows are reworded (11, 12).

## 2. What was rebuilt, and how independent it is

| piece | my input | my code | against the run |
|---|---|---|---|
| headline facts (`hl_any`, `hl_strict`, `hl_on`, `hl_pm`, `hl_open`, `hl_res`, `hl_other`, item count) | `news_raw/*.jsonl` (the raw API answers) | own windows from an own calendar (weekdays minus 2026-11-26; equal to the pack sessions), own per-session loop | **0 of 47,043 rows differ** in 7 flags and in the item count (12,406 / 10,184 / 5,662 / 6,005 / 3,542 / 903 / 11,503 rows) |
| 09:30-09:49 facts (open, high, low, volume, last close, coverage) | the 40 raw 1-minute packs, downloaded again | only rows stamped before 09:50 | identical (gap 0.0) |
| mover lists (`y`, `y_pct`) | same packs | only rows stamped from 09:50 for the extremes; reference = last close before the decision minute; own ranking, ties A-Z | 0 rows differ |
| prior-session facts (prior close, ATR14, ADV20, 20-session opening volume, prior range, 5-day range, prior dollar volume) | the builder's per-session daily reductions (`daily/*.parquet`) of sessions BEFORE the scored one | own rolling code | largest relative gap 2e-15 |
| percentiles, `s9`, rank | the above | own | rank identical on every row |
| eligible set E(s) | same | own mask without the price-break hold | all 47,043 builder rows are in mine; mine has 298 more (the break hold, not rebuilt) |
| scorer (fit, top 50, re-order, matcher, placebo, day t, carry t) | own files | own (Newton logistic, own matcher; no import from the analysts' or holdout code) | A1, A2, B1, PB1, C1, DA5-`hl_strict`, DB5, DC3 identical to 3 decimals |

Not independent: the prior-session facts start from the builder's daily reductions (not from raw packs of the
prior 20 sessions); the results regex and the company-name test are the repository's registered text; the
price-break hold is taken from the builder's row set. The raw news pull itself is the run's (no second pull).

## 3. The 09:30-09:35 batch: was it knowable by 09:50?

Evidence that it was:
- **Id order.** Ids rise with the stamp: of 32,271 live items only 4 sit more than 2 minutes behind the running
  latest stamp (DoorDash / Instacart x 2 on 2026-10-29, General Motors x 2 on 2026-11-19; they touch 3
  name-sessions, none of which rests only on them). Every one of the 3,784 attached 09:30 batch items has an id
  BELOW the first id stamped after 09:50 that day: the item was written before anything later was.
- **Same-day log.** On the 16 logged sessions 2026-12-02..12-23, 675 of 675 batch items on logged symbols were
  in the stored log fetched at 16:35-16:45 ET that day, same stamp. That bounds "same day", not "by 09:50".
- KH-02 measured 19-73 seconds from stamp to visible on 9 pre-market items. The youngest batch item is 14.2
  minutes old at 09:50.

Not proven: visibility inside the 09:30 sweep itself (nobody polled the feed at 09:36). So the question was
re-scored without the batch, three ways. HOLDOUT, 24 sessions; all rows exploratory, post-hoc (skeptic):

| flag | A1 form (weight refitted on DEV) | A2 form | B1 form | B1 net of its own placebo | C1 form | C1 net |
|---|---|---|---|---|---|---|
| registered: any item before 09:50 | −0.741 | −1.105 | +0.730 | +0.254 | +0.240 | +0.013 |
| before 09:30 (`hl_strict`; = "to the 09:00 sweep": no item is stamped 09:10-09:29) | −1.273 | −0.927 | +0.397 | −0.393 | +0.186 | −0.171 |
| before 09:00 (the 08:30 sweep is the last one in) | −1.086 | −0.922 | +0.366 | −0.496 | +0.154 | −0.197 |
| prior evening only (before 00:00 of the session date) | −0.555 | −0.369 | +0.460 | −0.887 | +0.428 | −0.050 |
| ONLY the 09:30 batch (units with nothing earlier) | — | — | +0.821 | +1.226 | — | — |

Full statistics (n, sessions, w/o best day, w/o top 2 days, best-day share, day t, carry t):

| cell | n | ses | level vs base | value | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|
| X-A1-hl_0900 | 28,436 | 24 | 21.29 vs 22.37 | −1.086 | −1.417 | −1.683 | n/a (total <= 0) | −1.47 | −2.00 |
| X-A2-hl_0900 | 28,436 | 24 | 21.45 vs 22.37 | −0.922 | −1.228 | −1.486 | n/a | −1.25 | −1.65 |
| X-B1-hl_0900 | 5,355 | 24 | 5.00 vs 4.64 | +0.366 | +0.259 | +0.165 | 32% | 1.31 | 1.43 |
| X-C1-hl_0900 | 5,226 | 24 | 4.30 vs 4.14 | +0.154 | +0.056 | −0.029 | 65% | 0.55 | 0.61 |
| X-A1-hl_eve | 28,436 | 24 | 21.82 vs 22.37 | −0.555 | −0.676 | −0.805 | n/a | −1.85 | −1.64 |
| X-A2-hl_eve | 28,436 | 24 | 22.00 vs 22.37 | −0.369 | −0.487 | −0.610 | n/a | −0.90 | −0.86 |
| X-B1-hl_eve | 3,019 | 24 | 5.23 vs 4.77 | +0.460 | +0.326 | +0.210 | 32% | 1.23 | 1.50 |
| X-C1-hl_eve | 2,944 | 24 | 4.47 vs 4.04 | +0.428 | +0.269 | +0.154 | 40% | 1.24 | 1.71 |
| X-A2-hl_strict | 28,436 | 24 | 21.44 vs 22.37 | −0.927 | −1.322 | −1.584 | n/a | −1.18 | −1.48 |
| X-C1-hl_strict | 5,520 | 24 | 4.27 vs 4.09 | +0.186 | +0.104 | +0.018 | 47% | 0.68 | 0.69 |
| X-B1-batch_only | 1,245 | 24 | 5.63 vs 4.81 | +0.821 | +0.477 | +0.124 | 44% | 0.98 | 0.95 |

Reading: no cutoff turns a fail into anything else. The batch-only units are not where the matched lift hides
in any reliable way (+0.82 on 1,245 units, t under 1, 44% of it one day). If the batch had leaked future
information the registered flag would beat the strict one clearly in lane A; it is −0.74 against −1.27 and
−1.09, all below zero. **The verdicts do not depend on the batch.** DEV values are in
`skeptic_leak/03_cells.csv` (A1 forms leave-one-session-out: before 09:00 −0.01, prior evening −0.01).

## 4. Back-fill, re-pull, windows

- **Back-fill.** Live ids run 100,000,008..151,162,976; the 8,425 pre-cut stamps are all in the insert block
  of 2026-11-13 and none is attached. A session whose window starts before 2026-10-18 21:00 ET is not scored.
- **Feed now against feed then.** See row 14. For October and November no stored log exists: the risk that
  items were deleted or re-tagged between those sessions and the pull of 2027-01-01 is **not bounded** there.
  December shows none (0 of 3,607).
- **Weekend windows.** 9 scored sessions (3 DEV, 6 HOLDOUT) have a weekend window: 8 of 65.8 hours and
  2026-11-30 of 68.8 hours (from Friday 13:00).
  Headline share of E(s): Monday 28.2%, other days 24.4-27.1%; prior-evening share Monday 15.0% against
  10.1-11.5%. A split of the replicated HOLDOUT series (no new configuration): A1 −0.69 on the 6 long-window
  sessions, −0.76 on the 18 others; B1 +0.63 against +0.76. Nothing hides there.
- **Thanksgiving hole (a design gap, not a leak).** Items stamped 2026-11-25 16:00 .. 2026-11-27 13:00 belong
  to the unscored half-day and are attached to NO scored session: 500 items, 460 on names eligible on
  2026-11-30; **140 names eligible on 2026-11-30 had such an item and carry `hl_any` = False.** This follows
  PREREG section 5 as written ("the close of the prior TRADING session"). It weakens the flag on 1 of 24
  sessions. Same for 2026-12-03 and 2026-12-16 only in that their windows start at the close of an unscored
  (short-pack) session, which is correct.
- **Locked files before the freeze.** Access times cannot show it (all still at 02:39:04 UTC, the build's own
  hash pass; the file system does not update them on later reads). The analyst scripts assert that no path
  contains "locked", "holdout" or "purge"; `holdout.py` at the freeze commit has the hash in
  `frozen/manifest.json` (`07047d52...`) and is the file that ran. The freeze was committed at 02:56:40 UTC, the
  run started at 02:56:50 UTC on that head. No sign of an early look; it cannot be proven from the files.

## 5. Symbol-match errors (new)

Every item carries exactly one symbol, so "a fund tagged with its holdings' news" does not happen (49 headline
rows on 7,107 fund name-sessions). The fault is the other way: **the vendor tags by ticker across exchanges.**

- Share of headline rows with NO item that names the company (the repository's `name_ok` test on
  `classes.csv` names): DEV 666 of 5,500 (12%), HOLDOUT **980 of 6,906 (14%)**. This is an upper bound: the test
  also misses true items ("Exxon Mobil", "Google", "TSMC", "Disney's") and 5,514 name-sessions have no class
  row. A 200-item sample is in `skeptic_leak/01_sample_200_items_not_naming_the_company.csv`; wrong-company
  examples: Roche under ROP, VINCI under DG, Schneider Electric under SU, Canaccord Genuity under CF, TELUS
  under T, Petards Group under PEG, Tikehau under TKO, AmRest under EAT.
- Results headlines: 37 of the 154 HOLDOUT results rows do not name the company; reading all 37
  (`skeptic_leak/01_holdout_results_items_not_naming_the_company.csv`), **about 28 are a different company**
  (Santacruz Silver under SCZ, Selvita under SLV, Kreditbanken under KRE, Hays under HAS, AmeriTrust under AMT,
  Gentili Mosconi under GM). About 18% of the HOLDOUT "results" units are not results of that name.
- Effect: noise in the flag, so a bias TOWARD zero, not a false lift. Re-scored with named items only
  (HOLDOUT, exploratory, post-hoc):

| cell | n | ses | level vs base | value | w/o best | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|
| X-A1-hl_named (weight refitted on DEV) | 28,436 | 24 | 21.01 vs 22.37 | −1.362 | −1.705 | −1.968 | n/a | −1.86 | −2.15 |
| X-B1-hl_named | 5,926 | 24 | 5.12 vs 4.45 | +0.668 | +0.545 | +0.418 | 22% | 1.64 | 1.37 |
| X-B1-hl_named net of its own placebo | 5,926 | 24 | — | +0.179 | −0.043 | −0.265 | 123% | 0.29 | 0.28 |
| X-C1-hl_named | 5,804 | 24 | 4.38 vs 4.27 | +0.110 | −0.012 | −0.121 | 111% | 0.29 | 0.24 |
| X-DC3-named (results headline that names the company) | 117 | 23 | 36.15 vs 12.70 | +23.451 | +21.790 | +20.410 | 11% | 4.49 | 4.83 |
| X-DC3-named net of its own placebo (+11.010) | 117 | 23 | — | +12.441 | +10.620 | +8.983 | 18% | 2.42 | 1.78 |

Cleaning the tag does not rescue lanes A, B or C. It does sharpen the results row a little (36.1% of 117
against 32.5% of 154), which belongs to KH-29, not here.

## 6. Amendment 1

- Timeline (commit times, UTC 2027-01-01): PREREG 01:48; build `ad01d4f9` 02:20; INFRA note 02:22; **Amendment 1
  `e1702428` 02:24**; rebuild 02:45; analysts 02:51; freeze 02:56; HOLDOUT 02:58. No analyst, freeze or holdout
  file exists in git before the amendment; the build prints counts only (I read `build_counts.json` and
  `check_build.json`: sessions, rows, names per list, headline name-sessions, hashes, seam gaps).
- (a) The floor "fewer than 40 target names" counted DISTINCT names of two lists of 25; 2026-10-30 has 25 up +
  25 down with 11 on both. Confirmed from the raw bars: every one of the 40 scored sessions has 25 + 25 in my
  rebuild, 39 to 50 distinct. The old wording measured list overlap, not missing data: a drafting error.
  Sensitivity: the weight fitted without 2026-10-30 is c / b 0.479 and gives the same A1 (−0.741).
- (b) The target: `y` (to 15:00) is the label the frozen baseline was fitted on; `y1530` differs on 5 HOLDOUT
  rows and HOLDOUT.md prints the side check (−0.74 / −1.10 / +0.76 / +0.27). No verdict depends on it.
- **Legitimate.** One remark for the record: the INFRA note and the amendment are 2 minutes apart and the first
  build had to be thrown away and repeated (byte-identical); nothing was gained or lost by it.

## 7. Results-season imbalance (749 DEV against 154 HOLDOUT results rows)

- Confirmed from the raw pull: 749 / 154 results rows, 13.6% / 2.2% of headline rows.
- It is a real shift, and PREREG named it before any score. But it is **not the reason lane A fails** (row 12):
  the tag adds no recall at any weight, including the weight chosen on the HOLDOUT itself.
- It is the reason DEV looked better than it was: DEV B1 +3.03 is mostly results rows (DEV C1 +0.59, net of
  the matcher +0.02 in HOLDOUT.md; +0.66 against its own placebo here).
- The thin HOLDOUT results row (154, of which about 28 wrong-company) cannot carry a claim in either direction;
  see row 11.

## 8. Configurations and files

- Replications (not new configurations): A1, A2, B1 + PB1, C1, DA5-`hl_strict`, DB5, DC3.
- **Extra configurations: 20**, all exploratory, post-hoc (skeptic), on the HOLDOUT that was already read:
  cutoff forms 11 (A1 / A2 / B1 / C1 x before 09:00 and prior evening = 8; A2 and C1 with `hl_strict` = 2;
  B1 batch-only = 1); named-item forms 4 (A1, B1, C1, DC3); Amendment sensitivity 1 (DEV without 2026-10-30);
  weight sweep 4 (c / b 0.10, 0.25, 1.00 and the in-sample HOLDOUT fit). None can be a finalist; none passes
  anything.
- Rule / config context: no trade number appears, so no sizing, stop or filter change inside 2026-10-20..
  2026-12-23 touches these rows.

Files written (this skeptic only):
- `SKEPTIC_LEAK.md`
- `code/skeptic_leak_00_fetch.py` (40 pack downloads), `code/skeptic_leak_01_news.py`,
  `code/skeptic_leak_02_bars.py`, `code/skeptic_leak_03_score.py`, `code/skeptic_leak_04_misc.py`
- `skeptic_leak/01_news_checks.json`, `skeptic_leak/01_holdout_results_items_not_naming_the_company.csv`,
  `skeptic_leak/01_sample_200_items_not_naming_the_company.csv`, `skeptic_leak/02_bars_rebuild.json`,
  `skeptic_leak/03_cells.csv`, `skeptic_leak/03_per_session.csv`, `skeptic_leak/03_summary.json`,
  `skeptic_leak/04_misc.json`
- Scratch (not in git): `/home/user/kh10-scratch/skl/` (40 raw packs, own universe, own flags; scratch total
  2.1 GB).

Re-run: `PY=/home/user/kh10-scratch/venv/bin/python; for k in 00_fetch 01_news 02_bars 03_score 04_misc; do $PY
code/skeptic_leak_$k.py; done` (from the run folder; about 3 minutes; no Alpaca key needed).

## 9. Left open

1. Visibility of the 09:30 sweep at 09:36-09:50 is inferred (id order, same-day log, KH-02's 9 items), not
   measured. A first-seen logger polled at 09:40 and 09:49 would close it (KH-13's question).
2. Deleted / re-tagged items before 2026-12-01 cannot be bounded (no stored log).
3. The wrong-company share is an upper bound from a name test; a hand count of the 200-item sample was not done.
4. Any later news study on this feed should drop items that do not name the company and attach holiday items
   to the next scored session; both are design notes for a new pre-registration, not changes to this result.
