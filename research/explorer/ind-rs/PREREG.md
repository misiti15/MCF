Educational only — not financial advice

# I5 pre-registration: relative strength vs SPY / QQQ, since 09:50 (Indicator Explorer, 2026-12-30)

**Question.** Does a stock's move measured against SPY's or QQQ's move over the same minutes help guess Hunch's next 3-minute bar, does it add anything to what Hunch v2 already reads,
and does it separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.

**Method = I1's plan, unchanged:** `../ind-vwap/PREREG.md` (rows, label M1, folds, statistics, T1-T4 models and settings, verdict rule, "not allowed" list), with its code copied and given
new reading lists, plus the checks I2-I4 planned from the start (`../ind-rsi/`, `../ind-rvol/`, `../ind-or/PREREG.md`). **This file states only what differs**; where they disagree, this file wins.
Written, reviewed by two critics and changed before any relative-strength reading was compared with any outcome. No scoring before the coordinator commits it.

## Known before writing (not blind)
- **Owner's anchor (2026-11-14):** the reference is the ~09:50 state, not the open. So the **headline is the move since 09:50 minus SPY's move since 09:50**; the from-open forms the code uses today are scored next to it.
- **Hunch v2 already has six relative-strength inputs** (own move minus the market's): `resid_fo`, `resid1`, `resid3`, `xs_z_resid1`, `m1_resid` (context half) and `resid0` (micro half). So "incremental" is two questions: what v2 loses without them (FULL over NO-RS) and what 13 more readings add (PLUS over FULL).
- **Known by construction:** the context half is linear, `resid1` = `ret1` - `exp1` and `resid0` = `r0_bp` - `xs_r0`, and those partners stay in. So **NO-RS removes four inputs in effect**, not six.
  The linear R-squared of each of the six on the inputs kept is printed before any fit (input against input). `m1_resid` is a last-minute move, so the bounce clause matters most for FULL over NO-RS.
- **Not relative strength, kept in every version:** the beta itself, `exp1`, `peer_*`, lead-lag (I19); the market's or sector's own move (I11 / I13); breadth, `ew_*` (I17); the own move (I7 / I9).
  `xs_rank1`, `xs_rank3`, `xs_rank_fo` (rank of the own move, no SPY leg) stay in; `rs_rank950` is the same kind of reading from 09:50, shared with I17.
- **Queue line:** v2's three SPY residuals are scored here. `INDICATORS.md` row I19 is to read "peer_*, lead-lag, beta itself; SPY residuals: see I5" (coordinator, same commit).
- **In the code** (read, no outcome): the arena's `rs_spy`, `rs_spy3`, `rs_univ` are research-only; no Live rule reads them. Live relative strength is always from the open (`fromOpen` minus `spy_fo`, or against a sector ETF in the SR- setups), never from 09:50.
- **I1 on these same rows:** WEAK; `ret1` alone +0.0624% (t 9.2), FULL over base +0.3136%, edges gone after the next bar's first minute, market-wide readings over-fit, extra columns cost skill even when scrambled (-0.0145%), Live lean hung on 2026-11-25.
- **Traps, checked for every reading:** (1) bounce; (2) `ret1`: the 1-bar readings are the last bar's move minus a near-constant, so **one of them will almost surely pass T1**; (3) ties;
  (4) "strong, not relatively strong": inside one bar SPY's move is one number for all names, so a difference sorts names as the own move does, and given the own move it adds only a market-wide number, the kind I1 found to over-fit;
  (5) stale prices: a stock that did not trade late in the bar looks weak against a fresh SPY close and then catches up (lead-lag, I19);
  (6) ETFs: 45 of the 200 names, 11 of them leveraged or inverse; for those every reading is a multiple of the market's own move.
- **Reused holdout:** the test months were used by the Hunch studies and I1-I4; the setup holdouts Apr-Jun 2026 and 09-16..10-05 lie inside them, as in I1. Live v2 guesses of 12-10..12-24: fifth use.
- Looked at while planning, no outcome attached: file layouts, setup rules, trade counts, dates, symbols, and the self-test of `code/build_rs.py` on made-up bars.

## Data (differences only)
- **Main pack: `code/build_rs.py` with `END=2026-12-24`** (the cut is made in the build, because the tools score every session in a pack): T1, T2, T4 on I1's 332 test sessions. A second pack (`ONLY_LAST=1`) only feeds the forward check.
- **Gate before any fit:** if I1's pack is on disk, `build_rs.py --parity` prints the cells that differ in every v2 input grid (input against input). **Pass bar fixed now: FULL within +-0.0005 points of I1's +0.3136%.**
  If it fails: stop and look for a build bug. If the cause is refetched bars: with I1's pack on disk the `rs_*` grids are added to it (`--addon`) and that pack is used; without it this pack is used and every T2 sentence carries both FULL numbers.
- Name classes fixed in `results/name_class.csv`: 155 single stocks, 34 plain ETFs, 11 leveraged or inverse (SOXL, SOXS, TQQQ, SQQQ, PSQ, RWM, UVXY, MSTU, MSTX, MUU, INTW).

## The 15 readings
At bar b's close, bars <= b only; definitions are `code/build_rs.py` as committed with this plan. C = Hunch's 3-min close; all moves inside one session, in %.
**P950** = the stock's last 1-min close of the minutes 09:45..09:49 (the last ends at 09:50:00); no print in those 5 minutes = no since-09:50 reading that day (share of name-days printed).
**own950** = 100 x ln(C / P950). Session open = open of the day's first 3-min bar. Beta = v2's `beta_spy` (previous 20 sessions). Daily ATR = previous 14 sessions (at least 10).

| Reading | What it is |
|---|---|
| `rs_spy950` | **headline:** own950 minus SPY's own950 |
| `rs_qqq950` | own950 minus QQQ's own950 |
| `rs_b950` | own950 minus beta x SPY's own950 |
| `rs_datr950` | `rs_spy950` in daily-ATR units (clipped at +-20) |
| `rs_rank950` | rank of own950 among the names with a traded bar, 0..1, average rank on ties (no market leg) |
| `rs_open_spy` | the setups' `rs_spy`: % from the open minus SPY's |
| `rs_open_univ` | the setups' `rs_univ`: % from the open minus the median of the names with a traded bar (Hunch's 200) |
| `rs_spy1`, `rs_spy5`, `rs_spy10` | last 1 / 5 / 10 bars' move (3 / 15 / 30 min) minus SPY's; `rs_spy5` = the setups' `rs_spy3`; `rs_spy10` exists from the bar closing 10:03 |
| `rs_accel` | `rs_spy5` now minus `rs_spy5` five bars ago; from 10:03 (the plain change of the since-09:50 line is `rs_spy5` again) |
| `rs_hilo` (category) | the line `rs_spy950` made a new high of the day (+1) or low (-1) at bar b, b-1 or b-2 (latest event), else 0. High / low = of 0 (the 09:50 start) and the line on earlier bars. **Events count from the bar closing 10:00**; the three bars before are 0 (otherwise the reading is just the sign of the line there) |
| `rs_div` (category) | since 09:50: stock up while SPY down (+1), stock down while SPY up (-1), same direction or either unchanged (0) |
| `resid_fo`, `resid1` | v2's own inputs |

