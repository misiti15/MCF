# Workbench blueprint: Gap-Down Pop Fade (all day) — WB4: WB3 + SPY exit 0.40%

`RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4` - short - built 2026-12-04

> as WB3 (10:15-15:00, SPY-since-09:50 gate 0.20%, stop cost <= 15% of 1R); also close at market once SPY is up 0.40% since entry.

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
| Entry window (5-min bar close) | `10:15-15:00 ET` | window: [1015, 1500] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| Module rule (as described) | `MarcoFlow heat <= -30 (bearish)` | LAYERS |
| Module rule (as described) | `buyPressure < -0.15 (net selling)` | LAYERS |
| Module rule (as described) | `RSI(5) > 80` | LAYERS |
| Module rule (as described) | `gapped down at the open` | LAYERS |
| Module rule (as described) | `stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (Workbench WB3)` | LAYERS |
| Module rule (as described) | `skip when SPY is up more than +0.20% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3)` | LAYERS |
| Module rule (as described) | `bar close 10:15-15:00 ET (YAML window [1015, 1500])` | LAYERS |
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
| SPY exit | `close at market once SPY is up 0.4% since entry` | spy_exit_pct |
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

- file: `research/workbench/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD/modules/RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-WB4.py` (parsed as: mask)
- module's own layer notes: MarcoFlow heat <= -30 (bearish); buyPressure < -0.15 (net selling); RSI(5) > 80; gapped down at the open; stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (Workbench WB3); skip when SPY is up more than +0.20% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3); bar close 10:15-15:00 ET (YAML window [1015, 1500])

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `95000000`
- `window` = `[1015, 1500]`
- `context` = `['spy_fo']`
- `scale_out_r` = `None`
- `spy_exit_pct` = `0.4`
- `refire` = `False`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $95M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `10:15-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Module rule (as described) | `MarcoFlow heat <= -30 (bearish)` | - |
| P10 | SENSORS | Module rule (as described) | `buyPressure < -0.15 (net selling)` | - |
| P11 | SENSORS | Module rule (as described) | `RSI(5) > 80` | - |
| P12 | SENSORS | Module rule (as described) | `gapped down at the open` | - |
| P13 | SENSORS | Module rule (as described) | `stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (Workbench WB3)` | - |
| P14 | SENSORS | Module rule (as described) | `skip when SPY is up more than +0.20% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3)` | - |
| P15 | SENSORS | Module rule (as described) | `bar close 10:15-15:00 ET (YAML window [1015, 1500])` | - |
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
