# STEADY_1201 ROUND 5 — meta-label gate on MCF's existing setups (2026-12-02)

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (5-minute SIP bars 2022-10..2024-09 for T2; five names 2025-03..07 for the parity
check). No secrets written. The locked block 2024-11-01..2025-02-28 was never requested or read (frames through
research/history2y/lib, which refuses it; T2 bars end 2024-09-14; asserted in every script).

- **Pre-registration:** `PREREG.md` + `PREREG.sha256` (PREREG, score, stats, model, features, bench, frozen models and
  thresholds), pushed as commit **30bc544e80** before any CHECK/T2 outcome was computed. `score.py` re-verified the
  hashes and scored once (`out/score_log.txt`, `out/results.json`, `out/tables.md`).
- **Configurations:** 8 registered (5 base + 3 add-on with MCF's own signals; owner direction relayed before the PREREG
  commit) + 8 FIT-only walk-forward diagnostic cells = 16. Cumulative ≈ 3,068,981 → **≈ 3,068,997**.
- **Verdict: strict 0 / 8, SOLID 0 / 8**, on active setups and on all setups incl. the Graveyard. Nothing here is a
  steady setup.

## Data basis: the bench simulator (not the journals)
- `bench.py` = the MCF 2-year lab bench (research/bdi/1104/bt_all.py logic): each setup's own `mask(frame)` on the
  setup_lab 5-minute frames + lab context, YAML window / min_adv / prefilter / refire chain, entry at the signal-bar
  close, 5-minute walk (stop first), flat 15:55; hold / holdtr added as in LabStrategy.
- Coverage: 136 of 166 active setups (assignments.json 2026-12-02; not covered: 10 structural-exit, 11 symbol
  allow-list, 9 classic); Graveyard 31 of 34.
- Splits: FIT 2024-10 + 2025-03..09 (170 sessions); CHECK 2025-10-01..**2026-11-04** (276 sessions; the 2-year frames
  end 11-04, so 11-05..11-27 are missing); T2 2023-01-03..2024-09-13 (427 sessions), rebuilt from 5-minute SIP bars
  with the same frame builder (parity vs the 2-year frames on 5 names: median relative difference < 1e-4,
  `out/parity.json`).
- Costs: LIVE-L (primshorts_1126 cells, round-4 `livel`) on every trade.

Raw signal pool (active setups, before any book rule):

| Split | trades | gross R | cost R | net R | setups net > 0 |
|---|---|---|---|---|---|
| FIT | 137,987 | +0.113 | 0.121 | −0.007 | 70 / 134 |
| CHECK | 244,298 | +0.061 | 0.112 | −0.051 | 41 / 134 |
| T2 | 179,393 | +0.019 | 0.139 | −0.121 | 15 / 134 |

The setups' gross edge decays FIT → CHECK → unseen T2 (per-setup gross correlation FIT vs T2 0.08): the signature of
selection on data overlapping FIT/CHECK.

## Results (scored once; LIVE-L; R/trade · day-clustered t · green days · green weeks · trades/day)
Active setups. Random gate = same kept fraction, 200 draws, same book rules (mean / 95th pct R/trade).

| ID | Gate | CHECK | T2 | random CHECK; T2 |
|---|---|---|---|---|
| ungated | union | −0.054 · −3.86 · 26% · 19% · 412/d | −0.143 · −11.66 · 16% · 3% · 224/d | — |
| G1 | GBM top 30 % | −0.011 · −0.33 · 44% · 41% · 87/d | −0.093 · −3.02 · 37% · 33% · 45/d | −0.050/−0.043; −0.135/−0.127 |
| G2 | GBM top 10 % | **+0.071 · 0.66 · 46% · 48% · 12/d** | −0.163 · −2.97 · 36% · 33% · 15/d | −0.054/−0.002; −0.121/−0.084 |
| G3 | LR top 30 % | −0.055 · −3.16 · 34% · 26% · 114/d | −0.135 · −6.92 · 29% · 15% · 62/d | −0.050/−0.042; −0.136/−0.130 |
| G4 | GBM top 30 %, balanced | −0.055 · −4.11 · 40% · 29% · 22/d | −0.105 · −6.85 · 40% · 26% · 14/d | −0.079/−0.067; −0.135/−0.120 |
| G5 | LR top 30 %, balanced | −0.078 · −8.23 · 27% · 16% · 39/d | −0.122 · −11.55 · 27% · 10% · 23/d | −0.079/−0.069; −0.135/−0.124 |
| X1 | GBM + MCF signals, top 30 % | −0.025 · −0.84 · 42% · 41% · 85/d | −0.091 · −2.82 · 37% · 28% · 46/d | −0.050/−0.043; −0.136/−0.128 |
| X2 | LR + MCF signals, top 30 % | −0.048 · −3.80 · 35% · 31% · 104/d | −0.130 · −7.71 · 29% · 18% · 54/d | −0.050/−0.043; −0.136/−0.131 |
| X3 | GBM + MCF signals, balanced | −0.039 · −3.22 · 43% · 33% · 22/d | −0.087 · −5.77 · 38% · 28% · 15/d | −0.078/−0.064; −0.135/−0.121 |

