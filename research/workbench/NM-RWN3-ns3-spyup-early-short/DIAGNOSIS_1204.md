Educational only — not financial advice

# NM-RWN3-ns3-spyup-early-short — Workbench diagnosis (WB-TOP30-1204, 2026-12-04)

Account now: **Testing B (explore1)**. Teardown (all parts P1..Pn with exact settings): `python -m mcf.report.blueprint NM-RWN3-ns3-spyup-early-short --style engine` (copy: BLUEPRINT_1204.md).

**Live record** (journals run_id 1, LR8 after-cost R, identical signals once, to 12-03): all {'n': 26, 'avg': 0.24, 'wo': 0.021, 'worst': -2.13, 'total': 6.2}; FIT (sessions 2026-10-19..2026-11-06, 5 traded) {'n': 12, 'avg': 0.255, 'wo': -0.461, 'worst': -2.13, 'total': 3.1}; CHECK {'n': 14, 'avg': 0.227, 'wo': 0.129, 'worst': -0.25, 'total': 3.2}. Proven (avg R > 0 and w/o best day > 0): **yes** -> exit / frequency parts only.

## Component analysis (live trades; [n, avg R, total R])

**ALL** — exit_reason: flatten [5, 0.335, 1.676], stop [8, -1.073, -8.587], target [13, 1.012, 13.154]; hour: 9 [7, 0.756, 5.294], 10 [19, 0.05, 0.95]; spy_day: down [2, 0.306, 0.611], flat [13, 0.09, 1.167], up [11, 0.406, 4.465]; dow: Fri [6, 0.971, 5.826], Mon [13, 0.243, 3.161], Thu [2, -0.163, -0.326], Tue [2, -0.021, -0.043], Wed [3, -0.791, -2.374]; nth_entry_symday: 1st [26, 0.24, 6.244]

**FIT** — exit_reason: flatten [1, 0.769, 0.769], stop [4, -1.098, -4.392], target [7, 0.955, 6.685]; hour: 9 [4, 1.132, 4.528], 10 [8, -0.183, -1.466]; spy_day: down [1, 0.86, 0.86], flat [3, -0.499, -1.497], up [8, 0.462, 3.7]; dow: Fri [6, 0.971, 5.826], Mon [3, 0.166, 0.497], Thu [1, -1.134, -1.134], Wed [2, -1.063, -2.126]; nth_entry_symday: 1st [12, 0.255, 3.063]

## 5 worst / 5 best live trades

| kind | date | sym | side | entry ET | entry | stop | target | exit ET | exit | reason | R | MFE R | MAE R | hold min | half |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| worst | 2026-10-29 | PURR | short | 10:25 | 11.07 | 11.21 | 10.86 | 10:37 | 11.21 | stop | -1.13 | 0.42 | -1.05 | 11.0 | fit |
| worst | 2026-10-19 | LITE | short | 10:24 | 852.47 | 870.53 | 832.93 | 11:31 | 872.45 | stop | -1.13 | 0.19 | -1.1 | 66.0 | fit |
| worst | 2026-11-04 | SOXS | short | 10:06 | 54.73 | 56.5 | 53.32 | 10:25 | 56.64 | stop | -1.09 | 0.57 | -1.11 | 19.0 | fit |
| worst | 2026-11-23 | HBM | short | 10:26 | 17.62 | 17.96 | 17.3 | 13:23 | 17.96 | stop | -1.07 | 0.25 | -1.0 | 177.0 | check |
| worst | 2026-11-23 | PCOR | short | 10:26 | 72.88 | 73.73 | 71.97 | 13:29 | 73.74 | stop | -1.06 | 0.44 | -1.0 | 182.0 | check |
| best | 2026-11-06 | STX | short | 09:50 | 496.89 | 506.04 | 479.62 | 10:01 | 478.71 | target | 1.88 | 2.26 | -0.39 | 10.0 | fit |
| best | 2026-11-23 | AAOI | short | 10:30 | 40.71 | 42.09 | 38.76 | 11:37 | 38.74 | target | 1.41 | 1.53 | -0.15 | 67.0 | check |
| best | 2026-11-23 | COHR | short | 10:31 | 224.89 | 230.57 | 217.79 | 11:28 | 217.8 | target | 1.24 | 1.28 | -0.1 | 57.0 | check |
| best | 2026-11-06 | TER | short | 09:50 | 229.12 | 234.36 | 222.79 | 10:03 | 222.75 | target | 1.2 | 1.29 | -0.2 | 13.0 | fit |
| best | 2026-11-23 | ASTS | short | 10:30 | 26.63 | 27.56 | 25.63 | 11:38 | 25.63 | target | 1.07 | 1.1 | -0.15 | 67.0 | check |

