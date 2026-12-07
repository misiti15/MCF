# SWARM_1207 lane D (market context / cross-asset) - pre-registration

Educational only - not financial advice. Research only (no orders, no config / ledger / assignment changes).
Registered 2026-12-07 BEFORE any scoring. Code: `features.py` (point-in-time context build), `families.py` (exact triggers), `run_d.py` (scoring).

## Design

- 21 trigger families (D01-D21), 184 triggers. Each trigger scored on 6 configs: side +1 / -1 x 3 horizons (intraday triggers: rest of day, next 60 min, next-day close; daily-close triggers (tod 1600): d1, d2, d3 close). Outcome = direction (`dir`).
- `touch05`/`touch10` are NOT used: lane A showed their lifts are size effects (a wilder name touches either side more often).
- D00 positive control (SIZE, range outcome): 6 configs. Outcome = rest-of-day range (mfe - mae, ATR) above (side +1) / below (side -1) the T3 universe median at 10:00. Expected RELIABLE; if not, the harness usage is wrong.
- D22 layers: the 10 best T3 configs by |z| (n >= 100, D01-D21) each get 3 layers (market aligned with the side / breadth aligned / volatile regime) = 30 configs.
- **Total configs N = 184 x 6 + 6 + 30 = 1140. Deflated bar = max(1.96, sqrt(2 ln N)) = 3.75.**
- Modes: `xs` = cross-sectional stock trigger, harness `evaluate` as-is (day-matched z). `idx` = market-wide trigger scored on SPY/QQQ/IWM rows (ETF options group); `stk` = market-wide trigger scored on all single stocks (ETFs removed). For `idx`/`stk` the harness day-matched z is degenerate (every row on the day shares the trigger, so hit - same-day base = 0), so `z_dm` is replaced by the day-clustered t of (hit - slot base) and the harness value is kept as `z_dm_daymatched`; `classify` is then applied unchanged. This is stated on every such record (`z_mode`).
- Flow: every config scored on T3 only; T3 pass = z >= deflated bar and n >= 100 -> scored on T2 and X (2024-26 minus the locked block) -> `swarmlib.classify`. Headline hit = X. Every config gets a library line (T3-only for non-passers).
- Context data: same-time ETF rows from the harness panels (SPY QQQ IWM SMH SOXL TLT GLD XLE XOP and the 11 SPDR sectors). USO is missing in 2021-24, so oil = XLE. SOXL in ATR units equals SMH (3x leverage cancels), so the leveraged-ETF lead is the SMH family.
- Sector map: highest daily-return correlation with the 11 SPDR sectors (+ SMH when its corr beats XLK by > 0.03; min corr 0.3), computed on ANOTHER window (T3 uses the T2 map; T2 and X use the T3 map); names missing there use their own window's map (T3 3%, T2 1%, X 57% of rows - flagged).
- beta60 = 60-day beta of daily returns to SPY through yesterday. SPY daily context (`spyp_*`) = yesterday's close. Calendar flags (weekday, turn of month, opex = 3rd Friday or the Thursday before when a holiday, triple witching = Mar/Jun/Sep/Dec opex, holiday-adjacent = a missing weekday next to the session) are public in advance.
- Frozen thresholds: dispersion hi/lo = 0.395/0.252 (T3 per-day q85/q15), SPY 10:00 range hi/lo = 0.386/0.268 ATR (T3 terciles), VIX proxy calm <= 0.9% / volatile >= 1.6% SPY ATR.
- 09:50 anchor respected: earliest decision 10:00. Universe = harness default. Stop 1 ATR, LR8 costs, options view from the harness. Not selected on green-day % or smoothness.
- Honest gaps: calendar families with few days per window (triple witching ~8, holidays ~18) cannot reach the n >= 100 / 30-day gates on `idx`; they are scored and reported anyway. News filter impossible before 2026-04.

## Families

### D00_size_control (6 configs, positive control)
Mechanism: POSITIVE CONTROL (range, not direction): a busy first 30 min (wide range / heavy volume) means a wider rest of day; quiet means narrower - volatility clusters.

