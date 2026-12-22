# SETUPS — 84 intraday setups (outsider study, 2026-12-22)

Educational only — not financial advice.

Rounds: **1** = 51 setups designed first (time-of-day, ORB, VWAP, gaps, cross-section, lead-lag, calendar, technical);
**2** = 21 setups built from the outside-source scout results; **3** = 12 'large-move event' setups after rounds 1–2 showed
costs eat small edges (t07/t10/t12 designed after s51's check result — not independent). All rules were pre-registered
(PREREG.md) before scoring. Times are ET; minute m = minutes after 09:30. Entries are at the next 1-min bar's OPEN after the
signal bar closes. Default universe for stock setups: 159 fixed names (see PREREG) filtered to prior close >= $5 and
20-day average dollar volume >= $20M ('liquid'). ATR = 14-day ATR from RTH bars, known at the open. relvol = cumulative
volume so far / its 20-day average at the same minute. Costs in every number (PREREG.md). Results: FIT 2021-01..2024-10,
CHECK 2025-03..2026-12 (scored once). bp = basis points of price per trade after costs.

## Overview (sorted by check-period day-clustered t)

| # | Setup | Round | Family | Side | Configs | Check trades | Check avg bp | Check avg R | Win % | Day t | w/o best day bp | Best-day share | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `r09_vwap_side_flip` Vwap side flip | 2 | VWAP / trend | both | 2 | 4078 | -3.7 | -0.058 | 25 | 4.32 | -4.1 | n/a (total<=0) | FAIL (fit<=0) |
| 2 | `s35_turn_of_month` Turn of month | 1 | calendar | long | 1 | 264 | 14.7 | 0.123 | 55 | 1.89 | 12.2 | 0.18 | FAIL (fit<=0) |
| 3 | `s51_earnings_gap_drift` Earnings gap drift | 1 | events / gaps | both | 2 | 39 | 154.0 | 0.203 | 62 | 1.45 | 72.0 | 0.54 | PROMISING |
| 4 | `s46_ema_pullback_inplay` Ema pullback inplay | 1 | technical / trend | both | 2 | 1621 | -5.0 | -0.028 | 43 | 1.40 | -6.2 | n/a (total<=0) | FAIL (fit<=0) |
| 5 | `s37_pre_holiday` Pre holiday | 1 | calendar | long | 1 | 48 | 34.5 | 0.225 | 58 | 1.28 | 13.8 | 0.63 | PROMISING |
| 6 | `r04_vol_etp_close` Vol etp close | 2 | volatility ETF | both | 2 | 49 | 23.7 | 0.126 | 57 | 1.15 | 13.7 | 0.44 | FAIL (fit<=0) |
| 7 | `s27_vxx_spike_fade` Vxx spike fade | 1 | volatility ETF | short | 2 | 28 | 107.2 | 7.168 | 32 | 0.97 | 16.8 | 0.85 | TOO FEW |
| 8 | `t12_event_gap_long_only` Event gap long only | 3 | events / gaps | long | 2 | 53 | 61.6 | 0.025 | 51 | 0.94 | -6.7 | >1 | FAIL (derived after check) |
| 9 | `s16_vwap_trend_pullback` Vwap trend pullback | 1 | VWAP / trend | both | 2 | 1063 | 2.9 | -0.032 | 43 | 0.91 | -4.4 | >1 | FAIL (fit<=0) |
| 10 | `s17_gap_and_go` Gap and go | 1 | gaps / momentum | long | 2 | 77 | 54.4 | 0.063 | 52 | 0.88 | -1.7 | >1 | FAIL |
| 11 | `s32_oil_energy_catchup` Oil energy catchup | 1 | lead-lag / sector | both | 2 | 34 | 11.7 | 0.071 | 53 | 0.70 | -1.5 | >1 | FAIL (fit<=0) |
| 12 | `t06_big_gapdown_etf_bounce` Big gapdown etf bounce | 3 | gaps / market | long | 2 | 134 | 27.9 | 0.185 | 57 | 0.64 | 15.0 | 0.52 | FAIL |
| 13 | `r14_gapdown_velocity_short` Gapdown velocity short | 2 | gaps / momentum | short | 2 | 119 | 49.0 | 0.085 | 51 | 0.57 | 31.1 | 0.41 | FAIL (fit<=0) |
| 14 | `s09_orb5_in_play` Orb5 in play | 1 | opening range | both | 2 | 6849 | -0.1 | -0.004 | 28 | 0.33 | -0.6 | n/a (total<=0) | FAIL (fit<=0) |
| 15 | `r07_next_morning_letf_fade` Next morning letf fade | 2 | ETF flow | fade | 1 | 514 | 10.8 | -0.043 | 32 | 0.32 | 3.3 | 0.69 | FAIL (fit<=0) |
| 16 | `r19_post_fomc_continuation` Post fomc continuation | 2 | events / calendar | both | 1 | 18 | -1.4 | 0.044 | 56 | 0.29 | -11.5 | n/a (total<=0) | TOO FEW |
| 17 | `s06_lunch_fade` Lunch fade | 1 | time-of-day | fade | 2 | 219 | -5.1 | -0.125 | 42 | 0.27 | -6.7 | n/a (total<=0) | FAIL (fit<=0) |
| 18 | `t07_event_gap_failure` Event gap failure | 3 | events / gaps | fade | 2 | 165 | -5.4 | -0.003 | 46 | 0.12 | -10.1 | n/a (total<=0) | FAIL (derived after check) |
| 19 | `s20_gapup_first_red` Gapup first red | 1 | gaps | short | 2 | 1001 | 7.0 | 0.019 | 41 | 0.10 | -11.7 | >1 | FAIL (fit<=0) |
| 20 | `r15_attention_gap_fade` Attention gap fade | 2 | gaps / attention | short | 1 | 578 | 30.3 | 0.104 | 56 | 0.09 | 3.2 | 0.91 | FAIL (fit<=0) |
| 21 | `s48_volume_climax_fade` Volume climax fade | 1 | order-flow proxy | fade | 2 | 885 | -5.9 | -0.605 | 15 | -0.03 | -9.3 | n/a (total<=0) | FAIL (fit<=0) |
| 22 | `r10b_sell_on_gap` Sell on gap | 2 | gaps / mean reversion | short | 1 | 122 | 33.6 | 0.020 | 52 | -0.13 | 14.2 | 0.61 | FAIL (fit<=0) |
| 23 | `s03_letf_rebalance` Letf rebalance | 1 | time-of-day / ETF flow | both | 3 | 576 | -0.5 | -0.050 | 44 | -0.18 | -1.6 | n/a (total<=0) | FAIL |
| 24 | `s10_orb15_relvol` Orb15 relvol | 1 | opening range | both | 2 | 3947 | 11.7 | 0.015 | 48 | -0.20 | 5.9 | 0.51 | FAIL (fit<=0) |
| 25 | `s26_semis_lead_qqq` Semis lead qqq | 1 | lead-lag | both | 2 | 128 | -1.3 | -0.115 | 43 | -0.31 | -3.4 | n/a (total<=0) | FAIL (fit<=0) |
| 26 | `s50_safe_haven` Safe haven | 1 | cross-asset | long | 2 | 22 | -6.3 | -0.225 | 41 | -0.33 | -23.6 | n/a (total<=0) | TOO FEW |
| 27 | `s11_orb30_index` Orb30 index | 1 | opening range | both | 2 | 2192 | -1.5 | -0.051 | 45 | -0.33 | -5.1 | n/a (total<=0) | FAIL |
| 28 | `s31_risk_on_pairs` Risk on pairs | 1 | leading indicator / pairs | both | 2 | 246 | -2.3 | -0.001 | 44 | -0.41 | -4.0 | n/a (total<=0) | FAIL |
| 29 | `r11_ibs_next_day` Ibs next day | 2 | mean reversion / daily | both | 2 | 953 | -1.9 | -0.016 | 45 | -0.51 | -4.9 | n/a (total<=0) | FAIL (fit<=0) |
| 30 | `s07_power_hour_hod` Power hour high-of-day | 1 | time-of-day / momentum | long | 2 | 109 | -10.5 | -0.202 | 35 | -0.54 | -17.8 | n/a (total<=0) | FAIL |
| 31 | `r16_sector_tom_momentum` Sector turn-of-month momentum | 2 | sector rotation / calendar | both | 1 | 396 | -2.5 | -0.044 | 47 | -0.61 | -3.8 | n/a (total<=0) | FAIL (fit<=0) |
| 32 | `s43_lod_break_midday` Low-of-day break midday | 1 | momentum | short | 2 | 297 | -13.0 | -0.148 | 30 | -0.69 | -19.7 | n/a (total<=0) | FAIL (fit<=0) |
| 33 | `r13_flash_drop_rebound` Flash drop rebound | 2 | order-flow proxy | long | 2 | 355 | -2.4 | -0.163 | 37 | -0.71 | -4.0 | n/a (total<=0) | FAIL (fit<=0) |
| 34 | `s42_hod_break_midday` High-of-day break midday | 1 | momentum | long | 2 | 296 | -13.1 | -0.191 | 34 | -0.76 | -15.5 | n/a (total<=0) | FAIL |
| 35 | `r17_iwm_spy_spread` Iwm/spy spread | 2 | pairs | both | 2 | 474 | -2.3 | -0.095 | 39 | -0.78 | -4.3 | n/a (total<=0) | FAIL (fit<=0) |
| 36 | `t05_vxx_gap_fade` Vxx gap fade | 3 | volatility ETF | short | 2 | 13 | -53.7 | -0.376 | 31 | -0.78 | -97.9 | n/a (total<=0) | TOO FEW |
| 37 | `s30_breadth_vwap` Breadth vwap | 1 | leading indicator / breadth | both | 2 | 117 | -9.1 | -0.175 | 37 | -0.82 | -14.1 | n/a (total<=0) | FAIL |
| 38 | `s08_first_hour_overreaction` First hour overreaction | 1 | mean reversion | fade | 2 | 714 | -8.6 | -0.071 | 44 | -0.82 | -10.6 | n/a (total<=0) | FAIL (fit<=0) |
| 39 | `t10_event_gap_vwap_pullback` Event gap vwap pullback | 3 | events / VWAP | both | 2 | 436 | -5.0 | -0.131 | 32 | -0.85 | -11.0 | n/a (total<=0) | FAIL (fit<=0) (derived after check) |
| 40 | `r10_buy_on_gap` Buy on gap | 2 | gaps / mean reversion | long | 1 | 101 | -12.6 | -0.032 | 53 | -0.86 | -22.5 | n/a (total<=0) | FAIL |
| 41 | `t01_event_day2` Event day2 | 3 | events | both | 2 | 37 | -19.6 | -0.001 | 46 | -0.90 | -40.5 | n/a (total<=0) | FAIL (fit<=0) |
| 42 | `s22_xs_morning_momentum` Cross-section morning momentum | 1 | cross-section | both | 2 | 4499 | -3.0 | -0.012 | 47 | -0.93 | -3.8 | n/a (total<=0) | FAIL (fit<=0) |
| 43 | `s04_opening_drive` Opening drive | 1 | time-of-day | both | 2 | 83 | -0.4 | -0.012 | 39 | -0.94 | -9.4 | n/a (total<=0) | FAIL (fit<=0) |
| 44 | `s14_vwap_reject_gapup` Vwap reject gapup | 1 | VWAP | short | 2 | 4662 | -4.6 | -0.027 | 44 | -1.13 | -13.2 | n/a (total<=0) | FAIL |
| 45 | `s36_pre_fomc` Pre fomc | 1 | calendar | long | 1 | 45 | -9.3 | -0.157 | 42 | -1.21 | -12.8 | n/a (total<=0) | FAIL |
| 46 | `s21_overnight_reversal_xs` Overnight reversal cross-section | 1 | cross-section | both | 2 | 4820 | -7.4 | -0.025 | 48 | -1.39 | -8.2 | n/a (total<=0) | FAIL (fit<=0) |
| 47 | `s49_uvxy_decay` Uvxy decay | 1 | volatility ETF | short | 1 | 198 | -36.7 | -0.116 | 44 | -1.43 | -54.4 | n/a (total<=0) | FAIL |
| 48 | `s28_vxx_riskoff_follow` Vxx riskoff follow | 1 | leading indicator | short | 2 | 42 | -25.7 | -0.377 | 36 | -1.49 | -35.0 | n/a (total<=0) | FAIL (fit<=0) |
| 49 | `s29_credit_lead` Credit lead | 1 | leading indicator | both | 2 | 5 | -44.0 | -0.644 | 20 | -1.51 | -61.3 | n/a (total<=0) | TOO FEW |
| 50 | `s40_bb_squeeze` Bollinger squeeze | 1 | technical / volatility | both | 1 | 2452 | 0.5 | -0.181 | 32 | -1.55 | -5.2 | >1 | FAIL (fit<=0) |
| 51 | `s47_late_trend_moc` Late trend moc | 1 | time-of-day / closing auction | both | 2 | 243 | -14.4 | -0.423 | 31 | -1.56 | -19.8 | n/a (total<=0) | FAIL |
| 52 | `t04_20d_breakout` 20-day breakout | 3 | breakout | both | 2 | 782 | -14.8 | -0.080 | 41 | -1.58 | -17.1 | n/a (total<=0) | FAIL |
| 53 | `t08_leaders_strong_tape` Leaders strong tape | 3 | relative strength | both | 2 | 404 | -13.0 | -0.055 | 36 | -1.58 | -18.0 | n/a (total<=0) | FAIL (fit<=0) |
| 54 | `s25_prior_day_loser_bounce` Prior day loser bounce | 1 | mean reversion | long | 2 | 823 | -16.0 | -0.052 | 47 | -1.60 | -19.2 | n/a (total<=0) | FAIL (fit<=0) |
| 55 | `s15_vwap_band_revert` Vwap band revert | 1 | VWAP / mean reversion | fade | 2 | 832 | -8.8 | -0.078 | 51 | -1.64 | -9.9 | n/a (total<=0) | FAIL (fit<=0) |
| 56 | `t09_range_expansion_index` Range expansion index | 3 | opening range / volatility | both | 2 | 227 | -7.7 | -0.415 | 25 | -1.66 | -13.5 | n/a (total<=0) | FAIL |
| 57 | `t03_breakaway_gap` Breakaway gap | 3 | events / breakout | both | 2 | 545 | -21.0 | -0.134 | 38 | -1.69 | -42.7 | n/a (total<=0) | FAIL (fit<=0) |
| 58 | `s45_open_exhaustion` Open exhaustion | 1 | gaps / mean reversion | fade | 2 | 344 | -16.0 | -0.422 | 23 | -1.81 | -18.3 | n/a (total<=0) | FAIL |
| 59 | `s44_red_to_green` Red to green | 1 | gaps / momentum | long | 2 | 511 | -27.1 | -0.066 | 42 | -1.97 | -34.6 | n/a (total<=0) | FAIL |
| 60 | `s41_inside_open` Inside open | 1 | technical / opening range | both | 2 | 2027 | -7.6 | -0.058 | 44 | -2.04 | -10.5 | n/a (total<=0) | FAIL (fit<=0) |
| 61 | `r02_eod_loser_long` End-of-day loser long | 2 | closing | long | 2 | 3003 | -3.4 | -0.035 | 48 | -2.15 | -4.5 | n/a (total<=0) | FAIL (fit<=0) |
| 62 | `s19_gapdown_reversal` Gapdown reversal | 1 | gaps | long | 2 | 1182 | -22.1 | -0.069 | 36 | -2.26 | -36.9 | n/a (total<=0) | FAIL |
| 63 | `t02_inplay_trend` Inplay trend | 3 | events / trend | both | 2 | 679 | -23.7 | -0.135 | 40 | -2.36 | -25.2 | n/a (total<=0) | FAIL (fit<=0) |
| 64 | `r08_single_letf_momentum` Single letf momentum | 2 | ETF flow | both | 2 | 745 | -13.0 | -0.091 | 44 | -2.38 | -15.6 | n/a (total<=0) | FAIL (fit<=0) |
| 65 | `s38_opex_pin` Opex pin | 1 | calendar / options | fade | 2 | 29 | -20.9 | -0.396 | 28 | -2.45 | -26.3 | n/a (total<=0) | TOO FEW |
| 66 | `s12_orb_failure_fade` Orb failure fade | 1 | opening range | fade | 2 | 3848 | 2.0 | -0.015 | 41 | -2.51 | -4.9 | >1 | FAIL (fit<=0) |
| 67 | `s13_vwap_reclaim_gapdown` Vwap reclaim gapdown | 1 | VWAP | long | 2 | 10447 | -5.6 | -0.022 | 44 | -2.56 | -7.7 | n/a (total<=0) | FAIL (fit<=0) |
| 68 | `s18_gap_fill_fade` Gap fill fade | 1 | gaps | fade | 2 | 13442 | -4.9 | -0.070 | 49 | -2.62 | -5.5 | n/a (total<=0) | FAIL (fit<=0) |
| 69 | `s33_sector_rs_momentum` Sector rs momentum | 1 | sector rotation | both | 2 | 902 | -6.4 | -0.087 | 44 | -2.72 | -7.1 | n/a (total<=0) | FAIL (fit<=0) |
| 70 | `r06_lunch_long` Lunch long | 2 | time-of-day | long | 2 | 606 | -7.8 | -0.158 | 43 | -2.83 | -8.6 | n/a (total<=0) | FAIL (fit<=0) |
| 71 | `r18_real_relative_strength` Real relative strength | 2 | relative strength | both | 1 | 1345 | -14.5 | -0.128 | 36 | -3.03 | -15.3 | n/a (total<=0) | FAIL (fit<=0) |
| 72 | `s02_noise_area` Noise area | 1 | time-of-day | both | 2 | 349 | -7.9 | -0.252 | 36 | -3.23 | -9.6 | n/a (total<=0) | FAIL |
| 73 | `t11_momentum_followthrough` Momentum followthrough | 3 | momentum | both | 2 | 338 | -22.4 | -0.114 | 43 | -3.26 | -59.4 | n/a (total<=0) | FAIL (fit<=0) |
| 74 | `r05_lunch_short` Lunch short | 2 | time-of-day | short | 2 | 704 | -6.5 | -0.201 | 35 | -3.79 | -7.2 | n/a (total<=0) | FAIL (fit<=0) |
| 75 | `s24_stock_last_halfhour` Stock last halfhour | 1 | time-of-day | both | 2 | 5224 | -3.5 | -0.065 | 45 | -4.00 | -5.6 | n/a (total<=0) | FAIL (fit<=0) |
| 76 | `s01_intraday_momentum` Intraday momentum | 1 | time-of-day | both | 2 | 637 | -6.8 | -0.140 | 39 | -4.08 | -7.4 | n/a (total<=0) | FAIL (fit<=0) |
| 77 | `s34_sector_eod_reversal` Sector end-of-day reversal | 1 | sector rotation | fade | 1 | 902 | -4.2 | -0.113 | 43 | -4.56 | -4.3 | n/a (total<=0) | FAIL (fit<=0) |
| 78 | `r03_rod_momentum_gated` Rod momentum gated | 2 | time-of-day / gamma | both | 3 | 1352 | -8.1 | -0.152 | 41 | -4.82 | -8.5 | n/a (total<=0) | FAIL (fit<=0) |
| 79 | `s39_rsi2_5min` Rsi(2) 5min | 1 | technical / mean reversion | both | 2 | 4087 | -3.7 | -0.096 | 40 | -4.92 | -3.9 | n/a (total<=0) | FAIL (fit<=0) |
| 80 | `r20_lead_lag_laggard` Lead lag laggard | 2 | lead-lag | both | 1 | 1361 | -4.7 | -0.127 | 42 | -5.34 | -5.0 | n/a (total<=0) | FAIL (fit<=0) |
| 81 | `s05_index_gap_fade` Index gap fade | 1 | gaps | fade | 2 | 447 | -7.0 | -0.303 | 42 | -5.37 | -7.3 | n/a (total<=0) | FAIL (fit<=0) |
| 82 | `r01_eod_reversal_xs` End-of-day reversal cross-section | 2 | cross-section / closing | both | 2 | 18180 | -5.0 | -0.059 | 45 | -6.15 | -5.2 | n/a (total<=0) | FAIL (fit<=0) |
| 83 | `r12_session_extreme_reversal` Session extreme reversal | 2 | technical | fade | 1 | 8064 | -5.6 | -0.534 | 30 | -15.03 | -5.7 | n/a (total<=0) | FAIL (fit<=0) |
| 84 | `s23_halfhour_periodicity` Halfhour periodicity | 1 | cross-section / time-of-day | both | 1 | 44926 | -8.0 | -0.054 | 44 | -18.76 | -8.1 | n/a (total<=0) | FAIL (fit<=0) |

Best-day share '>1' means the best day is larger than the whole (small positive) total.

## Setup cards

### `s01_intraday_momentum` — Intraday momentum

- **Round / family / side:** 1 / time-of-day / both
- **Rules:** Gao-Han-Li-Zhou: return prior close -> 10:00 predicts 15:30 -> 16:00. Trade last 30 min in its sign.
- **Mechanism (why it should work):** Late-day traders and hedgers trade in the direction of the morning's information; first half-hour return predicts last half hour.
- **Expected conditions:** Volatile/high-volume days; any trend direction; SPY/QQQ/IWM.
- **Sources:** https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- **Configs tried:** 2 `[{}, {"thr": 0.005}]` → selected on fit: `{"thr": 0.005}`
- **Fit:** 1338 trades, -6.4 bp/trade, day t -6.18
- **Check:** 637 trades, -6.8 bp/trade (-0.140 R), win 39%, w/o best day -7.4 bp, day t -4.08 (day-sum t -3.73); SPY up/flat/down days: -4.7 / -4.5 / -11.1 bp (n 238/187/212)
- **Verdict:** FAIL (fit<=0)

### `s02_noise_area` — Noise area

- **Round / family / side:** 1 / time-of-day / both
- **Rules:** Zarattini-Aziz-Barbon 'Beat the market': noise band = open x (1 +/- mean |move from open| at that minute over 14 days); first close outside the band at a :00/:30 check from 10:00 -> enter with it; stop = band/VWAP side; exit 15:59.
- **Mechanism (why it should work):** Moves beyond the usual intraday 'noise' band signal real imbalance that persists to the close.
- **Expected conditions:** Trend days; index ETFs.
- **Sources:** https://www.sfi.ch/de/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- **Configs tried:** 2 `[{}, {"vm": 1.5}]` → selected on fit: `{"vm": 1.5}`
- **Fit:** 775 trades, 5.2 bp/trade, day t 0.36
- **Check:** 349 trades, -7.9 bp/trade (-0.252 R), win 36%, w/o best day -9.6 bp, day t -3.23 (day-sum t -2.11); SPY up/flat/down days: -4.0 / -32.9 / -2.3 bp (n 147/56/146)
- **Verdict:** FAIL

### `s03_letf_rebalance` — Letf rebalance

- **Round / family / side:** 1 / time-of-day / ETF flow / both
- **Rules:** Leveraged-ETF end-of-day rebalancing (Cheng-Madhavan; Bogousslavsky-Muravyev): SPY open->15:00 move > thr -> trade the index ETFs in that direction 15:00 -> 15:59.
- **Mechanism (why it should work):** Leveraged/inverse ETFs must buy into up-moves and sell into down-moves near the close, pushing prices further.
- **Expected conditions:** Big-move days (|move| > 1%); index ETFs.
- **Sources:** https://www.cxoadvisory.com/volatility-effects/front-running-leveraged-etfs-at-the-end-of-the-day; https://quantrocket.com/blog/leveraged-etf-intraday-momentum
- **Configs tried:** 3 `[{}, {"thr": 0.005}, {"thr": 0.015}]` → selected on fit: `{"thr": 0.005}`
- **Fit:** 1233 trades, 0.5 bp/trade, day t 0.24
- **Check:** 576 trades, -0.5 bp/trade (-0.050 R), win 44%, w/o best day -1.6 bp, day t -0.18 (day-sum t -0.18); SPY up/flat/down days: 2.0 / -46.5 / 0.5 bp (n 291/21/264)
- **Verdict:** FAIL

### `s04_opening_drive` — Opening drive

- **Round / family / side:** 1 / time-of-day / both
- **Rules:** Opening drive: first 15 min move > k x ATR from the open -> follow from 09:45 to 11:00.
- **Mechanism (why it should work):** A strong first 15 minutes reflects overnight order imbalance that keeps working until mid-morning.
- **Expected conditions:** Trend-open days; index ETFs.
- **Sources:** https://www.elitetrader.com/et/threads/opening-range-breakout-crabel-method.72968/
- **Configs tried:** 2 `[{}, {"k": 0.4}]` → selected on fit: `{"k": 0.4}`
- **Fit:** 146 trades, -9.1 bp/trade, day t -0.86
- **Check:** 83 trades, -0.4 bp/trade (-0.012 R), win 39%, w/o best day -9.4 bp, day t -0.94 (day-sum t -0.04); SPY up/flat/down days: 1.8 / -15.2 / 6.0 bp (n 36/18/29)
- **Verdict:** FAIL (fit<=0)

### `s05_index_gap_fade` — Index gap fade

- **Round / family / side:** 1 / gaps / fade
- **Rules:** Small index-ETF gaps tend to fill: |gap| in [lo,hi] -> fade at 09:35, target prior close, stop 1 gap beyond, exit 12:00.
- **Mechanism (why it should work):** Small overnight gaps in index ETFs are noise and tend to fill.
- **Expected conditions:** Flat days; index ETFs.
- **Sources:** https://www.elitetrader.com/et/threads/fading-the-gap.365093/; https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/
- **Configs tried:** 2 `[{}, {"lo": 0.001, "hi": 0.004}]` → selected on fit: `{"lo": 0.001, "hi": 0.004}`
- **Fit:** 853 trades, -3.9 bp/trade, day t -3.78
- **Check:** 447 trades, -7.0 bp/trade (-0.303 R), win 42%, w/o best day -7.3 bp, day t -5.37 (day-sum t -5.21); SPY up/flat/down days: -8.9 / -5.6 / -6.3 bp (n 153/152/142)
- **Verdict:** FAIL (fit<=0)

### `s06_lunch_fade` — Lunch fade

- **Round / family / side:** 1 / time-of-day / fade
- **Rules:** Lunch-lull reversal: move open->11:30 > k x ATR -> fade 11:30 -> 13:30 (stop 0.3 ATR).
- **Mechanism (why it should work):** Morning trends exhaust as volume dries up at lunch.
- **Expected conditions:** Mid-day lull; index and sector ETFs.
- **Sources:** https://quantpedia.com/lunch-effect-in-the-u-s-stock-market-indices/
- **Configs tried:** 2 `[{}, {"k": 1.0}]` → selected on fit: `{"k": 1.0}`
- **Fit:** 383 trades, -4.9 bp/trade, day t -3.27
- **Check:** 219 trades, -5.1 bp/trade (-0.125 R), win 42%, w/o best day -6.7 bp, day t 0.27 (day-sum t -1.13); SPY up/flat/down days: -4.3 / -0.5 / -7.9 bp (n 65/53/101)
- **Verdict:** FAIL (fit<=0)

### `s07_power_hour_hod` — Power hour high-of-day

- **Round / family / side:** 1 / time-of-day / momentum / long
- **Rules:** Power-hour breakout: liquid stock makes a new high of day after 15:00 with relvol >= rv -> long to 15:59, stop 0.3 ATR.
- **Mechanism (why it should work):** Late new highs on heavy volume pull in momentum and short covering into the close.
- **Expected conditions:** Up days; in-play stocks.
- **Sources:** https://www.tradingview.com/script/WPtTm8fg-IB-ORB-Statistical-Mapper-hardcoded/; https://www.quantifiedstrategies.com/?p=119785
- **Configs tried:** 2 `[{}, {"rv": 2.5}]` → selected on fit: `{"rv": 2.5}`
- **Fit:** 204 trades, 19.7 bp/trade, day t 1.25
- **Check:** 109 trades, -10.5 bp/trade (-0.202 R), win 35%, w/o best day -17.8 bp, day t -0.54 (day-sum t -0.80); SPY up/flat/down days: 11.5 / 3.4 / -60.3 bp (n 48/31/30)
- **Verdict:** FAIL

### `s08_first_hour_overreaction` — First hour overreaction

- **Round / family / side:** 1 / mean reversion / fade
- **Rules:** First-hour overreaction: liquid stock down/up > k x ATR by 10:30 with no gap (|gap| < 1%) -> fade to close, stop 0.5 ATR.
- **Mechanism (why it should work):** Big first-hour moves with no news gap are liquidity overreactions that partly revert.
- **Expected conditions:** Flat/choppy days; large caps.
- **Sources:** https://arxiv.org/abs/2307.11012
- **Configs tried:** 2 `[{}, {"k": 1.5}]` → selected on fit: `{}`
- **Fit:** 1234 trades, -8.9 bp/trade, day t -0.68
- **Check:** 714 trades, -8.6 bp/trade (-0.071 R), win 44%, w/o best day -10.6 bp, day t -0.82 (day-sum t -1.33); SPY up/flat/down days: -12.2 / -10.6 / -2.8 bp (n 256/223/235)
- **Verdict:** FAIL (fit<=0)

### `s09_orb5_in_play` — Orb5 in play

- **Round / family / side:** 1 / opening range / both
- **Rules:** Zarattini-Aziz 5-minute ORB on 'stocks in play': top-N stocks by first-5-min relative volume (rv>1, ATR>$0.5, px>$5); first 5-min candle direction; stop order at OR high (green) / OR low (red); stop = 10% ATR; exit 15:59.
- **Mechanism (why it should work):** Stocks with unusual early volume ('in play') carry information; the first 5-min candle direction tends to persist.
- **Expected conditions:** News/earnings days; single stocks.
- **Sources:** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284; https://www.quantconnect.com/research/18444/opening-range-breakout-for-stocks-in-play/p1
- **Configs tried:** 2 `[{}, {"stopk": 0.2}]` → selected on fit: `{"stopk": 0.2}`
- **Fit:** 14293 trades, -3.6 bp/trade, day t -0.94
- **Check:** 6849 trades, -0.1 bp/trade (-0.004 R), win 28%, w/o best day -0.6 bp, day t 0.33 (day-sum t -0.02); SPY up/flat/down days: 4.6 / -9.1 / 4.0 bp (n 2482/2224/2143)
- **Verdict:** FAIL (fit<=0)

### `s10_orb15_relvol` — Orb15 relvol

- **Round / family / side:** 1 / opening range / both
- **Rules:** 15-min ORB with relative volume >= rv at 09:45: close beyond OR -> enter, stop other side of OR, target rr x risk, exit 15:55.
- **Mechanism (why it should work):** A 15-min range break with heavy volume marks the side that won the open.
- **Expected conditions:** Trend days; liquid stocks/ETFs.
- **Sources:** https://github.com/Dax-giant/OpenRangeBreakout_Benchmark_15mins_vs_30mins; https://www.elitetrader.com/et/threads/opening-range-breakout-crabel-method.72968/
- **Configs tried:** 2 `[{}, {"rr": 99.0}]` → selected on fit: `{"rr": 99.0}`
- **Fit:** 7372 trades, -1.8 bp/trade, day t 0.04
- **Check:** 3947 trades, 11.7 bp/trade (0.015 R), win 48%, w/o best day 5.9 bp, day t -0.20 (day-sum t 1.30); SPY up/flat/down days: 29.4 / -3.1 / 5.9 bp (n 1414/1138/1395)
- **Verdict:** FAIL (fit<=0)

### `s11_orb30_index` — Orb30 index

- **Round / family / side:** 1 / opening range / both
- **Rules:** Classic 30-min ORB on index ETFs: first close beyond the 09:30-10:00 range -> enter, stop at OR midpoint, exit 15:55.
- **Mechanism (why it should work):** Classic 30-min ORB on index ETFs: early range = balance; breaking it shows the day's direction.
- **Expected conditions:** Trend days; SPY/QQQ/IWM, TQQQ/SOXL.
- **Sources:** https://www.elitetrader.com/et/threads/opening-range-breakout-crabel-method.72968/; https://github.com/Dax-giant/OpenRangeBreakout_Benchmark_15mins_vs_30mins
- **Configs tried:** 2 `[{}, {"mid": false}]` → selected on fit: `{"mid": false}`
- **Fit:** 4645 trades, 2.8 bp/trade, day t 0.41
- **Check:** 2192 trades, -1.5 bp/trade (-0.051 R), win 45%, w/o best day -5.1 bp, day t -0.33 (day-sum t -0.21); SPY up/flat/down days: 20.7 / -56.9 / 28.6 bp (n 805/698/689)
- **Verdict:** FAIL

### `s12_orb_failure_fade` — Orb failure fade

- **Round / family / side:** 1 / opening range / fade
- **Rules:** Failed ORB: price breaks the 15-min OR high before 10:30, then closes back below the OR midpoint -> short, stop = day high so far, exit 15:55 (mirror for the low side).
- **Mechanism (why it should work):** A failed breakout traps breakout buyers whose exits push price back through the range.
- **Expected conditions:** Range days.
- **Sources:** https://www.tradingview.com/script/WPtTm8fg-IB-ORB-Statistical-Mapper-hardcoded/
- **Configs tried:** 2 `[{}, {"rv": 1.0}]` → selected on fit: `{}`
- **Fit:** 7825 trades, -8.9 bp/trade, day t -0.25
- **Check:** 3848 trades, 2.0 bp/trade (-0.015 R), win 41%, w/o best day -4.9 bp, day t -2.51 (day-sum t 0.23); SPY up/flat/down days: -3.3 / -14.9 / 20.7 bp (n 1364/1101/1383)
- **Verdict:** FAIL (fit<=0)

### `s13_vwap_reclaim_gapdown` — Vwap reclaim gapdown

- **Round / family / side:** 1 / VWAP / long
- **Rules:** Gap-down (<= -1%) liquid stock that closes above VWAP for `hold` consecutive minutes after 10:00 -> long, stop = low of day so far, target 2R, exit 15:55.
- **Mechanism (why it should work):** Reclaiming VWAP after a gap down shows buyers absorbing the gap supply.
- **Expected conditions:** Up/recovery days.
- **Sources:** https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/; retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"gap": -0.02}]` → selected on fit: `{}`
- **Fit:** 20437 trades, -2.1 bp/trade, day t -0.82
- **Check:** 10447 trades, -5.6 bp/trade (-0.022 R), win 44%, w/o best day -7.7 bp, day t -2.56 (day-sum t -0.79); SPY up/flat/down days: 52.2 / -18.2 / -67.1 bp (n 4210/2868/3369)
- **Verdict:** FAIL (fit<=0)

### `s14_vwap_reject_gapup` — Vwap reject gapup

- **Round / family / side:** 1 / VWAP / short
- **Rules:** Gap-up (>= +1%) liquid stock that closes below VWAP for `hold` minutes after 10:00 -> short, stop HOD, target 2R.
- **Mechanism (why it should work):** Losing VWAP after a gap up shows the gap buyers are underwater and will sell.
- **Expected conditions:** Down/fade days.
- **Sources:** https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/; retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"gap": 0.02}]` → selected on fit: `{"gap": 0.02}`
- **Fit:** 8198 trades, 2.9 bp/trade, day t -0.57
- **Check:** 4662 trades, -4.6 bp/trade (-0.027 R), win 44%, w/o best day -13.2 bp, day t -1.13 (day-sum t -0.43); SPY up/flat/down days: -39.3 / -20.4 / 44.4 bp (n 1606/1451/1605)
- **Verdict:** FAIL

