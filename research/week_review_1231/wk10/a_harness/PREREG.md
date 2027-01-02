Educational only — not financial advice.

# WK-10 A — 09:35–09:45 decision-frame harness: pre-registration
Written 2027-01-02 ~07:10 ET, before any catalogue, state or outcome below was built or scored. Queue item
`mech-0935-harness` (owner C3-MECH yes 2026-11-18). Research only: no config, setup, exit, generator, ledger or
assignments change. Entries stay ≥ 09:50 (PROT-05 and the 09:50 direction anchor are untouched): every outcome here is
measured FROM the 09:50 price; the 09:35–09:45 frame only supplies information.

## Prior work, cited and not repeated
- opendrive_1127 (research/opendrive_1127/REPORT.md): ENTRIES at 09:35/09:40/09:45 — 0 of 24 configs pass; costs eat
  the better price. Not re-tested: no early entry here.
- PK-B `bdi-tod-open-0935-simple` (backlog, parked, 30 configs, all negative after costs; best −0.015R, t −0.5): cited as
  a neighbour only. No new config of it is run (the owner's PK-B answer does not exist yet).
- movehunt_1127 / movehunt_1209 / KNOWLEDGE.md §4: WHO moves is forecastable at 09:50 (K6 lift 4–5×), WHICH WAY is
  ~1.2 : 1; entry triggers add nothing over a random bar in the same names. So a directional state must beat a
  same-minute control in its OWN direction; the opposite-direction hit rate is reported next to it.
- greenweek_0102/gapup (2-year catalogue from 09:50, 5-min frames; day type worth ≤ 0.08R) and /anatomy: reused for
  the catalogue definition and the universe; no gap-up-day setup is built here.
- REVIEW 12-31: Live catalogue 62.9% of moves decided before 09:50, capture 3.8% vs 9.7% later; "how much is left at
  the 09:50 price has never been measured" — that is number 1 below.

## Data
2-year history bars: the 1-minute RTH cache (`data/cache_hist/1Min`, 1,226 names, 2024-09-16..2026-12-03) joined to
the 2-year lab frames' 09:50 row (research/history2y: `atr_d`, `adv20`, `r_/win_{long,short}_t1s1`). Locked block
2024-11-01..2025-02-28 never read (pyarrow timestamp filter + assert on the minute bars; `lib.months()` for frames).
Sessions: 2024-10 and 2025-03..2026-12-03. Universe per day: adv20 ≥ $95M, 09:50 price ≥ $5, atr_d > 0, ≥ 15 of the 20
bars 09:30–09:49 present, the greenweek gapup EXCL list of index / leveraged / inverse / vol ETPs removed.
Prices: P45 = close of the 09:44 bar, P50 = close of the 09:49 bar, open = open of the 09:30 bar. ATR = frames `atr_d`.

## Catalogue (mirrors research/bdi/moves/moves.py on the 2-year bars)
Decision points = every 5-minute bar close 09:35..15:00. Move = decision close → max high (long) / min low (short) of
the 1-minute bars in the next 90 minutes, capped at 15:55, in ATR. Best decision point per symbol-side; top 25 long +
top 25 short per session. "Decided before 09:50" = best decision point at 09:35, 09:40 or 09:45.

## Number 1 — what is left at 09:50 (bar part 1)
For each pre-09:50 catalogue move: residual = (best price in the move's direction from the 09:50 bar to the end of the
move's own window (decision + 90 min) − P50) × side / ATR. **Bar 1: ≥ 40% of pre-09:50 moves have residual ≥ 0.5 ATR.**
Reported beside it (not scored): the residual with the window re-started at 09:50 (09:50 → 11:20) and to 15:55; the
median residual; the share of the catalogue decided before 09:50; R of a 09:50 entry in the move's direction (lab t1s1
label of the 09:50 frame row, production + time-of-day costs = the LR8 research cost formula via
`mcf.research.gates.prod_r`; source label "E2 2-year screen"), against the same-minute control = every universe name
of that session that is in neither top-25 list, same side, same 09:50 row. The catalogue is picked in hindsight, so
its R is a ceiling, not a setup.

## Number 2 — the 09:45 state (bar part 2): exactly 3 state definitions, side-symmetric, fixed now
All inputs are bars closed by 09:44 and prior days. Each state carries a direction D (+1 long / −1 short).
- **S1 DRIVE-HOLD (continuation):** |P45 − open| ≥ 0.5 ATR; P45 in the outer quarter of the 09:30–09:44 range on the
  drive side; volume 09:30–09:44 ≥ 2 × the median of the same window over the prior 20 sessions. D = sign(P45 − open).
- **S2 GAP-HOLD (continuation of the gap):** |open − prior close| ≥ 0.5 ATR; P45 beyond the open in the gap's
  direction; P45 on the gap side of the session VWAP (09:30–09:44). D = sign of the gap.
- **S3 FAILED-PUSH (reversal; the owner's "dip in the first 20 minutes, then a turn"):** within 09:30–09:39 the name
  traded ≥ 0.4 ATR away from the open on one side; by 09:44 it closed back through the open by ≥ 0.1 ATR on the other
  side. D = the side it is now on (against the first push).
No thresholds are tuned after this file. A name in two states is counted in each.
Hit = the 1-minute high (D = +1) / low (D = −1) reaches P50 + D × 0.5 ATR between the 09:50 bar and 11:19 (90 min).
Control (same minute) = every universe name of the session NOT in that state, both directions D = ±1 averaged (a
name's control hit rate = mean of its long and short hits), same window.
**Bar 2 (per state, both sides pooled): mean over sessions of the state hit rate ÷ mean over sessions of the control
hit rate ≥ 1.5, AND day-clustered t ≥ 2 of the per-session (state rate − control rate)** (sessions with ≥ 1 state name).
Reported beside it, not scored: the stricter t of (state − 1.5 × control); the opposite-direction hit rate (reach
P50 − D × 0.5 ATR) — if it is as high as the right-way rate the state found "who moves", not "which way"; R of a 09:50
entry in direction D (E2 2-year screen, t1s1, production + TOD costs) with day t, avg R w/o best day, best-day share,
and the same-minute control R; long and short separately; by half (≤ 2025-12-31 / 2026); names per session.

## Verdict
**GO only if bar 1 holds AND at least one state meets bar 2. Anything else is NO-GO.** With 3 states at t ≥ 2 the
chance of one false pass is ~7% — stated, not corrected (the bar is the task's). A GO ships a backlog PROPOSAL only
(2–3 "state at 09:45" primitives with the mechanism); nothing is exposed to the generator (rule 26). A NO-GO closes
`mech-0935-harness` as answered.

## Count
Configurations: 3 (S1, S2, S3). Bar 1 is one descriptive number. No engine is written: the R numbers are the existing
lab labels (ENG1-A); hits and residuals are bar arithmetic.
