Educational only — not financial advice

# KH-09 BUILD — the 09:50 option straddle on names the who-moves list flags: universe, list, implied moves, controls, trade legs

Built 2026-12-31 about 14:55-17:10 ET by the data builder (PREREG.md section 8 "Builder").
**Nothing was scored: configurations scored so far = 0.** Only counts, coverage shares, shares of missing data and
numerical differences were printed. No mean of a move, no realised / implied ratio, no recall and no option
return was computed into a printed number or read. Sources: **2-year history bars** (`bars2y-2025-03` ..
`bars2y-2026-10`, sessions to 2026-10-05), **Live session bars** (`bars-2026-10` .. `bars-2026-12`, from
2026-10-06) and **Alpaca option bars** (OPRA 1-minute trade bars). This is a bar study: not Live trades, not a
2-year backtest, not Shadow, not Session replay. Prior carried in every report: **options as an MCF overlay:
0 of 206 cells** (`research/options_1206/REPORT.md`). MCF trades stock: the trade legs here are a measurement.

**Alpaca requests by this builder: 4,312, all GET** (contracts 2,144, option bars 2,164, option trades 4; 0
rate-limit answers, 0 server errors, 0 retries). Before 16:05 ET: 145 requests on 3 smoke sessions, at most 45
in a minute. After 16:05 ET: at most 105 in a minute. Hard cap 12,000 not approached. Dispatcher: 18 more.
**MarcoFlow requests: 0.** The locked block 2024-11-01..2025-02-28 was not read (asserted in code: earliest stock
bar stamp 2025-03-03 14:30 UTC, no `bars2y-2024-*` tag listed, earliest date in any option request 2025-04-07).

## In plain words (problems first)

1. **INFRA floor failed for lane WHO only: infra_fail = true (WHO), false (SIZE, TRADE, general).** The HOLDOUT
   has only **81 sessions with at least 5 catalogue movers inside the optionable universe** (floor 100; DEV-score
   131, floor 120: pass). By PREREG section 7 the WHO lane gets no verdict ("not measurable"). No threshold was
   changed. The other WHO floors pass (median optionable universe 114 DEV-score / 106 HOLDOUT, floor 100).
2. **The optionable universe is small: a median 114 names a session on DEV-score** (106 HOLDOUT; lowest 74 / 42)
   out of about 1,150 eligible names. It is under 200, so by the rule fixed in PREREG the 50-name list is "too
   large" and **B2 (the proportional list) would carry the WHO verdict** — moot while the INFRA floor fails.
3. **Coverage of the flagged list is thin.** Of 50 flagged names a session, a median 24 (DEV-score) / 23 (HOLDOUT)
   are weekly-capable and **9 / 7 have a valid 09:50 straddle and a matched control**. Flagged name-sessions with
   a straddle and a control: **1,755 DEV-score, 1,048 HOLDOUT** (floors 800 / 600: pass). Sessions with at least
   3 such names: 173 of 175 and 137 of 141 (floors 120 / 100: pass). Where the other names go, DEV-score /
   HOLDOUT, of 8,750 / 7,050 flagged name-sessions: not weekly-capable 4,523 / 3,977; no bar on a leg between
   09:40 and 09:49 1,536 / 1,421; last print before 09:45 468 / 327; under 2 trades on a leg 222 / 157; not at
   the money 71 / 50; parity rule 38 / 23; history gap 42 / 18; no contract near the price 79 / 7; price under
   $0.05 6 / 3; no stock bar at 09:49 4 / 8.
4. **Split-adjusted bars against raw strikes: 4,589 candidate name-sessions (2.2%, 81 names) have no listed
   strike near the pack price** and so no implied move (never filled in). Mostly leveraged / inverse funds with
   reverse splits and names before a split (most rows: MSTU, TZA, UVIX, SOXS, MSTX, CVNA, CRWD, SPXU, SOXX, NOW,
   MSTY, NFLX, SQQQ, LABD, SPXS, ETHA, BKNG, UVXY, LCID, DD). They fall almost wholly in 2025 and early 2026
   (285-444 a month to 2025-12, 11-92 a month from 2026-06). Among valid straddles the price-basis flag (parity
   miss over 20% of the price) is 0 of 47,712: the parity rule removes them. 1,119 chosen strikes sit more than
   20% from the pack price; none is valid.
