# Workbench blueprint: Generated: Morning Weak-Bounce Short (quiet)

`GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 09:50-11:00 ET where SPY's move since its open (%) is above 0.25; emaDiff change over 3 bars <= -0.094; signed volume share, 3 bars (frame column) >= 1; mean volumeRatio since 09:50 (rvol proxy) <= 0.59 (stocks with 20-day average dollar volume >= $20M). Exit stop 1R, no target, 1R trailing stop once +1R, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `09:50-11:00 ET` | window: [950, 1100] |
| Module's own window | `09:50-11:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| emaDiff change over 3 bars | `emaDiff_chg3 <= -0.094` | cond.emaDiff_chg3 |
| signed volume share, 3 bars | `flow3 >= 1` | cond.flow3 |
| mean volumeRatio since 09:50 (rvol proxy) | `rvol_day <= 0.59` | cond.rvol_day |
| SPY's move since its open (%) | `spy_fo > 0.25` | cond.spy_fo |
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
| `261022-08` | generated 2026-10-22, spec #08 of that run |
| `EMAdChglem0p094` | emaDiff change over 3 bars <= -0.094 |
| `Flow3ge1` | signed volume share, 3 bars (frame column) >= 1 |
| `RVolDayle0p59` | mean volumeRatio since 09:50 (rvol proxy) <= 0.59 |
| `AM` | time window 09:50-11:00 ET |
| `SPYgt0p25` | SPY's move since its open (%) is above 0.25 |
| `holdtr` | stop 1R, no target, 1R trailing stop once +1R, flat 15:55 |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261022-08-emadchg-lo-am-short.py` (parsed as: conds)
- module's own layer notes: emaDiff_chg3 <= -0.094; flow3 >= 1; rvol_day <= 0.59; spy_fo > 0.25; window 950-1100

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `20000000`
- `window` = `[950, 1100]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `holdtr`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.emaDiff_chg3` = `-0.094`
- `cond.flow3` = `1.0`
- `cond.rvol_day` = `0.59`
- `cond.spy_fo` = `0.25`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `09:50-11:00 ET` | - |
| P7 | TIMER | Module's own window | `09:50-11:00 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | emaDiff change over 3 bars | `emaDiff_chg3 <= -0.094` | - |
| P11 | SENSORS | signed volume share, 3 bars | `flow3 >= 1` | - |
| P12 | SENSORS | mean volumeRatio since 09:50 (rvol proxy) | `rvol_day <= 0.59` | - |
| P13 | GATES | SPY's move since its open (%) | `spy_fo > 0.25` | - |
| P14 | GATES | Market context columns | `spy_fo` | - |
| P15 | GATES | Open lots per setup | `75` | - |
| P16 | GATES | Lots per symbol | `3 (same side)` | - |
| P17 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P18 | GATES | Account daily stop / halt | `-120R` | - |
| P19 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P20 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P21 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P22 | ENTRY | Size per trade | `min(0.25% equity at risk, slot ~$533)` | - |
| P23 | ENTRY | Max position | `10% of equity` | - |
| P24 | EXHAUST | Stop | `1.0R above entry` | - |
| P25 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P26 | EXHAUST | Scale-out | `none` | - |
| P27 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
