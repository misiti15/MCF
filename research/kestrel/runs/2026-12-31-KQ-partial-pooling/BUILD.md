Educational only — not financial advice

# KQ-10 partial pooling of edge by mechanism — the Live dataset (builder note)

Run 2026-12-31-16 KQ, area KQ-10. This step is DATA ONLY: counts and coverage. No group-level average R, t or model
fit was computed or looked at; 0 configurations tried. Whole-panel totals only (lots, dates, overall sd). Nothing
outside this run folder was changed; journals and config were read, never written. Nothing was committed by this stage.

## In plain words (what the pre-registration has to live with)
1. **Size.** 49,368 closed Live lots counted once (49,389 raw, 21 exact duplicates), 316 setups in 259 copy groups,
   61 sessions 2026-10-06..2026-12-31, 4,775 setup × session rows. Market-adjusted R is filled on every lot.
2. **The full 5-way grid is not estimable.** Family group × side × mechanism × information source has 78 non-empty
   cells; only 27 have >= 3 copy groups and >= 10 sessions (they hold 30,090 of 49,368 lots) and 13 have >= 5 copy
   groups and >= 15 sessions — 12 of those 13 are Setup Generator cells. Crossed with the 3-level day type: 231
   cells, 60 with >= 3 copy groups and >= 10 sessions, 17 with >= 5 and >= 15.
3. **Tags are tangled with each other.** Information source "market" is 137 Setup Generator setups of 155; every
   "flow"-mechanism setup has information source "flow"; "gap" as a source is hand-built only; "index" has 148 lots.
   Family group and mechanism are close to nested for hand-built setups (MF = flow, L3 = gap, heat_fade = revert).
   The model can separate these levels only as crossed margins (side × mechanism, side × source), not as a full
   interaction. The marginal grids are fine: side × mechanism × day type has 43 of 45 cells with >= 3 copy groups and
   >= 10 sessions; mechanism × day type and source × day type 21 of 21.
4. **Day type has few sessions.** 09:50 drift tag: flat 32, up 16, down 13 sessions. Since ARENA (12-02): up 9,
   flat 6, down 6. Before ARENA: flat 26, up 7, down 7. Day type and rulebook era are confounded (before ARENA is
   65% flat). The 9-level c3score tag has 4-13 sessions a level: too thin, use the 3-level one.
5. **A third of the lots are Graveyard-journal lots** (16,463 of 49,368; kept and flagged, 1,193 setup-sessions are
   all-Graveyard and no row mixes the two). 59% of "level"-source lots and 48% of "fail"-mechanism lots are Graveyard.
6. **Copies.** 69 setups are -FD / -WB / -RQ copies; 42 copy groups have more than one member. Hand-built setups: 156
   ids but only 110 copy groups (MF: 12 ids, 5 groups; RW: 23 ids, 9; L3: 10 ids, 3). Count copy groups, not ids.