### `s15_vwap_band_revert` — Vwap band revert

- **Round / family / side:** 1 / VWAP / mean reversion / fade
- **Rules:** VWAP band mean reversion on ETFs: price more than z running std devs (of close-VWAP) from VWAP between 10:30 and 15:00 -> fade, target VWAP, stop 1.5x the distance, exit 15:55.
- **Mechanism (why it should work):** Large deviations from VWAP in diversified ETFs revert as liquidity providers lean against them.
- **Expected conditions:** Range days; ETFs.
- **Sources:** https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/
- **Configs tried:** 2 `[{}, {"z": 3.0}]` → selected on fit: `{"z": 3.0}`
- **Fit:** 1874 trades, -6.3 bp/trade, day t -2.12
- **Check:** 832 trades, -8.8 bp/trade (-0.078 R), win 51%, w/o best day -9.9 bp, day t -1.64 (day-sum t -1.74); SPY up/flat/down days: -19.7 / 9.2 / -14.5 bp (n 254/255/323)
- **Verdict:** FAIL (fit<=0)

### `s16_vwap_trend_pullback` — Vwap trend pullback

- **Round / family / side:** 1 / VWAP / trend / both
- **Rules:** Trend-day VWAP pullback: stock up > k x ATR from the open at 11:00 and above VWAP the whole 10:00-11:00 hour; first touch of VWAP (low <= VWAP) 11:00-14:30 -> long at next bar, stop 0.4 ATR below VWAP, exit 15:55. Mirror short.
- **Mechanism (why it should work):** On trend days institutions add at VWAP; the first pullback to it is bought (sold).
- **Expected conditions:** Trend days.
- **Sources:** https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/; retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"k": 0.6}]` → selected on fit: `{}`
- **Fit:** 1661 trades, -5.9 bp/trade, day t 0.54
- **Check:** 1063 trades, 2.9 bp/trade (-0.032 R), win 43%, w/o best day -4.4 bp, day t 0.91 (day-sum t 0.30); SPY up/flat/down days: 11.4 / -15.9 / 7.6 bp (n 334/266/463)
- **Verdict:** FAIL (fit<=0)

### `s17_gap_and_go` — Gap and go

- **Round / family / side:** 1 / gaps / momentum / long
- **Rules:** Gap-and-go: gap >= 3% and first-5-min relvol >= 3 -> long on a break of the first 5-min high before 10:30, stop = first 5-min low, exit 15:55.
- **Mechanism (why it should work):** News gaps with extreme early volume keep going as new buyers arrive.
- **Expected conditions:** News/earnings days; single stocks.
- **Sources:** retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here); https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284
- **Configs tried:** 2 `[{}, {"gap": 0.05, "rv": 5.0}]` → selected on fit: `{"gap": 0.05, "rv": 5.0}`
- **Fit:** 130 trades, 61.4 bp/trade, day t 0.64
- **Check:** 77 trades, 54.4 bp/trade (0.063 R), win 52%, w/o best day -1.7 bp, day t 0.88 (day-sum t 0.81); SPY up/flat/down days: 39.4 / 173.5 / -71.4 bp (n 30/26/21)
- **Verdict:** FAIL

### `s18_gap_fill_fade` — Gap fill fade

- **Round / family / side:** 1 / gaps / fade
- **Rules:** Quiet gap fade: liquid stock gaps up 1-3% on low relvol (< 1.5 at 09:35, a 'no news' proxy) -> short at 09:35, target prior close, stop = open + 1 x gap, exit 12:00. Mirror for gap downs.
- **Mechanism (why it should work):** Quiet (low-volume) gaps lack news and fill as overnight liquidity imbalances unwind.
- **Expected conditions:** Flat days; large caps.
- **Sources:** https://www.elitetrader.com/et/threads/fading-the-gap.365093/; https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/
- **Configs tried:** 2 `[{}, {"lo": 0.005, "hi": 0.02}]` → selected on fit: `{}`
- **Fit:** 27655 trades, -8.8 bp/trade, day t -4.27
- **Check:** 13442 trades, -4.9 bp/trade (-0.070 R), win 49%, w/o best day -5.5 bp, day t -2.62 (day-sum t -1.68); SPY up/flat/down days: -10.3 / 1.4 / -4.3 bp (n 5202/4038/4202)
- **Verdict:** FAIL (fit<=0)

### `s19_gapdown_reversal` — Gapdown reversal

- **Round / family / side:** 1 / gaps / long
- **Rules:** Gap-down reversal: gap <= -3%, first 15-min bar closes green (close > open) -> long at 09:45, stop LOD, exit 15:55.
- **Mechanism (why it should work):** Big gap-downs that hold green in the first 15 min show capitulation is over; retail dip buyers add.
- **Expected conditions:** Recovery days.
- **Sources:** https://arxiv.org/abs/2307.11012
- **Configs tried:** 2 `[{}, {"gap": -0.05}]` → selected on fit: `{}`
- **Fit:** 2247 trades, 20.9 bp/trade, day t -0.14
- **Check:** 1182 trades, -22.1 bp/trade (-0.069 R), win 36%, w/o best day -36.9 bp, day t -2.26 (day-sum t -1.07); SPY up/flat/down days: 110.1 / -39.9 / -125.9 bp (n 399/332/451)
- **Verdict:** FAIL

### `s20_gapup_first_red` — Gapup first red

- **Round / family / side:** 1 / gaps / short
- **Rules:** Big gap-up fade: gap >= 5%; after 10:00 the first 5-min bar that closes below the prior 5-min bar's low -> short, stop = HOD, target prior close, exit 15:55.
- **Mechanism (why it should work):** Huge gap-ups attract attention buyers at the open; the first sign of weakness triggers profit taking.
- **Expected conditions:** Fade days; small/volatile names.
- **Sources:** https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/paying-attention-overnight-returns-and-the-hidden-cost-of-buying-at-the-open/F9AAD159B512C651F09D5D52011D88E0; retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"gap": 0.08}]` → selected on fit: `{}`
- **Fit:** 1582 trades, -13.4 bp/trade, day t -1.22
- **Check:** 1001 trades, 7.0 bp/trade (0.019 R), win 41%, w/o best day -11.7 bp, day t 0.10 (day-sum t 0.31); SPY up/flat/down days: -4.9 / -39.1 / 57.0 bp (n 329/309/363)
- **Verdict:** FAIL (fit<=0)

