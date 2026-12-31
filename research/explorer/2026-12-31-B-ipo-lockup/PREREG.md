Educational only — not financial advice

# PREREG — B23: IPO lock-up expiry as scheduled supply (Explorer-B, 2026-12-31)

Written before any bar near a lock-up day was pulled and before any return was computed. Revised once, the same day, after two skeptic reviews (24 findings, table at the end) — still before any bar near a lock-up day existed on disk.
**14 configurations are listed. Configs tried (scored): 0.** List rules tried: 1 (results/list_method.md, tuned on no outcome; fixed before outcomes for placeholder bars, see Deviations).
Source label for every number this study will produce: **"10-year bars event study"** (returns from Alpaca SIP bars; not a simulator, not Live, not Shadow). A later engine run, if any, is labelled "Backtester".

**Question.** About 180 days after an IPO, insiders may sell for the first time. On that day and the next 3, does the stock fall between 09:50 and 15:55 ET, beyond the market, by more than a round trip costs, and more than (a) the same stock two weeks earlier and (b) similar recent IPOs that are not near their own lock-up day?

**Mechanism in plain words.** Founders, employees and venture funds usually hold far more shares than the IPO sold. When the contract that stops them selling ends, the tradable supply can multiply. Nobody must sell, but venture funds and employees often do. More shares for sale need a lower price to find buyers. The date is public, so most of any drop may already be in the price beforehand; the hope is that the selling itself is real and spread over the day. Published sizes (results/prior.md): −100 to −300 bp over 3 days close to close in the 1990s; no reliable figure after 2020; our own expectation for 09:50-15:55 is 0 to −10 bp a day. Honest prior: FAIL after costs (B19: 9 announced-date tests, 0 held).

**What this study cannot do (stated first).**
- Real lock-up terms are not seen (SEC is unreachable, KH-07). Every stock gets "180 days". Early, staged, 90-day and 1-year lock-ups are on the wrong day here; our guess is 10-25% of events. That pulls any effect toward zero.
- IPO dates are inferred from first bars (all 12 known IPOs dated right in the smoke test). Small direct listings and busy uplistings can sit in the sample.
- Borrow on the day is not seen. Alpaca's easy-to-borrow flag is today's. A stock just before its lock-up has a small float and is often hard to borrow. Borrow fees are in no number except the flat +5 bp line.
- No earnings calendar. IPOs that listed 2024-11-01..2025-02-28 cannot be dated; first days from about 2024-04-25 to 2024-10-18 are dropped (window or rolling inputs would touch the locked block).
- 2021-2026 was read by earlier studies (B4, B6, B19, B22). "Scored once in this study" is the honest label, not "untouched".
- With the power we expect, an effect of the size we ourselves expect (5 bp a day) cannot be seen. The study can find a large effect or say "not shown"; it can rarely say "ruled out" (section 8).

**Rule 26.** Not a guardrail item: a new event measurement that can at most yield a NEW setup candidate with a mechanism tag (rule 28). It will not be turned into a filter, gate or on/off switch for live setups ("days to avoid long entries" included: that reading is not written in NOTES.md; anyone who wants it asks the owner first under rule 26 / STOP2), a sizing tilt or an execution project. No order is placed. Rule 31: returns from bars only, no new simulator.

## 1. Words
- **bp** = one hundredth of a percent. **R**: 1R = 0.25 x ATR20 (event-study convention of B19 / B22); bp is the main unit, R is printed next to it.
- **ATR20** = average true range of the 20 sessions up to and including D-11, split-adjusted daily bars. **ATR%** = ATR20 / adjusted close of D-11. **DV20** = median of raw close x raw volume over the same 20 sessions.
- **First day** = first trading day from the list. **D0** = first session on or after first day + 180 calendar days (`lib.lockup_day`). **D1..D3** = the next three sessions. **D-k** = k sessions before D0.
- **Frozen inputs.** beta, ATR20, ATR%, DV20, the raw close used for eligibility and the cost cell are all measured **once, at the close of D-11**, and used unchanged for every day of that event: event days, own-control days and placebo days alike. A matched control uses its own values at the event's D-11. Nothing that happens after D-11 can move a threshold, the R unit or the hedge.
- **Hedged return** h = 10,000 x (stock return − beta x SPY return), both over exactly the same minutes, simple returns, raw prices. Only SPY is used as the hedge; IWM is not pulled and any use of it is a new configuration.
- **beta** = slope of the stock's daily returns on SPY's over up to 60 daily bars ending D-11 (at least 20), then 2/3 x beta + 1/3, clipped to 0.2-3.
- **Rolling inputs never cross the locked block.** For an event after the block only bars from 2025-03-03 on are used; an event with fewer than 21 such daily bars by D-11 is dropped and counted.
- **Gross short return** g = −h. **Net** = g − cost (section 5).
- **Event value** = equal-weight mean of a quantity over the event's traded days of the configuration (at least 1).
- **Clusters.** Week = ISO year + ISO week of D0. Month = calendar month of D0. 2-week block = Monday of D0's week, counted in 14-day blocks.
- **Week t / Month t** = mean of event values / its standard error with those clusters: se = sqrt(G/(G−1) x sum over clusters of (sum of (v − mean) in the cluster)^2) / N.
- **Day t** = t of the per-session means of the trade-days (all trade-days of one calendar session = one value), the formula of `mcf/analytics/robust.py`.
- **Sign-flip p** = one-sided; the signs of the cluster sums are flipped at random, 100,000 draws, seed 23 (exact with 20 clusters or fewer). **The p used in every rule ("binding p") is the LARGER of the sign-flip p on week sums and on month sums.** The p on 2-week blocks is printed as a third view.
- **Intervals** = 90% percentile bootstrap over whole weeks, 10,000 draws, seed 23.

