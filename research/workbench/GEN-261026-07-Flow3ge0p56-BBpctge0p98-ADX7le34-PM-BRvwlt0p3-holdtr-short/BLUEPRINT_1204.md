# Workbench blueprint: Generated: PM Upper-Band Fade (weak mkt)

`GEN-261026-07-Flow3ge0p56-BBpctge0p98-ADX7le34-PM-BRvwlt0p3-holdtr-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 13:00-15:00 ET where the share of stocks above their VWAP is below 0.3; signed volume share, 3 bars (frame column) >= 0.56; Bollinger %B (12 bars, 2 sd, in-day) >= 0.98; ADX(7), in-day <= 34 (stocks with 20-day average dollar volume >= $150M). Exit stop 1R, no target, 1R trailing stop once +1R, flat 15:55, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `13:00-15:00 ET` | window: [1300, 1500] |
| Module's own window | `13:00-15:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| ADX(7), in-day | `adx7 <= 34` | cond.adx7 |
| Bollinger %B (12 bars, 2 sd, in-day) | `bb_pctb12 >= 0.98` | cond.bb_pctb12 |
| share of stocks above their VWAP | `breadth < 0.3` | cond.breadth |
| signed volume share, 3 bars | `flow3 >= 0.56` | cond.flow3 |
| Market context columns | `breadth` | context |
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
| Runs in | `Testing A` | configs now |
| Size per trade | `min(0.125% equity at risk, slot ~$500)` | 400 slots x 2.0 BP |
| Max position | `10% of equity` | max_position_notional_pct |

## RECORD

| Part | Exact value | Source / note |
|---|---|---|
| Live record | `no closed live trades yet` | journals run_id=1 |

## NAME CODE (Setup Generator id)

| Token | Meaning |
|---|---|
| `261026-07` | generated 2026-10-26, spec #07 of that run |
| `Flow3ge0p56` | signed volume share, 3 bars (frame column) >= 0.56 |
| `BBpctge0p98` | Bollinger %B (12 bars, 2 sd, in-day) >= 0.98 |
| `ADX7le34` | ADX(7), in-day <= 34 |
| `PM` | time window 13:00-15:00 ET |
| `BRvwlt0p3` | the share of stocks above their VWAP is below 0.3 |
| `holdtr` | stop 1R, no target, 1R trailing stop once +1R, flat 15:55 |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261026-07-flow3-hi-pm-short.py` (parsed as: conds)
- module's own layer notes: adx7 <= 34; bb_pctb12 >= 0.98; breadth < 0.3; flow3 >= 0.56; window 1300-1500

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['breadth']`
- `min_adv` = `150000000`
- `window` = `[1300, 1500]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `holdtr`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.adx7` = `34.0`
- `cond.bb_pctb12` = `0.98`
- `cond.breadth` = `0.3`
- `cond.flow3` = `0.56`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $150M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `13:00-15:00 ET` | - |
| P7 | TIMER | Module's own window | `13:00-15:00 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | ADX(7), in-day | `adx7 <= 34` | - |
| P11 | SENSORS | Bollinger %B (12 bars, 2 sd, in-day) | `bb_pctb12 >= 0.98` | - |
| P12 | SENSORS | signed volume share, 3 bars | `flow3 >= 0.56` | - |
| P13 | GATES | share of stocks above their VWAP | `breadth < 0.3` | - |
| P14 | GATES | Market context columns | `breadth` | - |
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