### `s21_overnight_reversal_xs` — Overnight reversal cross-section

- **Round / family / side:** 1 / cross-section / both
- **Rules:** Cross-sectional overnight->intraday reversal (tug of war): each day at 09:45 short the top-decile gap stocks and buy the bottom decile, exit 15:55; stop 1 ATR.
- **Mechanism (why it should work):** Tug of war: overnight returns (retail/attention driven) reverse intraday (institutions).
- **Expected conditions:** Any; single stocks.
- **Sources:** https://personal.lse.ac.uk/polk/research/TugOfWar.pdf; https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/
- **Configs tried:** 2 `[{}, {"q": 0.05}]` → selected on fit: `{"q": 0.05}`
- **Fit:** 9524 trades, -7.0 bp/trade, day t -1.67
- **Check:** 4820 trades, -7.4 bp/trade (-0.025 R), win 48%, w/o best day -8.2 bp, day t -1.39 (day-sum t -1.44); SPY up/flat/down days: 1.0 / -0.2 / -25.1 bp (n 1742/1598/1480)
- **Verdict:** FAIL (fit<=0)

### `s22_xs_morning_momentum` — Cross-section morning momentum

- **Round / family / side:** 1 / cross-section / both
- **Rules:** Cross-sectional intraday momentum: at 10:30 rank liquid stocks by (return since open / ATR%); long top n, short bottom n, exit 15:55, stop 0.75 ATR.
- **Mechanism (why it should work):** Morning relative strength reflects informed flow that continues during the day.
- **Expected conditions:** Any; single stocks.
- **Sources:** https://www.tradingview.com/script/f3A2F3yp-Relative-Strength-vs-SPY/
- **Configs tried:** 2 `[{}, {"at": 30}]` → selected on fit: `{"at": 30}`
- **Fit:** 9383 trades, -2.7 bp/trade, day t -1.00
- **Check:** 4499 trades, -3.0 bp/trade (-0.012 R), win 47%, w/o best day -3.8 bp, day t -0.93 (day-sum t -0.93); SPY up/flat/down days: 7.2 / -5.1 / -12.9 bp (n 1640/1460/1399)
- **Verdict:** FAIL (fit<=0)

