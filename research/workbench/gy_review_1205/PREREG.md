Educational only — not financial advice

# GY-REVIEW 1205 — Workbench pre-registration (written 2026-12-05 before any CHECK, 2-year, T3 or T2 scoring)

Owner GY-REVIEW 2026-12-04, research/workbench/GY_REVIEW.md. Two NEW Promise setups (step 2) and four archive candidates (step-3 screen,
at most 2 copies each). Engine, menu and pick rule = WB-TOP30-1204 (research/workbench/wb_top30_1204/PREREG.md, PREREG_GY.md), unchanged except:

- **Split.** D = live traded sessions in ALL accounts (journals, run kind paper, identical signals once) to 2026-12-03 (last session on the
  engine's disk); FIT = first ceil(D/2) sessions (choice only), CHECK = replay of the later sessions; 2Y = 2024-10-01..2026-10-08; locked
  block 2024-11-01..2025-02-28 never read.
- **Menu.** Comeback menu of 1204 (gates preferred) + one new pre-registered pair for windows shorter than 60 min: window starts 15 min
  later / ends 15 min earlier (code/parts_gy1205.py).
- **Copies.** Up to 2 single-part copies per parent; the 2-part combination is kept only for Promise parents and only if it beats both
  singles on FIT (none did). Archive candidates: at most 2 copies (GY_REVIEW step 3).
- **Engine additions (research wrappers, scoring only).** heat_fade_short-FD (type heat) is scored through a lab-frame wrapper of its own
  formula (code/heat_fade_short-FD-lab.py: regime_9 weights, SHORT_AT -11.3, gate fo-, t1s1, first bar per symbol-day).
  CWT14-failbrk-pdl-p05-R2A-short needs lab context spy_prng: added as SPY's frame dist_pdh_atr + dist_pdl_atr (the identity in
  mcf/strategies/lab_context.py; code/wbcore_gy1205.py).
- **Pass rule.** RULES.md / C3-WB: copy meets or beats the parent on CHECK and 2Y (within 0.01R or >= 95%), not worse on avg R w/o
  best day or worst day by more than 0.02R / 10%, >= 10 CHECK trades. **Extra deploy bar (round 5, 12-05):** positive after LIVE-L
  costs on T3 (2021-01-04..2022-12-30) AND T2 (2023-01-03..2024-09-13) with avg R w/o best day > 0 on each. 'Meets parent' alone is
  never a pass (rule 26).

**Configurations tried in the fit screen: 199. Copies pre-registered: 12** on 6 parents.

| Parent | role | live D / fit to | parent FIT n / avg / w/o best | copy | part | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `GEN-261019-01-VWAPxUp-ATRdge3p6-FromPCATRlem0p68-OPEN-BRvwgt0p7-t05s05-long` | promise | 10 / 2026-11-09 | 24 / -0.2298 / -0.4373 | `WB1` | tighten atr_d_pct >= 3.6 -> 4.32 (20%) | 18 / 0.0557 / -0.1286 |
| 〃 | | |  | `WB2` | tighten breadth > 0.7 -> 0.8 (0.10) | 12 / 0.1143 / -0.3123 |
| `MF1-945-flowsell-vwapup` | promise | 23 / 2026-10-29 | 18 / 0.0397 / -0.1978 | `WB1` | no Friday entries | 13 / 0.2769 / -0.0253 |
| 〃 | | |  | `WB2` | daily ATR >= 2% of price (skip the slow names) | 16 / 0.1968 / -0.0521 |
| `GEN-261020-07-RSIslopege19-LowWickge0p33-ATRdge4p4-AM-BRvwgt0p7-hold-long` | archive | 12 / 2026-11-09 | 239 / -0.4289 / -0.689 | `WB1` | SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3) | 162 / -0.2713 / -0.6416 |
| 〃 | | |  | `WB2` | QQQ from open on the trade's side | 169 / -0.2864 / -0.6414 |
| `CWT14-failbrk-orl-p05-long` | archive | 33 / 2026-11-03 | 2108 / -0.0422 / -0.0666 | `WB1` | gap on the trade's side (short: gap down; long: gap up) | 1349 / 0.0201 / -0.0094 |
| 〃 | | |  | `WB2` | exit geometry t05s1 -> t1s1 (1R target / 1R stop) | 1678 / 0.016 / -0.01 |
| `heat_fade_short-FD` | archive | 32 / 2026-11-02 | 1198 / -0.0446 / -0.1011 | `WB1` | liquidity floor (min_adv) -> 250M | 979 / 0.0207 / -0.027 |
| 〃 | | |  | `WB2` | gap on the trade's side (short: gap down; long: gap up) | 576 / 0.0227 / -0.0435 |
| `CWT14-failbrk-pdl-p05-R2A-short` | archive | 12 / 2026-11-19 | 551 / 0.0242 / -0.0215 | `WB1` | SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3) | 284 / 0.0518 / -0.0169 |
| 〃 | | |  | `WB2` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 319 / 0.0518 / -0.0204 |

Files: prereg.json, screen.json (every FIT configuration), split.json, code/. Educational only — not financial advice