- Not 15 independent ideas; Holm and the queue bar treat them as 15, the strict side. Every reading differs by name within a bar, **but for ETFs, and for all names once the own move is given, it is a market reading** (traps 4, 6).
- SPY's own rows are exactly 0 in the SPY readings (121 rows a day; QQQ's in `rs_qqq950`, QQQM near 0), as in v2's `resid` inputs. They stay in; the ticker-rate baseline covers them.
- Prices are compared in the pack's own precision, so an unchanged price is exactly 0. Rows before a name's first trade of the day carry no reading. Missing = its own cell in `Bin1`, the mean in the logistic parts.
- **Reference rows, counted, outside Holm, cannot make a WEAK:** `resid3`, `xs_z_resid1`, `m1_resid`, `resid0`, `xs_rank_fo`, `xs_rank1`.
- **Controls, not readings:** the own legs `ctl_own950`, `ctl_fo`, `ctl_lr1`, `ctl_lr5`, `ctl_lr10` (nothing subtracted) and `ctl_spy950` (SPY's own950 alone, one number per bar).

## T1. Each reading alone
As I1 (`Bin1`, 20 bins, k = 2000; `rs_hilo`, `rs_div` as categories; Holm over 15; **queue bar t >= 3.73**, and next to it the bar for today's queue of 20 indicators x 15 readings, about t 3.8; ticker-rate second baseline for readings that pass Holm), with, for all 15, as I2-I4:
- **Controls (counted):** `ret1` alone, the per-ticker base rate, the five own legs and `ctl_spy950` alone.
- **First-minute bounce check; over `ret1`** (20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table); **tie check** (changed closes only).
- **"Relative or just strong?"** the same joint table over 20 bins of the reading's own leg, against the own-leg-only table: `rs_spy950`, `rs_qqq950`, `rs_b950`, `rs_datr950`, `rs_hilo`, `rs_div` over `ctl_own950`; `rs_open_spy`, `rs_open_univ`, `resid_fo` over `ctl_fo`;
  `rs_spy1` over `ctl_lr1`; `rs_spy5`, `rs_accel` over `ctl_lr5`; `rs_spy10` over `ctl_lr10` (13 tables; `resid1` has the `ret1` table; `rs_rank950` is the own move by definition).
  A gain in these tables is what the market's move adds to the own move; it is read against `ctl_spy950` alone, not as stock selection.
- Holm over 15 is printed for the bounce, `ret1`, tie and own-leg tables. None changes the verdict, but **every sentence about a T1 pass carries those four numbers, the day-and-ticker t** (`../ind-vwap/code/skeptic_t1_score.py`) **and the value without the top 2 days.**
- **Label fixed now:** if no reading passes Holm over 15 in the over-`ret1` table, a WEAK is written **"WEAK (last bar only)"**. **Scoreboard cell fixed now:** best of 15 alone and best of 15 over `ret1`, side by side.
- **Splits of the same predictions, no new fit, for every pass:** the 3 name classes; "the stock traded in the bar's last minute" (`m_last_z` present) against not; the 5 time buckets; the hindsight SPY day type. Count printed: `rs_hilo` events that fall on bars without a trade.
- Described: next-bar up / down / unchanged share by `rs_div` and `rs_hilo` cell and `rs_spy950` decile, full and first-minute label: 32 cells (160 by time bucket, 96 by day type). A stand-out is reported as "one of N cells".

## T2. On top of Hunch v2
Same model, settings, 1.0M rows and seed 0 as I1.

| Version | Inputs |
|---|---|
| FULL | as v2 (gate above) |
| NO-RS | FULL minus `resid_fo`, `resid1`, `resid3`, `xs_z_resid1`, `m1_resid` (context) and `resid0` (micro) |
| NO-RS-PAIR / NO-RS-RANK | NO-RS minus `exp1`, `xs_r0` (so `resid1`, `resid0` cannot be rebuilt) / NO-RS minus `xs_rank1`, `xs_rank3`, `xs_rank_fo`. Both also remove market or rank information: upper limits, described |
| PLUS | FULL + the 13 `rs_*` readings in both halves |
| PLACEBO | PLUS with the 13 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no test session keeping its own) |
| PLUS-WRONGMKT | PLUS with the 13 recomputed from **another session's SPY / QQQ / median leg, own leg kept** (`build_rs.wrongmkt`, the placebo's session order). Same column count as PLUS; `rs_rank950` has no market leg and stays real. Described |
| OWN950 | FULL + `ctl_own950`: what the 09:50 anchor adds without any market leg. Described |
| L-FULL | logistic parts only |
| L-950 / L-open / L-recent / L-event | L-FULL + (`rs_spy950`, `rs_qqq950`, `rs_b950`, `rs_datr950`, `rs_rank950`) / (`rs_open_spy`, `rs_open_univ`) / (`rs_spy1`, `rs_spy5`, `rs_spy10`, `rs_accel`) / (`rs_hilo`, `rs_div`) |

