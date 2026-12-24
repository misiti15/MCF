# HALFHOLD-1224 — pre-registration (written 2026-12-24 after the close, BEFORE any scoring)

Educational only — not financial advice.

Backlog: `nightly-1127-halfday-hold-to-close` (idea since 11-27, configs 0). Charter bucket: CAPTURE (keep R the book
gives back on early-close sessions) / C3-MECH (calendar mechanism: a 13:00 close cuts 3 hours off every hold).
Not a rule-26 guarded category: not a market day-type switch (the trigger is the exchange calendar, known before the
open), not a daily trade cap, not an earlier exit on gap-down short fades, not a sizing tilt (arm B is descriptive only).

## Mechanism (named before the test)
Setups whose holds, stops and targets were set on a 6.5-hour session keep their clock windows on a 3.5-hour session.
A lot that normally needs > 2 hours to resolve is force-closed at 12:55 at a market exit, so it pays full costs and
keeps whatever noise it has. Counter-evidence named: 11-27's note that entries after 12:00 were fine (+3.5R); a
quiet half day may simply be a quiet day (the loss could be the day, not the clock).

## Data (Live only; no other source blended)
All 10 journals (data branches fetched 2026-12-24 after the close), run 1, identical signals once (strategy, symbol,
side, entry minute), R after costs on ONE LR8 basis (`mcf.costs.cost_r_lr8`). Early-close sessions in the record:
2026-11-27 and 2026-12-24 (flatten 12:55); every other session is a full day (flatten 15:55).
Rule changes inside the window (noted, not adjusted): ARENA 12-02, HALT-SCALE-1202 from 12-03, burst brake 11-20,
FRIDAY-1218 / ROT-B7 / ORIGVAR-1218 / GEN-WEEKLY-1220 / GEN-FILL-1221 from 12-21, SEAT-MIN 12-22.

## Classification (frozen)
Hold class per setup = median hold minutes (exit - entry) of its FULL-day lots dated before the half day in question,
setups with >= 10 such lots; LONG-HOLD = median > 120 min. Others / unclassified are never skipped.

## Configs (3; lineage = this test only, new family)
- A (primary): on early-close sessions skip every entry of a LONG-HOLD setup. Saved R = −(sum R of those lots).
- B (descriptive): half size for the same lots (= half of A's R; reported, not judged).
- T (mechanism check on full days): within LONG-HOLD setups (classified on all their full-day lots), lots entered with
  <= 175 min to the 15:55 flatten (the half-day's whole post-09:50 window) vs the same setup's lots with > 175 min left;
  excess = lot R − its setup's mean R on > 175-min lots; setups with >= 5 lots in each bucket; day-clustered t.

## Pass bar (all must hold; fixed now)
1. A: skipped lots n >= 60 over the 2 half days, avg R <= −0.10, negative on EACH half day separately.
2. A vs full days: the same setups' lots on full days (same classification) average at least 0.10R better than their
   half-day lots (lot-weighted) — the loss is the half day, not generally bad setups.
3. A breadth (Remedies rule): more setups improved (half-day sum R < 0) than worsened, and the result without the single
   largest-loss setup still has avg R <= −0.05.
4. T: excess <= −0.05R with day-clustered t <= −2.0 on >= 20 full sessions.
Near-miss = 1-3 hold and T has the right sign with t <= −1.0. Few sessions (2 half days): this can only become an
owner DECISION (calendar rule for the next early close, 2027-07-02 / 11-26 / 12-24), never a ledger entry without owner yes.
No 2-year backtest: the lab 5-min frames carry rows to 15:00 on early-close days (after-hours prints past 13:00), so a
lab replay of half days is not valid; this is stated as a limit, not worked around.
