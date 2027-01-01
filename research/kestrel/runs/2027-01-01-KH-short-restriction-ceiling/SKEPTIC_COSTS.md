Educational only — not financial advice

# KH-16 How much of the day's big down-moves can a short seller take? — SKEPTIC (tradability and costs)

Run 2027-01-01-14 KH, lane H (Move Hunt), area KH-16. Written 2027-01-01 about 16:45 ET (market holiday), after the
holdout was scored once. Job: try to break the result on tradability and costs. Nothing was re-tuned, no holdout cell
was re-scored under a new definition as a verdict, nothing was committed. RESEARCH ONLY: no order, no config, setup,
rule or workflow touched.

**Sources (every number carries one).** *bar study* = the builder's panel (HOLDOUT; Live session bars, 53 sessions
2026-10-06..2026-12-23, 52 with a dated borrow flag; 2-year history bars, 88 sessions, survivor-biased, shown
apart). *Live* = the paper journal `journal.db` of the `mcf-data` branch (workflow key `primary`, display name
Testing H), run kind paper, short trades 2026-10-06..2026-12-23 (56 sessions incl. the three short / half-day
packs; rows from 2026-12-24 not read), R on ONE LR8 basis (`mcf.costs.cost_r_lr8`, code branch affd70e0).
*SIP quotes sample* = 812 read-only Alpaca historical quote requests (GET, 45 a minute, keys from the environment,
never written), Live-tier holdout sessions only. Locked block not read. MarcoFlow: 0 requests. Rule-change context
for the Live rows: LR8 booked from 2026-11-12 (earlier rows re-costed to the same basis), ARENA rulebook from
2026-12-02 (1R halved, −2R per-setup stop everywhere): the Live window mixes both, so Live R here is a level
check, not a setup result.

**Everything below is post hoc and exploratory: 114 statistic rows scored by six scripts (17 + 10 + 50 + 27 + 6 +
4), on top of the run's 80 registered rows (318 written). None can be a finalist, a gate or a backlog card.**

## In plain words (what broke, what held)

1. **The arithmetic is right.** Every headline cell reproduces to the digit and nothing is counted twice.
2. **The word "takeable" is too generous.** The 95% / 89% ceiling is for one list (liquid, ATR-ranked), at each
   row's best minute chosen in hindsight, against two of the three things that stop a live short. On the stored
   Live catalogue it is about 85-87%; on the %-ranked lists 56% and 38%; and at 09:51 the spread gate, which the
   run did not apply, removes more than half of the names that pass restriction and borrow.
3. **The restriction does not forbid shorting, only selling at or under the bid.** Counting a resting sell above the
   bid as possible, lane C's primary cell falls from 16.6 to 8.9 points, under its bar. The PASS is true only for
   market shorts, which is how MCF routes every entry.
4. **The lane-C pass leans on funds.** On common stock alone (the only class the research short form trades) it is
   9.2 points and does not clear the gate.
5. **The trade form's "after LR8" number is not on the Live cost basis.** LR8 sits on top of fills that already
   crossed the spread; a bar open did not. On the Live basis the form is about −0.29R to −0.33R, and about −0.4R to
   −0.5R if the wider 09:51 spreads of the sampled movers hold for the whole list. Still negative either way.
6. **Paper fills restricted shorts.** 200 of 1,779 Live short trades (11%) were entered while the name was under
   the restriction by the bar proxy, 157 of them at or under the bid. That part of the Live short record could not
   have been taken as routed. This is Explorer B28's audit; here it is a count.
7. **What held against attack:** the dated borrow flag (identical to the Live gate on 2,351 of 2,351 symbol-days),
   lateness and staleness of the snapshot, spreads around the trip (no blow-out), bad prints (no effect).

## Findings

Severity: **breaks** = the claim as worded cannot be used; **weakens** = stands with a narrower wording or a
corrected number; **cosmetic** = wording / detail; **holds** = attacked, survived.

