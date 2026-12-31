Educational only — not financial advice

# KH-05 Afternoon movers from the 12:00 state — PROPOSALS (nothing here is applied)

Run 2026-12-30 KH. Every item is a proposal. No setup, exit, config, rule, workflow, account, ledger or backlog entry was changed by this run. Evidence: `NOTES.md` in this folder (verdict PROMISING for WHO, worded "carried names only", as a measurement; WHICH WAY FAIL; TRADE FAIL).

All numbers below are from a bar study (DEV on 2-year history bars, 2025-04-07..2026-05-21, 280 sessions, scored on the last 175; HOLDOUT 2026-06-01..2026-12-23, 141 sessions = 88 on 2-year history bars + 53 on Live session bars), not Live trades and not a 2-year backtest. Costed numbers: engine "KH-04 bar-return event study with costs", 12:01 entry, 1R = 0.25 × ATR14; costs LR8, LR8-strict and "at the quote" (Alpaca SIP quotes sample at 12:01:00 and 15:55:00, 4,344 name-sessions).

**In plain words (5 lines).**
1. **No setup proposed, no gate, no ranker to hand on.** The noon list knows who (mostly names already ranging wide) and not which way; traded either way it loses 0.18-0.19R a trade at the quote.
2. One required next step: a frozen forward re-score of the noon list on NEW sessions, with the tougher baseline the skeptics built (registry row KH-22).
3. Six measurement follow-ups are proposed as new registry rows (KH-23..KH-28): today's units, stock-specific movers, how late a fresh mover is seen, event afternoons, "done by noon", and capture on tradable names. None is a trade.
4. One display-only idea: a noon "capture yardstick" line for Move Hunt reports. Whether it is worth a line is the owner's call.
5. Two tool notes for lane Q (not added to the registry by this run), eight lessons for the shared memory, and flags for the owners of other files.

---

## A. Setup proposals

### A0. No setup proposed
- **Evidence:** direction cell B1 −0.0069 ATR on DEV (n 8,742 events, 175 sessions, w/o best day −0.0103, w/o top 2 days −0.0120, best-day share n/m, day t −0.89) and −0.0027 ATR on HOLDOUT (n 7,040, 141 sessions, w/o best −0.0045, w/o top 2 −0.0061, share n/m, day t −0.42, carry t −0.51). Trade forms on the holdout (post-hoc, cannot pass): fade the morning move +0.010R before costs, −0.054R LR8, −0.115R LR8-strict, **−0.178R at the quote** (n 6,340, 141 sessions, w/o best −0.187, w/o top 2 −0.195, day t −5.98), −0.299R with shadow fills B; follow it +0.001R, −0.063R, −0.124R, **−0.187R** (n 6,235, −0.198 / −0.207, day t −5.75), −0.309R. DEV the same (−0.185R / −0.164R at the quote).
- **What would have to be true to revisit:**
  1. A direction mechanism that names its condition at decision time and is not "the morning move's side" (zero, with power to see 0.04R).
  2. Side accuracy of at least **59.5%** on the listed names at the entry actually used (the break-even at the measured quote with a 1R stop; 66% with shadow fills B), on new sessions, positive without the top 2 days.
  3. An entry nearer the move's start: 56% of flagged moves start at 13:00 or later, and a 12:01 entry is stopped 40% of the time even with the side known.
- **Not proposed, on purpose:** any long / short tilt on the noon list (the holdout "shorts are positive before costs" row is a group drift, −0.017 ATR at t −2.14 on the holdout and −0.004 on DEV, negative after the quote); any use of the list as a gate, filter, sizing tilt or cap on proven setups (rule 26); an FOMC-day switch (day-type switches are rule-26 ask-first, and 11 sessions say nothing); earlier exits for names "done by noon" (rule 26 STOP2 names earlier exits on gap-down short fades; any exit change on proven setups is ask-first).