### `s23_halfhour_periodicity` — Halfhour periodicity

- **Round / family / side:** 1 / cross-section / time-of-day / both
- **Rules:** Heston-Korajczyk-Sadka periodicity: a stock's return in a half-hour slot on prior days predicts the same slot today. For slots 10:00..15:00, long the top-n / short bottom-n by mean same-slot return over the last 5 days; hold 30 min.
- **Mechanism (why it should work):** Institutional order-splitting repeats at the same time each day, so same-slot returns recur.
- **Expected conditions:** Any; single stocks.
- **Sources:** https://arxiv.org/abs/1005.3535
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 93173 trades, -10.2 bp/trade, day t -27.91
- **Check:** 44926 trades, -8.0 bp/trade (-0.054 R), win 44%, w/o best day -8.1 bp, day t -18.76 (day-sum t -18.75); SPY up/flat/down days: -7.0 / -8.1 / -9.3 bp (n 16373/14570/13983)
- **Verdict:** FAIL (fit<=0)

### `s24_stock_last_halfhour` — Stock last halfhour

- **Round / family / side:** 1 / time-of-day / both
- **Rules:** Stock-level intraday momentum: liquid stock whose prior-close->10:00 return exceeds thr x ATR% -> trade 15:30-15:59 in that direction, stop 0.25 ATR.
- **Mechanism (why it should work):** Stock-level version of first-half-hour -> last-half-hour momentum.
- **Expected conditions:** Volatile days; stocks.
- **Sources:** https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414
- **Configs tried:** 2 `[{}, {"thr": 1.0}]` → selected on fit: `{"thr": 1.0}`
- **Fit:** 8944 trades, -9.5 bp/trade, day t -7.62
- **Check:** 5224 trades, -3.5 bp/trade (-0.065 R), win 45%, w/o best day -5.6 bp, day t -4.00 (day-sum t -1.05); SPY up/flat/down days: -6.5 / 0.4 / -3.8 bp (n 1782/1552/1890)
- **Verdict:** FAIL (fit<=0)

### `s25_prior_day_loser_bounce` — Prior day loser bounce

- **Round / family / side:** 1 / mean reversion / long
- **Rules:** Short-term reversal: buy the prior day's bottom-5% liquid stocks (by return / ATR%) at 10:00 if they open above yesterday's low; exit 15:55, stop 0.75 ATR.
- **Mechanism (why it should work):** Short-term reversal: yesterday's biggest losers bounce when they hold above yesterday's low.
- **Expected conditions:** Up/recovery days.
- **Sources:** https://www.cxoadvisory.com/technical-trading/overnightintraday-return-reversal-trading/
- **Configs tried:** 2 `[{}, {"q": 0.02}]` → selected on fit: `{"q": 0.02}`
- **Fit:** 1501 trades, -13.3 bp/trade, day t -1.21
- **Check:** 823 trades, -16.0 bp/trade (-0.052 R), win 47%, w/o best day -19.2 bp, day t -1.60 (day-sum t -2.02); SPY up/flat/down days: 40.7 / -16.5 / -84.4 bp (n 297/281/245)
- **Verdict:** FAIL (fit<=0)

### `s26_semis_lead_qqq` — Semis lead qqq

- **Round / family / side:** 1 / lead-lag / both
- **Rules:** Semis lead: when SMH's last-15-min return beats QQQ's by > thr (10:00-15:00, :00/:15/:30/:45 checks) -> trade QQQ in SMH's direction for 30 minutes, stop 0.2 ATR; one trade per day.
- **Mechanism (why it should work):** Semis are the high-beta leaders of the Nasdaq; their moves show up in QQQ a few minutes later.
- **Expected conditions:** Trend days; QQQ.
- **Sources:** https://convextrade.com/compare/smh-vs-qqq; https://arxiv.org/abs/1111.7103
- **Configs tried:** 2 `[{}, {"thr": 0.005}]` → selected on fit: `{"thr": 0.005}`
- **Fit:** 116 trades, -4.4 bp/trade, day t -1.28
- **Check:** 128 trades, -1.3 bp/trade (-0.115 R), win 43%, w/o best day -3.4 bp, day t -0.31 (day-sum t -0.31); SPY up/flat/down days: -1.4 / -5.3 / 1.2 bp (n 43/33/52)
- **Verdict:** FAIL (fit<=0)

### `s27_vxx_spike_fade` — Vxx spike fade

- **Round / family / side:** 1 / volatility ETF / short
- **Rules:** VXX spike fade: VXX up >= thr from prior close by 11:00 and below its HOD -> short VXX at 11:00, stop at HOD, exit 15:55.
- **Mechanism (why it should work):** VXX spikes overshoot; volatility mean-reverts and VXX decays.
- **Expected conditions:** Stress days that calm intraday.
- **Sources:** https://sentimentrader.com/blog/whiplash
- **Configs tried:** 2 `[{}, {"thr": 0.05}]` → selected on fit: `{"thr": 0.05}`
- **Fit:** 56 trades, 5.2 bp/trade, day t 0.12
- **Check:** 28 trades, 107.2 bp/trade (7.168 R), win 32%, w/o best day 16.8 bp, day t 0.97 (day-sum t 0.97); SPY up/flat/down days: 566.3 / -236.8 / -58.6 bp (n 8/2/18)
- **Verdict:** TOO FEW

### `s28_vxx_riskoff_follow` — Vxx riskoff follow

- **Round / family / side:** 1 / leading indicator / short
- **Rules:** Risk-off follow: VXX up >= thr vs prior close and SPY below VWAP at 11:00 -> short SPY/QQQ/IWM to 15:55, stop 0.35 ATR.
- **Mechanism (why it should work):** Rising volatility plus SPY below VWAP = risk-off flow that continues.
- **Expected conditions:** Down days.
- **Sources:** https://sentimentrader.com/blog/whiplash
- **Configs tried:** 2 `[{}, {"thr": 0.06}]` → selected on fit: `{"thr": 0.06}`
- **Fit:** 93 trades, -10.8 bp/trade, day t -0.93
- **Check:** 42 trades, -25.7 bp/trade (-0.377 R), win 36%, w/o best day -35.0 bp, day t -1.49 (day-sum t -1.49); SPY up/flat/down days: -90.3 / 5.2 / -9.4 bp (n 9/3/30)
- **Verdict:** FAIL (fit<=0)

### `s29_credit_lead` — Credit lead

- **Round / family / side:** 1 / leading indicator / both
- **Rules:** Credit leads equity: HYG down > thr vs prior close and below VWAP at 11:00 while SPY is within +/-0.3% of its prior close -> short SPY to 15:55 (mirror long when HYG up). Stop 0.35 ATR.
- **Mechanism (why it should work):** Credit (HYG) prices risk before equities; a divergence predicts SPY's later move.
- **Expected conditions:** Stress / risk-on transitions.
- **Sources:** https://my.tradingview.com/chart/HYG/wII51tFf-HYG-Leading-SPY-Lower
- **Configs tried:** 2 `[{}, {"thr": 0.003}]` → selected on fit: `{"thr": 0.003}`
- **Fit:** 31 trades, 3.0 bp/trade, day t 0.26
- **Check:** 5 trades, -44.0 bp/trade (-0.644 R), win 20%, w/o best day -61.3 bp, day t -1.51 (day-sum t -1.51); SPY up/flat/down days: -54.4 / -28.5 /  bp (n 3/2/0)
- **Verdict:** TOO FEW

### `s30_breadth_vwap` — Breadth vwap

- **Round / family / side:** 1 / leading indicator / breadth / both
- **Rules:** Breadth thrust proxy: share of universe stocks above their VWAP at 10:30 >= hi -> long SPY/QQQ/IWM to 15:55; <= 1-hi -> short. Stop 0.35 ATR.
- **Mechanism (why it should work):** When most stocks trade above (below) VWAP, the buying (selling) is broad and persists.
- **Expected conditions:** Trend days.
- **Sources:** https://quantpedia.com/correlation-acceleration-detecting-market-stress-through-rising-etf-correlations/; own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"hi": 0.7}]` → selected on fit: `{}`
- **Fit:** 504 trades, 2.0 bp/trade, day t 0.33
- **Check:** 117 trades, -9.1 bp/trade (-0.175 R), win 37%, w/o best day -14.1 bp, day t -0.82 (day-sum t -0.82); SPY up/flat/down days: -1.4 / -37.3 / -0.2 bp (n 33/27/57)
- **Verdict:** FAIL

### `s31_risk_on_pairs` — Risk on pairs