5. **Trade lane is measurable but thin on the HOLDOUT: 287 C1 trades in 115 sessions** (floors 250 and 30; DEV-score
   442 in 155). Median 2 a session. Entries lost for a missing 09:51-09:59 print: 11.9% / 9.7% (limit 25%).
   Exits priced by put-call parity: 10.6% / 7.3% (limit 20%); by intrinsic value 3 / 0. Trades without a matched
   control: 8.4% / 12.5% (limit 30%).
6. **Costs rest on one snapshot.** Spreads come from the 2026-12-04 table for every session back to 2025-09:
   an assumption, and the tradable lists A-D are a look-ahead choice of names (PREREG says so). Option bars are
   trade prints, not quotes: no historical quotes exist.
7. **The stale control is missing for 35% of valid straddles** (`sig_prev`; 22,789 from yesterday's main straddle,
   8,213 from yesterday's next-expiry straddle, 16,710 missing). `im_rel` is missing for 17% (under 5 valid
   sessions in the prior 20).
8. **DEV-fit ranks are in-sample.** The DEV list uses weights fitted on the 100 DEV-fit sessions (identical to
   KH-04's stored DEV-fit weights: largest difference 0.0). On the first seam pass the 3 DEV-fit test sessions
   changed (score and rank, 2,030-2,278 cells each) because the refit saw that session's truncated target. With
   the committed weights held they are identical. DEV-fit sessions are never scored.
9. Same-day expiry is 24% of valid straddles, but few flagged ones: 353 DEV-score and 247 HOLDOUT flagged
   name-sessions. Sessions with at least 2 flagged same-day names: 36 / 34 (A2 floors 25 / 20: pass).
10. Some option contracts print before the open (first bar 07:30 ET on NVDA 2026-11-18). No window here starts
    before 09:40 ET, so nothing is affected; the stamp check below confirms start-of-minute UTC stamps.
11. **Files that hold HOLDOUT outcomes and must not be opened by analysts:** un-suffixed files, `*_holdout`
    files, and the scratch intermediates `base09.parquet`, `r09/`, `catraw/`, `daily/`, `opt/exits/`,
    `opt/bars/` (bars to 10:29).

**Analysts open only the `*_dev.parquet` files before the freeze.**

## 1. Files (scratch `/home/user/kh09-scratch`, not in git; 2.1 GB including a 0.4 GB venv)

| file | rows full / dev / holdout | sha256 (first 12) full / dev / holdout | what |
|---|---|---|---|
| `opt09*.parquet` | 213,350 / 137,928 / 72,759 | `ce96f9c300c4` / `24fa60b95212` / `b7367255e96e` | one row per candidate name-session (weekly-capable name in E950(s), plus SPY / QQQ anchor rows): the 09:50 straddle, flags, implied moves. 105 columns, no outcome |
| `universe09*.parquet` | 467,336 / 296,363 / 164,756 | `6b848c86e359` / `832e58e74815` / `aff2eff5b90c` | one row per eligible name-session E950(s): KH-04 facts known at 09:50, score / rank / flag, option facts. 193 columns, no outcome |
| `outcomes09*.parquet` | 467,564 / 296,523 / 164,822 | `dcd011029a83` / `57a33a735dfa` / `35395c4a2381` | SEPARATE: catalogue target and realised moves (E950 rows + anchor rows outside E950) |
| `controls09*.parquet` | 32,324 / 23,228 / 8,628 | `880afd9da8e1` / `958adeac3d9e` / `f945d36302e4` | matched pairs: `matcher` = main / alt / trade / salvage |
| `trades09*.parquet` | 144,930 / 76,934 / 67,996 | `54f03b3b7f90` / `59edeafc8bf0` / `10717c851b52` | straddle legs, costs, returns for every candidate with a spread-table row, DEV-score and HOLDOUT sessions |
| `opt09_next.parquet` | 44,625 | | next-expiry straddles on same-day-expiry sessions (input of `sig_prev` only) |
| `base09.parquet` | 472,227 | | KH-04 universe + ranker (holds targets: builder / holdout script only) |

Rows outside dev and holdout (purge 2026-05-22..05-29) are in the un-suffixed files only. `*_dev` = all 280 DEV
sessions (`dev_part` = fit / inner_purge / score).

In git (this run folder):
- `code/build_kh09.py` sha256 `9417d796713a` (stock side: reduce, universe, ranker), `code/opt_kh09.py`
  `16d75b99ca63` (the GET-only option pull), `code/asm_kh09.py` `3b67d8e27f71` (straddles, facts, controls,
  trades, files), `code/check_build09.py` `60fd77a2292a` (counts and checks).
- `build/build_counts.json` (funnel by block and tier, drop reasons, every INFRA count, requests),
  `build/check_build.json` (seam, structure, independent recompute, bar stamps), `build/coverage_by_session.csv`
  (426 sessions: the funnel counts a session; the per-session mover count is blank on HOLDOUT rows),
  `build/files_columns.json` (rows, sha256 and the column list of every file; ranker weights),
  `build/sessions.csv` (KH-04 session table, 457 rows).
- Reused unchanged by import: `build_kh04.py` (reduce of the 09:50 facts, session table, daily features,
  E950(s), percentile ranks, catalogue), `build_kh03.py` (asset listing, download, footer check, minute grid),
  KH-04 `frozen/ranker_coefs.json` (`holdout.main.B`), `research/options_1206/code/idlib.py` (`half_spread`,
  `FEE`). No new stock simulator.

Re-run (reduce 6 minutes in 4 shards; pull about 60 minutes; assemble 1.5 minutes; checks 8 minutes):
```
C=research/kestrel/runs/2026-12-31-KH-implied-vs-realised/code; S=/home/user/kh09-scratch
python3 -m venv $S/venv && $S/venv/bin/pip install numpy pandas pyarrow pyyaml scikit-learn scipy requests; PY=$S/venv/bin/python
$PY $C/build_kh09.py list --out $S
for i in 0 1 2 3; do $PY $C/build_kh09.py reduce --out $S --shard $i/4 & done; wait
$PY $C/build_kh09.py universe --out $S
$PY $C/opt_kh09.py all --out $S            # ONLY outside 09:25-16:05 ET (refuses otherwise); GET only
$PY $C/asm_kh09.py --out $S
$PY $C/check_build09.py --out $S --only counts,structure,indep,stamps,seam
```
Load: `pd.read_parquet("/home/user/kh09-scratch/opt09_dev.parquet")`; join `outcomes09_dev` on
(`session`, `symbol`). Matcher for placebo re-matching: `asm_kh09.match_pairs`, terciles `asm_kh09.t3`.

## 2. Sessions (counts only)

| block | dates | good sessions | with option bars |
|---|---|---|---|
| DEV-fit | 2025-04-07..2025-08-29 | 100 | 100 |
| inner purge | 2025-09-02..2025-09-08 | 5 | 5 (history only) |
| **DEV-score** | 2025-09-09..2026-05-21 | 175 | 175 |
| purge | 2026-05-22..2026-05-29 | 5 | 5 (history only) |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | 141 (88 + 53) |

KH-04's eligible rows are reproduced to the row: **296,363 DEV / 164,756 HOLDOUT** (472,227 with warm-up 2 and
purge). Sessions from 2026-12-24 were not opened.

