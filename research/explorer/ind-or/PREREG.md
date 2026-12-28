Educational only — not financial advice

# I4 pre-registration: opening range (15 / 30 min) position and breaks (Indicator Explorer, 2026-12-28)

**Question.** Does a stock's place against its opening range (inside it, above its high, below its low, a fresh or a failed break) help guess Hunch's next 3-minute bar,
does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.

**Method = I1's plan, unchanged:** `../ind-vwap/PREREG.md` (rows, label M1, folds, statistics, T1-T4 models and settings, verdict rule, "not allowed" list), with its code copied and given
new reading lists, plus the checks I2 and I3 planned from the start (`../ind-rsi/PREREG.md`, `../ind-rvol/PREREG.md`). **This file states only what differs.** Where they disagree, this file wins.
Written before any opening-range reading was compared with any outcome.

## Known before writing (not blind)
- **Hunch v2 already has two opening-range inputs:** `orh` and `orl` (close minus the 09:30-09:45 high / low, in 3-min ATR), both in the **context half** (they come from Hunch v1).
  The **micro half has none.** So "incremental" is two questions: what v2 loses without the two (FULL over NOOR) and what 13 more readings add (PLUS over FULL).
- Related v2 inputs that are **not** opening range and stay in every version: `fo`, `zopen`, `xs_rank_fo` (distance from the open; I7 / I9), `dayrng_sig` (day range so far; I8),
  `at_hi`, `at_lo` (the bar's own high / low; I12), `pdh`, `pdl` (prior day; I16). After 09:50 the day's high / low and the opening range's often coincide, so NOOR can lose little even if the range matters.
- **The code uses three different ranges.** Hunch: 09:30-09:45. `steady_research` (orb term): 09:30-09:44 = the same 15 minutes. The arena indicators (`or_high_dist_atr`, `or_low_dist_atr`, `orb_fail_up`, `orb_fail_dn`;
  generator tags ORHdist / ORLdist / ORBfailUp / ORBfailDn) and `ORB20`: 09:30-09:50, the system's own, because nothing enters before 09:50. `orb` (`range_minutes`) and `BegORB15` enter by a stop order at the range edge.
  No code reads a 30-minute range; it is here because the owner's row names it.
- **I1 is known on these same rows:** WEAK; `ret1` alone +0.0624%, FULL over base +0.3136%, tiny edges gone after the next bar's first minute, extra columns cost skill even when scrambled
  (market-wide ones most), Live lean hung on 2026-11-25.
- **Expected traps.** (1) Bounce: a bar that closes at a range edge often closed on the bid or the ask. (2) `ret1`: a fresh break is by construction a bar that just moved, so it can be the last bar's move under another name.
  (3) Ties: a wide range or a break means a busier stock with fewer unchanged closes; that is skill at guessing ties, not direction. All three are checked for every reading.
- **Reused holdout:** the test months were used by the Hunch studies and by I1, I2 and I3. The live v2 guesses of 12-10..12-24 were scored once by I1 and are in I2's and I3's plans; this is their fourth use.
- Looked at while planning, no outcome attached: file layouts, setup rules, value ranges and coverage of the 13 readings on SPY, AAPL, SOXS (`build_or.py --check`: identities and a no-look-ahead test).

## The 15 readings
At bar b's close, bars <= b only; definitions are `code/build_or.py` as committed with this plan. Closes are Hunch's 3-min closes, range highs / lows are 1-min highs / lows.
**A range is used only on bars that close after its last minute has closed** (Hunch's own rule for `orh` / `orl`):
OR15 = 09:30-09:45, OR20 = 09:30-09:50 (both known on every guessed bar, the first closes 09:51), OR30 = 09:30-10:00, **known from the bar closing 10:03.**
On the 4 bars closing 09:51..10:00 the two OR30 readings are missing: `Bin1` gives missing its own cell, the logistic parts set it to the mean, the tree part reads it as missing. Those rows stay in every test.
Daily ATR = mean true range of the previous 14 sessions (at least 10), regular hours, as I1's `v_datr`. A break = a 3-min **close** strictly beyond the edge.

| Reading | What it is |
|---|---|
| `orh`, `orl` | v2's own inputs: (close - OR15 high) / 3-min ATR, (close - OR15 low) / 3-min ATR |
| `o_pos15`, `o_pos20`, `o_pos30` | place in the range in range widths: (close - middle) / (high - low); 0 = middle, +0.5 = the high, -0.5 = the low; clipped at +-5 |
| `o_hi_datr`, `o_lo_datr` | the arena's `or_high_dist_atr` / `or_low_dist_atr`: (close - OR20 high) and (close - OR20 low) in daily ATR; clipped at +-5 |
| `o_state15` (category) | above the OR15 high (+1), below its low (-1), inside (0) = `steady_research`'s orb term |
| `o_state30` (category) | the same for OR30 |
| `o_fresh` (category) | fresh break of OR20: the close moved to above the high (+1) or below the low (-1) from anywhere else; latest such event of the last 3 bars, else 0 |
| `o_fail` (category) | the arena's failed-break flags on OR20: closed above the high earlier today and now below it (+1 = `orb_fail_up` only), the mirror (-1 = `orb_fail_dn` only), both (2), neither (0) |
| `o_since` | bars since the FIRST break of OR20 today, with that break's sign (+1 / -1 on the break bar); 0 = no break yet |
| `o_width` | OR20 high - low in daily ATR (unsigned; one value per stock and day; clipped at 5) |
| `o_spy` | SPY's `o_pos20`, the same value for every name |
| `o_breadth` | share of the 200 names (with a traded bar) above their OR20 high minus the share below their OR20 low, the same value for every name |

- Not 15 independent ideas; Holm and the queue bar treat them as 15, which is the strict side.
- Differences from the code they copy: the arena reads 5-min closes and counts the 09:50 bar; here 3-min closes from the bar closing 09:51. `o_fail` code 2 enters the T2 models as the number 2.
- `build_or.py` also rebuilds `orh` / `orl` from its own OR15 and prints the difference from Hunch's stored inputs (a parity check of the range itself, no outcome).

## T1. Each reading alone
As I1 (`Bin1`, 20 bins, k = 2000; the 4 categories as categories; controls `ret1` and ticker rate; Holm over 15; **queue bar t >= 3.73**; ticker-rate second baseline for readings that pass Holm;
first-minute bounce check for all 15), plus for all 15, as I2 / I3:
- **Over the last bar's move:** joint table of 20 `ret1` bins x the reading's own cells (missing = its own cell), each cell shrunk with k = 2000 to its `ret1` bin's rate, against the `ret1`-only table.
- **Tie check:** the same `Bin1` model fitted and scored only on rows whose next close differs from this close, against that label's own training base rate.
- Holm over 15 is printed for both. Neither can change the verdict (the rule is fixed), but **every sentence about a T1 pass must carry the bounce, `ret1` and tie numbers.**
- Described, no extra fits: next-bar up / down / unchanged share by `o_state15`, `o_state30`, `o_fresh`, `o_fail` cell, full label and first-minute label; the 5 time buckets and the hindsight SPY day type as I1.

## T2. On top of Hunch v2
Same model, settings, 1.0M rows and seed 0 as I1.

| Version | Inputs |
|---|---|
| FULL | as v2. Its skill over base must reproduce I1's +0.3136%; if not, stop and find out why **before any comparison is read** |
| NOOR | FULL minus `orh`, `orl` (context half; the micro half is unchanged because it has no opening-range input) |
| PLUS | FULL + the 13 `o_*` readings in both halves |
| PLACEBO | PLUS with the 13 readings scrambled by whole sessions, I2's method: sessions swapped so each name and bar keeps its place and the 13 readings and 200 names stay together; one random swap per fold (seed 0), training sessions among training sessions, test sessions among the test month's, no test session keeping its own |
| L-FULL | logistic parts only |
| L-position / L-edge / L-break / L-market | L-FULL + (`o_pos15`, `o_pos20`, `o_pos30`) / (`o_hi_datr`, `o_lo_datr`, `o_width`) / (`o_state15`, `o_state30`, `o_fresh`, `o_fail`, `o_since`) / (`o_spy`, `o_breadth`) |

- **Primary: PLUS over FULL, FULL over NOOR, and PLUS over PLACEBO**, paired on the same test rows, 95% and 97.5% CI.
  The verdict uses the first two, as fixed below. **PLUS over PLACEBO is the over-fitting control:** it cannot lift the verdict, and if PLUS over FULL has its CI above 0 while PLUS over PLACEBO does not,
  the verdict line says "not told apart from scrambled columns". PLACEBO over FULL (what 13 useless columns cost) is described.
- **Bounce versions:** FULL, NOOR, PLUS refitted on the first-minute label (same rows where it exists); the same paired skills.
- **Tie check (as I3, described):** the already fitted FULL, NOOR, PLUS scored only on rows with a changed close, after one shift of the logit per version and month so that its mean fits that month's **training** up-rate among changed closes (no refit).
- **Forward check, scored once, no verdict weight:** logit(PLUS) - logit(FULL) of the December fold added to the logit of the REAL live `p_v2` (`origin/mcf-data-hunch`, guesses 2026-12-10..12-24, backfill rows out), against `p_v2` itself. Its standard error is printed first.
- The four L-groups are against L-FULL and only describe where a gain sits.

## T3. In setups
- **Reading at entry:** 1-min bars of that day whose minute had ended by the signal time; price = the last such close. OR20 from the minutes 09:30-09:49. A trade signalled before 09:50:00 has no reading: dropped and counted.
- **Primary, side-signed** (higher = further on the trade's own side):
  1. **x1 = side x `o_pos20`** (place in OR20, in OR widths).
  2. **x2 = distance beyond the OR20 edge on the trade's side, in daily ATR:** long (price - OR20 high) / daily ATR, short (OR20 low - price) / daily ATR; negative while the price has not passed that edge.
  Daily ATR comes from the previous 14 sessions' regular-hours bars of the same source as the trade-day bars; symbol-days with a split inside the window are dropped and counted.
  **Decided now:** if that cannot be had for at least 95% of the Live trades in the tested setups without bulk Alpaca pulls during market hours, x2 for every source uses a same-day unit instead:
  the mean high - low of the stock's 1-min bars of 09:30-09:49 that day. The switch is decided on coverage alone, written to `results/t3_units.txt` before any R is loaded, and labelled in every table.
- **Described:** side x `o_pos15`; side x `o_pos30` (signals from 10:00:00 only); side x `o_since`, counted in 3-min closes as in the builder; `o_width` unsigned (same unit as x2).
- **USES OR** = an entry condition that is really evaluated for that setup reads the stock's own opening range: `orb` (`F.opening_range`), `orb20*`, `beg_orb15`, a `steady_research` rule whose score really includes the orb term,
  arena / generator setups with `or_high_dist_atr`, `or_low_dist_atr`, `orb_fail_up`, `orb_fail_dn` in their rule, and any other rule found to read an opening-range high / low (CWT14 "failbrk-orl" style ids are decided by reading the code, not the name).
  **NOT:** the day's high / low, new highs / lows of day, prior-day high / low, distance from the open, first-20-minute volume or return (the range's high / low is not read), market-only opening range (listed and counted as NOT). Exits and stops do not count.
  Unreadable = "unknown", left out. `t3_live_rules.py` is reused: conditions read from the code, checked by shuffling the frame's opening-range columns; disagreements read by hand.
  **The list is written to `results/t3_live_rules.csv` before any R is loaded.**
- **Test:** as I1 (R after costs on x, both centred within setup, setups with >= 20 trades, x in within-setup sd clipped at 5, day-clustered slope; thirds; AUC; how many setups lean each way).
  **Primary = 4 Live slopes** (x1, x2 times USES / NOT), **Holm over 4.**
- **Planned from the start for every result:** without its best day, without 2026-11-25, before / after ARENA 12-02; **one trade per bet** (same stock, side and 5-min bar) and the same-bar-same-side control for the 4 primary slopes.
  The rule changes inside the Live window (`../ind-vwap/results/t3_live_rule_changes.csv`, as listed in I1's notes) are printed with every Live figure.
- Within-setup sd of x is printed for USES and NOT. A setup that enters by a stop at the range edge has almost one value of x, so a flat line there does not mean its rule is useless.
- **Live** (run kind "paper", 2026-10-06..12-24, LR8 costs via `with_cost_r`) and **Live Graveyard** are separate tables, never pooled.
  **2-year screen** (screen costs), separate again: **the 200 Hunch names only**, signals rebuilt from `bars1` with I1's recipe on I1's months (2026-01..03, 2026-08, 2026-09-01..15), labelled "200 names" everywhere. If it cannot be built: "not run", with the reason.

## T4. Stability
As I2 / I3: the 15 readings per calendar month (**15 full months 2025-09..2026-11 count; December, a part month, is shown and not counted**); horizons h = 2 and 3, **and bar 2 alone and bar 3 alone**;
the h = 1 fitted models scored at h = 2 and 3 for PLUS over FULL and FULL over NOOR.

## Verdict rule (fixed; I1's with NOOR in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NOOR; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1, **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 15**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**9 of 15**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- "Partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- Not raised or lowered by the `ret1` check, the tie check, the placebo, T3 or the forward check; those are printed next to it. A WEAK that comes only from readings that add nothing over `ret1`, vanish after the first minute or only guess ties is reported in those words.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 2 controls + 15 bounce + 15 over `ret1` + 15 tie | up to 15 ticker second baselines | 62 to 77 |
| T2 | 9 versions + 3 bounce + 3 tie + 1 forward | | 16 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) = 36, + 4 one-trade-per-bet + 4 same-bar control | | 44 |
| T4 | 15 readings x 4 = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **186** | **15** | **186 to 201** |

Splits, monthly tables, best-day / 11-25 removals, before / after 12-02 and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted. Skeptics' checks are counted on top and labelled.
The queue stood at 298 (I1) before this run; I2 and I3 are running at the same time.
A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything else outside this plan is marked [added] and counted.

## Changed or filled in against the brief
- Two break-state categories (OR15 and OR30) instead of one, so that the owner's "15 / 30 min breaks" are both read directly; fresh break, failed break and bars-since use OR20, the range the system itself trades on.
- OR30 starts at the bar closing 10:03, not 10:00, to keep Hunch's rule that a range is first used on the bar after the one that completes it.
- PLUS over PLACEBO is printed with the primary comparisons but, under the fixed verdict rule, can only qualify the verdict in words.
- T2 tie check and the same-bar control in T3 are taken from I3. The x2 fallback unit is fixed above.

## Not allowed
As I1: no tuning after a result, no threshold or band picked from the tables, no per-setup Live filter or gate proposal from short samples (rule 26), no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
