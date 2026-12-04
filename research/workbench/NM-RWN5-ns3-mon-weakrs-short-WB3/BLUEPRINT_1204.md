# Workbench blueprint: Monday Weak-RS NS3 Short (near-miss) — WB3: reclaim volume >= 0.45x, from 10:05

`NM-RWN5-ns3-mon-weakrs-short-WB3` - short - built 2026-12-04

> Mondays 10:05-11:30: failed VWAP reclaim on a stock weaker than SPY, with reclaim-bar volume at least 0.45x normal; short. Target / stop 1R, flat 15:55.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $95M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Short borrow | `shortable + easy to borrow only` | broker flags |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `10:05-11:30 ET` | window: [1005, 1130] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| Module rule (as described) | `close crosses above VWAP on this bar` | LAYERS |
| Module rule (as described) | `close above the 5-min SMA50` | LAYERS |
| Module rule (as described) | `stock down > 2% from the open` | LAYERS |
| Module rule (as described) | `Monday` | LAYERS |
| Module rule (as described) | `stock fromOpen below SPY fromOpen [live code needed]` | LAYERS |
| Module rule (as described) | `reclaim bar volume >= 0.45 x its 20-bar average` | LAYERS |
| Module rule (as described) | `10:05-11:30 ET` | LAYERS |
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
| Runs in | `Testing G` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/workbench/NM-RWN5-ns3-mon-weakrs-short/modules/NM-RWN5-ns3-mon-weakrs-short-WB3.py` (parsed as: mask)
- module's own layer notes: close crosses above VWAP on this bar; close above the 5-min SMA50; stock down > 2% from the open; Monday; stock fromOpen below SPY fromOpen [live code needed]; reclaim bar volume >= 0.45 x its 20-bar average; 10:05-11:30 ET

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `95000000`
- `window` = `[1005, 1130]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $95M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `10:05-11:30 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Module rule (as described) | `close crosses above VWAP on this bar` | - |
| P10 | SENSORS | Module rule (as described) | `close above the 5-min SMA50` | - |
| P11 | SENSORS | Module rule (as described) | `stock down > 2% from the open` | - |
| P12 | SENSORS | Module rule (as described) | `Monday` | - |
| P13 | SENSORS | Module rule (as described) | `stock fromOpen below SPY fromOpen [live code needed]` | - |
| P14 | SENSORS | Module rule (as described) | `reclaim bar volume >= 0.45 x its 20-bar average` | - |
| P15 | SENSORS | Module rule (as described) | `10:05-11:30 ET` | - |
| P16 | GATES | Market context columns | `spy_fo` | - |
| P17 | GATES | Open lots per setup | `100` | - |
| P18 | GATES | Lots per symbol | `3 (same side)` | - |
| P19 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P20 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P21 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P22 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P23 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P24 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P25 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P26 | ENTRY | Max position | `10% of equity` | - |
| P27 | EXHAUST | Stop | `1.0R above entry` | - |
| P28 | EXHAUST | Target | `+1.0R` | - |
| P29 | EXHAUST | Scale-out | `none` | - |
| P30 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