### A1. No Kestrel-M / Move Hunt ranker proposed
- **Evidence:** A1 +7.01 points of recall@50 on DEV (n 190,012, 175 sessions, w/o best +6.75, w/o top 2 +6.51, best-day share 4%, day t 11.47) and +6.67 on HOLDOUT (n 158,076, 141 sessions, +6.36 / +6.19, share 5%, day t 11.23, carry t 9.78). Real, but: against the nine 09:50 facts + four range facts fitted the same way it is −0.20 (DEV, t −0.6) and +0.78 (holdout, w/o best +0.69, w/o top 2 +0.61, share 13%, t 2.5); fresh names +1.31 (w/o best +0.84, w/o top 2 +0.76, share 36%, t 2.02 / 1.95; bar 2.04 missed; DEV +0.52, t 0.94); the frozen logistic is 0.7-2.2 points behind one fixed tree setting.
- **So:** the frozen weights in `frozen/ranker_coefs.json` are a research artefact for the forward re-score (KH-22) only. They should not be handed to Kestrel-M or Move Hunt as "the 12:00 ranker".
- **Note for KM-08** (open, lane M; this run did not edit its row): the 12:00 time, the afternoon-list target, the logistic form, the three baselines and noon direction are settled here (NOTES section 6). KM-08's dispatcher should re-check the row for overlap and keep 09:50 / 10:30, the next-60-minute target and the learner comparison.

---

## B. Research, display and tool proposals

### B1. Frozen forward re-score of the noon list (registry row KH-22; the named next step a PROMISING verdict requires)
- **What:** score ONCE, on at least 40 Live session-bar sessions from 2026-12-28, with the weights frozen here: A1 (12:00 ranker minus 09:50 ranker), A5 (fresh movers), plus two rows the skeptics built and that must now be registered: the 12:00 ranker minus the fitted "nine 09:50 facts + four range facts" baseline, and the next-session placebo. Bonferroni bar (2.50 for the family), day t and carry t both.
- **Evidence line:** A1 as above. Fitted-baseline row −0.20 / +0.78 (DEV / holdout). Placebo +1.95 (DEV, 174 sessions, w/o best +1.69, w/o top 2 +1.54, best-day share 14%, t 4.1) and +3.10 (holdout, 140 sessions, +2.92 / +2.75, share 7%, t 6.3 / 7.8).
- **Honest prior:** A1 holds near +5 to +7; the fitted-baseline row is about zero; A5 fails again. The value is a clean reading on sessions nobody has scored.

### B2. Afternoon movers in today's units (registry row KH-23)
- **What:** label and rank the afternoon move against the name's OWN morning range (who speeds up after noon), not against the 14-day ATR; then re-ask what 12:00 knows, against a fitted range baseline. Who only.
- **Evidence line:** the placebo above (about half of A1 is a slow property of the name); A4 on the % label +1.13 on the holdout (w/o best +0.98, w/o top 2 +0.87, best-day share 14%, top 5 days 50%, t 2.22 / 2.26, median session 0.00).
- **Honest limit:** a name that ranged wide all morning will rarely "speed up", so the base rate changes and the list may be thin; KQ-04 (claimed, lane Q) normalises triggers by the clock profile and should be read first.

### B3. Stock-specific movers only (registry row KH-24)
- **What:** rebuild the mover list after removing beta × SPY (or one row per underlying), then re-ask the standing who-moves questions (09:50 and 12:00 recall) on it.
- **Evidence line:** 20% of holdout afternoon movers are not class-known common stocks (27% on DEV-score); on 8 of 141 holdout sessions (22 of 175 DEV) half or more are index clones; A1 on common stocks only +5.45 (n 5,102 movers, 141 sessions, w/o best +5.30, w/o top 2 +5.15, best-day share 4%, t 9.4 / 10.3; post-hoc).
- **Honest limit:** who only; the hedge needs a beta, which is itself noisy intraday (Explorer B27 is the open beta row; not taken here).