- `D00_spyrng_hi` side +1 [idx]: 10:00: SPY first-30-min range >= 0.386 ATR -> wider SPY/QQQ/IWM rest of day
- `D00_spyrng_lo` side -1 [idx]: 10:00: SPY first-30-min range <= 0.268 ATR -> narrower rest of day
- `D00_stkrng_hi` side +1 [xs]: 10:00: stock first-30-min range in its T3 top 20% (>= 0.655 ATR) -> wider rest of day than other names
- `D00_stkrng_lo` side -1 [xs]: 10:00: stock range <= 0.336 ATR (T3 bottom 20%) -> narrower rest of day
- `D00_rvol_hi` side +1 [xs]: 10:00: relative volume >= 2 -> wider rest of day
- `D00_rvol_lo` side -1 [xs]: 10:00: relative volume <= 0.7 -> narrower rest of day

### D01_spy_first30 (12 triggers x 6 = 72 configs)
Mechanism: SPY's 09:30-10:00 drive (decision 10:00, after the 09:50 anchor) shows overnight/early institutional flow that may persist (momentum) or exhaust (reversal) for the index and the average stock.

- `D01_0.4_9_idx` @1000 [idx]: 10:00: SPY up >= 0.4 ATR from open
- `D01_0.4_9_stk` @1000 [stk]: 10:00: SPY up >= 0.4 ATR from open
- `D01_0.15_0.4_idx` @1000 [idx]: 10:00: SPY up 0.15-0.4 ATR
- `D01_0.15_0.4_stk` @1000 [stk]: 10:00: SPY up 0.15-0.4 ATR
- `D01_-0.4_-0.15_idx` @1000 [idx]: 10:00: SPY down 0.15-0.4 ATR
- `D01_-0.4_-0.15_stk` @1000 [stk]: 10:00: SPY down 0.15-0.4 ATR
- `D01_-9_-0.4_idx` @1000 [idx]: 10:00: SPY down >= 0.4 ATR
- `D01_-9_-0.4_stk` @1000 [stk]: 10:00: SPY down >= 0.4 ATR
- `D01_upbelowvwap_idx` @1000 [idx]: 10:00: SPY above open but below VWAP (fading drive)
- `D01_dnabovevwap_idx` @1000 [idx]: 10:00: SPY below open but above VWAP (recovering)
- `D01_upbelowvwap_stk` @1000 [stk]: 10:00: SPY above open but below VWAP (fading drive)
- `D01_dnabovevwap_stk` @1000 [stk]: 10:00: SPY below open but above VWAP (recovering)

### D02_qqq_spy_div (4 triggers x 6 = 24 configs)
Mechanism: Tech leading/lagging the broad index signals risk appetite; the laggard index may catch up or the leader may fade.

- `D02_qqqlead_1000` @1000 [idx]: 1000: QQQ leads SPY by >= 0.25 ATR from the open
- `D02_qqqlag_1000` @1000 [idx]: 1000: QQQ lags SPY by >= 0.25 ATR
- `D02_qqqlead_1100` @1100 [idx]: 1100: QQQ leads SPY by >= 0.25 ATR from the open
- `D02_qqqlag_1100` @1100 [idx]: 1100: QQQ lags SPY by >= 0.25 ATR

### D03_breadth_extreme (12 triggers x 6 = 72 configs)
Mechanism: When >= 80% (<= 20%) of names are above their open/VWAP, the tape is one-sided; one-sided tapes trend (institutional programs) or mean-revert (exhaustion).

- `D03_br_open_hi_1000` @1000 [idx]: 1000: >= 80% of names above their open
- `D03_br_open_lo_1000` @1000 [idx]: 1000: <= 20% of names above their open
- `D03_br_vwap_hi_1000` @1000 [idx]: 1000: >= 80% of names above their vwap
- `D03_br_vwap_lo_1000` @1000 [idx]: 1000: <= 20% of names above their vwap
- `D03_br_open_hi_1100` @1100 [idx]: 1100: >= 80% of names above their open
- `D03_br_open_lo_1100` @1100 [idx]: 1100: <= 20% of names above their open
- `D03_br_vwap_hi_1100` @1100 [idx]: 1100: >= 80% of names above their vwap
- `D03_br_vwap_lo_1100` @1100 [idx]: 1100: <= 20% of names above their vwap
- `D03_br_open_hi_1300` @1300 [idx]: 1300: >= 80% of names above their open
- `D03_br_open_lo_1300` @1300 [idx]: 1300: <= 20% of names above their open
- `D03_br_vwap_hi_1300` @1300 [idx]: 1300: >= 80% of names above their vwap
- `D03_br_vwap_lo_1300` @1300 [idx]: 1300: <= 20% of names above their vwap