- **Primary: PLUS over FULL, FULL over NO-RS** (the verdict), **and PLUS over PLACEBO**, paired, 95% and 97.5% CI; each with the day-and-ticker t and the value without the top 2 days.
- **PLUS over PLACEBO is an over-fitting control in one direction only.** The real 13 overlap with inputs v2 already has, scrambled ones do not, so the placebo's cost is an upper limit: PLUS over PLACEBO above 0 is **never quoted as evidence of information**; only its failure is ("not told apart from scrambled columns").
- **Described:** PLACEBO over FULL; FULL over NO-RS-PAIR and over NO-RS-RANK; OWN950 over FULL; PLUS over PLUS-WRONGMKT. If PLUS over FULL has its CI above 0 while PLUS over PLUS-WRONGMKT does not, the verdict line says **"not told apart from the same readings with another day's market leg"**.
- **Bounce versions** (FULL, NO-RS, PLUS on the first-minute label) and **tie check** (I3's, no refit) as I2-I4. The two primaries are also printed by name class and by last-minute-traded (splits). L-groups only describe where a gain sits.
- **Forward check, scored once, no verdict weight** (`code/t2_forward.py`): logit(PLUS) - logit(FULL) of the December fold added to the logit of the REAL live `p_v2`, against `p_v2`. Two lines, counted as 2:
  (a) the 11 sessions 12-10..12-24 (fifth use), CI from t with 10 degrees of freedom; (b) the sessions after 12-24 (first Explorer use): **per-session values and their sign only**, no interval.
  A session counts in (b) if its bars are complete and its guess file has a 15:51 bar; the list goes to `results/forward_sessions.txt` before scoring. If the live v2 model was refitted after 12-24, line (b) says so. `INDICATORS.md` is to record that I5 used these sessions.

## T3. In setups
- **Reading at entry:** 1-min bars whose minute had ended by the signal time; price = the last such close; SPY and QQQ at the same minute; P950 as above. A since-09:50 reading exists from signal time 09:51:00; earlier signals are dropped from x1 and counted.
  15-minute move = last close against the last 1-min close at or before t - 15 min, same session, stock and SPY alike.
- **Primary, side-signed** (higher = the stock was already beating the market in the trade's direction): **x1 = side x `rs_spy950`; x2 = side x `rs_open_spy`.** **Described:** side x `rs_qqq950`, `rs_spy5`, `rs_open_univ`.
- **Groups from `results/t3_live_rules.csv`, written before any R was loaded** (313 setups): **USES RS = 16** = 6 explicit (the rule computes own move minus SPY's or a sector's: NM-RWN5 and its -WB3 copy, GEN-POD1022-01, SR-R10F, SR-R9D, SR-R9F)
  + 10 conjunction (stock and market must point opposite ways today, strict pairs). **NOT** = 112 plain + 183 MARKET_ONLY. 2 unknown, left out. Exits do not count; sector-only stays NOT (I13).
  Described subgroups: explicit-only; MARKET_ONLY; the 21 setups flagged `loose_divergence` in that file; NOT from 12-02 on (the SR- setups are Live only since then).
- **Decided now, on counts:** USES with fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 traded sessions = "too few to test", still counted. (Today: 12 setups, 515 trades on Live; 40 trades in the Graveyard = too few there.)
- **Test:** as I1 (R after costs on x, centred within setup, setups with >= 20 trades, slope in R per within-setup sd, day-clustered; thirds; AUC). **Primary = 4 Live slopes** (x1, x2 times USES / NOT), **Holm over 4**, p from t with (days - 1) degrees of freedom.
- **For every result:** best day's share, without the best day and the top 2 days, the day t, without 2026-11-25, before / after ARENA 12-02, to 12-24 only, and the rule changes in the window (`results/t3_live_rule_changes.csv`).
  **For the 4 primary slopes:** the day-and-ticker t; **one trade per bet** (same stock, side, 5-min bar; the bet = mean R and mean x of its trades, centred within setup first); the same-bar-same-side control; and **without leveraged / inverse symbols**
  (`results/name_class.csv`, `mcf.analytics.madj.ETF_BETA`, and asset names with 2X, 3X, 1.5X, -1X, Ultra, Leveraged, Inverse, Bull, Bear or Daily; list saved to `results/t3_levinv_symbols.csv` before R is loaded), where x measures market direction, not stock choice.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades **and** the one-per-bet t is at least 2; otherwise "does not survive de-duplication". A USES setup already fixes the sign of relative strength, so a flat slope there does not judge its rule.
- **Live** (run kind "paper", 2026-10-06 to the last complete session, LR8 costs) and **Live Graveyard** separate, never pooled. **2-year screen** (screen costs): the 200 Hunch names, I1's recipe and months, labelled "200 names"; if it cannot be built: "not run", with the reason.

## T4. Stability
As I2-I4: the 15 readings per calendar month (**15 full months count; December is shown, not counted**); horizons h = 2 and 3, bar 2 alone and bar 3 alone; the h = 1 models scored at h = 2 and 3 for PLUS over FULL and FULL over NO-RS.

## Verdict rule (fixed; I1's with NO-RS in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NO-RS; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1, **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 15**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**9 of 15**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed now: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it.

Printed next to the verdict, never raising or lowering it: the labels and qualifiers fixed above, every control, split, described version, reference row and the forward check.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings + 8 controls + 15 bounce + 15 over `ret1` + 15 tie + 13 over the own leg = 81; + 6 reference rows x 4 (alone, bounce, over `ret1`, tie) = 24 | up to 15 ticker second baselines | 105 to 120 |
| T2 | 13 versions + 3 bounce + 3 tie + 2 forward | | 21 |
| T3 | 5 readings x 2 groups x (Live, Graveyard, screen) = 30; + 4 one-per-bet + 4 same-bar + 4 without leveraged / inverse; + x1, x2 on each of explicit-only, MARKET_ONLY, `loose_divergence`, NOT from 12-02 = 8 | | 50 |
| T4 | 15 readings x 4 = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **240** | **15** | **240 to 255** |

Splits of the same predictions (name class, last-minute-traded, time, day type, months), day / top-2 / 11-25 removals, before / after dates, other t-statistics and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted.
Skeptics' checks are counted on top and labelled. The queue stood at 298 (I1) before this run; I2-I4 are running at the same time. A bug fix after a result exists goes in AMENDMENTS.md with both numbers. Anything else outside this plan is marked [added] and counted.

## Changed after two critics, before any score
- **Build bugs fixed:** P950 is rounded like the pack's close (an unchanged price came out as a tiny non-zero number with a random sign, which broke `rs_div`, rank ties and `rs_hilo`); `raw_p950` is blank before 09:51; SPY's `rs_b950` is exactly 0;
  rows before a name's first trade carry no reading. The self-test now runs the code path that builds the pack, with a flat-price name, a stale name and a name that first trades after 09:50.
- **Definitions tightened:** the anchor must come from 09:45..09:49 (was: any minute from 09:30); `rs_hilo` events start at 10:00; T3 entry readings spelled out. Still 15 readings.
- **Controls added:** own-leg tables for 13 readings (was 4), SPY's move alone, two rank reference rows, PLUS-WRONGMKT (replaces the OWN950 qualifier, which compared 1 extra column with 13), NO-RS-WIDE split in two, name-class and stale-price splits, day-and-ticker t, "without top 2 days".
- **Fixed in advance:** "WEAK (last bar only)", the two-number scoreboard cell, the FULL tolerance and fallback, the 12-24 cut in the build, the forward check's two lines, the T3 groups, session floor, one-per-bet definition and wording rule.
- **Not taken up:** SPY's zero rows stay (blank would let the "missing" cell learn SPY's own up-rate); conjunction setups count as USES RS, explicit-only beside it; no shuffle test of the T3 list (bars not on disk before 16:05 ET; rules read from code and by hand);
  no separate slope for "composite" setups (the flag is incomplete).
- Planned configurations: 205-220 before, 240-255 now.

## Not allowed
As I1: no tuning after a result, no threshold or band picked from the tables, no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
And (rule 26): **no relative-strength vote, filter or gate proposal for the SR- setups or any other setup, nothing built on the `loose_divergence` or MARKET_ONLY subgroups, and no day-type language.** PROPOSALS goes only to the Hunch synthesis.
