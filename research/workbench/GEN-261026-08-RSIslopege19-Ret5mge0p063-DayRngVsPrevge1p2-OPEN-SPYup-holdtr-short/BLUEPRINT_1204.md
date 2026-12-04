# Workbench blueprint: Generated: Open RSI Surge Short (wide day)

`GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 09:50-10:30 ET where SPY's move since its open (%) is above 0; RSI(14) change over 3 bars (frame column) >= 19; 1-bar (5 min) return % >= 0.063; today's range so far / prior day's range >= 1.2 (stocks with 20-day average dollar volume >= $50M). Exit stop 1R, no target, 1R trailing stop once +1R, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $50M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Short borrow | `shortable + easy to borrow only` | broker flags |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `09:50-10:30 ET` | window: [950, 1030] |
| Module's own window | `09:50-10:30 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| today's range so far / prior day's range | `day_vs_prev_range >= 1.2` | cond.day_vs_prev_range |
| 1-bar (5 min) return % | `ret1 >= 0.063` | cond.ret1 |
| RSI(14) change over 3 bars | `rsiSlope >= 19` | cond.rsiSlope |
| SPY's move since its open (%) | `spy_fo > 0` | cond.spy_fo |
| Market context columns | `spy_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `holdtr: stop 1R, no target, 1R trailing stop once +1R` | GEOM |
| Stop | `1.0R above entry` | bracket stop |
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
| `261026-08` | generated 2026-10-26, spec #08 of that run |
| `RSIslopege19` | RSI(14) change over 3 bars (frame column) >= 19 |
| `Ret5mge0p063` | 1-bar (5 min) return % >= 0.063 |
| `DayRngVsPrevge1p2` | today's range so far / prior day's range >= 1.2 |
| `OPEN` | time window 09:50-10:30 ET |
| `SPYup` | SPY's move since its open (%) is above 0 |
| `holdtr` | stop 1R, no target, 1R trailing stop once +1R, flat 15:55 |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261026-08-rsislope-hi-open-short.py` (parsed as: conds)
- module's own layer notes: day_vs_prev_range >= 1.2; ret1 >= 0.063; rsiSlope >= 19; spy_fo > 0; window 950-1030

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `50000000`
- `window` = `[950, 1030]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `holdtr`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.day_vs_prev_range` = `1.2`
- `cond.ret1` = `0.063`
- `cond.rsiSlope` = `19.0`
- `cond.spy_fo` = `0.0`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $50M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `09:50-10:30 ET` | - |
| P7 | TIMER | Module's own window | `09:50-10:30 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | today's range so far / prior day's range | `day_vs_prev_range >= 1.2` | - |
| P11 | SENSORS | 1-bar (5 min) return % | `ret1 >= 0.063` | - |
| P12 | SENSORS | RSI(14) change over 3 bars | `rsiSlope >= 19` | - |
| P13 | GATES | SPY's move since its open (%) | `spy_fo > 0` | - |
| P14 | GATES | Market context columns | `spy_fo` | - |
| P15 | GATES | Open lots per setup | `100` | - |
| P16 | GATES | Lots per symbol | `3 (same side)` | - |
| P17 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P18 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P19 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P20 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P21 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P22 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P23 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P24 | ENTRY | Max position | `10% of equity` | - |
| P25 | EXHAUST | Stop | `1.0R above entry` | - |
| P26 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P27 | EXHAUST | Scale-out | `none` | - |
| P28 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
