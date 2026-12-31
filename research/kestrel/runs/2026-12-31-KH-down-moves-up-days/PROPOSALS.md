Educational only — not financial advice

# KH-06 Big DOWN moves on SPY-up days — PROPOSALS (nothing here is applied)

Run 2026-12-31-02 KH. Every item is a proposal. No setup, exit, config, rule, workflow, account, ledger, backlog, inbox or decision entry was changed by this run. Evidence: `NOTES.md` in this folder (verdict WHO FAIL, WHICH WAY FAIL, CAPTURE FAIL; about 368 configurations).

All numbers below are from a bar study (DEV on 2-year history bars, 2025-04-07..2026-05-21, scored on the last 175 sessions; HOLDOUT 2026-06-01..2026-12-23, 141 sessions = 88 on 2-year history bars + 53 on Live session bars), not Live trades and not a 2-year backtest. Costed numbers: engine "KH-04 bar-return event study with costs", short at the 09:51 open, 1R = 0.25 × ATR14, 90-minute exit; costs LR8-strict and "at the quote" (Alpaca SIP quotes sample at 09:51:00 and 11:21:00, 5,373 name-sessions).

**In plain words (5 lines).**
1. **No setup proposed, no gate, no ranker to hand on.** Nothing survived: the 09:50 list knows who moves and not which way, and a short of it loses 0.25R a trade at the real quote.
2. No forward re-score is needed (nothing was PROMISING).
3. Three measurement follow-ups are proposed as new registry rows (KH-29..KH-31): earnings names as a short side-free "will move" list, down-movers after the tape has declared itself up, and when a flagged mover becomes tradable. None is a trade.
4. Three data-tool fixes for whoever owns the files (earnings calendar, prior close after an excluded pack, class rows for leveraged single-stock products).
5. Six lessons went to the shared memory (`KNOWLEDGE.md`); notes for the owners of open rows KH-10, KH-16, KH-24, KH-28, KQ-14 are at the end.

---

## A. Setup proposals

### A0. No setup proposed
- **Evidence (every finalist):**
  - C1, short the shortable top 50 at 09:51: −0.182R after LR8-strict on DEV-score (6,358 trades, 175 sessions, day t −4.91) and −0.109R on HOLDOUT (5,585 trades, 141 sessions, w/o best day −0.119, w/o top 2 days −0.127, best-day share n/a, day t −2.83, carry t −2.94); at the measured quote −0.252R (2,248 sampled trades, 141 sessions, −0.264 / −0.274, day t −5.79); before costs +0.013R; excess over a matched random short −0.032R (−0.038 / −0.045, day t −1.14).
  - A1, side-aware minus side-free list, recall@50 of the 25 down-movers: −1.37 points on DEV-score (175 sessions, day t −2.74) and −0.79 on HOLDOUT (164,756 name-sessions, 141 sessions, w/o best −0.89, w/o top 2 −0.98, share n/a, day t −1.52, carry t −1.40). A2-A5 all negative (NOTES section 2).
  - B1, bad-earnings mark, down list minus up list: −4.67 points (836 marks, 66 HOLDOUT sessions, w/o best −3.82, w/o top 2 −3.10, share 19%, day t −1.80, carry t −2.19); pooled over all marks −1.67 (day t −1.17).
- **Mechanisms tested and their fate:** M1 "a name that falls on a rising tape falls for its own reasons, and those leave side marks before 09:50": falsified (A1, A3, mirror control). M3 "bad news keeps going": falsified, and so is its rival "it bounces" (no lean). M4 "selection is not a trade": confirmed.
- **What would have to be true to revisit:**
  1. A side mechanism that names its condition at decision time and is not one of the 12 side facts tried here (gap side, 20-minute move side, strength against SPY and sector, sector move, prior-day return and drop, run-up, VWAP side, distance from the low, restriction) nor the first earnings reaction.
  2. Precision on tradable names (shortable AND passing the live spread gate) of at least **24%** for the side traded; the list gives 9.3% down and 9.3% up.
  3. A unit and an entry that do not select the widest names: half of the list and two thirds of its hits fail the live spread gate at 09:51.
