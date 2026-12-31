Educational only — not financial advice

# KH-09 Realised vs option-implied move on names the 09:50 who-moves list flags — PRE-REGISTRATION

Run KH-09, lane H (Move Hunt). Written 2026-12-31 about 14:50-15:20 ET, committed and pushed BEFORE any outcome is
scored. RESEARCH ONLY: no setup, exit, config, rule, workflow or account is changed; no orders. Prior work, dedup,
endpoint probe and data plan: `DISPATCH.md` in this folder. Templates: `../2026-12-31-KH-down-moves-up-days/`
(KH-06), `../2026-12-30-KH-afternoon-movers/` (KH-05), `../2026-12-30-KH-repeat-movers/` (KH-04).

**In plain words.**
1. At 09:50 a frozen ranker picks 50 names likely to make a big move today. For the ones with short-dated options,
   the option market also states a price for today's move (the at-the-money straddle). **SIZE:** do the flagged
   names move more, from 09:50 to the close, than their options charged for, compared with matched unflagged
   names that also have a straddle price?
2. **WHO:** does the 09:50 implied move, added to the nine 09:50 facts, put more of the day's 50 catalogue movers
   into the list?
3. **TRADE:** buy that straddle at 09:51 or later on flagged names and sell before the close, after the option
   cost model. **MCF trades stock, not options: this is a measurement, never a setup.** The sell side is shown
   only as the same number with costs on the other side.
4. The honest prior is negative: options as an MCF overlay were 0 of 206 cells (`research/options_1206/REPORT.md`),
   SPY's realised move was a median 0.73 x the implied move (above it on 35% of days), and for 11 megacaps "option
   prices already charge for" a predictable big day (`research/options_1201/intraday/REPORT.md`, 0 of 8).
5. 40 configurations are fixed below: 8 gated cells, the rest descriptive. "No lift" is a valid result.

**Configurations scored so far = 0.** Looked at before this file: DISPATCH.md (endpoint probe on 48 hand-picked
name-sessions: whether option bars exist; no outcome joined), KH-04 / KH-06 PREREG, BUILD and FROZEN text, the
header and first rows of `research/options_1206/out/spread_table.csv` and `liquidity_by_name.csv`, function names
in `options_1206/code/idlib.py` and `options_1201/data/optdata.py`. No implied move, ratio, recall with an option
fact or option return has been computed or read. Alpaca requests so far: 18 (dispatcher probe); this stage: 0.

## 1. Question, mechanisms, prior

**Mechanisms (each can fail).**
- *M1, the list knows something the straddle has not priced.* Option market makers price a name's day mostly
  from its history, the overnight state and scheduled events. The 09:50 list is built from the first 20 minutes
  (opening range, opening volume, gap). If quotes on single-name weeklies are slow to mark that in, flagged names
  realise more than implied, relative to matched unflagged names. **Falsified** if A1 (flagged minus matched
  control, in units of the implied move) is under +0.05 or fails its t bar.
