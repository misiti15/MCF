# Workbench blueprint: EMA Cross-Down Dip Buy (all day)

`ST4-emadn-long-am-t1s05-FD` - long - built 2026-12-04

> 09:50-15:00: EMA9 crosses below EMA21 on a stock down more than 3% from the open, RSI(14) still above 50 and RSI(5) at 20 or below; buy the dip. Full-day version of ST4-emadn-long-am-t1s05.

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
| Entry window (5-min bar close) | `09:50-15:00 ET` | window: [950, 1500] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| EMA9 crosses below EMA21 | `ema dn` | cond.trigger |
| stock down > 3.0% from the open | `fo_against 3` | cond.fo_against |
| RSI(14) > 50 | `rsi50_with on` | cond.rsi50_with |
| RSI(5) <= 20 | `rsi5_ext 80` | cond.rsi5_ext |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s05: target +1R / stop 0.5R` | GEOM |
| Stop | `0.5R below entry` | bracket stop |
| Target | `+1.0R` | bracket target |
| Scale-out | `none` | scale_out_r: null |
| Time exit | `flat at 15:55 ET` | session.flatten_by |

## LIMITS

| Part | Exact value | Source / note |
|---|---|---|
| Open lots per setup | `75` | max_positions_per_strategy |
| Per-setup daily latch | `stops at -2R net` | max_setup_daily_loss_r |
| Account daily stop | `-120R` | max_daily_loss_r |
| Lots per symbol | `3 (same side)` | same_setup_reentry: True |
| Spread / size checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | live |

## ACCOUNT & SIZING

| Part | Exact value | Source / note |
|---|---|---|
| Runs in | `Graveyard` | configs now |
| Size per trade | `min(0.25% equity at risk, slot ~$533)` | 300 slots x 1.6 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/bdi/fullday/ST4-emadn-long-am-t1s05-FD.py` (parsed as: stack)
- module's own layer notes: EMA9 crosses below EMA21; stock down > 3.0% from the open; RSI(14) > 50; RSI(5) <= 20; full day: bar close 09:50-15:00 ET (YAML window [950, 1500])

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `95000000`
- `window` = `[950, 1500]`
- `scale_out_r` = `None`
- `live_scale_out` = `False`
- `refire` = `False`
- `refire_cooldown` = `1`
- `geom` = `t1s05`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.trigger` = `['ema', 'dn', None]`
- `cond.fo_against` = `3.0`
- `cond.rsi50_with` = `None`
- `cond.rsi5_ext` = `80`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $95M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `09:50-15:00 ET` | - |
| P6 | TIMER | No entries before | `09:50 ET` | - |
| P7 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P8 | SENSORS | Trigger: EMA9 crosses below EMA21 | `emaDiff crosses below 0` | - |
| P9 | SENSORS | stock down > 3.0% from the open | `fromOpen < -3` | - |
| P10 | SENSORS | RSI(14) > 50 | `rsi > 50` | - |
| P11 | SENSORS | RSI(5) <= 20 | `rsi5 <= 20` | - |
| P12 | GATES | Open lots per setup | `75` | - |
| P13 | GATES | Lots per symbol | `3 (same side)` | - |
| P14 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P15 | GATES | Account daily stop / halt | `-120R` | - |
| P16 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P17 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P18 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P19 | ENTRY | Size per trade | `min(0.25% equity at risk, slot ~$533)` | - |
| P20 | ENTRY | Max position | `10% of equity` | - |
| P21 | EXHAUST | Stop | `0.5R below entry` | - |
| P22 | EXHAUST | Target | `+1.0R` | - |
| P23 | EXHAUST | Scale-out | `none` | - |
| P24 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
