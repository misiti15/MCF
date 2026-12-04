# Workbench blueprint: Prior-Day-High Break Fade (all day)

`ST5-pdbrkup-short-mid-t05s1-FD` - short - built 2026-12-04

> 09:50-15:00: close crosses above the prior-day high while the stock is down more than 3% from the open and above its 50-bar average; short the break. Full-day version of ST5-pdbrkup-short-mid-t05s1.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `>= $95M` | setup min_adv |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Short borrow | `shortable + easy to borrow only` | broker flags |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `09:50-15:00 ET` | window: [950, 1500] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `every qualifying bar, cooldown 3 bar(s)` | refire: true |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| close crosses above the prior-day high | `pdbrk up` | cond.trigger |
| stock down > 3.0% from the open | `fo_with 3` | cond.fo_with |
| close above the 5-min SMA50 | `sma50_against on` | cond.sma50_against |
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
| Runs in | `Testing C` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## MODULE

- file: `research/bdi/fullday/ST5-pdbrkup-short-mid-t05s1-FD.py` (parsed as: stack)
- module's own layer notes: close crosses above the prior-day high; stock down > 3.0% from the open; close above the 5-min SMA50; full day: bar close 09:50-15:00 ET (YAML window [950, 1500])

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `refire` = `True`
- `refire_cooldown` = `3`
- `min_adv` = `95000000`
- `window` = `[950, 1500]`
- `scale_out_r` = `None`
- `geom` = `t05s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.trigger` = `['pdbrk', 'up', None]`
- `cond.fo_with` = `3.0`
- `cond.sma50_against` = `None`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $95M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `09:50-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `every qualifying bar, cooldown 3 bar(s)` | - |
| P9 | SENSORS | Trigger: close crosses above the prior-day high | `pdbrk up` | - |
| P10 | SENSORS | stock down > 3.0% from the open | `fromOpen < -3` | - |
| P11 | SENSORS | close above the 5-min SMA50 | `sma50_dist_pct > 0` | - |
| P12 | GATES | Open lots per setup | `100` | - |
| P13 | GATES | Lots per symbol | `3 (same side)` | - |
| P14 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P15 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P16 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P17 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P18 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P19 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P20 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P21 | ENTRY | Max position | `10% of equity` | - |
| P22 | EXHAUST | Stop | `1.0R above entry` | - |
| P23 | EXHAUST | Target | `+0.5R` | - |
| P24 | EXHAUST | Scale-out | `none` | - |
| P25 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