| # | severity | finding | claimed | corrected (mine) |
|---|---|---|---|---|
| 1 | holds | Recount and double-count check of the ceiling cells (bar study, Live session bars) | A1 4.66, A2 6.11, TAKE 89.36, whole-day 17.62 / 41.82, C1 16.63 / 10.82, C-T2 −0.093 / −0.151 / −0.287 | identical to the last digit. One row per name-session; blocked 4.67 + after-trip part of free rows 1.70 = 6.37 pooled; blocked 4.82 + not borrowable 6.34 − both 0.67 = 10.49 pooled (52 sessions). No double count inside a list. Lists overlap (65% of D950 rows are also CAT rows): numbers of different lists must never be added |
| 2 | **breaks** ("takeable") | The ceiling leaves out the Live spread gate. SIP quotes sample at the 09:51 entry minute, lane-C names (on the list, top 50, 1R left) that pass restriction and borrow: median spread 21.2 bp, mean 30.1 bp, mean spread 0.37 of the 1R stop distance; **42.7% pass the live gate** (spread <= 30 bp AND <= 25% of the stop distance; 110 names, 46 sessions; mean of sessions 46.3%, se 5.9; 68% pass the 30 bp rule alone) | C2c: 4.79 takeable names a session; "89% takeable" | **about 2.0-2.2 names a session** are takeable AND pass the gate; of the 300 names, 83% pass restriction + borrow and **about 35%** all three. Caveat: stop distance = the trade form's 0.25 x atr14, one point reading per name, a sample |
| 3 | weakens | TAKE (restriction + dated borrow) exists only for the liquid ATR-ranked list; the other lists got the restriction alone (bar study, Live session bars, 52 sessions) | 89.36% (D950) | CAT 89.47% (w/o best 89.26, top 2 89.05). **D950pct 56.4%** (55.6 / 54.9; interval 51.1 .. 61.7). **W950pct 38.1%** (37.2 / 36.5; 32.5 .. 43.8; 75% of that list's size has no common-stock label, so it is mostly funds and unknown names) |
| 4 | weakens | The stored Live catalogue (the list the registry row names; Live list, Live session bars) was given a restricted share only | 7.80% of rows restricted (`all`) | `all`: **85.4% of rows / 87.1% of size takeable** (466 rows with a flag, 20 sessions); rows decided from 09:50: 83.6% / 85.0% (171 rows). `tradable`: 84.7% / 85.9% (478 rows, 21 sessions). Not borrowable: 9.9% / 13.0% of rows |
| 5 | weakens | "Ideal entry" is the hindsight-best minute, the most favourable time to read the restriction (bar study, Live session bars, 53 sessions; share of D950 size) | blocked 4.66 (takeable 95.3%) | restricted already at 09:50: 4.37; at the ideal entry 4.66; at some minute of the move 9.62 (w/o best 8.89, top 2 8.46); **at some minute of the session 12.56** (11.88 / 11.37; interval 9.5 .. 15.6); restricted some minute of the session or not borrowable 17.2 (13.5 .. 20.9; 52). Honest range for "restriction only": 87% to 95% |
| 6 | weakens | C1's PASS holds for MARKET shorts only. Rule 201 stops a short sale at or under the national best bid; a sell priced above the bid stays legal. Counting a restricted name as reachable when a resting sell at the entry bar's close is traded through within 15 minutes (the run's own C6 bound) | C1 16.63 (t 3.66 / 3.69), PASS | **8.88 points** (23 of 300 names; pooled 7.67; w/o best 7.10, top 2 5.99; t 1.46 against 5; interval 3.7 .. 14.1): under the 10-point bar and the t gate. 34 of the 38 restricted names fill in 15 minutes, 28 in 1 minute; the restriction's own part falls from 10.8 to 1.5 points. Fence: fills pick the bounces (C7) and limit entries are a rule-26 ask-first topic; this is a bound, not a proposal |
| 7 | weakens | C1 mixes funds into a list whose traded form is common stock only | 16.63; "one third is the borrow flag" | **common stock only: 9.24 points** (28 of 251 names, 51 sessions; pooled 11.16; w/o best 7.92, top 2 7.21; t 1.93; interval 4.9 .. 13.5): under the bar and the gate. Of the 13 borrow-only names 12 are not common stock (SH, SDS, SPDN, SOXS, UVIX, BOIL and unclassified names); on common stock the borrow flag removes 1 name in 52 sessions |
| 8 | holds | Borrow snapshot late / stale / one broker's morning reading | C1 16.63; TAKE 89.36 (89.46 without late) | C1 without the 4 late-built sessions 16.28 (t 3.40); without late and stale 16.92 (t 3.40); with the PREVIOUS day's snapshot 15.73 (t 3.89). Live `not shortable/ETB` skips against the same-day snapshot: **2,351 of 2,351 symbol-days agree**; against the previous day's: 53 of 2,290 differ (2.3%). The flag itself flips on 5.4% of names every day (263 a day, both ways) |
| 9 | **breaks** (the "LR8" label of the trade form; sign unchanged) | LR8 (`mcf.costs`) is built to sit on top of paper fills that already crossed the spread and slipped past the stop. Applied to a bar open it leaves both out. The formula itself matches `mcf.costs` | C-T2 −0.093R "after LR8" (2,038 trades, 52 sessions, t −1.52) | Live basis = the run's own "at the quote" row, **−0.287R** (w/o best −0.305, top 2 −0.323, t −4.37), plus the paper broker's slip past the stop (588 Live short stops: median 4.0 bp, mean 6.3 bp): **−0.316R / −0.333R** (t −4.70 / −4.89). With the 09:51 spread of the sampled movers (half-spread 15.1 bp against 7.0 bp in the 11:21 table for the same names: 2.15x on means, 1.70x median) applied to the whole list, an extrapolation: −0.42R / −0.51R. Rows that pass the spread gate on the 11:21 table (1,491 trades): −0.131R LR8 (t −2.29), −0.265R at the quote. For scale, Live: all paper shorts of the account −0.100R LR8 (1,779 trades, 56 sessions; w/o best −0.146, top 2 −0.177; day t −2.56) |
| 10 | cosmetic | Cost line of the trade form | "cost per trade LR8 3.12 bp = 0.042R" | that is the no-stop cost; the LR8 cost actually applied averages **0.064R** a trade (51.7% stop exits pay the stop cost); strict 0.122R, at the 11:21 quote 0.258R; median 1R = 72.6 bp |
| 11 | weakens | M4 "not shown" rests on a row that could not test it (10 events: KH-06's own filter had already removed restricted names). The comparison M4 describes, top-50 common names with the restriction ignored against the same list without restricted rows (bar study, paired by session) | M4 +0.0013R (t 1.26): not shown | Live session bars: **−0.016R** (176 restricted of 2,236 trades, 52 sessions; t −1.09; interval −0.045 .. +0.013), at the quote −0.025R (t −1.67). 2-year history bars: −0.011R (265 of 3,749, 88 sessions; t −1.19), at the quote −0.017R (t −1.84). M4's sign in 4 of 4 cells, none significant. The restricted rows "if they could be sold": Live +0.118R (176 trades, 43 sessions; w/o best +0.039, top 2 −0.012; best-day share 69%; day t 0.18); 2-year +0.066R (265 trades, 72 sessions; w/o best +0.002, top 2 −0.039; best-day share 97%). Verdict: untested by the registered row; direction as predicted, size about 0.01-0.025R, carried by one or two days |
| 12 | **new fact** (relevance to B28; not an audit) | The paper broker fills market shorts in restricted names. Live, 2026-10-06..12-23 | "MCF's live path has no restriction check" (finding only) | **200 of 1,779 Live short trades (11.2%), on 39 of 56 sessions, were entered while the bar proxy says restricted** (101 carried from yesterday, 29 opened under, 70 tripped earlier that day); **157 of the 200 filled at or under the signal-time bid**; 0 journal rows carry a rejection or restriction reason. Every entry is a market order (`MarketOrderRequest`, `alpaca_broker.submit_bracket`). Their R after LR8: −0.153R (200 trades, 39 sessions; w/o best −0.224, top 2 −0.260; total −30.6R of the account's −177.6R short total; day t +0.49: session means are about zero, the loss is trade-weighted); free names −0.093R (1,579 trades; day t −2.59). By state: carried −0.455R (101 trades, 22 sessions; w/o best −0.497; day t −0.10), opened under +0.128R (29 trades; w/o best −0.062), tripped earlier +0.167R (70 trades, 16 sessions; w/o best +0.098, top 2 +0.009; best-day share 50%). Most affected setups: MF2-open-rsimidhi-flowsell-FD 39 of 111, MF4-h40-open-flowsell-FD 33 of 126, L3-gap-slope-fromopen-FD 42 of 412. 26.6% of Live short signal rows (3,737 of 14,048) are in restricted names; the borrow gate removes 45.8% of those against 15.3% of the others |
| 13 | cosmetic | "No restriction check" / "the live path caches the flag per session" | as worded | no CENTRAL check in the runner or the broker; two setups carry their own guard (`research_setups.py` lines 117 and 154: the 09:49 close at or under 0.90 x the prior close), which misses carry-over and low-based trips. The borrow list is re-read every 60 minutes (`shorts.borrow_refresh_min`), not once; no measured effect (finding 8) |
| 14 | holds | Spreads of −10% names around the trip (SIP quotes sample: 110 Live-tier trips and their first matched control, 24 sessions) | not measured | tripped names: median 12.8 bp the minute before, **12.1 bp the minute after**, 13.7 bp five minutes after (mean 19.0 / 16.6 / 18.5); controls 11.1 / 10.2 / 12.9 bp. Paired trip − control, minute after: +1.9 bp (day t 0.67). Spread as a share of 1R: 0.05 median for tripped names; 14.5% of them over 30 bp against 20.9% of controls. No blow-out at the line. Restricted lane-C names at 09:51: median 20.5 bp, 60.5% pass the gate (38 names) |
| 15 | weakens | The whole-day numbers count the overnight gap as fall "after the trip" (bar study, Live session bars, 53 sessions) | 17.62 (ATR-ranked) / 41.82 (%-ranked) of the whole-day fall after the trip | 41.4% / 42.2% of the whole-day fall IS the overnight gap and 54.3% / 54.9% is done by the 09:49 close, before any entry. 43% / 41% of the "after the trip" size is the gap of carried and opened-under names. On the intraday fall alone: **15.1 / 40.5**. The %-ranked reading stands; "whole-day fall" is mostly not an intraday move |
| 16 | cosmetic | Bad prints | none stated | the largest Live D950 row (HDV 2026-12-11, 7.87 ATR) is one bar's wick (low 26.69, bar open and close 29.68) and also trips the proxy. Wick rows: 4 of the 399 D950 rows that have a stored path (30% coverage). Without them A1 4.66, TAKE 89.49: no effect |
| 17 | cosmetic | Rule text "from memory" | PREREG 4a | checked against the SEC's Rule 201 FAQ summary (web search): trigger = 10% under the prior close as determined by the LISTING market, rest of that day and the next day, re-trigger possible, short sales allowed above the national best bid. The proxy uses consolidated 1-minute lows and the daily-pack close, not the listing market's prints; A15 (16.7x) is the only outside check. How Alpaca treats a market short in a restricted name (reject or re-price) is NOT documented where reachable (forum.alpaca.markets is outside this session's allowed hosts): unknown, to be confirmed before live money |

## What the restriction forbids, and how MCF routes shorts (read-only, code branch affd70e0)

- Rule: no short sale at or under the national best bid once a name has traded 10% under the prior close, that day
  and the next. A sell priced above the bid is legal. So every "blocked" number in this run is a ceiling for
  MARKET shorts; for a resting sell the restriction removes almost nothing (finding 6) but the fills are adverse.
- `mcf/execution/alpaca_broker.py submit_bracket`: every entry, long or short, is a `MarketOrderRequest` (bracket
  or one-triggers-other). A short is a market sell: exactly the order type the rule stops.
- `mcf/execution/runner.py` (lines 1818-1832): the short gates are shorts enabled, split-tape gate, and
  `broker.can_short` = shortable AND easy-to-borrow, list re-read every 60 minutes. No restriction test.
- `mcf/strategies/research_setups.py` lines 117, 154: two setups skip a short when the 09:49 close is 10% under the
  prior close. Close-based, today only: misses carried names and intraday lows.
- Paper result: finding 12. On a real venue those 200 orders would be rejected or re-priced above the bid; which
  one Alpaca does is not confirmed.

## Files

Code (`code/`): `skeptic_costs_01_live_shorts.py`, `skeptic_costs_02_quotes.py`, `skeptic_costs_03_ceiling.py`,
`skeptic_costs_04_lanec.py`, `skeptic_costs_05_extras.py`, `skeptic_costs_06_wicks.py`.
Tables (`skeptic_costs/`): `01a_live_short_trades_by_restriction.csv`, `01b_live_restricted_fills.csv`,
`01c_live_restricted_by_setup.csv`, `01d_live_short_signals_funnel.csv`, `01e` / `01f` (borrow gate against the
same-day / previous snapshot), `01g_borrow_flag_day_to_day_flips.csv`, `02a`-`02d` (quotes: rows and summaries),
`03a_ceiling_recount.csv`, `03b_double_count_checks.json`, `03c_stored_catalogue_takeable.csv`,
`04a_c1_sensitivity.csv`, `04b_trade_form_costs.csv`, `05b_m4_restriction_ignored_vs_dropped.csv`,
`06a_wick_rows_by_list.csv`, `06b_d950_wick_rows_top40.csv`, `0x_counts.json`.

## Limits of this review

- The quotes sample is small (110 trip pairs; 161 entry names) and one point per name-minute (median of up to 100
  quote records in the minute). The gate share in finding 2 uses the trade form's stop distance; a setup with a
  wider stop passes more often.
- The Live rows are one account's paper journal over a window with two rule changes; they show that paper fills
  restricted shorts, not what those trades are worth.
- The restriction is still a bar proxy. The 2-year tier is survivor-biased. Class is one undated snapshot.
- Nothing here was pre-registered. 114 rows were scored; several were chosen after seeing others.

## What the NOTES may and may not say

**May say**
1. The numbers of the holdout reproduce exactly and nothing is double counted (finding 1).
2. "On the liquid ATR-ranked list, about 5% of the move size is blocked for a MARKET short at the best entry minute;
   9.6% is in names restricted at some minute of the move and 12.6% at some minute of the session" (bar study, Live
   session bars, 53 sessions).
3. "With that morning's borrow flag, 89% of that list's size is open to a market short; on the stored Live
   catalogue about 85-87%; on %-ranked lists 56% (liquid) and 38% (wider universe)."
4. "At 09:51 the spread gate, not the restriction, is what binds: about 43% of the restriction- and borrow-free
   movers pass it in a quotes sample (110 names), leaving about 2 names a session" — as a sample estimate, with the
   stop-distance caveat.
5. Lane C = PASS as registered, worded "for market shorts, all names": 16.6 points. Beside it, always: 9.2 points
   on common stock only and 8.9 points if a resting sell above the bid counts, both under the bar.
6. The dated borrow flag is the Live gate's own flag (2,351 of 2,351) and the result does not depend on late or
   stale snapshots.
7. The short form is negative at every cost level; on the Live cost basis about −0.29R to −0.33R.
8. "Paper fills market shorts in restricted names: 200 of 1,779 Live short trades (11%) in the one account checked,
   157 at or under the bid" — as a count handed to Explorer B28, with "bar proxy" and "one account" attached.
9. Spreads do not widen at the trip (+1.9 bp against matched controls, t 0.67; sample).
10. M4: "the registered row could not test it; the direct comparison has the predicted sign (−0.011R to −0.025R),
    not significant, carried by one or two days".

**May not say**
1. "A short seller can take 95% (or 89%) of the day's big down-moves" without the list, "market short", "best
   minute in hindsight" and "before the spread gate" attached.
2. "The restriction blocks / forbids shorting these names." It forbids selling at or under the bid.
3. "Research short lists overstate capture by 16.6 points" for the common-stock form that was actually traded
   (9.2 points, under the gate), or as a statement about what is reachable with resting orders.
4. "−0.093R after costs" as the short form's cost-in result. LR8 on a bar open is not the Live cost basis; the
   honest figure is the at-the-quote row or worse.
5. "42% of a whole-day fall lies after the trip" without saying that 42% of that fall is the overnight gap and 55%
   is done before 09:50.
6. "M4 is refuted / restricted rows are not the best rows." It was not tested by the registered row.
7. Anything that turns the restricted rows' paper R (+0.118R bar study; +0.167R Live tripped-earlier) into a lead:
   one or two days carry it, it cannot be sold as routed, and the carried Live rows are −0.455R.
8. "MCF's Live short record is clean of the restriction" or "Alpaca would reject these orders": the first is false
   on paper (11%), the second is not confirmed.
9. Any gate, filter, limit-entry or setup proposal from this review (rule 26: gates on proven setups, live
   per-setup filters from short samples and limit-entry projects are ask-first; the prior short results are
   KH-06 C1 −0.109R LR8-strict / −0.252R at the quote, `../2026-12-31-KH-down-moves-up-days/NOTES.md`).
10. Sums across lists (D950, CAT, %-ranked, whole-day) or across A1 and C1: they overlap and answer different
    questions.
