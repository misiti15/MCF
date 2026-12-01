# SECDIR-1130 pre-registration (BDI daily 2026-11-30, step 3: CAPTURE)

*Educational only — not financial advice. Written and committed before any SECDIR row is scored.*

**Idea.** MOVEHUNT_1127's frozen K6 09:50 ranker finds names about to move big (CHECK capture@20 13% vs base, 4.9x
lift @50) but not their side (continuation 49%). Its report named the next step: a direction study on the K6 list using
a sector / ETF lead. Today's Move Hunt supports it: 10 of the 25 short movers were health / biotech names (XBI −0.77%,
IBB −0.98% from the open at 10:00 while SPY −0.08%), and the long side had a cyber / software cluster (CIBR +3.2%, IGV
+1.8% at 13:20). Category: CAPTURE (sector moves), C3-MECH day-type / mechanism.

**Mechanism (falsifiable).** A big early mover in a sector that is itself leading / lagging the market at 09:50 is part of
a sector repricing; institutional flow keeps moving the sector's members the same way after 09:50. Falsified if K6
names traded WITH their sector's 09:50 lead do no better than the same names traded AGAINST it, or lose after costs.

**Rule (1 config; lineage MOVEHUNT_1127 14 + 1 = 15, bar t_required(15) = 2.33).**
- Data, list and trades exactly as research/movehunt_1127 (build.py unchanged; K6 = the FIT-fitted logit of score.py,
  top 20 per day by K6; eligibility as score.py; ETB-only shorts; locked block 2024-11-01..2025-02-28 never read).
- Sector map (point-in-time, monthly): from the build's daily closes, each stock's ETF among XLK XLF XLE XLI XLV XLY
  XLP XLU XLB XLRE XLC XBI KRE SMH IGV GDX whose daily residual return (ret − beta × SPY) best correlates with the
  stock's over the 60 sessions before the month; mapped if corr ≥ 0.30 (an ETF maps to itself).
- Sector lead L = ETF (P50 / open − 1) − SPY (P50 / open − 1), in % points, at the 09:49 bar close.
- Trade: K6 top-20 names with a mapped ETF present that day and |L| ≥ 0.30. Side = sign(L). If side = the name's own
  09:50 direction D → the S1 continuation trade; if side = −D → the S2 fade trade (both as built: entry the 09:50 open,
  S1 stop = 20-min extreme ∓ 1c, S2 stop = extreme ± 0.10 ATR, exit stop or the 15:55 close). Shorts ETB only.
- Costs: LIVE-L (primshorts_1126 cells_live, as score.py), LR8 reported.
- Control (falsification): ANTI = the same symbol-days traded against the sector (the other of S1 / S2).

**Pass (all, LIVE-L):** CHECK avg R > 0 with day-t ≥ 2.33; T2 avg R > 0 with day-t ≥ 1.5; CHECK avg R without its best
day > 0, best-day share < 50%; SECDIR − ANTI ≥ +0.05R per trade on CHECK with paired day-t ≥ 2.0. Reported, not gates:
FIT, long / short split, S1-vs-S2 split, per-ETF, LR8.