- **Round / family / side:** 1 / leading indicator / pairs / both
- **Rules:** Risk appetite: XLY-XLP and IWM-SPY returns since the open at 10:30 both > thr -> long IWM/QQQ; both < -thr -> short. Exit 15:55, stop 0.35 ATR.
- **Mechanism (why it should work):** Discretionary-over-staples and small-over-large show risk appetite that lifts beta.
- **Expected conditions:** Risk-on/off days.
- **Sources:** own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"thr": 0.002}]` → selected on fit: `{"thr": 0.002}`
- **Fit:** 696 trades, 1.0 bp/trade, day t 0.25
- **Check:** 246 trades, -2.3 bp/trade (-0.001 R), win 44%, w/o best day -4.0 bp, day t -0.41 (day-sum t -0.41); SPY up/flat/down days: -0.7 / -28.3 / 17.6 bp (n 98/68/80)
- **Verdict:** FAIL

### `s32_oil_energy_catchup` — Oil energy catchup

- **Round / family / side:** 1 / lead-lag / sector / both
- **Rules:** Oil leads energy equities: USO move since open at 10:00 > thr while XLE has moved < 40% of it -> trade XLE/XOP/OIH in oil's direction to 15:55, stop 0.35 ATR.
- **Mechanism (why it should work):** Energy equities follow oil with a lag.
- **Expected conditions:** Oil-move days; energy ETFs.
- **Sources:** practitioner folklore: oil leads energy stocks (r/algotrading, r/Daytrading threads; reddit.com fetches were blocked here); https://arxiv.org/abs/1111.7103
- **Configs tried:** 2 `[{}, {"thr": 0.015}]` → selected on fit: `{}`
- **Fit:** 32 trades, -19.8 bp/trade, day t -0.79
- **Check:** 34 trades, 11.7 bp/trade (0.071 R), win 53%, w/o best day -1.5 bp, day t 0.70 (day-sum t 0.49); SPY up/flat/down days: 59.4 / -66.0 / 35.9 bp (n 17/12/5)
- **Verdict:** FAIL (fit<=0)

### `s33_sector_rs_momentum` — Sector rs momentum

- **Round / family / side:** 1 / sector rotation / both
- **Rules:** Sector relative strength: at 10:30 long the strongest sector SPDR and short the weakest (return since open), exit 15:55, stop 0.5 ATR.
- **Mechanism (why it should work):** Sector leadership set by the morning flow continues during the day.
- **Expected conditions:** Rotation days; sector SPDRs.
- **Sources:** https://quantpedia.com/sectoral-intramonth-momentum-cycle/
- **Configs tried:** 2 `[{}, {"at": 30}]` → selected on fit: `{"at": 30}`
- **Fit:** 1918 trades, -6.2 bp/trade, day t -3.66
- **Check:** 902 trades, -6.4 bp/trade (-0.087 R), win 44%, w/o best day -7.1 bp, day t -2.72 (day-sum t -2.72); SPY up/flat/down days: -1.1 / -12.5 / -6.3 bp (n 328/292/282)
- **Verdict:** FAIL (fit<=0)

### `s34_sector_eod_reversal` — Sector end-of-day reversal

- **Round / family / side:** 1 / sector rotation / fade
- **Rules:** Late-day sector mean reversion: at 15:00 short the strongest sector SPDR (since open), buy the weakest, exit 15:59, stop 0.25 ATR.
- **Mechanism (why it should work):** Extreme sector moves into the close partly revert as rebalancers lean against them.
- **Expected conditions:** Late day; sector SPDRs.
- **Sources:** https://arxiv.org/abs/2611.09286
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 1917 trades, -4.8 bp/trade, day t -8.08
- **Check:** 902 trades, -4.2 bp/trade (-0.113 R), win 43%, w/o best day -4.3 bp, day t -4.56 (day-sum t -4.56); SPY up/flat/down days: -5.3 / -2.0 / -5.2 bp (n 328/292/282)
- **Verdict:** FAIL (fit<=0)

### `s35_turn_of_month` — Turn of month

- **Round / family / side:** 1 / calendar / long
- **Rules:** Turn of month: long index ETFs 09:45 -> 15:55 on the last trading day of the month and the first 3 of the next. Stop 0.5 ATR.
- **Mechanism (why it should work):** Month-end/start pension and payroll inflows lift equities.
- **Expected conditions:** Month turn; index ETFs.
- **Sources:** https://quantpedia.com/strategies/turn-of-the-month-in-equity-indexes
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 552 trades, -1.7 bp/trade, day t -0.28
- **Check:** 264 trades, 14.7 bp/trade (0.123 R), win 55%, w/o best day 12.2 bp, day t 1.89 (day-sum t 1.89); SPY up/flat/down days: 64.2 / -7.8 / -51.9 bp (n 123/75/66)
- **Verdict:** FAIL (fit<=0)

### `s36_pre_fomc` — Pre fomc

- **Round / family / side:** 1 / calendar / long
- **Rules:** Pre-FOMC drift (Lucca-Moench): long index ETFs 09:45 -> 13:55 on FOMC announcement days (before the 14:00 statement). Stop 0.4 ATR.
- **Mechanism (why it should work):** Pre-FOMC drift: risk premia ahead of the announcement lift stocks.
- **Expected conditions:** FOMC days; index ETFs.
- **Sources:** https://libertystreeteconomics.newyorkfed.org/2018/11/the-pre-fomc-announcement-drift-more-recent-evidence.html
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 90 trades, 5.0 bp/trade, day t 0.73
- **Check:** 45 trades, -9.3 bp/trade (-0.157 R), win 42%, w/o best day -12.8 bp, day t -1.21 (day-sum t -1.21); SPY up/flat/down days: -0.3 / -7.1 / -20.4 bp (n 9/24/12)
- **Verdict:** FAIL

### `s37_pre_holiday` — Pre holiday

- **Round / family / side:** 1 / calendar / long
- **Rules:** Pre-holiday effect: long index ETFs 09:45 -> 15:55 on the last full session before a market holiday (gap of > 1 weekday to the next session, or next session missing a weekday). Stop 0.5 ATR.
- **Mechanism (why it should work):** Pre-holiday optimism and short covering before market closures.
- **Expected conditions:** Pre-holiday sessions; index ETFs.
- **Sources:** https://run.unl.pt/bitstreams/e4f74902-309f-431d-b4f7-17ea2d328e42/download
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 105 trades, 3.7 bp/trade, day t 0.30
- **Check:** 48 trades, 34.5 bp/trade (0.225 R), win 58%, w/o best day 13.8 bp, day t 1.28 (day-sum t 1.28); SPY up/flat/down days: 117.4 / 13.6 / -58.3 bp (n 18/18/12)
- **Verdict:** PROMISING

### `s38_opex_pin` — Opex pin

- **Round / family / side:** 1 / calendar / options / fade
- **Rules:** Monthly opex pinning: on the 3rd Friday, if the ETF is > k x ATR from its open at 13:00, fade toward the open (target = open) until 15:59. Stop 0.3 ATR.
- **Mechanism (why it should work):** Dealer hedging around large open interest pins index ETFs near the open level on monthly expiry.
- **Expected conditions:** Opex Fridays; SPY/QQQ.
- **Sources:** https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/
- **Configs tried:** 2 `[{}, {"k": 0.3}]` → selected on fit: `{"k": 0.3}`
- **Fit:** 46 trades, -8.2 bp/trade, day t -0.96
- **Check:** 29 trades, -20.9 bp/trade (-0.396 R), win 28%, w/o best day -26.3 bp, day t -2.45 (day-sum t -2.32); SPY up/flat/down days: -24.3 / 53.1 / -28.2 bp (n 13/2/14)
- **Verdict:** TOO FEW

### `s39_rsi2_5min` — Rsi(2) 5min

- **Round / family / side:** 1 / technical / mean reversion / both
- **Rules:** Connors-style RSI(2) on 5-min bars: RSI2 < lo while the close is above the session VWAP (trend filter) between 10:00 and 15:00 -> long, time exit 30 min later (cap 15:55); stop 0.3 ATR. Mirror short for RSI2 > 100-lo below VWAP.
- **Mechanism (why it should work):** Connors RSI(2) oversold within an uptrend snaps back.
- **Expected conditions:** Range days; ETFs.
- **Sources:** Connors RSI(2) (Connors & Alvarez, Short Term Trading Strategies That Work, 2008; daily rule adapted to 5-min bars)
- **Configs tried:** 2 `[{}, {"lo": 10}]` → selected on fit: `{}`
- **Fit:** 8436 trades, -5.7 bp/trade, day t -11.92
- **Check:** 4087 trades, -3.7 bp/trade (-0.096 R), win 40%, w/o best day -3.9 bp, day t -4.92 (day-sum t -6.96); SPY up/flat/down days: -1.8 / -5.2 / -4.3 bp (n 1424/1349/1314)
- **Verdict:** FAIL (fit<=0)

### `s40_bb_squeeze` — Bollinger squeeze

- **Round / family / side:** 1 / technical / volatility / both
- **Rules:** Bollinger squeeze breakout on 5-min bars (liquid stocks, relvol >= 1.5): BB(20,2) width at its lowest of the last 50 bars, then a close outside the band between 10:30 and 14:30 -> follow, stop = BB middle, exit 15:55.
- **Mechanism (why it should work):** Low-volatility compression precedes expansion; the break direction is followed.
- **Expected conditions:** Trend days.
- **Sources:** https://www.quantconnect.com/terminal/cache/embedded_backtest_5bd4ce268540b69b5bff8356c98ce254.html
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 4647 trades, -4.8 bp/trade, day t -2.70
- **Check:** 2452 trades, 0.5 bp/trade (-0.181 R), win 32%, w/o best day -5.2 bp, day t -1.55 (day-sum t 0.08); SPY up/flat/down days: 4.3 / -9.1 / 4.5 bp (n 915/713/824)
- **Verdict:** FAIL (fit<=0)

### `s41_inside_open` — Inside open

- **Round / family / side:** 1 / technical / opening range / both
- **Rules:** Opening inside bar: the second 15-min bar (09:45-10:00) is inside the first; a close beyond the first bar's range before 11:30 -> follow, stop = the other side of the inside bar, target 2R, exit 15:55.
- **Mechanism (why it should work):** An inside second bar is a coil; its break shows the day's direction.
- **Expected conditions:** Trend days.
- **Sources:** retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"rv": 1.0}]` → selected on fit: `{}`
- **Fit:** 3600 trades, -4.4 bp/trade, day t -0.80
- **Check:** 2027 trades, -7.6 bp/trade (-0.058 R), win 44%, w/o best day -10.5 bp, day t -2.04 (day-sum t -1.30); SPY up/flat/down days: -20.1 / -15.4 / 9.2 bp (n 676/583/768)
- **Verdict:** FAIL (fit<=0)

### `s42_hod_break_midday` — High-of-day break midday

- **Round / family / side:** 1 / momentum / long
- **Rules:** Midday high-of-day break: liquid stock with relvol >= 2 at 11:00 closes above its HOD after 11:00 -> long, stop 0.3 ATR, exit 15:55.
- **Mechanism (why it should work):** Midday new highs on heavy volume continue as trapped shorts cover.
- **Expected conditions:** Up days; in-play stocks.
- **Sources:** https://www.tradingview.com/script/WPtTm8fg-IB-ORB-Statistical-Mapper-hardcoded/
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{"rv": 3.0}`
- **Fit:** 628 trades, 0.2 bp/trade, day t 0.46
- **Check:** 296 trades, -13.1 bp/trade (-0.191 R), win 34%, w/o best day -15.5 bp, day t -0.76 (day-sum t -1.57); SPY up/flat/down days: 16.2 / -27.8 / -47.4 bp (n 134/83/79)
- **Verdict:** FAIL

### `s43_lod_break_midday` — Low-of-day break midday

- **Round / family / side:** 1 / momentum / short
- **Rules:** Midday low-of-day break short (mirror of s42).
- **Mechanism (why it should work):** Mirror of HOD break.
- **Expected conditions:** Down days; in-play stocks.
- **Sources:** https://www.tradingview.com/script/WPtTm8fg-IB-ORB-Statistical-Mapper-hardcoded/
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{"rv": 3.0}`
- **Fit:** 616 trades, -15.1 bp/trade, day t -1.58
- **Check:** 297 trades, -13.0 bp/trade (-0.148 R), win 30%, w/o best day -19.7 bp, day t -0.69 (day-sum t -1.12); SPY up/flat/down days: 14.4 / -20.2 / -24.7 bp (n 82/63/152)
- **Verdict:** FAIL (fit<=0)

### `s44_red_to_green` — Red to green

- **Round / family / side:** 1 / gaps / momentum / long
- **Rules:** Red-to-green: gap-down (<= -1%) liquid stock crosses above the prior close between 09:45 and 12:00 with relvol >= 1.5 -> long, stop LOD, target 2R, exit 15:55.
- **Mechanism (why it should work):** Crossing the prior close after a gap down flips holders from loss to gain and pulls in buyers.
- **Expected conditions:** Recovery days.
- **Sources:** retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"gap": -0.02}]` → selected on fit: `{}`
- **Fit:** 907 trades, 28.2 bp/trade, day t -0.49
- **Check:** 511 trades, -27.1 bp/trade (-0.066 R), win 42%, w/o best day -34.6 bp, day t -1.97 (day-sum t -1.32); SPY up/flat/down days: -1.9 / -42.0 / -78.6 bp (n 297/97/117)
- **Verdict:** FAIL

### `s45_open_exhaustion` — Open exhaustion

- **Round / family / side:** 1 / gaps / mean reversion / fade
- **Rules:** Opening exhaustion: first-5-min range > k x ATR on a gap in the same direction (|gap| > 1%) -> fade at 09:35, stop = the first-5-min extreme, time exit 10:30.
- **Mechanism (why it should work):** A huge first 5-min range in the gap direction is exhaustion of opening orders.
- **Expected conditions:** Fade days.
- **Sources:** https://arxiv.org/abs/2605.11423
- **Configs tried:** 2 `[{}, {"k": 0.9}]` → selected on fit: `{"k": 0.9}`
- **Fit:** 482 trades, 7.7 bp/trade, day t 0.22
- **Check:** 344 trades, -16.0 bp/trade (-0.422 R), win 23%, w/o best day -18.3 bp, day t -1.81 (day-sum t -2.06); SPY up/flat/down days: -1.6 / -26.7 / -23.8 bp (n 132/80/132)
- **Verdict:** FAIL

### `s46_ema_pullback_inplay` — Ema pullback inplay

- **Round / family / side:** 1 / technical / trend / both
- **Rules:** EMA(9/20) 5-min pullback in stocks in play: relvol >= 2 at 10:00, EMA9 > EMA20 and price above VWAP; a 5-min bar whose low touches EMA20 and closes above EMA9 (10:00-14:00) -> long, stop 0.3 ATR below EMA20, target 2R. Mirror short.
- **Mechanism (why it should work):** In-play trends resume after pullbacks to the 20-EMA.
- **Expected conditions:** Trend days; in-play stocks.
- **Sources:** retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{"rv": 3.0}`
- **Fit:** 3233 trades, -2.8 bp/trade, day t 1.92
- **Check:** 1621 trades, -5.0 bp/trade (-0.028 R), win 43%, w/o best day -6.2 bp, day t 1.40 (day-sum t -0.75); SPY up/flat/down days: -11.0 / 2.3 / -4.1 bp (n 624/448/549)
- **Verdict:** FAIL (fit<=0)

