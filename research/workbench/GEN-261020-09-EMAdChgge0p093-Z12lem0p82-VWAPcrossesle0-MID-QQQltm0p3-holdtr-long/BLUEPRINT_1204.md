# Workbench blueprint: Generated: Midday Stretched Dip Buy

`GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 11:00-13:00 ET where QQQ's move since its open (%) is below -0.3; emaDiff change over 3 bars >= 0.093; z-score of close vs its in-day 12-bar mean/std <= -0.82; VWAP side changes since 09:50 <= 0 (stocks with 20-day average dollar volume >= $150M). Exit stop 1R, no target, 1R trailing stop once +1R, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $150M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `11:00-13:00 ET` | window: [1100, 1300] |
| Module's own window | `11:00-13:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| emaDiff change over 3 bars | `emaDiff_chg3 >= 0.093` | cond.emaDiff_chg3 |
| QQQ's move since its open (%) | `qqq_fo < -0.3` | cond.qqq_fo |
| VWAP side changes since 09:50 | `vwap_cross_n <= 0` | cond.vwap_cross_n |
| z-score of close vs its in-day 12-bar mean/std | `z12 <= -0.82` | cond.z12 |
| Market context columns | `qqq_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `holdtr: stop 1R, no target, 1R trailing stop once +1R` | GEOM |
| Stop | `1.0R below entry` | bracket stop |
| Target | `none (stop / trail / flat)` | bracket target |
| Scale-out | `none` | scale_out_r: null |
| Time exit | `flat at 15:55 ET` | session.flatten_by |

## LIMITS

| Part | Exact value | Source / note |
|---|---|---|
| Open lots per setup | `100` | max_positions_per_strategy |
| Per-setup daily latch | `stops at -2R net` | max_setup_daily_loss_r |
| Account daily stop | `-20R` | max_daily_loss_r |
| Lots per symbol | `3 (same side)` | same_setup_reentry: True |
| Cost filter | `skip if stop costs > 0.15R` | max_stop_cost_r |
| Spread / size checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | live |

## ACCOUNT & SIZING

| Part | Exact value | Source / note |
|---|---|---|
| Runs in | `Setup Generator` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261020-09` | generated 2026-10-20, spec #09 of that run |
| `EMAdChgge0p093` | emaDiff change over 3 bars >= 0.093 |
| `Z12lem0p82` | z-score of close vs its in-day 12-bar mean/std <= -0.82 |
| `VWAPcrossesle0` | VWAP side changes since 09:50 <= 0 |
| `MID` | time window 11:00-13:00 ET |
| `QQQltm0p3` | QQQ's move since its open (%) is below -0.3 |
| `holdtr` | stop 1R, no target, 1R trailing stop once +1R, flat 15:55 |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261020-09-emadchg-hi-mid-long.py` (parsed as: conds)
- module's own layer notes: emaDiff_chg3 >= 0.093; qqq_fo < -0.3; vwap_cross_n <= 0; z12 <= -0.82; window 1100-1300

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['qqq_fo']`
- `min_adv` = `150000000`
- `window` = `[1100, 1300]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `holdtr`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.emaDiff_chg3` = `0.093`
- `cond.qqq_fo` = `-0.3`
- `cond.vwap_cross_n` = `0.0`
- `cond.z12` = `-0.82`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $150M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `11:00-13:00 ET` | - |
| P6 | TIMER | Module's own window | `11:00-13:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | emaDiff change over 3 bars | `emaDiff_chg3 >= 0.093` | - |
| P10 | SENSORS | VWAP side changes since 09:50 | `vwap_cross_n <= 0` | - |
| P11 | SENSORS | z-score of close vs its in-day 12-bar mean/std | `z12 <= -0.82` | - |
| P12 | GATES | QQQ's move since its open (%) | `qqq_fo < -0.3` | - |
| P13 | GATES | Market context columns | `qqq_fo` | - |
| P14 | GATES | Open lots per setup | `100` | - |
| P15 | GATES | Lots per symbol | `3 (same side)` | - |
| P16 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P17 | GATES | Account daily stop / halt | `-20R` | - |
| P18 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P19 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P20 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P21 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P22 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P23 | ENTRY | Max position | `10% of equity` | - |
| P24 | EXHAUST | Stop | `1.0R below entry` | - |
| P25 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P26 | EXHAUST | Scale-out | `none` | - |
| P27 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
