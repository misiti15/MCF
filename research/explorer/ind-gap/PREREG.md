Educational only — not financial advice

# I7 pre-registration: gap size and gap fill progress (Indicator Explorer, 2026-12-31)

**Question.** Does the overnight gap (today's open against the prior close), and how much of it has been filled so far, help guess Hunch's next 3-minute bar,
does it add anything to what Hunch v2 already reads, and does it separate winners from losers in our setups? Report only: no order, setup, exit, gate or Hunch change follows from this.

**Method = I1's plan** (`../ind-vwap/PREREG.md`: rows, label M1, folds, statistics, T1-T4 models and settings, verdict rule) **with the checks I2-I5 planned from the start**
(`../ind-rs/PREREG.md`), and their code copied with new reading lists (`../ind-rs/code/`). Protocol: `../INDICATORS.md`. Exact formulas: `code/READINGS.md`, committed with this plan.
Written before any gap reading was compared with any outcome. No outcome statistic was computed for this file.

## Known before writing (not blind)
- **Hunch v2 already has one gap input: `gap`** (context half only: 100 x (session open / prior session close - 1), clipped at +-30%). The context half is a plain logistic,
  so v2 can use the gap only as a straight line. "Incremental" is two questions: what v2 loses without it (FULL over NO-GAP) and what 14 more readings add (PLUS over FULL).
- **Not gap inputs, kept in every version:** the move from the open (`fo`, `zopen`, `spy_fo`, `qqq_fo`, `sector_fo`, `ew_fo`, `peer_fo`, `resid_fo`, `xs_rank_fo`, `breadth_open`: I9 / I5 / I17) and the
  prior-day high / low (`pdh`, `pdl`: I16). Gap plus the move from the open is the position against the prior close, so two readings here (`g_pc_datr`, `g_fillc`) are checked against the from-open move alone.
- **Known by construction, read in the code:** the gap also sits inside other v2 inputs in the morning. Hunch's 3-min ATR and RSI run across the session boundary, so the first bar's true range and
  price change contain the overnight move; every ATR-scaled input, `rsi14`, `rsi5` and `roll_spread` carry a fading trace of it. NO-GAP removes `gap` only, so **FULL over NO-GAP is a lower limit** of what the gap gives v2.
  The R-squared of `gap` on the inputs kept is printed before any fit (input against input).
- **A gap is one number per stock per day.** The 8.0M test rows hold about 66,000 stock-days (332 sessions x 200 names) and the market-wide readings hold 332 values. **The effective sample is stock-days, not bars.**
  A table of 20 bins fitted on at most 240 sessions can fit the days it saw; I1 found market-wide readings worse than the base rate for this reason. So the day-and-ticker t is pre-registered for every reading (below).
- **Traps, checked for every reading:** (1) bid-ask bounce, for the readings that use the bar's close; (2) `ret1`, the last bar's move (+0.0624%, t 9.2 in I1);
  (3) **ties and ticker sorting:** a tie counts as "not up", and names with big gaps in % are volatile names with few ties, so `gap`, `g_abs` and `g_sig` can pass alone just by sorting names by their up-rate;
  (4) "gap or just the move since the open": `g_fillc` and `g_pc_datr` are the from-open move rescaled or shifted; (5) ETFs: 45 of the 200 names, 11 leveraged or inverse, whose gap is the market's gap;
  (6) dividends: the bars are split-adjusted, not dividend-adjusted, so an ex-dividend day shows a small false down gap (TOPICS A71), the same in every version.
- **A morning indicator:** the fill readings change mostly in the first hour. The five time buckets are a split of T1 (described; a stand-out is "one of 75 cells").
- **Owner's anchor (2026-11-14):** direction work is anchored after ~09:50. The gap-and-go / gap-fade state is therefore measured from the 09:50 price (`g_state950`, in the 15); the from-open form is a reference row.
- **In the code** (read, no outcome): the lab frame's `gap` = first 5-min bar's open / prior day's last close - 1, in %; the arena's `gap_atr` and `from_pc_atr` divide by the prior 14-day daily ATR.
  Of the 313 setups in I5's Live list, 87 have a module that contains the word "gap". 21 generator rules test `gap`, `gap_atr` or `from_pc_atr`; 20 YAML lines carry a `gap_le` prefilter; the three SR- setups trade only the day's top 10-20 names by |gap|.
  Several families (ST, ULT) carry gap code as an option or as an intake cap; whether it runs is decided per setup in T3. No setup rule reads gap fill progress.
- **Earlier results:** docs/RESEARCH.md rows 6, 7, 9 (overnight reversal, gap-and-go, small SPY gap fills: literature and vendor figures, none measured on the next 3-min bar).
  I1 on these same rows: WEAK; FULL over base +0.3136%; edges gone after the next bar's first minute; extra columns cost skill even when scrambled (-0.0145%); the Live lean hung on 2026-11-25.
- **Reused holdout:** the test months were used by the Hunch studies and I1-I6; the setup holdouts Apr-Jun 2026 and 09-16..10-05 lie inside them, as in I1; no setup is chosen here. Live v2 guesses of 12-10..12-24: seventh use. Sessions 12-28..12-30: third Explorer use.
- Looked at while planning, no outcome attached: file layouts, setup rules, word counts in modules, trade counts, dates.

## Data
- **2-year backtest bars** (1-min SIP, split-adjusted, Hunch's 200 names, 2025-03-03..2026-12-30; starts after the locked block, which is never read). **Main pack: `END=2026-12-24`**, cut in the build:
  434 pack sessions (2025-04-04..2026-12-24, after 24 warm-up sessions), T1, T2 and T4 on I1's 332 test sessions. A second pack holds 12-28..12-30 and only feeds the forward check.
- **Rows:** Hunch's 3-min bars closing 09:51..15:51 that had a trade, with a next bar that had a trade. **Label M1:** next close > this close, a tie = no.
- **Folds** (`ielib.Pack.folds`): test months 2025-09..2026-12, 332 sessions; fit on up to 240 sessions strictly before the month (102 for 2025-09, full from 2026-04). **15 full months + 1 part month** (December stops at 12-24).
- **Gate before any fit: FULL within +-0.0005 points of I1's +0.3136%.** If it fails: stop and look for a build bug. If the cause is refetched bars, this pack is used and every T2 sentence carries both FULL numbers.
- **Prior close (PC)** = the prior session's last regular-session close from the same split-adjusted 1-min bars, as Hunch stores it. **Open (O)** = Hunch's session open (the open of the day's first 3-min bar).
  These are exactly the two prices inside v2's `gap`. A name without bars on the session just before has no `g_*` reading that day (counted).
- **Live** (paper): closed trades from 2026-10-06 to the last complete session, LR8 costs in (`with_cost_r`), run kind "paper", 1-min raw SIP bars. Live Graveyard always separate. **2-year screen:** see T3.
- Name classes as I5 (`../ind-rs/results/name_class.csv`, copied): 155 single stocks, 34 plain ETFs, 11 leveraged or inverse.
- Caveats: the 200 names were picked on late-2026 liquidity (survivorship); features are stored as float16; ex-dividend gaps are not removed; the first print of a day can be an odd lot before the opening auction.

## The 15 readings
At bar b's close, bars <= b only. datr = mean true range of the previous 14 sessions (at least 10), as I1's `v_datr`. **Gap day** = |O - PC| >= 0.25 datr (one fixed cut, used everywhere).
H(b), L(b) = the session's high and low through bar b. A touch of the prior close counts as a fill. P950 = I5's 09:50 anchor (last 1-min close of 09:45..09:49).

| # | Reading | What it is | Changes in the day? |
|---|---|---|---|
| 1 | `gap` | v2's own input: gap in %, clipped at +-30 | no |
| 2 | `g_datr` | gap in daily ATRs: (O - PC) / datr, clipped at +-20 (the arena's `gap_atr`) | no |
| 3 | `g_sig` | gap in 3-min bar-sigma units: 10,000 x ln(O / PC) / v2's bar sigma at b, clipped at +-50 | slowly |
| 4 | `g_abs` | absolute size: abs(gap %), clipped at 30 | no |
| 5 | `g_cat` (category) | big down (`g_datr` <= -1), small down, flat (not a gap day), small up, big up (>= +1) | no |
| 6 | `g_fill` | share of the gap filled so far at the extreme: up gap (O - L(b)) / (O - PC), down gap (H(b) - O) / (PC - O); 0 to 2; gap days only | yes |
| 7 | `g_fillc` | share filled at the close: (O - C) / (O - PC); below 0 = running away with the gap, 1 = back at the prior close; -3 to 3; gap days only | yes |
| 8 | `g_filled` (category) | down gap filled, down gap open, not a gap day, up gap open, up gap filled | yes |
| 9 | `g_since` | bars since the first fill, signed by the gap's direction: sign x (b - fill bar + 1); filled gap days only | yes |
| 10 | `g_reopen` (category) | after a fill: close back on the gap's side of the prior close ("re-opened") or through it, by gap direction (4 cells); everything else = 0 | yes |
| 11 | `g_pc_datr` | position against the prior close: (C - PC) / datr, clipped at +-20 (the arena's `from_pc_atr`) | yes |
| 12 | `g_state950` (category) | gap-and-go or gap-fade since 09:50: up gap and above P950 (go), up gap and below (fade), down gap and above (fade), down gap and below (go); not a gap day or unchanged = 0 | yes |
| 13 | `g_rank` | rank of the gap % among the names that had traded by 09:48, 0..1, average rank on ties | no |
| 14 | `g_spy` | market: SPY's `g_datr`, one number a day for all names | no |
| 15 | `g_breadth` | market: share of the names that had traded by 09:48 whose gap is above 0, one number a day | no |

- Not 15 independent ideas; Holm and the queue bar treat them as 15, the strict side. Readings 1-5 and 13 are one number per stock-day; 14-15 are one number per day.
- **Reference rows, counted, outside Holm, cannot make a WEAK:** `g_state_open` (reading 12 with the move since the open in place of the move since 09:50) and `g_qqq` (QQQ's `g_datr`).
- **Controls, not readings:** `ctl_fo` (% from the open) and `ctl_own950` (% since 09:50), nothing gap in them.
- Missing = its own cell in `Bin1`, the mean in the logistic parts. Categories enter the logistic parts as their numeric code, as in I1 and I5. Rows before a name's first trade of the day carry no reading.

## Statistics (all tests)
- Skill = 100 x (1 - loss / reference loss), for Brier (**primary**) and log-loss. 95% CI clustered by day (`ielib.skill`), always with the best day's share, the value without it and without the top 2 days.
- **Because a gap is one value per stock per day, every T1 and T2 number also carries the day-and-ticker t** (`rslib.robust`: two-way clustered by day and by ticker). Where the two t disagree about a pass, the sentence says so and the lower one is quoted first.
  Stock-days and days are printed next to the row count in every table.
- **T1 multiple testing:** two-sided p from the day-clustered t (331 df), positive skill required. Holm across the 15 (first step |t| >= 2.96).
  **Queue bar t >= 3.73** (15 indicators x 15 readings, Bonferroni); next to it the bar for today's queue of 20 x 15, about t 3.8.
- Every fit is run once with the fixed settings. A bug fix means a re-run, recorded in AMENDMENTS.md with both numbers. Anything not in this plan is marked [added] and counted.

## T1. Each reading alone
- Model `ielib.Bin1`, fixed: 20 training-quantile bins, shrink weight k = 2000 rows toward the training base rate; `g_cat`, `g_filled`, `g_reopen`, `g_state950` (and `g_state_open`) as categories. All training rows.
  k is the queue's setting and counts rows, not stock-days, so the once-a-day readings are shrunk very little; this is left as it is and said next to the results.
- Against the training base rate: Brier and log-loss skill, hit rate next to the majority rate, ECE (20 groups), calibration slope.
- **Controls (counted):** `ret1` alone, the per-ticker base rate (training up-rate by ticker, same k), `ctl_fo` alone, `ctl_own950` alone.
- **Three standing checks, all 15:** (a) **over the last bar:** 20 `ret1` bins x the reading's cells, k = 2000, against the `ret1`-only table; (b) **bounce:** the same model on the label
  "next bar's close > the close of its own first minute" (tie = no), against that label's base rate; (c) the scrambled placebo is in T2. Also, as I2-I5: the **tie check** (changed closes only).
- **Over the ticker rate, all 15** (trap 3; I1 ran it only for passes): p = logit(ticker rate) + logit(Bin1) - logit(base), scored against the ticker rate.
- **"Gap or just the move?"** the joint table over 20 bins of the own leg, against the own-leg-only table: `g_fillc` and `g_pc_datr` over `ctl_fo`; `g_state950` over `ctl_own950` (and `g_state_open` over `ctl_fo`).
- Holm over 15 is printed for the over-`ret1`, bounce, tie and over-ticker tables too. None changes the verdict, but **every sentence about a T1 pass carries those four numbers, the day-and-ticker t and the value without the top 2 days.**
- **Label fixed now (I5's):** if no reading passes Holm over 15 in the over-`ret1` table, a WEAK is written **"WEAK (last bar only)"**. **Scoreboard cell fixed now:** best of 15 alone and best of 15 over `ret1`, side by side.
  **Qualifier fixed now, in words only:** if no reading passes Holm over 15 in the over-ticker table, the verdict line adds "sorts names, not bars".
- **Splits of the same predictions (described, no verdict):** the 5 time buckets; hindsight SPY day type (terciles of SPY open-to-close, cut on the 332 test sessions only); the 3 name classes; gap days against the rest.
- Described: next-bar up / down / unchanged share by cell of the 4 categories and by `g_datr` and `g_fill` decile (deciles cut on each fold's training rows), full and first-minute label: 40 cells (200 by time bucket). A stand-out is "one of N cells".

## T2. On top of Hunch v2
Same v2-like model, settings, 1.0M training rows and seed 0 as I1 (micro half = mean of HistGradientBoosting 300 rounds, lr .04, 31 leaves, min leaf 5000, l2 1, no early stopping, and `ielib.LR` l2 100;
context half = `ielib.LR` l2 100 with ticker intercepts; logit mean of the halves). "v2-like", not v2.

| Version | Inputs |
|---|---|
| FULL | as v2 (gate above) |
| NO-GAP | FULL minus `gap` (context half; the only gap input v2 has) |
| PLUS | FULL + the 14 `g_*` readings (2-15) in both halves |
| PLACEBO | PLUS with the 14 scrambled by whole sessions (I2's method: one swap per fold, seed 0, train within train, test within the test month, no test session keeping its own; the 14 readings and 200 names stay together) |
| L-FULL | logistic parts only |
| L-size / L-fill / L-position / L-market | L-FULL + (`g_datr`, `g_sig`, `g_abs`, `g_cat`) / (`g_fill`, `g_fillc`, `g_filled`, `g_since`, `g_reopen`) / (`g_pc_datr`, `g_state950`) / (`g_rank`, `g_spy`, `g_breadth`) |

- 4 tree + logistic versions and 5 logistic-only ones: about 45 minutes of fits and 30 of bounce refits on 4 cores.
- **Primary: PLUS over FULL, FULL over NO-GAP** (the verdict), **and PLUS over PLACEBO**, paired on the same test rows, 95% and 97.5% CI; each with the day-and-ticker t and the value without the top 2 days.
- **PLUS over PLACEBO is an over-fitting control in one direction only:** above 0 is never quoted as evidence of information; only its failure is ("not told apart from scrambled columns"). PLACEBO over FULL (what 14 useless columns cost) is described.
- The four L-groups are against L-FULL and only describe where a gain sits. The two primaries are also printed by time bucket, name class and gap day / not (splits).
- **Bounce versions:** FULL, NO-GAP and PLUS refitted on the first-minute label; same paired skills. **Tie check** as I3 (no refit).
- **Forward check, scored once, no verdict weight** (`../ind-rs/code/t2_forward.py` adapted): logit(PLUS) - logit(FULL) of the December fold (fitted on the 240 sessions before 2026-12-01) added to the logit of the REAL live `p_v2`
  (`origin/mcf-data-hunch`, guesses, backfill rows out), against `p_v2` itself, on the live outcome. Two lines, counted as 2:
  (a) the 11 sessions 12-10..12-24 (seventh use), CI from t with 10 degrees of freedom; (b) the sessions 12-28..12-30 (third Explorer use): **per-session values and their sign only**, no interval.
  A session counts in (b) if its bars are complete and its guess file has a 15:51 bar; the list is written to `results/forward_sessions.txt` before scoring. If the live v2 model was refitted after 12-24, line (b) says so.

## T3. In setups
- **Reading at entry:** 1-min bars whose minute had ended by the signal time. O = the open of the stock's first regular-session 1-min bar that day; PC = the prior session's close; datr as above; gap day cut as above.
  **Live:** raw 1-min SIP bars of the traded day (`fetch_live.py`), PC and datr from daily SIP bars (I1's `t3_live_daily.py`, extended to the last session; GET, outside market hours);
  symbol-days whose prior close differs between raw and split-adjusted daily bars are dropped and counted. On the 200 Hunch names this gap is compared with the pack's `gap` (input against input, printed).
  **Screen:** the frame's own `gap` and `atr_d` columns, which are what the rules see.
- **Primary, side-signed** (higher = the trade goes with the gap): **x1 = side x gap %; x2 = side x `g_datr`.**
  **Described:** `g_fill` at entry (unsigned, gap days only), filled by entry yes / no (gap days only), side x `g_pc_datr`, `g_abs` (unsigned).
- **USES GAP** = an entry condition that is really evaluated for that setup reads the stock's own gap or its prior close. A word search is not enough. Kinds, recorded per setup:
  `threshold` (a test on `gap`, `gap_atr` or the gap's sign, in the module, a Workbench layer or a YAML `gap_le` / `gap_ge` prefilter); `rank` (the universe is the day's top names by |gap|: the SR- setups);
  `prior_close` (a test on `from_pc`, `from_pc_atr` or a level built from the prior close).
  **NOT** = everything else, including: gap code that the setup's own rule never runs (optional filters in the ST family); **intake caps that only remove extreme gaps (|gap| below a cap of 10% or more)**, flagged `intake_cap`;
  a weighted score in which the gap is one of several components, flagged `gap_in_score`; setups that read only a market gap, flagged `market_gap`. Exits do not count. Rules that cannot be read: "unknown", left out.
  Also recorded, information only: whether the rule fixes the trade with the gap, against it, or neither.
  **The list goes to `results/t3_live_rules.csv` before any R is loaded** (start from I5's 313-setup file; setups new since then are classed blind and added).
- **Decided now, on counts:** a group with fewer than 2 setups of >= 20 trades, fewer than 200 trades, or fewer than 20 traded sessions = "too few to test", still printed and counted.
- **Test:** as I1 (R after costs on x, both centred within setup, setups with >= 20 trades, x scaled to one within-setup sd and clipped at 5: slope in R per sd, day-clustered; top minus bottom within-setup third; AUC; how many setups lean each way).
  **Primary = 4 Live slopes** (x1, x2 times USES / NOT), **Holm over 4**, p from t with (days - 1) degrees of freedom.
- **For every result:** best day's share, without the best day and the top 2 days, the day t, without 2026-11-25, before / from ARENA 12-02, to 12-24 only, and the rule changes in the window (`results/t3_live_rule_changes.csv`, printed with every Live number).
  **For the 4 primary slopes:** the day-and-ticker t; **one trade per bet** (same stock, side, 5-min bar; the bet = mean R and mean x of its trades, centred within setup first); the **same-bar same-side control**.
- **Described subgroups (x1, x2):** USES `threshold` only; NOT without the `intake_cap` setups.
- **Wording rule:** "passes" only if Holm p < 0.05 on raw trades **and** the one-per-bet t is at least 2; otherwise "does not survive de-duplication". A setup that selects on the gap fixes its sign and narrows its range, so a flat slope there does not judge its rule.
  x1 and x2 are the same for every trade of one stock, side and day, so the day-and-ticker t and the one-per-bet row are the ones to read.
- **Live** and **Live Graveyard** separate, never pooled. **2-year screen** (screen costs, not LR8): the 200 Hunch names per `../ind-rs/code/RUNBOOK_T3.md` (scored months 2026-01, 02, 03, 08 and 09-01..15), labelled "2-year screen, 200 Hunch names"; never pooled. If it cannot be built: "not run", with the reason.

## T4. Stability
- **Months:** Brier skill per calendar month for the 15 readings, PLUS over FULL and FULL over NO-GAP. "Share of months positive" uses the **15 full months**; December is shown, not counted.
- **Horizon:** the 15 readings refitted on "close h bars later > this close" for h = 2 and 3, and on bar 2 alone and bar 3 alone, each against its own base rate; the h = 1 models scored at h = 2 and 3 for PLUS over FULL and FULL over NO-GAP.
- Time of day (gap is a morning indicator) is already a split in T1 and T2; no extra fit.

## Verdict rule (fixed; I1's with NO-GAP in place of NOVWAP)
"Incremental" = PLUS over FULL **or** FULL over NO-GAP; all conditions must hold for the same one of the two.
- **STRONG** = at least one reading passes the queue bar in T1, **and** incremental Brier skill with its 95% CI above 0 and at least **0.02%**, positive in >= 75% of full months (**12 of 15**), and it survives the bounce check (paired skill on the first-minute label, CI above 0).
- **USEFUL** = incremental CI above 0 and >= 60% of full months positive (**9 of 15**), but smaller, or partly bounce, or otherwise short of STRONG.
- **WEAK** = standalone skill only (at least one reading passes Holm in T1).
- **NONE** = neither.
- Gaps closed now: "partly bounce" = the first-minute skill is above 0 but its CI is not. If it is 0 or below, the gain is all bounce and cannot count as USEFUL; WEAK or NONE then applies. If log-loss has the opposite sign to Brier, STRONG becomes USEFUL.
- The setup result (T3) is printed next to the verdict and cannot raise it.

Printed next to the verdict, never raising or lowering it: "WEAK (last bar only)" and "sorts names, not bars" as fixed above, every control, split, described version, reference row, the day-and-ticker t and the forward check.

## Planned configurations
| Test | Always scored | Conditional | Count |
|---|---|---|---|
| T1 | 15 readings x (alone, bounce, tie, over `ret1`, over ticker rate) = 75; + 4 controls; + 3 own-leg tables; + 2 reference rows x 4 (alone, bounce, tie, over `ret1`) + 1 own-leg table = 9 | | 91 |
| T2 | 9 versions + 3 bounce + 3 tie + 2 forward | | 17 |
| T3 | 6 readings x 2 groups x (Live, Graveyard, screen) = 36; + 4 one-per-bet + 4 same-bar; + x1, x2 on 2 subgroups = 4 | | 48 |
| T4 | 15 readings x 4 = 60, + 2 comparisons x 2 horizons = 4 | | 64 |
| **Total** | **220** | **0** | **220** |

Splits of the same predictions (time, day type, name class, gap day, months), day / top-2 / 11-25 removals, before / after dates, other t-statistics and companion metrics of the same fit are not extra configurations. Dropped or failed ones are still counted.
Skeptics' checks are counted on top and labelled. The queue stood at 298 (I1) with I2-I6 running. 0 configurations were scored for this file.

## Changed or filled in against the brief
- 15 readings in the Holm family; the from-open state and QQQ's gap are reference rows outside it, so the family stays at 15.
- NO-GAP removes one input (`gap`); the other places the gap reaches v2 (ATR, RSI across the open) are stated, not removed.
- One gap-day cut (0.25 daily ATR) serves the category, the fill readings and the state; it was set without looking at any outcome and is not varied.
- The over-ticker table is run for all 15 (I1: passes only), and the tie check is kept as in I2-I5.
- T3 Live takes the prior close from daily bars, because the traded symbols go beyond the 200 names; the two prior closes are compared on the 200.

## Not allowed
As I1: no tuning after a result, no threshold, band or gap-size cut picked from the tables, no change to Hunch v2 (a side-by-side shadow variant needs the owner), no locked block, no orders.
And (rule 26): **no gap filter, vote or gate proposal for any setup from these samples, no exit change on gap-down short fades, no day-type language, nothing built on a time bucket or a subgroup.** PROPOSALS goes only to the Hunch synthesis.