## 3. Coverage funnel of the flagged list (counts; median a session in brackets)

| step | DEV-score (175) | HOLDOUT (141) | HOLDOUT 2-year history bars (88) | HOLDOUT Live session bars (53) |
|---|---|---|---|---|
| L50 | 8,750 (50) | 7,050 (50) | 4,400 | 2,650 |
| weekly-capable candidate | 4,227 (24) | 3,073 (23) | 1,933 (22) | 1,140 (23) |
| a call and a put listed near the price | 4,148 (24) | 3,066 (23) | 1,926 | 1,140 |
| **valid 09:50 straddle** | **1,761 (9)** | **1,059 (7)** | 666 (7) | 393 (7) |
| valid and at least 1 matched control | 1,755 (9) | 1,048 (7) | 662 | 386 |
| valid, same-day expiry | 353 | 247 | 141 | 106 |
| spread-table row, lists A-D | 3,670 (21) | 2,908 (21) | 1,799 | 1,109 |
| lists A-C (the tradable set) | 505 (3) | 319 (2) | 208 | 111 |
| A-C entry print 09:51-09:59, both legs | 445 (2) | 288 (2) | 184 | 104 |
| **A-C exit 15:45-15:59 = C1 trades** | **442 (2)** | **287 (2)** | 184 | 103 |
| A-C exit 11:20-11:29 (C3) | 439 | 286 | 182 | 104 |
| C1 trade with a valid 09:50 straddle | 410 | 262 | 168 | 94 |
| C1 trade with a matched control (C5) | 405 | 251 | 164 | 87 |
| A-D trades (C2) | 1,784 | 1,156 | 714 | 442 |