## 2. Events and filters (all fixed now)
**List.** `code/s1_list.py` as described in results/list_method.md. Only class **`ipo`** enters C01-C09, C11-C14 (day-1 volume >= 2x the next-20-session median AND first regular trade at or after 09:45 ET AND no pre-market print on day 1; funds, units, SPAC shells, spin-offs, ticker changes, merger companies, relisting suspects, thin and uplisting-like names removed). `direct` and `despac` appear only in C10. `ipo_unconfirmed` is never scored. Delisted names are in. ADRs (by name) are flagged, kept, and shown apart in C13.

**Added filters, each dropped event counted by reason (`s3_match.py inputs`, results/input_counts.csv):**
1. Fund-like: correlation of daily returns with SPY over sessions 2-60 >= 0.85 AND median daily range < 1.5% → dropped (unnamed funds on dead tickers).
2. Locked block: any of D-32..D+8 in or across 2024-11-01..2025-02-28, or past 2026-12-30 → dropped (done by the list; re-checked by every later step, which raises on any block date).
3. Corporate action, **nothing after a traded day is looked at**: a session where the raw and the split-adjusted daily return differ by more than 5%, or ("unrecorded split suspect") where the raw close doubles or halves against the prior close while dollar volume stays within 1/3-3x of the median of the 5 sessions before. Such a session in **D-31..D-1** → the event is dropped. Such a session on **D0 or later** → that day and all later days of the event are not traded (counted); the earlier days stay. A matched control: such a session in D-31..D-11 → not eligible as a control; on D-10 or later → that day and later not used.
4. **Eligibility, facts at the close of D-11 only:** raw close >= $5.00, DV20 >= $10M, at least 20 sessions with volume in the last 25. One flag per event, used for event days and both own-control windows.
5. One share class per company per first day (the one with the larger DV20). "Same company" = same first two words of the asset name, or, without a name, the same ticker root.
- Zero-volume bars are placeholders and are dropped at ingestion everywhere. Half days are never traded and never replaced.

**Per-day rules, the same for event, control, matched and placebo days:**
- **News day:** dropped if |hedged move from the prior official close to the 09:50 price| >= 1.0 x ATR%. This removes earnings mornings without a calendar; it uses nothing after 09:50. It also removes lock-up days that open with a large gap (an overnight block trade or secondary): every statement of this study is about **days without a 1-ATR morning gap**. Per group the number of news days is printed, and C14 shows C01 with those days kept.
- **Entry** = open of the 09:50 one-minute bar. If there is no 09:50 bar: open of the first later bar up to 10:20, counted; none → day not traded, counted (halt). Never the 09:30 open, never a forward-filled price.
- **Exit** = open of the 15:55 bar; else open of the first later bar up to 15:59; else, if the stock traded at 15:30 or later, the day's official raw close (counted). **No trade from 15:30 on = halted into the close:** a short could not have covered, so the exit is the open of the stock's first regular bar of the next session (SPY at the same minute), counted and printed apart; no next-session bar → day not traded, counted.
- SPY uses the same two minutes as the stock. No stop. No winsorising: the mean is the test; the median is printed next to it.
- **Uptick-rule flag:** today's low of 09:30-09:49 <= 0.90 x prior close, OR the prior session's full-day low (daily bar) <= 0.90 x its own prior close (the rule triggers at any time of day and holds through the next session).

## 3. Controls
**(a) Own control.** The same stock, sessions D-10..D-7, same rules, same eligibility flag. Paired difference per event: d_own = g(config days) − g(D-10..D-7), gross.
Known weakness: papers report a drift in the days BEFORE expiry, and early releases can put real selling about two weeks before day 180, i.e. inside D-10..D-7. That biases d_own toward zero.
**(a2) Far own control** (description, part of every config): sessions D-24..D-21, same flag (the flag is dated D-11, i.e. after those days: stated look-ahead for this window). d_own_far is printed next to d_own. It is in no PASS line; it can only block the words "ruled out" and "no effect" (section 9).