7. **Twin lots** (same symbol + entry minute + side as another setup's lot, KM-18): 13,351 of 49,368 lots. Setups and
   groups are not independent inside a session; day-clustered errors are needed at every level.

## Files

| File | Rows | What |
|---|---|---|
| `data/setup_session.csv` | 4,775 | setup × session: n lots, sum / mean raw LR8 R, sum / mean market-adjusted R (`_adjb` = point-in-time beta, `_adj1` = beta 1), accounts, Graveyard lots and share, arena-only sums, flags, the setup's tags and the session's day tags (1.1 MB) |
| `data/setup_tags.csv` | 316 | one row per setup: family, family_group, is_gen, side, mech, mech_fine, info_source, reads_* flags, features found, copy_group / copy_kind, window, counts, and a `*_how` column for every derived tag |
| `data/day_tags.csv` | 61 | session: `day_type9` (c3score tag), `gap_tag`, `day_type3` (09:50 drift), gap %, drift %, 09:30-09:50 range, flags (arena_era, half_day, short_pack, no_pack), lot counts, market-adjusted coverage |
| `data/cells_static.csv` | 78 | counts per family group × side × mechanism × information source |
| `data/cells_daytype.csv` | 231 | the same × day_type3 |
| `data/spy_daily.csv` | 64 | SPY daily bars, unadjusted (prior close for the day tag) |
| `data/build_log.txt` | — | every printed count (source of the numbers here; counts only) |
| `data/hashes.json` | — | sha256 of the csv files and the 10 journals |
| `code/build.py` | — | the builder |
| `code/tags.py` | — | setup tags from definitions only |
| `code/fetch_spy.py` | — | 2 Alpaca data GETs (SPY 1-minute 12-31, SPY daily) |
| `code/build_panel.py`, `madj_copy.py`, `fetch_packs.py` | — | KQ-02 / KQ-07 scripts, copied unchanged (load, LR8, duplicate key, market-adjusted R) |
| scratch `.../scratchpad/kq10/out/lots.parquet` | 49,389 | lot level, duplicates kept and flagged `dup` (NOT in git) |

Scratch root: `/tmp/claude-0/-home-user-MCF/a9b50d4c-eb6d-528f-ab14-766d0e02b544/scratchpad/kq10/` (`db/` journals,
`packs/` 0.84 GB bar packs, `out/`). Total 1.1 GB.

## Source and basis
- **Source: Live** (paper) only: `trades` rows of run 1, kind `paper`, with an exit time, from the 10 account
  journals (copies taken 2026-12-31 after the close). Shadow (run 3) and what-if (run 2) are never read.
- **Window 2026-10-06..2026-12-31, 61 sessions.** To 12-30 the panel is identical in size to KQ-07's (48,918 raw
  lots, 60 sessions); 12-31 adds 471 lots, 74 setups. Last 12-31 exit 15:56 ET (complete session).
- **R after costs:** `mcf.costs.cost_r_lr8`, one LR8 basis over the whole window, via the fable_review_1226 loader
  logic (`build_panel.load`). Whole-panel sd of lot R 0.881; of market-adjusted lot R 0.744; 21 lots with |R| > 5.
- **Identical signals counted once:** setup | symbol | session | entry HH:MM (21 pairs).
- **Session date** = ET date of the entry fill. **Entries before 09:50 ET: 0.** Overnight lots (exit on a later
  calendar day): 24, kept.
- **Graveyard:** Graveyard-journal lots are INCLUDED and flagged (`n_gy_lots`, `gy_share`; `n_lots_arena`,
  `sum_r_arena`, `sum_r_adjb_arena`, `n_adj_arena` give the non-Graveyard part of each row).
- **Accounts (raw lots):** Testing H (primary) 2,487; Testing G (testing) 5,773; Testing A (testing2) 8,196;
  Testing B (explore1) 1,817; Testing C (livelab) 1,682; Testing D 2,178; Testing E 2,299; Testing F 2,402; Setup
  Generator 6,092; Graveyard 16,463.

## Market-adjusted R
Lot R minus side × beta × SPY's move over the lot's holding minutes × entry / |entry − stop| (KQ-09 method,
`build_panel.add_madj`, the corrected 12-27 beta: point-in-time fit on the prior <= 10 sessions' 5-minute returns,
shrunk 50% to the ETF-leverage prior, bounded −4..+4).
- **Coverage: 49,368 of 49,368 lots, 61 of 61 sessions at 100%.** Fitted beta on 49,082 lots; prior beta (1.0 or the
  ETF leverage) on 286. No stop-column mismatch.
- Bars: the 60 Live-session 1-minute packs (GitHub release assets `bars-2026-10/11/12`). SPY for the two short packs
  (12-02 ends 12:02 ET, 12-15 ends 10:43 ET) from 2 Alpaca GETs (`fetch_packs.py`). **12-31 has no pack yet**: SPY
  1-minute bars from 1 Alpaca GET (`fetch_spy.py`); its betas come from prior sessions anyway (never the same day).