### D04_breadth_divergence (4 triggers x 6 = 24 configs)
Mechanism: Index up on narrow breadth (few names participating) is fragile; index down with broad strength underneath is a hidden bid.

- `D04_narrowrally_1000` @1000 [idx]: 1000: SPY up >= 0.2 ATR but <= 45% of names above open
- `D04_hiddenbid_1000` @1000 [idx]: 1000: SPY down >= 0.2 ATR but >= 55% of names above open
- `D04_narrowrally_1300` @1300 [idx]: 1300: SPY up >= 0.2 ATR but <= 45% of names above open
- `D04_hiddenbid_1300` @1300 [idx]: 1300: SPY down >= 0.2 ATR but >= 55% of names above open

### D05_sector_laggard (12 triggers x 6 = 72 configs)
Mechanism: Sector flows move members together; a member lagging (leading) its sector ETF tends to catch up (give back) as arbitrage/basket flow reaches it.

- `D05_secup_laggard_1000` @1000 [xs]: 1000: sector ETF up >= 0.5 ATR, member at/below its open
- `D05_secdn_leader_1000` @1000 [xs]: 1000: sector ETF down >= 0.5 ATR, member at/above its open
- `D05_resid_lo_1000` @1000 [xs]: 1000: member trails its sector ETF by >= 0.75 ATR
- `D05_resid_hi_1000` @1000 [xs]: 1000: member beats its sector ETF by >= 0.75 ATR
- `D05_secup_laggard_1100` @1100 [xs]: 1100: sector ETF up >= 0.5 ATR, member at/below its open
- `D05_secdn_leader_1100` @1100 [xs]: 1100: sector ETF down >= 0.5 ATR, member at/above its open
- `D05_resid_lo_1100` @1100 [xs]: 1100: member trails its sector ETF by >= 0.75 ATR
- `D05_resid_hi_1100` @1100 [xs]: 1100: member beats its sector ETF by >= 0.75 ATR
- `D05_secup_laggard_1300` @1300 [xs]: 1300: sector ETF up >= 0.5 ATR, member at/below its open
- `D05_secdn_leader_1300` @1300 [xs]: 1300: sector ETF down >= 0.5 ATR, member at/above its open
- `D05_resid_lo_1300` @1300 [xs]: 1300: member trails its sector ETF by >= 0.75 ATR
- `D05_resid_hi_1300` @1300 [xs]: 1300: member beats its sector ETF by >= 0.75 ATR

### D06_semis_lead (8 triggers x 6 = 48 configs)
Mechanism: Semis are the market's high-beta risk barometer; SMH outperforming SPY early signals risk-on flow that spreads; semis members lagging SMH catch up.

- `D06_smhlead_1000` @1000 [idx]: 1000: SMH beats SPY by >= 0.4 ATR from the open
- `D06_smhlag_1000` @1000 [idx]: 1000: SMH trails SPY by >= 0.4 ATR
- `D06_memlag_1000` @1000 [xs]: 1000: semis member trails SMH by >= 0.5 ATR
- `D06_memlead_1000` @1000 [xs]: 1000: semis member beats SMH by >= 0.5 ATR
- `D06_smhlead_1100` @1100 [idx]: 1100: SMH beats SPY by >= 0.4 ATR from the open
- `D06_smhlag_1100` @1100 [idx]: 1100: SMH trails SPY by >= 0.4 ATR
- `D06_memlag_1100` @1100 [xs]: 1100: semis member trails SMH by >= 0.5 ATR
- `D06_memlead_1100` @1100 [xs]: 1100: semis member beats SMH by >= 0.5 ATR

### D07_rates_tlt (12 triggers x 6 = 72 configs)
Mechanism: Big bond moves (TLT) reprice rate-sensitive sectors (utilities/REITs with bonds, banks against) and equity duration; the repricing may continue through the day.

