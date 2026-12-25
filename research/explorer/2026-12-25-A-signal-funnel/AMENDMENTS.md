Educational only — not financial advice

# A9 amendments (critic, 2026-12-25, before any R was scored). Stricter reading wins over PREREG.
Read for this: code, schemas, block counts, clocks, exit reasons. No R of blocked signals, no run 2 / run 3 trade. Counts below = nine testing accounts.

**Facts from the code and journals**
1. Gate order (`runner._enter`): same moment, 09:50, mismatch, **BURST, borrow (shorts)**, `risk.check` [halted, min price, account loss, **DAILY-STOP**, max trades,
   max positions, twin, opposite, lot cap, through stop / target], then the quote: crosscheck, **SPREAD, SPREAD-STOP, COST**, passed at quote, **SIZE**. A row's reason is only the first gate that hit.
2. Consequences: DAILY-STOP and HELD shorts already passed borrow; only BURST rows need a borrow mask. BURST, DAILY-STOP and HELD rows have **no quote** (0%).
   Same-symbol quote within 30 min: 18-19% of DAILY-STOP and 15% of BURST opportunities.
3. The runner never acts on `exit_by`, and U2 sets `scale_out_max_per_day: 0`. Live exits are stop, target, time stop, breakeven / trail, SPY exit, flatten.
4. Blocked opportunities / symbol-days in the 15 R sessions: SPREAD 1,599 / 1,264; SPREAD-STOP 647 / 535; COST 2,346 / 1,707; DAILY-STOP 3,057 / 2,601; BURST 345 / 344 on 7 days (one setup 44%); HELD 59 / 55.

**Yardstick**
5. Exits: build each setup from that day's frozen block with `build_strategies` and copy its be / trail / time-stop / SPY-exit values to the Signal (holdtr trails are set in code, not in the block).
   Force `exit_by=None` and `scale_out_r=None` (the config default 1.0 would wrongly scale). Management set per signal inside a module: rebuild it, else drop the setup from blocked AND taken and count it.
6. Clock: convert bar `ts` to New York time. Flatten 15:55, **12-24 at 12:55**; cut 12-24 bars at 13:00. Every row enters as "market" (a journaled stop entry has already triggered).
   First bar more than 120 s after the signal: drop and count. After entry fill missing minutes with the last close, volume 0, because the engine's time stop counts bars.
7. Rows the engine refuses: target already passed = no trade, counted. Stop already passed = excluded, but COSTLY must also hold with those rows at -1R.
8. R basis: |ref - stop| on both sides; restate Live R as pnl_adj / (|ref - stop| x shares), joined by broker_order_id. Never mix with the journal's |entry - stop|. Print bias on both bases.
9. Quote fallback: nearest in time first, any account, up to that moment before later ones; report the share from each fallback step per gate.

**Calibration and bias**
10. Bias = yardstick minus Live, session-equal-weighted. Print it by side, exit reason and time of day, and for taken trades NEAR each gate: spread 20-30 bps, spread / stop 0.15-0.25, stop cost 0.10-0.15R.
    SPREAD, SPREAD-STOP and COST subtract the larger of the pooled and own near-gate bias (stratum of 50+ trades). Beyond the gate it is extrapolation: say so.
11. Subtracting bias or adding cost is conservative only for COSTLY. **EARNS ITS KEEP must hold with no bias subtracted**, and with |bias| added back when the yardstick is below Live.
12. The paired test uses yardstick R on both sides, never blocked yardstick minus Live.

**Dependence and the decision statistic**
13. **Symbol-day rule:** within a gate, average all opportunities of one symbol and day (all setups, copies, both sides) into ONE value first. Group a leveraged / inverse ETF with its underlying where the repo maps it.
    N = symbol-days; opportunity counts are shown beside it, never used as N.
14. Decision number = mean of the session means (each session equal, sessions with 5+ symbol-days). t with sessions - 1 df, two-sided, plus an exact session sign-flip p; use the larger p for Holm (always 6 gates).
    The pooled symbol-day mean must have the same sign. Best-day share and w/o best day use the same session means.
15. Floor for any verdict: 10+ such sessions AND 100+ symbol-days (unmasked). Otherwise **NOT SCOREABLE**, never "no effect". BURST and HELD already miss it: description only, still in the Holm six.
16. COSTLY also needs mean > 0: without the top setup, without the top 5 symbol-days, and without symbol-days another setup already took on the same side (17-23% of SPREAD, SPREAD-STOP and DAILY-STOP rows).

**Selection**
17. "Blocked" uses the future (no fill later that day). Repeat test 1 with blocked-then-filled rows included at their first blocked price (SPREAD 22, others 0). COSTLY must hold there.
18. Rows blocked after the setup's own earlier fill on that symbol-day count as taken and vanish from the test: DAILY-STOP 305, HELD lot cap 106 of 108, SPREAD 61. Show them in the funnel; do not score them.
19. **DAILY-STOP paired rule.** The stop fires because that setup-day's fills lost, and every blocked row comes later than every taken row (177 of 177 setup-days). Same-setup blocked minus taken
    is therefore biased UP by construction and mixes in time of day. Do not compute it for the verdict; if shown, label it "biased by design".
    Replacement: each blocked symbol-day minus the mean yardstick R of opportunities TAKEN by setups NOT stopped that day, same date, side and clock hour, other symbols, 5+ of them (exists for 93%).
    Average per session, then rule 14. It describes the tape and cannot by itself create a COSTLY verdict.
20. DAILY-STOP is COSTLY only if test 1 passes AND the rule 19 difference is not negative. Report closed (751 in 17 sessions) and open (2,524) versions separately but as one gate; no tuning of the -2R level.
21. The other paired tests keep same setup and day, but restrict taken rows to within 60 min of the blocked one and print the pair count.
    On a day the setup was later stopped its taken rows are loss-selected too: repeat without stopped setup-days.

**Mask**
22. COST is exact for every row from ref, stop and the config costs (it would stop 20-27% of DAILY-STOP rows). SIZE: from 5-minute bar volume and the U2 slot / share rules.
    SPREAD and SPREAD-STOP: own quote, else same symbol within 30 min, else **unknown**. Unknown rows stay in with imputed cost, but COSTLY must also have mean > 0 on the known-only rows (100+ symbol-days, else not COSTLY).
23. Borrow for BURST shorts: a same-day journal row (ETB skip = no; short that got past borrow = yes), else unknown. The repo's `universe.csv` is from 10-05 and the local data branch holds
    only the 12-24 file: do not use either as "that morning's" list.
24. The mask is one signal at a time. Letting a gate go would add lots, move the daily stop, the burst count and the account halt: no total R and no "the gate cost us X" may be quoted.

**Claims**
25. The window is not unseen: the Mon / Thu audits already printed what-if sums for these same sessions. PASS means "worth a forward test", never "confirmed".
26. Fifteen sessions in one month, one a half day: the MDE decides how a NOT SHOWN reads. If the MDE is above 0.10R, write "could not tell", and FAIL may not be worded "the gates are not where profit is lost".
27. The ledger in this checkout stops at 12-02; take later rule changes from the ledger on the code branch (305 rows) and flag HALT-SCALE-1202 (from 12-03).
28. Every sensitivity in rules 7, 11, 16, 17 and 22 is a required hurdle, not an extra chance to pass; count each in configurations tried. Nothing outside PREREG and this file may upgrade a verdict.