- 80 lots exit after the last SPY bar of their session (SPY return cut at the last bar): 10-06 (10), 10-07 (6),
  10-12 (8), 11-13 (56). Flag `n_exit_after_pack`.
- Stock bars on 12-02 after 12:02 and on 12-15 after 10:43 are missing, so those sessions add fewer 5-minute returns
  to the next sessions' beta fits; the lots themselves are fully adjusted (SPY is complete).

## Split-basis check (KNOWLEDGE section 8, 2026-12-28)
Fill vs the 1-minute bar holding the entry: 78 lots, 7 symbols (SOXX 31, MTUM 14, EMBJ 13, ITA 13, EFG 4, SNDK 2,
RWM 1), 2026-10-09..11-18, are off basis by more than 25% (`n_split_basis` per row, `split_basis` per lot). KM's
count was 195 lots / 17 symbols against a later bar pull; the Live packs were partly fetched same-day, so fewer rows
show it. Journal R is NOT affected (fills are the day's prices). The market-adjusted R of these lots uses the
journal's entry and stop and SPY's return, so only the beta fit for those symbols around the split day is touched.
Not checked (no entry-minute bar): 1,270 lots — 12-15 (487), 12-31 (471), 12-02 (309), 10-23 (3).

## Tags (definitions only — never outcomes)
`code/tags.py` reads the setup id, the config definition keys (`type, class, module, formula, context, symbols,
signal_symbol, pin_symbols, gen, window, sides`) and the module source. It never reads the `retired / archived /
tags / former_primary / testing` notes (those carry results), a journal R or a ledger verdict. All 316 ids have a
config block; 9 parents with an emptied block borrow the definition of their own -FD copy (`def_source`).
(Disclosure: while exploring the config I printed six full blocks, which showed per-setup retirement notes for
MF3, CWT14-failbrk-orl-p05-long, NS3 and heat_fade_short. No tag rule was changed because of them.)

- **family** = `mcf.research.shadow_calib.family_of`. **family_group** = family without its version number (KQ-02
  rule: CWT04..14 → CWT, RW1..7 / RW3S / RW6G1 → RW, NS1..5 / NS3V1 → NS, MF, ST, LD, IDX, NM; L3 stays).
  19 groups: GEN 160 setups, CWT 33, RW 23, NM 16, MF 12, ST 12, NS 11, L3 10, ULT 10, LD 7, IDX 5, heat_fade 4,
  SR 3, BEG 2, LIQ 2, exhaustion_short 2, orb20 2, ETFDISP 1, intraday_momentum 1.
- **is_gen** = id starts with `GEN-`: 160 setups (149 copy groups, 15,644 lots); hand-built 156 (110 groups, 33,724).
- **side**: `gen.spec.side` (146), id token long / short (131), module `SIDE` (23), config `sides` (4), else the side
  of the journal lots (12; a definition fact). long 162, short 147, **both 7** (BEG-ORB, SR ×3, intraday_momentum,
  orb20_a and its WB3; 312 lots; `n_long` per row lets a later stage split them).
- **mech** (coarse; the a4_hier_bayes order, first match of flow / fail / gap / vwap / revert / mom, else other):
  hand-built from id tokens (`flow*`; `fail* / sweep / ns3`; `gap* / gng`; `vwap`; dip / oversold / overbought / fade /
  exhaustion / flush / bounce / volspike ... → revert; momentum / orb / coil / flag / slope / turn / inplay → mom);
  Setup Generator from the spec conditions (a signed-volume feature → flow; `orb_fail_*` → fail; `gap` /
  `from_pc_atr` → gap; `vwap*` → vwap; else oscillator conditions against the trade side → revert, with it → mom,
  tie or none → other). The exact regexes are in `mech_coarse()`; `mech_how` says which rule fired.
  Setups: revert 87, fail 46, other 46 (43 GEN), flow 44, gap 35, mom 29, vwap 29.
- **mech_fine** = the mechplateau key (`mech.py mech_key`: side | first two id tokens for hand-built; side | GEN |
  sorted indicator:direction codes for generated). 232 keys, only 14 with >= 2 copy groups: usable as the
  setup-level grouping, not as an inference level.
- **info_source** (7 levels, ONE per setup by fixed priority, most specific non-price input first):
  `index` (trigger computed on an index or a pinned index ETF) > `flow` (signed-volume share from 1-minute bars:
  flow3, flow_shift, buyPressure — NOT MarcoFlow order flow) > `market` (SPY / QQQ from the open, breadth, prior-day
  dispersion) > `volume` (volume ratio / RVOL) > `gap` (overnight gap, prior close / prior-day high-low) > `level`
  (VWAP, opening range, high / low of day) > `price` (own-price indicators only).
  Setups: market 155, flow 72, level 31, gap 20, volume 18, price 10, index 10. No setup reads news / catalysts and
  none reads MarcoFlow, so those levels do not exist. Because one level hides the others, the `reads_flow /
  reads_market / reads_volume / reads_gap / reads_level / reads_price` flags are kept (72 / 204 / 43 / 123 / 160 /
  251 setups) with the feature list in `feats`.
  How features are found: GEN = the spec's condition names + `context`; lab modules = quoted feature names in the
  module code (comments and docstrings stripped); CWT / LIQ modules call a signal library, so their inputs come from
  id tokens per the module's one-line rule (`ID_TOKEN_FEATS`); class-based setups (IDX, BEG, SR, orb20) from the class
  docstring (`CLASS_FEATS`). This is a judgement taxonomy written before any outcome was seen; it was not tuned.
- **copy_group** = id with trailing `-FD`, `-WB<n>`, `-RQ<x>[-hhmm]` removed. 259 groups; `copy_kind` = parent (247) or
  the suffix (FD 35, WB 19, FD-WB 12, FD-RQa 3).

## Day type known at 09:50 ET
`mcf.report.c3score.day_type`, unchanged, default bands: gap = 09:30 open vs prior close (gap-up / gap-down /
flat-open at ±0.30%), drift = 09:30 open → close of the 09:49 bar (up / down / flat at ±0.20%). Inputs: SPY 1-minute
bars of the session (pack; Alpaca for 12-31) and the prior session's unadjusted daily close (`spy_daily.csv`; the pack
09:30 open matches the daily open within 0.01% on all 61 sessions). All 61 sessions have a 09:30 bar and 20 bars
before 09:50. Nothing after 09:50 enters a tag.
- `day_type3` (the drift half; the level this study should use): flat 32, up 16, down 13 sessions.
- `gap_tag`: flat-open 22, gap-down 21, gap-up 18. `day_type9`: 4 to 13 sessions a level.
- Also stored for a continuous version: `gap_pct`, `drift_pct`, `range_0930_0950_pct`, `pos_in_range`.
- The fixed bands are c3score's (set 2026-11-18, before this study). No other cut was tried.

