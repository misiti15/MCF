# Workbench blueprint: Generated: Late Quiet-Day Short (QQQ down)

`GEN-261029-06-EMAdChgge0p092-DayRngVsPrevle0p61-LATE-QQQltm0p3-t1s1-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 14:00-15:00 ET where QQQ's move since its open (%) is below -0.3; emaDiff change over 3 bars >= 0.092; today's range so far / prior day's range <= 0.61 (stocks with 20-day average dollar volume >= $20M). Exit target +1R / stop 1R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $20M` | setup min_adv |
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
| today's range so far / prior day's range | `day_vs_prev_range <= 0.61` | cond.day_vs_prev_range |
| emaDiff change over 3 bars | `emaDiff_chg3 >= 0.092` | cond.emaDiff_chg3 |
| QQQ's move since its open (%) | `qqq_fo < -0.3` | cond.qqq_fo |
| Market context columns | `qqq_fo` | context |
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

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261029-06` | generated 2026-10-29, spec #06 of that run |
| `EMAdChgge0p092` | emaDiff change over 3 bars >= 0.092 |
| `DayRngVsPrevle0p61` | today's range so far / prior day's range <= 0.61 |
| `LATE` | time window 14:00-15:00 ET |
| `QQQltm0p3` | QQQ's move since its open (%) is below -0.3 |
| `t1s1` | target +1R / stop 1R |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261029-06-emadchg-hi-late-short.py` (parsed as: conds)
- module's own layer notes: day_vs_prev_range <= 0.61; emaDiff_chg3 >= 0.092; qqq_fo < -0.3; window 1400-1500

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['qqq_fo']`
- `min_adv` = `20000000`
- `window` = `[1400, 1500]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.day_vs_prev_range` = `0.61`
- `cond.emaDiff_chg3` = `0.092`
- `cond.qqq_fo` = `-0.3`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `14:00-15:00 ET` | - |
| P7 | TIMER | Module's own window | `14:00-15:00 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | today's range so far / prior day's range | `day_vs_prev_range <= 0.61` | - |
| P11 | SENSORS | emaDiff change over 3 bars | `emaDiff_chg3 >= 0.092` | - |
| P12 | GATES | QQQ's move since its open (%) | `qqq_fo < -0.3` | - |
| P13 | GATES | Market context columns | `qqq_fo` | - |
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
| P25 | EXHAUST | Target | `+1.0R` | - |
| P26 | EXHAUST | Scale-out | `none` | - |
| P27 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
