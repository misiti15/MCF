Educational only — not financial advice

# KH-03 BUILD — shocks, follower rows, placebo minutes, mover catalogue (stage 1 of PREREG.md)

Built 2026-12-28 about 09:05-09:30 ET by the data builder. **Nothing was scored: configurations scored so far = 0.**
Only counts, shares and numerical differences were printed; no forward-return statistic was computed or read.
Sources: **2-year history bars** (`bars2y-*`, sessions to 2026-10-05) and **Live session bars** (`bars-*`, from
2026-10-06), public release assets; Alpaca crypto 1-minute bars (BTC/USD, ETH/USD) as a cross-check only.
These are bar studies, not Live trades. Alpaca requests made by this build: **0** (the dispatcher's full pull of
this morning, 160 requests, was copied; the puller skips months already on disk). No equity pull from Alpaca.

**In plain words.**
1. Every table the PREREG asks for exists, each as a full file plus a dev-only and a holdout-only copy.
2. Sessions match the dispatcher exactly: 20 warm-up, **285 DEV**, 5 purge, **141 HOLDOUT** (88 + 53 by tier).
3. The primary cell (IBIT 1-minute shock of 3 sigma, 18 stocks, 15 minutes) has **753 DEV events on 254 sessions**
   and **431 HOLDOUT events on 128 sessions**. Floors are 300 and 100. All 24 gated cells pass the DEV count floor.
4. **All five run-level INFRA floors pass.** Stale-bar and missing-entry drops at P0 are 0.07% (limit 20%).
5. **One capture-only failure:** the rebuilt mover catalogue shares 57.7% of its names with the stored one; the
   registered bar is 60%. By PREREG section 8, **capture (C1 / C2) on the registered catalogue is INFRA**. Cause
   found: dollar volume summed from 1-minute bars is 0.79 of the stored daily figure, so the $95M floor keeps a
   smaller universe. An exploratory second catalogue with the floor scaled to $75M scores 62.3% (section 7).
6. Checks passed: no look-ahead (0 of 100,502 feature cells changed), 7 rows recomputed with separate code
   (largest difference 3e-14), bar stamps are bar STARTS in both clock regimes, 0 duplicated equity bars.

**Analysts: open only the `*_dev.parquet` files before the freeze.** The un-suffixed files and
`*_holdout.parquet` hold HOLDOUT outcomes. Purge rows are in the un-suffixed files only.

## 1. Files (scratch `/home/user/kh03-scratch`, not in git)

| file | rows (dev / holdout; purge only in the full file) | sha256 (first 12): full / dev / holdout | what |
|---|---|---|---|
| `shocks*.parquet` | 6,312 (4,058 / 2,182; purge 72) | `9a91606b0726` / `d724c0287bd1` / `df87428b37d3` | one row per shock event, 6 definitions, 56 columns |
| `rows*.parquet` | 241,304 (151,631 / 86,721; purge 2,952) | `0c370b28cb2f` / `f25358504bc5` / `f05f17525e99` | one row per (shock, eligible name, entry delay), 125 columns |
| `placebo*.parquet` | 144,623 (91,996 / 52,627) | `92962eb62403` / `de68be907b46` / `3cdb37f7edc9` | the same row layout at placebo minutes (entry delay 2 only), keyed to the parent event |
| `placebo_minutes*.parquet` | 18,687 (11,847 / 6,840) | `8a0aa0b860a0` / `b69859779daa` / `61511c552b91` | every placebo candidate minute: kept or the reason it was dropped |
| `catalogue*.parquet` | 60,133 (39,883 / 19,555; purge 695) | `49c5393ff782` / `d33600a67cea` / `2d83e8a36d60` | best 90-minute move per symbol and side, ranks 1-50 plus every listed name; `top25` = the catalogue |
| `catalogue_alt75*.parquet` | 61,173 (40,458 / 19,999; purge 716) | `3c03897b9583` / `3d74e37608ce` / `6e3bb44e6036` | EXPLORATORY, not registered: the same with a $75M floor (section 7) |
| `priors*.parquet` | 11,206 (7,410 / 3,666; purge 130) | `82a55c477fe7` / `e502822f80ad` / `6d529dd22015` | per session and name, known before the open: point-in-time flag, prior close, ATR14, dollar volume, betas |
| `sigma*.parquet` | 431 (285 / 141; purge 5) | `749b581b48f5` / `f46bf8d7649f` / `46f711cb252b` | per session: trailing sigma of IBIT, ETHA, SPY, QQQ (`sigma_*`) and that session's own sd (`sd1_*`, NOT known before the close) |
| `sessions.csv` | 458 | `cb0e03890f1b` | block, tier, FULL test inputs, exclusion reason, `good`, `scored` |
| `bars/<day>.npz`, `daily/`, `catraw/`, `meta/`, `crypto_full/` | 458 sessions | | reduced 1-minute grids of the 30 listed symbols (65 MB), daily bars of every pack symbol, raw catalogue moves, session facts, crypto bars |