## Counts by tag level (lots counted once; "groups" = copy groups; "GY" = Graveyard-journal lots)

| mech | setups | groups | lots | sessions | setup-sessions | lots since ARENA | GY lots |
|---|---|---|---|---|---|---|---|
| fail | 46 | 42 | 17,103 | 58 | 798 | 2,742 | 8,208 |
| flow | 44 | 29 | 7,116 | 59 | 853 | 2,355 | 1,723 |
| gap | 35 | 25 | 7,717 | 58 | 634 | 2,302 | 1,157 |
| mom | 29 | 27 | 2,885 | 61 | 365 | 468 | 1,229 |
| other | 46 | 42 | 3,404 | 51 | 394 | 1,611 | 447 |
| revert | 87 | 75 | 8,461 | 61 | 1,300 | 2,192 | 3,079 |
| vwap | 29 | 26 | 2,682 | 58 | 431 | 798 | 620 |

| info_source | setups | groups | lots | sessions | setup-sessions | lots since ARENA | GY lots |
|---|---|---|---|---|---|---|---|
| flow | 72 | 51 | 11,473 | 59 | 1,364 | 3,812 | 2,397 |
| gap | 20 | 12 | 6,067 | 55 | 400 | 719 | 1,393 |
| index | 10 | 10 | 148 | 52 | 99 | 31 | 15 |
| level | 31 | 23 | 9,754 | 60 | 796 | 744 | 5,793 |
| market | 155 | 144 | 15,130 | 52 | 1,524 | 6,700 | 3,598 |
| price | 10 | 5 | 1,549 | 60 | 204 | 205 | 598 |
| volume | 18 | 16 | 5,247 | 60 | 388 | 257 | 2,669 |

