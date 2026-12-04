# Workbench blueprint: Failed Opening-Range-Low Break Long — WB5: cost filter, SPY gate, wider stop

`CWT14-failbrk-orl-p10-long-WB5` - long - built 2026-12-04

> as the parent; only names with ATR >= 2% and stop cost <= 10% of 1R; skipped while SPY is down > 0.20% since 09:50; stop 0.45 ATR under the signal close, target +0.15 ATR, flat 15:55.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $95M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `09:50-12:00 ET` | window: [950, 1200] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| Module rule (as described) | `B3-LOR-p0.1-Vany-sidelong-t05s1-guest` | LAYERS |
| Module rule (as described) | `WB4 atr>=2%` | LAYERS |
| Module rule (as described) | `cost/R<=0.10` | LAYERS |
| Module rule (as described) | `SPY since 09:50 >= -0.20%` | LAYERS |
| Module rule (as described) | `stop 0.45 ATR / target 0.15 ATR` | LAYERS |
| Market context columns | `spy_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `S: structural stop (module stop_price), no fixed target` | GEOM |
| Target | `none (stop / trail / flat)` | bracket target |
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

- file: `research/bdi/cwt/live/CWT14-failbrk-orl-p10-long-WB5.py` (parsed as: mask)
- module's own layer notes: B3-LOR-p0.1-Vany-sidelong-t05s1-guest; WB4 atr>=2%; cost/R<=0.10; SPY since 09:50 >= -0.20%; stop 0.45 ATR / target 0.15 ATR

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `95000000`
- `window` = `[950, 1200]`
- `context` = `['spy_fo']`
- `scale_out_r` = `None`
- `live_scale_out` = `False`
- `refire` = `False`
- `refire_cooldown` = `1`
- `geom` = `S`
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
| P5 | TIMER | Entry window (5-min bar close) | `09:50-12:00 ET` | - |
| P6 | TIMER | No entries before | `09:50 ET` | - |
| P7 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P8 | SENSORS | Module rule (as described) | `B3-LOR-p0.1-Vany-sidelong-t05s1-guest` | - |
| P9 | SENSORS | Module rule (as described) | `WB4 atr>=2%` | - |
| P10 | SENSORS | Module rule (as described) | `cost/R<=0.10` | - |
| P11 | SENSORS | Module rule (as described) | `SPY since 09:50 >= -0.20%` | - |
| P12 | SENSORS | Module rule (as described) | `stop 0.45 ATR / target 0.15 ATR` | - |
| P13 | GATES | Market context columns | `spy_fo` | - |
| P14 | GATES | Open lots per setup | `100` | - |
| P15 | GATES | Lots per symbol | `3 (same side)` | - |
| P16 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P17 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P18 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P19 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P20 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P21 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P22 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P23 | ENTRY | Max position | `10% of equity` | - |
| P24 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P25 | EXHAUST | Scale-out | `none` | - |
| P26 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
