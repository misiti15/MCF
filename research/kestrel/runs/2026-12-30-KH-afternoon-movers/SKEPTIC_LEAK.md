Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — SKEPTIC (look-ahead and data)

Written 2026-12-30 (evening ET, market closed) after the single holdout run. Role: break the result in either
direction (a false PASS or a false FAIL) through look-ahead, the 11:59 / 12:00 seam, half-days, holed files,
price basis, the tier seam, survivorship, locked-block reads and holdout reads before the freeze.

Source of every number: a **bar study** on **2-year history bars** (to 2026-10-05) and **Live session bars**
(from 2026-10-06). DEV = 2025-04-07..2026-05-21 (280 sessions), HOLDOUT = 2026-06-01..2026-12-23 (141 sessions:
88 + 53 by tier). Not Live trades, not a 2-year backtest. Alpaca requests: 0. MarcoFlow requests: 0. All 457 raw
packs were downloaded again from the public release, reduced with my own code and deleted. Nothing dated
2024-11-01..2025-02-28 was read (earliest stamp 2025-03-03 14:30 UTC, footer checked before every read). No
trade R was computed (TRADE is FAIL by rule); no rule-change context applies (market data only).

**In plain words (what broke first).**
1. **No number broke.** I rebuilt the whole study from the raw 1-minute packs with code that shares nothing with
   the builder: same 453,130 rows, same targets on every row, and A1-A5 and B1 equal to the published values to
   four decimals, on DEV and on the HOLDOUT.
2. **No look-ahead found.** With every bar from 12:00 on thrown away, all facts "known at 12:00" stay identical
   (25 sessions, 2.9 million cells, 0 changed). The result does not live on the 11:59 / 12:00 seam: with the
   label started at 12:05 the headline is +6.4 points instead of +6.7.
3. **The fresh-name miss (W6) gets firmer, not softer.** Three post-hoc cuts all push A5 further below its bar
   (t 1.7, 1.9 and 1.1 against 2.04). "Carried names only" is the right wording.
