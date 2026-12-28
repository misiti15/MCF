Educational only — not financial advice

# PREREG (FROZEN 2026-12-28, after two critics, before any score) — B20: the European close at 11:30 ET (Explorer-B)

Source label for every number here and later: **2-year history bars** (event study on stored SIP bars; not Live, not a simulator fill). Research only; no order is ever placed. No signed return after the close has been looked at: the counts, cuts, cost and power below come from `code/s0_counts_power.py`, which multiplies every outcome by one random sign per session and prints dispersions only (`results/prereg_counts.json`, `results/cuts.json`).

**Question.** US-listed shares of European companies can be traded against their home line until Europe shuts (11:30 ET). When such a share has moved far from its US sector peers between 09:50 and the home close, does the gap carry on or close by 15:55, and is it big enough to pay for a round trip?

## 1. Mechanism, written before the data
- **Who holds the link.** Cross-market desks (depositary-bank brokers, ADR / ETF market makers, fast traders) trade the US line against the home line plus the currency. After the home close they keep quoting, hedged with index futures, sector baskets and currencies, but **the single-name home hedge is gone**. What is lost is the anchor for the name's own move, which is what a gap from sector peers measures. Asian names have had no single-name home hedge all day (their index futures also trade overnight), so the control is like for like.
- **Carry on.** A gap still there at the home close was accepted by the home market (information). After the close, US flow in the same direction meets less single-name resistance.
- **Reverse.** Part of the late-morning gap is home closing flow (funds trading into the closing auction). It ends at the auction; the share drifts back to its US peers.
- **Nothing.** Signed afternoon return inside ± the cost, no difference from Asian names, no shift in clock-change weeks.
- **Rule 26.** New-mechanism event study, then at most a new setup candidate. No day-type switch, no gate on a live setup, no hedge promotion (the ETF leg is a measuring tool and one tested form), no latency or limit-entry work.
- **Prior work.** B4 (sector ETF leaders): −1.25 bp a day before costs against a 13.4 bp cost, FAIL. PAIRS-1127 failed. Neither used the home close as the event.

## 2. Names (frozen: `results/symbols.csv`, 104 symbols; chosen from knowledge of listings, no return data)
| Group | Names | Role |
|---|---|---|
| EU | 45 | Scored. Primary listing and main trading in Europe, home close 11:30 ET (London 21, Euronext Paris / Amsterdam / Brussels 9, Milan 4, Zurich 4, Xetra 3, Madrid 2, Stockholm 1, Helsinki 1) |
| ASIA | 39 | Scored control. Home shut all US day. 15 Chinese names (`sub` = CHINA), 24 others. PDD stays in (no home line open at any minute, which is all the control needs) |
| US_PRIMARY | 16 | Description only. 9 with no European line, 7 with a live European line that shuts at 11:30 (CRH, FERG, FLUT, CCEP, ARGX, QGEN, GRFS) |
| EU_EARLY | 3 | Description only: NVO, GMAB (Copenhagen, 11:00 ET), EQNR (Oslo, 10:25 ET) |
| EU_WEAK | 1 | Description only: RYAAY (ownership limits weaken the link; Dublin calendar unverified) |

- **Changed from the draft:** ORAN, TEF, WIT removed (in no session of the panel); GRFS moved to US_PRIMARY (its ADS is the thin Class B line); RYAAY moved to EU_WEAK. New columns: `cal`, `cal2` (home calendars), `continuous_end_et`, `auction_uncross_et`, `instrument` (SAME_SHARE / DR), `sub`.
- **Eligibility per session, prior-day facts only** (`lib.eligible`): previous close >= $5, panel `adv` >= $10M, a valid beta. Applied in the scoring code (the panel itself keeps names from $3 / $3M). **Common floor for the cross-group contrasts:** previous close >= $10 and `adv` >= $25M, both groups.
- **Home calendar** (`results/home_closed.csv`, `lib.home_status`): an EU name-session is scored only if every European line of the name trades normal hours that day. "Shut" = every line shut, or closed before 09:50 ET. Name-sessions are dropped, not whole sessions. Counted: 20,011 open, 322 shut, 44 partial.
- **Peer ETF** (`us_sector_etf`): XLK XLF XLE XLV XLP XLY XLI XLB XLU XLC XLRE SMH, present in all 491 sessions (no fallback needed).
- **Survivorship:** eligibility is per session; the list was written on 2026-12-28, so names delisted in the US before then are missing (ORAN is one). No name is added or removed after scoring starts.

