# Workbench blueprint: Gap-Down Bounce-off-Low Fade (all day)

`L3-gap-slope-lowdist-FD` - short - built 2026-12-04

> 09:50-15:00: a stock that gapped down 2.7%+ with its 20-bar average turning up has bounced 0.8-1.0 daily ATR off its low; short the bounce. Full-day version of L3-gap-slope-lowdist.

## WHICH STOCKS

| Part | Exact value | Source / note |
|---|---|---|
| Liquidity floor (20-day avg $ volume) | `none (0)` | setup min_adv; 0 = account universe floor only |
| Account universe | `ADV >= $5M core, ATR >= 1.0%` | extended tier $1M with rvol >= 3.0x |
| Price floor | `>= $5.0` | costs.min_price |
| Earnings blackout | `4 trading days either side` | universe |
| Partnerships (PTP) | `excluded` | 10% withholding on sales |
| Pre-filter | `gap at the open <= -2.66%` | prefilter: gap_le:-2.6573517322540283 |
| Short borrow | `shortable + easy to borrow only` | broker flags |

## WHEN

| Part | Exact value | Source / note |
|---|---|---|
| Entry window (5-min bar close) | `09:50-15:00 ET` | window: [950, 1500] |
| No entries before | `09:50 ET` | live.no_entry_before |
| Flat by | `15:55 ET` | half days: close - 5 min |
| Refire | `first qualifying bar per symbol-day` | refire: false |

## ENTRY TRIGGER

| Part | Exact value | Source / note |
|---|---|---|
| Side | `SHORT` | SIDE |
| open vs prior close % | `gap <= -2.6574` | cond.gap |
| SMA20 slope over 5 bars % | `sma20_slope_pct > 0.3724` | cond.sma20_slope_pct |
| close - low of day in ATRs | `dist_lod_atr > 0.7817` | cond.dist_lod_atr |
| close - low of day in ATRs | `dist_lod_atr <= 0.9765` | cond.dist_lod_atr#2 |
| Order | `enter at the close of the signal bar` | lab outcome model |

## RISK & EXIT

| Part | Exact value | Source / note |
|---|---|---|
| 1R (risk unit) | `0.25 x daily ATR` | r_atr_frac |
| Exit geometry | `t1s1: target +1R / stop 1R` | GEOM |
| Stop | `1.0R above entry` | bracket stop |
| Target | `+1.0R` | bracket target |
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

## MODULE

- file: `research/bdi/fullday/L3-gap-slope-lowdist-FD.py` (parsed as: mask)
- module's own layer notes: gap <= -2.657 (V1); 0.3724 < sma20_slope_pct (D10); 0.7817 < dist_lod_atr <= 0.9765 (V19); full day: bar close 09:50-15:00 ET (YAML window [950, 1500])

## WORKBENCH PARAMETERS (for `python -m mcf.research.workbench spawn`)

- `min_adv` = `0`
- `window` = `[950, 1500]`
- `prefilter` = `gap_le:-2.6573517322540283`
- `scale_out_r` = `None`
- `refire` = `False`
- `refire_cooldown` = `1`
- `geom` = `t1s1`
- `r_atr_frac` = `0.25`
- `max_lots_per_symbol` = `None`
- `spy_exit_pct` = `None`
- `cond.gap` = `-2.6573517322540283`
- `cond.sma20_slope_pct` = `0.37244729995727527`
- `cond.dist_lod_atr` = `0.7816761255264282`
- `cond.dist_lod_atr#2` = `0.9764953255653381`

## ENGINE VIEW (numbered parts)

| Part | Stage | Component | Exact value | Binding share |
|---|---|---|---|---|
| P1 | INTAKE | Account universe | `ADV >= $5M core, ATR >= 1.0%` | - |
| P2 | INTAKE | Price floor | `>= $5.0` | - |
| P3 | INTAKE | Earnings blackout | `4 trading days either side` | - |
| P4 | INTAKE | Pre-filter (fixed at the open) | `gap at the open <= -2.66%` | - |
| P5 | INTAKE | Short borrow | `shortable + easy to borrow` | - |
| P6 | TIMER | Entry window (5-min bar close) | `09:50-15:00 ET` | - |
| P7 | TIMER | No entries before | `09:50 ET` | - |
| P8 | TIMER | Refire | `first qualifying bar per symbol-day` | - |
| P9 | SENSORS | open vs prior close % | `gap <= -2.6574` | - |
| P10 | SENSORS | SMA20 slope over 5 bars % | `sma20_slope_pct > 0.3724` | - |
| P11 | SENSORS | close - low of day in ATRs | `dist_lod_atr > 0.7817` | - |
| P12 | SENSORS | close - low of day in ATRs | `dist_lod_atr <= 0.9765` | - |
| P13 | GATES | Open lots per setup | `75` | - |
| P14 | GATES | Lots per symbol | `3 (same side)` | - |
| P15 | GATES | Per-setup daily latch | `stops at -2R net` | - |
| P16 | GATES | Account daily stop / halt | `-120R` | - |
| P17 | GATES | Quote & spread checks | `spread <= 30 bps and <= 0.25 of stop; <= 10% of 1-min volume` | - |
| P18 | ENTRY | Side + order | `SHORT at market, signal-bar close` | - |
| P19 | ENTRY | 1R (risk unit) | `0.25 x daily ATR` | - |
| P20 | ENTRY | Size per trade | `min(0.25% equity at risk, slot ~$533)` | - |
| P21 | ENTRY | Max position | `10% of equity` | - |
| P22 | EXHAUST | Stop | `1.0R above entry` | - |
| P23 | EXHAUST | Target | `+1.0R` | - |
| P24 | EXHAUST | Scale-out | `none` | - |
| P25 | EXHAUST | Time exit | `flat at 15:55 ET` | - |

Observation only: the original setup is never edited. Educational only — not financial advice.
