# Workbench blueprint: With-the-Gap Continuation, Short

`ULT-05-withgap-cont-short` - ? - built 2026-12-04

> 10:15-14:00: a gap-down name continues with the gap while SPY is weak; short; 2R catastrophic stop, out after 45 min.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $20M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `10:15-14:00 ET` | window: [1015, 1400] |
| Module's own window | `10:15-14:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `every qualifying bar, cooldown 0 bar(s)` | refire: true |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `?` | SIDE |
| Market context columns | `spy_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s1: target +1R / stop 1R` | GEOM |
| Stop | `1.0R above entry` | bracket stop |
| Target | `+1.0R` | bracket target |
| Scale-out | `none` | scale_out_r: null |
| Time stop (min) | `45` | time_stop_min |
| Time stop needs | `99R` | time_stop_min_r |
| Time exit | `flat at 15:55 ET` | session.flatten_by |

## LIMITS

| Part | Exact value | Source / note |
|---|---|---|
| Open lots per setup | `100` | max_positions_per_strategy |
| Per-setup daily latch | `stops at -2R net` | max_setup_daily_loss_r |
| Account daily stop | `off; backstop -2.5R x setups (closed + open)` | max_daily_loss_r |
| Lots per symbol | `3 (same side)` | same_setup_reentry: True |
| Cost filter | `skip if stop costs > 0.15R` | max_stop_cost_r |
| Spread / size checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | live |

## ACCOUNT & SIZING

| Part | Exact value | Source / note |
|---|---|---|
| Runs in | `Testing E` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/ultimate_1119/modules/ULT-05-withgap-continuation.py` (parsed as: mask)

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `20000000`
- `window` = `[1015, 1400]`
- `context` = `['spy_fo']`
- `refire` = `True`
- `refire_cooldown` = `0`
- `time_stop_min` = `45`
- `time_stop_min_r` = `99`
- `scale_out_r` = `None`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `10:15-14:00 ET` | - |
| P6 | TIMER | Module's own window | `10:15-14:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `every qualifying bar, cooldown 0 bar(s)` | - |
| P9 | GATES | Market context columns | `spy_fo` | - |
| P10 | GATES | Open lots per setup | `100` | - |
| P11 | GATES | Lots per symbol | `3 (same side)` | - |
| P12 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P13 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P14 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P15 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P16 | ENTRY | Side + order | `? at market, signal-bar close` | - |
| P17 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P18 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P19 | ENTRY | Max position | `10% of equity` | - |
| P20 | EXHAUST | Stop | `1.0R above entry` | - |
| P21 | EXHAUST | Target | `+1.0R` | - |
| P22 | EXHAUST | Scale-out | `none` | - |
| P23 | EXHAUST | Time stop (min) | `45` | - |
| P24 | EXHAUST | Time stop needs | `99R` | - |
| P25 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