## 3. Sessions and clock (`lib.sessions`)
- Built: 491 sessions (2024-09-16..2024-10-31 and 2025-03-04..2026-12-24). **Locked block 2024-11-01..2025-02-28 is never read; `lib.load_panel` and the calendar assert it.**
- **Dropped, 15 sessions:** US half days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24; truncated packs 2026-12-02, 2026-12-15; fewer than 4 usable prior sessions 2024-09-16..19 and 2025-03-04..07 (priors never reach across the locked block).
- **Scored: 476 sessions.**

| Period | Dates | All | Normal weeks | Clock-change weeks |
|---|---|---|---|---|
| FIT | 2024-09-20..2025-12-31 | 233 | 209 | 24 |
| CHECK | 2026-01-02..2026-12-23 | 243 | 223 | 20 |

- **T (true European close in ET):** 11:30 in normal weeks; 12:30 in the 44 clock-change sessions (2024-10-28..31, 2025-03-10..28, 2025-10-27..31, 2026-03-09..27, 2026-10-26..30), computed from the time-zone rules (`lib.mismatch`) and tested against this list.
- **Bars:** 5-minute, bar k starts 09:30 + 5k. 09:50 price = open of bar 4 (the 09:30 open is never used). Price at clock time c = close of the bar ending at c (11:30 = bar 23, 12:30 = bar 35). Entry = open of the bar starting at c + 5 min (11:35 = bar 25, 12:35 = bar 37). 15:55 exit = open of bar 77; if the name has none, its last close in bars 76, 75, 74; else dropped and counted. Fixed-window exits = close of that bar, else one of the two closes before. The ETF price always comes from the same bar and field as the name's.
- **No stale prices** (`lib.signal`, `lib.entry_ok`): the name must print in both bars that give the signal prices, in the bar ending at c, in the next bar (the auction bar) and at the entry bar's open. All known before entry. Otherwise no event, counted (7 of about 2,000 top-10% EU events are lost).

## 4. Signal (all known at clock time c; one method for every session)
- **Beta** (`lib.beta`): slope of the name's 30-minute returns on its peer ETF's, 09:50-15:50, pooled over the prior 20 usable sessions within 45 days (at least 4 sessions and 40 returns), shrunk toward the same-session median beta of its group by w = n / (n + 80), clipped 0-2.5. Prior sessions only (tested). Median beta: EU 0.66, ASIA 0.54.
- **Scale** (`lib.scale`): the expected size of the hedged move in the same clock window = square root of the average, over the same prior sessions, of the summed squared 5-minute hedged returns in that window.
- **gap** = name return over the window minus beta x peer ETF return. **z = gap / scale.**
- **Large (primary) = |z| in the top 10%** of eligible name-sessions of the group and signal window, cut set on all FIT sessions (normal and clock-change weeks together, signals only) and frozen in `results/cuts.json`. EU: |z| >= 1.590 for 09:50-11:30 and >= 1.520 for 09:50-12:30. **Secondary (2):** top 5% (2.000 / 1.901) and top 25% (1.035 / 0.997).
- **Outcome** = sign(gap) x [name return minus beta x peer ETF return] from entry to exit, in bp. Positive = carried on. **Day value D** = equal-weight mean over that session's large events. The per-event mean is always shown beside it.
- **Measured, outcome-blind:**

| Top-10% EU events at T | FIT | CHECK |
|---|---|---|
| Events | 932 | 1,065 |
| Sessions with an event | 207 | 228 |
| Share of name-sessions flagged | 9.9% | 10.1% |
| Of which in clock-change weeks | 97 | 104 |

  Median 3 events a session; 8.6% of sessions have none; the 10 busiest sessions hold 10.3% of events; the 5 busiest names 15.3%; 91.6% of events are priced >= $10; the average flagged gap is 130 bp (median 113 bp).
- **Hedge-beta leak check (signals only):** correlation of sign(gap) with sign(peer ETF move in the window) is −0.06 for EU, −0.03 for ASIA, −0.06 among P1 events. All inside the ±0.15 limit, so the beta is not visibly leaking.

