# PREREG — A1 live-information yield (Explorer-A, written 2026-12-23 ~10:55 ET)

Educational only — not financial advice. Research only; nothing is applied. Source: **Live** (paper, run 1), LR8 R after costs.

**Question.** Which accounts / setup families turn seat-sessions into active days fastest, and can seat *placement*
(which account, which family mix) raise active days per seat without crowding?

## Seen before writing
- accel_1222 (all of its report), incl. 58% silent (61.7% ARENA), family-mean rho 0.59, GEN screen day-rate rho 0.77/0.58
  (post-hoc), lost decision bars 0.7%, winners per seat-session equal by source.
- While checking the rebuild: totals only (46,526 trades to 12-21; 176 seated / 67 active per ARENA session), only 7
  setups changed testing account inside ARENA, no setup sits in two testing accounts on one day; one account's (Testing D)
  skip-reason counts. **No** per-account, per-family or placement activity figure had been computed.

## Data and definitions
- data/ built by build.py: 55 sessions 2026-10-06..12-22 (12-22 is new; accel never saw it). 12-23 is not used.
- Testing accounts = primary(H), testing(G), testing2(A), explore1(B), livelab(C), testingd/e/f, gen. Graveyard is excluded
  everywhere except where named.
- seat-session = setup enabled in an account on a date. active = it closed >= 1 Live trade that date. rate = active / seated.
- Windows: PRE = 10-06..12-01 (old rules); ARENA-A = 12-02..12-11 (8 sessions); HOLD = 12-14..12-22 (7 sessions). 12-02 is
  the ARENA rule change (1R = 0.125%, -2R per-setup stop, 400 slots), so PRE->ARENA mixes drift with that change.
- Skip buckets. PLACEMENT-FIXABLE (depend on who shares the account): already_in_symbol, opposite_side, twin, lot_cap,
  slots, buying_power, halted/halt/shock. NOT FIXABLE by placement: spread, cost_filter, not_shortable, liquidity_cap,
  setup_daily_loss, burst_brake (per setup), max_positions_setup, passed, quote, rejected, other.

## Tracks (one primary configuration each; any extra is labelled [added] and counted)
- **T1 silence waterfall (ARENA).** Each silent testing seat-session is: no signal / signals all blocked by NOT-FIXABLE only /
  at least one PLACEMENT-FIXABLE block / other (submitted, not filled). The placement ceiling = share of silent
  seat-sessions with >= 1 placement-fixable block, i.e. the most active days that any re-seating could recover.
- **T2 account effect.** (a) ARENA, expected rate from setup-level history elsewhere is thin (7 movers), so: account rate minus the rate
  expected from its family x side mix (expectation leave-account-out), with session-cluster bootstrap CI and a permutation of
  setups across accounts (1,000 draws, seed 1223) for the spread across accounts. (b) Movers over the whole window
  between testing accounts: within-setup change in rate, date fixed effects. (c) Variance shares of `active`:
  setup / date / account.
- **T3 placement counterfactual.** Using ARENA signals: re-seat setups over the 9 accounts (same seat counts per account)
  to minimise same-symbol conflicts, learned on ARENA-A, scored on HOLD: active seat-sessions recovered and
  conflict blocks, vs the actual seating and vs 200 random seatings. Also the crowding slope: does a setup's blocked share rise with seats in
  its account?
- **T4 family mix and seat order.** Does a family's (truth `family_of`; GEN split by window x side) rate on PRE predict its ARENA rate,
  and ARENA-A predict HOLD? Spearman + seat-weighted MAE vs the global mean, families with >= 10 seat-sessions in both windows.
  Then PROJECTION: active days and reps-gate arrivals per week from 40 added seats under the current mix vs the best 3 families
  chosen on ARENA-A and valued at their HOLD rate.
- **T5 is an active day really new information?** Within-family vs between-family correlation of daily mean R on common active days;
  share of trades that duplicate another testing setup's symbol+side within 10 minutes the same day; effective
  independent active days per seat-session by family (active days / design effect). Re-rank families on it.