### `s47_late_trend_moc` — Late trend moc

- **Round / family / side:** 1 / time-of-day / closing auction / both
- **Rules:** Late-day trend into the close (MOC-imbalance proxy): liquid stock whose 14:00->15:30 move exceeds 0.5 x k x ATR and closes within 10% of that window's high (low) -> follow 15:30 -> 15:59, stop 0.2 ATR.
- **Mechanism (why it should work):** Strong 14:00-15:30 trends reflect market-on-close imbalances that continue into the auction.
- **Expected conditions:** Late day.
- **Sources:** https://www.quantifiedstrategies.com/?p=119785; https://alphaarchitect.com/end-of-trading/
- **Configs tried:** 2 `[{}, {"k": 1.5}]` → selected on fit: `{"k": 1.5}`
- **Fit:** 703 trades, 2.6 bp/trade, day t -1.66
- **Check:** 243 trades, -14.4 bp/trade (-0.423 R), win 31%, w/o best day -19.8 bp, day t -1.56 (day-sum t -1.63); SPY up/flat/down days: -10.2 / -31.3 / -8.1 bp (n 79/59/105)
- **Verdict:** FAIL

### `s48_volume_climax_fade` — Volume climax fade

- **Round / family / side:** 1 / order-flow proxy / fade
- **Rules:** Volume climax reversal: after 10:00, a 1-min bar with volume >= 8x the average 1-min volume (20-day) and a move >= 1% over the last 5 minutes -> fade at the next bar, stop = the climax bar's extreme, exit 30 min later (cap 15:55).
- **Mechanism (why it should work):** One-minute volume climaxes mark exhaustion of a forced buyer/seller.
- **Expected conditions:** Any.
- **Sources:** https://arxiv.org/abs/2511.06177
- **Configs tried:** 2 `[{}, {"vmult": 15.0}]` → selected on fit: `{"vmult": 15.0}`
- **Fit:** 1429 trades, -8.2 bp/trade, day t -2.22
- **Check:** 885 trades, -5.9 bp/trade (-0.605 R), win 15%, w/o best day -9.3 bp, day t -0.03 (day-sum t -0.99); SPY up/flat/down days: -19.4 / 22.5 / -10.4 bp (n 380/226/279)
- **Verdict:** FAIL (fit<=0)

### `s49_uvxy_decay` — Uvxy decay

- **Round / family / side:** 1 / volatility ETF / short
- **Rules:** Volatility-ETP decay: short UVXY at 10:30 when SPY is above its VWAP and up on the day; exit 15:55, stop 0.5 ATR.
- **Mechanism (why it should work):** Leveraged long-vol ETPs decay in calm markets (contango roll).
- **Expected conditions:** Calm up days.
- **Sources:** https://sentimentrader.com/blog/whiplash; https://www.bis.org/publ/qtrpdf/r_qt1803t.htm
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 440 trades, 27.2 bp/trade, day t 1.77
- **Check:** 198 trades, -36.7 bp/trade (-0.116 R), win 44%, w/o best day -54.4 bp, day t -1.43 (day-sum t -1.43); SPY up/flat/down days: 87.9 / -108.3 / -404.1 bp (n 113/58/27)
- **Verdict:** FAIL

### `s50_safe_haven` — Safe haven

- **Round / family / side:** 1 / cross-asset / long
- **Rules:** Safe-haven rotation: SPY down >= 1% from its prior close at 11:00 -> long TLT and GLD to 15:55, stop 0.5 ATR.
- **Mechanism (why it should work):** Flight to quality: bonds and gold catch bids on equity sell-offs.
- **Expected conditions:** Down days; TLT/GLD.
- **Sources:** own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"thr": 0.015}]` → selected on fit: `{"thr": 0.015}`
- **Fit:** 70 trades, -0.7 bp/trade, day t -0.09
- **Check:** 22 trades, -6.3 bp/trade (-0.225 R), win 41%, w/o best day -23.6 bp, day t -0.33 (day-sum t -0.33); SPY up/flat/down days: 87.2 /  / -27.1 bp (n 4/0/18)
- **Verdict:** TOO FEW

### `s51_earnings_gap_drift` — Earnings gap drift

- **Round / family / side:** 1 / events / gaps / both
- **Rules:** Earnings-type gap drift: |gap| >= 5% with first-15-min relvol >= 5 (an earnings/news proxy) -> at 10:00 trade in the gap direction if price is beyond the 15-min OR in that direction, stop = other side of the 30-min range, exit 15:55.
- **Mechanism (why it should work):** Earnings-type news gaps on extreme volume are under-reacted to; price keeps drifting in the gap direction when it holds beyond the opening range.
- **Expected conditions:** News/earnings days; single stocks.
- **Sources:** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284; https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/paying-attention-overnight-returns-and-the-hidden-cost-of-buying-at-the-open/F9AAD159B512C651F09D5D52011D88E0
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{}`
- **Fit:** 98 trades, 48.2 bp/trade, day t 1.02
- **Check:** 39 trades, 154.0 bp/trade (0.203 R), win 62%, w/o best day 72.0 bp, day t 1.45 (day-sum t 1.56); SPY up/flat/down days: 98.1 / 292.9 / 30.6 bp (n 13/15/11)
- **Verdict:** PROMISING

### `r01_eod_reversal_xs` — End-of-day reversal cross-section

- **Round / family / side:** 2 / cross-section / closing / both
- **Rules:** Baltussen-Da-Soebhag end-of-day reversal: at 15:30 rank liquid stocks by return since the open (or prior close); long the bottom quintile, short the top quintile, 15:30 -> 15:59, stop 0.25 ATR.
- **Mechanism (why it should work):** End-of-day reversal: price pressure on intraday losers/winners reverses into the close.
- **Expected conditions:** Late day; single stocks.
- **Sources:** https://arxiv.org/abs/2611.09286; https://alphaarchitect.com/end-of-trading/
- **Configs tried:** 2 `[{}, {"src": "close"}]` → selected on fit: `{"src": "close"}`
- **Fit:** 37038 trades, -7.8 bp/trade, day t -16.33
- **Check:** 18180 trades, -5.0 bp/trade (-0.059 R), win 45%, w/o best day -5.2 bp, day t -6.15 (day-sum t -6.20); SPY up/flat/down days: -5.7 / -7.3 / -1.6 bp (n 6609/5936/5635)
- **Verdict:** FAIL (fit<=0)

### `r02_eod_loser_long` — End-of-day loser long

- **Round / family / side:** 2 / closing / long
- **Rules:** Long-only end-of-day reversal: liquid stock down <= -2% from the open at 15:30 and below VWAP -> long 15:30 -> 15:59, stop 0.25 ATR.
- **Mechanism (why it should work):** Long-only version: buy intraday losers into the close.
- **Expected conditions:** Late day; single stocks.
- **Sources:** https://arxiv.org/abs/2611.09286
- **Configs tried:** 2 `[{}, {"thr": -0.03}]` → selected on fit: `{"thr": -0.03}`
- **Fit:** 6793 trades, -10.4 bp/trade, day t -4.58
- **Check:** 3003 trades, -3.4 bp/trade (-0.035 R), win 48%, w/o best day -4.5 bp, day t -2.15 (day-sum t -0.68); SPY up/flat/down days: -4.5 / 2.1 / -5.0 bp (n 472/640/1891)
- **Verdict:** FAIL (fit<=0)

### `r03_rod_momentum_gated` — Rod momentum gated

- **Round / family / side:** 2 / time-of-day / gamma / both
- **Rules:** Baltussen-Da-Lammers-Martens rest-of-day momentum: |prior close -> 15:30| >= thr -> trade its sign 15:30 -> 15:59 on SPY/QQQ/IWM + sector SPDRs; gate (negative-gamma proxy): SPY below its 20-day average close OR SPY's 09:30-15:30 range > 1.5 x its 20-day average range. Stop 0.25 ATR.
- **Mechanism (why it should work):** Rest-of-day momentum, strongest when dealers are short gamma (proxy: weak/volatile market).
- **Expected conditions:** Stress/high-range days.
- **Sources:** https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/
- **Configs tried:** 3 `[{}, {"gate": false}, {"thr": 0.01}]` → selected on fit: `{}`
- **Fit:** 2906 trades, -6.3 bp/trade, day t -3.38
- **Check:** 1352 trades, -8.1 bp/trade (-0.152 R), win 41%, w/o best day -8.5 bp, day t -4.82 (day-sum t -4.32); SPY up/flat/down days: -8.9 / -7.3 / -7.9 bp (n 453/231/668)
- **Verdict:** FAIL (fit<=0)

### `r04_vol_etp_close` — Vol etp close

- **Round / family / side:** 2 / volatility ETF / both
- **Rules:** Volatility-ETP rebalancing into the close: VXX >= +8% vs prior close at 15:30 -> long VXX 15:30-15:59; <= -6% -> short VXX. Stop 0.25 ATR.
- **Mechanism (why it should work):** Vol-ETP issuers rebalance VIX futures into the close in the direction of the day's move.
- **Expected conditions:** Big vol days; VXX.
- **Sources:** https://www.bis.org/publ/qtrpdf/r_qt1803t.htm
- **Configs tried:** 2 `[{}, {"up": 0.05, "dn": -0.05}]` → selected on fit: `{}`
- **Fit:** 65 trades, -12.6 bp/trade, day t -0.68
- **Check:** 49 trades, 23.7 bp/trade (0.126 R), win 57%, w/o best day 13.7 bp, day t 1.15 (day-sum t 1.15); SPY up/flat/down days: 29.0 / 152.6 / -9.1 bp (n 21/5/23)
- **Verdict:** FAIL (fit<=0)

### `r05_lunch_short` — Lunch short

- **Round / family / side:** 2 / time-of-day / short
- **Rules:** Lunch clock, short leg: short SPY/QQQ/IWM 11:00 -> 12:00 (variant: only if 09:50 -> 11:00 return > 0). Stop 0.25 ATR.
- **Mechanism (why it should work):** 11:00-12:00 dip in index ETFs.
- **Expected conditions:** Any; SPY/QQQ/IWM.
- **Sources:** https://quantpedia.com/lunch-effect-in-the-u-s-stock-market-indices/
- **Configs tried:** 2 `[{}, {"cond": true}]` → selected on fit: `{"cond": true}`
- **Fit:** 1487 trades, -7.4 bp/trade, day t -5.71
- **Check:** 704 trades, -6.5 bp/trade (-0.201 R), win 35%, w/o best day -7.2 bp, day t -3.79 (day-sum t -3.61); SPY up/flat/down days: -17.1 / -4.0 / 21.1 bp (n 360/227/117)
- **Verdict:** FAIL (fit<=0)

### `r06_lunch_long` — Lunch long

- **Round / family / side:** 2 / time-of-day / long
- **Rules:** Lunch clock, long leg: long SPY/QQQ/IWM 12:00 -> 14:00 (variant: only if 11:00 -> 12:00 return < 0). Stop 0.3 ATR. FOMC days excluded (14:00 statement).
- **Mechanism (why it should work):** 12:00-14:00 lift in index ETFs.
- **Expected conditions:** Any; SPY/QQQ/IWM.
- **Sources:** https://quantpedia.com/lunch-effect-in-the-u-s-stock-market-indices/
- **Configs tried:** 2 `[{}, {"cond": true}]` → selected on fit: `{"cond": true}`
- **Fit:** 1281 trades, -4.6 bp/trade, day t -2.74
- **Check:** 606 trades, -7.8 bp/trade (-0.158 R), win 43%, w/o best day -8.6 bp, day t -2.83 (day-sum t -3.11); SPY up/flat/down days: 12.5 / -1.9 / -22.9 bp (n 139/202/265)
- **Verdict:** FAIL (fit<=0)

### `r07_next_morning_letf_fade` — Next morning letf fade

- **Round / family / side:** 2 / ETF flow / fade
- **Rules:** Next-morning fade of a rebalancing-driven close: prior day |close-to-close| >= 2% and its 15:00 -> 16:00 move >= 0.5% in the same direction; today at 09:50, if price has not retraced >= 50% of that last hour, fade it: target = prior 15:00 price, stop = 09:30-09:50 extreme on the prior-day side, exit 15:55. Index + sector ETFs + LETF-heavy mega caps.
- **Mechanism (why it should work):** Rebalancing-driven closes overshoot and revert the next morning.
- **Expected conditions:** Day after a big move.
- **Sources:** https://arxiv.org/abs/2608.03703; https://alphaarchitect.com/hot-topic-does-gamma-hedging-actually-affect-stock-prices/
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 1382 trades, -11.5 bp/trade, day t -2.36
- **Check:** 514 trades, 10.8 bp/trade (-0.043 R), win 32%, w/o best day 3.3 bp, day t 0.32 (day-sum t 0.96); SPY up/flat/down days: 40.5 / 8.2 / -22.6 bp (n 196/155/163)
- **Verdict:** FAIL (fit<=0)

### `r08_single_letf_momentum` — Single letf momentum