Run folder (`research/kestrel/runs/2026-12-28-KH-crypto-equity-lead`):
- `code/build_kh03.py` sha256 `098fa8d2e2b9ad9b7e079bb398f7a90dece9ee1cf611d5c1a21644b02e9625fc`
- `code/check_build.py` sha256 `d055fc6d30c7a10d958338f25bbd371d1c9cefb242d73ef85f99df72916ed49f`
- `build/check_build.json` (every check and count below), `build/sessions.csv`.

Re-run (packs about 5 minutes in 4 shards, assemble 3 minutes, checks 3 minutes; scratch 1.1 GB of the 4 GB limit):
```
C=<run folder>/code; S=/home/user/kh03-scratch; PY=$S/venv/bin/python
$PY $C/build_kh03.py list --out $S
$PY $C/build_kh03.py crypto --out $S --seed $S/scout/crypto_full   # 0 requests when the 22 months are on disk;
                                                                    # otherwise <= 37 GETs a minute, keys from env
for i in 0 1 2 3; do $PY $C/build_kh03.py reduce --out $S --shard $i/4 & done; wait
$PY $C/build_kh03.py assemble --out $S
$PY $C/check_build.py --out $S
```

## 2. Sessions

| block | dates | pack sessions | scored | not scored |
|---|---|---|---|---|
| warm-up | 2025-03-03..03-28 | 20 | 0 | feeds sigma, beta, ATR, volume medians |
| DEV | 2025-03-31..2026-05-21 | 288 | **285** | half-days 2025-07-03, 2025-11-28, 2025-12-24 |
| purge | 2026-05-22..05-29 | 5 | 0 | rows exist with split `purge` in the full files only |
| HOLDOUT | 2026-06-01..2026-12-23 | 144 | **141** (88 on 2-year history bars + 53 on Live session bars) | half-day 2026-11-27; short packs 2026-12-02, 2026-12-15 |
| after | 2026-12-24 | 1 | 0 | half-day |

- 458 packs read, 528.1 million 1-minute bars. No session fails the FULL test outside the fixed list; the five
  half-days also fail it on their own (1,026-1,471 symbols with a bar after 15:00; floor 2,000).
- Excluded sessions are skipped in every trailing window (sigma, beta, ATR, medians, "prior 20 sessions").
- `sessions.csv` was written before any outcome column was computed.

## 3. Counts (entry delay 2 unless said; n = events)

**Run-level INFRA floors (PREREG section 9): all pass.**

| floor | value | limit |
|---|---|---|
| scored DEV sessions | 285 | >= 200 |
| scored HOLDOUT sessions | 141 | >= 100 |
| P0 events, DEV | 753 | >= 300 |
| P0 events, HOLDOUT | 431 | >= 100 |
| P0 follower-rows dropped (stale guard or no entry bar) | DEV 0.07%, HOLDOUT 0.01% | <= 20% |
| STK names with a beta on the median DEV session | 16 (lowest session 8) | >= 8 |
| earliest time stamp in any file read | packs 2025-03-03 14:30 UTC; crypto 2025-03-01 00:00 UTC | >= 2025-03-01 |

