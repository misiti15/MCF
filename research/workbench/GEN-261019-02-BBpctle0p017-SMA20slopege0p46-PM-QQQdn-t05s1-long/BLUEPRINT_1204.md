# Workbench blueprint: Generated: PM Lower-Band Dip Buy (uptrend)

`GEN-261019-02-BBpctle0p017-SMA20slopege0p46-PM-QQQdn-t05s1-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 13:00-15:00 ET where QQQ's move since its open (%) is below 0; Bollinger %B (12 bars, 2 sd, in-day) <= 0.017; SMA20 slope over 5 bars % (frame column) >= 0.46 (stocks with 20-day average dollar volume >= $150M). Exit target +0.5R / stop 1R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $150M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `13:00-15:00 ET` | window: [1300, 1500] |
| Module's own window | `13:00-15:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| Bollinger %B (12 bars, 2 sd, in-day) | `bb_pctb12 <= 0.017` | cond.bb_pctb12 |
| QQQ's move since its open (%) | `qqq_fo < 0` | cond.qqq_fo |
| SMA20 slope over 5 bars % | `sma20_slope_pct >= 0.46` | cond.sma20_slope_pct |
| Market context columns | `qqq_fo` | context |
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
| `261019-02` | generated 2026-10-19, spec #02 of that run |
| `BBpctle0p017` | Bollinger %B (12 bars, 2 sd, in-day) <= 0.017 |
| `SMA20slopege0p46` | SMA20 slope over 5 bars % (frame column) >= 0.46 |
| `PM` | time window 13:00-15:00 ET |
| `QQQdn` | QQQ's move since its open (%) is below 0 |
| `t05s1` | target +0.5R / stop 1R |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261019-02-bbpct-lo-pm-long.py` (parsed as: conds)
- module's own layer notes: bb_pctb12 <= 0.017; qqq_fo < 0; sma20_slope_pct >= 0.46; window 1300-1500

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['qqq_fo']`
- `min_adv` = `150000000`
- `window` = `[1300, 1500]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t05s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.bb_pctb12` = `0.017`
- `cond.qqq_fo` = `0.0`
- `cond.sma20_slope_pct` = `0.46`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $150M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `13:00-15:00 ET` | - |
| P6 | TIMER | Module's own window | `13:00-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Bollinger %B (12 bars, 2 sd, in-day) | `bb_pctb12 <= 0.017` | - |
| P10 | SENSORS | SMA20 slope over 5 bars % | `sma20_slope_pct >= 0.46` | - |
| P11 | GATES | QQQ's move since its open (%) | `qqq_fo < 0` | - |
| P12 | GATES | Market context columns | `qqq_fo` | - |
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