Whole eligible universe, a session (median): E950 1,141 / 1,163; weekly-capable 509 / 513; **valid straddle
OPTV(s) 114 / 106** (lowest 74 / 42); unflagged in OPTV (the control pool) 98 / 93; same-day expiry in OPTV 4 /
15. DEV-fit: OPTV median 108, flagged valid 12 a session (1,238 name-sessions).
Drop reasons over all eligible rows are in `build/build_counts.json` (`reasons_E950`); the largest after "not
weekly-capable" is "no bar on a leg 09:40-09:49" (49,858 DEV-score / 45,591 HOLDOUT).

Valid straddles by sessions to expiry (all blocks, 47,712): same-day 11,578 (24%), 1-2 sessions 19,168, 3 or
more 16,966. VWAP-leg version valid on 45,034. SPY and QQQ anchors: valid on 426 / 424 of 426 sessions.
Salvage rows (DA16: no valid 09:50 straddle, a straddle between 09:50 and 10:29): 15,523 DEV-score, 11,240
HOLDOUT; flagged among them 1,303 DEV (all parts), 545 HOLDOUT.

## 4. Counts against the INFRA floors (PREREG section 7)

| floor | value DEV-score / HOLDOUT | limit | result |
|---|---|---|---|
| sessions with option bars | 175 / 141 | >= 150 / 120 | pass |
| KH-04 row counts | 296,363 / 164,756 | equal | pass |
| earliest stock stamp; earliest option request date | 2025-03-03; 2025-04-07 | >= 2025-03-01; >= 2025-04-07 | pass |
| a 09:50 fact or implied move changes when later bars are removed | 0 of 3,121,031 cells, 12 sessions | 0 | pass (item 8 above) |
| price-basis mismatch among valid straddles | 0 of 47,712 | <= 2% | pass |
| SIZE: median flagged names with a straddle and a control | 9 / 7 | >= 5 | pass |
| SIZE: sessions with >= 3 such names | 173 / 137 | >= 120 / 100 | pass |
| SIZE: flagged name-sessions | 1,755 / 1,048 | >= 800 / 600 | pass |
| SIZE: flagged valid names without a control | 0.3% / 1.0% | <= 20% | pass |
| SIZE A2: sessions with >= 2 flagged same-day names | 36 / 34 | >= 25 / 20 | pass |
| WHO: median OPTV(s) | 114 / 106 | >= 100 | pass (under 200: B2 rule) |
| **WHO: sessions with >= 5 movers in OPTV(s)** | **131 / 81** | >= 120 / 100 | **FAIL on the HOLDOUT** |
| WHO: DEV-fit sessions with option bars | 100 | >= 60 | pass |
| TRADE: sessions with >= 1 trade | 155 / 115 | >= 30 | pass |
| TRADE: C1 trades | 442 / 287 | >= 300 / 250 | pass (HOLDOUT margin 37) |
| TRADE: entries dropped for a missing print | 11.9% / 9.7% | <= 25% | pass |
| TRADE: exits by parity | 10.6% / 7.3% | <= 20% | pass |
| TRADE C5: trades without a control | 8.4% / 12.5% | <= 30% | pass |

**infra_fail: WHO = true ("not measurable": no verdict for the lane); SIZE = false; TRADE = false.**

## 5. How each thing was built (PREREG section 4; exact rules in `code/asm_kh09.py`)

- **List.** KH-04 ranker "B": nine percentile facts, logistic, C = 1.0. DEV: fitted on the 100 DEV-fit sessions
  (94,088 rows). HOLDOUT: the frozen `holdout.main.B` weights. `rank` (ties A-Z); `flag` = rank <= 50, `buffer`
  = 51-100, `unflag` = rank > 100.
