# Round 6 census — ADD1 refinement wave (T3 only), pre-registered 2026-12-05 ~01:58 ET
Educational only — not financial advice. Written after the 35 base/ADD-A configs were scored on T3 (aggregate lines only)
and BEFORE any T2 or 2024-26 scoring of any census config (PREREG section 4 rule: families whose best T3 config has
gross >= +0.08R get <= 2 extra configs, each <= 2 changes, mechanism-motivated).

T3 finalists from the base wave (gross >= 0.15, LIVE-L > 0, n >= 50): **E1 LETF-L** (743 tr, gross +0.228, LIVE-L +0.101,
w/o best day +0.061, best day 41%) and **K1 TOW-S** (214 tr, gross +0.356, LIVE-L +0.202, but w/o best day -0.387,
best day 248%: one-day carried). Families eligible for refinement: E, K, A (A2 gross +0.128), I (I1 gross +0.131).

| id | parent | change(s) | why (mechanism) |
|---|---|---|---|
| E1a LETF-L-spy15 | E1 | spy_fo >= +1.5 (was 1.0) | rebalance flow scales with the index move |
| E1b LETF-L-lev | E1 | ETF list -> underlyings of the big 3x products only (SPY QQQ IWM DIA SMH SOXX XLF XLE XBI) | flow sits where levered AUM is |
| K1a TOW-S-rv10 | K1 | rv10 <= 1.0 (was 1.5) | purer no-news gap (tug of war is a no-information effect) |
| K1b TOW-S-gap15 | K1 | gap_atr >= 1.5 (was 1.0) | larger overnight push -> larger intraday give-back |
| A2a D2-CONT-S-pd2 | A2 | pd_ret_atr <= -2.0 (was -1.5) | more extreme day-1 |
| A2b D2-CONT-S-rv3 | A2 | pd_rvol >= 3 (was 2) | stronger day-1 volume confirmation (information event) |
| I1a GFILL-S-gap | I1 | gap_atr 0.4..1.0 (was 0.2..0.8) | more gap to fill vs the 1R target |
| I1b GFILL-S-spy | I1 | + spy_fo < 0 at entry | fill needs the tape not pushing up |
Selection unchanged (T3 finalist bar, then T2 once, then 2024-26). Configs tried: 35 + 8 = 43.