- `D07_tlt+1_ratesens_1000` @1000 [xs]: 1000: TLT up >= 0.8% (yields down); utilities / REIT members
- `D07_tlt+1_banks_1000` @1000 [xs]: 1000: TLT up >= 0.8% (yields down); financials members
- `D07_tlt+1_idx_1000` @1000 [idx]: 1000: TLT up >= 0.8% (yields down); index
- `D07_tlt-1_ratesens_1000` @1000 [xs]: 1000: TLT down >= 0.8% (yields up); utilities / REIT members
- `D07_tlt-1_banks_1000` @1000 [xs]: 1000: TLT down >= 0.8% (yields up); financials members
- `D07_tlt-1_idx_1000` @1000 [idx]: 1000: TLT down >= 0.8% (yields up); index
- `D07_tlt+1_ratesens_1300` @1300 [xs]: 1300: TLT up >= 0.8% (yields down); utilities / REIT members
- `D07_tlt+1_banks_1300` @1300 [xs]: 1300: TLT up >= 0.8% (yields down); financials members
- `D07_tlt+1_idx_1300` @1300 [idx]: 1300: TLT up >= 0.8% (yields down); index
- `D07_tlt-1_ratesens_1300` @1300 [xs]: 1300: TLT down >= 0.8% (yields up); utilities / REIT members
- `D07_tlt-1_banks_1300` @1300 [xs]: 1300: TLT down >= 0.8% (yields up); financials members
- `D07_tlt-1_idx_1300` @1300 [idx]: 1300: TLT down >= 0.8% (yields up); index

### D08_oil_energy (8 triggers x 6 = 48 configs)
Mechanism: Large oil moves (XLE as oil proxy; USO is missing from the 2021-24 caches) push energy members and the index; follow-through is the hypothesis.

- `D08_xle+1_members_1000` @1000 [xs]: 1000: XLE up >= 1.5% vs prior close; energy members
- `D08_xle+1_idx_1000` @1000 [idx]: 1000: XLE up >= 1.5% vs prior close; index
- `D08_xle-1_members_1000` @1000 [xs]: 1000: XLE down >= 1.5%; energy members
- `D08_xle-1_idx_1000` @1000 [idx]: 1000: XLE down >= 1.5%; index
- `D08_xle+1_members_1300` @1300 [xs]: 1300: XLE up >= 1.5% vs prior close; energy members
- `D08_xle+1_idx_1300` @1300 [idx]: 1300: XLE up >= 1.5% vs prior close; index
- `D08_xle-1_members_1300` @1300 [xs]: 1300: XLE down >= 1.5%; energy members
- `D08_xle-1_idx_1300` @1300 [idx]: 1300: XLE down >= 1.5%; index

### D09_gold_riskoff (4 triggers x 6 = 24 configs)
Mechanism: Gold up while stocks fall is a risk-off signature (flight to safety) that tends to persist intraday; the reverse is risk-on.

- `D09_riskoff_1000` @1000 [idx]: 1000: GLD up >= 1% while SPY down >= 0.5% vs prior close
- `D09_riskon_1000` @1000 [idx]: 1000: GLD down >= 1% while SPY up >= 0.5%
- `D09_riskoff_1300` @1300 [idx]: 1300: GLD up >= 1% while SPY down >= 0.5% vs prior close
- `D09_riskon_1300` @1300 [idx]: 1300: GLD down >= 1% while SPY up >= 0.5%

### D10_beta_x_market (12 triggers x 6 = 72 configs)
Mechanism: On up (down) tapes, high-beta names should keep outperforming (underperforming) low-beta ones; a high-beta name lagging an up tape may catch up.

- `D10_m+1_hibeta_1000` @1000 [xs]: 1000: SPY up >= 0.3 ATR; beta60 >= 1.5 names
- `D10_m+1_lobeta_1000` @1000 [xs]: 1000: SPY up >= 0.3 ATR; beta60 <= 0.7 names
- `D10_m+1_hibeta_lagging_1000` @1000 [xs]: 1000: SPY up >= 0.3 ATR; beta60 >= 1.5 name moving the other way >= 0.3 ATR
- `D10_m-1_hibeta_1000` @1000 [xs]: 1000: SPY down >= 0.3 ATR; beta60 >= 1.5 names
- `D10_m-1_lobeta_1000` @1000 [xs]: 1000: SPY down >= 0.3 ATR; beta60 <= 0.7 names
- `D10_m-1_hibeta_lagging_1000` @1000 [xs]: 1000: SPY down >= 0.3 ATR; beta60 >= 1.5 name moving the other way >= 0.3 ATR
- `D10_m+1_hibeta_1300` @1300 [xs]: 1300: SPY up >= 0.3 ATR; beta60 >= 1.5 names
- `D10_m+1_lobeta_1300` @1300 [xs]: 1300: SPY up >= 0.3 ATR; beta60 <= 0.7 names
- `D10_m+1_hibeta_lagging_1300` @1300 [xs]: 1300: SPY up >= 0.3 ATR; beta60 >= 1.5 name moving the other way >= 0.3 ATR
- `D10_m-1_hibeta_1300` @1300 [xs]: 1300: SPY down >= 0.3 ATR; beta60 >= 1.5 names
- `D10_m-1_lobeta_1300` @1300 [xs]: 1300: SPY down >= 0.3 ATR; beta60 <= 0.7 names
- `D10_m-1_hibeta_lagging_1300` @1300 [xs]: 1300: SPY down >= 0.3 ATR; beta60 >= 1.5 name moving the other way >= 0.3 ATR

