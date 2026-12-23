# PMDRIFT-1223 — afternoon drift continuation of the day's strong names, long (BDI 2026-12-23, steps 2–4, CAPTURE / COVERAGE) — PRE-REGISTRATION

Educational only — not financial advice. Research only: no config, setup, exit, seat, ledger or account change.
Written and pushed BEFORE any trade of this rule is scored.

## Why tonight
- Move Hunt 12-23 (research/bdi/1223/mh_out.txt): the day's two largest short moves were LATE collapses of the day's
  biggest intraday gainers (MP +5.5% from open → short 14:35, 2.24 ATR; USAR +16.3% → short 14:40, 1.80 ATR), while the
  day's best setups were afternoon LONGS on strong names (Testing B GEN-261029-01-…-LAM-QQQgt0p3-hold-long-WB1 +30.18R,
  Testing G GEN-261220-03-…-PM-QQQgt0p6-t1s05-long +20.47R). The move library shows "pop then reverse" in 73 of 700
  top moves (10%) on 13 of 14 days (12-04..12-23). So the open question is the base rate: after 14:30, does a stock that
  is already far up on the day and above VWAP keep drifting up (continuation) or give it back (fade)?
- Backlog `sat1024-pm-drift-continuation` (idea since 10-24, 0 configs): "at 14:30-15:00 enter in the direction of a
  stock's day move when it is >= +X ATR from the open and on the right side of VWAP, hold to 15:55". First test of it.
- COVERAGE: a long that should work on up and quiet afternoons — the days the short-tilted books lose. Not a short of
  strength on up days (Explorer-B B1 / upshort_1222 r1–r3 / NNGF-1222: 0 viable); not a day-gated long (B2): the rule
  never reads SPY's direction. Not a guarded area (rule 26): a NEW setup's entry rule, no gate / cap / filter on a live
  setup, no day-type switch, no exit change on a live setup.

## Mechanism (named before the test; ~ C3-MECH)
Late-day continuation of the day's strong names: (1) institutional orders worked through the day (VWAP / MOC
algorithms) keep buying what is already being bought into the close; (2) dealers short gamma in names with big
single-stock moves hedge in the direction of the move (Baltussen, Da, Lammers & Martens 2021, "Hedging demand and
market intraday momentum", JFE — market level); (3) shorts in the day's runners cover before the close. Falsifiable
prediction: the rule beats the same-minute random long in the same universe (excess > 0), and does so on up AND quiet
days. Counter-evidence named now: EODREV1 (backlog `wi-eod-reversal`, 1 config, 11-18): intraday LOSERS at 15:30 revert
slightly (+0.031R vs baseline) — the mirror of this rule's short leg; the exhaustion-short family (RW2, exhaustion_short)
and today's MP / USAR fades.

## Data and engine (label: 2-year screen, open lab frames)
- research/history2y/data/frames, 5-min decision bars, months 2024-10 and 2025-03 .. 2026-12 (frames end 2026-12-03).
  The locked block 2024-11-01..2025-02-28 is never read (`lib.load_month` on non-locked months only, asserted).
- Costs: `mcf.research.gates.prod_r` (production 1c + 1 bp per side, +2c on stops, time-of-day entry multiplier) on the
  lab t1s1 outcome (stop 1R = 0.25 × daily ATR, target 1R, else exit by 15:55). Shorts (descriptive mirrors only) pay
  + 1.2 bp borrow.
- Universe: adv20 >= $95M, close >= $5, atr_d > 0, common stocks (data/universe.csv; ETF / trust / fund names out,
  the upshort_1222 name filter), not SPY / QQQ / IWM. Short mirrors: easy-to-borrow only.

## Rule (ONE config: PMDRIFT-L)
Decision bars tod 1430 .. 1500 (5-min closes 14:30 .. 15:00). Long at the FIRST bar per symbol-day where:
1. day move from the open >= +1.0 × daily ATR: (close − open) / atr_d >= 1.0, with open = close / (1 + fromOpen/100);
2. vwapDistPct > 0 (above VWAP).
Exit: lab t1s1, costs as above. No per-day cap.

## Reported (pass items in bold)
n, sessions, **avg R**, win %, **day-clustered t**, **w/o best day**, **w/o top-2 days**, **best-day share**, **excess
vs the same-minute random long** (same universe, same tod, same costs) with its day-clustered t; periods P1 = 2024-10 +
2025-03..2025-10, P2 = 2025-11..2026-05, P3 = 2026-06..2026-12-03; day types by SPY 09:50 → close (up > +0.3%,
down < −0.3%, else flat; the upshort_1222 method; hindsight label, descriptive) and by SPY 09:50 → decision bar
(known at entry). Descriptive only (not part of the pass, but COUNTED as configs): M1 = the short mirror of the card
(day move <= −1.0 ATR and below VWAP, short, ETB), M2 = the fade of the same PMDRIFT-L entries (short the same rows,
ETB only) — the "late pop fade" of the Move Hunt.

## Configs counted
3 (PMDRIFT-L + M1 + M2). Lineage = late-day / afternoon family: EODREV1 (1) + beginner_1120 batch (69, incl. BEG-05
market intraday momentum and the EOD reversal) + these 3 = 73 → day-t bar `t_required(73)` = 2.93.

## Pass bar (fixed now)
PASS needs ALL: n >= 100 on >= 30 sessions; avg R > 0 overall AND in each of P1 / P2 / P3; day t >= 2.93; excess vs
random > 0 with t >= 2.0; w/o best day > 0 AND w/o top-2 days > 0; best-day share < 50%; SPY-up days (09:50 → close)
n >= 30 with avg > 0 AND w/o best up day > 0; SPY-flat days avg > 0.
NEAR-MISS (arena suggestion only): not PASS, avg > 0, all three periods > 0, up-day avg > 0, day t >= 1.5.
REALLY BAD (testing-admission rule, owner 11-19): avg <= −0.05 with t <= −2, or < −0.03 in every period.
Holdout: none is opened — this is a 2-year screen on the open frames; a PASS goes to the owner as an arena candidate
only (rule: ledger after the owner's yes), and the locked block stays untouched.
