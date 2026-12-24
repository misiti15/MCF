# PREREG — A5 cost model audit (Explorer-A, written 2026-12-24 ~01:50 ET, before any scoring)

Educational only — not financial advice. Research only: no orders, config, setup, exit, seat or workflow changes.

**Question.** LR8 (`mcf/costs.py`) adds a modelled cost on top of every Alpaca PAPER fill. Is that extra charge at least as large as
what the same order would have lost against the real market (SIP tape), on average and in every account, size bucket and time of day?

**Why not a repeat.** Earlier checks (live_ready LR8, primshorts_1126 LIVE-L, shortcost_1127, stopx_1127 step 0, consultant_p4) compared
paper fills with decision prices or bars, and end by 12-04. consultant_p4_1204: "OK for paper. Unknown for real money".
None tested the paper fill itself against NBBO and prints, and none covers the ARENA rulebook (12-02) by account.
Not a rule 26 item: no execution, limit-entry or latency change is studied or proposed.

**Seen before writing.** Row counts, columns, four sample trades, notional / share distribution, and a 136-lot plumbing check on
11-10 (outside the window; only structure looked at). No slippage, gap or R number of the window has been computed.

## Data
- Live (paper, run 1), 10 journals, entry dates 2026-11-12..12-23 = all 29 sessions booked on LR8 (the topic said 30; the 30th
  predates the model). 27,908 lots. Graveyard (9,465) is reported separately, never in the headline.
- SIP NBBO and prints around each fill (pull_events.py), 1-minute SIP bars for target symbol-days (pull_bars.py). Half-day 12-24 not used.
- Rule changes inside the window: 12-02 ARENA (1R 0.25% -> 0.125% of equity, -2R stop everywhere), 12-03 halt scale, 11-20 stop rounding,
  11-19 target-quote check, 11-21/23 burst brake. All results also split before / from 12-02.

## Tape-honest fill (TAPE), one definition per leg. Add-on = how much worse than the paper fill, $/share; positive = paper flattered
- **Entry:** far side of the NBBO 0.25 s after submission (`signal_time`) vs the paper entry.
- **Stop exit:** first eligible round-lot print at/through the stop in the last 90 s before the paper exit, then the near side of the
  NBBO 0.25 s later, vs the paper exit. No such print, or stop moved (paper exit better than the journal stop by > 0.02R): NBBO at the
  paper exit + 0.25 s. Shares of each case reported.
- **Target exit:** filled at the limit only if some later print / bar goes >= $0.01 beyond the limit before the stop is touched
  (same minute: stop first). Otherwise the lot runs on to its stop, or to the 15:55 close, with LR8's own exit charge. This is
  "Live + 1-min counterfactual". Shown next to the simple version (always filled at the limit).
- **Flatten / time stop / SPY exit:** near side of the NBBO at the paper exit time vs the paper exit.
- Fees are the same on both sides; checked separately against published rates. Borrow (0 in LR8) as a 1.2 bp sensitivity on shorts.
- Scaled / multi-part exits (~240 lots) left out and counted. Missing quote = left out and counted. **Large gaps are never trimmed from the headline.**

**Main number:** margin M = LR8 add-on minus TAPE add-on, in R per lot (R = |entry - stop| x shares). M > 0 = conservative.

## Primary cells (19) and verdict
Account (10, Graveyard info only) + shares per order (1-2, 3-9, 10-49, 50+) + exit time (before 10:30, 10:30-12:00, 12:00-14:00,
14:00-15:45, after 15:45). Ranges: session-clustered bootstrap (2,000), one-sided 95%, Holm across the cells.
- cell **UNDER-CHARGED**: M < 0 and significant after Holm, or M < -0.01R with n >= 100.
- **PASS** (still conservative everywhere): pooled testing M has a lower bound > 0 and no testing cell is UNDER-CHARGED.
- **PROMISING:** pooled lower bound > 0 but at least one cell under-charged. **FAIL:** pooled lower bound <= 0.
Secondary (information): price, exit type, side, spread / stop, period, latency 0 / 1 / 2 s, displayed size vs order size at 1x, 10x, 50x.
Also: how many setups with >= 30 lots change the sign of avg R between LR8 and TAPE (count only; no setup is judged).

## Refit (one candidate, only for PROPOSALS)
LR8b = same formula with refitted entry / stop / market constants plus one target charge, fitted 11-12..12-07, scored once on 12-08..12-23.
Good if mean |M| over the 19 cells falls and pooled M stays >= 0. Never adopted here.

**Configurations planned: 6** (headline; target-always-filled; latency 0 / 1 / 2 s; LR8b). Everything beyond is marked [added] and counted.