- Every config loses on T2; 7 of 8 lose on CHECK. Deflated Sharpe 0.000 everywhere.
- The gate is not worthless but far too weak: G1, X1, G4 and X3 beat the random gate's 95th percentile on both splits
  by +0.03 to +0.04R/trade, mostly through cost (picked trades 0.01-0.02R cheaper, wider-ATR names) plus ~+0.03R
  gross. FIT walk-forward AUC was 0.49-0.53: it does not separate winners from losers.
- The balanced book (net cap 2) makes days tighter, not greener (green weeks 16-33 %).
- MCF's own signals (Compass level/gate, setup agreement, C20 rank, big-move inputs, heat) add nothing measurable:
  X1 vs G1 and X3 vs G4 within ±0.02R.
- Survivorship re-run (all setups incl. Graveyard): worse everywhere (ungated −0.095 / −0.149R). Only positive cell:
  G2 CHECK +0.089R, t 0.77, best day 108 % of total. See `out/tables.md`.

### Closest candidates and what they miss
- **G2 CHECK** +0.071R, t 0.66, 46 % green days, 48 % weeks, 42 % months, 12 trades/day: misses t, days, weeks,
  months, SPY-down (−28R) and one-big-day (90 % of total R from one day); T2 −0.163R, t −2.97, below the random gate.
- **G1 / X1** near flat on CHECK (−0.011 / −0.025R, 42-44 % green days, 41 % green weeks), lose on T2 (−0.09R, t −3),
  negative on SPY-up and flat days on both splits.
- Full per-criterion misses table in `out/tables.md`; every config misses ≥ 6 of the 9 strict criteria on each split.

### Per-setup effect (owner remedy rule; setups with ≥ 10 ungated book trades; change in R/trade vs ungated)
| ID | CHECK improve / worsen (mean +Δ / −Δ) | T2 improve / worsen |
|---|---|---|
| G1 | 60 / 57 (+0.121 / −0.127) | 70 / 44 (+0.117 / −0.110) |
| G2 | 9 / 7 (102 keep < 5 trades) | 12 / 16 (87 keep < 5) |
| G3 | 41 / 49 | 51 / 44 |
| G4 | 58 / 56 (+0.223 / −0.159) | 57 / 51 (+0.186 / −0.129) |
| G5 | 38 / 45 | 37 / 42 |
| X1 | 59 / 57 (+0.110 / −0.104) | 64 / 51 (+0.143 / −0.086) |
| X2 | 49 / 56 | 57 / 39 |
| X3 | 63 / 50 (+0.225 / −0.175) | 65 / 46 (+0.197 / −0.126) |

Roughly even: the gate helps about as many setups as it hurts. Not a targeted remedy.

## Self-checks
- **Lookahead:** all features at the signal-bar close (opening range = range so far before 10:00; 30-minute returns fall
  back to since-open before 10:20; Compass marks act only when T < entry; form, C20 rank, 5-day rank prior days only;
  sector map and models fitted on FIT only). Known nondeterminism: the C20 "first 20 lots" breaks same-bar ties with an
  unstable sort (FIT c20_rank differed between two builds; X1-X3 only; not lookahead).
- **Overlap:** one open position per symbol by construction (0 violations); same-bar duplicate signals are agreement,
  not double trades.
- **Survivorship / selection:** main universe = today's active setups (selection bias favouring FIT/CHECK); the
  all-setups re-run is worse. Today's lab symbol list applied to 2023-24 (55 symbols returned no T2 bars).
- **Deflated Sharpe:** 0.000 in all 16 split-cells (N ≈ 3.07M).
- **Not built (owner add-on list):** Hunch (online 3-minute learner, never run on this history); BDI live-session
  outputs other than the heat score (from 2026-10 only); the live C20/TOP30 board (from 2026-12-02; replaced by the same
  formula on bench trades).
- **T2 differences:** adv20 from 5-minute dollar volume; one breadth-thrust setup dropped (computes universe breadth in
  its own frame).
- **Rule-change context:** a bench under today's setup definitions and today's LIVE-L costs over the whole window, so no
  ledger change (sizing, stops, filters, timing fixes, moves; 267 entries, all effective 2025-10 onward) alters these
  rows. The setups themselves were found, promoted and moved in 2026-10..12 on data overlapping FIT/CHECK, which is why
  T2 is the only selection-clean split, and it is the worst.

## What this says
The existing setups' measured edge is largely selection (gross +0.11R FIT, +0.06R CHECK, +0.02R unseen T2). A 10-21
indicator meta-gate cannot recover a steady book from that pool after 0.11-0.14R of costs. It lifts R by about 0.035R
over a same-size random gate, mostly by choosing cheaper trades. Salvageable lead (not tested): use the gate's
cost-aware selection as a sizing / skip rule, once there is a setup pool with real out-of-sample gross ≥ 0.10R.

Files: `bench.py`, `t2fetch.py`, `t2build.py`, `parity.py`, `assemble.py`, `mcf_feats.py`, `model.py`, `stats5.py`,
`score.py`, `tables.py`; `out/`. Trade tables (≈ 0.9M rows) stayed in scratch and are regenerable.