## 5. The tests (5 scored event-study tests, all before costs)
**P1, the one primary.** EU names, top-10% gap from 09:50 to T, entry T + 5 min, exit 15:55; mean of D over scored sessions; day-clustered t (`mcf/analytics/robust.py`), two-sided 5%, with a session sign-flip permutation p beside it.

**Contrasts (Holm over these 4).** Scored as per-session slopes so that all eligible names count, not only about 3 events a day: for each session, the slope through the origin of the standardised outcome (outcome / its own scale) on z (cut off at ±3) across the names of a group (`lib.fm_slope`, at least 5 names, common floor $10 / $25M). Positive slope = carry on. Day t and permutation p on the per-session values. All four are read on all scored sessions at the single CHECK opening (FIT values are printed at the FIT step).
- **(a) EU minus ASIA,** normal weeks. Signal 09:50-11:30, outcome 11:35-15:55. Slope_EU − Slope_ASIA, paired by session.
- **(b1) Same clock, Europe shut vs still open.** Signal 09:50-11:30, outcome 11:35-12:25. [Slope_EU − Slope_ASIA] in normal weeks minus the same in clock-change weeks (where Europe is open through the whole outcome window). Welch t.
- **(b2) The effect moves with the close.** G = Slope_EU(signal 09:50-12:30, outcome 12:35-13:30) − Slope_EU(signal 09:50-11:30, outcome 11:35-12:25), per session. Scored: mean G in clock-change weeks minus mean G in normal weeks. Welch t. The two windows do not overlap.
- **(c) Before vs after the close,** normal weeks. PRE: signal 09:50-10:30, outcome 10:35-11:30 (Europe open). POST: signal 10:50-11:30, outcome 11:35-12:30 (Europe shut). Scored: (POST − PRE) for EU minus the same for ASIA, paired by session.
- If the close matters, all four have P1's sign.

**Checks that can only remove a verdict (3, counted):** P1 with entry at T + 10 min; P1 with every beta − 0.3; P1 with every beta + 0.3. Printed beside P1: L = mean of sign(gap) x the peer ETF's outcome-window return.

**Description lines: 19 families, 35 numbers. No stars, no verdict words, never promoted.**
1. P1 with the draft's daily-return beta and scale (sessions with at least 40 prior daily returns) (1)
2. P1 in slope form (1)
3. (a) in event form, in bp (1)
4. P1, price >= $10 only (1)
5. P1 with gap and outcome both net of the same-session EU median (1)
6. P1 up gaps / down gaps (2)
7. P1 by home calendar: London, Xetra, Euronext, Milan, Madrid, Zurich, Nordic (7)
8. P1 without RACE, LOGI, STLA, ASML (1)
9. P1 same-share lines / depositary receipts (2)
10. EU_EARLY at 11:30 (1)
11. US_PRIMARY at 11:30: no European line / live European line (2)
12. (a) with ASIA without the 15 Chinese names; (a) with ASIA without PDD (2)
13. Home shut all day: EU name-sessions with the home shut (1); the 4 UK-only holidays, London vs Continent (2); 1 May, Continent vs London (2)
14. Overnight news: 09:50 price at least 1 ATR from the previous close, vs not (2)
15. SPY as the hedge; VGK as the hedge (2)
16. (c) shifted one hour in clock-change weeks (1)
17. Signal through the auction: 09:50-11:35 with entry 11:40 (12:35 / 12:40 in clock-change weeks) (1)
18. P1 with sessions weighted by the square root of their events (1)
19. P1 without the March 2025 sessions (1)

## 6. Periods, order of work, power, null runs
- **Order.** (1) Done here: signals, cuts, event counts, cost K, power. (2) Planted-effect and null runs. (3) FIT: P1, the FIT values of the contrasts, per-event net of cost. (4) Size decision (section 7). (5) If cleared: 6 setup configs on FIT; finalists written to `results/frozen.json`. If not cleared, `frozen.json` is written with no finalist. (6) CHECK opened ONCE, in one run. `lib.outcome` refuses CHECK sessions until `frozen.json` exists. Nothing is chosen on CHECK.
- **Smallest visible effect, measured** (2.8 x the standard error for P1, 3.2 x for the Holm contrasts; the standard error is taken without the sign, so it cannot be too small):

