# WB-QUEUE-1222 — Workbench tune queue (testing arena, never-tuned positive setups)

Educational only — not financial advice

Sources (rule 31 / GLOSSARY): **Live** = journals through 2026-12-21 (LR8 costs). **FIT / CHECK** = Session replay (lab frames) of the parent's
traded sessions, split half / half. **2Y** = 2-year backtest (2025-04..the day before the live start; the locked block and 2025-03 warm-up excluded). Costs are in everywhere.
Rule: C3-WB reform (research/workbench/RULES.md). A copy must meet or exceed the parent on BOTH CHECK and 2Y. Fewer than 10 CHECK trades = FAIL (no evidence).
Configurations: **51** (50 single E parts screened on FIT plus 1 LD7 combo). 4 copies were pre-registered and scored (PREREG.md §4, commit 6284b34c, before scoring).
Rule changes in the window: the ARENA rulebook (from 2026-12-02: −2R per-setup latch everywhere, 1R = 0.125%) applies to both live halves; replay legs use the bench book (cap 100, ≤ 3/symbol, cf 0.15, −2R latch).

| parent (account) | live non-GY n / days, avg R, w/o best, w/o top 2, Day t, best-day share | day type (n, avg R: up / flat / down) | copy | changes (≤ 2) | CHECK parent → copy (n, avg R, w/o best) | 2Y parent → copy (n, avg R, w/o best) | verdict | target (twins apart) |
|---|---|---|---|---|---|---|---|---|
| NM1-cwt09-g10-vwaploss-short (B) | 16 / 11, +0.340, +0.278, +0.220, 2.64, 28% | 1 +1.10 / 6 +0.42 / 9 +0.20 | — | no FIT pick (t1s05 had the best avg but lost w/o-best) | — | — | **no copy** | (A) |
| GEN-261028-06-...-hold-short (D) | 29 / 6, +0.502, +0.150, −0.115, 1.29, 77% (all accounts 35 / 8, +0.483) | 2 +1.29 / 5 −0.86 / 22 +0.74: **down-heavy**, not down-only (too few up-day trades to call) | -WB1 | R unit 0.25 → 0.20 × ATR | 11, +0.017, −0.149 → 8, +0.237, −0.283 | 637, +0.539, −0.036 → 593, +0.649, −0.075 | **FAIL** (CHECK 8 trades; 2Y w/o-best worse) | (E) |
| ULT-HV1-etf-late-pop-fade-short-X (G) | 23 / 7, +0.188, +0.119, +0.137, 1.29, 61% | 0 / 13 +0.26 / 10 +0.09 (no up-day trades yet) | — | 3 FIT replay trades: nothing to pick on | — | — | **no copy** | (A) |
| GEN-261205-13-...-t05s1-short (B) | 15 / 6, +0.107, +0.008, −0.076, 0.47, 94% (**1-day record**) | 7 −0.22 / 8 +0.39 / 0 | — | no part beat the parent on FIT | — | — | **no copy** | (F) |
| LD7-ns1-idxturn-holdtr-long (C) | 13 / 8, +0.137, +0.052, −0.057, 1.34, 71% | 2 +0.39 / 8 +0.28 / 3 −0.42 | -WB1 | time stop 60 min | 9, +0.759, +0.812 → 9, +0.389, +0.254 | 106, +0.305, −0.125 → 106, +0.322, −0.106 (worst −5.49 → −2.74) | **FAIL** (CHECK 9 trades and worse; 2Y PASS) | (A) |
|  |  |  | -WB2 | R unit 0.20 | → 8, +0.840, +0.804 | → 99, +0.194, −0.235 | **FAIL** | |
|  |  |  | -WB3 | WB1 + WB2 | → 8, +0.317, +0.288 | → 100, +0.270, −0.145 | **FAIL** | |
| ETFDISP-late-dip-hidisp-long (G) | 19 / 10, +0.060, +0.008, −0.055, 0.95, 88% | 7 +0.08 / 8 +0.19 / 4 −0.24 | — | not scorable (the engine has no `disp_prev`) | — | — | **not validated** | — |

Down-day-only flag (up-day avg ≤ −0.10 on ≥ 10 up-day trades while down-day avg > 0): **none** of the six (none has 10 up-day trades yet).
Mechanisms per part: prereg.json `mechanism`. Full numbers: results.json, live.json, screen.json.

Educational only — not financial advice
