Educational only — not financial advice

# KH-16 PROPOSALS (proposals only: nothing here was applied)

Run 2027-01-01-14 KH, lane H, area KH-16. Every item is measurement or reporting plumbing, or a hand-off. No setup, gate, filter, exit, sizing or limit-entry change is proposed: the run's short form is negative at every cost level and rule 26 makes gates on proven setups, live per-setup filters from short samples and limit-entry projects ask-first topics. Nothing was written to `research/backlog.jsonl`, `research/owner_inbox/`, `docs/live/` or the ledger. All numbers are a **bar study** (holdout 2026-06-01..2026-12-23) unless labelled; details and caveats in `NOTES.md`.

## P1. A "takeable" line beside Move Hunt short-side capture (reporting only)

- **What:** wherever down-move capture is reported (nightly brief's 3-bucket Move Hunt capture, research capture tables), show the down-move denominator twice: all catalogue down-moves, and those open to a market short at the decision minute (not restricted by the bar flag, borrow flag ok). In the research table, not as a new leaderboard column.
- **Evidence:** stored Live catalogue (Live list, Live session bars, 20 sessions): 7.8% of rows restricted at their decision minute; 85.4% of rows / 87.1% of size takeable with that morning's borrow flag (466 rows). Rebuilt liquid ATR-ranked list: 4.66 points of size blocked (53 sessions, w/o best day 4.11, w/o top 2 3.79, interval 2.78..6.54); TAKE 89.4%. `NOTES.md` section 2; `SKEPTIC_COSTS.md` findings 3-5.
- **Limits to carry in the label:** "market short, bar proxy, that broker's morning flag, before the spread gate"; never "95% takeable" bare; lists are never added.
- **Possible conflict with an earlier owner rule:** REPS2-LANE 2026-11-18 ("the leaderboard already has many columns": no new leaderboard column) and C3-SCORE (the brief keeps its shape; evening-messages rule 2026-11-19). Proposed as one extra figure inside the existing capture line or in research tables only; needs the owner's yes before any brief / dashboard change. Not done here.

## P2. Research-screen rule: short studies drop (and count) rows nobody could have sold

- **What:** a standing research convention (docs / Kestrel tooling, not trading code): every bar study or screen that books short rows (a) reads the minute restriction flag of this run (`code/build_kh16.py`; trip at a 1-minute low at or under 0.90 x the prior daily close, carried through the next session) and a dated borrow flag, (b) reports how many rows were dropped and their paper R beside the result, (c) names funds apart from common stock, (d) labels the cost basis "bar open + LR8" apart from "at the quote".
- **Evidence:** C1 16.63 points of flagged down-movers not market-shortable at 09:51 (51 of 300 names, 52 Live-tier sessions; w/o best day 15.00, w/o top 2 13.70; best-day share 16%; day t 3.66 against 5, 2.08 against the 10-point bar); common stocks 9.24 (t 1.93: not a pass); restriction only 9.26 / 8.03 / 10.82 on three blocks. Flag checked: 18 sessions rebuilt from raw packs with 0 differences, 60 of 60 trips on prints. LR8 on a bar open understates cost: −0.093R becomes −0.287R at the quote (2,038 trades). `SKEPTIC_LEAK.md` findings 1-5; `SKEPTIC_COSTS.md` finding 9.
- **Possible conflict:** none with a trading rule (research convention only). It touches the wording of RESEARCH_RULES "costs always in" / reporting basis DQ-P3 (one LR8 basis): the proposal is to ADD an at-the-quote line for bar-open entries, not to replace LR8. A change to `docs/RESEARCH_RULES.md` itself would need the owner.

## P3. Hand-off to Explorer B28 (audit of Live shorts under the uptick rule): a count and a flag file

- **What:** give B28 this run's minute flag and the skeptic's count as a starting point; B28 owns the audit and any conclusion.
- **Evidence (Live, paper journal of one account, workflow key `primary` / Testing H, 2026-10-06..2026-12-23, LR8 basis; ARENA rulebook from session 2026-12-02 and LR8 from 11-12 inside the window):** 200 of 1,779 short trades (11.2%, 39 of 56 sessions) entered while the bar proxy says restricted (101 carried, 29 opened under the line, 70 tripped earlier); 157 at or under the signal-time bid; 0 rejections in the journal; every entry is a market order; no central restriction check in the runner (two setups carry a close-based guard that misses carried names). R of those rows −0.153R (w/o best day −0.224, w/o top 2 −0.260, day t +0.49) against −0.093R for free names: a level, not a lead. `SKEPTIC_COSTS.md` findings 12-13; `skeptic_costs/01a-01d`.
- **Open point for B28:** whether Alpaca rejects or re-prices a market short in a restricted name is not confirmed (not documented where reachable); only one account was read.
- **Possible conflict:** none (a hand-off). Any follow-on idea such as a live restriction check would be a runtime change on every account's live path: owner decision, adversarial review (rule 27), outside market hours; and "gates on proven setups" is a rule-26 ask-first topic (prior result: the short form is negative with or without the restricted rows, `NOTES.md` section 5). Not proposed here.

## P4. Hand-off to Explorer B73 (past short studies' profit in restricted names)

- **What:** B73 asks how much of past short studies' paper profit sat in restricted names. This run gives it a tested flag, a method and one reading.
- **Evidence:** the registered row could not test it (10 trades separate the two forms). The direct comparison, top-50 common names with the restriction ignored against the same list without restricted rows: −0.016R per trade on Live session bars (176 restricted of 2,236 trades, 52 sessions, t −1.09), −0.011R on 2-year history bars (265 of 3,749 trades, 88 sessions, t −1.19); the restricted rows "if sold" +0.118R (176 trades, 43 sessions; w/o best day +0.039, w/o top 2 −0.012; best-day share 69%; day t 0.18). Direction as B73 suspects, small, carried by one or two days, not significant. `SKEPTIC_COSTS.md` finding 11; `skeptic_costs/05b_*.csv`.
- **Possible conflict:** none.

## P5. Data-tool fixes for later lane-H builds (research code only)

- **What:** (a) use the daily-pack ATR (or skip short packs) when building ATR14 from minute bars: the minute-built ATR ran 2-14% high from 2026-11-30 to 12-23, so December R values are 5-14% small; (b) reference close = the daily-pack close, never the 15:59 bar (up to 32 bp apart); (c) a dividend-adjusted reference on ex-dates (3 of 1,606 trips false); (d) class file: add the leveraged / inverse / volatility products without a row (12 of 13 borrow-only losses were such names); (e) commit `FROZEN.md` and the holdout script before the run, as the PREREG asks.
- **Evidence:** `SKEPTIC_LEAK.md` findings 6, 7, 9, 14; `SKEPTIC_STATS.md` F2.
- **Possible conflict:** none (Kestrel research tooling; ENG1-A respected: no new simulator).

## Not proposed (and why)

- A restriction gate, a borrow gate change, a spread-gate change, passive / limit short entries, or any short setup: the short form loses about 0.29-0.33R on the Live cost basis; limit-entry and gate projects are rule-26 ask-first; the resting-sell numbers (C6, C7, skeptic finding 6) are bounds only.
- Any use of lane B: nothing visible at the line.
- Any read of the restricted rows' paper R as an edge.