- *M2, the sceptical prior: the straddle reprices inside the 20 minutes.* The same opening range and volume are
  public; implied volatility jumps by 09:50 and nothing is left. **Supported** if A1 fails while the stale
  control (yesterday's volatility, row DA7) shows a clear gap and the repricing row DA8 shows flagged names
  marked up more than controls.
- *M3, the option market is a better who-moves fact than the bars.* The implied move in ATR units carries
  information the nine facts lack (known events, expected news). **Falsified** if B1 is under +2.0 recall points.
  If yesterday's implied move does the same job (row DB3), the fact is a pre-open watchlist fact, not a 09:50 one.
- *M4, selection is not a trade.* Even a real SIZE edge does not pay a straddle after the spread.
  **Falsified** if C1 clears its bar.
- *Condition known at decision time (C3-MECH):* stock bars that START at or before 09:49, option bars that START
  at or before 09:49, prior sessions' bars, the contract listing (strike and expiry grid).

**Guardrail fences (rule 26).** No result is proposed as a gate or live filter on existing setups, a day-type
switch, a hedge or a sizing tilt. No limit-entry or fill-improvement work on option legs. Every report carries
the prior "options as an MCF overlay: 0 of 206 cells".

## 2. Data and source labels

| item | source label | note |
|---|---|---|
| Stock 1-min bars to 2026-10-05 | **2-year history bars** (`bars2y-2025-03` .. `bars2y-2026-10` release assets) | DEV + first 88 HOLDOUT sessions; survivor-biased tier |
| Stock 1-min bars from 2026-10-06 | **Live session bars** (`bars-2026-10` .. `bars-2026-12`) | last 53 HOLDOUT sessions; always shown apart |
| Universe, nine facts, catalogue, sessions | rebuilt with `../2026-12-30-KH-repeat-movers/code/build_kh04.py` (and KH-05 / KH-06 builders where imported) | KH-06 scratch is gone; row counts must match KH-04 BUILD (296,363 DEV / 164,756 HOLDOUT rows) |
| Option contracts (strike / expiry grid) | Alpaca `GET /v2/options/contracts` | `open_interest`, `close_price` and their dates are LAST values = look-ahead: dropped at parse, never stored |
| Option prices | **Alpaca option bars** (OPRA 1-minute trade bars, `GET /v1beta1/options/bars`) | only minutes with a trade; no historical quotes exist (404) |
| Option spreads | `research/options_1206/out/spread_table.csv` + `liquidity_by_name.csv` | 2026-12-04 snapshot: an ASSUMPTION for every earlier session, said with every cost line |
| Earnings | `research/earnings_cal_1222/earnings_calendar.csv` | usable from 2026-05-13: HOLDOUT-only flag, never a feature |
| Fund class | `research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv` | December 2026 snapshot; unknown class = not a common stock |

Every number is a **bar study** (2-year history bars + Live session bars + Alpaca option bars): not Live trades,
not a 2-year backtest, not Shadow, not Session replay. Engine label for option returns: **"KH-09 option-bar
straddle event study with the options_1206 cost model"** (the options_1206 pricing code path; no new simulator
for stock). The locked block 2024-11-01..2025-02-28 is never read: asserted on every stock file (min stamp >=
2025-03-01) and on every option request (start >= 2025-04-07; no contract call with an expiry before that).

## 3. Sessions and split (by date only; KH-06 `build/sessions.csv` reused unchanged)

| block | dates | good sessions | use here |
|---|---|---|---|
| warm-up | 2025-03-03..2025-04-04 | 25 | stock-side norms only; no option data |
| DEV-fit | 2025-04-07..2025-08-29 | 100 | fits the WHO rankers; history for "usual implied move"; never scored |
| inner purge | 2025-09-02..2025-09-08 | 5 | not scored (option data pulled for history only) |
| **DEV-score** | 2025-09-09..2026-05-21 | 175 | every DEV cell |
| purge | 2026-05-22..2026-05-29 | 5 | never scored (history only) |
| **HOLDOUT** | 2026-06-01..2026-12-23 | 141 (88 + 53 by tier) | scored ONCE by the holdout agent from the frozen spec |

A session counts for a lane only if it has option bars (section 8 floors). The holdout was scored once each by
KH-02..KH-06 for other targets: "unread for this target", not virgin. Sessions from 2026-12-28 are not opened.

## 4. The list, the option universe, the implied move (all fixed now)

