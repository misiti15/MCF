Educational only — not financial advice

# KH-02 BUILD — events, matched controls and move catalogue (stage 1 of PREREG.md)

Built 2026-12-28 02:52-03:25 ET by the data builder. **Nothing was scored: configurations scored so far = 0.**
Only counts were printed; no forward-return statistic was computed or read. Not committed (per the task).
Sources: Alpaca news API (fiscal.ai items, GET only); **2-year history bars** (`bars2y-*`, sessions to 2026-10-05,
the DEV block) and **Live session bars** (`bars-*`, from 2026-10-06, the HOLDOUT block). Bar study, not Live trades.

**In plain words.**
1. Every table PREREG asks for exists: headline events, their matched no-news controls, the day's top-50 mover list,
   each as one full file plus a dev-only and a holdout-only copy.
2. DEV has 93 scored sessions and 1,842 matched events at the primary size (|X| >= 0.10 ATR, non-earnings). HOLDOUT
   has 53 sessions and 1,032. Both are above the INFRA floors (60 / 30 sessions, 300 DEV events).
3. 6.4% (DEV) and 7.3% (HOLDOUT) of primary-size events found no control (INFRA limit 30%).
4. All checks passed: changing every bar after the decision changed no feature and no control match; 4 rows
   recomputed from re-downloaded packs with separate code agree to 7e-16.
5. Two facts the analysts must know: **73% of all events sit in the 14:00 batch** (15% in the 11:00 batch), and a
   re-pull returns 971 items the stored December log does not have (almost all evening / weekend stamps).

**Analysts: open only the `*_dev.parquet` files before the freeze.** The un-suffixed files and `*_holdout.parquet`
hold HOLDOUT outcomes.

## 1. Files (scratch `/home/user/kh02-scratch`, not in git)

| file | rows | sha256 (first 12) | what |
|---|---|---|---|
| `events.parquet` | 17,978 (dev 10,868 / purge 380 / holdout 6,730) | `f9d86b061492` | one row per event x delay (0 and 5 minutes), 123 columns |
| `events_dev.parquet` / `events_holdout.parquet` | 10,868 / 6,730 | `6aa590d251d7` / `e4ba01153673` | split copies |
| `controls.parquet` | 151,021 (dev 91,695 / purge 3,122 / holdout 56,204) | `7b04eec53af7` | one row per (event, control, variant, delay) |
| `controls_dev.parquet` / `controls_holdout.parquet` | 91,695 / 56,204 | `ba60a56bc250` / `ae696096bde6` | split copies |
| `catalogue.parquet` | 367,566 (dev 229,616 / purge 7,160 / holdout 130,790) | `8a6ffffe887d` | best 90-minute move per symbol-side per session, ranked; `top25` = the catalogue |
| `catalogue_dev.parquet` / `catalogue_holdout.parquet` | 229,616 / 130,790 | `1eccdea97bac` / `309da66b6398` | split copies |
| `pool.parquet` (+ `_dev`, `_holdout`) | 1,918,229 (1,163,201 / 713,863; purge 41,165) | `baeb959ca684` / `0dc29190044a` / `3a45e7b51664` | EXTRA: every U or catalogue-universe name at every event window (delay 0), same columns; for D13, placebo pairs, capture base rate |
| `news_all.parquet`, `news/<ET date>.parquet` | 133,634 items, 239 dates | `c3d07a833211` | id, created_at, updated_at, symbol, n_symbols, headline, url, source, pull_set |
| `sessions.csv` | 167 sessions | `09085c4311eb` | split, FULL test, NEWS-OK inputs, exclusion reason |
| `bars/<day>.npz`, `daily/<day>.parquet`, `symsum/<day>.parquet`, `meta/` | 157 sessions | | reduced 1-minute grids (891 MB), prior-day features, session facts, check results |

Run folder (`research/kestrel/runs/2026-12-28-KH-midsession-news`):
- `code/build_news.py` sha256 `64fc951ec8a161113836c72f6d639bb19360f61840a51dfa511e316cfb0809bf`
- `code/build_events.py` sha256 `d7a66c22ba854a96b89496012cf5ab07703613538da5edcda0aadae388822135`
- `code/check_build.py` sha256 `795a1f8b4f8c8c5acfa773112215c23a530bd95f55f6a6e2704feed504ac3082`
- `build/` copies of `sessions.csv`, `check_build.json`, `drops.json`, `news_repull_check.json`.

