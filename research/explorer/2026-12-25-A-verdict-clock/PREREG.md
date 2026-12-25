Educational only — not financial advice

# A8 pre-registration: verdict-clock forecast (Explorer-A, 2026-12-25)

**Question.** At its own pace, when does each seated testing setup reach the arena verdict minimum (>= 15 active days AND
>= 30 live trades, rule 24)? Can that date be forecast reliably, who is too slow, and why?

**Known before writing (not blind).** On 12-24, 182 setups were seated outside the Graveyard; 132 had >= 15 seated days, 80 had
>= 30 trades, 66 had both. Eligible counts at the cut-offs below: 79 / 80 / 96. No forecast, error or date has been computed.
Prior work: accel_1222/activerate (predicts pace BEFORE a seat, from the screen), A1 (moving accounts adds <= 1.5% active
days), outsider_1120/qa.json (reaching the minimum is not statistical proof). New here: a per-setup date from the setup's own
record, scored out of time.

## Data (Live only, LR8 costs in)
`../2026-12-24-A-seat-use/data/` setup_sessions.csv.gz, trades.csv.gz, signals_arena.csv.gz: 57 sessions 2026-10-06..12-24.
No market data, no Alpaca calls, no locked block. 12-24 was a half day: every headline also without it.

## Definitions
- **Seated day** (= rule 24 "active day"): a date the setup was enabled and not benched in any account. **Traded day**: >= 1 trade.
  Never mix the two words. The Graveyard counts in a setup's past record (as in arena_reps.py) but not as "seated now".
- **Clock**: 15 seated days AND 30 trades. READY = both met.
- **Sessions to go** assume the setup stays seated every session. NYSE closed 12-25, 01-01, 01-18, 02-15, 04-02 (2027).
- **Rare**: < 0.5 signals per seated day (footrace.py), which exempts a setup from FOOTRACE-EXIT.

## T2 forecast methods (fixed)
Forecast the trades in the next h sessions the setup is actually seated for, h known (staying seated is NOT forecast).
- F0: arena-wide mean trades per seated day at the cut-off. F1: own lifetime mean. F2: own last-10-seated-days mean.
  F0-F2 give P(cross) through a Poisson count. 
- **F3 PRIMARY**: Dirichlet-process predictive. A future day is drawn from the setup's own past days (weight 1 each) plus a prior
  pool of weight k: the past seated days of its family (GEN split by side; families with < 100 pool days use all setups). Draw one
  weight vector per simulation, 4,000 simulations. k in {5, 10, 20}: chosen on DEV by mean pinball loss at 10/50/90%, then frozen.
- DEV cut-offs: 11-13 (next 9 sessions) and 12-01 (next 8). **HOLD-OUT: cut-off 12-11, next 9 sessions (12-14..12-24), scored once.**
- Eligible: not Graveyard-only, >= 5 seated days before, >= 5 seated days after, < 30 trades at the cut-off.
- 6 configurations (F0, F1, F2, F3 x 3).

## Bars for the hold-out (F3 with the frozen k)
1. 80% interval for trades covers 70% to 90% of setups. 2. Total forecast trades (median and mean both shown; the mean is judged)
within +/-20% of actual. 3. Brier score for "reaches 30 trades" beats BOTH F0 and F1, with the 95% setup-bootstrap upper limit of
the difference below 0 against at least one of them.
- PASS = all three, also without 12-24. PROMISING = 1 and 2 hold and the Brier point estimate beats both. Otherwise FAIL.
- The verdict of the study is T2's. If fewer than 5 setups cross in the hold-out, bar 3 is "cannot be judged" and PASS is impossible.

## Other tracks (description, no pass mark)
- **T1 status**: every seated setup on 12-24: seated days, trades, which leg is missing, F3 dates (P50, P80) and class:
  READY; SOON (P50 by 01-08); ON THE WAY (P50 by 01-29); SLOW (P50 by 03-31); STUCK (P50 later than 03-31). Uses the k from T2;
  whatever T2's verdict is, its label travels with the list.
- **T3 why slow**: for SLOW + STUCK setups, split days since 12-02 into no signal / signals all blocked / traded. Then an upper
  bound: if every blocked signal had traded, how many would leave SLOW + STUCK? Split blocks into those that follow the setup (spread,
  cost, borrow) and those the account controls (lots, slots, halts, own daily stop). Counts only, never what-if R.
- **T4 does the clock lead anywhere**: of the seated setups, how many can never be touched by FOOTRACE-EXIT however long they wait
  (rare, listed exemptions), and when could RETIRE-R3 (20 traded sessions AND 150 trades) first apply? Of the setups that
  crossed the clock since 12-02, what was their record (avg R, w/o best day, best-day share, day t) and what happened next?

## Not allowed (rule 26)
No early verdict, no lower minimum, no filter, no cap, no ranking of setups by pace as if pace were quality. A STUCK flag is a
statement about time only. Low-activity setups stay in testing (owner 2026-11-03). Rule changes in the window must be shown:
ARENA 12-02, 25-seat cap 12-07, ROT-B5 12-09, GEN-BATCH-10 / ROT-B6 12-15, FRIDAY-1218 / ROT-B7 12-21.

## Honesty
A critic may tighten definitions in AMENDMENTS.md before scoring, never loosen them. Every further configuration is counted.
