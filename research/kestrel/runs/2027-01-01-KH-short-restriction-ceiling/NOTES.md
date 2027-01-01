Educational only — not financial advice

# KH-16 How much of the day's big down-moves can a short seller take? — NOTES (final write-up)

1. **What was asked:** once a stock trades 10% under yesterday's close it cannot be sold short at the market for the rest of that day and all of the next. How much of the day's 25 biggest down-moves happens after that switch trips, how many names also fail the borrow flag, and do the restricted names stall or keep falling?
2. **What failed:** the restriction is NOT what caps short-side capture on the list Move Hunt uses (lane A FAIL: about **4.7% of move size blocked**, bar was 10), and a name that trips the line behaves like any other name that fell that far (lane B FAIL: **−0.0025 ATR** over 30 minutes, bar ±0.05). The one pass (lane C, **16.6%** of flagged down-movers not market-shortable at 09:51) is carried by inverse / leveraged funds: on common stocks it is **9.2%** and does not pass.
3. **What really caps it:** the spread at 09:51, not the restriction. In a quotes sample only **43%** of the flagged movers that are free of restriction and borrow problems pass our own live spread gate, leaving about **2 names a session** (about 35% pass all three checks, not 83%).
4. **The ceiling is a matter of definition, by a factor of seven:** 4.7% blocked on the liquid list ranked in ATR units, 25% when the same names are ranked in %, 35% on the wider universe ranked in %. And shorting the list is still a loser: **−0.29R to −0.33R** on the Live cost basis (2,038 trades, 52 sessions).
5. **What is worth keeping:** a verified minute-by-minute restriction flag (rebuilt from raw bars with 0 differences, 60 of 60 trips confirmed on real prints), a takeable-ceiling table for capture reports, and one audit fact for Explorer B28: the paper broker filled **200 of 1,779 Live short trades (11%)** in names the flag says were restricted. Next: four measurement rows (KH-36..KH-39), no setup.

**Verdict by the pre-registered bars: lane A FAIL / lane B FAIL / lane C PASS as registered** (never averaged). INFRA: none. The three skeptics uphold A and B and narrow C to: *a level for market shorts on all names, fund-carried; not a correction for stock short lists* (section 1). Nothing goes to the backlog.

Run 2027-01-01-14 KH, lane H (Move Hunt), area KH-16. RESEARCH ONLY: no order, config, setup, exit, rule or workflow was touched.

**Source of every number:** a **bar study** unless labelled otherwise. DEV = **2-year history bars**, 2025-04-07..2026-05-21, 280 sessions (survivor-biased). HOLDOUT = 2026-06-01..2026-12-23, 141 sessions: 88 on **2-year history bars** (to 2026-10-05) + 53 on **Live session bars** (from 2026-10-06; 52 with a dated borrow flag). Trade rows: one engine, **"KH-04 bar-return event study with costs"** (short at the first bar open 09:51..09:55, 1R = 0.25 x ATR14, 1R stop, out after 89 minutes; not the MCF backtest engine, no new simulator), costs **LR8** (`mcf.costs`), LR8-strict and "at the quote" beside. Not Live trades, not a 2-year backtest, not a 2-year screen. Outside samples (skeptics only, GET, paced, market closed): **Alpaca SIP trades / dividends sample** (143 requests) and **Alpaca SIP quotes sample** (812 requests). **Live** rows (section 6 only) come from the paper journal of one account. The locked block 2024-11-01..2025-02-28 was not read. MarcoFlow: 0 requests.

**Rule-change context.** No Live rule affects a bar study; the only seam is the bar tier at 2026-10-06 (shown by tier). The Live journal figures in section 6 (workflow key `primary`, display name Testing H, paper shorts 2026-10-06..2026-12-23, 56 sessions) span these changes: LR8 cost model booked from 2026-11-12 (earlier rows re-costed to the one LR8 basis), and the **ARENA rulebook from session 2026-12-02** (1R halved to 0.125% of equity, −2R per-setup stop everywhere, −20R halt, SHOCK-V, cost filter 0.15R). That window mixes rule regimes, so Live R there is a level check and a count, never a setup result.

Where the reports disagree the skeptics win (`SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`). `HOLDOUT.md` is left as scored: read it with section 1.