**Shocks by definition (events / sessions).**

| definition | DEV | HOLDOUT | purge |
|---|---|---|---|
| IBIT 1-minute, 3 sigma (`IBIT_1m_K3`) | 753 / 254 | 431 / 128 | 15 |
| IBIT 1-minute, 4 sigma (`IBIT_1m_K4`) | 325 / 161 | 223 / 103 | 7 |
| IBIT 5-minute, 3 sigma (`IBIT_5m_K3`) | 479 / 210 | 304 / 111 | 10 |
| ETHA 1-minute, 3 sigma (`ETHA_1m_K3`) | 832 / 262 | 410 / 126 | 16 |
| SPY 1-minute, 3 sigma (`SPY_1m_K3`, row D10) | 826 / 232 | 418 / 116 | 12 |
| QQQ 1-minute, 3 sigma (`QQQ_1m_K3`, row D18) | 843 / 244 | 396 / 116 | 12 |

**The 24 gated cells** (an event counts when it has at least 3 valid followers; 2 for LEV and ETH). The count is
the same at 5, 15 and 30 minutes in every cell (at most one follower-row differs).

| cells | definition | set | DEV events / sessions | DEV follower-rows | HOLDOUT events / sessions (2-year + Live) | DEV floor 150 / 60 |
|---|---|---|---|---|---|---|
| 1-3 (**2 = P0**) | IBIT 1m K3 | STK | 753 / 254 | 11,422 | 431 / 128 (260 + 171) | pass |
| 4-6 | IBIT 1m K3 | MIN | 753 / 254 | 6,138 | 431 / 128 | pass |
| 7-9 | IBIT 1m K4 | STK | 325 / 161 | 5,030 | 223 / 103 (128 + 95) | pass |
| 10-12 | IBIT 1m K4 | MIN | 325 / 161 | 2,672 | 223 / 103 | pass |
| 13-15 | IBIT 5m K3 | STK | 479 / 210 | 7,367 | 304 / 111 (174 + 130) | pass |
| 16-18 | IBIT 5m K3 | MIN | 479 / 210 | 3,926 | 304 / 111 | pass |
| 19-21 | IBIT 1m K3 | LEV | 753 / 254 | 3,011 | 416 / 122 (260 + 156) | pass |
| 22-24 | ETHA 1m K3 | ETH | 832 / 262 | 3,535 | 410 / 126 (262 + 148) | pass |

**Facts about the P0 events (no outcome used).**
- Side: DEV 367 up / 386 down; HOLDOUT 238 up / 193 down.
- By month: 2025-04 51, 05 52, 06 47, 07 61, 08 57, 09 25, 10 102, 11 57, 12 38; 2026-01 57, 02 88, 03 44, 04 38,
  05 49 (DEV to 05-21) | 06 87, 07 40, 08 66, 09 61, 10 42, 11 81, 12 54. April 2025 (row D14): 51 events.
- Events per session with an event: median 3, most 11. Between 09:50 and 10:20: 163 DEV, 95 HOLDOUT. Between
  14:55 and 15:25: 40 DEV, 18 HOLDOUT.
- **Half of the bitcoin shocks are also market shocks:** SPY's own |z| is 2 or more in the shock minute or the
  one before on 373 of 753 DEV events (186 of 431 HOLDOUT). Row D11 will run on about half the sample.
- D3 / D4 (groups EX / TRE) have 631 / 609 DEV events (later listings); D6 (1x funds) has all 753.
- Names eligible per event: median 16 of the 18 stocks, 9 miners, 4 leveraged funds (3 on the holdout), 3 controls.
- DEV follower-rows by name: 753 each for COIN, HOOD, MSTR, MARA, RIOT, CLSK, CORZ, IREN; HUT 716, GLXY 631,
  CRCL 592, CIFR 581, WULF 570, BMNR 552, BTDR 506, SBET 480, FIGR 424, BLSH 346.
