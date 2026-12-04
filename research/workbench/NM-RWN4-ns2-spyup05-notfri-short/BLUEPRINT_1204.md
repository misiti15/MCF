# Workbench blueprint: NS2 Short, SPY Up 0.5%, Not Friday (near-miss)

`NM-RWN4-ns2-spyup05-notfri-short` - short - built 2026-12-04

> 09:50-11:30: SMA50-break overbought short when SPY is up 0.5%+ (not Fridays). Observation only.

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
| Entry window (5-min bar close) | `09:50-11:30 ET` | window: [950, 1130] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| Module rule (as described) | `close crosses above the 5-min SMA50 on this bar` | LAYERS |
| Module rule (as described) | `RSI(14) >= 60` | LAYERS |
| Module rule (as described) | `stock up > 2% from the open` | LAYERS |
| Module rule (as described) | `SPY > 0.5% above its open (same bar) [live code needed]` | LAYERS |
| Module rule (as described) | `not Friday` | LAYERS |
| Module rule (as described) | `09:50-11:30 ET` | LAYERS |
| Market context columns | `spy_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t05s1: target +0.5R / stop 1R` | GEOM |
| Stop | `1.0R above entry` | bracket stop |
| Target | `+0.5R` | bracket target |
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
| Runs in | `Testing D` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/swarm1017/rework-ns/modules/RWN4-ns2-spyup05-notfri-t05s1-short.py` (parsed as: mask)
- module's own layer notes: close crosses above the 5-min SMA50 on this bar; RSI(14) >= 60; stock up > 2% from the open; SPY > 0.5% above its open (same bar) [live code needed]; not Friday; 09:50-11:30 ET

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `95000000`
- `window` = `[950, 1130]`
- `scale_out_r` = `None`
- `refire` = `False`
- `refire_cooldown` = `1`
- `geom` = `t05s1`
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
| P6 | TIMER | Entry window (5-min bar close) | `09:50-11:30 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Module rule (as described) | `close crosses above the 5-min SMA50 on this bar` | - |
| P10 | SENSORS | Module rule (as described) | `RSI(14) >= 60` | - |
| P11 | SENSORS | Module rule (as described) | `stock up > 2% from the open` | - |
| P12 | SENSORS | Module rule (as described) | `SPY > 0.5% above its open (same bar) [live code needed]` | - |
| P13 | SENSORS | Module rule (as described) | `not Friday` | - |
| P14 | SENSORS | Module rule (as described) | `09:50-11:30 ET` | - |
| P15 | GATES | Market context columns | `spy_fo` | - |
| P16 | GATES | Open lots per setup | `100` | - |
| P17 | GATES | Lots per symbol | `3 (same side)` | - |
| P18 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P19 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P20 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P21 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P22 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P23 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P24 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P25 | ENTRY | Max position | `10% of equity` | - |
| P26 | EXHAUST | Stop | `1.0R above entry` | - |
| P27 | EXHAUST | Target | `+0.5R` | - |
| P28 | EXHAUST | Scale-out | `none` | - |
| P29 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
