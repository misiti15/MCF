Educational only — not financial advice.

# BD&I Saturday 2026-12-19 — rule-18 rework round: GUFAIL2 (pre-registration, written before any rework score)

## Which failed idea, and why this one
Candidates = failed / parked backlog ideas from the last two weeks with a mechanism (C3-MECH) and a measurable lead:
- **GUFAIL (bdi-1214-gufail-gapup-fail-short) — chosen.** Single config failed (n 4,815 / 56 gap-up sessions, avg
  +0.008R, day t −3.05, TRAIN +0.113 / VALID −0.121, w/o best day −0.099), BUT it is the only recent failure with a
  **relative edge in both halves**: excess vs random same-minute shorts +0.035 (TRAIN) / +0.078 (VALID). Its failure
  mode is named: the absolute R is a bet on the index continuing down (up-close −0.543 / down-close +0.176), carried by
  2025-04-08 and 2025-11-20. Rule 18 says rework before dropping; it has had no rework.
- Not chosen: OD-D earnings gap-down short (needs SSR-aware fills + point-in-time borrow + the earnings blackout lifted;
  the 1-minute bench engine with SSR fills is not on this machine); SX4 (lead chosen after VALIDATE was seen, track
  forward only); RSFADE / RSHOD / GDGU / WMTU / SECGAP / PMTURN / IDXLOW (no relative edge or "really bad");
  SHVOLI1 / ER (reworked 12-12 / 12-05).
- Guardrails (rule 26) checked: not a CWT12/14 variant, not an execution tune, not a gate on a proven setup, not a
  day-type switch (the SPY gap-up session condition and the point-in-time `spy_fo` entry condition are part of the
  original frozen rule, known before entry; no market on/off switch is added), not 3-5 changes stacked in one copy
  (each config differs from the frozen rule in at most 2 parameters, except the geometry axis).

## Engine and data (unchanged from GUFAIL-1214)
2-year screen (Setup Generator panel, `mcf.research.generator.data.load`, 5-min lab frames, production + TOD costs,
live earnings blackout removed); label **2-year screen (E2 panel)**. Locked block 2024-11..2025-02 never loaded (loader
+ assert). Same ETB list caveat (not point-in-time). Splits = the panel's TRAIN / VALID (`P.split`). Control = the
panel's random same-minute short with the same geometry (`P.control`).

## Rework grid (rule 18: neighbourhood, each condition removed in turn, tweaks in pairs) — 28 configs
Base = the frozen GUFAIL rule (D 0.30, F −0.5, window 10:30–14:00, geometry holdtr, all 4 stock/index conditions on).
- Neighbourhood x pairs (24): SPY drop below its 09:50 level D ∈ {0.20, 0.30, 0.50} × stock fromOpen_atr ≤ F ∈ {−0.5,
  −1.0} × entry window W ∈ {10:30–11:30, 10:30–14:00} × geometry G ∈ {holdtr, t1s1}. (Includes the base itself;
  it is re-scored, not counted as new evidence.)
- Each condition removed in turn, on the base (4): no `vwap_atr < 0`; no stock `gap >= 1.0`; no `fromOpen_atr` cap;
  no `spy_fo < 0`.

## Selection (search on TRAIN, choose on VALID; fixed now)
1. On TRAIN only, rank configs by **avg R without the top-2 TRAIN days** (chosen to resist the crash-day carry that
   sank the original). Keep configs with TRAIN n >= 100.
2. The TRAIN leader is the candidate. Plateau: of its grid neighbours (configs differing in exactly one of D / F / W),
   at least half must have TRAIN avg w/o top-2 > 0.
3. The candidate is then read on VALID once.

## Pass bar (fixed now; all must hold for the candidate)
Lineage N = 1 (GUFAIL-1214) + 28 = 29 -> day-clustered t bar = gates.t_required(29) = 2.595 on the full window.
n >= 100 on >= 20 sessions; avg R > 0; day t >= 2.595; TRAIN avg > 0 and VALID avg > 0; excess vs random same-minute
shorts > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0; best-day share of positive R < 50%;
positive months >= 54%; plateau holds.
**Near-miss** (-> "debatable" arena suggestion only under the 11-19 admission rule, never a gate, never live tonight):
avg > 0, VALID > 0 and VALID w/o top-2 > 0, excess > 0 in both halves, day t >= 1.0.
**Finalists reported:** every config with n >= 100, avg > 0, w/o best day > 0, best-day share < 50% (full window).
Every config's TRAIN and VALID numbers go to rework_out.txt / rework_configs.csv.

Configs counted: 28 (lineage N 29). A pass means "admission review next" (testing arena only, label "debatable /
derived" as applicable), never a live change from this run.