- Cost tier of P0 follower-rows (LR8-strict at the entry price, split at 10 bp): DEV 4,970 low / 6,452 high;
  HOLDOUT 2,603 low / 4,246 high. Always high: MARA, RIOT, CLSK, CIFR, WULF, CORZ, BTDR. Always low: COIN, HOOD,
  MSTR, CRCL.
- Easy-to-borrow (a December 2026 flag): **not** easy-to-borrow are SBET, BLSH and all five leveraged funds
  (BITX, MSTU, MSTX, CONL, ETHU). P0 down-shock rows on easy-to-borrow names: DEV 5,492 of 5,927; HOLDOUT 3,035
  of 3,084. T1-short on the LEV set has no easy-to-borrow row at all.
- Entry delays 1 and 5 (rows D8, D9): 11,421 valid DEV rows each (11,422 at delay 2).

**Placebo minutes (row D12).** For each P0 event, the same clock minute in the prior 5 scored sessions gives
3,733 DEV candidates: 1,601 kept, 1,597 dropped for a P0 event within 30 minutes, 457 for |z| >= 2, 78 for a
zero return (HOLDOUT: 833 kept of 2,155). Kept placebo minutes per DEV event: none 126, one 160, two 160,
three 150, four 104, five 51. **126 of 753 DEV events (88 of 431 HOLDOUT) have no placebo minute**; the placebo
excess exists for the other 627 (343). Shocks cluster at the same clock times, which is why half are dropped.

## 4. Columns

**`shocks`** (one row per event). Keys `event_id` (= session_definition_minute), `def_id`, `session`, `split`,
`tier` (`2y` / `live`). `shock_sym` (series that shocked), `hedge` (fund used as the trigger leg of the hedge:
IBIT, or ETHA for the ether definition; SPY / QQQ shocks are hedged with IBIT + SPY like P0), `form` (1 or 5
minutes), `K`, `t` (shock bar START, minutes from 09:30; `t_et` as a clock time), `side`, `z`, `ret_bp`,
`sigma_bp`. Known at the close of bar t: `spy_z_t`, `spy_z_tm1`, `qqq_z_t`, `qqq_z_tm1` (their own sigma);
spot cross-check `spot_eligible` (session from 2025-09-16, not 2026-03-12), `spot_bar_t`, `spot_bar_tm1`,
`spot_ret_t_bp`, `spot_ret_tm1_bp`, `spot_n_t` (trades in the spot bar; 0 = built from quotes), `spot_flat_t`,
`spot_confirm` (same sign and at least half the size in minute t or t - 1). Counts per follower set
(STK, MIN, LEV, CTL, EX, TRE, ETH): `n_pit_<set>` (eligible names) and `n_valid_<set>_<h>` (valid rows at
h = 5, 15, 30, entry delay 2). **A cell's events = rows with `n_valid_<set>_<h>` >= 3 (>= 2 for LEV, ETH).**

**`rows`** (one row per event x eligible name x `delay`; `delay` 2 = registered entry, 1 = row D8, 5 = row D9;
SPY / QQQ shocks have delay 2 only). Only names passing the point-in-time rule with a beta are present.
- *Known at the decision (bars up to minute t, priors from earlier sessions):* `symbol`, `group` (EX, MIN, TRE,
  LEV, CTL), `t`, `t0` (first minute of the shock window), `side`, `prev_close`, `atr14`, `dv_med20`, `bT`, `bS`
  (clipped betas to the hedge fund and SPY), `bT_raw`, `bS_raw`, `nb_sess`, `nb_obs`, `bT60`, `bS60` (EXTRA:
  60-session betas for the skeptic; empty before the 61st good session), `etb`, `has_bar_t`, `has_ref`, `m_ref`,
  `F_ref`, `T_ref`, `S_ref`, `F_t`, `T_t`, `S_t` (follower, trigger, SPY prices), `fmv_t_bp` (follower move from
  the reference to the close of bar t, unsigned log return), `imp_t_bp` (beta-implied move), `G_bp`
  (under-reaction, signed, section 6.1), `one_r` (0.25 x atr14), and from the event `z`, `ret_bp`, `spy_z_t`,
  `spy_z_tm1`, `spot_eligible`, `spot_confirm`.
