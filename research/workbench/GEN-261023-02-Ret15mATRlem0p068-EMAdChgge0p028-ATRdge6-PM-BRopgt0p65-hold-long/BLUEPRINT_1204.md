# Workbench blueprint: Generated: PM Volatile Dip Buy (strong mkt)

`GEN-261023-02-Ret15mATRlem0p068-EMAdChgge0p028-ATRdge6-PM-BRopgt0p65-hold-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 13:00-15:00 ET where the share of stocks above their open is above 0.65; 15-min change in daily ATRs <= -0.068; emaDiff change over 3 bars >= 0.028; daily ATR % of price >= 6 (stocks with 20-day average dollar volume >= $50M). Exit stop 1R, no target, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $50M` | setup min_adv |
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
| daily ATR % of price | `atr_d_pct >= 6` | cond.atr_d_pct |
| share of stocks above their open | `breadth_open > 0.65` | cond.breadth_open |
| emaDiff change over 3 bars | `emaDiff_chg3 >= 0.028` | cond.emaDiff_chg3 |
| 15-min change in daily ATRs | `ret3_atr <= -0.068` | cond.ret3_atr |
| Market context columns | `breadth_open` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `hold: stop 1R, no target, flat at the close` | GEOM |
| Stop | `1.0R below entry` | bracket stop |
| Target | `none (stop / trail / flat)` | bracket target |
| Scale-out | `none` | scale_out_r: null |
| Time exit | `flat at 15:55 ET` | session.flatten_by |

## LIMITS

| Part | Exact value | Source / note |
|---|---|---|
| Open lots per setup | `100` | max_positions_per_strategy |
| Per-setup daily latch | `stops at -2R net` | max_setup_daily_loss_r |
| Account daily stop | `-20R` | max_daily_loss_r |
| Lots per symbol | `3 (same side)` | same_setup_reentry: True |
| Cost filter | `skip if stop costs > 0.15R` | max_stop_cost_r |
| Spread / size checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | live |

## ACCOUNT & SIZING

| Part | Exact value | Source / note |
|---|---|---|
| Runs in | `Setup Generator` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261023-02` | generated 2026-10-23, spec #02 of that run |
| `Ret15mATRlem0p068` | 15-min change in daily ATRs <= -0.068 |
| `EMAdChgge0p028` | emaDiff change over 3 bars >= 0.028 |
| `ATRdge6` | daily ATR % of price >= 6 |
| `PM` | time window 13:00-15:00 ET |
| `BRopgt0p65` | the share of stocks above their open is above 0.65 |
| `hold` | stop 1R, no target, flat 15:55 |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261023-02-ret15matr-lo-pm-long.py` (parsed as: conds)
- module's own layer notes: atr_d_pct >= 6; breadth_open > 0.65; emaDiff_chg3 >= 0.028; ret3_atr <= -0.068; window 1300-1500

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['breadth_open']`
- `min_adv` = `50000000`
- `window` = `[1300, 1500]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `hold`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.atr_d_pct` = `6.0`
- `cond.breadth_open` = `0.65`
- `cond.emaDiff_chg3` = `0.028`
- `cond.ret3_atr` = `-0.068`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $50M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `13:00-15:00 ET` | - |
| P6 | TIMER | Module's own window | `13:00-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | daily ATR % of price | `atr_d_pct >= 6` | - |
| P10 | SENSORS | emaDiff change over 3 bars | `emaDiff_chg3 >= 0.028` | - |
| P11 | SENSORS | 15-min change in daily ATRs | `ret3_atr <= -0.068` | - |
| P12 | GATES | share of stocks above their open | `breadth_open > 0.65` | - |
| P13 | GATES | Market context columns | `breadth_open` | - |
| P14 | GATES | Open lots per setup | `100` | - |
| P15 | GATES | Lots per symbol | `3 (same side)` | - |
| P16 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P17 | GATES | Account daily stop / halt | `-20R` | - |
| P18 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P19 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P20 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P21 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P22 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P23 | ENTRY | Max position | `10% of equity` | - |
| P24 | EXHAUST | Stop | `1.0R below entry` | - |
| P25 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P26 | EXHAUST | Scale-out | `none` | - |
| P27 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
