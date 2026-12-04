# Workbench blueprint: Generated: Morning Breakdown Short (volatile)

`GEN-261022-07-Z12lem1p9-FlowShiftlem0p96-ATRdge3p6-AM-BRopgt0p5-t1s1-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 09:50-11:00 ET where the share of stocks above their open is above 0.5; z-score of close vs its in-day 12-bar mean/std <= -1.9; flow3 - flow9prev <= -0.96; daily ATR % of price >= 3.6 (stocks with 20-day average dollar volume >= $20M). Exit target +1R / stop 1R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $20M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Short borrow | `shortable + easy to borrow only` | broker flags |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `09:50-11:00 ET` | window: [950, 1100] |
| Module's own window | `09:50-11:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| daily ATR % of price | `atr_d_pct >= 3.6` | cond.atr_d_pct |
| share of stocks above their open | `breadth_open > 0.5` | cond.breadth_open |
| flow3 - flow9prev | `flow_shift <= -0.96` | cond.flow_shift |
| z-score of close vs its in-day 12-bar mean/std | `z12 <= -1.9` | cond.z12 |
| Market context columns | `breadth_open` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s1: target +1R / stop 1R` | GEOM |
| Stop | `1.0R above entry` | bracket stop |
| Target | `+1.0R` | bracket target |
| Scale-out | `none` | scale_out_r: null |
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
| Runs in | `Testing F` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261022-07` | generated 2026-10-22, spec #07 of that run |
| `Z12lem1p9` | z-score of close vs its in-day 12-bar mean/std <= -1.9 |
| `FlowShiftlem0p96` | flow3 - flow9prev <= -0.96 |
| `ATRdge3p6` | daily ATR % of price >= 3.6 |
| `AM` | time window 09:50-11:00 ET |
| `BRopgt0p5` | the share of stocks above their open is above 0.5 |
| `t1s1` | target +1R / stop 1R |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261022-07-z12-lo-am-short.py` (parsed as: conds)
- module's own layer notes: atr_d_pct >= 3.6; breadth_open > 0.5; flow_shift <= -0.96; z12 <= -1.9; window 950-1100

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['breadth_open']`
- `min_adv` = `20000000`
- `window` = `[950, 1100]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.atr_d_pct` = `3.6`
- `cond.breadth_open` = `0.5`
- `cond.flow_shift` = `-0.96`
- `cond.z12` = `-1.9`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `09:50-11:00 ET` | - |
| P7 | TIMER | Module's own window | `09:50-11:00 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | daily ATR % of price | `atr_d_pct >= 3.6` | - |
| P11 | SENSORS | flow3 - flow9prev | `flow_shift <= -0.96` | - |
| P12 | SENSORS | z-score of close vs its in-day 12-bar mean/std | `z12 <= -1.9` | - |
| P13 | GATES | share of stocks above their open | `breadth_open > 0.5` | - |
| P14 | GATES | Market context columns | `breadth_open` | - |
| P15 | GATES | Open lots per setup | `100` | - |
| P16 | GATES | Lots per symbol | `3 (same side)` | - |
| P17 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P18 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P19 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P20 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P21 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P22 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P23 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P24 | ENTRY | Max position | `10% of equity` | - |
| P25 | EXHAUST | Stop | `1.0R above entry` | - |
| P26 | EXHAUST | Target | `+1.0R` | - |
| P27 | EXHAUST | Scale-out | `none` | - |
| P28 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