- *Entry (the open of the entry minute):* `m_e`, `entry_late` (entered at t + delay + 1), `has_entry`, `F_e`,
  `T_e`, `S_e`, `T_e_is_open`, `S_e_is_open`, `fmv_e_bp`, `imp_e_bp`, `cost_lr8_bp`, `cost_strict_bp`,
  `cost_lr8_R`, `cost_strict_R`, `cost_tier` (`low` <= 10 bp LR8-strict, else `high`), `stop_px`,
  `t2_cost_strict_R`, `t2_cost_lr8_R` (both legs of the pair).
- *Outcomes, for h in 5, 15, 30:* `valid_h` (the registered stale guard: bar in minute t, reference bar, entry
  bar, exit bar within the last 3 minutes), `exit_min_h`, `F_h`, `T_h`, `S_h`, `raw_bp_h` (raw carry), `trig_bp_h`
  (the hedge fund's own continuation), `spy_bp_h`, **`H_bp_h` (hedged drift, the primary outcome)**, `H60_bp_h`
  (same with the 60-session betas), `fmv_bp_h`, `imp_bp_h` (speed table), trade form T1 `t1_stopped_h`,
  `t1_gross_R_h`, `t1_R_lr8_h`, `t1_R_strict_h`, pair T2 `t2_gross_R_h`, `t2_R_lr8_h`, `t2_R_strict_h`; plus
  `t1_stop_min`, `t1_fill`, and for capture `fwd90_up_atr`, `fwd90_dn_atr`, `fwd90_up_min`, `fwd90_dn_min`,
  `fwd90_bars` (from the entry, capped at the 15:54 bar, ATR units).
- All `_bp` outcome columns are already signed by `side` (positive = with the shock), except `fmv_*` / `imp_*`.

**`placebo`**: the `rows` layout at a placebo minute, with `parent_event_id`, `parent_session`, `placebo_rank`
(1 = the nearest earlier scored session), `session` (the placebo session), `z`, `ret_bp` of that minute; `split` is
the PARENT event's block. **`placebo_minutes`**: `kept`, `reason` (`event_within_30`, `z_ge_2`, `zero_return`,
`no_bar`), `side`, `z`.

**`catalogue`**: `session, symbol, side, move_atr, m_dec, m_ext, ext_px, dec_px, atr14, adv20, rank, top25, thr25`
(the 25th-ranked move of that session and side), `n_universe`, `listed` (one of the 26 names). Minutes count
from 09:30. **`priors`**: `pit_base` (the point-in-time rule without the beta), `n_prior_present`, betas per
trigger (`bT_IBIT`, `bS_IBIT`, `bT_ETHA`, ...).