**Flagged list L50(s).** KH-04's side-free ranker "B" exactly as built: nine facts (`atr_pct`, `ladv`, `prng`,
`rr5`, `pdv`, `gap`, `or20`, `rvol20`, `fo20`) as per-session percentile ranks over KH-04's eligible universe
E950(s), logistic, L2 C = 1.0. DEV-score: weights fitted on DEV-fit (KH-04's `fit_lr`). HOLDOUT: the FROZEN
weights `../2026-12-30-KH-repeat-movers/frozen/ranker_coefs.json` -> `holdout.main.B` (no refit). L50 = the 50
highest scores (ties A-Z); `rank` kept. "Unflagged" = rank > 100 (ranks 51-100 are a buffer, in neither group).
Target for WHO: KH-04's catalogue y = name in the day's top 25 up or top 25 down (CAT75, best 90-minute move
decided from 09:50). Tier-seam names (BITO, QID, RWM, SNDK, held out 15 sessions from 2026-10-06; KH-06 BUILD
item 6), `hist_gap` and `shock` flags as in KH-04; `hist_gap` rows get no implied move.

**Weekly-capable names (candidate set, to keep requests bounded).** Ten probe expiries, all non-monthly Fridays:
2025-04-11, 04-25, 07-11, 09-26, 12-12, 2026-02-27, 05-08, 07-31, 10-09, 12-11. A name is a candidate on session
s if it had >= 1 listed contract on the latest probe expiry dated <= s + 4 days. **Deviation from DISPATCH:**
only expiries within 8 calendar days are used; monthly-only names are out (probe: 0 of 11 traded both legs, and
scaling a 30-day straddle to 6 hours is mostly model).

**The 09:50 straddle, per candidate name and session.**
1. Spot S0 = close of the stock's bar starting 09:49.
2. Contract: standard contracts only (root = underlying, multiplier and size 100). Expiry E = nearest listed
   expiry with s <= E <= s + 8 calendar days. D = good sessions after s up to and including E (D = 0 is
   "same-day expiry"). Strike K = listed strike nearest S0 with both a call and a put (tie: lower).
3. Leg price = close of the leg's LAST bar starting 09:40..09:49 ET. Valid only if, for EACH leg: that bar
   starts at or after 09:45; trades summed over 09:40..09:49 (`n`) >= 2; price >= $0.05.
4. P = call + put. Staleness / basis rule (put-call parity): implied spot = K + call − put must be within
   0.25 x P of S0; and |S0 − K| <= 0.35 x P (at the money). A parity miss of more than 20% of S0 is listed as
   "price-basis mismatch" (split-adjusted pack against raw strikes).
5. Anything failing 2-4 = "no implied move": counted by reason, never filled in. OPTV(s) = names with a valid
   09:50 implied move.
6. One volatility σ: Black-Scholes (r = 0.04, no dividend; `options_1201/data/optdata.py implied_vol` logic)
   such that call(S0, K) + put(S0, K) = P at time τ_E.
7. **Time rule R1 (primary), in session units.** One close-to-close day = 1.0 unit of variance: overnight share
   0.25, the 390 trading minutes share 0.75 evenly. Today from 09:50 to 16:00: τ_today = 0.75 x 370 / 390 =
   0.7115. To expiry: τ_E = 0.7115 + D. Weekends and holidays add nothing. (Year = 252 units.)
8. **Implied move to the close** IM = value of an at-the-money straddle struck at S0 with σ and τ_today, divided
   by S0 (about 0.798 x σ x sqrt(τ_today)): the market's expected ABSOLUTE move 09:50 -> close. For D = 0 the
   time rule cancels (τ_E = τ_today) and IM is the straddle itself re-centred on S0.
9. Sensitivities (each a counted row): **R2** = calendar-clock time (6.17 hours over the hours to 16:00 on E;
   options_1206 `t_years`); **VWAP legs** = each leg's volume-weighted price over 09:40..09:49.
10. Derived facts, all known at 09:50: `im_atr` = IM x S0 / atr14; `im_rel` = IM / median IM of the name's valid
    sessions among its prior 20 good sessions (needs >= 5; else missing); `sig_prev` = σ from the prior good
    session's 09:50 straddle on an expiry >= s (stale control); `optn` = trades in the window, both legs.

**Realised move.** |r| = |S_close / S0 − 1|, S_close = close of the last stock bar starting 15:50..15:59 (none ->
dropped, counted). Ratio Q = |r| / IM, capped at 5; **X = Q − 1** (0 = the move matched its price; mean X > 0
before costs is what a straddle buyer needs). Same-day clean form: Q0 = |S_close − K| / P (payoff per premium, no
model), X0 = Q0 − 1, capped the same. Move Hunt form: MX = largest |high or low − S0| / S0 over bars starting
09:50..15:59 (a touch-and-return move pays a held straddle nothing; description only).

**Matched control (SIZE and TRADE).** For each flagged name in OPTV(s): same-session unflagged names in OPTV(s),
same D bucket (0 / 1-2 / 3+), same per-session tercile of `im_atr` among OPTV(s); the 3 nearest by |ln IM
difference| (ties A-Z; fewer than 3 -> all; none -> the flagged name is dropped and counted). Controls therefore
also have a 09:45+ print: having a print is itself a busy-name signal and must not be the edge.

**Exclusions and flags (shown apart, never silently dropped).** Earnings: `earn_today` (event between the prior
16:00 and 09:50) and `earn_to_exp` (event after 09:50 and before the expiry: the straddle prices the event, so R1
overstates today's share); HOLDOUT only, DEV has no calendar. Leveraged / inverse funds and non-common names by
`classes.csv`. Non-standard (adjusted) contracts dropped. Bar tier on every holdout row.

## 5. Lanes and the configuration list (COUNTED)

Per-session value of a difference cell = mean over flagged names of (name's value − mean of its controls);
sessions with fewer than 3 such names are left out of that cell (counted).

### Lane A — SIZE (4 gated + 16 descriptive = 20)

| # | cell | per-session value | side |
|---|---|---|---|
| **A1 = P0-SIZE** | flagged vs matched, all expiries <= 8 days, R1 | X(flagged) − X(controls) | > 0, floor +0.05 |
| A2 | same-day expiry only, no model | X0(flagged) − X0(controls), D = 0 names | > 0 |
| A3 | share beating the price | share with Q > 1, flagged − controls, points | > 0 |
| A4 | level | mean X of flagged names (against 0, no control) | > 0 |

Descriptive (no gate, none can become a finalist): DA1 A1 under R2 (1) / DA2 A1 with VWAP legs (1) / DA3 A1 with
the other matching: D bucket x `atr_pct` tercile x price tercile, 3 nearest by `ladv` (1) / DA4 A1 uncapped (1) / DA5 MX / IM, flagged − controls (1) / DA6 levels table: mean and median Q,
share Q > 1 for flagged, buffer, unflagged, SPY and QQQ beside the 0.73 / 35% anchor (1) / **DA7 stale control:**
A4 and A1 with `sig_prev` in place of σ (1) / **DA8 repricing:** ln(σ / `sig_prev`), flagged − controls (1) /
**DA9 shuffled-session placebo:** session s scored with the L50 of another session at least 10 good sessions
away (20 seeds; a name effect, not today's information) (1) / DA10 control against control (each flagged name's
first control against its others) (1) / DA11 A1 by rank 1-10 / 11-25 / 26-50 (1) / DA12 A1 by D bucket and by
spread list A-C / D / none (1) / DA13 holdout only: A1 and A4 without `earn_today` and `earn_to_exp` names (1) /
DA14 A1 without leveraged / inverse funds; class-known common stocks only (1) / DA15 holdout only: A1, A4 by
bar tier (1) / **DA16 salvage window:** names with no valid 09:50 straddle but both legs printing within 3
minutes of each other in 09:50..10:29: straddle at that minute, horizon from that minute, same rules (1).

### Lane B — WHO (2 gated + 10 descriptive = 12)

Sub-universe = OPTV(s) only for BOTH rankers (coverage must not pass as skill). Nine facts keep their E950-wide
percentile ranks; `im_atr` and `im_rel` are percentile-ranked inside OPTV(s) (missing -> 0.5, counted). Rankers:
logistic, L2 C = 1.0, no search. **F9o** = nine facts refitted on OPTV rows (baseline, not handicapped);
**F9o+IM** = nine facts + `im_atr` + `im_rel`. DEV: fit on DEV-fit, score on DEV-score. HOLDOUT: refit on all 280
DEV sessions, weights hashed at the freeze. Movers = catalogue names (y = 1) inside OPTV(s); sessions with fewer
than 5 are left out (counted).

| # | cell | per-session value | floor |
|---|---|---|---|
| **B1 = P0-WHO** | recall@50 | movers in the top 50 of F9o+IM − of F9o, / movers in OPTV(s), points | **+2.0 points** |
| B2 | proportional list | the same at K(s) = round(50 x OPTV(s) / E950(s)), minimum 5 | > 0 |

If the median OPTV(s) on DEV-score is under 200 names, a 50-name list is over a quarter of the universe: B1 is
then labelled "list too large" and **B2 carries the WHO verdict with the +2.0 floor** (decided now, on a count).

Descriptive: DB1 `im_atr` alone; `im_rel` alone (2) / **DB3 stale:** yesterday's `im_atr` and `im_rel` (from
`sig_prev`) in place of today's (1) / DB4 whole universe E950: nine facts + has-straddle mark + IM facts
(missing 0.5) against nine facts + has-straddle mark, recall@50 of all 50 movers (1) / DB5 levels: recall and
precision of F9o, F9o+IM, `im_atr` ranked alone, random; coefficient table (1) / DB6 reverse: inside L50 ∩ OPTV,
P(y) for `im_atr` above − below the DEV-score median (1) / DB7 noise placebo: F9o + one within-session-shuffled
feature, 20 seeds (also the MDE line) (1) / DB8 holdout only: B1, B2 by bar tier (1) / DB9 B1 without leveraged
/ inverse funds (1) / DB10 holdout only: B1 without `earn_today` names (1).
**Deviation from DISPATCH:** no ratio to a bar-based range forecast (KQ-01) is built; `im_atr` is that ratio
with ATR as the forecast.

### Lane C — TRADE (2 gated + 6 descriptive = 8). A measurement: MCF trades stock.

**Trade form.** One long straddle per event, same contract as section 4, no delta hedge, equal premium per
trade. Tradable set = name has rows in `spread_table.csv` for bucket W at delta 0.5 and is on list A / B / C
(weekly at-the-money spread <= 10%; 12-04 snapshot = a look-ahead choice of names, stated with every line).
- Entry: each leg at the volume-weighted price (`vw`) of its first bar starting 09:51..09:59; both legs needed,
  within 3 minutes of each other; else dropped, counted. Never before 09:51.
- Exit: each leg at the `vw` of its last bar starting 15:45..15:59. One leg silent -> put-call parity from the
  other leg and the stock's close of that minute (floor $0.01), flagged. Both silent: same-day expiry -> intrinsic
  from the stock's 15:59 close; otherwise dropped, counted.
- Costs every leg, each side: price x (table spread % x 1.5) / 200 + $0.05 a contract ($0.0005 a share), the
  options_1206 model (`idlib.half_spread`, `FEE`); bars are treated as mid. Beside it "tight" = x 0.5
  (comparison only) and the before-cost number.
- Value = (exit − entry − costs) / entry premium, in %. Per-session mean, then the mean over sessions.

| # | row | what |
|---|---|---|
| **C1 = P0-TRADE** | long straddle, L50 ∩ tradable set, 09:51+ -> close | % of premium after the cost model |
| **C5** | selection edge | C1 − the same straddle on its matched unflagged tradable controls (section 4 matcher inside the tradable set) |
| C2 | all names with a spread row (lists A-D) | as C1 |
| C3 | the one exit variant: out at 11:30 (legs' last `vw` bar starting 11:20..11:29), no hedge | as C1 |
| C4 | same-day expiry only | as C1 |
| C6 | the mirror: SELL the C1 straddle, costs on the other side | description: mean, worst day, worst name; undefined risk, never proposed |
| C7 | C1 on the tight cost line | comparison only |
| K1 | coverage funnel a session | L50 -> weekly-capable -> valid 09:50 straddle -> tradable set -> entry print -> exit print; and catalogue movers at each step |

**Total: 20 + 12 + 8 = 40 configurations** (8 gated: A1-A4, B1, B2, C1, C5). Anything added later is labelled
"exploratory, post-hoc", counted, and cannot be a finalist. Nothing is re-windowed or re-thresholded.

## 6. Statistics (every row of every lane)

n (name-sessions or trades), sessions, mean of per-session means, mean w/o best day, w/o top 2 days, best-day
share, **day-clustered t** (t of the per-session mean, `mcf/analytics/robust.py day_t`), and beside it a carry t
(Newey-West, 5 session lags). No per-row t. Levels printed beside every difference. Each analyst prints an MDE
line first (2.49 x sd / sqrt(sessions): A from the control-against-control row DA10, B from DB7, C from the
control straddles) before any cell mean.

## 7. Pass bars and verdicts

**t bars (day-clustered; the carry t must clear the same bar).** DEV bar **2.72** = sqrt(2 ln 41) (all 40
configurations). HOLDOUT bar **2.50** = Bonferroni, one-sided 5% over the 8 gated cells; all 8 are always scored
on the holdout, no finalist selection. Any other holdout row is description: a surprise (including a strongly
NEGATIVE A1, "flagged names are over-priced") needs |t| >= 3.2 and is a lead for a new pre-registration only.

**SIZE — only A1 gives the verdict.**
- S1. HOLDOUT A1 >= +0.05 with t >= 2.50; DEV-score A1 > 0 with t >= 2.72 (same sign on both blocks).
- S2. HOLDOUT A1 > 0 w/o best day and w/o top 2 days; best-day share < 50%.
- S3. HOLDOUT A1 > 0 on both bar tiers.
- S4. Beats the price outright: HOLDOUT A4 > 0 with t >= 2.50 and DEV-score A4 > 0.
- S5. Clean line agrees: A2 > 0 on both blocks; A3 > 0 on both blocks.
- S6. Not a name effect, not the matcher: HOLDOUT DA9 under half of A1; DA10 inside ± 0.03.
- S7. Not the model, the print or earnings: HOLDOUT A1 > 0 under R2 (DA1), with VWAP legs (DA2), with the other
  matching (DA3) and without earnings names (DA13).

| SIZE verdict | rule |
|---|---|
| **PASS** | S1-S7. Output = a PROPOSAL only (a forward paper measurement on new sessions with live option quotes); never a setup, gate or filter |
| **PROMISING** | S1-S3 hold, any of S4-S7 fails. Worded by the failure: S4 "less over-priced than other names, still not above the price"; S5 "depends on the time rule"; S6 "the same names every day"; S7 "model / print / earnings" |
| **FAIL** | any of S1-S3 fails: "priced: the 09:50 straddle already charges for the list". With DA7 / DA8 it says whether the repricing happened that morning |

**WHO — only B1 (or B2 under the "list too large" rule).**
- W1. HOLDOUT >= +2.0 points with t >= 2.50; DEV-score > 0 with t >= 2.72. W2. HOLDOUT > 0 w/o best day and
  w/o top 2 days; best-day share < 50%. W3. HOLDOUT > 0 on both bar tiers. W4. The other gated WHO cell > 0 on
  both blocks. W5. Not funds or earnings: HOLDOUT DB9 > 0 and DB10 > 0.
- **PASS** = W1-W5 (a PROPOSAL: an option-implied-move fact for Move Hunt / Kestrel-M, with its data cost; if
  DB3 gives at least two thirds of the lift it is worded "known yesterday: a pre-open watchlist fact").
  **PROMISING** = W1-W3 hold, W4 or W5 fails. **FAIL** = any of W1-W3 fails (if > 0 with t >= 2.50 but under
  +2.0 points: "FAIL — real but too small for a 50-name list").

**TRADE — C1 with C5.**
- T1. HOLDOUT C1 > 0 after the cost model with t >= 2.50; DEV-score C1 > 0. T2. HOLDOUT C1 > 0 w/o best day
  and w/o top 2 days; best-day share < 50%. T3. HOLDOUT C5 > 0 with t >= 2.50, DEV-score C5 > 0, and > 0 w/o
  best day. T4. HOLDOUT C1 > 0 on both bar tiers.
- **PASS** = T1-T4 (it would be the first positive option line in MCF: full skeptic treatment; output = a
  PROPOSAL for a forward paper measurement, nothing else). **PROMISING** = T3 holds, T1 or T2 fails: "a
  selection edge over other straddles, not a trade after the spread". **FAIL** = T3 fails. C6 never gives a
  verdict.

**Run verdict** = the three lane verdicts side by side; the headline is SIZE (the area's question). Lanes are
never averaged.

**INFRA (no verdict for the lane; checked on COUNTS before any score).**
- All: fewer than 150 DEV-score or 120 HOLDOUT good sessions with option bars; KH-04 row counts not reproduced;
  any stock file with min stamp before 2025-03-01 or any option request before 2025-04-07; any feature or
  implied move that changes when bars starting at or after 09:50 are removed; more than 2% of valid straddles
  being "price-basis mismatch" after the rule.
- SIZE: median flagged names with a valid straddle and a control under 5 a session; fewer than 120 DEV-score or
  100 HOLDOUT sessions with >= 3 such names; fewer than 800 DEV-score or 600 HOLDOUT flagged name-sessions;
  more than 20% of flagged valid names without a control. A2 alone: fewer than 25 DEV-score or 20 HOLDOUT
  sessions with >= 2 flagged same-day names (S5 then rests on A3; best SIZE verdict PROMISING).
- WHO: median OPTV(s) under 100 names; fewer than 120 DEV-score or 100 HOLDOUT sessions with >= 5 movers in
  OPTV(s); fewer than 60 DEV-fit sessions with option bars.
- TRADE: fewer than 30 sessions with >= 1 trade on either block, or fewer than 300 DEV-score or 250 HOLDOUT
  trades = "not measurable"; more than 25% of entries dropped for a missing print or more than 20% of exits by
  parity. C5: more than 30% of trades without a control.

## 8. Builder, analysts, freeze, skeptics

**Builder** (`code/build_kh09.py`, `code/check_build09.py`; scratch `/home/user/kh09-scratch`, under 4 GB).
Prints COUNTS only. Rebuilds the KH-04 universe; makes both L50 lists; pulls contracts and option bars (GET
only; bulk pull only after 16:05 ET at <= 110 requests a minute with back-off on 429; before 16:05 a smoke test
of at most 3 sessions under 60 a minute; hard cap 12,000 requests, counted). The HOLDOUT option pull is a blind
fetch: no outcome is joined or printed. Writes `opt09*`, `universe09*`, `controls09*`, `trades09*` as full +
`*_dev` + `*_holdout`, `build/build_counts.json`, `build/check_build.json`, `BUILD.md`.

**Who may open what.**
- **Analysts A (SIZE), B (WHO), C (TRADE): `*_dev` files only**, DEV-score for scores. A -> `ANALYST_A.md`;
  B -> `ANALYST_B.md`; C -> `ANALYST_C.md`, plus an independent rebuild of A1 on DEV (within 0.01).
- **Holdout scorer:** reads the three analyst files, freezes (`code/freeze_holdout.py`: WHO weights refitted on
  280 DEV sessions and hashed, script sha256, `FROZEN.md`, commit + push), THEN one holdout run ->
  `HOLDOUT.md` + `holdout/*.csv`. No second look.
- **Two skeptics, after the holdout, all files:** their numbers win where they disagree.
  - *Leak / data skeptic:* option bars starting at or after 09:50 in an implied move; the bar stamp convention
    (UTC, start of minute, EDT / EST); look-ahead through `open_interest` / `close_price`, the probe-expiry
    candidate rule, the 12-04 spread lists and the class snapshot; split-adjusted stock prices against raw
    strikes; adjusted contracts; the holdout opened before the freeze; the locked block; the 2026-10-06 seam.
  - *Statistics / costs skeptic:* rebuild A1, B1, C1 from the builder files; print selection (does "has a
    09:45+ print" drive it); the cap at 5 and one-name / one-day carry; R1 against R2 and against a measured
    intraday variance profile; whether trade bars are mid (bid / ask bounce at entry and exit) and whether
    12-04 spreads understate 09:51 spreads on 2025 sessions; the 41 / 8 test counts against rows printed;
    survivorship by tier; earnings weeks.

## 9. Controls and placebos (all counted above)

Matched unflagged optionable names (A1-A3, C5); the shuffled-session placebo (DA9); yesterday's implied move as
the stale-information control (DA7, DA8, DB3); control against control (DA10); the noise feature (DB7); the
has-straddle mark as its own baseline (DB4); the other matching (DA3); the short mirror (C6); SPY / QQQ beside
the known 0.73 / 35% anchor (DA6).

## 10. What this study will NOT do

No entry or decision before 09:50; no option entry before 09:51. No delta hedge, no spreads, condors or other
structures (options_1206), no expiry chooser (options_hold_1206), no open-interest or gamma reading (KQ-05), no
expiry-calendar effect (Explorer B19 / B22 / B77 / B81), no limit-entry work. No gate, filter, switch, hedge or
sizing tilt. No read of the locked block. No second look at the holdout. No change to any setup, config,
ledger, backlog, inbox or account by this stage. A PASS only proposes.
