Educational only — not financial advice

# KH-08 DISPATCH — move-rich days: can 09:50 facts forecast HOW MANY big moves a session will have? (dispatcher / dedup, run 2026-12-31-08 KH)

Research only. Nothing scored, 0 configurations tried, 0 Alpaca requests, 0 MarcoFlow requests, 0 bar downloads.
Written during market hours. The only outcome-side read: session and row COUNTS of the stored Live Move Hunt
catalogue (`research/bdi/moves/moves.csv`, locked dates filtered first). This stage commits this file only.

## Verdict in 9 lines

1. **PROCEED, narrowed. About 40% covered. Not a duplicate, but the plain version is close to one (about 55%).**
2. Already known (the 40%): the SIZE of the day is forecastable and its direction is not. SPY ATR% at 10:00 ranks the universe's absolute rest-of-day move at Spearman +0.23 (426 sessions, `research/bdi/regime1009`); a per-stock next-60-minute range forecast beats time-scaled ATR14 by 22% (KQ-01); one market-wide "how busy so far" number is worth 6.6% (KQ-01 skeptic 2).
3. Also closed: every USE of day size as a switch, sit-out or sizing dial (0 of 16, 0 of 74, 0 of 4). Rule 26. Not reopened.
4. **Never done:** a per-session COUNT of big single-stock moves as the target; a walk-forward forecast of it scored against "yesterday's count" and a 5-day mean; the Move Hunt definition (best 90-minute move, 09:50-anchored).
5. **Never done, and the real new part:** the count of STOCK-SPECIFIC movers (common stocks, index move taken out). The plain count is mostly "how wide is the market today", which rows 1-3 below already forecast.
6. **Trap found at dispatch:** the stored catalogue is the top 25 per side BY CONSTRUCTION (124 of 128 day-set-sides hold exactly 25 rows). "How many catalogue moves" is always 50. The target must be a threshold count over ALL eligible names, rebuilt from bars. The 25th move's size is what varies (KH-06: 0.87 vs 1.07 ATR by day type).
7. One number per session: 280 DEV / 141 HOLDOUT observations, not 472,227 rows. Small lifts cannot be seen (Part 6).
8. Honest prior: persistence (yesterday, 5-day mean) plus the first-20-minute count will take most of it; the 09:50 facts add a little on top. A clean "the count is forecastable to rank corr r, the stock-specific count is not" is a useful Move Hunt measurement (how much opportunity to expect), and nothing else.
9. Scratch from KH-04..06 is gone on this machine (`/home/user/kh0*-scratch` absent): the builder re-runs the KH-04 reduce (about 6-8 minutes, GitHub release assets, no Alpaca).

## Part 1 — What was searched

