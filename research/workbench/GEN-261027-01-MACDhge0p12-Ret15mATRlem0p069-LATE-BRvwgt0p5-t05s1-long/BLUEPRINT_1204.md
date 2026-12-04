# Workbench blueprint: Generated: Late Pullback Buy (MACD rising)

`GEN-261027-01-MACDhge0p12-Ret15mATRlem0p069-LATE-BRvwgt0p5-t05s1-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 14:00-15:00 ET where the share of stocks above their VWAP is above 0.5; macdPct minus its in-day EMA9 (histogram) >= 0.12; 15-min change in daily ATRs <= -0.069 (stocks with 20-day average dollar volume >= $20M). Exit target +0.5R / stop 1R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `14:00-15:00 ET` | window: [1400, 1500] |
| Module's own window | `14:00-15:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| share of stocks above their VWAP | `breadth > 0.5` | cond.breadth |
| macdPct minus its in-day EMA9 (histogram) | `macd_hist >= 0.12` | cond.macd_hist |
| 15-min change in daily ATRs | `ret3_atr <= -0.069` | cond.ret3_atr |
| Market context columns | `breadth` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t05s1: target +0.5R / stop 1R` | GEOM |
| Stop | `1.0R below entry` | bracket stop |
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
| Runs in | `Testing E` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261027-01` | generated 2026-10-27, spec #01 of that run |
| `MACDhge0p12` | macdPct minus its in-day EMA9 (histogram) >= 0.12 |
| `Ret15mATRlem0p069` | 15-min change in daily ATRs <= -0.069 |
| `LATE` | time window 14:00-15:00 ET |
| `BRvwgt0p5` | the share of stocks above their VWAP is above 0.5 |
| `t05s1` | target +0.5R / stop 1R |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261027-01-macdh-hi-late-long.py` (parsed as: conds)
- module's own layer notes: breadth > 0.5; macd_hist >= 0.12; ret3_atr <= -0.069; window 1400-1500

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['breadth']`
- `min_adv` = `20000000`
- `window` = `[1400, 1500]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t05s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.breadth` = `0.5`
- `cond.macd_hist` = `0.12`
- `cond.ret3_atr` = `-0.069`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `14:00-15:00 ET` | - |
| P6 | TIMER | Module's own window | `14:00-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | macdPct minus its in-day EMA9 (histogram) | `macd_hist >= 0.12` | - |
| P10 | SENSORS | 15-min change in daily ATRs | `ret3_atr <= -0.069` | - |
| P11 | GATES | share of stocks above their VWAP | `breadth > 0.5` | - |
| P12 | GATES | Market context columns | `breadth` | - |
| P13 | GATES | Open lots per setup | `100` | - |
| P14 | GATES | Lots per symbol | `3 (same side)` | - |
| P15 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P16 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P17 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P18 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P19 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P20 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P21 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P22 | ENTRY | Max position | `10% of equity` | - |
| P23 | EXHAUST | Stop | `1.0R below entry` | - |
| P24 | EXHAUST | Target | `+0.5R` | - |
| P25 | EXHAUST | Scale-out | `none` | - |
| P26 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
