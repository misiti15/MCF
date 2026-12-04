# Workbench blueprint: Generated: Morning Failed-Break Buy (wild)

`GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 09:50-11:00 ET where SPY's move since its open (%) is below 0; closed above the OR high earlier today, now back below = 1; daily ATR % of price >= 7.9; efficiency ratio over 6 bars (net move / path) >= 0.55 (stocks with 20-day average dollar volume >= $20M). Exit stop 1R, no target, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `09:50-11:00 ET` | window: [950, 1100] |
| Module's own window | `09:50-11:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| daily ATR % of price | `atr_d_pct >= 7.9` | cond.atr_d_pct |
| efficiency ratio over 6 bars (net move / path) | `eff6 >= 0.55` | cond.eff6 |
| closed above the OR high earlier today, now back below | `orb_fail_up == 1` | cond.orb_fail_up |
| SPY's move since its open (%) | `spy_fo < 0` | cond.spy_fo |
| Market context columns | `spy_fo` | context |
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
| `261022-01` | generated 2026-10-22, spec #01 of that run |
| `ORBfailUp` | closed above the OR high earlier today, now back below = 1 |
| `ATRdge7p9` | daily ATR % of price >= 7.9 |
| `Eff6ge0p55` | efficiency ratio over 6 bars (net move / path) >= 0.55 |
| `AM` | time window 09:50-11:00 ET |
| `SPYdn` | SPY's move since its open (%) is below 0 |
| `hold` | stop 1R, no target, flat 15:55 |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261022-01-orbfailup-am-long.py` (parsed as: conds)
- module's own layer notes: atr_d_pct >= 7.9; eff6 >= 0.55; orb_fail_up == 1; spy_fo < 0; window 950-1100

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `20000000`
- `window` = `[950, 1100]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `hold`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.atr_d_pct` = `7.9`
- `cond.eff6` = `0.55`
- `cond.orb_fail_up` = `1.0`
- `cond.spy_fo` = `0.0`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `09:50-11:00 ET` | - |
| P6 | TIMER | Module's own window | `09:50-11:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | daily ATR % of price | `atr_d_pct >= 7.9` | - |
| P10 | SENSORS | efficiency ratio over 6 bars (net move / path) | `eff6 >= 0.55` | - |
| P11 | SENSORS | closed above the OR high earlier today, now back below | `orb_fail_up == 1` | - |
| P12 | GATES | SPY's move since its open (%) | `spy_fo < 0` | - |
| P13 | GATES | Market context columns | `spy_fo` | - |
| P14 | GATES | Open lots per setup | `75` | - |
| P15 | GATES | Lots per symbol | `3 (same side)` | - |
| P16 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P17 | GATES | Account daily stop / halt | `-120R` | - |
| P18 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P19 | ENTRY | Side + order | `LONG at market, signal-bar close` | - |
| P20 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P21 | ENTRY | Size per trade | `min(0.25% equity at risk, slot ~$533)` | - |
| P22 | ENTRY | Max position | `10% of equity` | - |
| P23 | EXHAUST | Stop | `1.0R below entry` | - |
| P24 | EXHAUST | Target | `none (stop / trail / flat)` | - |
| P25 | EXHAUST | Scale-out | `none` | - |
| P26 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