| side | setups | groups | lots | sessions | setup-sessions | lots since ARENA | GY lots |
|---|---|---|---|---|---|---|---|
| long | 162 | 146 | 25,887 | 61 | 2,125 | 6,406 | 10,072 |
| short | 147 | 107 | 23,169 | 61 | 2,494 | 5,888 | 6,354 |
| both | 7 | 6 | 312 | 59 | 156 | 174 | 37 |

| day_type3 | sessions | setups | lots | setup-sessions | lots since ARENA | GY lots |
|---|---|---|---|---|---|---|
| down | 13 | 275 | 12,940 | 1,202 | 3,648 | 3,686 |
| flat | 32 | 285 | 22,459 | 2,120 | 3,048 | 6,915 |
| up | 16 | 275 | 13,969 | 1,453 | 5,772 | 5,862 |

| era | sessions | setups | lots | setup-sessions | GY lots |
|---|---|---|---|---|---|
| before ARENA (10-06..12-01) | 40 | 249 | 36,900 | 3,016 | 12,035 |
| since ARENA (12-02..12-31) | 21 | 244 | 12,468 | 1,759 | 4,428 |

Family groups (setups / copy groups / lots / sessions): GEN 160 / 149 / 15,644 / 52; CWT 33 / 30 / 14,473 / 57;
RW 23 / 9 / 5,752 / 58; L3 10 / 3 / 2,924 / 54; heat_fade 4 / 2 / 2,063 / 41; MF 12 / 5 / 2,019 / 58; NS 11 / 6 /
1,800 / 57; ULT 10 / 10 / 1,365 / 28; ST 12 / 9 / 991 / 56; NM 16 / 13 / 967 / 49; exhaustion_short 2 / 1 / 516 / 36;
LIQ 2 / 2 / 397 / 27; SR 3 / 3 / 115 / 20; LD 7 / 7 / 91 / 29; intraday_momentum 1 / 1 / 89 / 43; orb20 2 / 1 / 83 /
39; BEG 2 / 2 / 48 / 22; ETFDISP 1 / 1 / 19 / 10; IDX 5 / 5 / 12 / 3.

Setups by active sessions: >= 5: 255; >= 10: 186; >= 15: 146; >= 20: 113; >= 30: 31. Setup-session rows: 1,116 are a
single lot; median 4 lots a row. Side × mechanism, side × source, mechanism × source, is_gen × source / mechanism and
the 9-level day type are in `data/build_log.txt`.

## Which cells are estimable

| Grid | Non-empty cells | >= 3 groups and >= 10 sessions | >= 5 groups and >= 15 sessions |
|---|---|---|---|
| family group × side × mech × info_source | 78 | 27 (30,090 lots) | 13 |
| the same × day_type3 | 231 | 60 (28,728 lots) | 17 |
| side × mech × day_type3 | 45 | 43 | — |
| side × info_source × day_type3 | 48 | 30 | — |
| family group × side × day_type3 | 79 | 37 | — |
| mech × day_type3 | 21 | 21 | — |
| info_source × day_type3 | 21 | 21 | — |

