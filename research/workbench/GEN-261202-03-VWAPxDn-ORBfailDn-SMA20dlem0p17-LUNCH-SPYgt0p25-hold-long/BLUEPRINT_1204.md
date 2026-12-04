# Workbench blueprint: Generated: VWAPxDn, ORBfailDn LUNCH long (SPYgt0p25, hold)

`GEN-261202-03-VWAPxDn-ORBfailDn-SMA20dlem0p17-LUNCH-SPYgt0p25-hold-long` - long - built 2026-12-04

> Buy on the first 5-minute bar closing 11:30-14:00 ET where SPY's move since its open (%) is above 0.25; VWAP reclaim/loss over 3 bars (frame column) = -1; closed below the OR low earlier today, now back above = 1; close vs 5-min SMA20 % (frame column) <= -0.17 (stocks with 20-day average dollar volume >= $20M). Exit stop 1R, no target, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `11:30-14:00 ET` | window: [1130, 1400] |
| Module's own window | `11:30-14:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `LONG` | SIDE |
| closed below the OR low earlier today, now back above | `orb_fail_dn == 1` | cond.orb_fail_dn |
| close vs 5-min SMA20 % | `sma20_dist_pct <= -0.17` | cond.sma20_dist_pct |
| SPY's move since its open (%) | `spy_fo > 0.25` | cond.spy_fo |
| VWAP reclaim/loss over 3 bars | `vwapReclaim == -1` | cond.vwapReclaim |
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
| `261202-03` | generated 2026-12-02, spec #03 of that run |
| `VWAPxDn` | VWAP reclaim/loss over 3 bars (frame column) = -1 |
| `ORBfailDn` | closed below the OR low earlier today, now back above = 1 |
| `SMA20dlem0p17` | close vs 5-min SMA20 % (frame column) <= -0.17 |
| `LUNCH` | time window 11:30-14:00 ET |
| `SPYgt0p25` | SPY's move since its open (%) is above 0.25 |
| `hold` | stop 1R, no target, flat 15:55 |
| `long` | side long |

## MODULE

- file: `research/generator/modules/GEN-261202-03-vwapx-lunch-long.py` (parsed as: conds)
- module's own layer notes: orb_fail_dn == 1; sma20_dist_pct <= -0.17; spy_fo > 0.25; vwapReclaim == -1; window 1130-1400

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `20000000`
- `window` = `[1130, 1400]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `hold`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.orb_fail_dn` = `1.0`
- `cond.sma20_dist_pct` = `-0.17`
- `cond.spy_fo` = `0.25`
- `cond.vwapReclaim` = `-1.0`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $20M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | TIMER | Entry window (5-min bar close) | `11:30-14:00 ET` | - |
| P6 | TIMER | Module's own window | `11:30-14:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | closed below the OR low earlier today, now back above | `orb_fail_dn == 1` | - |
| P10 | SENSORS | close vs 5-min SMA20 % | `sma20_dist_pct <= -0.17` | - |
| P11 | SENSORS | VWAP reclaim/loss over 3 bars | `vwapReclaim == -1` | - |
| P12 | GATES | SPY's move since its open (%) | `spy_fo > 0.25` | - |
| P13 | GATES | Market context columns | `spy_fo` | - |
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