Re-run (news about 22 minutes outside market hours, bars 3 minutes, assemble 5 minutes, checks 35 seconds):
```
C=<run folder>/code; S=/home/user/kh02-scratch
python3 $C/build_news.py pull --out $S                  # the 1,021 names
python3 $C/build_events.py list --out $S
for i in 0 1 2; do python3 $C/build_events.py reduce --out $S --shard $i/3 & done; wait
python3 $C/build_events.py extras --out $S
python3 $C/build_news.py pull --out $S --extra $S/meta/extra_symbols.txt
python3 $C/build_news.py split --out $S; python3 $C/build_news.py check --out $S
python3 $C/build_events.py assemble --out $S; python3 $C/check_build.py --out $S
```

## 2. News pull

- 2,721 GET requests (2,317 for the 1,021 universe names, 404 for 779 extra names), 02:52-03:14 ET, at most
  130 a minute, 0 rate-limit answers. Keys from env only. `include_content=false`, `limit=50`, paginated, by
  symbol chunk (200) x calendar month, all hours, 2026-04-29..2026-12-24. Resume-safe (one marker per unit).
- 133,634 items (114,451 universe + 19,183 extra), all source fiscal.ai, all single-symbol, `updated_at` equal to
  `created_at` on 100%. 99.2% are stamped in minutes :00-:05 or :30-:35.
- **Re-pull against the stored log (2026-12-01..12-24, 3,987 items):** all 3,987 found, same stamp and same
  headline on 100% (0% differ; INFRA limit 2%). The re-pull also returns **971 items on the same symbols and
  window that the log does not have**: 872 stamped 17:00-22:59 ET, 85 in the 09:00 hour, 14 at other hours; they
  include every weekend date. Whether the logger simply did not cover those hours or the items appeared late is
  not settled here (skeptic item 2).

## 3. Sessions

| block | sessions | scored | not scored |
|---|---|---|---|
| warm-up 2026-04-29..05-12 | 10 | 0 | news only, no bars pulled |
| DEVELOPMENT 2026-05-13..09-30 | 97 | **93** | 4 not NEWS-OK: 05-13, 07-20 (no item 09:00-10:05); 05-22, 07-02 (no item 10:00-14:35) |
| purge 2026-10-01..10-05 | 3 | 0 | rows exist with split `purge` in the full files only |
| HOLDOUT 2026-10-06..12-24 | 57 | **53** | half-days 11-27, 12-24; short packs 12-02, 12-15 |

- FULL test (SPY >= 385 bars, >= 2,000 symbols with a bar after 15:00): the only failures are the four fixed
  exclusions. No pack missing; 188.7 million 1-minute bars read; duplicated bars 0; bars outside 09:30-15:59: 0.
- Daily data: each session's own `1day` pack, footer check passed on all 157 (earliest `ts` 2026-02-23, so the
  locked block is never near); rows dated before the session only (56 prior bars per symbol, median).
- The NEWS-OK list was written to `sessions.csv` before any outcome column was computed.

## 4. Counts (delay 0 unless said)

| | DEV | HOLDOUT |
|---|---|---|
| scored sessions | 93 | 53 |
| first-headline events (any size) | 5,432 on 939 symbols | 3,364 on 900 symbols |
| ... on earnings symbol-sessions | 21 | 23 |
| non-earnings, \|X\| >= 0.10 ATR | 1,968 | 1,113 |
| ... with at least one control (the P0 set) | **1,842** | **1,032** |
| ... \|X\| >= 0.20 with a control | 498 | 245 |
| unmatched share at P0 size | 6.4% | 7.3% |
| control rows, primary variant `P` | 18,274 | 11,221 |
| control rows, `D14` (volume-matched) / `S4` (no item up to the decision) | 8,714 / 18,616 | 5,317 / 11,441 |
| events with the 5-minute delay | 5,436 | 3,366 |

- Controls per P0-size event (all splits): none 210, one 289, two 320, three 348, four 333, five 1,661.
- Candidates before price filters 9,080; not in the session's universe 86; no bar within 5 minutes 7;
  fewer than 30 bars or beyond 3x the prior close 1; kept 8,986 (dev 5,432 + purge 190 + holdout 3,364).
- By month (all splits): May 575, June 1,146, July 1,329, August 1,185, September 1,197, October 1,460,
  November 1,216, December 878.
- By class, any size (DEV / HOLDOUT): ANALYST 1,303 / 1,133; DEAL 915 / 487; EARN 331 / 253; FDA 123 / 73;
  LEGAL 151 / 37; MNA 217 / 111; OFFER 92 / 40; OTHER 2,300 / 1,230.
- By class in the P0 set (DEV / HOLDOUT): ANALYST 456 / 373; DEAL 316 / 156; EARN 94 / 64; FDA 55 / 20;
  LEGAL 45 / 9; MNA 78 / 35; OFFER 30 / 12; OTHER 768 / 363. HARD = 618 / 296.
