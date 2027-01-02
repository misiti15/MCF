Educational only — not financial advice

# I16 pre-registration: prior-day high / low and round-number distance (Indicator Explorer, 2027-01-02)

**Question.** Does a stock's position against yesterday's high, low and close, and against round prices (whole dollars, nickels, dimes), help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups?
**Report only.** No order, setup, exit, gate, filter or Hunch change follows from this run (owner stop list, rule 26).
Protocol: `../INDICATORS.md`. **Method = I1's plan** (`../ind-vwap/PREREG.md`) in its newest form (`../ind-bb/PREREG.md`, including its "Critic review" clarifications 1-8, adopted here): same rows, label, folds, models, settings, statistics and verdict rule, so results compare. Only what differs is written here. Written before any reading was compared with any outcome: the writer read no label, forward return or R.

## Known before writing (not blind)
- **I1 (VWAP) result:** verdict WEAK. Best of 15 readings +0.0052% (a fresh VWAP cross, a fade that was gone after the next bar's first minute); 13 extra readings on top of a v2-like model -0.0082%; the last bar's own move alone +0.0624%. A level "break" or "touch" here is built the same way as I1's cross and touch, so a standalone pass may again be last-bar reversal / bid-ask bounce: the last-bar control and the first-minute check are in from the start.
- **I1's limit on cents:** the bars are split-adjusted. For a name that split after a bar's date, the adjusted price is not the price that traded, so the cents grid is shifted. This hits `d05`, `d10`, `d100`, `on_round` (v2's own) and `rn_atr`, `rn_side`, `rn_cross` (new): **all seven are computed on split-adjusted prices.** Listed as a limit; one sensitivity is planned (T1 below). Prior-day readings are ratios or ATR-scaled inside one consistently adjusted series, so a split does not move them.
- **Hunch already has six level inputs:** `pdh`, `pdl` (Hunch v1 inputs, read by v2's context half) and `d05`, `d10`, `d100`, `on_round` (v2's micro half). Checked in the code: `mcf/hunch/data.py` (`FEATURES`), `mcf/hunch/v2.py` (`MICRO`, `CTX_FEATURES = D.ALL_FEATURES + ...`); `build.py` asserts it. v2 also reads `tick_bp`, `tick_sig`, `tick_atr`, `log_price` (price level, not distance to a level: not removed in NOLEV, belongs to I20) and `gap`, `fo` (together close to `pdc_atr`).
- **In the setup code** (definitions only): `dist_pdh_atr` = (prior-day high - close) / daily ATR, `dist_pdl_atr` = (close - prior-day low) / daily ATR, both positive inside yesterday's range; `dist_round_atr` = distance to the nearest round price / daily ATR, where the step is $5 at $100 and up, $1 from $20, $0.50 below (`mcf/research/setup_lab.py` `extra_features`, on 5-minute closes). Live overwrites the first two with the DAILY-bar prior high / low (`mcf/strategies/setups.py`; `mcf/data/priors.py`). Daily ATR = plain mean of the true range of the 14 daily bars before today (`mcf/features.py` `atr`). They are Setup Generator state choices (`mcf/research/generator/spec.py`), and `dist_pdl_atr` / `dist_pdh_atr` lines exist in several account configs (lines counted, no outcome looked at).
- Results of the other Explorer runs (I2-I15) were not read by the writer. These dates were used in earlier Hunch work, and the 200 names were picked on late-2026 liquidity. Only the live v2 guesses from 12-10 on are truly new, and earlier Explorer runs have scored those too.

## Data
As ind-bb: 1-min SIP bars 2025-03-03..2026-12-31 (split-adjusted; after the locked block, which is never read), Hunch's 200 names, built through Hunch's own code (`code/build.py`). Folds: test months 2025-09..2026-12, fit on up to 240 sessions strictly before the month. **16 full months** (the 75% and 60% bars are 12 and 10 of 16).
Prior-day levels come from the prior session's RTH 1-min bars of the same series (Hunch's 3-min bars: high = highest high, low = lowest low, close = last close). The first pack session has a prior session because every chunk is built with 24 warm-up sessions (the daily ATR needs 15).

## The 15 readings (at bar b's close, bars <= b and earlier sessions only; `code/pdlib.py`, fixed)
PDH / PDL / PDC = prior session's RTH high / low / close. ATR = Hunch's 3-min ATR (Wilder 14). Daily ATR = mean true range of the 14 sessions before today (the code's form, here from RTH bars).
| Reading | What it is |
|---|---|
| `pdh` | Hunch's own: (close - PDH) / ATR, capped at +-20 |
| `pdl` | Hunch's own: (close - PDL) / ATR, capped at +-20 |
| `d05` | v2's own: cents to the nearest nickel (0, 1, 2); **category** |
| `d10` | v2's own: cents to the nearest dime (0..5); **category** |
| `d100` | v2's own: cents to the nearest whole dollar (0..50) |
| `on_round` | v2's own: price ends in .00 or .50 (1 / 0); **category** |
| `pd_pos` | new: position in yesterday's range, (close - PDL) / (PDH - PDL); 0 = at the low, 1 = at the high; capped at -5 / +6 |
| `pdc_atr` | new: (close - PDC) / ATR, capped at +-20 (Hunch's own cap) |
| `pd_near` | new: distance to the nearer of PDH / PDL in ATR, unsigned, capped at 20 |
| `pd_zone` | new, **category**: close above PDH (+2) / upper half of yesterday's range (+1; the middle counts as upper) / lower half (-1) / below PDL (-2) |
| `pd_break` | new, **category**: +1 = close is above PDH and at least one of the 3 closes before was not (a break at most 3 bars old); -1 = the same below PDL; +2 / -2 = close is back inside the range after a close above PDH / below PDL one or two bars ago (failed break; the most recent close beyond decides the sign); else 0. Same session only |
| `pd_touch` | new, **category**: +1 = bar's high reached PDH (>=) but it closed below; -1 = low reached PDL (<=) but it closed above; else 0 (both at once = 0) |
| `rn_atr` | new: the code's `dist_round_atr` rule on Hunch's 3-min close: distance to the nearest round price (step $5 at >= $100, $1 at >= $20, $0.50 below) / daily ATR; capped at 5 |
| `rn_side` | new: signed cents from the nearest whole dollar, -49..+50 (+ = just above a dollar; `d100` is its size) |
| `rn_cross` | new, **category**: this close is in a higher whole-dollar bracket than the previous close (+1), lower (-1), same (0); same session |

**Changed against the starting list, because the code forces it (no outcome read):**
- `d05`, `d10`, `on_round` are scored as categories. `ielib.Bin1` cuts 20 quantile bins; for a rare yes / no input every cut falls on 0 and both values land in one cell, so the reading could not be scored at all. As categories each value is its own cell. (`d100` has 51 values and stays on quantile bins.)
- `rn_atr` divides by the DAILY ATR, as the code's `dist_round_atr` does, not by the 3-min ATR; the daily ATR is rebuilt from RTH sessions (the live code uses daily bars).
- `pd_break` "first close beyond" is fixed as: beyond now, and not beyond on at least one of the previous 3 closes (so the break bar is b, b-1 or b-2). Needs 3 earlier bars of the session (always there on guessable bars).
- `rn_side` runs -49..+50 (a price ending in .50 is +50), not -50..+50.

Not 15 independent ideas (`d100` = |`rn_side`|; `pd_zone`, `pd_break`, `pd_touch`, `pd_near`, `pd_pos` are all functions of the same two levels); Holm and the queue bar treat them as 15 (the strict side). Missing = its own cell in `Bin1`, the mean in logistic parts.

## T1. Each reading alone
ind-bb's T1 unchanged (`ielib.Bin1`, 20 bins, k = 2000; categories for the seven marked). Holm across 15; **queue bar t >= 3.73**.
Controls (counted): `ret1` alone, per-ticker base rate, and **after-last-bar** for all 15 (5 `ret1` quintiles x the reading's bins, same shrinkage, against `ret1` alone).
Bounce check for all 15 (first-minute label). Every reading is also printed on **rows where the reading exists**; a Holm or queue-bar pass counts only if it holds there too. Splits (no verdict): 5 time buckets, hindsight SPY day type.
**Split sensitivity (described, no verdict, counted):** the seven cents / round-price readings (`d05`, `d10`, `d100`, `on_round`, `rn_atr`, `rn_side`, `rn_cross`) refitted and scored on the names with **no split (forward or reverse) with an ex-date on or after 2025-03-01** only. The list of split names comes from the corporate-actions GET (fallback: raw against adjusted daily bars), is written to a file with its count before any scoring, and the number of names and rows kept is printed. If no split list can be had: "not run", with the reason.

## T2. On top of Hunch v2
I1's v2-like model per month (1.0M training rows, seed 0, same settings).
| Version | Inputs |
|---|---|
| FULL | as v2 |
| NOLEV | FULL minus v2's six level inputs: `pdh`, `pdl` (context half), `d05`, `d10`, `d100`, `on_round` (micro half) |
| PLUS | FULL + the 9 new readings in both halves |
| PLACEBO | FULL + 9 scrambled columns (ind-bb form: seed 0; one random permutation of the pack's sessions per name, the same permutation for all 9 columns of that name; values move by bar number; drawn once before any fit) |
- **Primary: paired Brier skill of PLUS over FULL and of FULL over NOLEV**, 95% CI (verdict), 97.5% CI printed. PLUS over PLACEBO is printed next to PLUS over FULL; if PLUS beats FULL but not PLACEBO the verdict line says "not told apart from scrambled columns".
- **Bounce versions** (FULL, NOLEV, PLUS on the first-minute label) are run **only if** a primary comparison has its CI above 0. Not run = counted as planned-conditional, stated.
- **Forward check, once, no verdict weight:** logit(PLUS) - logit(FULL) from the December fold added to the logit of the real live `p_v2`, against `p_v2` itself (`origin/mcf-data-hunch` guesses 2026-12-10..12-31, backfill rows out). Standard error printed first.

## T3. In setups
I1's T3 unchanged in method (as ind-bb). Readings at entry, **in daily-ATR terms as the setups read them**: prior-day high / low and the 14-day ATR from the daily bars before the session (the live code's `prev_high`, `prev_low`, `atr`; GET outside market hours; symbol-days changed by a later split dropped and counted), close = the last complete 5-minute bar at the signal minute (09:30 grid). One form only; if the daily pull fails, the prior session's RTH 1-min bars are used instead and labelled so; a second form would be [added] and counted.
- **Primary 1, room ahead:** long -> `dist_pdh_atr` = (PDH - close) / daily ATR; short -> `dist_pdl_atr` = (close - PDL) / daily ATR. Positive = the level ahead of the trade has not been reached; negative = the entry is already beyond it.
- **Primary 2, `pd_pos` side-signed:** x = side x (`pd_pos` - 0.5), so + = the entry sits in the half of yesterday's range the trade points to (or beyond it).
- **Described:** `dist_round_atr` (unsigned; the code's step rule), `pd_zone` (mean R per zone, zones turned to the trade's side: beyond the level ahead / near half / far half / beyond the level behind).
- **USES** = an entry condition that really runs reads a prior-day level or a round-number distance (`dist_pdh_atr`, `dist_pdl_atr`, `dist_round_atr`, `prev_high` / `prev_low`, or an equivalent); list written to a file before any R is loaded. Market-only use (e.g. SPY's prior-day range as day context) is listed and counted as NOT. Everything else NOT; unreadable = unknown. Exits do not count.
- Live primary = 4 tests (2 readings x USES / NOT), Holm; slope in R per within-setup sd, day-clustered, with the value without the best day and without the top 2 days, best-minus-worst third, and the within same side-and-5-min-bar control. LR8 costs. If USES has fewer than 500 trades or 15 sessions, its rows are shown as "too thin" and the Live family is the 2 NOT tests.
- **Live**, **Live Graveyard** and the **2-year screen** are separate tables, never pooled. Screen = A14's method as in I1 / I12 (`../ind-micro/code/t3_screen_*.py`), months 2026-01..03, 2026-08, 2026-09-01..15, screen costs; fallback: the 200 Hunch names only; then "not run" with the reason.
- Rule changes inside the Live window are printed with every Live figure (from `research/ledger.jsonl`).

## T4. Stability
Months: Brier skill per calendar month for the 15 readings and both T2 primaries; share of the 16 full months positive. Horizon: the 15 readings refitted on "close h bars later > this close", h = 2, 3, and bar 2 alone / bar 3 alone for any reading that passes Holm in T1.

## Verdict rule (fixed; I1's, NOLEV in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOLEV; all conditions for the same one of the two, and the verdict line names which one carried it. FULL over NOLEV alone says v2's existing six level inputs matter; it is not evidence that the 9 new readings add anything.
- **STRONG** = at least one reading passes the queue bar in T1 (t >= 3.73), **and** incremental Brier skill with its 95% CI above 0 and at least 0.02%, positive in >= 12 of 16 months, and it survives the bounce check (first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 10 of 16 months positive, but smaller, or partly bounce (first-minute skill above 0, CI not), or otherwise short of STRONG. First-minute skill <= 0 = all bounce: cannot be USEFUL.
- **WEAK** = standalone only (at least one reading passes Holm in T1). **NONE** = neither.
- **Mandatory label:** a Holm pass whose after-last-bar CI is not above 0, or whose first-minute skill is <= 0, is reported as "WEAK (last-bar echo / bounce)" next to the reading's name. The verdict word does not change.
- Queue bar and Holm are on the next-bar label, Brier skill, positive side only, t from `ielib.skill` (day-clustered). If log-loss has the opposite sign to Brier, STRONG becomes USEFUL. T3, controls, placebo, splits, the split sensitivity and the forward check are printed next to the verdict and never raise it.

## Planned configurations
| Test | Always | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 2 controls + 15 after-last-bar + 15 bounce + 7 split-sensitivity refits | | 54 |
| T2 | 4 versions + 1 forward | 3 bounce | 5 to 8 |
| T3 | 4 readings x 2 groups x (Live, Graveyard, screen) | | 24 |
| T4 | 15 x 2 horizons | up to 15 x 2 single-bar | 30 to 60 |
| **Total** | **113** | **33** | **113 to 146** |
Splits, monthly tables, "rows where the reading exists" and companion metrics of one fit are not extra configurations. Dropped or failed ones are still counted. Anything outside this plan is marked [added] and counted. Skeptic checks are counted separately.

## Limits (stated now)
- Cents / round-price readings are on split-adjusted prices (see above); the sensitivity describes it, it does not repair it.
- Hunch's prior-day levels are RTH-only and from 1-min SIP bars; the live setups read the daily bar. T1 / T2 / T4 use the first, T3 the second.
- `pdh`, `pdl`, `pdc_atr`, `pd_near` are capped at 20 ATR; on big-move days some bars sit at the cap (seen in the selftest ranges, inputs only).
- Float16 storage rounds the stored readings (about 3 significant digits; cents, categories and `rn_side` are exact); bins are cut on the stored values, and the pack is the single source for T1, T2 and T4.
- A prior-day level is constant all session, so `pd_zone` / `pd_pos` partly mark "what kind of day this is" for a name; the per-ticker base rate and the day-clustered CIs are the guards, and it is said in the write-up.

## Not allowed
No tuning after a result, no threshold, zone or step picked from the tables, no per-setup Live filter or gate proposal (rule 26), no change to Hunch v2, no locked block, no orders.

## Selftest before scoring (inputs only; `code/build.py --selftest`)
Run 2027-01-02 on complete files in `/home/user/ie/bars1`, 30 sessions loaded per name, no label, forward return or R read or computed.
- **Plain-loop recomputation** (`pdlib.pd_loops` against `pdlib.pd_feats`): AAPL, SPY, SOXS, CIFR, COST x last 3 sessions (1,950 bars) and RWM (thin), UVXY, QQQ, AAPL, BE x last 6 sessions including the 12-24 half day (3,600 bars): all 9 readings, 0 missing-value mismatches, largest difference 0.
- **Point in time:** 1-min data cut after bar b's last minute, Hunch panel and readings rebuilt: 165 cut points (75 + 90), every reading, the first-minute close and the four levels at b identical (difference 0).
- **Identities against Hunch's own inputs:** (close - pdlib's PDH) / ATR = Hunch's `pdh`, same for `pdl` (largest difference 2e-6, float32); `d100` = |`rn_side`| exactly; `on_round` = (`rn_side` is 0 or 50) exactly; `pd_zone` agrees with the signs of `pdh` / `pdl` and with `pd_pos`; `pd_near` = min(|`pdh`|, |`pdl`|) where neither is capped (largest difference 1e-6); a break or touch value never contradicts the zone; the first loaded session has no prior-day value. 0 mismatches in both runs.
- Nothing had to be fixed in the readings after the first run.

## Critic review (before scoring)
Done 2027-01-02 before any fit, with no label, forward return or R read. Script: `code/prereg_check.py` (input against input only; its plain loops were written separately from `pdlib.pd_loops`, and rebuild the prior-day levels and the daily ATR from the RAW 1-min bars, not from Hunch's 3-min panel). `code/build.py --selftest` rerun on AAPL, RWM, SPY, CIFR, UVXY x last 6 sessions (3,600 bars, 90 cut points): "SELFTEST OK: 0 mismatches".

**Checked, no bug found (`pdlib.py` unchanged, so the readings are exactly the pre-registered ones).**
- **Plain-loop recomputation:** AAPL, SPY, RWM (thin) x sessions 2026-12-24 (13:00 half day, 70 bars), 12-28 (the session right after it: its levels come from the half day), 12-31 = 330 bars per name. All 9 new readings match `pd_feats`: 0 missing-value mismatches, largest difference 0, categories exact.
- **"Prior day" is the prior session, never today:** PDH / PDL / PDC / daily ATR equal the values rebuilt from the raw 1-min bars of EARLIER sessions on all 30 loaded sessions of each name (0 mismatches). RTH minutes only: pre-market, after-hours and prints after a half-day close never enter a level. No row has today's own session high as its level (0.0000 of rows).
- **Point in time:** 1-min data cut after bar b's last minute and everything rebuilt, 39 traded bars per name (117 in all, plus the selftest's 90): every reading, the first-minute close and the four levels at b identical (difference 0). No reading uses a bar after b.
- **Day boundaries:** `pd_break` and `rn_cross` look back inside the session only (`groupby(date).shift`); `pd_break` is missing on a session's first 3 bars and `rn_cross` on its first bar, all before the first guessable bar (b = 6), so neither is missing for a time-of-day reason on scored rows.
- **Daily ATR** = mean true range of the 14 sessions before today (`rolling(14).mean().shift(1)`): today's range is never in it. The first session of a name's history has no prior close, so its true range is high - low, as `mcf.features.atr` does.
- **Half days and missing sessions:** a half day counts as a full prior session (its 09:30-13:00 high / low / close). "Prior session" = the name's last session with bars, which is what Hunch's own `pdh` / `pdl` and the live daily-bar `prev_high` / `prev_low` do; 199 of the 200 names have bars on all 462 dates, CRWV (first bar 2025-03-28) on 443.
- **Hunch's back-fill of no-trade bars at the start of a session** (`bars3`: `.bfill()`) cannot reach a scored row (rows need a trade at b, so the first trade is at or before b). RWM: 32 no-trade guessable bars in 30 sessions, none before the session's first trade. No NaN close in any panel.
- **Category coding:** `pd_zone` {-2, -1, 1, 2}, `pd_break` {-2, -1, 0, 1, 2}, `pd_touch` {-1, 0, 1}, `rn_cross` {-1, 0, 1} all occur; `ielib.Bin1(cat=True)` gives each training value its own cell and missing its own cell; float16 stores them exactly.
- **v2's own cents inputs:** |`rn_side`| = `d100` and `on_round` = (`rn_side` is 0 or 50) on every traded bar checked (0 differences), although pdlib reads the float32 panel price and v2 the float64 bar.
- **NOLEV:** the six removed inputs sit where stated (asserted in `build.py`). v2's `at_hi` / `at_lo` are the bar's own high / low, not a prior-day level; `gap` and `fo` stay in (stated in the plan).
- **The 15 readings** in `pdlib.PD15` are the 15 rows of the table, 7 of them categories. **Configuration count:** 54 + 5 + 24 + 30 = 113 always, + 3 + 30 = up to 146 with the conditionals. Agrees with the table.

**Clarified (each one only tightens; no reading added, verdict rule not loosened).**
1. **Sub-penny prints (new limit).** 15% (SPY), 25% (AAPL) and 30% (RWM) of the 3-min closes checked are not on a whole cent (sub-penny prints in the SIP tape, and for any name with a later split the adjustment too; the check does not tell the two apart). v2's rule, which pdlib copies, rounds to the nearest cent (exact half cents to the even cent). So `d05`, `d10`, `d100`, `on_round`, `rn_side`, `rn_cross` describe the rounded last print, not a quoted price, on top of the split limit already listed. Stated, not repaired; the no-split sensitivity does not remove it.
2. **Missing cell.** On scored rows the 6 prior-day readings are missing only when a name has no earlier session in the chunk's 24-session warm-up, and `rn_atr` only when it has fewer than 14 (a new listing: CRWV's first sessions). ind-bb's rule still applies: every reading is also printed on rows where it exists, and a pass counts only if it holds there.
3. **Caps are reading values, not missing:** a bar at the +-20 ATR cap (`pdh`, `pdl`, `pdc_atr`, `pd_near`) lands in the top or bottom quantile bin. Seen in the selftest ranges on RWM, SPY, UVXY.
4. **`pd_pos` when yesterday's high = low:** missing (no range); `pd_zone`, `pd_break`, `pd_touch` still exist there.
5. **After-last-bar control, PLACEBO, WEAK wording, "which incremental", queue bar:** ind-bb's clarifications 2-6 apply word for word (9 scrambled columns instead of 15, NOLEV instead of NOZ).
6. **One pack, one source:** T1, T2 and T4 read the stored float16 pack only.

**Left open, stated so nobody fills it in later:** prior-day levels are constant all session, so several of `pd_zone`, `pd_pos`, `pd_near`, `pdh`, `pdl`, `pdc_atr` passing together is one finding, not several; and `d100` = |`rn_side`|.

**Pack spot-check (added when the build finished 2027-01-02; still no outcome read: `code/prereg_check.py` part D, row counts only).**
- **Pack:** `/home/user/ie/pack` (not in git, 2.6 GB), 438 sessions 2025-04-04..2026-12-31, 200 names, 121 bars (b = 6..126), built from the 200 complete 1-min files (all three fetch logs end with DONE) in 14 chunks with the pre-registered `pdlib.py`. Meta keys: `dates`, `symbols`, `base`, `vwap` (empty), `pd` (9), `pd_cat` (7), `pd_own` (6), `pd15`, `nolev`, `micro`, `ctx`, `g0`.
- **Stored against fresh values** computed from each name's FULL history (not the build's chunk), all 15 readings, traded bars 6..126: AAPL, SPY (306 bars each) and RWM (293) x sessions 2026-12-24, 12-28, 12-31, plus CRWV x the pack's first 3 sessions (363 bars; 5 to 7 sessions after its first bar): 0 missing-value mismatches; the 7 categories, `d100` and `rn_side` exact; the others within 0.05% (float16 rounding). So the chunked build and its 24-session warm-up change nothing, and the columns sit on the right name and bar.
- **Missing share** on the 10,495,293 rows with a trade at b and at b+1: 0.0000 for 14 readings, 0.0001 for `rn_atr` (a new listing's first 14 sessions). Every category value occurs: `d05` 0..2, `d10` 0..5, `on_round` 0 / 1, `pd_zone` -2, -1, 1, 2, `pd_break` -2..2, `pd_touch` -1..1, `rn_cross` -1..1. |`rn_side`| = `d100` on all 10,495,293 rows.
- **`ielib.Pack` loads; `Pack.folds` yields 16 months** 2025-09..2026-12 (train 2,426,107 to 5,780,875 rows, test 447,814 to 551,832).
- **Rows per session:** median 24,175, largest 24,200; five half days have about 12,500 to 12,600 (2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24).