## Symptoms -> parts (PARTS_CATALOGUE map)

- Give-back: 1 of 4 FIT losers (worst 4) were +0.5R first, 0 were +1R first -> exhaust parts (geometry / trail / time stop).
- Timer: weakest FIT hour 10:00 (8 trades, -1.47R) -> window parts.
- Market state: FIT by SPY day down [1, 0.86, 0.86], flat [3, -0.499, -1.497], up [8, 0.462, 3.7] -> SPY / QQQ gate parts.
- Exits: flatten [1, 0.769, 0.769], stop [4, -1.098, -4.392], target [7, 0.955, 6.685].
- Refire / stacking: 1st [12, 0.255, 3.063].

## FIT screen (replay of the FIT sessions, 15 sessions; 11 configurations)

Parent FIT replay: n 35, avg -0.021, w/o best -0.333, worst day -4.790.

| part | text | FIT n | avg | w/o best | worst day | qualifies |
|---|---|---|---|---|---|---|
| E-r-wide | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 35 | +0.220 | +0.168 | -1.050 | yes |
| E-geom-holdtr | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 35 | +0.059 | -0.059 | -1.790 | yes |
| E-spyx | SPY exit: out when SPY moves 0.3% against the lot | 35 | -0.018 | -0.327 | -4.670 |  |
| E-refire-on | refire on, 30-min cooldown (6 bars) - parent avg R > 0 | 35 | -0.021 | -0.333 | -4.790 |  |
| E-ts30np | no-progress exit: out at entry + 30 min unless it has reached +0.5R | 35 | -0.035 | -0.422 | -9.390 |  |
| E-r-tight | R unit 0.25 -> 0.20 x daily ATR (stop and target x0.8) | 30 | -0.042 | -0.491 | -4.310 |  |
| E-geom-t05s1 | exit geometry t1s1 -> t05s1 (0.5R target / 1R stop) | 35 | -0.229 | -0.506 | -6.790 |  |
| E-ts60 | time stop: out at entry + 60 min | 35 | -0.144 | -0.638 | -7.330 |  |
| E-geom-t1s05 | exit geometry t1s1 -> t1s05 (1R target / 0.5R stop) | 26 | -0.268 | -1.085 | -8.580 |  |
(top 10 of 9 by score; all in ../wb_top30_1204/screen.json)

## Copies and verdicts

| copy | parts | CHECK parent | CHECK copy | 2Y parent | 2Y copy | paired Δ/day CHECK, 2Y (t) | verdict |
|---|---|---|---|---|---|---|---|
| `NM-RWN3-ns3-spyup-early-short-WB1` | R unit 0.25 -> 0.3125 x daily ATR (stop and target x1.25) | 15 / +0.315 / +0.114 / -0.410 | 15 / +0.200 / -0.270 / -1.020 | 254 / +0.072 / +0.036 / -3.270 | 276 / +0.162 / +0.117 / -3.210 | -0.5778 (-0.81), 0.2123 (2.34) | **FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS)** |
| `NM-RWN3-ns3-spyup-early-short-WB2` | exit geometry t1s1 -> holdtr (1R stop, no target, 1R trail once +1R) | 15 / +0.315 / +0.114 / -0.410 | 15 / +0.324 / -0.040 / -0.410 | 254 / +0.072 / +0.036 / -3.270 | 253 / +0.184 / +0.108 / -3.270 | 0.0435 (0.09), 0.2359 (1.41) | **FAIL (check: FAIL w/o-best; 2y: PASS)** |

Educational only — not financial advice