Costs, stated with every after-cost number: **LR8** = entry 1 bp + market exit max($0.01, 1 bp) + SEC + TAF + CAT
(`mcf/costs.py` formulas and `config/default.yaml` rates, the KH-02 run's one-price function, dated rates);
**LR8-strict** = 2 x ($0.01 + 1 bp) + 1.4 bp; a stopped T1 trade pays max($0.02, 4 bp of the fill) on top of
LR8-strict, and in place of the market-exit slip under LR8. Engine label: "KH-03 bar-return event study with
costs" (not the MCF backtest engine, not Live).

## 5. Checks (`build/check_build.json`)

| check | result |
|---|---|
| No look-ahead, perturbation | **PASS.** 12 sessions (7 DEV, 5 HOLDOUT), 165 shocks of all 6 definitions. Every bar after the decision minute was changed (and 10% deleted), the spot bars too, and every later session garbled: 0 of 12 prior sets changed, 0 shock lists up to the decision, 0 event features, **0 of 100,502 feature cells**, 0 of 61,503 entry cells (when only bars after the entry open are changed), 0 of 455 placebo minutes and 0 placebo-row cells; 100% of 3,241 outcome values did change. |
| Independent recomputation | **PASS.** 7 rows (5 DEV incl. one stopped trade, one 5-minute shock, one delay-5 row and one placebo row; 2 HOLDOUT), 43 fields each (sigma, z, betas, ATR, prior close, dollar volume, reference, G, entry prices, costs, raw / trigger / hedged returns, T1 gross / LR8 / strict, T2, 90-minute moves) from 119 re-downloaded packs with separate pandas / loop code, the system's `mcf.features.atr` and `mcf.costs`: largest relative difference 3e-14. No value was printed. |
| LR8 formula against `mcf.costs.lot_costs` | PASS, 7e-18 a share (market in and out at one price). On real exits the one-price form differs from the exact lot cost by at most 0.00007R in the checked rows. |
| Run-level INFRA floors | PASS, all five (section 3). |
| Duplicates, structure | 0 duplicate rows, 0 duplicate shocks, 0 rows in excluded or warm-up sessions, 0 split-date errors, 0 refractory violations; dev copies end 2026-05-21, holdout copies start 2026-06-01. |
| Clock | Earliest shock 09:50, latest 15:25. Earliest entry 09:52 at delay 2 (09:51 at delay 1, row D8). 0 entries or decisions before 09:50. |
| Equity bar stamps | **Bar START, verified.** All 458 packs start at 09:30:00 ET and the 456 full-length ones end at 15:59:00; 0 bars outside 09:30-15:59, 0 off the whole minute. UTC first bar 13:30 on 330 packs and 14:30 on 128 (both clock regimes). SPY's 09:30 bar is above the median of the next 29 minutes on 451 of 451 good sessions and its 15:59 bar above the prior 29 on 451 of 451 (329 summer-time, 122 winter-time sessions). With bar-END stamps the day would run 09:31-16:00. |
| Crypto bar stamps | **Bar START, UTC, consistent with the equity packs.** BTC/USD against IBIT, same-minute 1-minute returns on 315 complete sessions: median correlation 0.960 at lag 0, 0.017 and -0.005 at one minute either way; lag 0 is the best on 99.7% of sessions (summer-time 0.949, winter-time 0.970). ETH/USD against ETHA on 75 complete sessions: 0.962 at lag 0, best on 100%. This is a trigger-against-trigger clock check, not a follower number. |
| Duplicated bars | Equity packs 0 of 528.1 million. Crypto pull: 33 duplicated (symbol, minute) rows dropped. |
| Half-days | The five half-days and two short packs carry no row. Half-day packs still hold thin bars to 15:59, so the proof is the FULL test (1,026-1,471 late symbols) and SPY's volume share after 13:00 (12-23% against at least 28% on every kept session). No kept session looks like a half-day. |
| Crypto coverage | BTC/USD has a bar in 100% of minutes 09:50-15:54 on the median session, 92.1% on average; 111 DEV sessions are under 95% (all before 2025-09-16, plus 2026-03-12); all 141 HOLDOUT sessions are at 95% or more. ETH/USD: median 91.5%; 196 DEV and 83 HOLDOUT sessions under 95%. About 60% (BTC) and 72% (ETH) of bars hold no trade (built from quotes). |
| Spot bars at shock minutes (row D7) | P0 events in eligible sessions: 918 (DEV 472, HOLDOUT 431, purge 15); a spot bar exists in minute t and t - 1 on 100%; **42% of those bars hold no trade**; flat bars 0%. **Confirmed 910, unconfirmed 8** (DEV 465 of 472, HOLDOUT 431 of 431). In the 281 not-eligible DEV events 233 are confirmed and 14% have no spot bar in minute t - 1. |
| Stale followers at shock minutes | 117,514 delay-2 rows: no bar in the shock minute 0.03%, no reference bar 0.004%, no entry bar at t + 2 or t + 3 0.003%, entry at t + 3 0.09%, invalid at 15 minutes 0.04% (controls 0.09%, EX 0.08%, miners 0.002%). The hedge fund or SPY had no bar at the entry minute on 0.003% (last close used, flagged). |
| Split-adjustment sanity | 13,000 listed symbol-sessions; overnight gaps over 25%: 20. Seventeen are real moves (BMNR and SBET in mid-2025, the 2x funds on 2026-11-23 and 12-03, WULF 2025-08-14, ETHU and MSTU 2025-04-07). **Three are BITO adjustment breaks** (2026-02-02 x1.86, 2026-10-06 x0.50 at the tier change, 2026-11-18 x2.0). |
| Catalogue against `moves.csv` | **FAIL the 60% bar: 57.7%** of rebuilt top-25 names are in the stored `all` set (20 shared sessions, lowest 44%, median 56%); 82% of stored moves decided from 09:50 are in the rebuilt list. See section 7. |

## 6. Build choices and deviations from PREREG (every one)

1. **Trigger and SPY reference prices** (`T_ref`, `S_ref`) are taken at the follower's own reference minute
   `m_ref` (its last bar in t0 - 3..t0 - 1), not always at t0 - 1, so both sides of G span the same minutes.
2. **Entry prices of the hedge fund and SPY** are the opens of their bars at the follower's entry minute; if such
   a bar is missing the last close is used and flagged (`T_e_is_open`, `S_e_is_open`; 3 rows in 117,514).
3. **Rows D8 / D9** use the same fallback as the registered entry: the open at t + 1 (t + 5), else one minute later.
   A 30-minute exit after 15:59 would be invalid; none occurs at delay 2.
4. **Beta "usable return"**: a 5-minute return counts when the follower, the trigger and SPY each have at least one
   real bar inside those 5 minutes; a session counts with 60 or more; 15 of the prior 20 sessions are needed.
   Pooled OLS with an intercept. `bT60` / `bS60` (45 of the prior 60) are an EXTRA for the skeptic pass.
5. **Point-in-time rule**: present in the pack on that session and on each of the prior 20 kept sessions, prior
   close >= $5, median of the prior 20 sessions' dollar volume >= $50M, ATR14 available, beta available. First
   eligible sessions: 2025-03-31 for 16 names; HUT 04-11, BTDR 05-16, GLXY 06-16, SBET 06-25, CIFR and WULF 07-07,
   CRCL 07-08, BMNR 07-16, BLSH 10-02, FIGR 10-09. Eligible sessions of 431: BLSH 102, SBET 199, BTDR 293, FIGR 299.
6. **Sigma** needs all 20 prior sessions; a session's sd uses minutes where bar t and bar t - 1 both exist.
7. **Daily bars** are built from the 1-minute packs (09:30-15:59); ATR14 is `mcf/features.py atr` on them.
8. **Placebo for the other definitions.** D12 is registered for P0. The same rule is also built for
   `IBIT_1m_K4`, `IBIT_5m_K3` (using |z5| < 2 and the 5-minute return's sign) and `ETHA_1m_K3`, because holdout
   condition 4 needs a placebo for any finalist. The first holdout sessions take their placebo minutes from the
   last DEV sessions (1,859 rows in `placebo_holdout`); no DEV row uses a later session.
9. **Spot cross-check for the other definitions** uses the same rule (ETH/USD for ETHA; the 5-minute return for the
   5-minute shock). Only the P0 form is registered as D7. ETH/USD is sparse; treat its flag as exploratory.
10. **SPY / QQQ shock rows** carry the same followers and the same IBIT + SPY hedge; `side` is the market shock's.
11. **T1 under LR8** charges the stop cost in place of the market-exit slip (as `mcf.costs.lot_costs` does); under
    LR8-strict the stop cost is added on top (as registered). Costs are taken at the entry price.
12. **T2** = follower leg without a stop against `bT x F_e / T_e` shares of the hedge fund, costs on both legs,
    R on the follower's 1R. No SPY leg.
13. **Catalogue universe**: prior close >= $5, ATR14 / close >= 1%, at least 20 prior daily bars (KH-02 used 21;
    the warm-up here has exactly 20), 20-day mean dollar volume >= $95M from the 1-minute-built daily bars.
14. **`catalogue_alt75`** is not in PREREG (section 7).
15. **Asset list** came from the public GitHub API with curl (the `gh` token in this environment is invalid).
16. **Crypto bars** are the dispatcher's pull of this morning (same endpoint and parameters as `build_kh03.py
    crypto`), copied, footer-checked (earliest stamp 2025-03-01 00:00 UTC) and not pulled again.

## 7. The catalogue check, and what it means for capture

- Registered rule: at least 60% of rebuilt top-25 names must be in the stored `all` set, else capture is INFRA.
- Result: **57.7%** on the 20 shared sessions (KH-02 scored 67.1% using `1day` packs, which this PREREG forbids).
- Cause, measured on 949 stored rows: the 20-day dollar volume summed from 1-minute bars is **0.79** of the stored
  daily figure (quartiles 0.74-0.85; the minute bars miss part of the auction and off-exchange volume). So the
  $95M floor behaves like about $120M: the rebuilt universe has 1,025 names a session against about 1,230, and
  14.8% of stored catalogue names fall below the floor.
- **Registered outcome: C1 / C2 on `catalogue*.parquet` are INFRA (no capture number should be reported as valid).**
- Exploratory alternative, built once and not tuned: `catalogue_alt75*.parquet`, the same code with the floor at
  $75M (= $95M x 0.79). It scores **62.3%** (lowest session 50%, median 61%), finds 92.9% of stored moves decided
  from 09:50, and has 1,188 names a session. Using it would be a post-hoc deviation: it must be labelled
  exploratory and counted. Capture is descriptive only; no verdict hangs on it.
- Listed names inside the top 25 (registered catalogue): 339 rows on 126 DEV sessions, 140 on 50 HOLDOUT sessions.
  That is 1.2 catalogue moves a session in listed names, so C1 will be thin either way.

## 8. Problems and things analysts must know

- **Capture is INFRA on the registered catalogue** (section 7).
- **BITO (a control, row D6) has three price-adjustment breaks.** Its minute returns and its beta are unaffected;
  its `atr14`, `prev_close`, `one_r` and every R column are wrong for up to 14 sessions after 2026-02-02,
  2026-10-06 and 2026-11-18. Use BITO for the drift in bp only, or drop it and keep FBTC and GBTC.
- **Half of P0 shocks coincide with a SPY move of 2 sigma or more.** The hedge's SPY term and rows D10 / D11 matter.
- **Placebo coverage is partial:** 17% of DEV and 20% of HOLDOUT P0 events have no placebo minute.
- **Shorts:** SBET, BLSH and all leveraged funds are not easy-to-borrow (a December 2026 flag, not dated).
- **Event clusters:** October 2025 (102), February 2026 (88) and June 2026 (87) are the heavy months; one
  session has 11 P0 events. The session is the cluster in every statistic.
- **Spot cross-check:** in eligible sessions it confirms 99% of P0 shocks, so D7 is nearly the same sample as P0;
  42% of the spot bars at shock minutes are built from quotes with no trade.
- **Cost tiers are lopsided by group:** every miner except HUT and IREN is always in the high tier.
- `sigma*.parquet` column `sd1_*` is the session's own volatility (not known before the close); use `sigma_*`.
- The equity list and the easy-to-borrow flag are as of December 2026 (PREREG caveat, unchanged).
- REGISTRY's KH-03 why-new line and the missing SC2 line in KNOWLEDGE were not edited (not named in the task).
