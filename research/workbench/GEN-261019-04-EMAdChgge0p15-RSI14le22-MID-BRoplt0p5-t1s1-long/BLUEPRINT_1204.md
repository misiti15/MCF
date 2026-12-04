# Workbench blueprint: Generated: Midday Oversold Buy (RSI < 22)

`GEN-261019-04-EMAdChgge0p15-RSI14le22-MID-BRoplt0p5-t1s1-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 11:00-13:00 ET where the share of stocks above their open is below 0.5; emaDiff change over 3 bars >= 0.15; RSI(14) (frame column) <= 22 (stocks with 20-day average dollar volume >= $20M). Exit target +1R / stop 1R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `11:00-13:00 ET` | window: [1100, 1300] |
| Module's own window | `11:00-13:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| share of stocks above their open | `breadth_open < 0.5` | cond.breadth_open |
| emaDiff change over 3 bars | `emaDiff_chg3 >= 0.15` | cond.emaDiff_chg3 |
| RSI(14) | `rsi <= 22` | cond.rsi |
| Market context columns | `breadth_open` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s1: target +1R / stop 1R` | GEOM |
| Stop | `1.0R below entry` | bracket stop |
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

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261019-04` | generated 2026-10-19, spec #04 of that run |
| `EMAdChgge0p15` | emaDiff change over 3 bars >= 0.15 |
| `RSI14le22` | RSI(14) (frame column) <= 22 |
| `MID` | time window 11:00-13:00 ET |
| `BRoplt0p5` | the share of stocks above their open is below 0.5 |
| `t1s1` | target +1R / stop 1R |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261019-04-emadchg-hi-mid-long.py` (parsed as: conds)
- module's own layer notes: breadth_open < 0.5; emaDiff_chg3 >= 0.15; rsi <= 22; window 1100-1300

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['breadth_open']`
- `min_adv` = `20000000`
- `window` = `[1100, 1300]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.breadth_open` = `0.5`
- `cond.emaDiff_chg3` = `0.15`
- `cond.rsi` = `22.0`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `11:00-13:00 ET` | - |
| P6 | TIMER | Module's own window | `11:00-13:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | emaDiff change over 3 bars | `emaDiff_chg3 >= 0.15` | - |
| P10 | SENSORS | RSI(14) | `rsi <= 22` | - |
| P11 | GATES | share of stocks above their open | `breadth_open < 0.5` | - |
| P12 | GATES | Market context columns | `breadth_open` | - |
| P13 | GATES | Open lots per setup | `75` | - |
| P14 | GATES | Lots per symbol | `3 (same side)` | - |
| P15 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P16 | GATES | Account daily stop / halt | `-120R` | - |
| P17 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P18 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P19 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P20 | ENTRY | Size per trade | `min(0.25% equity at risk, slot ~$533)` | - |
| P21 | ENTRY | Max position | `10% of equity` | - |
| P22 | EXHAUST | Stop | `1.0R below entry` | - |
| P23 | EXHAUST | Target | `+1.0R` | - |
| P24 | EXHAUST | Scale-out | `none` | - |
| P25 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