- Side (DEV): 2,756 down, 2,676 up. Down-move events on ETB names, all splits: 4,511 of 4,538.
- **By stamp half-hour (all splits): 10:00 180; 10:30 161; 11:00 1,386; 11:30 235; 12:00 169; 12:30 102;
  13:00 195; 14:00 6,554; 14:30 4.** Earliest stamp 10:00:40, latest 14:31:32; no 60-minute window reaches 15:54.
- Catalogue: 149 sessions, 25 long + 25 short each, median 1,232 names in the catalogue universe per session.

## 5. Columns

- **Keys:** `split, session, symbol, event_id` (= session_symbol), `delay` (0 / 5), `m_s` (stamp minute from 09:30),
  `m_d0` (decision minute), `m_d` (= m_d0 + delay), `m_ent` (minute of the entry bar).
- **Event:** `created_at` (UTC), `created_et`, `headline, url, news_id, news_ids, n_items, hclass, hclass_rank`
  (1 EARN .. 8 OTHER), `is_earn, n_items_day, n_clean_day, n_ctrl_P, n_ctrl_D14, n_ctrl_S4`.
- **Known at the decision:** `p_dec, p_0, p_s, p0_is_open, spy_0, spy_s, spy_dec, beta, atr14, prev_close, atr_pct,
  dv_med20, adv20, n_daily, px_atr` (= p_dec / atr14), `X, D, R` (D + R = X), `side, absX, X_raw_bp, X10,
  fresh_share` (share of X made in the last 10 minutes), `n_bars_before, ln_from_prev_close, turnover,
  spread_proxy_bp, busy5_start` (start minute of the busiest full 5-minute volume bar so far), `maxret1_min`
  (minute of the largest 1-minute move so far), `dv_terc, atr_terc, turn_terc, in_u_static, in_u, in_cat, etb`,
  costs `cost_lr8_bp / _R / _atr`, `cost_strict_bp / _R / _atr`, `one_r` (0.25 x atr14), `stop_px`,
  news flags `n_tag_day, n_tag_to_md, feed_cov, news_pulled, elig_ctrl, elig_ctrl_s4`.
- **Outcomes** for h in 5, 15, 30, 60, close: `raw_h, adj_h` (signed log returns), `raw_atr_h, adj_atr_h`, `p_h`;
  `fwd90_up_atr, fwd90_dn_atr, fwd90_up_min, fwd90_dn_min, fwd90_bars`; trade form T1 per horizon
  `t1_stopped_h, t1_gross_R_h, t1_R_h`, plus `t1_stop_min, t1_fill`.
- **Controls** add `variant` (`P`, `D14`, `S4`), `ctrl_rank` (1-5), `event_symbol, event_absX, event_hclass`.
  **The primary control set is `variant == "P"` and `delay == 0`.**
- **Catalogue:** `session, symbol, side, move_atr, m_dec, m_ext, ext_px, dec_px, atr14, adv20, in_u_static, rank,
  top25, thr25` (the 25th-ranked move of that session and side), `n_universe`.

Costs used (stated with every after-cost number): **LR8** = entry 1 bp + market exit max($0.01, 1 bp) + SEC
($20.60 per $1M sold) + TAF ($0.000195 a share sold) + CAT ($0.00005 a share a side), from `mcf/costs.py` and
`config/default.yaml`; **LR8-strict** = 2 x ($0.01 + 1 bp) + 1.4 bp. Both per share at the decision price, in
bp, in R (1R = 0.25 x ATR14) and in ATR units, per row. T1 engine label: "KH-02 bar-return event study with costs".

## 6. Checks (`build/check_build.json`)