### D11_day_of_week (15 triggers x 6 = 90 configs)
Mechanism: Calendar flows (Monday weakness, Friday positioning, weekly fund flows) create small day-of-week drifts.

- `D11_Mon_idx` @1000 [idx]: 10:00 on a Mon
- `D11_Mon_stk` @1000 [stk]: 10:00 on a Mon
- `D11_close_to_Mon` @1600 [idx]: close of the session before a Mon
- `D11_Tue_idx` @1000 [idx]: 10:00 on a Tue
- `D11_Tue_stk` @1000 [stk]: 10:00 on a Tue
- `D11_close_to_Tue` @1600 [idx]: close of the session before a Tue
- `D11_Wed_idx` @1000 [idx]: 10:00 on a Wed
- `D11_Wed_stk` @1000 [stk]: 10:00 on a Wed
- `D11_close_to_Wed` @1600 [idx]: close of the session before a Wed
- `D11_Thu_idx` @1000 [idx]: 10:00 on a Thu
- `D11_Thu_stk` @1000 [stk]: 10:00 on a Thu
- `D11_close_to_Thu` @1600 [idx]: close of the session before a Thu
- `D11_Fri_idx` @1000 [idx]: 10:00 on a Fri
- `D11_Fri_stk` @1000 [stk]: 10:00 on a Fri
- `D11_close_to_Fri` @1600 [idx]: close of the session before a Fri

### D12_turn_of_month (9 triggers x 6 = 54 configs)
Mechanism: Pension/401k inflows and rebalancing concentrate at the turn of the month (last 2 / first 3 sessions), lifting stocks.

- `D12_first3_idx` @1000 [idx]: 10:00 in the first 3 sessions of the month
- `D12_last2_idx` @1000 [idx]: 10:00 in the last 2 sessions of the month
- `D12_mid_idx` @1000 [idx]: 10:00 in sessions 9-13 of the month
- `D12_first3_stk` @1000 [stk]: 10:00 in the first 3 sessions of the month
- `D12_last2_stk` @1000 [stk]: 10:00 in the last 2 sessions of the month
- `D12_mid_stk` @1000 [stk]: 10:00 in sessions 9-13 of the month
- `D12_close_tom` @1600 [idx]: close of the last 2 sessions of the month
- `D12_close_first` @1600 [idx]: close of the 1st session of the month
- `D12_close_mid` @1600 [idx]: close of sessions 9-13

### D13_opex (10 triggers x 6 = 60 configs)
Mechanism: Option-expiry dealer hedging pins prices into opex and unpins after (post-opex Monday / week after), shifting drift and range.

- `D13_opex_idx` @1000 [idx]: 10:00 on monthly opex Friday
- `D13_triple_idx` @1000 [idx]: 10:00 on triple-witching Friday
- `D13_opexweek_idx` @1000 [idx]: 10:00 Mon-Thu of opex week
- `D13_postopexmon_idx` @1000 [idx]: 10:00 on the Monday after opex
- `D13_opex_stk` @1000 [stk]: 10:00 on monthly opex Friday
- `D13_triple_stk` @1000 [stk]: 10:00 on triple-witching Friday
- `D13_opexweek_stk` @1000 [stk]: 10:00 Mon-Thu of opex week
- `D13_postopexmon_stk` @1000 [stk]: 10:00 on the Monday after opex
- `D13_close_pre_opex` @1600 [idx]: close of the session before opex
- `D13_close_opex` @1600 [idx]: close of opex Friday

### D14_holidays (6 triggers x 6 = 36 configs)
Mechanism: Pre-holiday sessions show a well-known positive drift (light volume, short covering); post-holiday sessions are mixed.