**(b) Matched recent IPOs.** For each C01 candidate, chosen by `code/s3_match.py match` from daily bars dated D-11 or earlier, written to `results/controls.csv` and pushed before any minute bar of an event day is read:
- Pool: class `ipo`, a different company, on the same side of the locked block, whose age on the event's D0 is **75-100 or 150-175 sessions** since its own first day. (Ages 35-74 hold 90-day lock-ups and first-earnings early releases; 176-250 hold 270-day and 1-year lock-ups: both left out.) It must pass filters 1, 3, 4 and 5 at the event's D-11 by the same code.
- **Fallback, decided by counts only:** if more than 30% of the C01 candidates get fewer than 2 controls, the pool is widened to 35-100 and 150-250 sessions for all events, and d_match is also printed for the young band (< 125 sessions) and the old band apart, saying which carries it (not counted again). Which pool was used is written to results/controls_meta.json.
- Distance = sqrt((difference in ln DV20 / 1.5)^2 + (difference in ln ATR% / 0.5)^2), both at D-11. Caliper: DV20 within a factor of 4 and ATR% within a factor of 2.
- Take the **3 nearest** inside the caliper (fewer if fewer exist); ties go to the ticker first in the alphabet. **With replacement** across events; a name is used once per event. No control inside the caliper → the event has no matched value and is counted.
- **d_match is paired by calendar day:** for each day of the configuration on which the event AND at least one of its controls traded (after the same per-day rules, news rule included), event g minus the mean g of the controls that traded; the event's d_match = mean of those daily differences. Both groups' plain levels on the paired days are printed next to it.
- Printed with it: share of events with 0 / 1 / 2 / 3 controls per period, the number of distinct control name-days and the largest number of events that share one control name-day.
- Placebos (C07, C08) and C10 carry the level and d_own only, no matched control.

## 4. Periods and the locked block
- **FIT** = events with D0 in 2016-07-01..2020-12-31. **CHECK** = D0 in 2021-01-01..2026-12-30, minus every event whose window touches the locked block. CHECK halves: before the block and after it.
- 2024-11-01..2025-02-28 is never requested or read, any symbol, any endpoint. Every loader and the scorer raise on it; stamps are read in New York time (a 2025-03-01T00:30Z print is 2025-02-28 evening and is refused).
- Nothing is chosen on CHECK. CHECK is opened once, after the pick is frozen and pushed (`score.py check` refuses a second run).
- **Older holdouts.** CHECK's second half contains the rule-2 holdouts Apr-Jun 2026 and Sep 16 - Oct 5 2026. This study counts as **look 1** on them for the lineage "ipo-lockup". Any follow-up configuration defined after CHECK is opened is description only; it can be judged only on sessions after 2026-12-30 (forward), or through the backlog gates with the look-2 bar (day t >= max(1.5, sqrt(2 ln N))).

