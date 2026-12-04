# Workbench blueprint: Gap-Down Early Bounce Short (all day) — WB3: SPY-after-09:50 gates + gap < -0.5% + end 13:00

`RW7-gapdn-bounce-early-short-FD-WB3` - short - built 2026-12-04

> 09:50-13:00: a stock gapped down > 0.5% with bearish heat and net selling bounces to RSI(14) 55-65; short the bounce unless SPY is up more than 0.10% since 09:50 or more than 0.20% over the last 30 minutes; target / stop 1R (0.25 ATR), flat 15:55.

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
| Entry window (5-min bar close) | `09:50-13:00 ET` | window: [950, 1300] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| Module rule (as described) | `MarcoFlow heat <= -20 (bearish)` | LAYERS |
| Module rule (as described) | `buyPressure < -0.15 (net selling)` | LAYERS |
| Module rule (as described) | `55 <= RSI(14) <= 65` | LAYERS |
| Module rule (as described) | `gapped down at least 0.5% at the open (gap < -0.5%) (Workbench WB3)` | LAYERS |
| Module rule (as described) | `stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (= the testing accounts' cost filter, kept in the module)` | LAYERS |
| Module rule (as described) | `skip when SPY is up more than +0.10% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3)` | LAYERS |
| Module rule (as described) | `skip when SPY is up more than +0.20% over the last 30 minutes, reference never before the 09:50 bar close (Workbench WB3)` | LAYERS |
| Module rule (as described) | `bar close 09:50-13:00 ET (YAML window [950, 1300]) (Workbench WB3)` | LAYERS |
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
| Runs in | `Testing E` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/workbench/RW7-gapdn-bounce-early-short-FD/modules/RW7-gapdn-bounce-early-short-FD-WB3.py` (parsed as: mask)
- module's own layer notes: MarcoFlow heat <= -20 (bearish); buyPressure < -0.15 (net selling); 55 <= RSI(14) <= 65; gapped down at least 0.5% at the open (gap < -0.5%) (Workbench WB3); stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (= the testing accounts' cost filter, kept in the module); skip when SPY is up more than +0.10% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3); skip when SPY is up more than +0.20% over the last 30 minutes, reference never before the 09:50 bar close (Workbench WB3); bar close 09:50-13:00 ET (YAML window [950, 1300]) (Workbench WB3)

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `95000000`
- `window` = `[950, 1300]`
- `context` = `['spy_fo']`
- `scale_out_r` = `None`
- `refire` = `False`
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
| P6 | TIMER | Entry window (5-min bar close) | `09:50-13:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Module rule (as described) | `MarcoFlow heat <= -20 (bearish)` | - |
| P10 | SENSORS | Module rule (as described) | `buyPressure < -0.15 (net selling)` | - |
| P11 | SENSORS | Module rule (as described) | `55 <= RSI(14) <= 65` | - |
| P12 | SENSORS | Module rule (as described) | `gapped down at least 0.5% at the open (gap < -0.5%) (Workbench WB3)` | - |
| P13 | SENSORS | Module rule (as described) | `stop-exit round-trip cost (2 x (1c + 1 bp) + 2c) <= 0.15 of 1R (= the testing accounts' cost filter, kept in the module)` | - |
| P14 | SENSORS | Module rule (as described) | `skip when SPY is up more than +0.10% since the 09:50 bar close (needs context: [spy_fo]) (Workbench WB3)` | - |
| P15 | SENSORS | Module rule (as described) | `skip when SPY is up more than +0.20% over the last 30 minutes, reference never before the 09:50 bar close (Workbench WB3)` | - |
| P16 | SENSORS | Module rule (as described) | `bar close 09:50-13:00 ET (YAML window [950, 1300]) (Workbench WB3)` | - |
| P17 | GATES | Market context columns | `spy_fo` | - |
| P18 | GATES | Open lots per setup | `100` | - |
| P19 | GATES | Lots per symbol | `3 (same side)` | - |
| P20 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P21 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P22 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P23 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P24 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P25 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P26 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P27 | ENTRY | Max position | `10% of equity` | - |
| P28 | EXHAUST | Stop | `1.0R above entry` | - |
| P29 | EXHAUST | Target | `+1.0R` | - |
| P30 | EXHAUST | Scale-out | `none` | - |
| P31 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