- **Not proposed, on purpose (rule 26 and this run's evidence):** any up-day or up-morning switch (the 09:50 state is no up-day proxy: 23.4% end up against 22.7%); any short tilt, hedge or sizing tilt from the list; any use of the list, the earnings mark or the spread finding as a gate, filter or cap on proven setups; any earlier exit; any limit-entry or latency project (the 09:52 entry changes nothing: +0.020R gross, t 1.6).

### A1. No Move Hunt / Kestrel-M ranker proposed
- `frozen/ranker_coefs.json` is a research artefact. The side-aware weights are worse than or equal to the side-free ones on every block; they should not be handed on. The side-free nine refitted on the down target equal the KH-04 score within 0.2 points (26.0% vs 26.2%).

---

## B. Next measurement steps (registry rows added by this run; each needs its own pre-registration and sessions from 2026-12-28 on)

### B1. KH-29 — Earnings names inside the 09:50 list: a short, side-free "will move" list
- **What:** with a decision-time-clean earnings mark (results headline stamped before 09:50, no full-day volume pick), measure precision of "earnings name inside the side-free top 50" for being one of the day's 50 movers (either side), at list lengths 5-15, against the same-length top of the plain list; who only.
- **Evidence line (post-hoc, HOLDOUT):** inside the side-free top 50 an earnings name makes the down list 30.3% and the up list 29.5% of the time, against 9.9% / 9.8% for other listed names (1,714 earnings name-sessions, 63% of them in the top 50; per-session robustness for this cut not computed). The mark itself against matched controls: +7.80 points (141 sessions, w/o best +7.47, w/o top 2 +7.19, best-day share 5%, day t 8.71, carry t 5.14; shifted-calendar placebo −0.24). At 50 names it adds 0.00 points of recall (66 sessions, 95% ±1.4).
- **Mechanism:** a results day is a scheduled reason for repricing that lasts the session; it is known before the decision and does not depend on the tape.
- **Honest prior:** the precision holds near 50-60% two-sided at short lengths; it gives no side (B1 failed) and the names are the wide-spread ones. Its use would be as a Move Hunt yardstick or as the population for KH-09 (realised against implied move), not a trade.

### B2. KH-30 — Down-movers after the tape has declared itself up
- **What:** the owner's 12-22 question has no decision-time version yet, because "SPY up in the first 20 minutes" does not mark an up day. Measure, at 11:00 / 12:00 / 13:00, a state known at that time ("SPY above its 09:50 price by more than X and above its session VWAP"), how often it ends as an up day, and then the down-movers FROM that time on in those sessions: how many, how big (ATR and spread units), what marks them against matched names, how many are shortable and pass the spread gate. Counts and anatomy first; one trade form only if a mark separates down from up.
- **Evidence line:** S950 up-state → ex-post up day 11 of 47 holdout sessions (23.4%; base 22.7%), 19 of 52 on DEV (36.5%; base 30.9%). On ex-post up days (description) the 25th down move is 0.87 ATR against 1.07 on down days; the list short is −0.389R (1,238 trades, 32 sessions, day t −6.70) against −0.335R for a random short.
- **Mechanism to test:** once the tape is visibly up, a name still falling is no longer "early noise" and the tide no longer explains it. Honest prior: who yes, side no, as at 09:50.
- **Fence:** a measurement by decision-time state. Never an on/off switch, gate or hedge (rule 26). KQ-14 (does any 09:50 reading forecast the close) is not consumed.

### B3. KH-31 — When does a flagged mover become tradable, and what is left then?
- **What:** for the names the 09:50 list flags, follow the quoted spread by minute (paced quote sample, market closed) from 09:51 to 11:21: at what minute does the name first pass the live spread gate, and how much of its eventual move (down and up) is still ahead at that minute? Compare with unflagged names. A capture measurement in minutes and R.
- **Evidence line (HOLDOUT, Alpaca SIP quotes sample):** 09:51 spread on listed shortable names 26.9 bp mean / 19.1 bp median against 14.0 bp at 11:21; 51.3% of events and 63.7% of hits fail the gate at 09:51 (hits minus other listed names +10.8 points, 120 sessions, w/o best +10.1, w/o top 2 +9.5, best-day share 7%, day t 3.11, carry t 3.01); precision 9.3% among gate-passing against 15.5% among gate-failing names (−4.5, w/o best −4.9, w/o top 2 −5.2, day t −3.07); tradable capture 1.6-1.8 of 25.
- **Mechanism:** spreads are widest right after the open and in names with fresh news; the move and the spread decay on different clocks.
- **Fence:** a measurement of what is takeable. Not a latency, streaming or limit-entry project and not a spread-gate change (rule 26).

---

## C. Data-tool fixes (for the files' owners; this run changed none of them)

1. **Earnings calendar** (`research/earnings_cal_1222/build_calendar.py`, `pick()`): the event day inside a 45-day cluster is chosen by the largest full-day volume ratio, known only at 16:00; the clustering also lets a later headline remove an earlier one. 1,033 of 7,750 events had more than one candidate. Effect on this run: precision 22.8% → 20.0-22.4%. Any study that uses the calendar as a decision-time feature should use "first results headline in 45 days, stamped before the decision" instead.
2. **Prior close after an excluded pack** (KH-04 / KH-05 / KH-06 builders): on the session after a half-day or short pack the "prior close" is two sessions old and `prev_is_lag1` stays true (3 holdout sessions, 3,604 rows; 2026-12-16: 1,155 of 1,159 names differ). Fix before the next lane-H build: take the prior close from the daily file, not from the previous good pack.
3. **Class rows for leveraged single-stock and volatility products** (`explorer/2026-12-26-B-tradable-shorts` classes file): names without a class row are 11% of rows but 30% of the %-ranked down list on the 2-year tier (median absolute beta 4.0; e.g. UVIX, SVIX, MSTZ, SMCX, PLTU, TSDD). A beta-of-2-or-more rule from prior sessions would flag them at decision time. Until then use "class-known common stocks" for any fund-free cut (also relevant to KH-24).

---

## D. Notes for the owners of open rows (their questions were not answered here)

- **KH-10** (pre-09:50 headline as an in-play tag): this run measured only the raw anatomy (live-ingested headline 41.6% of down-movers against 30.5% of controls, 44 sessions, and 41.0% of up-movers). The lift over the price facts is still open. Lesson from own earnings: a strong mark (+7.8 points) added 0.00 at 50 names.
- **KH-16** (restriction ceiling): bar-proxy inputs only: 8.4% of the 09:50 list is restricted at 09:51 against 3.0% of all names; 10.3% of flagged down-movers; 0.8% of entries trip the rule within 90 minutes. The proxy was not checked against an exchange list.
- **KH-24** (list without index clones): the fund flag misses unclassified leveraged products (item C3); a units effect of +2.87 points on the % label fell to +0.86 / +1.60 on common stocks.
- **KH-28** (capture on tradable names): its 09:50 half now has numbers (1.8 of 25 gate-passing; precision 9.3%); the ranker re-scored on a spread-unit target is still open.
- **KQ-14** (does anything predict the tide at 09:50): counts only from here: the plain 09:50 SPY state gives 23.4% up days against a base of 22.7% (holdout), 36.5% against 30.9% (DEV).
- **KH-19** (pre-open watchlist): prior-close facts alone find 11.4% of the down 25 in 50 names (2.7x random); yesterday's list scored today 9.1%.