- `D14_prehol_idx` @1000 [idx]: 10:00 on a pre-holiday session
- `D14_posthol_idx` @1000 [idx]: 10:00 on a post-holiday session
- `D14_prehol_stk` @1000 [stk]: 10:00 on a pre-holiday session
- `D14_posthol_stk` @1000 [stk]: 10:00 on a post-holiday session
- `D14_close_before_prehol` @1600 [idx]: close of the session before a pre-holiday session
- `D14_close_prehol` @1600 [idx]: close of a pre-holiday session (into the holiday)

### D15_prior_trend_gap (12 triggers x 6 = 72 configs)
Mechanism: A big prior day or 5-day move followed by a gap the other way tests whether the trend resumes (gap fill) or the gap wins.

- `D15_pdup_gapup_idx` @1000 [idx]: 10:00: SPY prior day >= +1%, gap up >= 0.3%
- `D15_pdup_gapup_stk` @1000 [stk]: 10:00: SPY prior day >= +1%, gap up >= 0.3%
- `D15_pdup_gapdn_idx` @1000 [idx]: 10:00: SPY prior day >= +1%, gap down >= 0.3%
- `D15_pdup_gapdn_stk` @1000 [stk]: 10:00: SPY prior day >= +1%, gap down >= 0.3%
- `D15_pddn_gapup_idx` @1000 [idx]: 10:00: SPY prior day <= -1%, gap up >= 0.3%
- `D15_pddn_gapup_stk` @1000 [stk]: 10:00: SPY prior day <= -1%, gap up >= 0.3%
- `D15_pddn_gapdn_idx` @1000 [idx]: 10:00: SPY prior day <= -1%, gap down >= 0.3%
- `D15_pddn_gapdn_stk` @1000 [stk]: 10:00: SPY prior day <= -1%, gap down >= 0.3%
- `D15_r5up_gapdn_idx` @1000 [idx]: 10:00: SPY 5-day >= +3%, gap down >= 0.3%
- `D15_r5up_gapdn_stk` @1000 [stk]: 10:00: SPY 5-day >= +3%, gap down >= 0.3%
- `D15_r5dn_gapup_idx` @1000 [idx]: 10:00: SPY 5-day <= -3%, gap up >= 0.3%
- `D15_r5dn_gapup_stk` @1000 [stk]: 10:00: SPY 5-day <= -3%, gap up >= 0.3%

### D16_vol_regime (8 triggers x 6 = 48 configs)
Mechanism: In high-volatility regimes morning moves overshoot and reverse; in calm regimes they trend (VIX proxy = SPY ATR %).

- `D16_lo_spyup` @1000 [idx]: 10:00: calm regime (SPY ATR <= 0.9%), SPY up >= 0.25 ATR
- `D16_lo_spydn` @1000 [idx]: 10:00: calm regime (SPY ATR <= 0.9%), SPY down >= 0.25 ATR
- `D16_lo_stkup` @1000 [xs]: 10:00: calm regime (SPY ATR <= 0.9%), stock up >= 1 ATR from open
- `D16_lo_stkdn` @1000 [xs]: 10:00: calm regime (SPY ATR <= 0.9%), stock down >= 1 ATR from open
- `D16_hi_spyup` @1000 [idx]: 10:00: volatile regime (SPY ATR >= 1.6%), SPY up >= 0.25 ATR
- `D16_hi_spydn` @1000 [idx]: 10:00: volatile regime (SPY ATR >= 1.6%), SPY down >= 0.25 ATR
- `D16_hi_stkup` @1000 [xs]: 10:00: volatile regime (SPY ATR >= 1.6%), stock up >= 1 ATR from open
- `D16_hi_stkdn` @1000 [xs]: 10:00: volatile regime (SPY ATR >= 1.6%), stock down >= 1 ATR from open

### D17_index_extreme (8 triggers x 6 = 48 configs)
Mechanism: SPY closing at a 20-day high (low) or after a 3% 5-day move: short-term index mean reversion vs breakout momentum.

- `D17_close_hi20` @1600 [idx]: SPY closes at a 20-day high
- `D17_close_lo20` @1600 [idx]: SPY closes at a 20-day low
- `D17_close_r5up` @1600 [idx]: SPY 5-day return >= +3% at the close
- `D17_close_r5dn` @1600 [idx]: SPY 5-day return <= -3% at the close
- `D17_hi20_next_idx` @1000 [idx]: 10:00 the day after SPY closed at a 20-day high
- `D17_lo20_next_idx` @1000 [idx]: 10:00 the day after SPY closed at a 20-day low
- `D17_hi20_next_stk` @1000 [stk]: 10:00 the day after SPY closed at a 20-day high
- `D17_lo20_next_stk` @1000 [stk]: 10:00 the day after SPY closed at a 20-day low