- **Round / family / side:** 2 / ETF flow / both
- **Rules:** Single-stock leveraged-ETF rebalancing: mega caps with large 2x single-stock ETFs; |prior close -> 15:15| >= 3% -> follow 15:15 -> 15:59, stop 0.25 ATR.
- **Mechanism (why it should work):** Single-stock 2x ETFs rebalance into the close, pushing the underlying further.
- **Expected conditions:** Big-move days; mega caps with 2x ETFs.
- **Sources:** https://arxiv.org/abs/2608.03703; https://quantrocket.com/blog/leveraged-etf-intraday-momentum
- **Configs tried:** 2 `[{}, {"thr": 0.05}]` → selected on fit: `{"thr": 0.05}`
- **Fit:** 1365 trades, -2.0 bp/trade, day t -0.40
- **Check:** 745 trades, -13.0 bp/trade (-0.091 R), win 44%, w/o best day -15.6 bp, day t -2.38 (day-sum t -2.44); SPY up/flat/down days: -1.5 / -13.5 / -22.5 bp (n 278/139/328)
- **Verdict:** FAIL (fit<=0)

### `r09_vwap_side_flip` — Vwap side flip

- **Round / family / side:** 2 / VWAP / trend / both
- **Rules:** Zarattini-Aziz VWAP trend-follow: from 09:50, long after `confirm` consecutive 1-min closes above VWAP, short after `confirm` below; each position closes at the bar where the opposite confirmation completes (or 15:55); a 0.5 ATR catastrophe stop defines R. Multiple trades per day.
- **Mechanism (why it should work):** Long above VWAP, short below: rides intraday trends.
- **Expected conditions:** Trend days; QQQ/SPY.
- **Sources:** https://concretumgroup.com/volume-weighted-average-price-vwap-the-holy-grail-for-day-trading-systems/
- **Configs tried:** 2 `[{}, {"confirm": 5}]` → selected on fit: `{"confirm": 5}`
- **Fit:** 8791 trades, -3.2 bp/trade, day t 6.95
- **Check:** 4078 trades, -3.7 bp/trade (-0.058 R), win 25%, w/o best day -4.1 bp, day t 4.32 (day-sum t -3.66); SPY up/flat/down days: 0.5 / -10.1 / 0.9 bp (n 1179/1669/1230)
- **Verdict:** FAIL (fit<=0)

### `r10_buy_on_gap` — Buy on gap

- **Round / family / side:** 2 / gaps / mean reversion / long
- **Rules:** Chan buy-on-gap: liquid stocks whose open is below the prior LOW by more than 1 x sd(90-day close-to-close returns) and whose open is above the 20-day average close; buy the n most negative at 09:50, exit 15:55, stop 1 ATR. short=True is the mirror (open above prior HIGH by > 1 sd, open below the 20-day average).
- **Mechanism (why it should work):** Chan: stocks gapping far below yesterday's low in an uptrend are oversold and bounce intraday.
- **Expected conditions:** Recovery days.
- **Sources:** https://financialnoob.substack.com/p/buy-on-gap-strategy-and-its-performance
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 144 trades, 32.4 bp/trade, day t 1.49
- **Check:** 101 trades, -12.6 bp/trade (-0.032 R), win 53%, w/o best day -22.5 bp, day t -0.86 (day-sum t -0.65); SPY up/flat/down days: 46.2 / -24.6 / -48.8 bp (n 27/45/29)
- **Verdict:** FAIL

### `r10b_sell_on_gap` — Sell on gap

- **Round / family / side:** 2 / gaps / mean reversion / short
- **Rules:** Mirror of r10 (short=True): Chan buy-on-gap: liquid stocks whose open is below the prior LOW by more than 1 x sd(90-day close-to-close returns) and whose open is above the 20-day average close; buy the n most negative at 09:50, exit 15:55, stop 1 ATR. short=True is the mirror (open above prior HIGH by > 1 sd, open below the 20-day average).
- **Mechanism (why it should work):** Mirror of buy-on-gap.
- **Expected conditions:** Fade days.
- **Sources:** https://financialnoob.substack.com/p/buy-on-gap-strategy-and-its-performance
- **Configs tried:** 1 `[{"short": true}]` → selected on fit: `{"short": true}`
- **Fit:** 204 trades, -21.3 bp/trade, day t -1.34
- **Check:** 122 trades, 33.6 bp/trade (0.020 R), win 52%, w/o best day 14.2 bp, day t -0.13 (day-sum t 0.97); SPY up/flat/down days: -53.8 / 9.4 / 119.4 bp (n 42/29/51)
- **Verdict:** FAIL (fit<=0)

### `r11_ibs_next_day` — Ibs next day

- **Round / family / side:** 2 / mean reversion / daily / both
- **Rules:** Internal bar strength: yesterday's IBS = (close-low)/(high-low) < 0.10 -> long 09:50 -> 15:55 today; > 0.90 -> short. Index, sector and international ETFs. Stop 0.5 ATR.
- **Mechanism (why it should work):** Closing at the day's low (IBS<0.1) predicts a bounce; at the high, a pullback.
- **Expected conditions:** Any; ETFs.
- **Sources:** https://quantpedia.com/buy-the-panic-skip-the-euphoria-the-internal-bar-strength-effect-thirteen-years-later-2013-2026/
- **Configs tried:** 2 `[{}, {"lo": 0.05}]` → selected on fit: `{"lo": 0.05}`
- **Fit:** 2688 trades, -9.9 bp/trade, day t -2.39
- **Check:** 953 trades, -1.9 bp/trade (-0.016 R), win 45%, w/o best day -4.9 bp, day t -0.51 (day-sum t -0.35); SPY up/flat/down days: 1.8 / -7.5 / -1.3 bp (n 385/293/275)
- **Verdict:** FAIL (fit<=0)

### `r12_session_extreme_reversal` — Session extreme reversal

- **Round / family / side:** 2 / technical / fade
- **Rules:** Session-low reversal bar: after 10:00, a 5-min bar that makes a new session low and closes in its upper half -> long at the next bar, stop = session low, target = VWAP (if above) else 2R, exit 15:55. Mirror for new session highs.
- **Mechanism (why it should work):** A new session low that closes in the upper half of its bar marks rejection.
- **Expected conditions:** Range days; ETFs.
- **Sources:** https://www.tradingview.com/script/J17hSoQd-Day-Extreme-Reversal-Signals/
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 17320 trades, -6.2 bp/trade, day t -25.59
- **Check:** 8064 trades, -5.6 bp/trade (-0.534 R), win 30%, w/o best day -5.7 bp, day t -15.03 (day-sum t -13.98); SPY up/flat/down days: -5.6 / -3.5 / -7.6 bp (n 2965/2506/2593)
- **Verdict:** FAIL (fit<=0)

### `r13_flash_drop_rebound` — Flash drop rebound

- **Round / family / side:** 2 / order-flow proxy / long
- **Rules:** Push-response asymmetry: a 3-min return <= -z x (20-day std of 3-min returns) between 09:50 and 15:30 -> long at the next bar, stop = push low - 0.5 x push size, exit after 20 min (cap 15:55). One per symbol-day.
- **Mechanism (why it should work):** Liquidity refills faster after sharp drops than after sharp rises.
- **Expected conditions:** Any; index ETFs.
- **Sources:** https://arxiv.org/abs/2511.06177
- **Configs tried:** 2 `[{}, {"z": 3.0}]` → selected on fit: `{}`
- **Fit:** 721 trades, -5.2 bp/trade, day t -2.29
- **Check:** 355 trades, -2.4 bp/trade (-0.163 R), win 37%, w/o best day -4.0 bp, day t -0.71 (day-sum t -0.98); SPY up/flat/down days: 5.6 / -0.8 / -8.3 bp (n 104/87/164)
- **Verdict:** FAIL (fit<=0)

### `r14_gapdown_velocity_short` — Gapdown velocity short

- **Round / family / side:** 2 / gaps / momentum / short
- **Rules:** Gap-down velocity continuation: gap <= -0.5% and the 09:30 -> 10:00 return (in units of its 60-day std) <= z -> short at 10:00, stop = 09:30-10:00 high, exit 15:55. Index/sector ETFs and mega caps.
- **Mechanism (why it should work):** Fast early declines after a gap down show forced selling that continues.
- **Expected conditions:** Down days.
- **Sources:** https://arxiv.org/abs/2605.04004
- **Configs tried:** 2 `[{}, {"z": -1.5}]` → selected on fit: `{}`
- **Fit:** 205 trades, -37.3 bp/trade, day t 0.00
- **Check:** 119 trades, 49.0 bp/trade (0.085 R), win 51%, w/o best day 31.1 bp, day t 0.57 (day-sum t 1.40); SPY up/flat/down days: -93.1 / -113.7 / 124.1 bp (n 28/12/79)
- **Verdict:** FAIL (fit<=0)

### `r15_attention_gap_fade` — Attention gap fade

- **Round / family / side:** 2 / gaps / attention / short
- **Rules:** Attention gap-up fade: gap > max(3%, 2 x 20-day mean |overnight return|) and relvol at 09:50 > rv; from 09:50 short the first 5-min close below min(open, 09:30-09:50 low); stop = 09:30-09:50 high + 0.1 ATR; target prior close; exit 15:55.
- **Mechanism (why it should work):** Attention-driven gap-ups are overpriced at the open and fade.
- **Expected conditions:** Fade days; volatile names.
- **Sources:** https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/paying-attention-overnight-returns-and-the-hidden-cost-of-buying-at-the-open/F9AAD159B512C651F09D5D52011D88E0
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 961 trades, -5.5 bp/trade, day t -1.17
- **Check:** 578 trades, 30.3 bp/trade (0.104 R), win 56%, w/o best day 3.2 bp, day t 0.09 (day-sum t 0.99); SPY up/flat/down days: 23.3 / -6.8 / 69.0 bp (n 148/206/224)
- **Verdict:** FAIL (fit<=0)

### `r16_sector_tom_momentum` — Sector turn-of-month momentum

- **Round / family / side:** 2 / sector rotation / calendar / both
- **Rules:** Sector turn-of-month cycle: on the last session of the month rank the 9 original SPDRs by 252-day return; next session long top-3 / short bottom-3 at 09:50; sessions 2-3 of the month reversed (long bottom-3 / short top-3). Exit 15:55, stop 0.5 ATR.
- **Mechanism (why it should work):** Intramonth sector cycle: winners lead on day 1, reverse days 2-3.
- **Expected conditions:** Month turn; SPDRs.
- **Sources:** https://quantpedia.com/sectoral-intramonth-momentum-cycle/
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 594 trades, -1.9 bp/trade, day t -0.54
- **Check:** 396 trades, -2.5 bp/trade (-0.044 R), win 47%, w/o best day -3.8 bp, day t -0.61 (day-sum t -0.61); SPY up/flat/down days: 0.4 / -15.6 / 6.6 bp (n 192/108/96)
- **Verdict:** FAIL (fit<=0)

### `r17_iwm_spy_spread` — Iwm/spy spread

- **Round / family / side:** 2 / pairs / both
- **Rules:** IWM/SPY intraday spread reversion: spread = IWM return from 09:50 - SPY return from 09:50; sigma = 20-day std of the 09:50 -> 15:55 spread scaled by sqrt(elapsed/365 min). First |z| > 2.5 between 10:00 and 15:00 -> long the laggard and short the leader (two trades), exit 15:55, stop 0.35 ATR each.
- **Mechanism (why it should work):** Small vs large cap spread overshoots intraday and reverts.
- **Expected conditions:** Range days.
- **Sources:** https://www.elitetrader.com/et/threads/intraday-pair-trading.179420/
- **Configs tried:** 2 `[{}, {"z": 2.0}]` → selected on fit: `{}`
- **Fit:** 1118 trades, -3.6 bp/trade, day t -2.22
- **Check:** 474 trades, -2.3 bp/trade (-0.095 R), win 39%, w/o best day -4.3 bp, day t -0.78 (day-sum t -0.78); SPY up/flat/down days: 0.4 / -10.9 / 4.1 bp (n 176/160/138)
- **Verdict:** FAIL (fit<=0)

### `r18_real_relative_strength` — Real relative strength

- **Round / family / side:** 2 / relative strength / both
- **Rules:** Real relative strength (r/RealDayTrading): at 10:00, RRS = (stock return 09:30->10:00 - SPY return x stock ATR%/SPY ATR%) / stock ATR%. If SPY is above VWAP: long the top-n RRS stocks that are above VWAP and above the 09:30-09:50 high; if SPY is below VWAP: short the bottom-n below VWAP and below the 09:30-09:50 low. Stop 0.3 ATR, exit 15:55.
- **Mechanism (why it should work):** Stocks stronger than SPY's beta-implied move carry institutional demand.
- **Expected conditions:** Trend days; stocks.
- **Sources:** https://www.tradingview.com/script/f3A2F3yp-Relative-Strength-vs-SPY/
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 2808 trades, -7.9 bp/trade, day t -2.02
- **Check:** 1345 trades, -14.5 bp/trade (-0.128 R), win 36%, w/o best day -15.3 bp, day t -3.03 (day-sum t -3.02); SPY up/flat/down days: -3.7 / -25.1 / -16.0 bp (n 489/437/419)
- **Verdict:** FAIL (fit<=0)

### `r19_post_fomc_continuation` — Post fomc continuation

- **Round / family / side:** 2 / events / calendar / both
- **Rules:** Post-FOMC continuation: FOMC days, return 13:59 -> 14:25 >= 0.3% in size -> follow at 14:26, stop = opposite extreme of the 14:00-14:25 range, exit 15:55. SPY, QQQ, TLT, GLD, XLF.
- **Mechanism (why it should work):** The move ~25 min after the FOMC statement shows the settled reaction.
- **Expected conditions:** FOMC days.
- **Sources:** https://research.library.fordham.edu/gabelli_thesis/161
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 64 trades, -30.5 bp/trade, day t -2.12
- **Check:** 18 trades, -1.4 bp/trade (0.044 R), win 56%, w/o best day -11.5 bp, day t 0.29 (day-sum t -0.05); SPY up/flat/down days: -34.6 / -8.1 / 39.4 bp (n 8/3/7)
- **Verdict:** TOO FEW