### B4. How late do we see a fresh afternoon mover, and does its start show the side? (registry row KH-25)
- **What:** in event time: for each fresh afternoon mover, how many minutes after the move starts does a plain trigger (first 5-minute close outside the 12:00-12:30 range with volume above the clock norm) see it, how much of the move is left, and is the break's side right more often than 59.5%? Measured on the noon list's 50 names and on the whole universe as the base. Entries only at the trigger time; quote-costed.
- **Evidence line:** 77.4% of the afternoon 50 are fresh and the 12:00 state finds 15.6% of them; 56.3% of flagged moves start at 13:00 or later (n 2,103 flagged moves, 141 sessions); a 12:01 entry is stopped 40% of the time with the side known (hindsight ceiling +1.23R before costs, w/o best day +1.21; not a trade result).
- **Honest limit and conflict to name:** every fixed-clock breakout rule in this family failed (LD1-LD5, PMDRIFT, RANGEX1), so the prior for the side is "coin flip"; the measurement part (minutes to detect, move left) is the reason to run it. It is a detection-lag study on 1-minute bars, NOT a latency / streaming / limit-entry project (rule 26 ask-first): if the result ever pointed to faster data or order handling, that would go to the owner as a question, not a proposal.

### B5. Event afternoons: who moves when the clock decides (registry row KH-26)
- **What:** on FOMC decision days and FOMC-minutes days (14:00 ET; about 16 a year), measure who makes the afternoon list and whether facts known before 14:00 (rate-sensitive group, behaviour on the prior events, beta) find them better than the noon list. Measurement, split by date, smallest visible effect printed first.
- **Evidence line:** on 4 of 5 holdout FOMC sessions the noon list found 8-10% of the afternoon movers against 27.6% on other sessions (A1 +2.16, one day 63% of it, −0.75 w/o top 2); the 6 DEV FOMC sessions were normal (30%). 11 sessions: no reading.
- **Honest limit and conflict to name:** few events (the 2-year tier holds about 30). Any use as a day-type on / off switch is rule-26 ask-first and is not proposed; 13:00 Treasury auctions stay with Explorer-B's B21 and 10:00 macro releases with B40.

