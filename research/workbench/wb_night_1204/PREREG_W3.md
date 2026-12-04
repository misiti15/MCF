# WB-NIGHT-1204 — Wave 3 pre-registration (written and pushed BEFORE scoring)

Same pipeline, legs, pass rule as PREREG_W1.md. Educational only - not financial advice.
The parent's raw hits are built from its live module with the module's hard-coded 10:30-12:00 window widened to 09:50-15:00 (file
GEN-261021-01-beardiv-lam-short-WIDE.py in the engine root, identical otherwise; diff checked against the trunk module); the parent is then
scored with its live YAML window 10:30-12:00 applied explicitly (evalx.build now applies the parent's YAML window when a spec has none -
a no-op for every earlier parent, whose raw hits were built inside that window). Split (C3-WB rule 3) from the live journals to 12-03:
7 traded sessions, FIT = 11-13..11-20, CHECK = every replay session after 11-20 through 12-03 (thin).
Wave 1 and 2 results had been read before this wave; this copy uses none of them (different parent, frequency change, mechanism from
the live record and the Contender bar).


| # | copy | built on | change(s) vs parent | mechanism (from FIT-half live evidence) |
|---|---|---|---|---|
| 1 | `GEN-261021-01-BearDiv-RVolDayle0p47-BarsSinceHODle0-LAM-SPYltm0p25-t1s1-short-WB1` | parent | window 10:30-12:00 -> 10:30-14:00 (frequency: more active days) (`{"window": [1030, 1400]}`) | Proven parent (live 27 trades to 12-03 / 37 to 12-04, avg R w/o best day +0.32, best-day share 35%); its only gap to the Contender bar is reps = ACTIVE DAYS (8 of 15; rule 26: trade counts are not reps, so refire would not help). The signal (bearish RSI divergence at a new high of day, quiet volume, SPY down > 0.25%) is a midday-exhaustion mechanism with nothing specific to 12:00: the 10:30-12:00 slot is the Generator's LAM template, not a mechanism boundary. Extending to 14:00 keeps >= 115 min for the 1R target before the 15:55 flatten. Frequency change only (C3-WB rule 1). If it passes, the reps argument favours MODIFY IN PLACE (ODPREP option: too few reps to split) - an owner / seat decision. |

Copies pre-registered in this wave: **1**. Educational only - not financial advice.
