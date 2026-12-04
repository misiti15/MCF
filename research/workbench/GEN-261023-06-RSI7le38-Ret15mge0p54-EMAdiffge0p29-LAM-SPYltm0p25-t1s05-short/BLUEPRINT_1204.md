# Workbench blueprint: Generated: Late-AM Pop Fade (SPY down)

`GEN-261023-06-RSI7le38-Ret15mge0p54-EMAdiffge0p29-LAM-SPYltm0p25-t1s05-short` - short - built 2026-12-04

> Short on the first 5-minute bar closing 10:30-12:00 ET where SPY's move since its open (%) is below -0.25; RSI(7) on in-day 5-min closes <= 38; 3-bar (15 min) return % >= 0.54; EMA9 vs EMA21 % (frame column) >= 0.29 (stocks with 20-day average dollar volume >= $150M). Exit target +1R / stop 0.5R, R = 0.25 x daily ATR. Machine-generated for exploration; not a tested edge.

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
| Entry window (5-min bar close) | `10:30-12:00 ET` | window: [1030, 1200] |
| Module's own window | `10:30-12:00 ET` | WINDOW constant |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| EMA9 vs EMA21 % | `emaDiff >= 0.29` | cond.emaDiff |
| 3-bar (15 min) return % | `ret3 >= 0.54` | cond.ret3 |
| RSI(7) on in-day 5-min closes | `rsi7 <= 38` | cond.rsi7 |
| SPY's move since its open (%) | `spy_fo < -0.25` | cond.spy_fo |
| Market context columns | `spy_fo` | context |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s05: target +1R / stop 0.5R` | GEOM |
| Stop | `0.5R above entry` | bracket stop |
| Target | `+1.0R` | bracket target |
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
| `261023-06` | generated 2026-10-23, spec #06 of that run |
| `RSI7le38` | RSI(7) on in-day 5-min closes <= 38 |
| `Ret15mge0p54` | 3-bar (15 min) return % >= 0.54 |
| `EMAdiffge0p29` | EMA9 vs EMA21 % (frame column) >= 0.29 |
| `LAM` | time window 10:30-12:00 ET |
| `SPYltm0p25` | SPY's move since its open (%) is below -0.25 |
| `t1s05` | target +1R / stop 0.5R |
| `short` | side short |

## MODULE

- file: `research/generator/modules/GEN-261023-06-rsi7-lo-lam-short.py` (parsed as: conds)
- module's own layer notes: emaDiff >= 0.29; ret3 >= 0.54; rsi7 <= 38; spy_fo < -0.25; window 1030-1200

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `context` = `['spy_fo']`
- `min_adv` = `150000000`
- `window` = `[1030, 1200]`
- `refire` = `False`
- `scale_out_r` = `None`
- `refire_cooldown` = `1`
- `geom` = `t1s05`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.emaDiff` = `0.29`
- `cond.ret3` = `0.54`
- `cond.rsi7` = `38.0`
- `cond.spy_fo` = `-0.25`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Setup liquidity floor (20d avg $ vol) | `>= $150M` | - |
| P3 | INTAKE | Price floor | `>= $5.0` | - |
| P4 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `10:30-12:00 ET` | - |
| P7 | TIMER | Module's own window | `10:30-12:00 ET` | - |
| P8 | TIMER | No entries before | `09:50 ET` | - |
| P9 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P10 | SENSORS | EMA9 vs EMA21 % | `emaDiff >= 0.29` | - |
| P11 | SENSORS | 3-bar (15 min) return % | `ret3 >= 0.54` | - |
| P12 | SENSORS | RSI(7) on in-day 5-min closes | `rsi7 <= 38` | - |
| P13 | GATES | SPY's move since its open (%) | `spy_fo < -0.25` | - |
| P14 | GATES | Market context columns | `spy_fo` | - |
| P15 | GATES | Open lots per setup | `100` | - |
| P16 | GATES | Lots per symbol | `3 (same side)` | - |
| P17 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P18 | GATES | Account daily stop / halt | `-20R` | - |
| P19 | GATES | Cost filter | `skip if stop costs > 0.15R` | - |
| P20 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P21 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P22 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P23 | ENTRY | Size per trade | `min(0.125% equity at risk, slot ~$500)` | - |
| P24 | ENTRY | Max position | `10% of equity` | - |
| P25 | EXHAUST | Stop | `0.5R above entry` | - |
| P26 | EXHAUST | Target | `+1.0R` | - |
| P27 | EXHAUST | Scale-out | `none` | - |
| P28 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