4. **Four data weaknesses are new.** None changes a verdict: (a) on market-shock afternoons the list is one bet
   counted 40 times (index funds and their leveraged / inverse / volatility twins); (b) the "leveraged fund" flag
   misses funds whose class is unknown (UVIX, FNGU, NVDX...), so the W5 fund check was weaker than it reads;
   (c) the Live packs take their universe from a file built on the session day itself (hour unknown; one session
   uses the next day's file); (d) BUILD.md printed one holdout count that is a target rate by a flag.
5. **Verdict I support: unchanged.** WHO = PROMISING, "carried names only". WHICH WAY = FAIL. TRADE = FAIL.

## 1. What I tried to break, and what happened

| # | attack | result |
|---|---|---|
| 1 | Rebuild from the raw packs, all 457, own code (own minute grid, own trailing windows that can only index a name's EARLIER rows, own lists, own beta, own hedge) | **Held.** Funnel equal to the row: 508,687 pass the floors, 1,846 break hold, 34,614 no 09:50 cover, 472,227 KH-04-eligible, 19,097 lost to the 12:00 rule, 453,130 rows. 0 rows on one side only. 0 mismatches on y, y_up, y_dn, y_pct, morning list, fresh, carried, whole-day list, side, valid exit, matching bins, hist_gap, entry minute. ATR14, ADV20, norms, prior close, 11:59 close, entry price, all 21 facts: largest relative gap 6e-15; beta 1e-10; hedged move 1e-11. (`skeptic_leak/01_rebuild_vs_builder.json`) |
| 2 | Percentile ranks | **176 of 9.5 million cells differ** (`pdv_pr` 166, `ladv_pr` 10): floating-point near-ties that swap two neighbours. No cell value moves. |
| 3 | Seam test of my own: bars starting at or after 12:00 removed from the raw pack, then reduced | **Held.** 25 sessions (8 DEV, 17 HOLDOUT, 5 on Live session bars, incl. 2026-06-09, both sides of the tier seam, the FOMC day 12-09, the last session), 24 columns known at 12:00, every pack symbol: 2,940,576 cells, **0 changed**, 0 names lost, 0 label or entry cells left. |
| 4 | Is the result a seam bounce (a bad 11:59 print is both a big feature and a big "move from 11:59")? | **No.** See section 3: label from 12:05 (+6.45), 12:00 point measured from the 12:00 open (+6.56), rows with a stale 11:59 reference removed (+6.76). The gain is also there for moves decided at 14:00 or later (+5.9). |
| 5 | Half-days and holed afternoons (a 13:00 close makes the target wrong) | **Clean.** The 6 excluded sessions inside the window are the only short ones (4 half-days: afternoon bars per minute fall to 59-75% of the session median; 2 short packs ending 12:02 and 10:43 ET). Every good session: SPY 390 bars; worst afternoon minute still 77% of the median (2025-04-09); at most 0.10% of eligible names have their last bar before 15:00; lowest share of names with a valid 12:01 entry and CLOSE exit 99.8%. 2026-07-02 is a full session in the data. 2026-12-24 never opened. |
| 6 | Clock: bar stamps, time zone, entries | **Clean.** All 457 packs: 0 bars outside 09:30-15:59 ET, 0 stamps off the minute, 0 duplicates (my own UTC-to-New-York arithmetic, both summer and winter offsets). Stamps are bar STARTS on both tiers (first 09:30, last 15:59). 0 entries before 12:01, 0 exits before 15:50. |
| 7 | Locked block | **Not read.** Earliest footer 2025-03-03 14:30 UTC on my pass; no `bars2y-2024-*` tag and no `1day` pack opened by any script of this run. |
| 8 | Holdout opened before the freeze? | **No sign of it.** Analysts A, B, C open only `*_dev` files (grep of every read). Frozen weights written 02:28:59 UTC, freeze commit 02:30:25, push 02:30:27, holdout tables written 02:30:32. The frozen weights equal my own fit on the 280 DEV sessions (largest gap 2e-5 on a weight, solver tolerance). I cannot prove the holdout run started after the push returned (5 seconds apart); the weights are DEV-only either way. |
| 9 | Builder printed outcomes? | **One small breach.** BUILD.md says no membership rate by a flag was computed, but `check_build.json` holds "hist_gap rows on the afternoon list: HOLDOUT 116" (of 2,281 = 5.1% against a 4.0% base). `hist_gap` is not a ranker fact and no later choice used it. The names-only overlap with the stored catalogue on holdout dates was registered. |
| 10 | Price basis | **Held.** All packs are split-adjusted as of their fetch date. 2-year packs were fetched 2026-11-16..19. Of the 56 Live packs, 33 were back-filled on or after 2026-11-16 and 23 were fetched on the session day about 17:30 ET, so a later split is NOT adjusted in those and only the 1.5x break screen protects them. Post-hoc cut P4 (no row with a 20%+ overnight jump in 15 sessions): A1 +6.71. |
| 11 | Tier seam 2026-10-06 | **Held.** Both tiers are SIP, split-adjusted. Median morning volume and volume ratios are continuous across the seam (`skeptic_leak/05_tier_seam_features.csv`: median 09:30-11:59 volume ratio 0.96 in the last 16 sessions of the 2-year tier, 0.93 in the first 20 Live sessions). A1 is +6.0 on the first 20 Live sessions (trailing windows reach across the seam) and +8.6 on the later 33. |
| 12 | Pack universe chosen with the future? | **Mostly not; two caveats.** 2-year packs: "point-in-time (last 20 sessions before the session)" from about 14,900 candidates (386 packs); the first 15 packs use "the first 20 post-block sessions 2025-03-03..03-28" = look-ahead in membership, warm-up only, never scored. Live packs: `universe.csv` of the session day (50), 1-2 days earlier (5), and **the NEXT day for 2026-10-06** (1 session). The build hour of that file is not in the pack and the `mcf-data` branch is not in this checkout, so "built before 12:00" is not proven for the 50. A name needs 20 prior daily bars to be eligible, so a name added because of today's move cannot enter E12 today; the risk is only names dropped. |
| 13 | Survivorship | **Bias real, not driving.** 2-year packs carry about 5 "inactive now" names each out of about 4,300: almost pure survivors of the November 2026 pull. The Live tier (no such filter) is higher on every WHO cell (A1 +7.67 against +6.06). One mild look-ahead remains: the $5 price floor is applied to prices split-adjusted at the pull date. Not quantified. |
| 14 | Could B1 be a false FAIL (sign or hedge chain broken)? | **No.** Same events, same controls, side taken from the realised 11:59-to-15:54 move (the future, on purpose): +0.279 ATR, day t 37 on the HOLDOUT (+0.326 on DEV). The chain sees an effect when there is one. |
| 15 | Fund flag behind W5 | **Weaker than it reads, still passes.** `lev` is false for every name missing from the class file (10.4% of HOLDOUT rows), and that group holds leveraged and volatility funds (UVIX, FNGU, NVDX, SKYD, GPIQ...). Stricter cut P10, class-known common stocks only: A1 +5.45 (t 9.4), A2 +3.07 (t 5.6). |
| 16 | One-bet days | **New weakness of the target.** See section 4. |

## 2. Primary numbers rebuilt from raw packs — published -> mine

Nothing changed. Mine = `skeptic_leak/02_cells_rebuilt.csv` (own rankers: logistic, L2, C = 1.0; own ranking,
recall, matcher, statistics). A cells in percentage points of recall@50, B1 in ATR. "w/o best" drops the highest
session. Carry t = Newey-West, 5 session lags.

| cell | block | n | sessions | avg published -> mine | levels | w/o best day | w/o top 2 | best-day share | day t | carry t |
|---|---|---|---|---|---|---|---|---|---|---|
| A1 12:00 − 09:50 ranker | DEV-score | 190,012 | 175 | +7.01 -> +7.014 | 30.65% vs 23.64% | +6.75 | +6.51 | 4% | 11.47 | 11.89 |
| A1 | HOLDOUT | 158,076 | 141 | +6.67 -> +6.667 | 27.56% vs 20.89% | +6.36 | +6.19 | 5% | 11.23 | 9.78 |
| A1 | HOLDOUT, 2-year history bars | 98,363 | 88 | +6.06 -> +6.064 | | +5.56 | +5.39 | 9% | 7.98 | 7.11 |
| A1 | HOLDOUT, Live session bars | 59,713 | 53 | +7.67 -> +7.667 | | +7.25 | +6.86 | 7% | 8.13 | 7.40 |
| A2 − morning range | DEV-score | 190,012 | 175 | +2.01 -> +2.007 | | +1.80 | +1.60 | 11% | 3.45 | 3.23 |
| A2 | HOLDOUT | 158,076 | 141 | +3.78 -> +3.780 | 27.56% vs 23.78% | +3.66 | +3.55 | 4% | 6.64 | 7.59 |
| A3 − clock-and-ATR | HOLDOUT | 158,076 | 141 | +19.99 -> +19.987 | | +19.71 | +19.49 | 2% | 20.78 | 13.80 |
| A4 % label | DEV-score | 190,012 | 175 | +1.30 -> +1.305 | | +1.22 | +1.14 | 7% | 3.02 | 2.70 |
| A4 % label | HOLDOUT | 158,076 | 141 | +1.13 -> +1.127 | | +0.98 | +0.87 | 14% | 2.22 | 2.26 |
| A5 fresh movers | DEV-score | 5,827 movers | 175 | +0.52 -> +0.522 | | +0.23 | +0.03 | 57% | 0.94 | 1.06 |
| A5 fresh movers | HOLDOUT | 4,962 movers | 141 | +1.31 -> +1.312 | 15.56% vs 14.25% | +0.84 | +0.76 | 36% | 2.02 | 1.95 |
| B1 direction, excess | DEV-score | 8,742 events | 175 | −0.0069 -> −0.0069 | | −0.0103 | −0.0120 | n/m | −0.89 | −0.92 |
| B1 direction, excess | HOLDOUT | 7,040 events | 141 | −0.0027 -> −0.0027 | | −0.0045 | −0.0061 | n/m | −0.42 | −0.51 |
| B1 | HOLDOUT, 2-year / Live | 4,395 / 2,645 | 88 / 53 | −0.0039 / −0.0007 -> same | | | | n/m | −0.46 / −0.07 | −0.58 / −0.08 |

- **Covered by this rebuild:** the raw-pack reduce of all 457 sessions, sessions and exclusions, eligibility,
  ATR14, ADV20, break hold, both coverage rules, the 21 facts and their percentiles, the three norms, the
  afternoon / morning / whole-day lists, the % label, fresh / carried, the 12:01 entry and CLOSE exit, beta, the
  SPY leg, the matched controls, the ranker fits. This closes the gap FROZEN.md left open ("recomputed from the
  builder's table, not from raw packs").
- **Not covered:** the trade-form R columns, the half-spread lookup, `ssr12`, the earnings and stored-catalogue
  rows (DA15, DA16), `y_net`, the $95M list, the 12:05 entry. Costs belong to the costs skeptic.

## 3. Post-hoc attacks (exploratory; counted; none can lift a verdict)

HOLDOUT, own rankers fitted on the 280 DEV sessions on the registered label; DEV-score values in brackets.
Rows where names are removed are re-ranked among the names left. File: `skeptic_leak/03_posthoc_cells.csv`.

| # | cut | n movers | avg (points) | w/o best day | w/o top 2 | best-day share | day t | carry t | DEV-score |
|---|---|---|---|---|---|---|---|---|---|
| — | A1 registered, for reference | 6,389 | +6.67 | +6.36 | +6.19 | 5% | 11.23 | 9.78 | +7.01 |
| P1 | A1, label from 12:05 (reference = the 12:04 close or later) | 6,403 | +6.45 | +6.13 | +5.97 | 6% | 11.00 | 9.56 | +6.79 |
| P1 | A2, same label | 6,403 | +3.68 | +3.57 | +3.46 | 4% | 6.54 | 7.64 | +2.03 |
| P1 | **A5, same label** | 4,974 | **+1.11** | +0.64 | +0.55 | 43% | **1.72** | **1.65** | +0.35 (t 0.62) |
| P2 | A1, the 12:00 point measured from the 12:00 open | 6,390 | +6.56 | +6.25 | +6.08 | 5% | 11.07 | 9.60 | +7.03 |
| P2 | A2 / **A5**, same label | 6,390 / 4,962 | +3.68 / **+1.21** | +3.57 / +0.74 | +3.47 / +0.65 | 4% / 39% | 6.45 / **1.86** | 7.51 / **1.77** | +2.01 / +0.50 |
| P3 | A1 over movers decided at 12:00 exactly (11% of movers; 65 sessions with 5 or more) | 703 | +8.55 | +7.81 | +7.30 | 10% | 3.76 | 3.83 | +14.26 |
| P3 | A1 over movers decided 12:05-13:55 (54%) | 3,463 | +6.18 | +5.85 | +5.62 | 6% | 7.91 | 8.37 | +6.56 |
| P3 | A1 over movers decided 14:00 or later (35%) | 2,223 | +5.91 | +5.64 | +5.38 | 5% | 6.52 | 6.30 | +4.88 |
| P3 | A2 over the same three groups | | +5.29 / +3.73 / +3.65 | +4.44 / +3.54 / +3.35 | +3.55 / +3.38 / +3.09 | 17% / 6% / 9% | 2.49 / 5.17 / 3.75 | 3.07 / 4.83 / 3.16 | +3.41 / +1.79 / +1.16 |
| P4 | A1 without rows with a 20%+ overnight jump in 15 sessions (3,792 rows, 132 movers out) | 6,257 | +6.71 | +6.40 | +6.23 | 5% | 11.06 | 9.53 | +7.24 |
| P5 | A1 without `hist_gap` rows (2,281 rows, 116 movers out) | 6,273 | +6.65 | +6.31 | +6.17 | 6% | 11.08 | 9.64 | +7.11 |
| P6 | A1, first 20 Live sessions / later 33 | | +6.05 / +8.65 | +5.36 / +8.01 | +4.78 / +7.39 | 16% / 10% | 4.79 / 6.69 | 7.42 / 5.88 | — |
| P6 | A2, first 20 Live sessions / later 33 | | +4.34 / +5.47 | +3.46 / +5.12 | +2.73 / +4.81 | 24% / 9% | 2.82 / 4.26 | 2.52 / 5.81 | — |
| P7 | A1 without stale 11:59 references (5,598 rows, 180 movers, 147 top-50 rows out) | 6,209 | +6.76 | +6.45 | +6.29 | 5% | 11.05 | 9.52 | +7.04 |
| P8 | B1 chain test with the FUTURE side (not a result) | 7,022 events | +0.279 ATR | +0.277 | +0.276 | 1% | 37.2 | 25.5 | +0.326 |
| P9 | A1 without names with fewer than 200 of 235 afternoon bars (uses the future; 9,074 rows, 198 movers out) | 6,191 | +6.64 | +6.33 | +6.17 | 5% | 11.06 | 9.60 | +7.16 |
| P10 | A1, class-known common stocks only (40,794 rows, 1,287 movers out) | 5,102 | +5.45 (30.30% vs 24.85%) | +5.30 | +5.15 | 4% | 9.42 | 10.26 | +6.55 |
| P10 | A2, same | 5,102 | +3.07 | +2.89 | +2.76 | 7% | 5.60 | 5.98 | +1.83 |
| P10 | **A5, same** | 3,984 | **+0.60** | +0.45 | +0.30 | 26% | **1.07** | **1.10** | +0.94 (t 1.59) |

Reading:
- **Seam.** 97% of the afternoon-list names are the same with the label started at 12:05, 99% with the 12:00
  open as the reference. Stale references are rarer among movers (2.8%) and in the top 50 (2.1%) than in the
  universe (3.5%). The headline is not a seam artefact.
- **Not only "moves already under way".** 11% of movers are decided at 12:00 itself; the gain over the 09:50
  ranker is +6.2 for moves decided 12:05-13:55 and +5.9 for moves decided at 14:00 or later.
- **Fresh names.** Every stricter reading lowers A5: +1.11 (t 1.72), +1.21 (t 1.86), stocks only +0.60 (t 1.07).
  W6 was a narrow miss on the registered label; it is not a hidden pass.
- **Data hygiene cuts** (price jumps, `hist_gap`, thin afternoons, stale references) move A1 by less than 0.1.

## 4. One-bet days (new)

The target ranks moves in ATR units among everything eligible, funds included. On a market-shock afternoon the
top 25 a side fills with index funds and their leveraged, inverse and volatility twins, which are one move.
- **2026-06-09** (the session HOLDOUT.md flagged as odd): SPY fell 2.4% by 11:59 and turned at about 12:55. Of
  the 42 afternoon movers, 90% are not common stocks: QQQ, QQQM, QLD, SQQQ, PSQ, QID, SPXL, SPXS, SPXU, SDS, SSO,
  UPRO, VTI, VUG, IWF, IVW, SPYG, VOOG, MGK, VIXY, VXX, UVXY, UVIX... 36 of them share ONE decision time (12:55).
  33 of the 42 were on the morning list too, which is why only 9 movers were fresh and why the morning range
  found 78.6%. That one session is 36% of A5's sum.
- **How often.** HOLDOUT: 20% of all movers are not class-known common stocks; on 8 of 141 sessions half or more
  are (2026-06-05, 06-09, 06-11, 06-17, 07-29, 09-16, 11-20, 11-25; three of them FOMC days). DEV-score: 27% and
  22 of 175 sessions.
- **Effect.** The headline survives without any fund (P10: +5.45, t 9.4). But "45 movers a session" overstates
  the number of separate moves, per-session recall on those days measures one bet, and the FOMC-day drop in
  recall is partly this. For the statistics skeptic: the day-clustered t already treats a session as one unit,
  so the t values are not inflated by it; the count of movers is.

## 5. Pack facts read from the files' own metadata (`skeptic_leak/04_pack_audit.csv`, `04_data_audit.json`)

| fact | value |
|---|---|
| packs read / good sessions | 457 / 451 (my session table equals the builder's: same `good`, same index) |
| feed, adjustment | SIP, split-adjusted, all 457 |
| 2-year packs fetched | 2026-11-16 23:08 .. 2026-11-19 23:56 ET |
| 2-year universe | point-in-time, prior 20 sessions (386 packs); first 15 packs from the first 20 post-block sessions (warm-up, unscored) |
| "inactive now" names in a 2-year pack | 5.3 on average (1 to 8) |
| Live universe | `universe.csv` built on the session day 50, 1-2 days before 5, the day AFTER 1 (2026-10-06) |
| Live packs fetched | 33 back-filled 2026-11-16 or later, 23 on the session day after the close |
| excluded sessions | 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27 (half-days), 2026-12-02 (last bar 12:02 ET), 2026-12-15 (last bar 10:43 ET) |

## 6. Verdict I support, and corrections

- **WHO = PROMISING, "carried names only"**: stands. A1 +6.67 points (27.56% vs 20.89%), w/o best day +6.36, w/o
  top 2 +6.19, best-day share 5%, day t 11.2, carry t 9.8; both tiers positive. W6 fails, more clearly than the
  published 2.02 suggests.
- **WHICH WAY = FAIL**: stands. −0.0027 ATR, day t −0.42; the chain test shows it is not a broken sign.
- **TRADE = FAIL ("no direction to trade")**: stands; nothing to rebuild.
- **Corrected numbers: none.** Wording corrections for the write-up:
  1. W5's "without leveraged / inverse funds +6.18" removes only funds known to the class file. Quote the
     stricter line beside it: common stocks only +5.45 (post-hoc).
  2. "12.3 of 45.3 movers a session" should carry the caveat that on about 6% of sessions (8 of 141) most movers
     are one index move.
  3. BUILD.md's "no membership rate by a flag" has one exception (the `hist_gap` count on the afternoon list).
  4. The Live tier is "no survivor filter", but its universe file is dated the session day and its build hour is
     unverified; 2026-10-06 uses the next day's file.

## 7. Post-hoc count

**10 post-hoc looks** (P1-P10; 50 rows printed over DEV-score and HOLDOUT), all labelled exploratory, none a
finalist. With the run's 52 this makes 62 configurations if the write-up counts skeptic looks. S0 (seam test)
and the rebuild are checks, not configurations. The 2026-06-09 inspection read names and decision times of one
session's list; no new statistic.

## 8. Follow-up areas this digging suggests (lane H; proposals only)

1. **De-cloned afternoon list (residual movers).** Rank the afternoon move AFTER removing beta x SPY (or keep one
   row per underlying), then ask who is on it. Why new: every Move Hunt list so far ranks raw ATR moves, and 20-27%
   of afternoon movers (most of the list on about 1 session in 15) are index clones; nobody has measured the
   who-moves edge on stock-specific moves only.
2. **Onset latency of fresh afternoon movers.** 77% of the afternoon 50 are fresh and the 12:00 state finds
   15% of them. Measure, per fresh mover, how many minutes after its move starts a plain volume-over-clock-norm
   trigger sees it and how much of the move is left then. Why new: a capture-rate measurement in event time, not
   a fixed-clock ranker (KH-04 / KH-05 / KM-08) and not a 14:00-15:30 rule setup.
3. **Dead-name backfill for the 2-year tier.** The 2-year packs hold about 5 inactive names each; fetch the
   delisted / renamed symbols of 2025-03..2026-10 (stored bars or GET only) and re-score the who-moves base rates
   with them. Why new: KH-04 found dead names repeat MORE often; no run has put the missing names back, so every
   2-year who-moves level is a survivor number of unknown sign.

## 9. Files

- Code: `code/skeptic_leak_01_reduce.py` (own raw-pack reduce, footer check first; `--seam` = packs cut at 11:59),
  `code/skeptic_leak_02_rebuild.py` (own universe, facts, lists, hedge), `code/skeptic_leak_03_compare_score.py`
  (against the builder; own scoring), `code/skeptic_leak_04_posthoc.py` (S0, P1-P10),
  `code/skeptic_leak_05_misc.py` (session and pack audit).
- Outputs: `skeptic_leak/01_rebuild_vs_builder.json`, `02_cells_rebuilt.csv`, `02_holdout_per_session_rebuilt.csv`,
  `02_frozen_weights_check.json`, `03_posthoc_cells.csv`, `03_posthoc_desc.json`, `04_data_audit.json`,
  `04_pack_audit.csv`, `05_tier_seam_features.csv`.
- Scratch: `/home/user/kh05-scratch/skl/red/*.json` (session facts; the per-symbol reduce files were deleted to
  stay under 4 GB: re-run step 1, about 4 minutes in 4 shards). Scratch total 3.4 GB.
- Not touched: REGISTRY.md, KNOWLEDGE.md, backlog, ledger, configs. No git add / commit / push by this step.