## 5. Costs (always in, LR8 basis)
- **Stock leg, round trip:** `lib.leg_cost_bp(price at entry, half_in, half_out)` = max(1 bp, half_in) + max(1 cent, 1 bp, half_out) + SEC / TAF / CAT fees; checked against `mcf.costs.lot_costs` in `score.py selftest` (within 0.02 bp at $6, $19, $48, $180).
- **Hedge leg:** beta x `leg_cost_bp(SPY price)` (the full LR8 line with fees, about 2.2 bp per unit of beta).
- **Measured half-spreads** (`s2_bars.py quotes`, `score.py costs`): 360 symbol-days are drawn with seed 23 from the eligible `ipo` events' sessions D0..D3 (half days out), 60 per cell of DV20 group ($10-30M, $30-100M, above $100M) x period (FIT, CHECK), from the inputs file alone. For each, the first 10 seconds of SIP quotes at 09:50 and at 15:55 (720 requests). **Stored: only the median of (ask − bid) / (2 x mid) in bp over those 10 seconds and the quote count; no price.** These quotes include CHECK event days and are read before the freeze; that is accepted because a spread is not a return.
- **Cell value charged = cell mean + 1 standard error** (each symbol-day capped at 200 bp; a symbol-day without quotes = the cell's 75th percentile). Printed per cell: quotes, missing, number capped, plain mean, uncapped mean, standard error, value charged (results/cost_cells.csv). The $10-30M cell is split at a D-11 price of $15 when both halves have at least 20 quotes. A cell with fewer than 20 quotes is pooled with the next DV20 group. The cell value is used for every trade-day in that cell, event and control alike (control days two weeks earlier had less volume, so their cost is a little understated; d_own and d_match are gross and not affected).
- **Uptick-rule days:** a short pays the full spread at entry (2 x half_in).
- **Borrow:** no fee is in the main net (flat by 15:55, no overnight borrow). The net is also printed after a flat **+5 bp borrow line**; that line is binding for PASS on all names (line 6) and is always applied to the "not easy to borrow" figure. The real problem is whether shares can be found at all, which we cannot see.
- **Easy to borrow:** today's Alpaca flag. Dead and renamed-away names have no flag and count as NOT easy to borrow (their number is printed: "excluded only because the name no longer trades"). Every short result is printed on three lines: all names / easy to borrow today / not under the uptick rule. **Every figure carried into a backlog idea is the easy-to-borrow-today figure** (rule 28), never the all-names one. For a long, today's flag favours survivors: the borrow and uptick lines are printed as description only and are in no verdict.

## 6. The 14 configurations
Trade unless said: short at the 09:50 entry, cover at the 15:55 exit, SPY-hedged, class `ipo`, filters of section 2, net of section 5 costs. Scored by `code/score.py` (`CFG`), nothing else.

| # | Family | What |
|---|---|---|
| **C01** | **PRIMARY** | Days D0..D3, all eligible names. Net level, d_own and d_match |
| C02 | secondary | D0 only |
| C03 | secondary | Run-in: D-3..D-1 (papers put the drop before the date). Own control unchanged |
| C04 | secondary | C01 on names easy to borrow today. It is the borrow condition of C01 and can never be a verdict by itself (a sample nobody could have picked on the day) |
| C05 | secondary | C01 on liquid names: DV20 >= $50M at D-11 |
| C06 | secondary | C01 on high run-up names: split-adjusted close at D-11 >= 1.20 x first-day close (insiders sitting on gains). An event whose first day and D-11 lie on different sides of the locked block is not in C06 (counted) |
| C11 | secondary | After-drift: D4..D8 (does the supply keep coming) |
| C12 | secondary | Long mirror of C01 (buy 09:50, sell 15:55, hedged). Used only if FIT says the sign is opposite; counted either way |
| C07 | placebo | The identical pipeline with a fake lock-up day at first day + 150 calendar days as D0: eligibility and frozen inputs at fake D-11, own control fake D-10..D-7, same filters. Reported on the events that are also in C01's sample (count printed) |
| C08 | placebo | The same at + 210 calendar days. Needs an extra pull (in `s2_bars.py extra`), made before FIT is scored; dropped where it touches the locked block |
| C09 | description | Overnight part: prior official close to the 09:50 price on D0..D3, hedged, gross, with the same on D-10..D-7. MCF holds nothing overnight; never a pass |
| C10 | description | C01 on the flagged `direct` and `despac` names (no standard 180-day lock-up; expected: nothing). Never a pass |
| C13 | description | C01 without ADRs (flag by name). Never a pass |
| C14 | description | C01 with news days kept (gross and net). Never a pass |

- Part of each config and not counted again: both own controls, the matched control (and its young / old band split), the three borrow lines, entry one bar later (09:51 open), the +5 bp borrow line, the median, the 2-week-block p, per-year and per-month tables.
- Any other cut, threshold, window, class or re-run with a changed definition is a new configuration and is added to `results/configs_tried.md` with its number. **N for the try-count bar = the number of rows in that file at the freeze (14 now): Day t bar = sqrt(2 ln 14) = 2.30**, and it only goes up.
- C02, C04, C05, C06, C13, C14 share most trades with C01: wins there are one finding, not several.

## 7. Statistics
- **Sample of a config** = events with at least 1 traded day of the config AND at least 1 traded own-control day. The level and d_own are computed on that same sample; d_match on the part that has a matched day (count printed); d_own_far on the part with a far day.
- **Headline average** = mean of event values (each event counts once). **Test** = the binding sign-flip p (section 1); Week t and Month t are printed beside it.
- **Printed for every number cited:** events, trade-days, weeks, months; average in bp and R; median; average without the best day; best-day share (n/a when the total is not positive); Day t; average without the top 2 days; average without the best month; per-trade-day average (if its sign differs from the event average, PROMISING is the ceiling); the shrunk estimate n/(n+150) x avg R + 150/(n+150) x (−0.10R) with n = trade-days (rule 23).
- **Paired differences** d_own, d_own_far and d_match: mean, Week t, Month t, binding p, 2-week-block p, 90% interval, and both plain levels.
- **Many tests:** the primary alone at one-sided 5%. **Holm across the secondary family, denominator always 6** (C02, C03, C04, C05, C06, C11; whatever qualified on FIT), on the binding sign-flip p of the **net** event value on CHECK. Placebos: unadjusted.
- **Luck under a plain "young stocks drift down" world** (no lock-up effect, both arms drift alike) is estimated by the planted-effect harness on FIT control days and printed with the power table: the chance of a false PASS on lines 1 + 3, the chance that one PROMISING route passes its level and d_own lines, and that figure times 6 routes as an upper bound for "any label". NOTES.md quotes these three numbers next to the verdict.

## 8. Power, printed BEFORE any event day is scored (`score.py power`)
From **own-control days D-10..D-7 only** of the final list. The script loads only those sessions (a next-session bar is read only for a stock halted into the close) and writes the sessions it touched to results/power_sessions.csv. **Only spread, counts and flag rates are printed: no mean and no test statistic of any return, FIT or CHECK.**
- s = standard deviation of control event values (4-day means; 1 day for C02, 3 days for C03), **x 1.2** because lock-up days are busier than control days (a guess, set now); DE = week-clustered variance of the mean / the unclustered variance; N = events (FIT, CHECK, each config's subgroup).
- SE = s x sqrt(DE / N). **Smallest visible effect (80% power, 5% two-sided) = 2.80 x SE** for a level; **2.80 x sqrt(2) x SE for a paired difference** ("paired floor"); 3.47 x SE at the Holm level.
- The paired floor is printed against three fixed lines: **5 bp** (what we expect), **the mean cost**, **25 bp** (half of the 1990s close-to-close figure).
- **C01 is labelled UNDERPOWERED before scoring if its CHECK paired floor is above the mean cost.** The study still runs. A null then reads "not shown", never "ruled out", and no filter, window or floor is changed to gain power (that would be a new configuration).
- **Planted-effect check, run once, on FIT control days only** (must pass before `score.py fit` will run): the C01 control event values are centred inside the code (their mean is never printed); for each of 200 draws (seed 23) whole D0-months are resampled with replacement (a month drawn twice counts as two months, its weeks kept whole, so both the week and the month test see intact clusters), 0 or the FIT level floor is added, and the full binding sign-flip test at 5% is run (20,000 flips per draw). Printed: the two flag rates only. Bar: at most 10% flags with nothing added, at least 70% with the floor. If it fails, the code is fixed, not the definitions. CHECK control-day returns are used for the s / DE / floor numbers only.
- **Power of PASS** (lines 1 + 3 together) is printed from the same harness: each FIT event's control days are split (D-8, D-7 play the event, D-10, D-9 the control), a true effect of the paired floor is added, and the share of 200 draws that pass lines 1 and 3 is the quoted power of PASS. Two-day arms are noisier than the real four-day arms, so this number is on the low side; PASS needs 8 lines, so the real power is lower still. The same harness with a drift added to both arms gives the luck figures of section 7.

## 9. FIT, the freeze, CHECK, verdicts
**FIT.** All 14 are scored on FIT. Direction: **short**, unless C01's FIT gross short return is negative with |Week t| >= 1.5 and larger than cost in size; then the direction is long, C12 stands in for C01 and every secondary is scored long.
**A config qualifies on FIT if all hold:** Week t of the gross return >= 1.5 in the frozen direction; average gross > average cost; net still > 0 without its best day; **FIT d_own > 0** (sign only: a config carried purely by a level drift cannot move on). Placebos and description configs never qualify. `results/frozen.json` (direction, qualifiers, FIT numbers, power table, N and the Day t bar) is pushed before CHECK is opened.
**CHECK** is opened once. Verdicts use only configs that qualified. All 14 are printed for both periods as description; anything re-cut after that is description only (section 4).

**PASS — C01, direction short, qualified on FIT, on CHECK, all of:**
1. net average > 0 with binding p < 0.05, Week t >= 1.5, Month t >= 1.5 and **Day t >= sqrt(2 ln N)** (2.30 with N = 14);
2. net > 0 without the best day and without the top 2 days; best-day share < 50%; net > 0 without the best month;
3. d_own > 0 with binding p < 0.05;
4. d_match > 0 with binding p < 0.10;
5. on easy-to-borrow-today names: net > 0 with binding p < 0.15 and > 0 without its best day; on days not under the uptick rule: net > 0;
6. net > 0 with entry one bar later; net > 0 after the +5 bp borrow line (all names);
7. placebos clean: neither C07 nor C08 has a gross short return > 0 with one-sided p < 0.05 (the smaller of its week and month p, i.e. the strict reading), and the paired per-event difference "C01 gross minus the mean of the two placebos", on the events all three share, is > 0 (sign only; its p is printed);
8. net > 0 in both CHECK halves; at least 100 events and 60 weeks; per-trade-day average has the same sign.
Then one run in the existing Backtester (LR8, flat by 15:55), and a backlog idea written by the coordinator with the easy-to-borrow figures. No promotion comes from this study.

**PROMISING — either:**
- C01 (qualified on FIT) with line 1 at binding p < 0.15 and Day t >= 1.5, **line 3 at d_own > 0 with binding p < 0.15, line 4 at d_match > 0 with binding p < 0.15**, line 8 as "at least 60 events", lines 2, 5, 6, 7 unchanged; or
- a secondary (C02, C03, C05, C06, C11) that qualified on FIT with CHECK **Holm p < 0.05** (section 7), net > 0 without the best day, **d_own > 0 with binding p < 0.15 AND d_match > 0 with binding p < 0.15**, placebos clean, and net > 0 on its easy-to-borrow-today names (one of its three borrow lines, not a new configuration). C04 never reaches a verdict by itself.
- C12 (long) can reach PROMISING at most, by the first bullet with line 5 and the +5 bp part of line 6 left out (description only), because the mechanism predicts the other sign.

**FAIL** — anything else, including "nothing qualified on FIT". "**Ruled out**" is written only if C01 is not UNDERPOWERED AND the 90% intervals of **both** d_own and d_match lie inside ± the mean cost AND the d_own_far interval does not lie wholly outside that band; otherwise "**not shown**". Failures are reported first.

**Mechanism word, written next to the verdict (CHECK, gross, no costs, "on days without a 1-ATR morning gap"):**
- SUPPORTED: d_own > 0 with binding p < 0.05, d_match > 0 with binding p < 0.10, placebos clean.
- NO EFFECT OF 10 bp OR MORE: allowed only when the CHECK paired floor is 10 bp or less; then both the d_own and the d_match 90% intervals lie wholly below +10 bp and the d_own_far interval does not lie wholly above it. (An effect of the size we expect, 5 bp, would sit inside this wording; it says nothing about small effects.)
- UNDECIDED: everything else. Example: "FAIL (not shown), mechanism UNDECIDED".

## 10. Order of work
1. This plan pushed (coordinator). Configs tried: 0.
2. After 16:05 ET: `s1_list.py precheck` (known cases through the real pipeline; exits 1 on any miss → stop, fix = list rule 2, counted). Then the list is built (`s0_dead`, `s1_list`), counts per class and per year pushed.
3. **List validated on a sample, blind to outcomes** (`s1_list.py sample` → results/validate_sample.csv): 60 random `ipo` events (30 FIT, 30 CHECK, seed 23) and 20 `uplist_like` names; plus, reported apart, **every** kept `ipo` event on a reused ticker and every one without a name. The checker sees ticker, name, first day, class and first-20-session facts only, and writes for each one of three labels (real_ipo / not / unknown) and, for "not", one reason code from a fixed list (direct listing, uplisting, spin-off, fund, ticker change, other) **into the file before `s2_bars.py minute` starts**. Bar on the 60 random ones: **real IPOs / (real + not + unknown) >= 85%, and unknown at most 15%**. The share is also reported for FIT and CHECK and for dead and live names apart. Below the bar: the list code may be fixed using the reason codes only (never a ticker-by-ticker exclusion), re-checked ONCE on a fresh sample (seed 24); that is list rule 2 and is counted. Still below: the study stops as "list not good enough".
4. Daily bars, frozen inputs, controls matched (`s3_match.py`) and results/controls.csv pushed; then minute bars, control and placebo windows, SPY, quotes.
5. `score.py selftest` (synthetic), `score.py costs`, `score.py power`: power table and planted-effect check printed and pushed (control days only).
6. `score.py fit` → `frozen.json` pushed.
7. `score.py check`, once.
8. Two skeptics rebuild the numbers independently and try to break them; every skeptic look is counted.
9. NOTES.md: failures first, every config, the count of configurations, the three borrow lines, the luck figures.

## 11. Known weaknesses
1. **Wrong dates.** 180 days assumed for all; early releases (about 25% of 2021 IPOs had such clauses) put the real supply earlier. C07 (day 150) may therefore catch real selling and is a placebo only in the sense of "the calendar rule".
2. **Not all are IPOs.** Small direct listings and OTC uplistings with an offering look the same in bars.
3. **Borrow.** Today's flag; a flat 5 bp; no availability. The easy-to-borrow line is a lower bar than real life just before a lock-up ends.
4. **Bunching.** Lock-up days cluster after IPO waves (2021). Event windows of neighbouring weeks share calendar days, own-control days of one event are event days of another, and matched controls are reused. The binding p takes the worse of week and month clusters; "without the best month" and the Month t are in the PASS lines. That may still not be enough.
5. **Own control may be contaminated** by pre-expiry drift, short interest building up and early releases; the far control D-24..D-21 is a second view with its own flaw (flag dated after it).
6. **Matched controls are not twins.** Age differs by design (younger names have smaller floats, older ones are past their lock-up), and some still sit on unusual lock-up terms.
7. **Survivors of the dead-ticker scan.** 5-letter dead tickers and unnamed funds can be missed or slip in.
8. **Earnings.** Day 180 often sits near the second earnings report. The news-day rule removes the morning of a large gap only, and with it some real lock-up days.
9. **No stop.** A short in a young, volatile stock has extreme tails; the mean is not winsorised on purpose.
10. **Spread sample is small** (360 symbol-days); the value charged is the cell mean plus one standard error, not a per-trade spread.
11. **CHECK is not untouched** (earlier studies read 2021-2026 for other questions; two older holdouts get their look 1 here).
12. **The 15:55 bar open is not the official close.** Fine for an intraday exit, but stated.
13. **Alpaca's split list has gaps.** The "unrecorded split suspect" rule is a guess at them, not a proof.
14. **Low power for small effects** (section 8).

## Deviations
1. **2026-12-31, before the first push and before any bar near a lock-up day was pulled — pre-scoring amendment.** Two skeptic reviews (statistics: 13 findings; data: 11 findings) were resolved by editing sections 1-11 above in place and by code changes; the table below lists every finding and what changed. The plan had not been pushed yet, so there is no earlier public version; from the first push on, nothing above is edited and every change is appended here with its reason and time. What changed in substance: configurations 12 → 14 (C13, C14, both description); binding p = worse of week and month clusters; Day t bar 1.5 → 2.30 for PASS; frozen inputs at D-11; second own control; narrower control ages; filter 3 without look-ahead; uptick flag from the full prior day; halted-into-close exit; cost = cell mean + 1 SE; placebos through the identical pipeline; planted-effect check redefined (FIT control days, centred, month draws); UNDERPOWERED measured against the mean cost; list rule fixed for zero-volume placeholder bars, the open-step order, pre-market prints, relisting suspects, the D-32 window and name-filter losses — all from first-session facts, no outcome.
2. `code/s3_match.py`, `code/score.py` and `code/selftest.py` were written in this amendment and `python score.py selftest` passed on synthetic data (planted effect found: PASS; no effect: FAIL). **The coordinator records here the git hash of the commit that first contains them, before `s2_bars.py minute` is run:** `<hash to be filled in by the coordinator>`.
3. One departure from a skeptic's wording, on purpose: the planted-effect draws resample whole D0-months, not D0-weeks. Drawing weeks puts copies of one week into the same month and makes the month test falsely strict (measured on synthetic data: week draws flagged 2% under the null where 5% is right).

## Pre-scoring review

Findings marked (st) came from the statistics skeptic, (da) from the data skeptic. "Accepted" = fixed as asked; anything else is said.

| Id | Severity | What was changed, or why rejected |
|---|---|---|
| S1 (st) secondary-promising luck hole | blocker | Accepted. Holm = binding sign-flip p of the NET event value, denominator fixed at 6 (§7). Every PROMISING route needs d_own p < 0.15 AND d_match p < 0.15 (§9). FIT qualify rule adds "FIT d_own > 0" (§9). Luck under the drift world is printed from the harness with the power table and quoted in NOTES (§7, `score.conj`) |
| S2 (st) scorer and matcher missing, inputs unpinned | blocker | Accepted. `s3_match.py`, `score.py`, `selftest.py` written; self-test on synthetic data passes. Pinned: all inputs frozen at D-11 (§1); one sample for level and d_own (§7); d_match per calendar day (§3); rolling inputs never across the block, short history dropped and counted (§1); C06 across the block not in C06 (§6); quote statistic = 10-second median, missing = 75th percentile (§5); percentile bootstrap, ISO year+week, ties by ticker, "same company" rule (§1-3); IWM not pulled, not used (§1). The git hash is for the coordinator to record (Deviations 2): this agent may not commit |
| S3 (st) planted check leaks the control mean | blocker | Accepted, with one change of wording (Deviations 3: month draws instead of week draws). Values centred in code; FIT control days only; two flag rates printed; CHECK control days give spread and counts only; the power step loads only D-10..D-7 and logs its sessions (§8) |
| S4 (st) week clusters not independent | major | Accepted. Binding p = larger of week and month sign-flip p, used in PASS lines 1, 3, 4, 5 and in Holm; Month t >= 1.5 added to line 1; 2-week-block p printed for every level and difference; distinct control name-days and the largest sharing count printed by `s3_match.py match` (§1, §3, §9) |
| S5 (st) single own-control window | major | Accepted. Second own control D-24..D-21 (d_own_far) printed for every config; "ruled out" and "no effect" need both the d_own and d_match intervals and no opposite d_own_far; PASS line 3 stays on D-10..D-7 (§3, §9) |
| S6 (st) control bands hold real unlocks | major | Accepted. Pool = ages 75-100 and 150-175 sessions; counts-only fallback to the wide bands with a young / old split; share of events with 0-3 controls printed per period (§3) |
| S7 (st) try-count bar and ETB line | major | Accepted. PASS line 1 Day t >= sqrt(2 ln N) = 2.30 at N = 14 (1.5 stays for PROMISING); line 5 = ETB-today net > 0 with p < 0.15 and > 0 without its best day; backlog figures are the ETB ones; for a long the borrow and uptick lines are description only (§5, §9) |
| S8 (st) power reference and mechanism word | major | Accepted. Floors printed against 5 bp, the mean cost and 25 bp; UNDERPOWERED = paired floor above the mean cost; "NOT SUPPORTED" renamed "NO EFFECT OF 10 bp OR MORE" and allowed only with a paired floor <= 10 bp; SD x 1.2; power of PASS = hit rate of lines 1 + 3 from the harness (§8, §9) |
| S9 (st) look-ahead in filters and flags | major | Accepted. Filter 3: event dropped only for an action in D-31..D-1; on D0 or later that day and later days are not traded; same per-day rule for controls. Uptick flag uses the prior session's full-day low. News-day counts per group printed, C14 = C01 with news days kept, wording "on days without a 1-ATR morning gap" (§2, §6, §9). Adds configuration C14 |
| S10 (st) cost line for young small caps | major | Accepted. Charged = cell mean + 1 SE; $10-30M cell split at $15 when both halves have >= 20 quotes; capped count and uncapped mean printed; +5 bp borrow line binding in PASS line 6 (all names) and always applied to the not-easy-to-borrow figure; CHECK-day quotes before the freeze stated (§5). Not done: a per-name locate fee (no data); stated as weakness 3 |
| S11 (st) placebos not the same procedure | minor | Accepted. C07 / C08 run the identical pipeline with the fake day as D0 (inputs at fake D-11, own control fake D-10..D-7), on the events common to C01; line 7 uses the paired per-event difference; both placebo windows are pulled before FIT (§6, §9, `s2_bars.py extra`) |
| S12 (st) old holdouts and follow-ups | minor | Accepted. Look 1 on the two older holdouts declared; follow-ups after CHECK are description only / forward only / look-2 bar; the "avoid long entries" reading is barred from NOTES and is a rule-26 ask (§4, Rule 26 paragraph) |
| S13 (st) list validation not fully blind | minor | Accepted. Bar = real / (real + not + unknown) >= 85% with unknown <= 15%; labels and fixed reason codes written to the file before the minute pull; fixes by reason code only; shares per period and for dead vs live (§10, `s1_list.py sample`) |
| S1 (da) placeholder bars | blocker | Accepted. Zero-volume bars dropped at ingestion (`lib.live` in `lib.month_rows`, `_first_job`, `_end_job`, `_open_job`, `probe`, `s2_bars.grid` / `daily_job`). As-traded smoke cases added and run today with 3 slow requests: S 2021-06-30, AI 2020-12-09, CART 2023-09-19 all dated right (31 / 30 / 34 placeholder rows dropped); CHK, VAL not ipo. Smoke now exits non-zero on a wrong first day. The monthly check (S, AI, HTZ, CART, TWTR, APRN: 2 requests) could not be run in market hours and is the first step after the close (`s1_list.py precheck`, hard asserts). Counted as a list-code fix before any outcome; list_method.md corrected |
| S2 (da) daily key on a reused ticker | major | Accepted. Daily rows carry the run (seg); each run trimmed to its own first day .. next run's first day; unique on (ticker, run, day); kept events without daily bars are printed and counted (`s2_bars.daily`, `trim`, self-test with PS 2018 / PS 2026) |
| S3 (da) open-step order | major | Accepted. `s1_list.open_jobs` pulls day 1 for every candidate that passed the volume test and is not decided by name, date, action list or Alpaca's own map, including price-match ticker changes; `list` prints matches overturned vs stood |
| S4 (da) non-IPOs pass the volume test | major | Accepted. Open pull starts 04:00 ET; any pre-market print on day 1 = not an IPO; GTX, LIN, BHF, ALC, DVMT, FYBR, DEN, DELL, CHK, VAL added as "must not be ipo" and run through the real open step in `precheck` before the list is built; WTRE, SRFM, BGXX added to the direct list; reused-ticker and no-name strata added to the blind check. **Open risk:** whether the pre-market rule catches all ten is unknown until `precheck` runs (it needs 5-minute bars, not allowed in market hours); a miss stops the run |
| S5 (da) relisting / halt starts a new run | major | Accepted. Class `relist_suspect` (not an event, counted): same ticker back within 6 months and within 3x of its old last price (or old price unknown); table of every later run with gap and price ratio written to results/reused_ticker_runs.csv |
| S6 (da) no checkpoint, request waste | major | Accepted. `lib.run_parts`: one part file per job for dead scan, months, map, first, ends, open, daily, quotes; `lib.get` checks the clock before every request, honours Retry-After, waits up to 10 minutes on 429 and raises a named error; request cap counts this run only; file lock for the gap; one stream in slow mode; SPY pulled 10 sessions per request; estimate reprinted with 1-4 pages per window. Also: minute bars are pulled only for events eligible at D-11 (`s3_match.py inputs` runs first) |
| S7 (da) window vs rolling inputs | minor | Accepted. Keep / drop rule uses D-32..D+8, extra drops counted under their own reason; candidates whose first 45 sessions run into the block are `unknown_block`, not `thin` |
| S8 (da) half days and halts | minor | Accepted. Half-day flag stored in every npz; the loader blanks minutes after 13:00 and half days are never traded; halted-into-close exit at the next session's first regular bar, counted apart (§2) |
| S9 (da) name-filter losses, ADRs | minor | Accepted, in part by a keep-list. Partnership "Common Units / L.P." no longer classed as unit; fund-family words anchored to fund contexts; MSDL, AMPY, MSTR, ASPS, CPSS, AVAT kept by ticker (a name rule that keeps "Lending Fund" would also keep closed-end funds); eyeball list written to results/name_filter_eyeball.csv; `adr` flag on the list and C13 = C01 without ADRs. Adds configuration C13 |
| S10 (da) look-ahead and uptick flag | minor | Accepted. (a) as S9 (st); (b) C04 can never be a verdict by itself, and the count "excluded only because the name no longer trades" is printed; (c) prior-session full-day low; (d) unrecorded-split suspect rule: raw close doubles or halves while dollar volume stays within 1/3-3x of the prior 5-session median (§2 filter 3). The skeptic's "+100% / −50% with an inverse volume jump" is written as that dollar-volume test, which is the same statement and easier to check |
| S11 (da) guard uses the UTC date | minor | Accepted. Guards read stamps in New York time; `split_range` restarts at 2025-03-03; intraday bars and quotes need explicit zoned stamps inside 04:00-20:00 ET; the 2025-03-01T00:30Z case is in the lib self-test. Monthly / daily windows still start on the date 2025-03-01 on purpose (a monthly bar is stamped the 1st; starting on the 3rd could lose March 2025 and split every ticker) |

**Rejected: none.** Two findings were accepted with a stated change (S3 (st): month draws; S10 (da) part d: dollar-volume form of the split test), one in part (S10 (st): no locate fee, no data).