Words used below. *Restriction / restricted* = the bar proxy of the short-sale rule: a 1-minute low at or under 0.90 x the prior daily close starts it, for the rest of that session and all of the next (*carried*). It stops a short sale at or under the best bid; a sell priced above the bid stays legal, so every "blocked" number is for MARKET shorts (which is how MCF routes every entry). *Down list (D950)* = a session's 25 biggest down-moves among liquid names (price $5+, ATR 1%+, $75M+ a day), best 90-minute move from a decision grid starting 09:50, in ATR14 units. *D950pct / W950pct* = the same ranked in % (liquid names / wider universe). *Ideal entry* = each row's own best decision minute, chosen in hindsight. *Borrow flag* = that broker's shortable + easy-to-borrow flag in that morning's stored snapshot. *Day t / carry t* = t of the per-session values / the same with a Newey-West variance (5 sessions). Gate for the 8 tests: both t at or over 2.50.

---

## 1. Failures, corrections and caveats first

1. **Lane A FAIL: the restriction is a small cut on the liquid ATR-ranked list.** Size blocked at the ideal entry (A1): DEV 5.05 points, **HOLDOUT 4.66** (Live session bars, 1,325 rows, 53 sessions; w/o best day 4.11, w/o top 2 days 3.79; day t −0.35 / carry t −0.31 against the 5-point null; interval 2.78..6.54, studentised bootstrap up to 7.15; bar 10). On 2-year history bars 3.66 (88 sessions). With the daily-pack ATR 4.51. Honest range of the mean: about 3.7 to 5.1 points.
2. **"95% takeable" may not be said bare.** It is one list (liquid, ATR-ranked), at the best minute in hindsight, for market shorts, before the borrow flag and the spread gate. The same list: blocked 4.37 already at 09:50, 4.66 at the ideal entry, **9.62 in names restricted at some minute of the move, 12.56 at some minute of the session** (interval 9.5..15.6). It is also an average of unlike days: 28 of 53 sessions have nothing blocked (median 0), the top 5 sessions hold 43% of all blocked size, the worst day is 33.3% (67% takeable). The blocked share follows yesterday (correlation 0.44 with the number of carried names).
3. **Lane B FAIL: nothing visible at the line.** Trip minus matched 7-9.5% falls, next 30 minutes (B1): DEV +0.0003, **HOLDOUT −0.0025 atr14** (1,544 trips, 111 sessions, day t −0.15 / carry t −0.16, interval −0.034..+0.029; bar ±0.05). DEV and holdout together −0.0008 (−0.021..+0.019, 330 sessions). Not a halt artefact (−0.0042 without 3-minute gaps). Three wordings of `HOLDOUT.md` are withdrawn: "a real nothing, not a weak test" (the 80% detectable effect at the run's own gate is 0.054, over the bar; the matched controls are calmer names, 26.3% of them trip inside the 30 minutes and 51% by the close; the zero is two timing effects of about ±0.045 cancelling); "the tiers disagree in sign" (difference t −0.60: noise); "the design tilt is gone" (+10% mirror, both blocks together +0.025, t 3.12). What stands: against its no-rule twins the trip adds nothing (adjusted +0.014 at the line, +0.020 at the +10% mirror, +0.006 at the −7% placebo).
4. **Day 2 is small and unsettled, not "nothing".** B2 (carried names minus near-misses, 09:49 to 15:54): DEV −0.030, HOLDOUT −0.015 (138 sessions, t −0.89); together **−0.024 (t −2.17, 407 sessions)**: a slight continuation the day after a trip, a quarter of its 0.10 bar, under the gate. Carry-over does not pile onto today's list (A3 −0.36 points, t −0.38: not shown).
5. **Lane C PASS as registered, and narrow.** C1 = flagged down-movers with 1R left that are not takeable at 09:51 (restriction + dated borrow flag): **16.63 points** (51 of 300 names, 52 Live-tier sessions; w/o best day 15.00, w/o top 2 13.70; best-day share 16%; day t 3.66 / carry t 3.69 against 5; interval 10.40..22.86; no DEV leg). K1-K3 hold. The skeptics' four corrections, all of which must stand beside it:
   - **Carried by funds.** Of the 51 lost, 38 are restricted and 13 are borrow-flag only; 12 of those 13 are inverse / leveraged / volatility funds or unclassified products (SOXS, SDS, SH, SPDN, UVIX, BOIL, BSP three times...). **Common stocks only: 9.24 points** (28 of 251 names, 51 sessions; w/o best 7.92, w/o top 2 7.21; t 1.93; interval 4.9..13.5): under the bar and under the gate, and no higher than the rest of the same list (8.99; +0.25, t 0.13).
   - **A soft null.** 5 points is below the base rate: 7.93% of ALL liquid names and 11.89% of the whole top-50 list are not takeable at that minute. Against its own 10-point bar C1 is t 2.08; against the rest of its list +5.36 (t 1.79). 26 of 52 sessions are zero, median 3.85; power at the bar was 18%. Over the 318 holdout rows its p is 0.096.
   - **The restriction part was not new.** KH-06's cost skeptic had printed "10.3% of flagged down-movers are restricted" on this holdout before the null and bar were written. Restriction only: DEV 9.26, holdout 2-year bars 8.03, Live 10.82 (t 2.42 / 2.05, under the gate alone). The first-time part is the borrow add-on, +5.80 points (t 2.57), 13 fund-type names.
   - **Market shorts only.** If a resting sell above the bid counts (traded through within 15 minutes), C1 is 8.88 points (t 1.46). This is a bound, not a proposal (limit entries are a rule-26 ask-first topic, and such fills pick the bounces: −0.172 atr14 less fall left).
   So: say "about one in six flagged movers (interval about 11-24%) was closed to a market short at 09:51 under restriction + that broker's flag that morning; on common stocks about 9%, almost all restriction". Do not say "research short lists overstate stock capture by 17%", "cannot be borrowed" (the flag flips: SOXS shortable on 33% of mornings, SDS 17%, IHI 71%) or "out-of-sample for the restriction".
6. **The spread gate is the binding check, and the run did not apply it.** Alpaca SIP quotes sample at 09:51, names that pass restriction and borrow: median spread 21.2 bp, **42.7% pass the live gate** (110 names, 46 sessions; stop distance = the trade form's 0.25 x ATR14, one reading per name). Lane C's 4.79 takeable names a session become about 2.0-2.2. Same finding as KH-06 (1.6-1.8 of 25).
7. **"−0.093R after LR8" is not the short form's cost-in result.** LR8 is built to sit on paper fills that already crossed the spread; a bar open did not. On the Live cost basis the form is the at-the-quote row, **−0.287R**, and −0.32R / −0.33R with the paper broker's slip past the stop; about −0.4R to −0.5R if the wider 09:51 spreads of the sample hold for the whole list (extrapolated). Negative at every cost level (section 5).
8. **M4 (the loss lands on the best rows) was not testable as registered**: only 10 trades separate the two rows. The skeptic's direct comparison has the predicted sign, −0.011R to −0.025R (t −1.1 to −1.8), carried by one or two days: untested, not refuted, not a lead.
9. **The whole-day numbers include the overnight gap.** "41.8% of a whole-day %-ranked fall lies after the trip" holds, but 42% of that fall IS the gap and 55% is done by the 09:49 close, before any entry. On the intraday fall alone: 15.1 (ATR-ranked) / 40.5 (%-ranked).
10. **Data checks that held.** Independent rebuild of 18 sessions from raw packs: 0 differences (88,304 name-sessions; D950 25 of 25 names; blocked share equal). Bar low against prints: 60 of 60 trips confirmed in the trip minute, 0 of 30 near-misses. Reference close = official closing print on 27 of 30 (largest gap 14 bp). Proxy-restricted names carry 16.7x the short-exempt share of other names (13 sessions, one-way check; a look outside found no missed trips). Day-2 carry 920 of 923 against the prior packs (3 are closing-cross trips). Borrow flag = the Live gate's own flag on 2,351 of 2,351 symbol-days; late / stale / previous-day snapshot moves C1 only to 15.7-16.9. Spreads do not widen at the trip (+1.9 bp against controls, t 0.67). Numbers of different lists are never added (65% of D950 rows are also catalogue rows).
11. **Small data defects (none moves a verdict).** Ex-dividend references: 3 of 1,606 trips false, none on the list. Splits inside a session: 0 on the Live tier. One-bar trips 3.1%. The minute-built ATR14 runs 2-14% high from 2026-11-30 to 12-23 (after the short packs): A1 4.66 becomes 4.51, A2 6.11 becomes 5.96, and **December R values are about 5-14% small in R terms**. Survivorship inside the Live tier moves A1 by 0.15 points; on the 2-year tier it is unmeasured. Class is one undated snapshot. The check is prints and short-exempt volume, not the exchange's restriction list.
12. **Process.** The holdout was scored once (exit 0, no fix, no re-run). `FROZEN.md` and the holdout script were hashed in a file but NOT committed before the run (PREREG section 9 asked for a commit): the order rests on file times. The script is `code/freeze_holdout.py`, not `holdout_kh16.py`. `sessions.csv`, which analysts read, shows holdout trip counts (nothing was fitted on it). How Alpaca treats a market short in a restricted name (reject or re-price) is not confirmed.

---

## 2. The takeable ceiling by tier (description; bar study; share of list size unless stated)

| what | DEV, 2-year history bars (280) | HOLDOUT, Live session bars (53) | HOLDOUT, 2-year history bars (88) |
|---|---|---|---|
| D950 size blocked at the ideal entry (A1) | 5.05 | **4.66** (4.51 on the daily-pack ATR) | 3.66 |
| D950 size under restriction incl. trips during the move (A2) | 6.72 | **6.11** | 4.80 |
| Takeable for a market short, restriction only: ideal entry / late entrant | 94.9% / 93.3% | **95.3% / 93.9%** | 96.3% / 95.2% |
| D950 size in names restricted at some minute of the move / of the session | | **9.62 / 12.56** | |
| D950 rows failing that morning's borrow flag / failing both | no dated flag | 6.69% / 0.85% (52 sessions) | no dated flag |
| **TAKE: restriction AND borrow flag, D950** | | **89.4%** (w/o late snapshots 89.5%) | |
| TAKE, catalogue-definition list | | 89.5% | |
| TAKE, same liquid names ranked in % (D950pct) | | **56.4%** (interval 51.1..61.7) | |
| TAKE, wider universe ranked in % (W950pct; 75% of its size has no common-stock label) | | **38.1%** (32.5..43.8) | |
| Blocked / under restriction, liquid names ranked in % | 18.6 / 22.2 | **25.5 / 29.7** | 28.4 / 32.0 |
| Blocked / under restriction, wider universe ranked in % | 26.6 / 32.0 | **35.1 / 41.4** | 35.0 / 40.0 |
| Whole-day fall after the trip, ATR-ranked / %-ranked (incl. the overnight gap) | 15.2 / 30.5 | 17.6 / 41.8 (intraday only 15.1 / 40.5) | 14.4 / 37.4 |
| **Stored Live catalogue** (Live list, Live session bars): rows restricted at the decision minute | | 7.80% (`all`, 500 rows, 20 sessions); 5.90% (`tradable`) | |
| Stored Live catalogue: takeable with the borrow flag, rows / size | | **85.4% / 87.1%** (466 rows, 20 sessions); decided from 09:50: 83.6% / 85.0% (171 rows) | |
| Research short list, names a session: flagged and on the 25 → 1R left → not restricted → borrow ok → common | 7.85 → 6.75 → 5.99 → 5.06 → 4.86 (undated flag) | **6.56 → 5.77 → 5.04 → 4.79 → 4.29** | 6.13 → 5.48 → 4.97 → 4.48 → 4.44 (undated flag) |
| ... and passing the live spread gate at 09:51 (Alpaca SIP quotes sample, 110 names) | | **about 2.0-2.2** | |

The owner's three questions, answered for the liquid ATR-ranked list (Live session bars):
- **Q1, share after the trip incl. day-2 carry:** 4.7% of rows and of size at the ideal entry; 6.1% of size counting moves that trip on the way; carried-over rows are 1.4% of the list (restricted rows 4.68% = 1.36 carried + 2.11 opened under the line + 1.21 tripped earlier).
- **Q2, also fail easy-to-borrow:** 6.7% of rows fail that morning's flag, 0.85% fail both; restricted rows fail the flag more often (+14.7 points, 25 sessions, t 2.17 / 2.38: description).
- **Q3, stall or continue:** neither (section 3).

---

## 3. Lane results, DEV beside HOLDOUT

| cell | DEV (2-year history bars, 280) | HOLDOUT | n / sessions | w/o best day | w/o top 2 days | best-day share | day t / carry t | bar | result |
|---|---|---|---|---|---|---|---|---|---|
| **A1** size blocked at the ideal entry, points | 5.05 | **4.66** (Live session bars) | 1,325 rows / 53 | 4.11 | 3.79 | 13% of the plain sum | −0.35 / −0.31 vs 5 | 10 | **FAIL** |
| A1 on 2-year history bars | 5.05 | 3.66 | 2,168 / 88 | 3.41 | 3.30 | 8% | −2.85 / −4.22 | > 5 | under the null |
| A2 size under restriction | 6.72 | 6.11 | 1,325 / 53 | 5.42 | 5.07 | 13% | 1.03 / 0.86 | 15 | miss |
| A3 carry-over on today's list | +0.64 | −0.36 | 1,537 carried names / 52 | −1.11 | −1.59 | n/a | −0.38 / −0.36 | +3 | not shown |
| **B1** trip vs matched falls, 30 min, atr14 | +0.0003 | **−0.0025** (all 141) | 1,544 trips / 111 | +0.0065 | +0.0121 | n/m (sum about 0) | −0.15 / −0.16 | ±0.05 | **FAIL** |
| B1 by tier: 2-year / Live | | +0.0053 / −0.0152 | 858 / 69; 686 / 42 | | | | 0.26 / −0.56 | | noise (t −0.60) |
| B2 day 2, atr14 | −0.0298 | −0.0150 (together −0.0237, t −2.17) | 3,738 carried names / 138 | −0.0109 | −0.0068 | 28% | −0.89 / −1.04 | ±0.10 | miss |
| **C1** not takeable at 09:51, points | no DEV leg | **16.63** (Live session bars) | 300 names / 52 | 15.00 | 13.70 | 16% | 3.66 / 3.69 vs 5 (2.08 vs the bar) | 10 | **PASS as registered** |
| C1 common stocks only (skeptics) | | 9.24 | 251 / 51 | 7.92 | 7.21 | | 1.93 | 10 | under bar and gate |
| C1 restriction only, Live / 2-year | 9.26 | 10.82 / 8.03 | 300 / 52; 482 / 87 | 9.47 / 7.35 | 8.66 / 6.97 | 25% / 23% | 2.42 / 2.05; 2.39 / 2.77 | | stable, under the gate alone |
| C1 if a resting sell above the bid counts (skeptic; a bound) | | 8.88 | 300 / 52 | 7.10 | 5.99 | | 1.46 | 10 | under bar and gate |

Other lane-B rows (description): horizons 5 / 15 / 60 minutes / close +0.012 / +0.006 / +0.029 / +0.063, all under the gate. A small bounce after the first cross of −7% and −8% repeats on both blocks (−0.028, together t −5.5), on the 2-year tier only; it is the known mean-reversion whose two long setups already failed (pod1022 rows 373, 396): no lead.

---

## 4. Verdict per the PREREG

| lane | verdict | wording that may be used |
|---|---|---|
| A ceiling | **FAIL** (small effect; M1 stands) | on the liquid ATR-ranked down list about 4.7% of size (range 3.7-5.1) is closed to a market short at the best minute; no interval reaches 10; on %-ranked lists the cut is 25-35% |
| B stall or continue | **FAIL** | no stall or continuation of 0.05 atr14 or more at the line; the trip looks like its no-rule twins |
| C capture | **PASS as registered; narrow** | a level: 51 of 300 flagged movers (about 11-24%) closed to a market short at 09:51 under restriction + that broker's morning flag; common stocks about 9% (not a pass); not a correction factor for stock short lists |

INFRA: none (all count floors passed; proxy validated, A15 = 16.7x). A lane-C pass is a measured level for capture tables only; it is not a setup, gate or filter.

---

## 5. Trade forms (no verdict; nothing here is a finalist)

Engine: bar study ("KH-04 bar-return event study with costs"), Live session bars, 52 sessions, rankers frozen. Short at 09:51, 1R = 0.25 x ATR14. December R values carry the ATR note of section 1 item 11.

| form | n | sessions | avg R (LR8 on a bar open: too kind) | w/o best day | w/o top 2 days | best-day share | day t | at the quote (= Live cost basis) |
|---|---|---|---|---|---|---|---|---|
| C-T1 KH-06 form (common, old flags) | 2,048 | 52 | −0.095 | −0.113 | −0.131 | n/a (total < 0) | −1.54 | −0.289 (t −4.39) |
| **C-T2 takeable rows only** (new flag, dated borrow) | 2,038 | 52 | **−0.093** | −0.111 | −0.129 | n/a (total −189.9R) | −1.52 | **−0.287** (w/o best −0.305, top 2 −0.323; t −4.37); with stop slip −0.316 / −0.333 |
| C-T3 rows dropped | 10 | 8 | −0.414 | −0.552 | −0.645 | n/a | −2.32 | −0.621 |
| C-T2 rows that pass the spread gate (11:21 table; skeptic) | 1,491 | 52 | −0.131 (t −2.29) | | | n/a | | −0.265 |
| restricted rows "if they could be sold" (skeptic; cannot be routed) | 176 | 43 | +0.118 | +0.039 | −0.012 | 69% | 0.18 | not a lead |

The 2-year tier (undated flag): C-T1 −0.022R LR8 (3,495 trades, 88 sessions, t −0.69), −0.209R at the quote. **No short form here is positive after costs**; the prior (KH-06: −0.109R LR8-strict, −0.252R at the measured quote) stands.

---

## 6. One Live fact for Explorer B28 (a count, not an audit)

**Live** paper journal, one account (workflow key `primary`, Testing H), 2026-10-06..2026-12-23, one LR8 basis, rule-change context above (LR8 from 11-12, ARENA from 12-02): **200 of 1,779 short trades (11.2%), on 39 of 56 sessions, were entered while the bar proxy says the name was restricted** (101 carried from yesterday, 29 opened under the line, 70 tripped earlier that day); 157 of the 200 filled at or under the signal-time bid; no journal row carries a rejection. Every MCF entry is a market order and the runner has no central restriction check (two setups carry a close-based guard that misses carried names). Their R: −0.153R (200 trades, 39 sessions; w/o best day −0.224, w/o top 2 −0.260; best-day share n/a, total −30.6R; day t +0.49) against −0.093R for free names (1,579 trades; day t −2.59). The restricted rows' R must not be read as a lead in either direction (carried −0.455R, tripped earlier +0.167R with a 50% best-day share). 26.6% of Live short signal rows are in restricted names. On a real venue those orders would be rejected or re-priced; which one is not confirmed.

---

## 7. Configurations tried

- **Pre-registered: 80** (39 lane A + 27 lane B + 14 lane C; 8 gated tests). All 80 scored on the holdout, once.
- DEV: 128 scorings (74 registered-form rows + 54 post hoc: A 28, B 15, C 11).
- Holdout script: 318 statistic rows written (the 80 + 238 tier / cost / state splits beside them; none decides anything).
- Skeptics, all post hoc: 315 (statistics 174, leak 27, costs 114).
- **Total: 761 statistic rows scored; post hoc 369 (54 + 315).** Finalists: the 3 primary cells (A1, B1, C1), all reported above; no trade form is a finalist.

---

## 8. What it means for Move Hunt short-side capture

The good news is that the short-sale restriction is not the wall we feared: on the list Move Hunt actually uses (liquid names, moves in ATR units, decided from 09:50) a market short is open on about 95% of the down-move size at the right minute, about 89% with that morning's borrow flag, and 85-87% on the stored Live catalogue. The honest part is that this ceiling is for the best minute in hindsight and stops before the real constraint, which is the spread at 09:51: only about 2 of the 25 daily down-movers are flagged, free to short AND tradable at our own gate, and the short form on them still loses about 0.3R. So the restriction explains little of the low short-side capture; the missing piece is still knowing WHICH WAY, and being there when the name has become cheap enough to trade. What can be salvaged: (1) a restriction flag by minute that is now checked against raw bars and real prints, ready to be a column in capture tables and a filter in every future short study, so that research shorts stop counting rows nobody could have sold; (2) the knowledge that the big blocked days are known the evening before (they follow mass-trip days), and that the heavily blocked %-ranked falls are mostly funds whose twin can simply be bought; (3) a clean count for Explorer B28 that about one paper short in nine would not have filled as routed. Next steps are measurements, not setups: KH-36 (down-moves reachable from the long side through fund twins), KH-37 (a nightly restriction clock file), KH-38 (the day after a mass-trip day), KH-39 (the three checks together at fixed clock times), with KH-28 / KH-31 carrying the spread question.

---

## 9. Files

`DISPATCH.md`, `PREREG.md`, `BUILD.md`, `ANALYST_A.md` / `_B` / `_C`, `FROZEN.md`, `HOLDOUT.md` (as scored), `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`, `PROPOSALS.md`; code in `code/`; tables in `analyst_*/`, `holdout/` (`verdicts.json`, `side_by_side.md`, `rows_lane_*.csv`), `skeptic_*/`. Scratch data deleted; the panel can be rebuilt with `code/build_kh16.py` from the public bar packs.