| place | search words | hits on the mechanism |
|---|---|---|
| `research/kestrel/REGISTRY.md` (all rows) | move-rich, count, busy, day type, breadth, regime, shock, quiet, market-wide, day size | P19, P28, P46, G02 (done / guardrail); KH-08 itself; open neighbours KQ-17, KQ-24, KQ-27 (Q lane), KH-24 |
| `research/kestrel/KNOWLEDGE.md` | same + dispersion, stale level, HAR | lines 103-117, 223, 229-230, 264-269, 363-373, 470-479, 616 (open question 5 = this row) |
| `research/explorer/TOPICS.md`, `INDICATORS.md` | same | B14 (done FAIL), B18 (done FAIL), A15 (done FAIL); open and THEIRS: **B68** (does the day's range show itself early), B46, B56; I8 (claimed), I11, I17 |
| `research/backlog.jsonl` (1,319 lines, titles) | move-rich, busy, dispersion, day type, quiet day, breadth, volatility day | 37 titles read; nearest: `bdi-rg-vol-regime-sizing` (idea), `sw-w4-book-volsize` (parked), `guild-1109-qp1-quiet-day-label` (parked), `qr1-1104-opening-range-trend-day-flag` (parked), `regsw-1111-phase1-fails`. All are gates or sizing rules; 0 forecast a count |
| `research/` folders + NOTES / REPORT headlines | daytype, breadth, movehunt, regime, compass, shock, flat | Part 2 |
| `research/bdi/moves/` | moves.py, precursors.py | name-level quintile lifts; no per-session aggregate anywhere |

## Part 2 — Dedup table

| # | Prior work (file) | What it did | Numbers | Covers | Not covered |
|---|---|---|---|---|---|
| 1 | `research/bdi/regime1009/NOTES.md` (2-year history, lab frames, 426 sessions, 32 signal configs, descriptive) | 5 magnitude facts at 10:00 / 10:30 against the universe MEDIAN absolute rest-of-day move | SPY ATR% +0.227 / +0.217 (p < 0.001); SPY opening range +0.097 / +0.125; median volume ratio +0.136 / +0.001; gap dispersion +0.094 / +0.113; from-open dispersion +0.077 / +0.071 | "Day size is predictable from volatility level, opening range, volume": yes | Target is the median stock's close-to-close drift (the tide), not a count of big moves; no walk-forward, no persistence baseline, 10:00 not 09:50 |
| 2 | KQ-01 `research/kestrel/runs/2026-12-27-KQ-vol-forecast/NOTES.md`, `SKEPTIC_1.md`, `SKEPTIC_2.md` | Per-stock next-60-minute range forecast, QLIKE | HAR blend 22.25% better than time-scaled ATR14 (115 locked sessions, gate t 9.3, best day 3.3%); only 2.4% over "ATR14 + own hour + opening range" at 09:50; market-wide number 6.6%; fitted level stale: realised / forecast 0.82 on the holdout | How far EACH name travels, incl. a market-wide level | Never summed to a per-day count; 60 minutes, not the best 90-minute move of the day; per-name loss, not a day-level one |
| 3 | `research/guild/1109/NOTES.md` QP1 (4 configs) | Quiet-day label at 10:00 from sector dispersion, VXX, SPY open-crosses | +15-point lift, 0 pass as a rule; "low sector dispersion = smaller day" | A binary quiet label | A label for a dial, not a count forecast; lineage closed as a rule |
| 4 | `research/swarm1010/w4_exits_sizing/NOTES.md` Z1-Z8; `research/regime_switch` (0 of 74); `daytype_1127` (24 configs FAIL); `breadth_1125` (0 of 12 + 2); `breadthgate_1127`; `compass2_1216` | Day facts as gates, sit-outs, sizing, index trades | 0 of 16 sizing / sit-out; 0 of 74 switches; every breadth gate FIT lift of +9 to +16 points gone out of sample | Every rule-26 USE: closed | Not about counts; direction or R only |
| 5 | Explorer B14 flat days, B18 shock weeks, A15 day-type coverage (`research/explorer/2026-12-26-B-flat-days`, `2026-12-27-B-shock-weeks`, `2026-12-27-A-daytype-coverage`) | Trades on quiet tapes / in shock spells; kinds of day a setup saw | +0.2 / +0.8 / −0.4 bp vs 9 bp cost; 0 of 7 in 26 shock spells; "could not show the kind of day changes results" | Shock spell defined from prior-day SPY range (a ready fact) | No count of moves; all scored trades |
| 6 | `research/movehunt_1127/REPORT.md`, `movehunt_1209`, KH-04, KH-05, KH-06 | WHO moves (name level) | 23-28% of the day's 50 in a 50-name list; KH-05: on 8 of 141 holdout sessions half or more of the movers are index-fund clones; KH-06: the 25th down move is 0.87 ATR on up days vs 1.07 on down days | All the tooling; proof that the cutoff varies by day; the fund-clone warning | The list has a FIXED length: none of them counts |
| 7 | Open rows that stay with their owners: **B68** (Explorer-B: first 20 minutes foretell today's range, and do entries reach further per unit of cost), **KQ-17** (level of a fitted range forecast, market-wide activity), **KQ-24** (yesterday's signed return as a SPY / single-stock range input), **KQ-27** (option positioning and SPY day range), KH-24 (who-moves on a list without index clones) | not run | — | — | KH-08 must not answer them (Part 3 fences) |

**Overlap by part.**
- "Is day size forecastable at all, from what?": about 80% known (rows 1-3). Yes: level, opening range, volume.
- Plain count of names over a fixed bar (ATR or %): about 55% covered. It is a monotone restatement of the market-wide range level; new only in the target shape, the walk-forward scoring and the naive baselines.
- Count of stock-specific movers (common stocks, beta x SPY removed): 0%.
- Calibration ("forecast 60, got 58") and richest-fifth precision vs base: 0%.
- Uses as a switch / sizing / cap: 100% closed, not reopened.
- **Total about 40%. Verdict: PROCEED**, with the stock-specific count carried as a co-primary so the study cannot end as "KQ-01 again in different units".

## Part 3 — Rule-26 fence (what KH-08 must not become)

| must NOT be | how it is kept a measurement |
|---|---|
| A day-type on/off switch (G02; 0 of 74) | The output is a number per session (expected count) and its error. No threshold on it is tied to trading, entries or any setup. No "rich day / poor day" label is proposed |
| A sizing tilt (0 of 16, `sw-w4-book-volsize`) | No R of any book or setup is cut by the forecast. No "risk more when rich" table |
| A daily trade cap or sit-out | No table of Live trades, slots or caps by forecast bucket |
| A live per-setup filter from a short sample (STOP2) | No setup-level result at all. Live journals are not read |
| A direction call | Up-count and down-count are description only. "More up-movers than down-movers" is the tide: KQ-14's. Facts are sign-free or absolute values, except yesterday's signed SPY return as a BASELINE input (KQ-05 lesson) |
| B68 / KQ-17 / KQ-24 / KQ-27 / KH-24 | No per-entry reach per unit of cost; no QLIKE level work on a per-name forecast; no SPY-range forecast as a result; no option data; no who-moves recall on the clone-free list |

Allowed use, stated once in NOTES: "expected opportunity today" as a line in a report (Move Hunt capture is read
against how many moves there were). Anything beyond a report line is the owner's and is ask-first.
The one R number allowed: a "cost-cleared" count (move in R minus `mcf.costs` LR8 round trip, 1R = 0.25 ATR14), a
label on bars, never a trade result.

## Part 4 — Data inventory

**Big-move definition (Move Hunt v1, `research/bdi/moves/moves.py` docstring; `docs/BDI_CHARTER.md` lines 12-18).**
Liquid names (ADV >= $95M daily and `universe_ok`); decision points = every 5-minute close 09:35..15:00; move = decision
close to the best high / low of the next 90 minutes, capped 15:55, in daily-ATR units; best decision point per
symbol-side; **catalogue = top 25 long + top 25 short**. No absolute "big" bar exists in the charter: KH-08 must set one.

| source | label | sessions | use |
|---|---|---|---|
| `research/bdi/moves/moves.csv` | Live Move Hunt catalogue | 64 (sets: all 22, tradable 23, lite-1m 17 + 1 half-day, lite-5m 1; 2026-10-29..12-30) | NOT a count source (fixed 25 per side; decision points from 09:35). Overlap check of names only, sessions to 12-23 |
| GitHub release packs `bars2y-2025-03`..`bars2y-2026-10` (repo release assets) | 2-year history bars | 368 good (to 2026-10-05) | the count, rebuilt |
| release packs `bars-2026-10`..`bars-2026-12` | Live session bars | 53 good (2026-10-06..12-23) | the count, rebuilt; the true daily universe |

- **Rebuild (cheap):** `research/kestrel/runs/2026-12-30-KH-repeat-movers/code/build_kh04.py` (`list`, `reduce` in 4 shards, `assemble`; 6 + 1 minutes, 2.2 GB) gives `universe.parquet`: one row per eligible name-session (472,227; eligible = prior close >= $5, ATR14 / close >= 1%, minute-summed ADV20 >= $75M = the catalogue's $95M daily floor; median 1,038 names DEV / 1,163 HOLDOUT). It already holds **`mv_u_atr`, `mv_d_atr`, `pmv_u`, `pmv_d` = each name's best 90-minute move from a decision point at or after 09:50**, for EVERY eligible name, plus `mv_up_k`, `mv_dn_k` for lags 1-5. A per-session count is one `groupby`. `build_kh05.py` `cat_raw(m_start, m_end, cap, ...)` re-anchors. Pack listing / download: `research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/code/build_kh03.py`. Session table ready in git: `research/kestrel/runs/2026-12-31-KH-down-moves-up-days/build/sessions.csv` (457 rows; `spy_ret_950`, `S950`, `br950_share` for all good sessions; `expost_*` filled for DEV only).
- **Split (reuse, same as KH-04 / 05 / 06):** warm-up 2025-03-03..04-04 (25); **DEV 2025-04-07..2026-05-21 = 280** (fit 100: 04-07..2025-08-29; inner purge 5; score 175: 2025-09-09..2026-05-21); purge 2026-05-22..05-29 (5); **HOLDOUT 2026-06-01..2026-12-23 = 141** (88 2-year tier + 53 Live tier). Not good: half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27; short packs 2026-12-02, 2026-12-15. Sessions from 2026-12-28 are reserved for forward re-scores (KH-11, 14, 17, 21, 22; KQ-17): do not open them. The moves.csv rows of 12-28..12-30 are not read.
- **Locked block 2024-11-01..2025-02-28:** never read. No `bars2y-2024-*` tag is listed; the earliest bar is 2025-03-03. `1day` packs before 2025-05-20 reach into the block: do not open (KNOWLEDGE line 520). Day-level lags (5-day, 20-day means of the count) therefore start inside the warm-up and are short until late April 2025.
- Scratch for this run: `research/kestrel/runs/2026-12-31-KH-move-rich-days/scratch/` (untracked, under 2 GB: keep the reduced packs, delete raw packs after the reduce).

**Facts known at 09:50 (bars to the 09:49 close, prior sessions, the calendar).**

| fact | where | cost |
|---|---|---|
| Yesterday's count; 5- and 20-session mean count | lagged target (`mv_up_k`, `mv_dn_k`, or the day table itself) | free |
| First-20-minute count: names with 09:30-09:49 range >= a fixed ATR bar; mean / median `or20` | `or20`, `hi20`, `lo20` in the KH-04 reduce | free |
| Opening volume vs norm: median `rvol20`, share of names >= 2x | `rvol20` | free |
| Gap count and gap dispersion: names with abs gap >= 3% / 5%, cross-sectional sd of `gap` | `gap` (open vs prior close; there are no pre-market bars in the packs) | free |
| SPY and QQQ: gap, 09:30-09:49 return (absolute), 09:30-09:49 range in ATR, ATR14 %, prior-day true range, 5-day range, yesterday's signed return | `sessions.csv` `spy_ret_950`; the `spy/` reduce; QQQ from the same packs | free / small add |
| Volatility-fund proxy: VIXY / UVXY / VXX gap and first-20-minute move (absolute) | ordinary tickers in the packs: presence per session to be counted by the builder; fallback = SPY ATR% (regime1009 S13) | small add |
| Breadth at 09:50 as distance from 50% (one-sidedness) | `br950_share` | free |
| Dispersion at 09:50: cross-sectional sd of `fo20` | reduce | free |
| Earnings load: names reporting since the prior close | `research/earnings_cal_1222/earnings_calendar.csv` (7,750 events, **2026-04-29..12-22 only** = about 16 DEV-score sessions + the HOLDOUT; stamps back-filled before 2026-10-18; 82.5% of dates found). Whole-window stand-in known in advance: week of the quarter (reporting weeks 3-6) | free |
| Day of week, month-end, monthly option expiry Friday | calendar arithmetic | free |
| FOMC decision days | fixed list `research/regime_switch/base.py:15` (= KH-05 `fomc`; about 14 sessions in the window) | free |
| CPI / payrolls days | **no dated list in the repo** (grep: only setup modules). A fixed public list must be typed into PREREG, or left out | manual |
| Day after a half-day / holiday | `sessions.csv` | free |
| News count before 09:50 | Alpaca news from 2026-04-29 (KH-06 `news_all.parquet`, scratch lost). A re-pull is 2,697 requests: NOT during market hours. Recommend: leave out | skip |

## Part 5 — Proposed targets and baselines (for PREREG; nothing below is fitted yet)

Decision time 09:50. A name counts once (either side). Moves decided before 09:50 never count: decision points
09:50..15:00 only (`mv_u_atr`, `mv_d_atr`). Count is shown as a share of that session's eligible names too, because
the universe grows (median 1,038 to 1,163).

| target | definition | why |
|---|---|---|
| **T1 (primary)** N_atr | names with max(`mv_u_atr`, `mv_d_atr`) >= X1, where **X1 is fixed on DEV-fit alone so that the median fit session has 50 such names** (the catalogue's size; expected near 1 ATR) | "How many names clear the usual catalogue bar today". In ATR14 units it measures today against the last 14 days |
| **T2 (co-primary)** N_own | T1 on common stocks only (`common`, no funds / leveraged), move measured after taking out beta x SPY over the same minutes (`beta` in the reduce; one extra pass of `cat_raw` on residual prices), own threshold set the same way | The new part: stock-specific opportunity, not one index bet counted 400 times |
| T3 N_pct | names with best % move >= X3 (same fit-median-50 rule; `pmv_u`, `pmv_d`) | Stale-ATR check: the % count carries the volatility level and will look far more predictable. Never the headline |
| T4 N_cost | names whose move is >= 2R after the LR8 round trip (1R = 0.25 ATR14, `mcf.costs`) | "Moves that pay their toll" (bar label, not a trade) |
| description | up-count and down-count; T1 at 1.5x and 2x the bar; the 25th-ranked move size per side | no forecast |

**Naive baselines (walk-forward, log count):** B0 trailing 60-session median; **B1 yesterday's count**; **B2 5-day
mean**; B3 HAR on the count (1 / 5 / 20 sessions); **B4 first-20-minute count scaled** by its trailing 60-session
ratio to the day count; **B5 = B3 + B4 + yesterday's SPY range and signed return** (the hard baseline; KQ-05: both
belong in every day-size baseline). **Model M** = B5 + the 09:50 fact groups of Part 4 (ridge / Poisson, no learner
search). Primary cell: M against B5 and M against B2 on T1 and T2, HOLDOUT, scored once from one script.

**Score, per session:** drop in Poisson deviance (and absolute error of the log count) vs the baseline; rank
correlation of forecast and count; share of the richest fifth of sessions that the forecast put in its top fifth
(precision vs the 20% base); calibration slope. Every lift with: value w/o best day, w/o top 2 days, best-day
share, and the day t (each session is one observation, so day t = t of the per-session loss difference, with a
Newey-West lag stated because counts cluster; also the session bootstrap).
Mechanism (falsifiable): volatility clusters and news arrives in batches (reporting weeks, macro days), and the first
20 minutes reveal how much of the list is "in play". Falsified for T1 if M does not beat B5; falsified for the new
part if nothing beats B2 on T2.

## Part 6 — Traps

- **Fixed-length list** (verdict line 6): never count rows of `moves.csv` or of a top-25 list.
- **One observation per session.** HOLDOUT n = 141: a rank correlation under about 0.21 cannot clear a 2.5 bar (0.17 at 2.0). Fit block = 100 sessions. Quote the minimum detectable effect with the verdict (KQ-06 tool; not on this branch: `mcf/analytics/madj.py` is absent here, use the formula).
- **Shock week 2025-04-07..04-11 is the first 5 sessions of DEV-fit** (`shock` flag): it will own any day-level fit. Fit with and without it; read slopes w/o the top 2 sessions and leverage-robust (KQ-23 lesson).
- **Stale level:** the HOLDOUT was quieter than DEV (KQ-01: realised / forecast 0.82). A frozen intercept will over-forecast; baselines B0-B3 use trailing levels, so M must be compared with a fresh-level baseline, never a frozen-constant one.
- **Units decide the answer.** The % count (T3) is persistent by construction; the ATR count (T1) is partly self-normalised (ATR14 already holds the last 14 days). Report both, never mix.
- **Serial correlation** inflates a plain t on a persistent series: beating B1 / B2 is the test, not a nonzero slope.
- **Index clones:** on wide-market days leveraged and inverse funds fill the list (KH-05: 8 of 141 sessions). T2 exists for this. `kind` / `lev_inv` are a December 2026 snapshot (13.8% of rows unclassified).
- **Tier seam 2026-10-06:** universe 4,300 to 5,200 names, price basis break (BITO, QID, RWM, SNDK held out 15 sessions), 2-year tier survivor-biased (1.5% of early names vanish). Show the HOLDOUT by tier (88 / 53).
- **`hist_gap` names** (1.2% of rows, non-consecutive ATR14): count with and without.
- **Window end:** the 90-minute window is capped 15:55 and needs >= 5 bars; half-days and short packs are out. FOMC days (14:00) put many moves after the last useful entry: flag them, do not drop them.
- **Holdout re-use:** these 141 sessions were scored once each by KH-04, KH-05 and KH-06 on name-level targets and by KQ-01 (2026-07-09..12-23) on range. No per-session count has been read, but the block's character (quiet, one crash-free stretch) is known. Say so; a pass here needs a forward re-score on sessions from 2026-12-28.
- **Earnings fact covers one block only** (from 2026-04-29) and its stamps are back-filled before 2026-10-18: use it as a HOLDOUT-only named add-on, with the week-of-quarter stand-in as the registered fact.
- **Ex-post day types are selection** (KNOWLEDGE 475): no split of the count by how the day ended as a "finding".
- REGISTRY.md, KNOWLEDGE.md, the backlog, the ledger and every config were not touched by this stage.
