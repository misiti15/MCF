Educational only — not financial advice

# GW2 / pmshorts — the afternoon short book as one bet: PRE-REGISTRATION

Written 2027-01-02 (UTC) BEFORE any remedy was scored. Known before writing (from research/week_review_1231/REVIEW.md
and the loader sanity check): A–H Live shorts entered >= 13:00 ET since ARENA = 1,770 lots / 20 sessions / −46.8R
after LR8 costs; daily totals (12-31 −118.5R on 206 lots; 12-14 +61.3R, 12-15 +63.3R). No feature values or
filtered totals were looked at.

## Affected set
Live, journal run 1, accounts Testing A–H (not Gen, not Graveyard), closed lots, side short, entry time >= 13:00 ET,
sessions 2026-12-02 .. 2026-12-31. R = `with_cost_r` (LR8). A remedy only ever removes NEW afternoon short entries;
everything else is untouched. Source label: **Live** (the rule is applied as a SIMULATED corrected removal of lots
— a removed lot's R is simply taken out; no knock-on slot / latch effects, which are small because slots don't bind,
REVIEW.md).

## Hypothesis
The afternoon short book loses when the tape turns up after a morning sell-off. Information known at the entry
minute (tape state, the name's own stretch, how crowded the short side already is) can pick out the lots that carry
that risk, so removing them shrinks red afternoons more than it trims green ones.

## Features (all computed from 1-min SIP bars up to and including the last COMPLETE minute before entry)
- SPY p0950 = close of the 09:49 bar; ATRs = SPY daily ATR14 ending the prior session.
- `spy_dd` = (p0950 − SPY low since 09:50) / ATRs ; `spy_rebound` = (SPY now − low since 09:50) / (p0950 − low), 0 if no decline.
- `spy_r30` = SPY return over the last 30 minutes (%).
- `sym_stretch` = (session VWAP − price now) / symbol daily ATR14 (prior session) — positive = below VWAP.
- `crowd_acct` = number of short lots entered in the SAME account with entry >= 13:00 in the 15 minutes before this lot.
- (descriptive only) `crowd_book` = same count across A–H.

## Candidate families and configurations (10 in total)
- (a) WASHED-OUT TAPE — skip a new pm short when spy_dd >= k AND spy_rebound >= f. k in {0.5, 0.75}, f in {0.25, 0.40} (4).
- (b) NAME ALREADY STRETCHED — skip when sym_stretch >= k. k in {0.5, 1.0} (2).
- (c) CROWDED SHORT SIDE — skip when crowd_acct >= n. n in {5, 10} (2). Cross-setup entry cap = STOP2(1) guardrail:
  analysis only whatever the result.
- (d) TAPE TURNING UP NOW — skip when spy_r30 >= x. x in {+0.10%, +0.20%} (2).

## Walk-forward
Train = sessions 12-02..12-15 (first 10 sessions), Test = 12-16..12-31 (10 sessions). In each family the config with
the largest train-half ΔR (R saved = −sum of removed lots' R) is chosen and scored ONCE on the test half. All 10
configs are also reported on all 20 sessions (descriptive, not a pass basis). Also reported: test half without 12-31.

## Pass bar (family winner, on the TEST half, Live)
1. ΔR > 0 and removed lots' avg R <= −0.10.
2. "Cost on good afternoons": the R removed on sessions where the unfiltered pm-short book was green is less than
   one third of the R saved on red sessions.
3. ΔR without the single best-saving session > 0.
4. More affected setups improve than worsen (setup counts with R change), reported with R.
5. Book-level: number of green days (A–H whole book per session) does not fall; avg R w/o best day of the pm-short
   book does not fall.
6. Out-of-sample sanity on a second source: for tape families (a) and (d), a **2-year SPY bar study** (2023-01-03 ..
   2024-10-31 and 2025-03-03 .. 2026-11-30; locked block never read): at each 13:00-14:55 minute where the state
   holds, SPY's return to the close must be higher than at minutes where it does not (difference > 0, day-clustered
   t >= 2). This is NOT a 2-year backtest of the setups (none is stored locally; disk 5 GB) and is labelled as such.
   For (b) and (c) no second source is run; prior results are cited (Explorer B16, B12, B61).
A family winner passing 1-5 and (where run) 6 = PROMISING (20 sessions; never PASS on 10 test sessions).
Passing 1-3 only = WEAK. Otherwise FAIL.

## Guardrails (declared now)
- (a) and (d) are market-state gates on one side of the book in one window = a partial day-type / side gate:
  PROT-28 ("No whole-side market-direction gate", change guard: per-setup and whole-book w/o best day improve over
  >= 20 sessions in Testing) and rule 26 "day-type on/off switches", "gates on proven setups". Any proposal =
  "GUARDRAIL — owner must ask"; forward shadow log only.
- (b) is a live condition filter from a short Live sample (STOP2(2), W4-NOFILTER: 0 of 31 passed). Analysis only.
- (c) is a cross-setup entry cap (STOP2(1), W7-NOCAP; PROT-23). Analysis only.
- No earlier exits are tested (STOP2(3); "close shorts at 15:00" ~ −156R, REVIEW.md).
