Educational only — not financial advice.

# GW15 BIGDN-FALSIFY — is EG-BIGDN real? — RESULT: **KILLED**

Source: **2-year backtest** (1-minute SIP bars, 2024-09-16..2026-12-03, locked block 2024-11-01..2025-02-28 never read;
GW7 / ULT-28 round-4 cost chassis on the LR8 basis, imported unchanged from earngo/earngo2.py). Live-overlap count:
**Live** journals (all mcf-data* branches, 2026-10-06..12-31). Pre-registered in PREREG.md (pushed before scoring).
Configs: 8 pre-registered + 2 post-prereg fill diagnostics = 10; earnings lineage ~318 -> sqrt(2 ln n) = 3.39.
BASE reproduces GW7 exactly (n 125, +0.5363R, day t 2.99). Engine note (ENG1-A): bigdn.py re-uses GW7's walk / cost code.

## Pre-registered checks (avg R after costs | w/o best day | best-day share | w/o top 2 days | day t | FIT / CHECK | 3x costs)
| config | n (days) | avg R | w/o best | share | w/o top2 | day t | FIT / CHECK | 3x costs (t) |
|---|---|---|---|---|---|---|---|---|
| BASE (GW7 lead) | 125 (83) | +0.536 | +0.460 | 15% | +0.402 | 2.99 | +0.92 / +0.36 | +0.337 (2.04) |
| N-G8 gap <= -8% | 197 (113) | +0.355 | +0.306 | 16% | +0.263 | 2.44 | +0.51 / +0.28 | +0.153 (1.16) |
| N-G12 gap <= -12% | 76 (63) | +0.577 | +0.452 | 23% | +0.354 | 2.22 | +1.29 / +0.27 | +0.360 (1.40) |
| N-T46 decide 09:46 | 107 (76) | +0.433 | +0.321 | 27% | +0.251 | 2.04 | +0.77 / +0.27 | +0.179 (0.85) |
| N-T56 decide 09:56 | 132 (84) | +0.349 | +0.307 | 13% | +0.265 | 2.56 | +0.73 / +0.18 | +0.135 (1.30) |
| N-SHI stop = OR high | 130 (92) | +0.194 | +0.175 | 10% | +0.161 | 2.55 | +0.35 / +0.13 | +0.112 (1.67) |
| S-SKIP1 enter 09:52 | 125 (82) | +0.608 | +0.545 | 12% | +0.484 | 3.34 | +0.96 / +0.45 | +0.407 (2.30) |
| S-SSRX SSR fill = max high 09:51-53 | 117 (78) | +0.788 | +0.709 | 11% | +0.640 | 3.82 | +1.21 / +0.59 | +0.578 (2.93) |
| X-NOEARN (non-earnings gap <= -10%) | 43 (27) | +0.591 | **-0.042** | 105% | -0.458 | **0.02** | +1.51 / **-0.57** | +0.354 (-0.45) |

- **C1 smoothness: FAIL (marginal).** Four neighbours pass; N-SHI +0.194 < the +0.20 bar. Caveat in its favour: a wider
  stop shrinks R per trade mechanically; in BASE risk units N-SHI is +0.79 vs BASE +0.72 on the same 96 days. The
  decision-time neighbours lose 20-35% of BASE and CHECK halves drop to +0.18..+0.27 — smooth, but decaying.
- **C2 mechanism: "earnings-specific"** (X-NOEARN day t 0.02, w/o best day -0.04, CHECK -0.57; n 43, one day = 105%
  of R). Not big-gap-down continuation in general. Live overlap with RW3/RW5/RW7 gap-down fade entries: **0 of 6**
  BASE and 0 of 5 X-NOEARN symbol-days in the live window (Live; tiny window — the backtest ends 12-03 and the live
  4-day earnings blackout keeps RW setups off reaction days by construction). How it differs: RW3/5/7 short the
  intraday POP of a gap-down name with tight t1s1 exits (a fade of the bounce; the red-day makers); BIGDN shorts at
  09:51 only if the first 20 minutes failed to reclaim the OR midpoint and holds to the close (continuation).
- **C3 stress: PASS as registered** — but see the fill finding below: S-SSRX was mis-specified (see next section).
- **C4 concentration: FAIL** — top-5 symbols = **51.9%** of BASE total R (+67.0R; VRTX +9.95 and ICLR +9.11 single
  trades; bar < 50%); w/o top-5 symbols +0.271 (t 2.35). Months: max month 2026-08 = 34.8% (bar 35%, just passes);
  10 of 15 months with >= 3 trades positive (67%). Negative stretch Oct-25..Mar-26 (6 months, -5.0R on 36 trades)
  and May-26, Sep-26.

## The decisive finding (post-prereg, counted): the edge is the SSR fill assumption
Every BASE trade is SSR-active (gap <= -10% => Rule 201 on), and GW7's "conservative" SSR fill enters the short at the
09:51 minute's **HIGH** — for a short that is the *best* price of the minute, not the worst, and it also shrinks the
risk to the ORmid stop (inflating R). My S-SSRX "harsh" fill inherited the same direction error (it is even more
favourable, hence +0.79). Re-running BASE with realistic / adverse fills (diag_fill.json):
| SSR fill | n | avg R | w/o best | share | w/o top2 | day t | FIT / CHECK | 3x costs | gross |
|---|---|---|---|---|---|---|---|---|---|
| minute HIGH (GW7) | 125 | +0.536 | +0.460 | 15% | +0.402 | 2.99 | +0.92 / +0.36 | +0.337 | +0.636 |
| minute OPEN | 141 | +0.097 | +0.045 | 55% | +0.006 | 1.31 | +0.35 / **-0.006** | -0.101 | +0.196 |
| minute LOW (worst) | 158 | -0.098 | -0.126 | n/a | -0.155 | -0.20 | +0.02 / -0.15 | -0.294 | +0.001 |
With the fill a non-SSR order would get (the open), the CHECK half is flat and the best day carries 55% of R; at the
adverse price it loses. A real Rule-201 short must rest at/above the offer and fills when buyers lift it — nearer the
open/mid of the minute than its high, with adverse selection. **The +0.5R is a fill artefact, not a tradable edge.**

## Verdict: KILLED
Fails C1 (N-SHI, marginal), C4 (top-5 share 51.9%), and — decisively — the fill realism check. No shadow proposal.
**Flag for GW7 / others (no owner decision):** the ULT-28/GW7 "SSR-active shorts fill at the minute HIGH" rule is
optimistic for shorts. GW7's EARN-ODD SSR split (+0.102 on SSR names) uses it too, so "the OD-D gain lives in SSR
names" is likely the same artefact; any study reusing this chassis for shorts should fill SSR shorts at the open or
worse. Rule-change context: backtest on one fixed chassis; live 4-day earnings blackout (owner 2026-10-07) in force
throughout, EARN-CLOSE (2026-11-19).

## Files
PREREG.md, bigdn.py (build / score / diag), results.json, diag_fill.json, base_trades.csv (125 BASE trades).