## Bar
A placement or mix lever is **PASS** only if, on HOLD, it gives >= +5% (relative) active seat-sessions, the session-clustered 95% CI
excludes 0, the placement-fixable blocked share of signals does not rise by > 1 point, and the independent verifier reproduces it.
Right sign but missing the CI or size = **PROMISING**. Otherwise **FAIL**. T1's ceiling below 5% closes account placement regardless of T3.
No R-based selection and no kill/bench suggestion comes out of this study (rule 26; playing-time rule: low-activity setups keep their seats).
Any cited setup record shows avg R, w/o best day, best-day share and day t.
Planned configurations: T1 1, T2 3, T3 2, T4 2 + 1 projection, T5 3 = 12.

## AMENDMENTS (critic, before scoring)

Critic saw only structure: columns, reason texts and arena-wide bucket totals, seat counts per account, halt-row totals by date,
seated setups per window. No rate by account, family or placement was computed. Nothing below loosens the bar; where an
amendment and the text above differ, the stricter reading applies.

1. **Seats, side, clean rows (all tracks).** Drop rows with `seat_inferred = 1` (4 rows: all of Primary on 10-06, seated only because it
   traded). Rows where `account = graveyard` are out. An account counts only from its first date in the file (D/E/F, B, C and GEN
   start later in PRE). `active` = `trades > 0`; in ARENA this equals `sig_submitted > 0` on every testing row, so T1's
   "submitted, not filled" class is empty and must print 0. Setup side = the last `long`/`short` token in the id; if none, the only side in
   its trades + signals over all dates; if both sides, "both"; if neither, "unknown". Day-gated setups stay in and count as silent.
2. **Buckets, by exact reason.** The file's bucket is used except: reason `daily loss limit` (6 rows in `other`) is an ACCOUNT halt, so
   PLACEMENT-FIXABLE. The rest of `other` (missed, price below minimum, price already through stop/target, position mismatch),
   `rejected`, `passed`, `quote` and `max_positions_setup` are NOT FIXABLE. Live ARENA fixable buckets are therefore only `lot_cap`, `opposite_side`
   and halts; `already_in_symbol`, `twin`, `slots`, `buying_power`, `shock` have 0 rows (print that). With 3 lots per symbol and same-setup
   re-entry on, a lot_cap row can be caused by the setup's OWN lots; that cannot happen in a silent seat-session, but in blocked
   shares (T3) call it fixable only if another setup held >= 1 of the lots (rebuild from trades.csv entry/exit times).
3. **Units.** Row counts are never the headline. A *signal unit* = unique account x setup x symbol x side x date; it is "submitted" if any of its
   rows was submitted, else "fixable-blocked" if any row is fixable, else "not-fixable". Placement-fixable blocked share = fixable-blocked
   units / all units. Waterfall precedence for a silent seat-session: no signal; else any fixable row; else not-fixable only.
4. **T1 ceiling has two denominators; report both.** (a) as written, share of silent seat-sessions; (b) those same seat-sessions / active seat-sessions
   (the unit of the +5% bar). Compute on ARENA and on HOLD. Account placement is closed if ANY of the four numbers is
   below 5%. Halts are listed apart (a halt is a loss event of the whole account, not a symbol conflict): show the ceiling with and without them.
   It is an upper bound: a freed signal still faces spread, cost, quote and size checks, and a new seat can create new blocks.
5. **HOLD is not pristine.** accel_1222 already used 12-14..12-21 (day-rate and family studies); only 12-22 is new. Call HOLD "time-ordered,
   partly seen" in every table, show 12-22 alone as a line, and claim no "untouched holdout". Late starts (first signals 10:03 on 12-03, 09:54 on
   12-17, 09:53 on 12-18) hit all accounts; keep those sessions, always compare within date.
6. **Confidence interval.** Resample whole sessions (all accounts of a date together), 10,000 draws, seed 1223, percentile 95% CI of the paired difference
   summed over the window. With 7 clusters this is too narrow, so also show the 7 daily differences and leave-one-session-out;
   a PASS also needs the sign to hold in every leave-one-out. For family or account contrasts also resample setups
   (seats of one setup are not independent) and use the WIDER interval.
