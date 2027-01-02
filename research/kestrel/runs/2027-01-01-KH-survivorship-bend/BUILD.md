Educational only — not financial advice

# KH-20 BUILD — survivorship bend: sessions, today's list, entities, TRUE and survivor-style universes

Built 2027-01-02 (market closed) by the data builder, after PREREG.md was committed (11093ea5).
**Nothing was scored: configurations scored so far = 0.** Only counts, coverage, missing-data shares and numerical
differences were printed. No base rate, repeat rate, lift, recall or mean of any move was computed or read.
This is a **BAR STUDY** on **Live session bars** (`bars-2026-10/11/12`, 1min + 1day packs, 2026-10-06..2026-12-31)
and **2-year history bars** (`bars2y-2025-03`..`bars2y-2026-10`, 1min packs only, to 2026-10-05). Not Live trades,
not a 2-year backtest, not a Session replay. The two tiers are never mixed in one number. No R appears anywhere
(no trade is formed), so no cost model is applied. **Alpaca requests by this stage: 0** (the list snapshot is the
scout's, 2 GETs). **MarcoFlow requests: 0.** Only public GitHub release assets were downloaded.

**Failures and warnings first.**
1. **LOUD — verdict input under the FAIL line (not an INFRA floor).** Under S-LIST only **5 dropped entities / 56
   dropped eligible name-sessions** exist on the Live block (KVUE 19, ROKU 23, VRNS 12, INDV 1, VAL 1; on 24 of 57
   sessions, none after 2026-11-06; 45 of the 56 lie in the 52 repeat-scored sessions). PREREG section 7 reads
   FAIL ("too few dead names at this distance") below 8 entities / 100 name-sessions. That is a real finding about
   the 0-3 month distance, not a data fault. The analysts still get every table.
2. **LOUD — one builder deviation from PREREG, made on names and prices only, before any score: the rename test.**
   PREREG's literal rule (5 closes within 0.5%) accepts chance look-alikes: it "renames" KVUE -> KURE, ROKU ->
   SMLV, VAL -> DFVX, VRNS -> DDEC, INDV -> BKDV (funds that happened to trade near the same price on 6-14 of 20-53
   common dates). Taken literally, 36 symbols are "carried" and S-LIST drops **0** entities. The entity map uses
   a strict rule instead (section 5): every common date must match and the largest deviation must be <= 0.1%.
   13 renames pass, all with deviation 0.000000 on every common date. Both columns are in `rename_matches.csv`.
3. **The PREREG "recall@50 level on the daily basis against the minute basis" check was NOT printed**, because
   the builder's brief is to print no rate and no recall. In its place: names-only overlap (section 6).
   Analyst B should state the TRUE recall@50 level against KH-04's and flag a gap over 3 points.
4. Every INFRA floor passes (section 3). All checks pass (section 6).

**In plain words.**
1. Sessions are exactly as PREREG expected: **57 good Live sessions** (52 with repeat flags) and **373 good
   2-year sessions** (plus 25 warm-up). 462 packs read; 7 excluded, all on the fixed list.
2. The 2-year build is KH-04's, reproduced to the row: 2,119,902 / 508,687 / 1,846 / 34,614 on KH-04's own four
   funnel counts and 410,343 + 61,884 eligible rows to 2026-12-23, all identical.
3. Live block: 64,754 eligible name-sessions (median 1,135 a session). 2-year block: 405,452 (median 1,087).
4. Names a rebuild today would not carry are few among liquid names: S-LIST removes 56 rows (0.09%), S-REBUILD
   352 rows (0.54%; mostly 5 still-listed names with a partnership flag or a new exchange code, present every day),
   P-GONE 2,481 of 405,452 rows (0.61%; 15 entities).
5. No look-ahead: 0 of 452,151 feature cells changed on 5 sessions when every bar from 09:50 on was altered.
6. Two sessions rebuilt from raw packs with separate loop code: 0 names differ, largest difference 5e-16.

## 1. Files

Scratch `/home/user/kh20-scratch/build/` (not in git; 0.8 GB with the reduced pack data, venv 0.3 GB, scout files 0.1 GB; limit 4 GB).

| file | rows | sha256 (first 12) | what |
|---|---|---|---|
| `universe_live.parquet` | 64,754 (57 sessions, 1,524 symbols, 1,522 entities; 108 columns) | `321a4d501f51` | one row per eligible name-session, LIVE block, universes `t` / `sl` / `sr` |
| `universe_2y.parquet` | 405,452 (373 sessions, 1,964 symbols; 82 columns) | `f18817842cdf` | one row per eligible name-session, 2Y block, universes `p` / `pg` |
| `sessions.csv` | 462 | `77ac1f09583c` | one row per pack session, both blocks (also in git) |
| `assets_snapshot.csv` | 33,309 symbols (from 33,574 list rows) | `c215483f256c` | the 2027-01-02 list with the `candidate_assets()` verdict (git: `.csv.gz`) |
| `entities.csv` | 8,247 symbols ever in a pack | `5ff04b412a32` | entity map, list status, drop flags, profile (git: `.csv.gz`) |
| `rename_matches.csv` | 146 candidate pairs (36 symbols literal, 13 strict) | `2cb046ad8f48` | every rename candidate, literal and strict (also in git) |
| `dropped_per_session.csv` | 462 | `5b120236904b` | per session: dropped names in the pack and in E(s), each universe (also in git) |
| `basis_overlap.csv` | 57 | | names-only overlap, daily basis against minute basis, Live dates (also in git) |
| `build_counts.json` | | | every count here, file and script hashes, feature-column lists (also in git) |
| `daily/`, `catraw/`, `d1/`, `d1own/`, `meta/` | 462 sessions (d1: 61) | | reduced pack data: minute-built daily bar + 09:30-09:49 facts; best 90-minute moves; Live daily bars dated BEFORE the session; the session's own daily bar (never a feature); session facts and pack metadata |

In git (`research/kestrel/runs/2027-01-01-KH-survivorship-bend/`):
- `code/build_kh20.py` sha256 `485267a54aac…`, `code/check_build.py` `7654904d4eb0…`.
- `code/build_kh04.py` (`1424a119b049…`) and `code/build_kh03.py` (`098fa8d2e2b9…`): byte-identical copies of the
  KH-04 / KH-03 builders; the originals are untouched. Reused: asset listing, download, footer check, minute
  grid, `reduce_arrays`, `daily_features`, `rank_desc`, `pct_rank`.
- `build/`: `sessions.csv`, `dropped_per_session.csv`, `rename_matches.csv`, `basis_overlap.csv`,
  `build_counts.json`, `check_build.json`, `assets_snapshot.csv.gz`, `entities.csv.gz` (both over 1 MB plain, so
  gzipped for git; the plain files are in scratch), `entities_off_list_or_dropped.csv` (the 198 symbols that are
  off the list, dropped by a universe, or flagged `inactive_now` by a pack: readable without unzipping).

Re-run (list 15 s, reduce 6 minutes in 4 shards, assemble 1 minute, checks 4 minutes):
```
C=research/kestrel/runs/2027-01-01-KH-survivorship-bend/code; S=/home/user/kh20-scratch/build
PY=/home/user/kh20-scratch/venv/bin/python        # numpy pandas pyarrow requests pyyaml
$PY $C/build_kh20.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh20.py reduce --out $S --shard $i/4 & done; wait
$PY $C/build_kh20.py assemble --out $S            # reads /home/user/kh20-scratch/scout/assets_2027-01-02.parquet
$PY $C/check_build.py --out $S                    # re-downloads 5 + 24 packs for the look-ahead and independent checks
```

## 2. Sessions

| block | dates | pack sessions | good | not good |
|---|---|---|---|---|
| warm-up | 2025-03-03..2025-04-04 | 25 | 25 | — (20 daily + 5 list sessions; no rows in the files) |
| **2Y** | 2025-04-07..2026-10-05 | 376 | **373** | half-days 2025-07-03, 2025-11-28, 2025-12-24 |
| **LIVE** | 2026-10-06..2026-12-31 | 61 | **57** (repeat-scored: 52, from 2026-10-13) | half-days 2026-11-27, 2026-12-24; short packs 2026-12-02, 2026-12-15 |

- Matches PREREG (57 / 52 / 373). The scout's "64 Live packs" is 61: the three months hold 19 + 20 + 22 sessions.
- No session fails the FULL test outside the fixed list. All 457 sessions shared with KH-04's committed
  `sessions.csv` agree on SPY bars, symbol counts, `good` and `gidx` (0 mismatches).
- Earliest stamp opened: 1min 2025-03-03 14:30 UTC; 1day 2026-07-20. 61 `1day` packs opened, all Live
  (0 before 2026-10-06). No `bars2y-2024-*` tag, nothing dated 2024-11-01..2025-02-28. Footer checked before
  every read.
- `gidx` = index over all 455 good sessions (warm-up 0-24, 2Y 25-397, LIVE 398-454). `dist_sessions` = good pack
  sessions strictly after the session (2026-12-31 = 0, 2026-10-06 = 56); `dist_cal_days` = calendar days to
  2027-01-02. `scored_base` / `scored_repeat` as PREREG section 3.
- Live packs: sessions 2026-10-06..11-16 (30) were fetched 2026-11-16; later ones the same night or within days.
  2-year packs were fetched 2026-11-16..19. `universe_source`, `fetched_at`, `asked`, `no_bars` come from each
  pack's own metadata.

## 3. INFRA floors (PREREG section 9): all pass

| floor | value | limit |
|---|---|---|
| good LIVE sessions, base / repeat | 57 / 52 | >= 50 / >= 45 |
| good 2Y scored sessions | 373 | >= 350 |
| eligible names a session, median (lowest) | LIVE 1,135 (987); 2Y 1,087 (860) | >= 800 |
| REP5 names a session, median (lowest), TRUE | 184.5 (153) | >= 40 |
| LIVE rows with a missing fact (any of nine) | 0 of 64,754 (0.0%) | <= 5% |
| asked symbols with no bars, worst LIVE session | 31 of 5,213 = 0.59% (2026-12-15, an excluded session); 584 over 61 sessions | <= 1% |
| asset snapshot | 14,449 active + 18,860 inactive symbols | both read, >= 10,000 active |
| earliest stamp; 1day packs before 2026-10-06 | 2025-03-03; 0 | >= 2025-03-01; 0 |

**Verdict inputs, not floors (PREREG section 7): 5 dropped entities / 56 dropped eligible name-sessions under
S-LIST, against the FAIL line of 8 / 100.** See the top of this file.

Other counts (no outcome used):
- LIVE funnel: 286,895 pack symbol-sessions on good sessions; 70,137 pass the price / ATR / $95M / 20-bar floors;
  222 dropped by the price-break rule (24 names: CTVA, the NVDA funds from 2026-11-23, SOXS, MSTZ, ...; list in
  `build_counts.json`); 5,161 dropped for 09:50 coverage; 64,754 kept. 1 pack symbol-session had no 1day rows.
- Every session has 25 up + 25 down names in every universe; distinct movers a session 39-50 (LIVE), 31-50 (2Y).
- 2Y `hist_gap` rows (KH-04's flag: the last 20 daily rows span more than 20 sessions): 4,634 (1.1%).
- Asked-with-no-bars on the 2Y tier: median 23 a session, worst 1.08% (no floor for that tier).

## 4. Today's list and who is dropped

`assets_snapshot.csv`: the scout's 2027-01-02 pull (2 GETs, 33,574 rows, sha256 `53beac35301a…`), one row per
symbol (265 symbols appear twice). `is_candidate` replays `mcf/replay/packs.py candidate_assets()` row by row:
major exchange, no `.` or `/`, active rows must be tradable, no `ptp` attribute; a symbol is a candidate when any
of its rows passes. **14,913 candidates** (the scout's set arithmetic gave 14,911; the 2 extra, ENGY and RISE,
have an active row that passes and a second, inactive row of another security carrying a partnership flag).
 Fail reasons: exchange 17,447, symbol characters 841,
partnership flag 71, active-not-tradable 37.

Symbols ever in a pack: 8,247. Off today's list: 111 (13 carried by a rename, 98 not). Dead names vanish from
the list; only 17 pack names are merely inactive (all 17 are also the packs' `inactive_now` names).

| universe | block | rule as built | entities dropped (eligible) | eligible name-sessions dropped | sessions touched |
|---|---|---|---|---|---|
| TRUE `t` | LIVE | every row | — | — (64,754 rows) | — |
| S-LIST `sl` | LIVE | `drop_slist`: the entity has no symbol on the list | **5**: KVUE, ROKU, VRNS, INDV, VAL | **56** (0.09%) | 24 of 57, last 2026-11-06 |
| S-REBUILD `sr` | LIVE | `drop_srebuild`: the entity fails `candidate_assets()` | **12**: the 5 above + AGQ, EPD, GS, UGL, KOLD (partnership flag) + ET, DDS (exchange code not in the major-exchange set) | **352** (0.54%) | 57 of 57 |
| PACK `p` | 2Y | every row | — | — (405,452 rows) | — |
| P-GONE `pg` | 2Y | `drop_pgone`: off the list, or inactive on it | **15**: off list AES, IRDM, KVUE, MKTX, OGN, PSKY, QRVO, ROKU, TECH, VAL, VRNS, WBD; inactive CADE, CIVI, DNB | **2,481** (0.61%); 2,359 of them off-list | 373 of 373 (4-10 names a session) |

- Renames carried into every Live universe: BKH -> HZN (22 eligible sessions), MSGS -> MSGK (5). The other 11
  renamed symbols were never eligible.
- `dropped_per_session.csv` has the per-session count of dropped names in the pack and in E(s) for each rule.
  In the pack (all names, not only liquid ones) S-LIST drops 22 names on 2026-10-06, 18 on 10-20, 9 on 11-13,
  8 on 11-17, 0 from 12-28; in E(s) it drops 2-3 a session to 2026-11-03, 1 to 11-06, 0 after.
- Type guess of the 36 unmatched off-list names that were in a Live pack (bars only): 24 other, 6 distress,
  6 pinned. Of the 5 eligible ones only VRNS is "pinned" (last-10-session true range 0.45% of price).
- P-GONE: PREREG's wording allowed two readings for the packs' `inactive_now` names. They coincide: all 17 are
  inactive on today's list, and the 3 that were ever eligible (CADE, CIVI, DNB) are dropped.

## 5. Entity map and the rename rule (the one deviation)

PREREG test for a symbol X that is off today's list: a listed symbol Y whose daily closes, in a Live `1day` pack
of a session after X's last pack session, are within 0.5% of X's closes on at least 5 dates on which X was in the
packs (all common dates if fewer, minimum 3), Y not in the 1-minute packs on those dates.

- Implemented literally first (`literal` column): 146 candidate pairs for 36 symbols; 18 symbols have several
  candidates (BIPC has 25). Among roughly 8,000 listed symbols, 5 near-equal closes out of 50 happen by chance.
- **Strict rule used for `entity` / `successor` (`strict` column):** literal AND every common date matches AND
  the largest deviation is <= 0.1%. Result: 13 symbols, each with exactly one candidate, each with deviation
  0.000000 on all 4-55 common dates: ACHV -> QUIT, ARKB -> TBIT, ATII -> NANO, BKH -> HZN, CCXI -> AGLT,
  LAB -> TRLN, MGPI -> CASK, MSGS -> MSGK, PTLE -> ZYN, RACC -> OAKH, SVAQ -> EIGQ, TCBI -> TXCP, VBNK -> VRSA.
  The 23 rejected literal matches agree on 14%-88% of their common dates (one on 5 of 5, HZO -> EQL, at 0.45%).
- Decided from names, dates and closes only; no move after 09:50, no mover list and no rate was looked at.
  Effect on the verdict input: literal rule 0 dropped entities; strict rule 5.
- X's closes come from the Live `1day` packs where they hold the date, else from the last 1-minute bar.
- A successor symbol is often already in the 2-year packs (they were rebuilt from the later list and carry the
  history under the new name), so "Y not in the packs" is applied per date, as PREREG says.
- Cannot be seen: a rename whose new symbol never entered a later Live universe; any rename of a name whose last
  pack is before 2026-07-20 (39 of the 111 off-list symbols: no `1day` pack reaches back that far); a rename
  across a split between the two fetch dates. Such names count as dropped.
- `entity` = the successor if matched, else the symbol. Flags, membership and repeat flags follow the entity.
  No entity appears twice in one session (checked).

## 6. Checks (`build/check_build.json`)

| check | result |
|---|---|
| KH-04 agreement (2Y block is "KH-04's build unchanged") | **PASS.** Pack symbol-sessions on good sessions to 2026-12-23: 2,119,902 = KH-04. Rows passing the floors 508,687; break-hold drops 1,846; coverage drops 34,614: all equal. Eligible rows 2025-03-31..2026-10-05: 410,343 = KH-04 (4,891 + 296,363 + 6,217 + 102,872); minute-basis rows 2026-10-06..12-23: 61,884 = KH-04. |
| Look-ahead, perturbation + cut | **PASS.** 5 sessions (Live session bars 2026-10-20, 11-17, 12-30; 2-year history bars 2025-10-22, 2026-08-18). Pack downloaded again; every bar from 09:50 on changed (prices x 0.5-1.5, volume, 10% deleted); on Live also every daily bar dated on or after the session (x 1.37); every later session removed; reduce + assemble re-run. **0 of 452,151 feature cells changed** (91 columns Live, 70 columns 2Y: eligibility, facts, percentiles, repeat flags, score, the three top-50 lists, in every universe), eligible row set identical, 0 cells of the 09:30-09:49 reduce facts, while 4,803-5,195 closes and 348-519 target cells `y_*` a session did change (the perturbation bites). With later sessions cut, 0 cells changed in 605,667 earlier rows, all columns. The stored reduce files reproduce exactly from the fresh downloads. SPY's bars were not deleted (only re-priced): "good session" is a full-day property of the session by PREREG section 3, not a 09:50 column. |
| Independent recomputation | **PASS.** Live sessions 2026-10-20 (3 S-LIST-dropped names eligible, a renamed symbol in the window) and 2026-11-17 (the BKH -> HZN switch inside the lag window), each with its 5 lag sessions, rebuilt from 24 re-downloaded raw packs by separate per-symbol loop code that imports none of the builder modules: eligible set of all 12 sessions **0 names differ**; both top-25 lists in all three universes **0 names differ**; all 2,284 rows of the two target sessions, 15 fields (prior close, ATR14, ADV20, n_daily, nine facts, both moves): largest relative difference **5.3e-16**; ATR14 against `mcf.features.atr`: 3.9e-16; repeat flags in three universes 0 cells differ; score 2.7e-15; top-50 lists 0 names differ. 2Y: 13 rows of 2026-08-18, 10 fields from the reduced daily chain by loop: 3.6e-16. |
| Catalogue and every per-universe column rebuilt twice | **PASS, all 430 sessions (PREREG asked for 12), all 5 universes.** Second code path (pandas sort / counting / merge): ranks and top-25 lists 0 mismatches; percentiles 0.0; score 3.6e-15; top-50 lists 0; repeat flags 0. |
| Structure | 0 duplicate (session, symbol) or (session, entity) rows; 0 rows on excluded or warm-up sessions; per-universe columns null exactly outside the universe; 50 names in each top-50 list on every session; `drop_srebuild` and `drop_pgone` contain `drop_slist`. |
| Daily basis against KH-04's minute basis, Live dates to 2026-12-23 (names only, 53 sessions) | 97.5% of daily-basis eligible names are also eligible on the minute basis (95.7% the other way); **89.9%** of TRUE catalogue names are also in the minute-basis (CAT75) list (lowest session 75.5%); 75.3% of the top-50-by-score names are shared. Stated as PREREG asks; not a floor. The recall@50 level itself was not printed (top of file, point 3). |
| Ranker | `runs/2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json` `holdout.main.B`, file sha256 in `build_counts.json`; intercept −6.1473, nine coefficients; not refitted. |

## 7. Columns

**`universe_live.parquet`** (one row = one name of E(s) on one good Live session; a row is in universe `t`
always, in `sl` when `in_slist`, in `sr` when `in_srebuild`).
- Keys: `session`, `symbol`, `entity`, `gidx`. Membership: `in_slist`, `in_srebuild`.
- Raw facts, known at 09:50 (same for every universe): `prev_close`, `atr14`, `adv20`, `n_daily`, `atr_pct`,
  `ladv`, `prng`, `rr5`, `pdv`, `gap`, `or20`, `rvol20`, `fo20`, `<f>_miss` (all False: 0 missing).
- **NOT known at 09:50** — own best 90-minute moves from 09:50, ATR units: `mv_up`, `mv_dn`.
- Per universe u in `t`, `sl`, `sr` (null outside u): `n_E_<u>`; targets `y_<u>`, `y_up_<u>`, `y_dn_<u>`,
  `rank_up_<u>`, `rank_dn_<u>` (**not known at 09:50**); `<f>_pr_<u>` (nine percentiles); `mem1_<u>`..`mem5_<u>`,
  `rep5_<u>`, `cnt5_<u>`; `score_<u>`; `top50_score_<u>`, `top50_or_<u>`, `top50_gap_<u>`.
- Rates per session and universe: R1 = sum(`y`) / `n_E`; R2 = sum(`y` and `rep5`) / sum(`rep5`); R3 = R2 / R1;
  R4 = [sum(`y` and `top50_or`) / sum(`y`)] / (50 / `n_E`); R5 the same with `top50_gap`; R6 = sum(`y` and
  `top50_score`) / sum(`y`). Use `sessions.csv` `scored_base` (57) and `scored_repeat` (52).

**`universe_2y.parquet`**: the same with universes `p` (always) and `pg` (when `in_pgone`), plus `hist_gap`;
facts on KH-04's minute basis.

**`entities.csv`**: `symbol, entity, first_pack, last_pack, n_pack_sessions, n_elig_sessions` (TRUE + PACK rows),
`on_list, list_status` (`active` / `inactive` / `off_list`), `is_candidate, cand_fail_reason` (`exchange`, `ptp`,
`not_tradable`, `symbol_chars`, `off_list`, `off_list_rename_carried`), `successor, rename_match_n,
rename_max_dev, drop_slist, drop_srebuild, drop_pgone, inactive_now_meta, last10_tr_pct, last_price, ret20_last,
type_guess`. The drop flags follow the ENTITY (a carried rename is not dropped); `is_candidate` is the symbol's own.

**`dropped_per_session.csv`**: `session, block, tier, good, gidx, dist_sessions, dist_cal_days, n_pack,
n_pack_off_list, n_pack_rename_carried, n_pack_drop_slist, n_pack_drop_srebuild, n_pack_drop_pgone, n_E,
n_E_rename_carried, n_E_drop_slist, n_E_drop_srebuild, n_E_drop_pgone` (the `n_E_*` columns are empty on
sessions that are not scored).

## 8. Build choices (readings of PREREG, none a change of a threshold except section 5)

1. **LIVE prior-day facts** come only from the session's own `1day` pack, rows dated before the session (the
   own-day bar is split off at the reduce step into `d1own/`, which no feature reads). ATR14 = mean of the last
   14 true ranges (= `mcf.features.atr(daily, 14)` at the last bar); ADV20 = mean close x volume of the last 20
   daily bars; `prng`, `rr5`, `pdv` from the same daily bars; **`rvol20`** = 09:30-09:49 volume / mean daily
   volume of the last 20 daily bars (the one stated change).
2. **Price break, LIVE**: today's first regular-session bar open against the prior close, or any of the last 14
   daily bars' open against the close before it, |ln| >= ln 1.5.
3. **Repeat flags** = the entity's membership on that universe's own list of good session `gidx − k`. LIVE flags
   use Live lists only, so the first Live session has no flag and sessions 2-5 see 1-4 lags (`scored_repeat`
   False). 2Y flags use the warm-up lists (built in the same universe) for the first 5 sessions.
4. **Top 50 by one fact** ranks by that fact's percentile in the universe, ties A-Z (no fact is missing).
5. **Percentile** = (average rank − 0.5) / n among the universe's names; ranks, lists and score as KH-04.
6. **2Y block** = `build_kh04.daily_features` + KH-04's filter, chained over all good sessions; only the 373 2Y
   sessions are written. The minute-basis rows of the Live dates are built only for the overlap check.
7. **`type_guess`** uses minute-built daily bars of the symbol's own pack sessions: pinned = mean true range of
   its last 10 pack sessions <= 0.5% of price; distress = last price under $5 or down 50%+ over its last 20 pack
   sessions (fewer if it has fewer); else other. Prices are split-adjusted as of each pack's fetch date.
8. `asked` / `no_bars` are the pack's own metadata (asked symbols minus symbols with any bar).

## 9. Data problems and things analysts must know

- **The dropped set is tiny and front-loaded.** S-LIST differs from TRUE on 24 sessions only (2026-10-06..11-06);
  on the other 33 the two universes are identical row for row, so d(s) = 0 there by construction. Two names
  (KVUE, ROKU) are 42 of the 56 dropped rows.
- **S-REBUILD is mostly not about dead names**: 5 still-listed names present nearly every day (AGQ, EPD, GS,
  UGL: partnership flag on today's list; ET: exchange code TXSE) make up 284 of its 352 dropped rows.
- **The Live universe of 2026-10-06 is the 2026-10-07 copy**; names gone before it are in no pack.
- **Names that died before the 2-year pull and traded only before 2026-10-06 are in no pack of either tier.**
  P-GONE removes only the later-gone names the packs still hold (15 eligible entities).
- **`mv_up`, `mv_dn`, `y_*`, `rank_*` are outcomes**, never features. The feature lists are in
  `build_counts.json` (`feature_cols_live`, `feature_cols_2y`).
- **`in_slist`, `in_srebuild`, `in_pgone`, `entity` come from the 2027-01-02 list** on purpose: that is the
  survivorship being measured, not a leak.
- **Daily basis and minute basis are different universes** (section 6: 90% of catalogue names shared), so a Live
  number here is not KH-04's Live number; the A5 basis check belongs to analyst A.
- **`hist_gap`** (2Y, 4,634 rows): KH-04's known issue, names in the packs only on some days.
- Prices are split-adjusted as of each pack's fetch date (KNOWLEDGE 2026-12-28); within one Live session the
  1min and 1day packs share the fetch time.
- No spread or quote data is used; no R is shown.
- REGISTRY.md and KNOWLEDGE.md were not edited by this stage.