- **Candidates.** Ten probe expiries; a name is a candidate on session s if it had >= 1 listed standard call on
  the latest probe expiry <= s + 4 days (476-571 names a probe of 1,138-1,595 asked).
- **Contracts.** 4,876,958 standard contract rows kept (root = underlying, size and multiplier 100; 13,169
  non-standard rows dropped). `open_interest`, `close_price` and their dates are never parsed.
- **Straddle.** S0 = close of the stock bar STARTING 09:49. Expiry = nearest listed in [s, s + 8 calendar
  days]; D = good sessions after s up to the expiry; strike nearest the price with both legs (tie lower). Leg =
  close of its last bar starting 09:40..09:49; valid if that bar starts >= 09:45, >= 2 trades in the window and
  price >= $0.05, each leg; |K + call − put − S0| <= 0.25 x straddle; |S0 − K| <= 0.35 x straddle. `reason` = the
  first failed rule.
- **Volatility and implied move.** Black-Scholes, r = 0.04, one σ with call + put = straddle (bisection 0.01..10;
  0 valid rows above 5). R1: τ_today = 0.7115, τ_expiry = 0.7115 + D, year 252. `IM` = at-the-money straddle at
  S0 over τ_today, / S0. Also `IM_r2` (calendar clock) and `IM_vw` (VWAP legs, same rules on those prices).
- **Facts at 09:50.** `im_atr`, `im_rel` (median of valid sessions in the prior 20 good sessions, >= 5),
  `sig_prev` / `im_stale` / `im_atr_stale` / `im_rel_stale`, `optn`, terciles `im_atr_t3`, `atr_t3o`, `px_t3`.
- **Outcomes (separate file).** `s_close` = last stock bar starting 15:50..15:59; `absr`; `Q` (cap 5), `X`;
  `Q_raw`; the same for `_r2`, `_vw`, `_stale`; `Q0` / `X0` (same-day, |S_close − K| / straddle); `MX`; catalogue
  `y`, `y_up`, `y_dn`; salvage `sv_Q`, `sv_X`.
- **Controls.** Same session, unflagged, valid straddle, same D bucket (0 / 1-2 / 3+), same tercile of `im_atr`
  among OPTV(s), 3 nearest by |ln IM| (ties A-Z). `alt`: D bucket x `atr_pct` tercile x price tercile, nearest by
  `ladv`. `trade`: the main matcher among lists A-C names with a completed trade. `salvage`: among salvage rows.
- **Trade legs.** Entry = `vw` of each leg's first bar starting 09:51..09:59, legs at most 3 minutes apart. Exit
  = `vw` of each leg's last bar starting 15:45..15:59; one leg silent = put-call parity from the other leg and
  the stock (`x_kind`); both silent = intrinsic on a same-day expiry, else no trade. `c_*` = the 11:20..11:29
  exit. Costs every leg, each side: price x `idlib.half_spread(name, "W", "0.5", stress)` + `idlib.FEE`
  ($0.0005 a share); `*_ret_cm` (stress 1.5), `*_ret_tight` (0.5), `*_ret_gross`, in % of entry premium.
  Engine label: "KH-09 option-bar straddle event study with the options_1206 cost model".
- **Flags.** `earn_today`, `earn_to_exp` (HOLDOUT only, calendar from 2026-05-13), `lev_inv`, `common`
  (class-known common stock), `hist_gap` (no implied move), `tier`, `shock`, `list`, `tradable`, `anchor`. Seam
  names BITO, QID, RWM, SNDK are out of E950 from 2026-10-06 to 2026-10-26 by KH-04's break rule.

## 6. Checks (`build/check_build.json`)