| Test | Sessions | Smallest visible effect | In units of K (12.9 bp) |
|---|---|---|---|
| P1, FIT | 207 | 6.9 bp | 0.54 |
| P1, CHECK | 228 | 8.2 bp | 0.63 |
| P1, all | 435 | 5.4 bp | 0.42 |
| P1 top 5%, all | 337 | 8.6 bp | 0.66 |
| P1 top 25%, all | 472 | 3.6 bp | 0.28 |
| (a) | 428 | slope 0.066, about 7 bp on a typical large event | 0.56 |
| (b1) | 428 normal / 44 clock-change | slope 0.224, about 12 bp | 0.96 |
| (b2) | 44 clock-change / 428 normal | slope 0.204, about 11 bp | 0.87 |
| (c) | 428 | slope 0.097, about 5 bp | 0.41 |

  A slope is turned into bp for a typical large EU event by x 2.11 (its average |z|) x the median outcome scale (52 bp to 15:55, 26 bp over 55 minutes). Any contrast whose smallest visible effect is above 3 x K is labelled CANNOT INFORM and leaves the verdict; none is today. The clock tests can see an effect of about 1 x K, not smaller.
- **Planted effect.** On data where each session's outcomes are multiplied by one seeded random sign (`lib.session_sign`; per session, so the within-day common move stays): add +1.5 x K to the EU outcome after the true close only. Required: P1 recovers it within ± 1 standard error and the 4 contrasts get the planted sign.
- **Null runs.** 1,000 session-sign runs without the plant, through the whole verdict pipeline (section 7 gate, 6 configs, finalists, section 9). Required: P1 |t| >= 2 in 3-7% of runs; study verdict PASS in at most 1% and PROMISING in at most 10%. If any of these fails, the code or the thresholds are fixed (ADDENDUM.md) before any real score.

## 7. Size before costs first (from B4)
- **Cost K of one hedged round trip** (`lib.K_bp`, LR8 through `mcf.costs`, tested against `mcf.costs.lot_costs`): entry 1 bp; market exit max($0.01, 1 bp); dated fees; plus a spread stand-in of max($0.01, 2 bp) for `adv` >= $50M and max($0.02, 4 bp) below, because quotes may not be pulled in this run; plus beta x the same for the ETF leg. **Measured on the 932 FIT events at their entry prices: K = 12.9 bp on average** (median 10.0, 90th percentile 23.7); unhedged 10.0 bp; `adv` >= $50M names (71% of events) 11.5 bp; **harsher line with the cent and spread terms doubled: 23.9 bp.** Borrow for shorts is not charged.
- **Decision on FIT at the top-10% cut, one shot, before any setup is scored.** With s = the sign of the FIT mean of D, setups are scored only if all hold:
  - |mean of D| >= 1.5 x K (19.4 bp);
  - |per-event mean| >= K;
  - the day-average of the per-event net, s x outcome − K of that event, is >= 0.5 x K;
  - |day t| >= 1.5;
  - the sign survives dropping the best 2 days in its direction.
  **Otherwise the study stops at the event study and NO setup is scored.** CHECK is still opened once for P1 and the contrasts.
