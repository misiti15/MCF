# SMALLCAP_1205 addendum 1 — refinement wave on T3 (2026-12-05 ~10:40 ET, committed BEFORE these are scored and
before any T2 / 2024-26 scoring of any config)

Educational only — not financial advice.
T3 base results (out/t3_base.json): families with best T3 book gross >= +0.08R: **D2** (D2CL +0.197) and **LS**
(LSL +0.180). All others below (XF1 +0.074, GG1 +0.041, HFS +0.032, VL1 +0.022, FP1 −0.035). T3 finalist from the base
set: **D2CL** (gross +0.197, SC +0.083, 54 trades). LSL fails the 50-trade floor (28 trades).
Observation that motivates the changes (not a result of any new config): the arena 0.15R cost filter and the 1%
capacity filter remove most signals (D2CL 247 + 98 of 301; LSL 2,385 + 1,898 of 2,413), because R = 0.25 ATR is small
against small-cap spreads and bar volume. A wider R lowers cost per R and notional per trade.

| id | parent | change 1 | change 2 | reason |
|---|---|---|---|---|
| D2CLa | D2CL | decision window 09:50–11:00 (was –10:30) | day-2 open >= prior close | continuation needs the market to accept the higher price overnight; later breakouts of the same story |
| D2CLb | D2CL | R = max(0.50 ATR, ATR5) (was 0.25) | exit hold (no trail) | lower cost share / notional; the diffusion story is all-day, a trail cuts it early |
| LSLa | LSL | close in top 20% of the day range (was 10%) | cumulative volume >= 0.5x ADV20 (was 1.0x) | more qualifying late squeezes (28 trades is too few) |
| LSLb | LSL | R = max(0.50 ATR, ATR5) | cumulative volume >= 0.5x ADV20 | lower cost share / notional (2,385 of 2,413 signals removed by cost) |

Each is <= 2 changes, 2 per family (cap respected). Configs tried after this wave: 14 + 4 = 18 (+ GG0 info only).
Same finalist bar (T3 gross >= +0.15, SC > 0, >= 50 trades). T2 and 2024-26 are then scored once for all finalists.
Selection check (control sample, 3,000 non-selected name-days): 0 triggers of any base config (18 control days in
2026 not yet downloaded at the time; re-run at the end).