### D18_dispersion (10 triggers x 6 = 60 configs)
Mechanism: High cross-sectional dispersion with a flat index = correlation breakdown (stock-specific news days): stock moves persist; low dispersion = macro days where stock moves revert to the index.

- `D18_hidisp_flat_1000` @1000 [idx]: 1000: high dispersion, SPY flat (|r_open| <= 0.15 ATR)
- `D18_hidisp_stkup_1000` @1000 [xs]: 1000: hi dispersion, stock up >= 1 ATR from open
- `D18_hidisp_stkdn_1000` @1000 [xs]: 1000: hi dispersion, stock down >= 1 ATR
- `D18_lodisp_stkup_1000` @1000 [xs]: 1000: lo dispersion, stock up >= 1 ATR from open
- `D18_lodisp_stkdn_1000` @1000 [xs]: 1000: lo dispersion, stock down >= 1 ATR
- `D18_hidisp_flat_1300` @1300 [idx]: 1300: high dispersion, SPY flat (|r_open| <= 0.15 ATR)
- `D18_hidisp_stkup_1300` @1300 [xs]: 1300: hi dispersion, stock up >= 1 ATR from open
- `D18_hidisp_stkdn_1300` @1300 [xs]: 1300: hi dispersion, stock down >= 1 ATR
- `D18_lodisp_stkup_1300` @1300 [xs]: 1300: lo dispersion, stock up >= 1 ATR from open
- `D18_lodisp_stkdn_1300` @1300 [xs]: 1300: lo dispersion, stock down >= 1 ATR

### D19_monday_after_big_friday (6 triggers x 6 = 36 configs)
Mechanism: A big Friday move carries weekend risk; Monday either continues (news digestion) or reverses (weekend de-risking unwinds).

- `D19_mon_after_bigup_idx` @1000 [idx]: 10:00 Monday after SPY Friday >= +1%
- `D19_mon_after_bigdn_idx` @1000 [idx]: 10:00 Monday after SPY Friday <= -1%
- `D19_mon_after_bigup_stk` @1000 [stk]: 10:00 Monday after SPY Friday >= +1%
- `D19_mon_after_bigdn_stk` @1000 [stk]: 10:00 Monday after SPY Friday <= -1%
- `D19_close_bigup_fri` @1600 [idx]: close of a Friday with SPY >= +1%
- `D19_close_bigdn_fri` @1600 [idx]: close of a Friday with SPY <= -1%

### D20_rs_vs_tape (6 triggers x 6 = 36 configs)
Mechanism: A stock green on a red tape (red on a green tape) shows real buyers (sellers); relative strength persists into the close.

- `D20_green_on_red_1000` @1000 [xs]: 1000: SPY down >= 0.3 ATR, stock up >= 0.5 ATR from open
- `D20_red_on_green_1000` @1000 [xs]: 1000: SPY up >= 0.3 ATR, stock down >= 0.5 ATR from open
- `D20_green_on_red_1100` @1100 [xs]: 1100: SPY down >= 0.3 ATR, stock up >= 0.5 ATR from open
- `D20_red_on_green_1100` @1100 [xs]: 1100: SPY up >= 0.3 ATR, stock down >= 0.5 ATR from open
- `D20_green_on_red_1300` @1300 [xs]: 1300: SPY down >= 0.3 ATR, stock up >= 0.5 ATR from open
- `D20_red_on_green_1300` @1300 [xs]: 1300: SPY up >= 0.3 ATR, stock down >= 0.5 ATR from open

### D21_late_index_state (6 triggers x 6 = 36 configs)
Mechanism: A strong index trend by 13:00/15:00 continues into the close (trend-day / MOC imbalance) and possibly overnight.

- `D21_spyup_1300` @1300 [idx]: 1300: SPY up >= 0.6 ATR from open
- `D21_spydn_1300` @1300 [idx]: 1300: SPY down >= 0.6 ATR from open
- `D21_spyup_1500` @1500 [idx]: 1500: SPY up >= 0.6 ATR from open
- `D21_spydn_1500` @1500 [idx]: 1500: SPY down >= 0.6 ATR from open
- `D21_vwapup_1500` @1500 [idx]: 15:00: SPY >= 0.3 ATR above VWAP
- `D21_vwapdn_1500` @1500 [idx]: 15:00: SPY >= 0.3 ATR below VWAP

