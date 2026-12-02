# Intraday options study — entry 09:35-12:00 ET, same-day exit (2026-12-02)

*Educational only — not financial advice.* Research only; read-only Alpaca market-data GETs; locked block 2024-11-01..2025-02-28 never requested.

**Verdict: 0/8 frozen configs pass; 0 near-misses** (bar: beat name-day-matched random entry with t ≥ 2.5 on both CHECK and T2 after costs). PREREG 453c9063b5; scored once 7ed92ab2ee. Configurations tried: 7,277 (cumulative about 3,141,510). Full tables: `out/tables.md`.

## Part A — move map
- Break-even move 10:00-15:30 (CHECK median): ETFs 0.10-0.45%, single names 0.29-0.88% depending on DTE/delta; 1-2 DTE ATM needs only ~0.1-0.2 ATR.
- The move happens: the 0.5-delta break-even is reached on 60-91% of name-days if direction is known; only 30-42% in a given direction.
- **Direction is not predictable 09:45-12:00**: opening-range, VWAP side, strength vs sector, Market Compass and 4-way momentum agreement all have lift ≈ 1.00 (0.97-1.05). Gap continuation is the only one positive on all splits (1.06/1.11/1.13, t ≤ 1.9).
- **Size is predictable**: RVOL > 1.5 (lift 1.11-1.13, t 2.3-3.9), |gap| > 0.5 ATR (1.10-1.13), prior-day range > 1.2 ATR — but option prices already charge for it (10:00 straddles lost 4-18% on those days, FIT).

## Part B — frozen configs (costs ×1.5; mean % of premium after costs; gap vs random, t)
| ID | Config | CHECK | T2 |
|---|---|---|---|
| F1 | VWAP cross 09:35-09:45, 1-2 DTE, 0.5Δ, 0.5/0.5 ATR | −7.5% (gap −1.6, t −0.53) | −5.0% (0.0) |
| F2 | F1 + limit/chase | −7.3% (−1.04) | −3.6% (+0.31) |
| F3 | F1 + 100% target | −7.8% (−0.04) | −2.7% (+0.71) |
| F4 | F1 at 0 DTE | −8.6% (−0.55) | −10.6% (−0.40) |
| F5 | ORB 10:00-10:30, 0 DTE, +50% target | +1.0% (+1.09) | −0.9% (−0.71) |
| F6 | In-play momentum (R10F-style) 10:00-10:30, 0 DTE, −30/+50% | −5.9% (−1.24) | +0.7% (+0.02) |
| F7 | VWAP cross 10:30-12:00, 1-2 DTE, limit/chase, ±50% | −4.6% (−0.37) | −4.6% (−0.01) |
| F8 | F1 held to 15:50 | −9.4% (−0.27) | −3.3% (+0.94) |

FIT favourite F1 had gap t 3.7 in sample (7,128-cell search) and vanished out of sample.

## Robust practices (FIT, CHECK and T2, signals and random alike)
1. Limit at the last 1-min option-bar VWAP, chase at market after 5 min: +0.6 to +1.1 points of premium vs market (t 4-11). Limit without chase misses the better trades.
2. Afternoon holds: 1-2 DTE beats 0 DTE (random to 15:50: 0 DTE −6 to −16%, median −70%; 1-2 DTE −5 to −8%, median −18 to −20%).
3. 0 DTE only with a quick exit (60-min time stop or VWAP-loss exit halves the loss vs holding).
4. 1-2 DTE: 0.3-0.5 delta loses 1-4 points less than 0.7.
5. 09:35-09:45 is the worst entry window; 10:00-12:00 is 1-3 points better.
6. Calls vs puts follow the period's drift (regime), not a signal.
7. Underlying vs premium brackets within 2 points of each other.

Spreads from three live snapshots on 2026-12-02 (11:03, 12:00, 13:00 ET); one calm day. Rule-change context: no MCF live rule applies to options; LR8 fees (2026-11-12) are stock-only.

Alert spec (`alert_spec.json`, WATCH_UNVALIDATED): F3 by the pre-registered tie rule, F5 alternate; neither has an edge.

Report written by the main session from the study agent's hand-back.
