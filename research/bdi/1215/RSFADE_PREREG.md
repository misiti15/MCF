# RSFADE-1215 — pre-registration (BDI 2026-12-15, written before any two-year read)

Educational only — not financial advice.

**Source (CAPTURE, tonight's Move Hunt).** 12-15: SPY gapped +0.53% but was −0.28% from its open at 09:50 and slid to
−1.07% by 11:00. Energy was the strongest sector at 09:50 (XLE +1.31% from open); refiners PBF / DINO / PSX / VLO / MPC
were +2.4..+3.7% from their opens at 09:55 and each fell 1.0–1.3 ATR by ~11:24 (5 of the top-12 short moves). The arena
caught 3 of them by accident (GEN-261205-19, Testing A, +1.88R) — no setup targets the shape.

**Mechanism.** When a stock is strongly UP from its open while the index is already DOWN from its open, its strength is
borrowed (a sector pop, an early rotation in), not broad demand. Once the stock stops making new highs, the early buyers
are the marginal sellers and the falling index (index / ETF arbitrage, de-risking) pulls it back toward the tape.
Supporting prior result: RSHOD-1211 (the opposite bet — long a new high of day on a weak tape, LUNCH) lost −0.152R,
day t −5.26 on the same harness: relative strength on a weak tape did not persist. **Falsified if** these shorts do not
beat costs, or do no better than random same-minute shorts (excess ≤ 0).

**Differs from parked / failed tests (cited, not re-tested):** RSHOD-1211 (long side, lunch, new-HOD trigger);
GUFAIL-1214 (gap-up sessions, shorts of names already BELOW their open; +0.008R, day t −3.05); SECDIR-K6 / SECPERSIST /
SECGAP (sector direction persistence, failed 11-30 / 12-01 / 12-10); bdi-rdt-r16-rel-strength (RS / RW persistence,
parked). None shorts a stock's own strength against a falling tape after it stalls.

**Guardrails checked (CLAUDE.md rule 26 / STOP2):** not a day-type switch, gate or cap on a live setup; not a GEN /
CWT variant; not a sizing / exit tune. A new stand-alone short, ETB names only (C3-MECH).

## Rule (one config; frozen)
- Engine: 2-year screen (Setup Generator panel, `mcf.research.generator.data.load`; 5-min lab frames, production + TOD
  costs, live earnings blackout removed). Locked block 2024-11..2025-02 never loaded (loader asserts it; re-asserted).
- Index state at the entry bar: `spy_fo` ≤ −0.30 (SPY at least 0.30% below its 09:30 open).
- Stock: adv20 ≥ $95M; not SPY / QQQ / IWM; easy to borrow (research/movehunt_1209/short-etb/etb_universe.csv `etb_ok`,
  not point-in-time — caveat kept); `fromOpen_atr` ≥ +0.60 (up at least 0.6 daily ATR from its open);
  `bars_since_hod` ≥ 3 (the high of day is at least 15 minutes old: stalled); `ret1` < 0 (the entry bar closed down).
- Window: bar close 10:00–11:30 ET; first qualifying bar per symbol-day; short, geometry `holdtr` (stop 1R, trail 1R
  behind once +1R, flat 15:55) — the panel's `r_short_holdtr`.

## Pass bar (fixed now; all must hold)
n ≥ 100 on ≥ 20 sessions; avg R > 0; day-clustered t ≥ 1.35 (BAR90, lineage N 1); TRAIN avg > 0 and VALID avg > 0;
excess vs random same-minute shorts > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0; best-day
share of positive R < 50%; positive months ≥ 54%.
Near-miss (→ arena suggestion only, FYI, never a gate): avg > 0, VALID > 0, excess > 0 in both, day t ≥ 1.0.
Also reported (descriptive): per-session list, session regime up / flat / down split, 10:00–10:45 vs 10:45–11:30 entries.

Configs counted: 1. Finalists 1. Lineage: new family. PASS → backlog `holdout_passed`-style finalist + owner DECISION
(testing-arena admission); otherwise backlog parked. No ledger entry, no live change.