- **If cleared: 6 configs, no others.** Direction = s (follow if carry on, fade if reverse). EU names, entry at the open of the T + 5 bar, exit at the 15:55 open, stop = k x panel ATR from entry = 1R, checked on 5-minute highs and lows of the name, filled at the stop (or the bar's open if it opens beyond) with the LR8 stop cost max($0.02, 4 bp). Hedged form: beta x peer ETF on the other side, closed with the name, its cost and P/L in the R. Costs per lot by `lib.lot_cost_usd`. Name-sessions with a price jump over 35% in the last 15 daily returns are left out (`lib.atr_ok`; today AZN after its 2026-02 listing change and ICLR, 15 sessions each).

| | cut | hedge | k |
|---|---|---|---|
| S1 | top 10% | no | 0.5 |
| S2 | top 10% | no | 1.0 |
| S3 | top 10% | yes | 0.5 |
| S4 | top 10% | yes | 1.0 |
| S5 | top 5% | no | 1.0 |
| S6 | top 5% | yes | 1.0 |

  Size in R: the median 1R at k = 1 is 182 bp, so K is about 0.07R at k = 1 and 0.14R at k = 0.5. The median R size in bp and the cost in R are printed for every config.
- **Finalists (at most 2):** best FIT day-clustered t after costs among configs with FIT avg R > 0, avg R w/o best day > 0, at least 100 trades on at least 40 sessions; the second must differ in hedge or cut, not only in k.
- **Every setup line shows:** n, sessions, avg R after costs, avg R w/o best day, avg R w/o top 2 days, best-day share, day-clustered t, the shrunk estimate n/(n+150) x avg + 150/(n+150) x (−0.10), long / short split, FIT / CHECK, before and after costs, the harsher-cost line and the `adv` >= $50M line (`lib.day_stats`, `lib.shrunk`).

## 8. Counting and multiple-testing control
- **Scored tests: 13** = 1 primary + 4 contrasts + 2 secondary cuts of P1 + 6 setup configs. The section 7 gate is one fixed rule at one cut (no second shot).
- **Checks that can only remove a verdict: 3** (entry T + 10; beta − 0.3; beta + 0.3).
- **Description lines: 35 numbers in 19 families.**
- Expected by luck at |t| >= 2: about 0.6 of the 13 scored tests and about 1.8 of the 35 description numbers. The report prints "scored tests 13, checks 3, description numbers 35".
- P1: two-sided 5%, alone. Contrasts: Holm over 4 (`lib.holm`) on permutation p values. Setups: Holm over the 2 finalists on CHECK (day t >= 2.24), and the both-period day t must clear Bonferroni over all 13 (2.9).

## 9. Verdicts (written now)
**Event study (all scored sessions, read at the single CHECK opening):**
- **CARRIES ON / REVERSES:** P1 |t| >= 2.0 and permutation p < 0.05 on all sessions; same sign on FIT and on CHECK; same sign without the best 2 days in its direction; same sign with entry at T + 10 and at beta ± 0.3. It is called **"confirmed on CHECK"** only if CHECK alone has one-sided t >= 1.65 in FIT's direction; otherwise "seen on all sessions, not separately confirmed". Else **NOTHING SEEN**, with the 90% range: "ruled out" if the range lies inside ± K, else "not shown".
- **TIED TO THE CLOSE:** (a) has P1's sign with Holm p < 0.05, AND at least one of (b1), (b2), (c) has P1's sign with Holm p < 0.05, AND none of the three has the opposite sign with |t| >= 2. If (a) is not significant: "not shown to be about the European close"; and if the ASIA event line alone has P1's sign with |t| >= 2: **GENERIC ADR EFFECT**. If (b1) or (b2) has the opposite sign with |t| >= 2: **CONTRADICTED BY THE CLOCK-CHANGE WEEKS**.
- **Size tag:** TOO SMALL TO TRADE if the 95% range of P1 lies inside ± 1.5 x K; TRADABLE SIZE if fully outside ± K; else SIZE UNRESOLVED.

**Study verdict:**
- **PASS (all):** a frozen finalist with CHECK avg R after costs > 0; CHECK day t >= 2.24; both-period day t >= 2.9; CHECK avg R w/o best day > 0 and w/o top 2 days > 0; best-day share < 50%; CHECK shrunk estimate > 0; at least 100 CHECK trades on at least 40 sessions; CHECK avg R > 0 with entry one bar later; CHECK avg R > 0 on the harsher-cost line or on the `adv` >= $50M line; long side alone > 0; event study CARRIES ON or REVERSES in the matching direction and not CONTRADICTED. Without TIED TO THE CLOSE a pass is labelled "not tied to the close".
- **PROMISING:** a finalist with CHECK avg R after costs > 0, CHECK day t >= 1.65, w/o best day > 0, best-day share < 50%; OR no setup passes but the event study is CARRIES ON or REVERSES with |mean| >= K on both FIT and CHECK, labelled **"PROMISING (before costs, event study only)"**.
- **FAIL:** everything else, including a stop at section 7. PASS or PROMISING leads only to a write-up in this folder (PROPOSALS.md); nothing is added to the backlog, config or any account by this run.

## 10. Known limits
- **Short sample:** 476 scored sessions, one market regime, no history before September 2024 in the stored packs. 2026 has been used by other studies for other ideas.
- **Clock-change weeks:** 44 sessions, 30 of them in March, the rest in late October. The 15 of March 2025 came during the German fiscal-package and US tariff period, when Europe and the US diverged unusually, and their betas rest on 4 to 19 prior sessions. Without them FIT has 9 clock-change sessions. ERIC is out on 2025-10-31 and 2026-10-30 (Stockholm half days).
- **The entry sits on the auction for 39 of 45 names.** London, Xetra, Euronext, Milan and Madrid uncross at about 11:35:00-11:35:30 ET, at the entry bar's open, not before it. Zurich, Stockholm and Helsinki (6 names) are done by 11:30; Zurich's continuous trading ends 11:20, so for its 4 names the last 10 minutes of the signal are already past the home hedge. The 11:30 signal price is taken before the home closing price exists, and the 11:30-11:35 bar is in neither signal nor outcome. The T + 10 check and description line 17 are there for this.
- **Currency.** The gap includes EUR, GBP, CHF moves; the sector ETF does not hedge them and the packs hold no usable currency ETF. The 4 pm London fix falls at 11:00 ET in normal weeks and 12:00 ET in clock-change weeks: inside the signal for P1, but inside the outcome window of (b1)'s clock-change leg and of (b2)'s 11:30 leg. A known confound of (b1) and (b2).
- **Weak peers.** SMH holds TSM and ASML (and STM); XLB holds LIN and is a poor match for RIO, MT, PKX; XLC is half Meta and Alphabet (VOD, WPP, Asian telecoms); XLRE has nothing to do with BEKE; XLY is Amazon and Tesla, poor for Chinese internet names and for car makers. Median betas by ETF run from 0.37 (XLI, XLRE) to 0.77 (SMH). z is scaled by each name's own hedged moves; (a) and (c) compare groups in standardised units.
- **ASIA is half China by events:** 46.5% of ASIA's top-10% events come from the 15 Chinese names, whose flagged gaps are larger (ASIA 162 bp on average, EU 130 bp). This is why the contrasts use standardised slopes and line 12 exists.
- **Scale ignores bounce.** Summed squared 5-minute moves overstate the scale of thin names that bounce between bid and ask, so thin names are flagged a little less often. Betas from 30-minute returns can read low for names that print rarely.
- **Home calendar from two critics' memory,** agreeing with each other, not checked against the exchanges' own calendars; Milan on 2025-08-15 is the least sure. An error would misplace a handful of name-sessions.
- **Home line not observed:** no European prices or volumes; "the home hedge is gone" is inferred from the clock.
- **Dual homes and US-heavy names** stay in EU: HSBC, PUK (Hong Kong), RIO (Sydney), BUD, BTI (Johannesburg), SHEL, UL, RELX (Amsterdam), AZN (Stockholm), STLA, STM (Milan and Paris), NOK (Paris); RACE and LOGI do about half their trading in the US; ASML and STLA trade heavily there. Lines 7-9 show whether they differ.
- **Instrument changes:** AZN became an ordinary share on the NYSE in early February 2026 (price jump seen in the pack on 2026-02-03) and TTE in December 2025. Beta and scale use only intraday returns, so they are unaffected; ATR is guarded.
- **Costs:** no quoted spreads; the stand-in leans optimistic after the home close, when US-line spreads widen. Hence the doubled line. Borrow fees and availability for shorts, ADR fees and withholding are not charged.
- **Fixed US events** (10:00 data, 13:00 Treasury auctions, 14:00 Fed days) hit both groups and the peer ETF alike; not filtered. Company news is not filtered.
- **The "large" cut** uses the full FIT signal distribution, which a live rule could only know from past sessions; the frozen value is what CHECK uses.
- **Low-priced names:** of 476 scored sessions LYG is eligible in 232, NIO in 193, NOK in 362, SAN in 458, BCS in 468; one cent is 15-20 bp for the cheapest. Line 4 shows P1 without names under $10.

## 11. Critics (two outcome-blind reviews, 2026-12-28)
**Statistics critic, 14 required changes:**
| # | Change | Ruling |
|---|---|---|
| 1 | One beta and scale method from intraday bars | Adopted, in a steadier form: scale = summed squared 5-minute hedged moves in the same clock window (hundreds of observations) rather than the spread of 5 to 20 window gaps; beta from 30-minute returns; minimum 4 prior sessions, not 5, because 2025-03-03 is not built and 5 would cost the first clock-change session. The daily method is description line 1 |
| 2 | Cuts by group and window only; print concentration | Adopted (section 4) |
| 3 | Clean windows for (b1), (b2), with the normal-week difference | Adopted |
| 4 | More power for the clock tests | Adopted, option A (per-session slopes) plus the CANNOT INFORM label from option B; pooled over FIT and CHECK |
| 5 | Standardised units and a common floor for contrasts | Adopted ($10 / $25M) |
| 6 | No stale prices; T + 10 check; price >= $10 line | Adopted |
| 7 | Hedge-beta leak check | Adopted: sign correlation printed (−0.06), L and beta ± 0.3 at scoring, group-median line 5 |
| 8 | Per-exchange home calendar | Adopted (`results/home_closed.csv`) |
| 9 | Name the dropped sessions; exact counts | Adopted (section 3) |
| 10 | Per-session sign flips; permutation p; null runs through the whole pipeline | Adopted (PASS <= 1%, PROMISING <= 10%) |
| 11 | "Confirmed on CHECK" wording; label the event-study-only route; count the gate | Adopted; the gate is now one shot at the top-10% cut |
| 12 | Count every look | Adopted (13 scored, 3 checks, 35 description numbers). ORAN, TEF, WIT dropped. **PDD kept in ASIA: rejected here** in favour of the market-structure critic, since PDD shares the one property the control needs; "without PDD" is line 12 |
| 13 | Tighter cost bar | Adopted: per-event net in the gate, doubled-cost line, `adv` >= $50M line, shrunk estimate, R size printed. The spread stand-in also gets a bp floor (2 / 4 bp), which the critic did not ask for |
| 14 | (c) in standardised units, with signal sizes printed | Adopted. Mean |gap|: EU 31 bp PRE and 25 bp POST; ASIA 43 bp and 29 bp. US_PRIMARY stays description only (line 11) |

Optional items taken: sqrt(events) weighting (line 18), China split (line 12), RYAAY to description, long / short split for P1 (line 6). Not taken: a rolling past-only cut (one more look for little gain).

**Market-structure critic, 11 corrections:**
| # | Correction | Ruling |
|---|---|---|
| 1 | Per-exchange calendar with the missing Zurich, Stockholm, Helsinki, Milan dates | Adopted. Names with two European lines are scored only when both are open |
| 2 | Entry sits on the auction | Adopted in the text (section 10), T + 10 check, line 17 |
| 3 | Continuous-end and uncross columns | Adopted in `symbols.csv` |
| 4 | Mechanism wording: the single-name home hedge is lost | Adopted (section 1) |
| 5 | The 4 pm London fix moves with the clock | Adopted as a stated confound. No currency line is possible: FXE, FXB and UUP are not in the packs |
| 6 | Splits and listing changes | Adopted as a generic guard (`lib.atr_ok`, 35%). Checked in the panel: only AZN (2026-02-03) and ICLR (2026-02-13) show a daily move over 35%; no sector ETF does. Beta and scale no longer use daily returns |
| 7 | Group rulings | Adopted: CCEP, ARGX, QGEN stay US_PRIMARY; GRFS moved there; PDD stays in ASIA; RACE and LOGI named as dual; line 8 |
| 8 | Two kinds of US_PRIMARY; China flag in ASIA | Adopted (`sub` column, lines 11 and 12) |
| 9 | Weak peer ETFs listed | Adopted (section 10); median beta by ETF is in `prereg_counts.json` |
| 10 | Clock-change weeks are not a clean copy | Adopted (section 10) |
| 11 | Small factual fixes | Adopted; the claim that the $5 floor removes LYG, NOK, SAN, BCS is withdrawn and replaced by counts |

Optional items taken: S1 (line 17), S4 (line 13), S5 (line 9). Not taken: S2's VGK-net gap as a scored input (VGK is hedge line 15 only), S3 (no currency ETF in the packs), S6 (new names, for a later run), an ex-Fed-days line.

## 12. Files
- `code/lib.py`: frozen helpers every analyst script must use. `code/test_lib.py`: their tests (synthetic data only; all pass).
- `code/s0_counts_power.py`: the outcome-blind counts above. `code/build_panel.py`, `check_panel.py`, `make_manifest.py`: the panel.
- `results/symbols.csv`, `home_closed.csv`, `cuts.json`, `prereg_counts.json`, `panel_manifest.json`, `panel_checks.json`.

Any later change goes in ADDENDUM.md, dated, before the step it affects.