### D22_layers (30 configs)
Mechanism: Stacking: the strongest T3 single conditions combined with market alignment, breadth alignment or a high-vol regime should sharpen the edge if the parts are real.

- intraday layers: SPY >= 0.15 ATR from open in the side's direction; share of names above VWAP >= 10 pts on the side's side; SPY ATR >= 1.6% through yesterday.
- daily-close layers: SPY day >= +0.3% signed; share of names up >= 10 pts on the side's side; SPY ATR >= 1.6%.

## ROUND 2 addendum (registered 2026-12-07 after round 1 scored 0 direction passes; BEFORE scoring round 2)

- Family D23_context_to_range: 20 triggers x 2 sides (wider / narrower than the T3 10:00 median rest-of-day range, in each name's own ATR) = 40 configs. Range outcome as in D00.
- **Lane total N = 1140 + 40 = 1180; deflated bar for ALL lane-D records = 3.76** (round-1 records keep n_tried 1140 / bar 3.75; none passed either bar).
- Purpose: market context -> SIZE (useful for options structure / straddles and position sizing), since market context -> direction found nothing in round 1.
- Mechanism: Market-wide volatility clusters: a busy SPY morning, a volatile regime, big gaps / prior days and dispersion should widen every name's rest-of-day range (in its own ATR); calendar quiet days (pre-holiday, Fridays in summer etc.) should narrow it. SIZE, not direction.

### D23_context_to_range

- `D23_spyrng_hi_stk` @1000 [stk]: 10:00: SPY 10:00 range >= 0.386 ATR -> single-stock rest-of-day range
- `D23_spyrng_lo_stk` @1000 [stk]: 10:00: SPY 10:00 range <= 0.268 ATR -> single-stock rest-of-day range
- `D23_volreg_hi_stk` @1000 [stk]: 10:00: volatile regime (SPY ATR >= 1.6%) -> single-stock rest-of-day range
- `D23_volreg_lo_stk` @1000 [stk]: 10:00: calm regime (SPY ATR <= 0.9%) -> single-stock rest-of-day range
- `D23_mon_stk` @1000 [stk]: 10:00: Monday -> single-stock rest-of-day range
- `D23_fri_stk` @1000 [stk]: 10:00: Friday -> single-stock rest-of-day range
- `D23_prehol_stk` @1000 [stk]: 10:00: pre-holiday session -> single-stock rest-of-day range
- `D23_posthol_stk` @1000 [stk]: 10:00: post-holiday session -> single-stock rest-of-day range
- `D23_opex_stk` @1000 [stk]: 10:00: monthly opex Friday -> single-stock rest-of-day range
- `D23_postopexmon_stk` @1000 [stk]: 10:00: Monday after opex -> single-stock rest-of-day range
- `D23_first3_stk` @1000 [stk]: 10:00: first 3 sessions of the month -> single-stock rest-of-day range
- `D23_disp_hi_stk` @1000 [stk]: 10:00: high dispersion (>= 0.395) -> single-stock rest-of-day range
- `D23_disp_lo_stk` @1000 [stk]: 10:00: low dispersion (<= 0.252) -> single-stock rest-of-day range
- `D23_spygap_big_stk` @1000 [stk]: 10:00: SPY gap >= 1% either way -> single-stock rest-of-day range
- `D23_spypd_big_stk` @1000 [stk]: 10:00: SPY prior day >= 1.5% either way -> single-stock rest-of-day range
- `D23_breadth_ext_stk` @1000 [stk]: 10:00: breadth extreme (>= 80% or <= 20% of names above open) -> single-stock rest-of-day range
- `D23_volreg_hi_idx` @1000 [idx]: 10:00: volatile regime (SPY ATR >= 1.6%) -> SPY/QQQ/IWM rest-of-day range
- `D23_volreg_lo_idx` @1000 [idx]: 10:00: calm regime (SPY ATR <= 0.9%) -> SPY/QQQ/IWM rest-of-day range
- `D23_spygap_big_idx` @1000 [idx]: 10:00: SPY gap >= 1% either way -> SPY/QQQ/IWM rest-of-day range
- `D23_spypd_big_idx` @1000 [idx]: 10:00: SPY prior day >= 1.5% either way -> SPY/QQQ/IWM rest-of-day range
