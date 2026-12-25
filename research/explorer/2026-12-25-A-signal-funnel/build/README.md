Educational only — not financial advice

# A9 build: the opportunity table

`PYTHONPATH=/home/user/MCF python build_opps.py [state tree root]` (3 s) writes `opps.csv.gz` (26,900 rows) and `reconcile.json`.
Source: Live only (journal run 1 signals and trades, the runner's quote log). What-if (run 2) and Shadow (run 3) are never read.
**No R was computed for any blocked row** (asserted in the script). Configurations tried: 0; this is a table, not a test.

**One row** = setup x symbol x side x date, with arena (nine testing accounts) and Graveyard kept apart (40 setup names occur in both, never
on the same day). A TAKEN row is described by its **first submitted** signal; a blocked row by its **first** signal of the day.

## Columns
| Column | Meaning |
|---|---|
| opp_id | date, arena / gy, setup, symbol, L / S (unique) |
| date, account, account_name, setup, family, symbol, side | side 1 / -1; family = `shadow_calib.family_of` |
| arena | False = Graveyard |
| ts_et | the journal time = **start of the poll**, not the moment of the decision (see Surprises) |
| ref_price, stop, target, entry_type, entry_price, bar_time | the signal's own values; bar_time = HHMM ET of the decision bar (read as text) |
| gate, gate_sub, reason | TAKEN or the first blocking gate; finer split; the raw journal text |
| delayed | taken after at least one earlier blocked row that day |
| n_rows, n_fills, n_accounts | raw rows / submitted rows / accounts behind the opportunity |
| bid, ask, spread_bps, quote_ts | the runner's own quote; empty where the gate acts before a quote is fetched |
| stop_cost_r | the COST gate's formula from ref, stop and config costs, for every row (a gate input, not a result) |
| live_r | TAKEN only: Live R after costs, `mcf.costs.cost_r_lr8` (basis: abs(entry - stop)), first fill only |
| live_r_ref | TAKEN only: pnl_adj / (abs(ref - stop) x shares), the basis AMENDMENTS 8 asks for |
| pnl_adj, live_entry, entry_time, exit_time, live_exit, exit_reason, shares | TAKEN only, from the Live trade (ET times) |
| first_gate ... first_target | the day's first row; use for delayed rows (AMENDMENTS 17) |
| gates_before_fill, gates_after_fill | `GATE:count` of blocked rows before / after the setup's own first fill (AMENDMENTS 18) |
| signal_id, broker_order_id | keys back to the journal |
| r_partial_pack | 12-02 and 12-15: in the counts, out of every R number |

Gates: SPREAD, SPREAD-STOP, COST, DAILY-STOP (closed / open), BURST, HELD (opposite, lot cap, max positions; no twin block occurred), BORROW,
HALTED (incl. account daily loss), SIZE, MISSED, PASSED, XCHECK (crosscheck, position mismatch), MIN-PRICE, REJECTED.

## Reconciliation (17 sessions)
| | Arena | Graveyard | All |
|---|---|---|---|
| Raw journal rows | 20,948 | 8,632 | 29,580 |
| Opportunities | 19,073 | 7,827 | 26,900 |
| Taken | 6,749 | 3,858 | 10,607 |
| of these delayed | 22 | 24 | 46 |
| Extra fills of a taken opportunity | 217 | 98 | 315 |

Arena raw rows: opportunities (taken + blocked) + extra fills + repeats = raw, for every gate (asserted).

| Arena gate | Raw rows | Blocked opps | Repeats | Before own fill | After own fill | Opps / symbol-days in the 15 R sessions |
|---|---|---|---|---|---|---|
| DAILY-STOP | 4,349 | 3,275 (open 2,524, closed 751) | 769 | 0 | 305 | 3,057 / 2,601 |
| COST | 2,840 | 2,623 | 217 | 0 | 0 | 2,346 / 1,707 |
| BORROW | 2,628 | 2,628 | 0 | 0 | 0 | 2,178 / 979 |
| SPREAD | 2,087 | 1,844 | 123 | 59 | 61 | 1,599 / 1,264 |
| SPREAD-STOP | 735 | 733 | 2 | 0 | 0 | 647 / 535 |
| HALTED | 504 | 504 | 0 | 0 | 0 | 491 / 461 |
| BURST | 391 | 391 | 0 | 0 | 0 | 345 / 344 (7 sessions) |
| HELD | 179 | 71 | 2 | 0 | 106 | 59 / 55 |
| MISSED | 110 | 110 | 0 | 0 | 0 | 101 / 86 |
| SIZE | 94 | 94 | 0 | 0 | 0 | 76 / 58 |
| MIN-PRICE | 39 | 28 | 11 | 0 | 0 | 28 / 14 |
| PASSED | 14 | 13 | 1 | 0 | 0 | 13 / 13 |
| XCHECK | 12 | 10 | 2 | 0 | 0 | 6 / 5 |

These counts match the critic's own (AMENDMENTS 4, 17, 18, 20). Graveyard detail: `reconcile.json`.

Checks: 10,922 of 10,922 submitted rows join to one Live trade (100%; no trade without a signal, no duplicate order id); 0 unmapped reasons;
0 duplicate opp_id; 0 opportunities in two accounts; quote log joins 29,580 of 29,580 rows with 0 bid / ask differences;
stop_cost_r equals the journal's own figure to 0.0005 on 9,472 rows; trade stop = signal stop on every fill.

Live, taken, 17 sessions, first fills, trade-weighted (context only): arena mean -0.024R (live_r) / -0.030R (live_r_ref); Graveyard -0.101R / -0.098R.

## Surprises the scorer must handle
1. **The journal time is the poll's start.** Arena quotes were read a median 54 s later (95%: 131 s) and fills came a median ~60 s later. The PREREG entry
   (open of the first bar starting at or after ts_et) is before the Live fill in 66% of arena trades and 60 s or more before it in 17%.
   So the yardstick can enter at a price Live never had. Calibration has to show whether that matters; print it by lag. For blocked rows with a quote, quote_ts is the real decision time.
   Rows with no quote (DAILY-STOP, BURST, HELD) have only ts_et.
2. BORROW is journaled once per setup, symbol and day, so its raw count is a floor and its later signals are invisible.
3. The two R bases differ little on average (0.002R) but by up to 3.6R on single trades (tight stops).
4. 5 blocked rows have the stop on the wrong side of the ref price (BORROW 2, PASSED 2, BURST 1): no trade is possible there.
5. A few quotes in blocked rows are stale (XCHECK, up to 499 s old).