7. **T2 definitions.** Family = `family_of`, with GEN split into window x side (window token between dashes: OPEN, AM, LAM, MID, LUNCH, PM, LATE; none = "NA").
   30 of 51 arena families hold a single setup, so the leave-account-out expectation is: same family x side in other accounts if
   >= 10 seat-sessions, else same side pooled over all other accounts; report the share of seats on each fallback. Permutation unit =
   setup (its whole ARENA record moves with it), shuffled within side, seat counts per account kept; statistic = seat-weighted SD of account residuals.
   (b) Movers = setups seated in >= 2 testing accounts on different dates, >= 5 seat-sessions each side of the move; drop dates when a setup sat in two
   testing accounts (73 PRE setup-dates). Moves were made BECAUSE of low activity (spotlight, trims), so regression to the mean is expected:
   descriptive only, never evidence for PASS. (c) Shares = drop-one loss of R2 from a linear model on setup + date + account dummies (not sequential).
8. **T3 simulator (one).** Units re-seated: setups seated in both ARENA-A and HOLD; the 31 setups new in HOLD (114 of 1,253 HOLD seat-sessions) stay in
   their actual account in every seating. Each setup keeps its actual HOLD dates and its actual ARENA-A end account gives the seat counts. Conflict
   weight of a pair on ARENA-A = symbol-dates where both signalled (submitted or fixable) on opposite sides x 1 + same side x 1/3; minimise the
   within-account sum by pairwise swaps (seed 1223). A parent and its -WB/-FD copy never share an account unless they already do. The 200
   random seatings obey the same rules. Replay HOLD submitted + fixable rows in `ts` order with 3 lots per symbol and no opposite sides; submitted lots use their real
   exit_time, freed lots the setup's ARENA-A median hold (else its family's), flat by 15:55; a row is halt-blocked if its new account was
   halted (first halt row that date) at `ts`. A silent seat-session with n freed signals counts as 1-(1-p)^n active, p = ARENA-A pooled
   submitted / (submitted + spread + cost_filter + liquidity_cap + passed + quote + rejected). **Effect = simulated new minus SIMULATED actual**, never
   minus the real count. If simulated actual misses the real HOLD active count by > 2%, T3 is void (FAIL). PASS also needs to beat the 95th
   percentile of the random seatings. Crowding slope: within-setup only (setup and date effects); else label it "between accounts, confounded".
9. **T4 bar and choice rules.** Same family split as 7. PRE->ARENA is descriptive (rule change 12-02). "Best 3 families" = highest ARENA-A rate among
   families with >= 10 seat-sessions in ARENA-A AND >= 3 setups (one setup's rate is not a family rate); no R is looked at. The +5% is measured on the
   whole book: (40 added seats x (HOLD rate of the 3 families - HOLD rate of the current mix)) / all HOLD testing active seat-sessions
   per session. Crowding cannot be observed for seats that never existed, so a mix lever can reach at most PROMISING unless the T3 replay shows the blocked-share condition
   holds with those seats added. Every such figure is labelled PROJECTION. Reps gate = 15 active days AND 30 trades; show both parts, and say new
   members may not match incumbents' rate. "Seat order" in the T4 title has no test here: report it as not tested.
10. **T5 definitions.** Window ARENA, testing accounts, family split as 7. Pair correlation = Pearson of the two setups' daily mean R on common active
    days, pairs with >= 5 common days; report pair counts, medians and day-demeaned values. Family rho = mean within-family pair r, floored at 0; design effect = 1 + (m - 1) x rho,
    m = mean active setups of that family per session; families with < 3 usable pairs use the pooled within-family rho and are flagged. Duplicate = a trade
    whose symbol + side was entered by a DIFFERENT testing setup (any account) 0-10 minutes EARLIER that date; the first entry is not a duplicate (same-second ties:
    first by setup id). Correlation and overlap only: no average R is used to rank or pick.