| check | result |
|---|---|
| Seam / look-ahead: 12 sessions, every bar starting >= 09:50 removed (stock pack and option bars), universe, ranker and option rows rebuilt | 0 of 3,121,031 cells changed in `universe09` and `opt09` (salvage columns excluded: decided after 09:50 by design) |
| Option bars used by a 09:50 straddle | last leg minute 09:45..09:49 on all 47,712 valid rows; stored bars span 09:40..10:29 only (5,008,105 rows) |
| Option entries before 09:51 | 0 of 43,772; legs more than 3 minutes apart 0; exits not after the entry 0 |
| Bar stamps | UTC, start of minute, on 2 EDT and 2 EST sessions: the trades in [t, t + 60 s) reproduce the bar's trade count, volume and close on all 4; the stored window rows equal a whole-day pull |
| 20 implied moves recomputed with separate code (math + root finder, from the stored bars) | largest relative difference 4e-14 (σ, IM, IM_r2); S0, straddle and D exact |
| Contract sanity | 0 of 208,735 option symbols disagree with the stored expiry / strike / type; expiry 0..8 days after the session; no valid strike more than 5% from the price |
| Parity on valid rows | miss over 1% of the price on 565 of 47,712; over 5% on 0 |
| Costs | equal to `idlib.half_spread` x price + `FEE` exactly (0.0) and to the table formula within 1e-14, 41,694 trades |
| Split files | no dev file has a session after 2026-05-21, no holdout file one before 2026-06-01; no outcome column in `opt09` or `universe09` |
| Outcome missing | 0 of 47,484 rows in OPTV lack a 15:50-15:59 close |

## 7. Deviations and choices not spelled out in PREREG (all made before any outcome was seen)

1. **`sig_prev` uses a second straddle on same-day-expiry sessions.** PREREG: "the prior session's 09:50
   straddle on an expiry >= s". When yesterday's nearest expiry was yesterday, yesterday's NEXT-expiry straddle
   (same rules) is used (`sig_prev_src` = next, 8,213 rows); otherwise yesterday's main one.
2. **S0 strictly needs a stock bar starting 09:49** (1,121 candidate rows have none: `no_s0`). The strike is
   picked with the last close at or before 09:49 (the same number whenever S0 exists).
3. **The contract grid was pulled a calendar week at a time with a strike window** (0.80 x the week's lowest to
   1.25 x the week's highest 09:50 price of the batch), to bound requests. A split-basis name therefore shows as
   "no contract" (item 4 at the top), not as a listed parity miss.
4. **D counts good sessions** as PREREG says: half-days and short packs add nothing, so 1,583 valid rows have D
   under the trading-day count (`D_trd` kept beside it). 2026-12-28..12-31 are taken as good sessions and
   2026-12-24 as a half-day without opening those packs.
5. **Salvage (DA16) definition:** the first minute t in 09:50..10:29 with both legs printed inside the 3 minutes
   up to t, one of them at t, and every 09:50 rule true with the stock bar starting at t; horizon from that
   close; `MX` is not built for salvage rows; salvage controls are matched among salvage rows.
6. **Trade controls** need a completed trade (entry and exit), lists A-C and a valid 09:50 straddle.
7. Exit by intrinsic value uses the 15:59 stock close, else the last close of 15:50..15:59
   (`intrinsic_from_1559`). The parity fill carries K x exp(−0.04 x T). The cost model is charged on every leg and
   side, parity and intrinsic exits included.
8. Trade legs were pulled for DEV-score and HOLDOUT sessions only (no trades on DEV-fit or purge sessions).
9. The volatility search runs to 10 (the options_1201 code stops at 5): 0 valid rows are above 5.
10. Four code files instead of two. No stock-leg LR8 column: no pre-registered cell has a stock leg.
11. No down-scope was needed: the full plan took about 60 minutes of pulling.
12. PREREG's own deviations from DISPATCH stand: expiries within 8 calendar days only; no KQ-01 forecast
    ratio; staleness = the parity rule.

## 8. Request log

| stage | time ET | requests | most in a minute |
|---|---|---|---|
| smoke test, 3 sessions (2025-06-13, 2025-12-16, 2026-11-18): probe, contracts, bars, exits, two batch-size tests | 15:02-15:06 | 145 | 45 |
| probe + contracts by week | 16:05-16:24 | about 2,040 | 105 |
| option bars 09:40-10:29, 426 sessions | 16:24-16:55 | about 1,490 | 105 |
| exit bars, 316 sessions | 16:55-17:03 | about 630 | 105 |
| bar-stamp check (4 bars + 4 trades calls) | 17:07 | 8 | 8 |
| **total** | | **4,312** | |

0 answers with HTTP 429 or 5xx. The three smoke sessions were pulled again after the close with the full
contract grid. Keys came from the environment and were never printed or written. Raw answers were not kept.
