# IBX-1221 — narrow initial balance → range extension (pre-registration, BDI 2026-12-21, written before any two-year read)

Educational only — not financial advice.

**Source (COVERAGE + CAPTURE; backlog).** research/backlog.jsonl `wi-ib-narrow-extension` (status idea, configs 0, added
10-07 from the web-ideas sweep: "At 10:30-12:00, when day range so far < x ATR and price breaks the high/low, follow the
break"). Why tonight: 12-21 was a low-range holiday lull (SPY range 0.70% vs 1.5–1.9% usual, volume 0.73×). The
short-heavy Primary-candidates book lost on it (−4.85R, 4th red day; GEN-261029-06's 12 LATE shorts in 26 min gave back on
a tape that never left its band), and the Move Hunt caught 1 of 50 moves (2%): the day's moves were small (median
0.95 ATR) and 37 of 50 were decided before 09:50. A setup that waits for a quiet first hour and then follows the first
real break is aimed at exactly these quiet sessions (COVERAGE) and at the late-morning moves that start from a balance
(CAPTURE). The queue's first concrete rows are done or infrastructure / owner items (LEASH-SHADOW nightly; RISK1 = sizing
tilt, guarded; COMPASS-* / ROTA1 owner; mech-* harness / universe / lane / tag = infrastructure; mech-gapup-movehunt was
run as GUD1 / GUFAIL-1214).

**Mechanism (Market Profile "initial balance").** A narrow first hour (09:30–10:30) means the day's early traders found
balance and the larger, slower participants have not yet acted. When price then leaves that balance, it is usually
because one of them has started to work an order, and the range extends in that direction for the rest of the morning.
Stock-specific (each stock's own first-hour range), not an index bet. **Falsified if** the first break of a narrow
first-hour range does not beat costs, or does no better than random same-minute trades on the same side
(excess ≤ 0 in TRAIN or VALID).

**Priors AGAINST (cited, not re-tested):** the opening-range-breakout lineage has failed here many times —
t2-orb15 (243 configs, valid −0.05 to −0.27R, = random), orb5 (−0.33R), t1-orb-exits (489, none), bdi-tg-orb20-a (463,
best t 0.88), bdi-rdt-r01-orb30 (128; short base −0.081R t −5.29), r18 / r19 (128 each), cwt-a-a4 narrow-rvol (32),
mh-1209-od-b opening drive held into 09:50 (24 + swarm 314; REALLY BAD long). What is new here: a 60-minute balance, a
NARROWNESS condition (compression before the break), and the break taken only after 10:30. Lineage counted as the ORB
family, N ≈ 1,950 configs → BAR90 day-t bar 0.9 × sqrt(2 ln 1950) = **3.50**.

**Guardrails checked (rule 26 / STOP2):** a new stand-alone setup with its own stock-level trigger; not a day-type
on/off switch, gate, cap or filter on a live setup; not GEN / CWT12 / CWT14; no Workbench tune, sizing, exit or
execution change; shorts only in easy-to-borrow names (C3-MECH). No latency / limit-entry work.

## Rule (one config; frozen)
- Engine: 2-year screen (Setup Generator panel builder `mcf.research.generator.data.build_month`, one month at a time —
  same rows, costs and outcomes as `load`; 5-min lab frames, production + TOD costs, live earnings blackout removed).
  Locked block 2024-11..2025-02 never loaded (the builder refuses it; re-asserted in the script).
- Per stock-day, at the 10:30 bar (tod 1030): A = `fromOpen_atr` (close − 09:30 open, daily ATRs), dh = `dist_hod_atr`,
  dl = `dist_lod_atr`. First-hour range W = dh + dl; IB high = A + dh; IB low = A − dl (open-relative ATR units).
- **Narrow:** W ≤ 0.40 daily ATR.
- **Break:** the FIRST bar with tod 10:35..13:00 whose close is beyond the first-hour range by ≥ 0.05 ATR on either side
  (A ≥ IB high + 0.05 → long; A ≤ IB low − 0.05 → short), on the VWAP side of the break (`vwap_atr` > 0 for a long,
  < 0 for a short). Only the first break of a stock-day counts; a short break in a name that is not easy to borrow
  (research/movehunt_1209/short-etb/etb_universe.csv `etb_ok`, not point-in-time — caveat kept) is skipped, not replaced.
- adv20 ≥ $95M; not SPY / QQQ / IWM. At most 10 entries per session (time order, ties by smaller W).
- Geometry `t1s1` (stop 1R = 0.25 daily ATR, target +1R, flat at the 15:55 bar) — the panel's `r_<side>_t1s1`.
- Random control: same-date same-minute mean `r_<side>_t1s1` over the month's universe rows (same side).

## Pass bar (fixed now; all must hold — same bar as RS950-1218 / WMTU-1217, day t set by the ORB lineage)
Pooled (long + short): n ≥ 100 on ≥ 20 sessions; avg R > 0; day-clustered t ≥ 3.50; TRAIN avg > 0 and VALID avg > 0;
excess vs random same-minute same-side trades > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0;
best-day share of positive R < 50%; positive months ≥ 54%.
Near-miss (→ arena suggestion only, FYI): avg > 0, VALID > 0, excess > 0 in both, day t ≥ 1.35.
Descriptive only (not part of the pass): long / short split; the session's whole-day regime (hindsight label); quiet
sessions (SPY's own first-hour range ≤ 0.40 ATR); the same entries with `holdtr` (hold, 1R trail once +1R).

Configs counted: 1. Finalists 1. PASS → backlog finalist + owner DECISION (testing-arena admission); otherwise backlog
`wi-ib-narrow-extension` → parked (configs +1). No ledger entry, no live change.
