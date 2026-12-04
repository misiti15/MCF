# Workbench blueprint: Gap-Down Pop Fade, Heavy Selling (all day) — WB4: up-day entry cut + SPY exit 0.30%

`RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` - short - built 2026-12-04

> 10:30-15:00: stock gapped down, bearish heat <= -20, heavy net selling, RSI(5) pops above 80, daily ATR >= 1.6% of price; no new entries after 12:00 while SPY is more than 0.15% above its 09:50 close; short the pop and close at market once SPY is up 0.30% since entry.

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
| Entry window (5-min bar close) | `10:30-15:00 ET` | window: [1030, 1500] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| Module rule (as described) | `MarcoFlow heat <= -20 (bearish)` | LAYERS |
| Module rule (as described) | `buyPressure < -0.35 (heavy net selling, 19 bars)` | LAYERS |
| Module rule (as described) | `RSI(5) > 80` | LAYERS |
| Module rule (as described) | `gapped down at the open` | LAYERS |
| Module rule (as described) | `full day: bar close 09:50-15:00 ET (YAML window [950, 1500])` | LAYERS |
| Module rule (as described) | `WB3: window 10:30-15:00 (YAML window [1030, 1500])` | LAYERS |
| Module rule (as described) | `WB4 up-day gate: no entries after 12:00 while SPY is > +0.15% above the 09:50 bar close` | LAYERS |
| Module rule (as described) | `WB4 exit: close once SPY is up +0.30% since entry (config spy_exit_pct: 0.30)` | LAYERS |
| Module rule (as described) | `WB3 intake: daily ATR >= 1.6% of price (1R >= 0.40% of price)` | LAYERS |
| Market context columns | `spy_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s1: target +1R / stop 1R` | GEOM |
| Stop | `1.0R above entry` | bracket stop |
| Target | `+1.0R` | bracket target |
| Scale-out | `none` | scale_out_r: null |
| SPY exit | `close at market once SPY is up 0.3% since entry` | spy_exit_pct |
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

- file: `research/workbench/RW3-gapdn-rsi5pop-flowsell-short-FD/modules/RW3-gapdn-rsi5pop-flowsell-short-FD-WB4.py` (parsed as: mask)
- module's own layer notes: MarcoFlow heat <= -20 (bearish); buyPressure < -0.35 (heavy net selling, 19 bars); RSI(5) > 80; gapped down at the open; full day: bar close 09:50-15:00 ET (YAML window [950, 1500]); WB3: window 10:30-15:00 (YAML window [1030, 1500]); WB4 up-day gate: no entries after 12:00 while SPY is > +0.15% above the 09:50 bar close; WB4 exit: close once SPY is up +0.30% since entry (config spy_exit_pct: 0.30); WB3 intake: daily ATR >= 1.6% of price (1R >= 0.40% of price)

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `95000000`
- `window` = `[1030, 1500]`
- `context` = `['spy_fo']`
- `scale_out_r` = `None`
- `spy_exit_pct` = `0.3`
- `refire` = `False`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $95M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `10:30-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | Module rule (as described) | `MarcoFlow heat <= -20 (bearish)` | - |
| P10 | SENSORS | Module rule (as described) | `buyPressure < -0.35 (heavy net selling, 19 bars)` | - |
| P11 | SENSORS | Module rule (as described) | `RSI(5) > 80` | - |
| P12 | SENSORS | Module rule (as described) | `gapped down at the open` | - |
| P13 | SENSORS | Module rule (as described) | `full day: bar close 09:50-15:00 ET (YAML window [950, 1500])` | - |
| P14 | SENSORS | Module rule (as described) | `WB3: window 10:30-15:00 (YAML window [1030, 1500])` | - |
| P15 | SENSORS | Module rule (as described) | `WB4 up-day gate: no entries after 12:00 while SPY is > +0.15% above the 09:50 bar close` | - |
| P16 | SENSORS | Module rule (as described) | `WB4 exit: close once SPY is up +0.30% since entry (config spy_exit_pct: 0.30)` | - |
| P17 | SENSORS | Module rule (as described) | `WB3 intake: daily ATR >= 1.6% of price (1R >= 0.40% of price)` | - |
| P18 | GATES | Market context columns | `spy_fo` | - |
| P19 | GATES | Open lots per setup | `100` | - |
| P20 | GATES | Lots per symbol | `3 (same side)` | - |
| P21 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P22 | GATES | Account daily stop / halt | `off; backstop -2.5R x setups (closed + open)` | - |
| P23 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P24 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P25 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P26 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P27 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P28 | ENTRY | Max position | `10% of equity` | - |
| P29 | EXHAUST | Stop | `1.0R above entry` | - |
| P30 | EXHAUST | Target | `+1.0R` | - |
| P31 | EXHAUST | Scale-out | `none` | - |
| P32 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
