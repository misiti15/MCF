# SWARM_1207 lane A (intraday price path) - pre-registration

Educational only - not financial advice. Research only (no orders, no config / ledger / assignment changes).
Registered 2026-12-07 BEFORE any scoring. Code: `families.py` (trigger definitions, exactly what is scored), `run_a.py`.

## Design

- 21 trigger families, 206 triggers, all on the harness snapshot panels (point-in-time columns only; derived columns in `families.add_cols` use only known-at-t columns).
- Each trigger is scored on 8 configs: side +1 and side -1 x outcomes (rest-of-day dir), (next-60-min dir), (next-day close dir), (rest-of-day first touch of +-0.5 ATR, `touch05`).
- F22 layers: for each of the 21 families, the best T3 config by z_dm (n >= 100) gets 4 standard layers (market aligned / rvol >= 1.5 / on the side's side of VWAP / 20-day trend aligned), same side, horizon, outcome -> 84 configs.
- **Total configs N = 206 x 8 + 21 x 4 = 1732. Deflated bar = sqrt(2 ln N) = 3.86.**
- Universe: harness default (price >= $5, adv20 >= $2M, ATR 0.3-25% of price); F19 = index / sector ETFs only (base rate in the same ETF universe).
- Flow: score every config on T3 only. T3 pass = z_dm >= deflated bar and n >= 100. Only T3 passes are taken to T2 and then 2024-26 (X). Verdicts by `swarmlib.classify` (RELIABLE / PROMISING / NOISE). Headline hit = X.
- Every config gets a library.jsonl line (T3-only lines for configs that did not pass T3). Stop 1 ATR, LR8 costs, options view from the harness.
- Not selected on green-day % or smoothness. Size patterns (range only) belong to other lanes; lane A scores direction / first-touch.
- Honest gap: true 'consecutive 5-min bars' needs bar-level data not in the panels; F16 uses a 30/60-min persistence proxy and is labelled as such.

## Families

### F01_move_pct_60m (18 triggers x 8 = 144 configs)
Mechanism: Hourly % moves either keep going (order-flow momentum) or snap back (liquidity-driven overshoot); owner's own shape.

- `F01_1100_-200_-100` @ 1100: fell 1-2% between 10:00-11:00
- `F01_1100_-100_-50` @ 1100: fell 0.5-1% between 10:00-11:00
- `F01_1100_-50_-25` @ 1100: fell 0.25-0.5% between 10:00-11:00
- `F01_1100_25_50` @ 1100: rose 0.25-0.5% between 10:00-11:00
- `F01_1100_50_100` @ 1100: rose 0.5-1% between 10:00-11:00
- `F01_1100_100_200` @ 1100: rose 1-2% between 10:00-11:00
- `F01_1200_-200_-100` @ 1200: fell 1-2% between 11:00-12:00
- `F01_1200_-100_-50` @ 1200: fell 0.5-1% between 11:00-12:00
- `F01_1200_-50_-25` @ 1200: fell 0.25-0.5% between 11:00-12:00
- `F01_1200_25_50` @ 1200: rose 0.25-0.5% between 11:00-12:00
- `F01_1200_50_100` @ 1200: rose 0.5-1% between 11:00-12:00
- `F01_1200_100_200` @ 1200: rose 1-2% between 11:00-12:00
- `F01_1400_-200_-100` @ 1400: fell 1-2% between 13:00-14:00
- `F01_1400_-100_-50` @ 1400: fell 0.5-1% between 13:00-14:00
- `F01_1400_-50_-25` @ 1400: fell 0.25-0.5% between 13:00-14:00
- `F01_1400_25_50` @ 1400: rose 0.25-0.5% between 13:00-14:00
- `F01_1400_50_100` @ 1400: rose 0.5-1% between 13:00-14:00
- `F01_1400_100_200` @ 1400: rose 1-2% between 13:00-14:00

### F02_move_atr_60m (12 triggers x 8 = 96 configs)
Mechanism: Volatility-scaled hourly moves: large moves relative to a name's own range carry information (momentum) or exhaustion.

- `F02_1100_-9_-1` @ 1100: last-60-min move -9..-1 ATR at 1100
- `F02_1100_-1_-0.5` @ 1100: last-60-min move -1..-0.5 ATR at 1100
- `F02_1100_0.5_1` @ 1100: last-60-min move 0.5..1 ATR at 1100
- `F02_1100_1_9` @ 1100: last-60-min move 1..9 ATR at 1100
- `F02_1300_-9_-1` @ 1300: last-60-min move -9..-1 ATR at 1300
- `F02_1300_-1_-0.5` @ 1300: last-60-min move -1..-0.5 ATR at 1300
- `F02_1300_0.5_1` @ 1300: last-60-min move 0.5..1 ATR at 1300
- `F02_1300_1_9` @ 1300: last-60-min move 1..9 ATR at 1300
- `F02_1500_-9_-1` @ 1500: last-60-min move -9..-1 ATR at 1500
- `F02_1500_-1_-0.5` @ 1500: last-60-min move -1..-0.5 ATR at 1500
- `F02_1500_0.5_1` @ 1500: last-60-min move 0.5..1 ATR at 1500
- `F02_1500_1_9` @ 1500: last-60-min move 1..9 ATR at 1500

### F03_open_drive (6 triggers x 8 = 48 configs)
Mechanism: The first 30 min shows where institutional demand is; strong open drives persist, weak ones fade.

- `F03_-9_-1` @ 1000: 09:30-10:00 move -9..-1 ATR from the open
- `F03_-1_-0.5` @ 1000: 09:30-10:00 move -1..-0.5 ATR from the open
- `F03_-0.5_-0.25` @ 1000: 09:30-10:00 move -0.5..-0.25 ATR from the open
- `F03_0.25_0.5` @ 1000: 09:30-10:00 move 0.25..0.5 ATR from the open
- `F03_0.5_1` @ 1000: 09:30-10:00 move 0.5..1 ATR from the open
- `F03_1_9` @ 1000: 09:30-10:00 move 1..9 ATR from the open

### F04_opening_range (12 triggers x 8 = 96 configs)
Mechanism: Opening-range breaks mark a shift in who controls the auction; failed breaks trap breakout traders who then exit.

- `F04_1030_brkup` @ 1030: above 10:00 OR high by 0-0.25 ATR
- `F04_1030_brkup_strong` @ 1030: above 10:00 OR high by >= 0.25 ATR
- `F04_1030_brkdn` @ 1030: below 10:00 OR low by 0-0.25 ATR
- `F04_1030_brkdn_strong` @ 1030: below 10:00 OR low by >= 0.25 ATR
- `F04_1030_failup` @ 1030: broke OR high by >= 0.1 ATR, now back below it
- `F04_1030_faildn` @ 1030: broke OR low by >= 0.1 ATR, now back above it
- `F04_1100_brkup` @ 1100: above 10:00 OR high by 0-0.25 ATR
- `F04_1100_brkup_strong` @ 1100: above 10:00 OR high by >= 0.25 ATR
- `F04_1100_brkdn` @ 1100: below 10:00 OR low by 0-0.25 ATR
- `F04_1100_brkdn_strong` @ 1100: below 10:00 OR low by >= 0.25 ATR
- `F04_1100_failup` @ 1100: broke OR high by >= 0.1 ATR, now back below it
- `F04_1100_faildn` @ 1100: broke OR low by >= 0.1 ATR, now back above it

### F05_vwap (12 triggers x 8 = 96 configs)
Mechanism: VWAP is the day's average institutional price; holding / reclaiming it shows buyers absorbing, losing it shows distribution.

- `F05_1030_ext_up` @ 1030: > +0.5 ATR above VWAP
- `F05_1030_ext_dn` @ 1030: < -0.5 ATR below VWAP
- `F05_1030_reclaim` @ 1030: gapped down >= 0.3 ATR, now above open and VWAP
- `F05_1030_loss` @ 1030: gapped up >= 0.3 ATR, now below open and VWAP
- `F05_1200_ext_up` @ 1200: > +0.5 ATR above VWAP
- `F05_1200_ext_dn` @ 1200: < -0.5 ATR below VWAP
- `F05_1200_reclaim` @ 1200: gapped down >= 0.3 ATR, now above open and VWAP
- `F05_1200_loss` @ 1200: gapped up >= 0.3 ATR, now below open and VWAP
- `F05_1400_ext_up` @ 1400: > +0.5 ATR above VWAP
- `F05_1400_ext_dn` @ 1400: < -0.5 ATR below VWAP
- `F05_1400_reclaim` @ 1400: gapped down >= 0.3 ATR, now above open and VWAP
- `F05_1400_loss` @ 1400: gapped up >= 0.3 ATR, now below open and VWAP

### F06_hod_lod_timing (8 triggers x 8 = 64 configs)
Mechanism: An early extreme that holds for 45+ minutes often marks the day's high/low (reversal days); fresh extremes show momentum.

- `F06_1030_newhigh` @ 1030: high of day made in the last 5 min, range >= 0.5 ATR
- `F06_1030_newlow` @ 1030: low of day made in the last 5 min, range >= 0.5 ATR
- `F06_1030_earlytop` @ 1030: high of day set >= 45 min ago, price in lower half of range
- `F06_1030_earlybot` @ 1030: low of day set >= 45 min ago, price in upper half of range
- `F06_1100_newhigh` @ 1100: high of day made in the last 5 min, range >= 0.5 ATR
- `F06_1100_newlow` @ 1100: low of day made in the last 5 min, range >= 0.5 ATR
- `F06_1100_earlytop` @ 1100: high of day set >= 45 min ago, price in lower half of range
- `F06_1100_earlybot` @ 1100: low of day set >= 45 min ago, price in upper half of range

### F07_trend_day (6 triggers x 8 = 48 configs)
Mechanism: Trend days close near their extreme: a stock pinned at its high/low on a wide range by midday tends to finish there.

- `F07_1200_trendup` @ 1200: near the high (pos > 0.85) on a wide range (>= 1 ATR)
- `F07_1200_trenddn` @ 1200: near the low (pos < 0.15) on a wide range (>= 1 ATR)
- `F07_1300_trendup` @ 1300: near the high (pos > 0.85) on a wide range (>= 1 ATR)
- `F07_1300_trenddn` @ 1300: near the low (pos < 0.15) on a wide range (>= 1 ATR)
- `F07_1400_trendup` @ 1400: near the high (pos > 0.85) on a wide range (>= 1 ATR)
- `F07_1400_trenddn` @ 1400: near the low (pos < 0.15) on a wide range (>= 1 ATR)

### F08_gap_fill (12 triggers x 8 = 96 configs)
Mechanism: Gaps that start filling early tend to keep filling (overnight overreaction); gaps that extend are information-driven.

- `F08_1000_gu_extend` @ 1000: gap up >= 1%, still above the open
- `F08_1000_gu_half` @ 1000: gap up >= 1%, 40-90% of the gap filled
- `F08_1000_gu_filled` @ 1000: gap up >= 1%, gap fully filled (below prior close)
- `F08_1000_gd_extend` @ 1000: gap down >= 1%, still below the open
- `F08_1000_gd_half` @ 1000: gap down >= 1%, 40-90% of the gap filled
- `F08_1000_gd_filled` @ 1000: gap down >= 1%, gap fully filled (above prior close)
- `F08_1030_gu_extend` @ 1030: gap up >= 1%, still above the open
- `F08_1030_gu_half` @ 1030: gap up >= 1%, 40-90% of the gap filled
- `F08_1030_gu_filled` @ 1030: gap up >= 1%, gap fully filled (below prior close)
- `F08_1030_gd_extend` @ 1030: gap down >= 1%, still below the open
- `F08_1030_gd_half` @ 1030: gap down >= 1%, 40-90% of the gap filled
- `F08_1030_gd_filled` @ 1030: gap down >= 1%, gap fully filled (above prior close)

### F09_midday_reversal (8 triggers x 8 = 64 configs)
Mechanism: Midday counter-moves after a morning trend are either profit-taking (trend resumes) or a real turn (lunch reversal).

- `F09_1300_up_pullback` @ 1300: up >= 0.5 ATR from open, last hour down >= 0.3 ATR
- `F09_1300_up_pullback_big` @ 1300: up >= 1 ATR from open, last hour down >= 0.5 ATR
- `F09_1300_dn_bounce` @ 1300: down >= 0.5 ATR from open, last hour up >= 0.3 ATR
- `F09_1300_dn_bounce_big` @ 1300: down >= 1 ATR from open, last hour up >= 0.5 ATR
- `F09_1400_up_pullback` @ 1400: up >= 0.5 ATR from open, last hour down >= 0.3 ATR
- `F09_1400_up_pullback_big` @ 1400: up >= 1 ATR from open, last hour down >= 0.5 ATR
- `F09_1400_dn_bounce` @ 1400: down >= 0.5 ATR from open, last hour up >= 0.3 ATR
- `F09_1400_dn_bounce_big` @ 1400: down >= 1 ATR from open, last hour up >= 0.5 ATR

### F10_late_momentum (8 triggers x 8 = 64 configs)
Mechanism: Late-day flows (index rebalancing, MOC imbalances, short covering) extend the afternoon move into the close.

- `F10_1500_up03` @ 1500: 14:00-15:00 up 0.3-0.6 ATR
- `F10_1500_up06` @ 1500: 14:00-15:00 up >= 0.6 ATR
- `F10_1500_dn03` @ 1500: 14:00-15:00 down 0.3-0.6 ATR
- `F10_1500_dn06` @ 1500: 14:00-15:00 down >= 0.6 ATR
- `F10_1500_up_day_up` @ 1500: up >= 0.5 ATR on the day and 14:00-15:00 up >= 0.3 ATR
- `F10_1500_dn_day_dn` @ 1500: down >= 0.5 ATR on the day and 14:00-15:00 down >= 0.3 ATR
- `F10_1500_up_day_dn` @ 1500: up >= 0.5 ATR on the day, 14:00-15:00 down >= 0.3 ATR
- `F10_1500_dn_day_up` @ 1500: down >= 0.5 ATR on the day, 14:00-15:00 up >= 0.3 ATR

### F11_rel_strength (12 triggers x 8 = 96 configs)
Mechanism: Relative strength vs the market reveals stock-specific demand that persists (institutional accumulation over the day).

- `F11_1030_rs_p2` @ 1030: outperforming SPY by >= 2% since prior close
- `F11_1030_rs_p1` @ 1030: outperforming SPY by 1-2%
- `F11_1030_rs_m1` @ 1030: underperforming SPY by 1-2%
- `F11_1030_rs_m2` @ 1030: underperforming SPY by >= 2%
- `F11_1030_strong_weak_tape` @ 1030: SPY down >= 0.5%, stock up and >= 1% better than SPY
- `F11_1030_weak_strong_tape` @ 1030: SPY up >= 0.5%, stock down and >= 1% worse than SPY
- `F11_1200_rs_p2` @ 1200: outperforming SPY by >= 2% since prior close
- `F11_1200_rs_p1` @ 1200: outperforming SPY by 1-2%
- `F11_1200_rs_m1` @ 1200: underperforming SPY by 1-2%
- `F11_1200_rs_m2` @ 1200: underperforming SPY by >= 2%
- `F11_1200_strong_weak_tape` @ 1200: SPY down >= 0.5%, stock up and >= 1% better than SPY
- `F11_1200_weak_strong_tape` @ 1200: SPY up >= 0.5%, stock down and >= 1% worse than SPY

### F12_volume_surge (12 triggers x 8 = 96 configs)
Mechanism: Moves on heavy early volume reflect real information/flow and persist; moves on thin volume are noise and fade.

- `F12_1000_rv3_up` @ 1000: volume >= 3x normal so far, up from open
- `F12_1000_rv3_dn` @ 1000: volume >= 3x normal so far, down from open
- `F12_1000_rv2_up` @ 1000: volume 2-3x normal, up >= 0.25 ATR from open
- `F12_1000_rv2_dn` @ 1000: volume 2-3x normal, down >= 0.25 ATR from open
- `F12_1000_rvlo_up` @ 1000: volume < 0.6x normal, up >= 0.25 ATR from open
- `F12_1000_rvlo_dn` @ 1000: volume < 0.6x normal, down >= 0.25 ATR from open
- `F12_1030_rv3_up` @ 1030: volume >= 3x normal so far, up from open
- `F12_1030_rv3_dn` @ 1030: volume >= 3x normal so far, down from open
- `F12_1030_rv2_up` @ 1030: volume 2-3x normal, up >= 0.25 ATR from open
- `F12_1030_rv2_dn` @ 1030: volume 2-3x normal, down >= 0.25 ATR from open
- `F12_1030_rvlo_up` @ 1030: volume < 0.6x normal, up >= 0.25 ATR from open
- `F12_1030_rvlo_dn` @ 1030: volume < 0.6x normal, down >= 0.25 ATR from open

### F13_nr7_breakout (8 triggers x 8 = 64 configs)
Mechanism: Volatility contraction precedes expansion; the first break of a narrow day shows the direction of the expansion.

- `F13_1000_nr7_up` @ 1000: yesterday NR7, now above prior-day high
- `F13_1000_nr7_dn` @ 1000: yesterday NR7, now below prior-day low
- `F13_1000_tiny_up` @ 1000: prior range < 0.6 ATR, now above prior-day high
- `F13_1000_tiny_dn` @ 1000: prior range < 0.6 ATR, now below prior-day low
- `F13_1030_nr7_up` @ 1030: yesterday NR7, now above prior-day high
- `F13_1030_nr7_dn` @ 1030: yesterday NR7, now below prior-day low
- `F13_1030_tiny_up` @ 1030: prior range < 0.6 ATR, now above prior-day high
- `F13_1030_tiny_dn` @ 1030: prior range < 0.6 ATR, now below prior-day low

### F14_prior_day_levels (12 triggers x 8 = 96 configs)
Mechanism: Prior-day high/low are widely watched levels; failed breaks trap traders (reversal), clean breaks attract follow-through.

- `F14_1030_pdh_fail` @ 1030: traded above prior-day high by >= 0.1 ATR, now back below it
- `F14_1030_pdh_hold` @ 1030: >= 0.25 ATR above prior-day high
- `F14_1030_pdl_fail` @ 1030: traded below prior-day low by >= 0.1 ATR, now back above it
- `F14_1030_pdl_hold` @ 1030: >= 0.25 ATR below prior-day low
- `F14_1100_pdh_fail` @ 1100: traded above prior-day high by >= 0.1 ATR, now back below it
- `F14_1100_pdh_hold` @ 1100: >= 0.25 ATR above prior-day high
- `F14_1100_pdl_fail` @ 1100: traded below prior-day low by >= 0.1 ATR, now back above it
- `F14_1100_pdl_hold` @ 1100: >= 0.25 ATR below prior-day low
- `F14_1200_pdh_fail` @ 1200: traded above prior-day high by >= 0.1 ATR, now back below it
- `F14_1200_pdh_hold` @ 1200: >= 0.25 ATR above prior-day high
- `F14_1200_pdl_fail` @ 1200: traded below prior-day low by >= 0.1 ATR, now back above it
- `F14_1200_pdl_hold` @ 1200: >= 0.25 ATR below prior-day low

### F15_round_numbers (8 triggers x 8 = 64 configs)
Mechanism: Resting orders cluster at round prices, acting as support just above and resistance just below.

- `F15_1100_above10` @ 1100: 0-0.15 ATR above a $10 level (price >= $20)
- `F15_1100_below10` @ 1100: 0-0.15 ATR below a $10 level (price >= $20)
- `F15_1100_above100` @ 1100: 0-0.3 ATR above a $50/$100 level (price >= $40)
- `F15_1100_below100` @ 1100: 0-0.3 ATR below a $50/$100 level (price >= $40)
- `F15_1300_above10` @ 1300: 0-0.15 ATR above a $10 level (price >= $20)
- `F15_1300_below10` @ 1300: 0-0.15 ATR below a $10 level (price >= $20)
- `F15_1300_above100` @ 1300: 0-0.3 ATR above a $50/$100 level (price >= $40)
- `F15_1300_below100` @ 1300: 0-0.3 ATR below a $50/$100 level (price >= $40)

### F16_persistence_proxy (8 triggers x 8 = 64 configs)
Mechanism: Steady one-way pressure (proxy for consecutive same-direction bars) signals a patient buyer/seller still working; a stall signals they are done.

- `F16_1100_push_up` @ 1100: persistent push up: last 30 and 60 min up (>= 0.2 / 0.3 ATR) and at the high
- `F16_1100_push_dn` @ 1100: persistent push down: last 30 and 60 min down and at the low
- `F16_1100_stall_up` @ 1100: up >= 0.3 ATR over 60 min but flat/down last 30 (stall)
- `F16_1100_stall_dn` @ 1100: down >= 0.3 ATR over 60 min but flat/up last 30 (stall)
- `F16_1400_push_up` @ 1400: persistent push up: last 30 and 60 min up (>= 0.2 / 0.3 ATR) and at the high
- `F16_1400_push_dn` @ 1400: persistent push down: last 30 and 60 min down and at the low
- `F16_1400_stall_up` @ 1400: up >= 0.3 ATR over 60 min but flat/down last 30 (stall)
- `F16_1400_stall_dn` @ 1400: down >= 0.3 ATR over 60 min but flat/up last 30 (stall)

### F17_multiday_turn (8 triggers x 8 = 64 configs)
Mechanism: Intraday turns against a multi-day run show the run's exhaustion (short-term mean reversion over days).

- `F17_1030_losestreak_up` @ 1030: >= 3 down closes in a row, today up >= 0.3 ATR from open
- `F17_1030_winstreak_dn` @ 1030: >= 3 up closes in a row, today down >= 0.3 ATR from open
- `F17_1030_r5dn_up` @ 1030: down >= 8% over 5 days, today up >= 0.3 ATR from open
- `F17_1030_r20up_dn` @ 1030: up >= 20% over 20 days, today down >= 0.3 ATR from open
- `F17_1200_losestreak_up` @ 1200: >= 3 down closes in a row, today up >= 0.3 ATR from open
- `F17_1200_winstreak_dn` @ 1200: >= 3 up closes in a row, today down >= 0.3 ATR from open
- `F17_1200_r5dn_up` @ 1200: down >= 8% over 5 days, today up >= 0.3 ATR from open
- `F17_1200_r20up_dn` @ 1200: up >= 20% over 20 days, today down >= 0.3 ATR from open

### F18_breadth_divergence (8 triggers x 8 = 64 configs)
Mechanism: A stock fighting the whole market's direction either has a strong private reason (persists) or catches up later.

- `F18_1030_laggard_strong` @ 1030: breadth above VWAP >= 70%, stock below VWAP by >= 0.2 ATR
- `F18_1030_leader_weak` @ 1030: breadth above VWAP <= 30%, stock above VWAP by >= 0.2 ATR
- `F18_1030_spy_up_stock_up` @ 1030: SPY and stock both >= 0.3 ATR above VWAP
- `F18_1030_spy_dn_stock_dn` @ 1030: SPY and stock both >= 0.3 ATR below VWAP
- `F18_1200_laggard_strong` @ 1200: breadth above VWAP >= 70%, stock below VWAP by >= 0.2 ATR
- `F18_1200_leader_weak` @ 1200: breadth above VWAP <= 30%, stock above VWAP by >= 0.2 ATR
- `F18_1200_spy_up_stock_up` @ 1200: SPY and stock both >= 0.3 ATR above VWAP
- `F18_1200_spy_dn_stock_dn` @ 1200: SPY and stock both >= 0.3 ATR below VWAP

### F19_index_etf (8 triggers x 8 = 64 configs)
Mechanism: Index/sector ETFs move on macro flows; dealer hedging and rebalancing create intraday continuation or reversion in them.

- `F19_1000_up` @ 1000 [ETF universe]: ETF up >= 0.5 ATR 09:30-10:00
- `F19_1000_dn` @ 1000 [ETF universe]: ETF down >= 0.5 ATR 09:30-10:00
- `F19_1100_up` @ 1100 [ETF universe]: ETF up >= 0.4 ATR 10:00-11:00
- `F19_1100_dn` @ 1100 [ETF universe]: ETF down >= 0.4 ATR 10:00-11:00
- `F19_1400_up` @ 1400 [ETF universe]: ETF up >= 0.3 ATR 13:00-14:00
- `F19_1400_dn` @ 1400 [ETF universe]: ETF down >= 0.3 ATR 13:00-14:00
- `F19_1030_gd_reclaim` @ 1030 [ETF universe]: ETF gapped down >= 0.3 ATR, back above open and VWAP at 10:30
- `F19_1030_gu_loss` @ 1030 [ETF universe]: ETF gapped up >= 0.3 ATR, below open and VWAP at 10:30

### F20_exhaustion (8 triggers x 8 = 64 configs)
Mechanism: Moves already far beyond a normal day's range exhaust the available liquidity and tend to stall or revert.

- `F20_1100_wide_top` @ 1100: range >= 1.5 ATR already, price in top 10%
- `F20_1100_wide_bot` @ 1100: range >= 1.5 ATR already, price in bottom 10%
- `F20_1100_ext_up` @ 1100: >= 2 ATR above prior close
- `F20_1100_ext_dn` @ 1100: >= 2 ATR below prior close
- `F20_1300_wide_top` @ 1300: range >= 1.5 ATR already, price in top 10%
- `F20_1300_wide_bot` @ 1300: range >= 1.5 ATR already, price in bottom 10%
- `F20_1300_ext_up` @ 1300: >= 2 ATR above prior close
- `F20_1300_ext_dn` @ 1300: >= 2 ATR below prior close

### F21_owner_fall_10_11 (12 triggers x 8 = 96 configs)
Mechanism: Owner's example: a 10:00-11:00 drop in a stock that is otherwise strong (above VWAP, up-trend, market up) is a liquidity dip that tends to recover by the close.

- `F21_10_plain` @ 1100: fell 0.5-1% between 10:00 and 11:00
- `F21_10_abvvwap` @ 1100: fell 0.5-1% between 10:00 and 11:00, still above VWAP
- `F21_10_spydn` @ 1100: fell 0.5-1% between 10:00 and 11:00, SPY below its open
- `F21_10_spyup` @ 1100: fell 0.5-1% between 10:00 and 11:00, SPY above its open
- `F21_10_hivol` @ 1100: fell 0.5-1% between 10:00 and 11:00, heavy volume (rvol >= 1.5)
- `F21_10_uptrend` @ 1100: fell 0.5-1% between 10:00 and 11:00, up >= 5% over 20 days
- `F21_20_plain` @ 1100: fell 1-2% between 10:00 and 11:00
- `F21_20_abvvwap` @ 1100: fell 1-2% between 10:00 and 11:00, still above VWAP
- `F21_20_spydn` @ 1100: fell 1-2% between 10:00 and 11:00, SPY below its open
- `F21_20_spyup` @ 1100: fell 1-2% between 10:00 and 11:00, SPY above its open
- `F21_20_hivol` @ 1100: fell 1-2% between 10:00 and 11:00, heavy volume (rvol >= 1.5)
- `F21_20_uptrend` @ 1100: fell 1-2% between 10:00 and 11:00, up >= 5% over 20 days

### F22_layers (21 x 4 = 84 configs)
Mechanism: independent confirmations (market direction, participation, VWAP control, multi-day trend) should raise the hit rate when they agree with the base trigger.
- layer `mkt`: market aligned: SPY on the side's side of VWAP
- layer `rvol`: heavy volume so far (rvol >= 1.5)
- layer `vwap`: stock on the side's side of VWAP
- layer `trend`: 20-day trend aligned with the side
