# Workbench blueprint: Gap-Down Bounce Rejection Short (10% gap)

`CWT09-gapdn-bounce-g10-lowerhalf-short` - short - built 2026-12-04

> 10:30-15:00: a stock that gapped down 10%+ (no earnings within 4 days) traded back above VWAP during 09:35-10:30; a bounce bar reaches VWAP or the 09:30-10:00 high and closes in its lower half; short, stop at the 09:30-10:30 high, hold to 15:55.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $1M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Short borrow | `shortable + easy to borrow only` | broker flags |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `10:30-15:00 ET` | window: [1030, 1500] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| Module rule (as described) | `A7 gap<=-10 E=out T2 S guest` | LAYERS |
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
| Runs in | `Testing A` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/bdi/cwt/live/CWT09-gapdn-bounce-g10-lowerhalf-short.py` (parsed as: mask)
- module's own layer notes: A7 gap<=-10 E=out T2 S guest

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `1000000`
- `window` = `[1030, 1500]`
- `scale_out_r` = `None`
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
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $1M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `10:30-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Module rule (as described) | `A7 gap<=-10 E=out T2 S guest` | - |
| P10 | GATES | Open lots per setup | `100` | - |
| P11 | GATES | Lots per symbol | `3 (same side)` | - |
| P12 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P13 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P14 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P15 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P16 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P17 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P18 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P19 | ENTRY | Max position | `10% of equity` | - |
| P20 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P21 | EXHAUST | Scale-out | `none` | - |
| P22 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
