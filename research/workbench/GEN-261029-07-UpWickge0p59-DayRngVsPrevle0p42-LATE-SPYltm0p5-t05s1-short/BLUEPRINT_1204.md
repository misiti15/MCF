# Workbench blueprint: Generated: Late Upper-Wick Short (SPY down)

`GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 14:00-15:00 ET where SPY's move since its open (%) is below -0.5; upper wick share of the bar (frame column) >= 0.59; today's range so far / prior day's range <= 0.42 (stocks with 20-day average dollar volume >= $150M). Exit target +0.5R / stop 1R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $150M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Short borrow | `shortable + easy to borrow only` | broker flags |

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
| Side | `SHORT` | SIDE |
| today's range so far / prior day's range | `day_vs_prev_range <= 0.42` | cond.day_vs_prev_range |
| SPY's move since its open (%) | `spy_fo < -0.5` | cond.spy_fo |
| upper wick share of the bar | `upper_wick >= 0.59` | cond.upper_wick |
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
| Runs in | `Testing H` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261029-07` | generated 2026-10-29, spec #07 of that run |
| `UpWickge0p59` | upper wick share of the bar (frame column) >= 0.59 |
| `DayRngVsPrevle0p42` | today's range so far / prior day's range <= 0.42 |
| `LATE` | time window 14:00-15:00 ET |
| `SPYltm0p5` | SPY's move since its open (%) is below -0.5 |
| `t05s1` | target +0.5R / stop 1R |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261029-07-upwick-hi-late-short.py` (parsed as: conds)
- module's own layer notes: day_vs_prev_range <= 0.42; spy_fo < -0.5; upper_wick >= 0.59; window 1400-1500

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `150000000`
- `window` = `[1400, 1500]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t05s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.day_vs_prev_range` = `0.42`
- `cond.spy_fo` = `-0.5`
- `cond.upper_wick` = `0.59`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $150M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `14:00-15:00 ET` | - |
| P7 | TIMER | Module's own window | `14:00-15:00 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | today's range so far / prior day's range | `day_vs_prev_range <= 0.42` | - |
| P11 | SENSORS | upper wick share of the bar | `upper_wick >= 0.59` | - |
| P12 | GATES | SPY's move since its open (%) | `spy_fo < -0.5` | - |
| P13 | GATES | Market context columns | `spy_fo` | - |
| P14 | GATES | Open lots per setup | `100` | - |
| P15 | GATES | Lots per symbol | `3 (same side)` | - |
| P16 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P17 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P18 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P19 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P20 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P21 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P22 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P23 | ENTRY | Max position | `10% of equity` | - |
| P24 | EXHAUST | Stop | `1.0R above entry` | - |
| P25 | EXHAUST | Target | `+0.5R` | - |
| P26 | EXHAUST | Scale-out | `none` | - |
| P27 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