The 13 static cells with >= 5 copy groups and >= 15 sessions: GEN long × {fail, gap, mom, other, revert, vwap} ×
market; GEN long × flow × flow; GEN short × {fail, mom, other, revert} × market; GEN short × flow × flow; MF short ×
flow × flow (12 ids, 5 groups). Full lists: `data/cells_static.csv`, `data/cells_daytype.csv`.

## Known caveats the analysis must carry
- **Rule changes inside the window** (research/ledger.jsonl effective dates): LR8 cost basis 11-12 (reports use one
  LR8 basis throughout, so R is comparable); BRAKE-BURST 11-23; **ARENA 12-02** (1R = 0.125% equity, −2R per-setup
  daily stop everywhere, 400 slots: a regime boundary, 40 / 21 sessions, `arena_era`); HALT-SCALE 12-03; account
  moves 12-15 / 12-17. A group effect must be shown before and since ARENA.
- **11-25** is the dominant session: 2,778 lots, 107 setups (gap-down / 0950 down). It is 1 of the 13 "down" sessions
  and 1 of 4 "gap-down / 0950 down". Every group figure needs the without-best-day and without-top-2-days versions.
- **Half-days** 11-27 (672 lots) and 12-24 (296); **short bar packs** 12-02 (740 lots) and 12-15 (575): the sessions
  were full, only the stored stock bars are short (SPY patched). **12-31** has no pack (SPY from Alpaca).
- **Survivor selection (KQ-30):** setups with long records are the ones that were kept; 135 ids went to the Graveyard (KQ-07 count, to 12-30)
  and their Graveyard lots are in this panel under the same id. Including Graveyard lots reduces, not removes, the
  selection; excluding them makes it worse. State which cut every number uses.
- **Twin lots (KM-18):** 13,351 lots share symbol + minute + side with another setup's lot (`n_twin`); copies (-FD /
  -WB) trade the same names. Cluster by session; collapse copies to copy groups for "how many units".
- **Side "both"** (7 setups, 312 lots) sits outside a long / short hierarchy unless split by lot side.
- **info_source is a single-priority label**; "market" is 88% Setup Generator (137 of 155 setups). Use the `reads_*` flags if the
  pre-registration wants crossed inputs. "flow" means a signed-volume proxy from bars.
- **Day type and era are confounded**, and each day-type level has 13-32 sessions: a group × day-type effect has at
  most 13 clusters on its smallest side. This is a measurement only; day-type switches, per-setup filters and sizing
  tilts are rule-26 guardrails and are not proposed.
- `mean_r` in `setup_session.csv` is a per-row figure for the model's input; nothing in this build aggregated it by
  any tag.

## Rebuild

```
S=/tmp/claude-0/-home-user-MCF/a9b50d4c-eb6d-528f-ab14-766d0e02b544/scratchpad/kq10
RUN=/home/user/MCF-research/research/kestrel/runs/2026-12-31-KQ-partial-pooling
mkdir -p $S/db $S/packs
for f in $S/journals/*.db; do b=$(basename $f); [ $b = mcf-data.db ] && b=journal.db; ln -sf $f $S/db/$b; done
cd /home/user/MCF-research
python $RUN/code/fetch_packs.py $S/packs <owner/repo> <the 61 session dates>   # 60 packs + SPY for 12-02, 12-15 (12-31 fails: no pack yet)
python $RUN/code/fetch_spy.py $S/packs $RUN/data/spy_daily.csv 2026-12-31     # 2 Alpaca GETs, keys from env
cd /home/user/MCF-code                                                         # config/ and module paths resolve here
python $RUN/code/build.py $S/db $S/packs $S/out $RUN/data                      # about 2 minutes
```

Lot-level loader for later stages: `pd.read_parquet(S + "/out/lots.parquet")` (use `~dup`; join `setup_tags.csv` on
`strategy = setup`, `day_tags.csv` on `date`).