### `r20_lead_lag_laggard` — Lead lag laggard

- **Round / family / side:** 2 / lead-lag / both
- **Rules:** Large-to-small lead-lag: every 5 min 09:50-15:30, if SPY's 5-min return exceeds z x its 20-day 5-min std, buy (sell) the sector SPDRs / IWM that moved < 30% of their beta-implied move (beta proxy = ATR% ratio) at the next bar, exit 15 min later, stop 0.25 ATR. One trade per ETF-day.
- **Mechanism (why it should work):** Large caps price news first; lagging ETFs catch up.
- **Expected conditions:** Impulse moments.
- **Sources:** https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr303.html; https://arxiv.org/abs/1111.7103
- **Configs tried:** 1 `[{}]` → selected on fit: `{}`
- **Fit:** 1739 trades, -5.2 bp/trade, day t -5.21
- **Check:** 1361 trades, -4.7 bp/trade (-0.127 R), win 42%, w/o best day -5.0 bp, day t -5.34 (day-sum t -4.89); SPY up/flat/down days: -5.2 / -6.9 / -3.0 bp (n 394/389/578)
- **Verdict:** FAIL (fit<=0)

### `t01_event_day2` — Event day2

- **Round / family / side:** 3 / events / both
- **Rules:** Post-event day 2: yesterday |gap| >= 5%, yesterday's volume >= 3x its 20-day average, and it closed in the top (bottom) 25% of its range in the gap direction. Today: long on the first 1-min close above both yesterday's close and the 09:30-10:00 high (10:00-12:00); stop = 30-min low; exit 15:55. Mirror short.
- **Mechanism (why it should work):** Post-event drift continues on day 2 when the event day closed strong.
- **Expected conditions:** Day after earnings/news.
- **Sources:** own design (outsider, from the data map / round-1 lessons); https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284
- **Configs tried:** 2 `[{}, {"gap": 0.03}]` → selected on fit: `{}`
- **Fit:** 68 trades, -0.5 bp/trade, day t 0.02
- **Check:** 37 trades, -19.6 bp/trade (-0.001 R), win 46%, w/o best day -40.5 bp, day t -0.90 (day-sum t -0.51); SPY up/flat/down days: -98.2 / 27.7 / 28.4 bp (n 14/8/15)
- **Verdict:** FAIL (fit<=0)

### `t02_inplay_trend` — Inplay trend

- **Round / family / side:** 3 / events / trend / both
- **Rules:** In-play trend continuation: at 11:00, relvol >= 3, move from the open >= k x ATR, above VWAP and in the top 20% of the day's range -> long 11:00 -> 15:55, stop = VWAP (at least 0.2 ATR away). Mirror short.
- **Mechanism (why it should work):** Heavy-volume trend stocks near their highs at 11:00 keep trending.
- **Expected conditions:** Trend days; in-play stocks.
- **Sources:** own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"rv": 2.0}]` → selected on fit: `{"rv": 2.0}`
- **Fit:** 1143 trades, -0.1 bp/trade, day t 0.21
- **Check:** 679 trades, -23.7 bp/trade (-0.135 R), win 40%, w/o best day -25.2 bp, day t -2.36 (day-sum t -2.84); SPY up/flat/down days: 2.6 / -27.4 / -43.9 bp (n 238/162/279)
- **Verdict:** FAIL (fit<=0)

### `t03_breakaway_gap` — Breakaway gap

- **Round / family / side:** 3 / events / breakout / both
- **Rules:** Breakaway gap: open above the prior 20-day high with gap >= 2% and relvol(09:45) >= 2; at 09:45 long if the price is above the 15-min range midpoint; stop = 15-min low; exit 15:55. Mirror short below the 20-day low.
- **Mechanism (why it should work):** Gaps out of a 20-day range on volume start new trends.
- **Expected conditions:** News days.
- **Sources:** own design (outsider, from the data map / round-1 lessons); retail practitioner rules as commonly described (r/Daytrading, r/RealDayTrading, TradingView scripts; reddit.com fetches were blocked here)
- **Configs tried:** 2 `[{}, {"gap": 0.04}]` → selected on fit: `{}`
- **Fit:** 791 trades, -17.3 bp/trade, day t 1.00
- **Check:** 545 trades, -21.0 bp/trade (-0.134 R), win 38%, w/o best day -42.7 bp, day t -1.69 (day-sum t -0.51); SPY up/flat/down days: -92.8 / 6.9 / 50.2 bp (n 233/127/185)
- **Verdict:** FAIL (fit<=0)

### `t04_20d_breakout` — 20-day breakout

- **Round / family / side:** 3 / breakout / both
- **Rules:** Intraday 20-day breakout: opened inside the prior 20-day range; first 1-min close above the 20-day high between 10:00 and 14:30 with relvol >= 2 at 10:00 -> long, stop 0.5 ATR, exit 15:55. Mirror short at the 20-day low.
- **Mechanism (why it should work):** Intraday 20-day breakouts on volume attract trend followers.
- **Expected conditions:** Trend days.
- **Sources:** own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{}`
- **Fit:** 1602 trades, 3.9 bp/trade, day t 0.99
- **Check:** 782 trades, -14.8 bp/trade (-0.080 R), win 41%, w/o best day -17.1 bp, day t -1.58 (day-sum t -1.76); SPY up/flat/down days: -23.1 / -19.4 / -4.4 bp (n 265/211/306)
- **Verdict:** FAIL

### `t05_vxx_gap_fade` — Vxx gap fade

- **Round / family / side:** 3 / volatility ETF / short
- **Rules:** VXX gap-and-fade: VXX gaps up >= 5% and trades below its open at 10:30 -> short VXX 10:30 -> 15:55, stop = high of day.
- **Mechanism (why it should work):** VXX gaps that fail below the open show stress fading.
- **Expected conditions:** Calming days after stress.
- **Sources:** https://sentimentrader.com/blog/whiplash
- **Configs tried:** 2 `[{}, {"gap": 0.03}]` → selected on fit: `{}`
- **Fit:** 13 trades, 98.7 bp/trade, day t 0.76
- **Check:** 13 trades, -53.7 bp/trade (-0.376 R), win 31%, w/o best day -97.9 bp, day t -0.78 (day-sum t -0.78); SPY up/flat/down days: 73.4 / -175.1 / -255.9 bp (n 7/4/2)
- **Verdict:** TOO FEW

### `t06_big_gapdown_etf_bounce` — Big gapdown etf bounce

- **Round / family / side:** 3 / gaps / market / long
- **Rules:** Big market gap-down bounce: index/sector ETF gaps <= -1.5%; at 10:00 long if the 10:00 price is above the 30-min range midpoint; stop = 30-min low; exit 15:55.
- **Mechanism (why it should work):** Big market gap-downs that hold above the opening-range midpoint bounce as dip buyers step in.
- **Expected conditions:** Recovery days; index/sector ETFs.
- **Sources:** https://arxiv.org/abs/2307.11012; own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"gap": -0.01}]` → selected on fit: `{}`
- **Fit:** 209 trades, 28.9 bp/trade, day t -0.02
- **Check:** 134 trades, 27.9 bp/trade (0.185 R), win 57%, w/o best day 15.0 bp, day t 0.64 (day-sum t 1.30); SPY up/flat/down days: 103.8 / -22.7 / -73.8 bp (n 67/34/33)
- **Verdict:** FAIL

### `t07_event_gap_failure` — Event gap failure

- **Round / family / side:** 3 / events / gaps / fade
- **Rules:** Event-gap failure: |gap| >= 5% with relvol(09:45) >= 5, but between 09:45 and 10:30 a 1-min close back through the day's open against the gap -> trade against the gap, stop = day extreme on the gap side, exit 15:55.
- **Mechanism (why it should work):** Event gaps that trade back through the open have failed and reverse.
- **Expected conditions:** News days that fade.
- **Sources:** https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/paying-attention-overnight-returns-and-the-hidden-cost-of-buying-at-the-open/F9AAD159B512C651F09D5D52011D88E0; own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{}`
- **Fit:** 310 trades, 18.6 bp/trade, day t 0.75
- **Check:** 165 trades, -5.4 bp/trade (-0.003 R), win 46%, w/o best day -10.1 bp, day t 0.12 (day-sum t -0.23); SPY up/flat/down days: 29.7 / -32.0 / -12.4 bp (n 53/55/57)
- **Verdict:** FAIL — derived after seeing s51 check (not independent)

### `t08_leaders_strong_tape` — Leaders strong tape

- **Round / family / side:** 3 / relative strength / both
- **Rules:** Leaders on a strong tape: at 10:30, if SPY is up >= 0.5% from its prior close and above VWAP, buy the n stocks with the largest return since the open (relvol >= 2, above VWAP); stop = VWAP (>= 0.2 ATR away); exit 15:55. Mirror short on a weak tape.
- **Mechanism (why it should work):** On strong (weak) tapes the leaders (laggards) keep leading.
- **Expected conditions:** Trend days.
- **Sources:** https://www.tradingview.com/script/f3A2F3yp-Relative-Strength-vs-SPY/; own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"n": 5}]` → selected on fit: `{"n": 5}`
- **Fit:** 945 trades, -2.5 bp/trade, day t 0.53
- **Check:** 404 trades, -13.0 bp/trade (-0.055 R), win 36%, w/o best day -18.0 bp, day t -1.58 (day-sum t -1.12); SPY up/flat/down days: -1.7 / -35.0 / -14.2 bp (n 176/82/146)
- **Verdict:** FAIL (fit<=0)

### `t09_range_expansion_index` — Range expansion index

- **Round / family / side:** 3 / opening range / volatility / both
- **Rules:** Wide opening range on index ETFs: 09:30-10:00 range >= 1.5 x its 20-day average -> at 10:00 trade in the direction of the 10:00 price vs the open, stop = 30-min range midpoint, exit 15:55. SPY, QQQ, IWM, SMH.
- **Mechanism (why it should work):** Wide opening ranges start trend days.
- **Expected conditions:** High-vol days; index ETFs.
- **Sources:** https://www.elitetrader.com/et/threads/opening-range-breakout-crabel-method.72968/; own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"k": 2.0}]` → selected on fit: `{}`
- **Fit:** 385 trades, 1.4 bp/trade, day t 0.60
- **Check:** 227 trades, -7.7 bp/trade (-0.415 R), win 25%, w/o best day -13.5 bp, day t -1.66 (day-sum t -0.90); SPY up/flat/down days: 0.4 / -30.0 / -6.9 bp (n 105/41/81)
- **Verdict:** FAIL

### `t10_event_gap_vwap_pullback` — Event gap vwap pullback

- **Round / family / side:** 3 / events / VWAP / both
- **Rules:** Event-gap VWAP pullback: |gap| >= 5% and relvol(09:45) >= 5; first touch of VWAP from the gap side between 10:00 and 13:00 -> enter in the gap direction at the next bar, stop 0.5 ATR beyond VWAP, exit 15:55.
- **Mechanism (why it should work):** Event gaps pull back to VWAP and resume.
- **Expected conditions:** News days.
- **Sources:** own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{"rv": 3.0}`
- **Fit:** 804 trades, -29.7 bp/trade, day t -1.01
- **Check:** 436 trades, -5.0 bp/trade (-0.131 R), win 32%, w/o best day -11.0 bp, day t -0.85 (day-sum t -0.36); SPY up/flat/down days: -65.6 / -4.7 / 51.6 bp (n 151/124/161)
- **Verdict:** FAIL (fit<=0) — derived after seeing s51 check (not independent)

### `t11_momentum_followthrough` — Momentum followthrough

- **Round / family / side:** 3 / momentum / both
- **Rules:** Two-day momentum: yesterday's return >= 2 x ATR% and today gaps up >= 1% -> long on the first close above the 15-min high (09:45-11:00), stop = 15-min low, exit 15:55. Mirror short.
- **Mechanism (why it should work):** A big day followed by a gap in the same direction shows persistent demand.
- **Expected conditions:** Trend continuation.
- **Sources:** own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"k": 1.5}]` → selected on fit: `{"k": 1.5}`
- **Fit:** 615 trades, -12.6 bp/trade, day t -0.43
- **Check:** 338 trades, -22.4 bp/trade (-0.114 R), win 43%, w/o best day -59.4 bp, day t -3.26 (day-sum t -0.84); SPY up/flat/down days: -37.4 / -65.4 / 6.1 bp (n 100/74/164)
- **Verdict:** FAIL (fit<=0)

### `t12_event_gap_long_only` — Event gap long only

- **Round / family / side:** 3 / events / gaps / long
- **Rules:** Earnings-type gap-UP drift only (the long half of s51, with an extra trigger window): gap >= 5%, relvol(09:45) >= 5; first 1-min close above the 15-min high between 09:45 and 11:00 -> long, stop = 15-min low, exit 15:55.
- **Mechanism (why it should work):** Long half of s51 with a 15-min trigger.
- **Expected conditions:** News/earnings gap-ups.
- **Sources:** https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4729284; own design (outsider, from the data map / round-1 lessons)
- **Configs tried:** 2 `[{}, {"rv": 3.0}]` → selected on fit: `{}`
- **Fit:** 107 trades, 47.2 bp/trade, day t 0.39
- **Check:** 53 trades, 61.6 bp/trade (0.025 R), win 51%, w/o best day -6.7 bp, day t 0.94 (day-sum t 0.76); SPY up/flat/down days: 49.3 / 145.9 / -65.5 bp (n 20/21/12)
- **Verdict:** FAIL — derived after seeing s51 check (not independent)