### B6. "Done by noon": which morning movers are finished (registry row KH-27)
- **What:** about 47 names a session are on the morning list; 21.3% make the afternoon list too. Measure what marks the other 79% at 12:00 (last-hour range and volume share, distance from the day's extreme), as a Move Hunt "what is left to take" number.
- **Evidence line:** morning-list names make the afternoon list 21.3% of the time against 3.3% for the rest; the plain morning range already finds 70.0% of carried movers (the ranker 70.2%); 15.6% of flagged movers have under 1R left at the 12:01 open against 8.6% of unflagged.
- **Honest limit and conflict to name:** a measurement only. Turning it into earlier exits or a filter on proven setups is rule-26 ask-first (STOP2) and is not proposed.

### B7. Capture on names we could trade (registry row KH-28)
- **What:** re-score the who-moves lists (09:50 and 12:00) on names that pass the live spread gate at the decision time, with the move measured in multiples of the name's own quoted spread; report the tradable capture rate beside the bar one. Needs a paced quote sample for both lists.
- **Evidence line:** 26.0% of flagged movers fail the gate against 16.2% of other top-50 names (paired +7.9 points, w/o best day +7.3, w/o top 2 +6.6, best-day share 9%, day t 3.31, carry t 3.52; 139 sessions); flagged movers 12.3 -> 9.1 gate-passing -> 8.3 tradable a session; top 50 spread +3.86 bp over other names (w/o best +3.74, w/o top 2 +3.64, share 4%, day t 8.19).
- **Honest limit:** most gate failures are the "quarter of the stop" leg, which depends on the 0.25 × ATR stop of this engine; KH-19 (usable pre-open watchlist) and KH-16 (restriction-aware down-moves) are neighbours and should share the quote sample.

### B8. Display-only idea: a noon "capture yardstick" line (owner's call; not built)
- **What:** in Move Hunt reports, next to the 3-bucket capture, one research line: "knowable at noon: about 12 of the afternoon's 45 movers in 50 names (8-9 tradable); we took N". It gives the afternoon capture rate a fair denominator. Display and research use only: no entry rule, no filter, no side.
- **Evidence line:** recall@50 27.6% on the holdout (141 sessions; 30.7% on DEV), 38.0% in 100 names, 51.7% in 200; on the stored Live Move Hunt catalogue 29.7% of rows decided after 12:00 (33 sessions, +7.37 points over the 09:50 list, w/o best +6.43, w/o top 2 +5.56, best-day share 15%, day t 2.61).
- **Honest limits:** bar-based, in ATR units, half of the edge over the 09:50 list is a slow name property, and on about 6% of sessions the "45 movers" are one index move. The owner has said the leaderboard has enough columns; this would be one line in a report, and only if it is wanted.

### B9. Tool notes for lane Q (NOT added to the registry by this run, to keep to lane H)
1. **Spread-by-clock table.** Two runs have now each pulled a one-off quote sample: about 23 bp at 09:51 and 12 bp at 11:21 (KH-04), 13.9 bp at 12:01 and 10.4 bp at 15:55 on the noon list (KH-05; other names 10.1 / 7.8 bp). A small measured table (09:50, 10:30, 12:00, 14:00, 15:55 by price and dollar-volume bucket) would replace the extrapolated "at the quote" line in every bar study. This repeats KH-04's proposal B7 with a second data point.
2. **Quote size unit.** The displayed size in the historical quotes feed changes from round lots (2025 sessions) to shares (late-2026 sessions). Any depth statement needs a unit check first; KH-04's "offer smaller than the position 43% of the time" should be re-checked.
3. **Cost with a stop.** A bar-study cost line should be the charge per trade including the stop's slip (here 0.064R / 0.125R / 0.188R), not the no-stop round trip (0.043R / 0.091R / 0.17R).

### B10. Do not re-cut the spent holdout
- The sessions 2026-06-01..12-23 were scored once on A1-A5 and B1, and the skeptics read about 230 post-hoc rows on them. Every follow-up above uses sessions from 2026-12-28 on.

---

## C. Lessons proposed for the shared memory (added to `KNOWLEDGE.md` as dated lines)

1. The noon who-moves list: level, gain over 09:50, and "carried names only" (section 4).
2. What the gain is made of: range facts; volume and position facts add under 1 point; half shows up next session (section 4).
3. No direction at 12:00 on a ranked list; break-even side accuracy 59.5% at the quote (section 4).
4. Tradable capture is about two thirds of bar capture; hits are wider than misses (section 2).
5. Spreads at 12:01 and 15:55; cost per trade with a stop (section 2).
6. A top-K gain must be tested against a baseline fitted the same way, and a same-day list against a next-session placebo (section 7).
7. ATR-unit mover lists fill with index clones on shock afternoons; the fund flag misses unknown-class funds (section 8).
8. FOMC afternoons are where the noon list stops working (lead only, 11 sessions) (section 4).

## D. Flags for the owners of other files (no file outside this folder, REGISTRY and KNOWLEDGE was changed)

1. **`HOLDOUT.md` in this folder was left as scored.** Read it with NOTES section 1: "more than this morning's movers" is withdrawn, "misses by a hair" overstates A5, its cost lines are no-stop levels, and its capture is on bars.
2. **KM-08 (lane M, open):** overlap note in A1 above and NOTES section 6. Row not edited.
3. **KH-20 (open, survivorship):** the leak skeptic adds a concrete method (fetch the delisted / renamed symbols of 2025-03..2026-10 and re-score base rates) and one fact (about 5 inactive names in a 2-year pack of about 4,300). Folded into the KH-20 line of thought rather than a new row.
4. **`research/explorer/2026-12-26-B-tradable-shorts/results/classes.csv`:** 10-13% of eligible rows have no class, among them leveraged and volatility funds (UVIX, FNGU, NVDX, SKYD, GPIQ). A "without leveraged funds" cut built on it is weaker than it reads.
5. **Live pack universe files:** dated the session day with no build hour in the pack; 2026-10-06 uses the next day's file. Worth a time stamp in the pack metadata (data owner's call).
6. **Alpaca use to judge:** the costs skeptic's about 512 paced quote GETs ran 21:35-21:55 ET with the market closed, at most 30 a minute.
