# Pyramid Round 6 — MECHANISM CENSUS pre-registration (2026-12-05, ~01:15 ET, before any scoring)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order changes.
Locked block 2024-11-01..2025-02-28 is never read (frames, 1-minute walk and head rows all filtered / asserted).

## 0. Why
Round 5: the whole roster has ~0 gross edge out of sample; the 2-year window is in-sample for generated setups.
Next step 3 of round 5: find GROSS edge by mechanism family on a clean window before any exit / cost work.

## 1. Windows and order (fixed)
1. MINE on **T3** = 2021-01-04..2022-12-30 only (bench_cache/t3, ~465 names of the retained T2 list).
2. CONFIRM on **T2** = 2023-01-03..2024-09-13 (bench_cache/t2) — only configs that are T3 finalists; scored once.
3. CHECK on **2024-26** = FIT (2024-10, 2025-03..09) + CHECK (2025-10..2026-10-08) from the history2y lab frames
   (1,182-name universe as-is, 1-minute cache read through the locked-block filter). LIVE window (2026-10-09+) not used.

## 2. Engine (no new simulator, ENG1-A)
round5_1205/r5lib.py + WB-TOP30-1204 pipeline unchanged: raw hits (module mask, window, min_adv) -> first-hit chain
(no refire) -> geometry -> 1-minute walk (flat 15:55) -> testing-account book (cap 100, <= 3 lots/symbol, stop-cost
filter 0.15R, shorts ETB >= 90%, price >= $5, -2R per-setup latch on LIVE-L R). LIVE-L costs decide; LR8 and gross shown.
Each config = one new lab module (SIDE, GEOM, mask) under round6_1205/modules/. R = 0.25 x daily ATR unless stated.
Census helper columns (point-in-time; added to each month's frame before raw hits, research/pyramid_1124/round6_1205/r6lib.py):
- prior-day (from daily.parquet, days < today only): pd_ret_atr = (C[-1]-C[-2])/atr_d; pd_range_atr = (H[-1]-L[-1])/atr_d;
  pd_rvol = V[-1] / mean(V[-21..-2]); pd_clpos = (C[-1]-L[-1])/(H[-1]-L[-1]); nr7 = prior-day range is the smallest of
  the prior 7 sessions.
- sector map: each stock -> the sector/industry ETF (XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH XBI KRE GDX XOP
  ITB XRT JETS IGV) with the highest daily-return correlation, computed on the MINING window T3 daily bars only and then
  frozen (used unchanged for T2; for names absent from T3 the map is computed on FIT daily bars only). ETFs themselves
  are not mapped. sec_ret3 = mapped ETF's 15-minute return (%) at the same bar; sec_fo = its fromOpen (%).
- fp10 = from_pc_atr of the symbol at the 10:00 bar of the same day (known from 10:00 on; used only at bars >= 10:00).
- rv10 / rv15 = the symbol's RTH volume 09:30-10:00 (rv10) / 09:30-15:00 (rv15) today divided by the mean of the same
  quantity over the prior 20 sessions (from the 1-minute cache; rv10 used only at bars >= 10:00, rv15 only at 15:00).
- bo_seen = a 5-min bar after 10:00 already made a new high of day with volumeRatio >= 2 earlier this day (bd_seen: new low).

## 3. The census: 10 NEW mechanism families, 29 configs (all counted)
None of these is a roster family or a rounds-1..5 retest (not: gap-down short fades, BearDiv, buy-the-flush, opening
drive, rotation longs, ULT-05 any-tape gap continuation, ULT-17 day-scale sector laggard, squeeze longs, cross-asset,
washout gates, SPY-close gates, earnings days). Rule-26 guardrails respected: no books by green %, no day-type switches,
no hedge promotions, no gates on proven setups, no caps.

| id | family / cause | side | entry window | conditions | geom |
|---|---|---|---|---|---|
| A1 D2-CONT-L | day-2 continuation of an extreme day-1 (information diffusion) | long | 10:00-11:00 | pd_ret_atr>=1.5, pd_rvol>=2, pd_clpos>=0.75, fromOpen>0, vwap_atr>0 | holdtr |
| A2 D2-CONT-S | same, down | short | 10:00-11:00 | pd_ret_atr<=-1.5, pd_rvol>=2, pd_clpos<=0.25, fromOpen<0, vwap_atr<0 | holdtr |
| A3 D2-FADE-S | day-2 failed follow-through after extreme up day | short | 10:00-11:00 | pd_ret_atr>=1.5, pd_rvol>=2, gap>0, fromOpen<0, vwap_atr<0 | hold |
| A4 D2-FADE-L | day-2 failed follow-through after extreme down day | long | 10:00-11:00 | pd_ret_atr<=-1.5, pd_rvol>=2, gap<0, fromOpen>0, vwap_atr>0 | hold |
| B1 LL-L05 | fast sector lead-lag (stale constituent catches the ETF) | long | 10:00-14:30 | sec_ret3>=+0.5, ret3-sec_ret3<=-0.4 | t1s1, time stop 30 min |
| B2 LL-S05 | same, down | short | 10:00-14:30 | sec_ret3<=-0.5, ret3-sec_ret3>=+0.4 | t1s1, ts 30 |
| B3 LL-L08 | stronger ETF impulse | long | 10:00-14:30 | sec_ret3>=+0.8, ret3-sec_ret3<=-0.6 | t1s1, ts 30 |
| B4 LL-S08 | stronger ETF impulse | short | 10:00-14:30 | sec_ret3<=-0.8, ret3-sec_ret3>=+0.6 | t1s1, ts 30 |
| C1 VWB-L05 | VWAP band reversion in mega-caps on a flat tape (liquidity provision) | long | 11:00-14:30 | adv20>=$1.5B, abs(spy_fo)<=0.4, vwap_atr<=-0.5 | t1s1 |
| C2 VWB-S05 | same | short | 11:00-14:30 | adv20>=$1.5B, abs(spy_fo)<=0.4, vwap_atr>=+0.5 | t1s1 |
| C3 VWB-L08 | wider band | long | 11:00-14:30 | adv20>=$1.5B, abs(spy_fo)<=0.4, vwap_atr<=-0.8 | t1s1 |
| C4 VWB-S08 | wider band | short | 11:00-14:30 | adv20>=$1.5B, abs(spy_fo)<=0.4, vwap_atr>=+0.8 | t1s1 |
| D1 LHM-L | last-hour momentum into the close (closing-imbalance / trend-follower flow) | long | 15:00 | fromOpen_atr>=1.0, day_pos>=0.85, rv15>=1.5 | hold (flat 15:55) |
| D2 LHM-S | same, down | short | 15:00 | fromOpen_atr<=-1.0, day_pos<=0.15, rv15>=1.5 | hold |
| D3 FHP-L | first-half-hour predicts last hour (Gao-Han-Li-Zhou, stock level) | long | 15:00 | fp10>=1.0, from_pc_atr>=1.0 | hold |
| D4 FHP-S | same, down | short | 15:00 | fp10<=-1.0, from_pc_atr<=-1.0 | hold |
| E1 LETF-L | leveraged-ETF rebalance flow on big index days | long | 15:00 | ETF list*, spy_fo>=+1.0, own fromOpen>=+0.8 | hold |
| E2 LETF-S | same, down | short | 15:00 | ETF list*, spy_fo<=-1.0, own fromOpen<=-0.8 | hold |
| F1 GAPCAT-L | gap continuation with catalyst proxy (quiet day-1, big gap, extreme rvol) | long | 10:00-10:45 | gap_atr>=1.0, pd_range_atr<=1.0, abs(pd_ret_atr)<=0.7, rv10>=3, new_hod, vwap_atr>0 | holdtr |
| G1 SHK-FADE-S | 5-min shock bar (halt / limit-move proxy) overreaction, up | short | 10:15-14:30 | bar_range_atr>=0.6, volumeRatio>=4, ret1>0 | t1s1, ts 60 |
| G2 SHK-FADE-L | same, down shock | long | 10:15-14:30 | bar_range_atr>=0.6, volumeRatio>=4, ret1<0 | t1s1, ts 60 |
| G3 SHK-CONT-L | shock continuation, up | long | 10:15-14:30 | bar_range_atr>=0.6, volumeRatio>=4, ret1>0 | t1s1, ts 60 |
| G4 SHK-CONT-S | shock continuation, down | short | 10:15-14:30 | bar_range_atr>=0.6, volumeRatio>=4, ret1<0 | t1s1, ts 60 |
| H1 NR7-L | volatility compression (prior-day NR7) breakout over PDH | long | 10:30-14:30 | nr7, dist_pdh_atr<=0 (close above PDH), volumeRatio>=1.5 | holdtr |
| H2 NR7-S | same, under PDL | short | 10:30-14:30 | nr7, dist_pdl_atr<=0 (close below PDL), volumeRatio>=1.5 | holdtr |
| I1 GFILL-S | mega-cap small gap-up fill | short | 10:00-10:30 | adv20>=$1.5B, 0.2<=gap_atr<=0.8, fromOpen<0, vwap_atr<0 | t1s1, ts 120 |
| I2 GFILL-L | mega-cap small gap-down fill | long | 10:00-10:30 | adv20>=$1.5B, -0.8<=gap_atr<=-0.2, fromOpen>0, vwap_atr>0 | t1s1, ts 120 |
| J1 FPB-L | first pullback to VWAP after a post-10:00 volume breakout | long | 10:30-13:30 | bo_seen, 0<=vwap_atr<=0.3, dist_hod_atr>=0.4 (>= 0.4 ATR under HOD) | t1s1 |
| J2 FPB-S | first bounce to VWAP after a post-10:00 volume breakdown | short | 10:30-13:30 | bd_seen, -0.3<=vwap_atr<=0, dist_lod_atr>=0.4 (>= 0.4 ATR over LOD) | t1s1 |
*E ETF list: SPY QQQ IWM DIA MDY XLK XLF XLE XLV XLI XLY XLP XLU XLB XLRE XLC SMH SOXX XBI KRE IGV ITB XRT XME XOP (unlevered only).
All configs: min_adv $20M (C, I: $1.5B), first qualifying bar per symbol-day, no refire. "holdtr" = stop 1R, 1R trail
once +1R, flat 15:55; "hold" = stop 1R, no target, flat 15:55; t1s1 = target 1R / stop 1R.

## 4. Selection and verdicts (fixed)
- **T3 finalist** (mining bar): T3 gross avg R >= +0.15 AND T3 LIVE-L avg R > 0 AND >= 50 T3 trades.
- **One refinement wave on T3 only** (allowed, counted): for a family whose best T3 config has gross >= +0.08R, up to 2
  extra configs per family, each <= 2 pre-stated changes, appended as PREREG_ADD1.md (committed BEFORE those are scored
  and before ANY T2 scoring of that family). T2 is touched only by finalists, once.
- **BENCH PASS** (all required): LIVE-L avg R > 0 on T3 AND on T2; avg R w/o best day > 0 on each; best-day share < 50%
  on each; pooled (T3+T2) day-clustered t >= 2.0; 2024-26 (FIT+CHECK) LIVE-L avg R >= 0; >= 0.1 trades per session
  (pooled T3+T2).
- Reported for every finalist: trades, trades/session, avg R LIVE-L / LR8 / gross per window, w/o best day, best-day
  share, day t, green-day %, median day R (green % and median day are information only; never a selection criterion).
- Every config's T3 line is reported (finalist or not); configs tried = 29 + refinements.
- A BENCH PASS gets a deploy stub (module + settings block in the existing lab format) under round6_1205/deploy/,
  labelled for the Sunday 18:07 seat fill (testing admission rule applies there; nothing is placed here).

## 5. Errata before any scoring (01:35 ET, same night; no result seen)
Unit / sign check of the lab indicators on a 2025 frame (no outcome columns read): `rvol_day` is the mean bar
volumeRatio since 09:50 (99th pct 1.1 at 15:00), not a day relative volume, so D1/D2 use rv15 >= 1.5 and F1 uses
rv10 >= 3 (volume-based, defined in section 2). `dist_pdh_atr` = PDH - close (H1 breakout = <= 0); `dist_hod_atr`
>= 0 is the distance under HOD (J1 = >= 0.4). Conditions otherwise unchanged; still 29 configs.
