# SECPERSIST-1201 pre-registration (BDI daily 2026-12-01, step 3: CAPTURE, rework of SECDIR-1130)

*Educational only — not financial advice. Written and pushed before any SECPERSIST row is scored.*

**Why.** Two sessions in a row the Move Hunt short list was one sector: 11-30 10 of 25 short movers were health /
biotech names; 12-01 13 of 25 were health-care / life-science names (Cardinal Health `CAH`, United Therapeutics `UTHR`,
IQVIA `IQV`, ICON `ICLR`, Medpace `MEDP`, Zimmer `ZBH`, Charles River `CRL`, Repligen `RGEN`, West Pharma `WST`, Thermo
Fisher `TMO`, Zoetis `ZTS`, McKesson `MCK`, Danaher `DHR`), 10 of them decided 09:35–09:45, while XLV finished −1.94
pts vs SPY at 15:00. SECDIR-1130 (sector lead at 09:50 as the side for the K6 big-mover list) carried real side
information (beat its anti-control by +0.07 / +0.10R per trade) but lost to costs. This rework asks whether a sector
move that is **already in its second day** carries enough follow-through to clear costs. Category: CAPTURE (sector
moves), C3-MECH (day-type condition known by 09:50: yesterday's sector move + today's 09:50 sector lead).

**Mechanism (falsifiable).** A sector repricing that institutions start on day 1 is worked over several sessions
(portfolio rebalancing, sector rotation flows), so on day 2 the sector's in-play members keep moving with the sector
after 09:50. Falsified if the same selection on **one-day** sector moves (no day-1 move, or day 1 the other way) does
as well, or if the trades lose after costs.

**Rule (1 config; lineage SECDIR-1130 15 + 1 = 16, bar t_required(16) = 2.35).** Engine: the 2-year lab frames
(E2 screen; `mcf.research.gates.lab_trades`, production costs with the time-of-day entry multiplier), research/history2y
lib.months() (locked block 2024-11-01..2025-02-28 never read; asserted), one trade per symbol-day.
- Sector ETFs: XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC XBI KRE SMH IGV GDX. Sector map (point-in-time, monthly):
  the ETF whose daily residual return (ret − beta × SPY ret) best correlates with the stock's over the 60 sessions
  before the month starts; mapped if corr ≥ 0.30 (as L20 / SECDIR); ETFs themselves are not traded.
- Day 1 lead L1 = ETF close-to-close return − SPY's on the prior session (pts; research/history2y daily.parquet).
  Day 2 lead L0 = ETF fromOpen − SPY fromOpen at the 09:50 bar close (lab frames).
- **Persistent sector:** L1 ≤ −0.75 and L0 ≤ −0.30 (laggard → short side) or L1 ≥ +0.75 and L0 ≥ +0.30 (leader →
  long side).
- Names: mapped to a persistent sector, adv20 ≥ $95M, close ≥ $5, own fromOpen at 09:50 on the sector's side (≤ 0 for
  a laggard, ≥ 0 for a leader); the **top 5 per sector-day by vol_exp** = atrPct / (atr_d / close × 100) (the Move Hunt
  in-play precursor; ties by volumeRatio).
- Trade: side = the sector's side; entry the 09:50 close; lab geometry **t1s1** (R = 0.25 × daily ATR, target +1R,
  stop −1R, else the 15:55 close); production costs incl. the 2.1× entry multiplier at 09:50.
- **Control (falsification), ONE-DAY:** the same selection and trade on sector-days with |L0| ≥ 0.30 whose day-1 lead
  is NOT on the same side by ≥ 0.75 (one-day sector moves).

**Splits.** TRAIN = 2024-10 + 2025-03..2025-12; **VALID** = 2026-01-01..2026-10-05; LATE = 2026-10-06..2026-11-04
(reported, not a gate).

**Pass (all):** VALID avg R > 0 with day-clustered t ≥ 2.35; TRAIN avg R > 0; VALID avg R without its best day > 0 and
best-day share < 50%; VALID SECPERSIST − ONE-DAY ≥ +0.05R per trade; ≥ 40 VALID sessions with a trade. Reported, not
gates: long / short split, per-ETF, gross R (no costs), LATE, ETB caveat (the lab has no borrow flag; live shorts are
ETB-gated, so a short pass would need the ETB universe re-check).

Configs tried tonight by BDI: L21 1 + SECPERSIST 1 = **2**.