| check | result |
|---|---|
| No look-ahead, perturbation | PASS. 8 sessions (3 DEV, 5 HOLDOUT), all 132 event windows, 169,662 rows x 50 feature columns: 0 changed, 0 control matches changed, while at least 99.9% of 60-minute outcomes changed. |
| Independent recomputation | PASS. 3 events (2 DEV delay 0, 1 HOLDOUT delay 5) and 1 control, 34 fields each, from re-downloaded packs with separate pandas / loop code and the system's `mcf.features.atr`: largest difference 7e-16. |
| LR8 cost formula against `mcf.costs.lot_costs` | PASS, difference 7e-18 a share. |
| Duplicates | 0 duplicate events, 0 duplicate control rows, 0 controls equal to their event's symbol. |
| Control cleanliness | 0 with an item that day (`P`, `D14`), 0 with an item before the decision (`S4`), 0 earnings, 0 not feed-covered, 0 outside U, 0 breaking sign / size ratio / tercile / window rules. |
| Excluded sessions, splits | 0 rows in half-day, short-pack, not-NEWS-OK or warm-up sessions; 0 split-date errors; dev copies end 2026-09-30, holdout copies start 2026-10-06. |
| Entries before 09:50 | 0 (earliest decision 10:02). UTC to ET across the November clock change: 0 errors. |
| Split-adjustment sanity | 731,990 symbol-sessions: the last 1-minute close differs from the next session's prior daily close by more than 5% in 141 and by more than 20% in 33 (0.005%). 4 event rows sit more than 50% from the prior close. Internal consistency only: bars are adjusted as of the pull date. |
| Catalogue against `moves.csv` | PASS the 60% bar: 67.1% of rebuilt top-25 names are in the stored `all` set (20 shared sessions; lowest session 52%, median 66%). 99.4% of stored moves decided from 09:50 are in the rebuilt list; 62% of stored rows were decided before 09:50, which is the whole gap. |

## 7. Deviations from PREREG and build choices (every one)

1. **Stored `all` set covers 22 sessions, not 38.** `moves.csv` has 38 dates but the `all` set on 22 only (20 are
   scored here). Against any stored set on 34 sessions the share is 70.2% (lowest session 48%).
2. **Extra news pull.** 779 catalogue-universe names outside the 1,021 were also pulled, only so the capture base
   rate can tell "no news" for them. They are never events or controls.
3. **Company names** for the name match come from the `name` column of `classes.csv`, not the mcf-data universe file.
4. **NEWS-OK "universe item"** = item on one of the 1,021 names passing the company-name match (the per-session
   price floors are not applied to it); half-hour batches are counted on the 09:30 grid.
5. **Terciles** of dollar volume and ATR% are cut over the session's names passing the daily floors (not the
   per-minute conditions). The turnover tercile (D14) is cut per window.
6. **P_0 fallback.** When the symbol has no bar by m_s − 36, P_0 is its first bar's open (and SPY's 09:30 open is
   used), also when m_s − 36 is after 09:30. 180 events; flag `p0_is_open`.
7. **SPY at the decision** is SPY's open at the symbol's own entry minute `m_ent`. 418 events and 6.5% of control
   rows enter 1-4 minutes after m_d, so a control's X can be known up to 4 minutes after the event's decision
   minute (a consequence of the PREREG "own P_dec rule").
8. **D16 (5-minute delay)** is a full second build with m_d + 5: X is measured to the delayed price and controls
   are re-matched (`delay == 5` rows). The stamp minute and P_0 / P_s are unchanged.
9. **Unmatched and earnings events are kept** in the events file with `n_ctrl_P == 0` / `is_earn == True`;
   analysts drop them. Events with |X| < 0.10 are also matched by the same rule (for D13).
10. **Control variants** `D14` and `S4` (skeptic item 4) share the controls file; filter `variant`.
11. **T1 costs:** LR8-strict round trip on every trade plus max($0.02, 4 bp of the fill) on stopped trades;
    gross R is stored beside net R, for every horizon. A stop on the entry bar itself is possible (stop first).
12. **Headline classes are literal substring matches**, as written in PREREG. Example seen: "CNH Industrial ..."
    is class FDA because "Industrial" contains "trial". Not edited (skeptic item 7).
13. **Catalogue universe:** 20-day mean of close x volume >= $95M plus the price / ATR / 21-bar floors; the live
    `universe_ok` test is not run. Decision price = close of the last bar before the decision minute.
14. **Beta** needs at least 30 daily return pairs on the same dates as SPY, else 1.0.
15. **Feed-covered** = an item stamped from 30 calendar days before the session up to the previous 16:00 ET.
16. **Earnings calendar ends 2026-12-22**, so session 12-23 carries no earnings flag.
17. **Reduced bars are kept** on scratch as dense float64 grids (891 MB) for the kept names; the raw packs were
    deleted. The files were first written with an object-type symbol array and re-saved in place as text (same data).
18. **Horizon cap:** any exit is capped at the 15:54 bar; no event needed it.
19. **`pool.parquet`** is not in PREREG; it is the same per-window table the controls are drawn from.

## 8. Problems

- The 14:00 batch holds 73% of events and the 11:00 batch 15%; per-batch results are a must (skeptic item 8).
- The 971 re-pull-only December items (section 2) are open for the stamp-honesty pass.
- Universe list and ETB flag are as of December 2026 (PREREG caveat, unchanged).
- Events on earnings symbol-sessions are few (21 DEV, 23 HOLDOUT): D15 will be thin.
- Scratch is at 2.2 GB of the 4 GB limit.
