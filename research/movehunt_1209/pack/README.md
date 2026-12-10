# MH pack: catching the day's biggest moves (Move Hunt swarm, 2026-12-10)

*Educational only - not financial advice.* Built by the pack agent. It is read-only research input: no setup, config or account change.
Source for big_moves / precursors: the **2-year screen** data (E2 lab frames, research/history2y/data/frames, 5-minute bars,
bar-close tod 09:50..15:00). Source for live_capture: **Live** (research/bdi/moves/moves.csv, research-branch head, 10-29..12-09).
The locked block 2024-11-01..2025-02-28 is never read. lib.months() lists open months only, and every load asserts this.

## Split (fixed)
| split | sessions | dates |
|---|---|---|
| FIT | 149 | 2024-10 + 2025-03-03..2025-08-29 |
| VALIDATE | 294 | 2025-09-01..2026-10-31. Never use it to fit or pick a bin. |
| LIVE_OOS | 23 | 2026-11-02..2026-12-03 (the frames end 12-03). Use with the live moves 10-29..12-09 as extra out-of-sample data. |

## Files
- **big_moves.csv.gz** (93,200 rows): for each session, horizon (`h90` = within 90 min, `rod` = rest of day up to 15:00) and side, the top 50 symbols by move among the
  liquid universe. Columns: date, split, horizon, side, rank, symbol, decision (HHMM bar close of the best decision point, 09:50..14:35),
  extreme (HHMM), move_atr (in daily ATR), move_pct, mae_before_atr, dec_to_close_atr (decision to the 16:00 daily close, signed by side),
  price_950, atr_d, atr_pct_d, adv20_musd, earn_event, earn_win4, pclass, letf_or_inverse, etb_rate, short_ok, tradable, gap, fromOpen_950.
- **precursors.csv.gz** (560,048 rows = every frame symbol-day; 418,685 are `liquid`): decision-time features at the **09:50** bar plus outcome labels.
  - The base rate comes from the full population, not a sample. `ctrl_sample` marks a matched random control (5 liquid non-movers per mover, same session, seed 20261210) for anyone who wants a sampled design.
  - Features: gap, fromOpen (09:30->09:50 direction), or_range_atr (09:30-09:50 range / ATR), or_pos (0 = at the OR low, 1 = at the OR high),
    vwapDistPct, rsi, rsi5, volumeRatio / volumeSurge (09:45-09:50 bar volume vs normal: the stand-in for 20-min rel volume), buyPressure, heat, atrPct, pricePosition,
    momentum, flow3, dist_hod/lod/pdh/pdl_atr, sma20/50_dist_pct, sma20_slope_pct, spy_fo, qqq_fo, breadth, breadth_open, sector_etf, sector_fo
    (the sector SPDR/SMH fromOpen at 09:50, from research/steady_1201/round5/out/sectormap.csv), rel_sector_fo, ret_1d, ret_5d, ret_20d (to the prior close),
    prev_close_loc, prev_range_atr, prev_rvol (prior-day $ volume / ADV20), atr_d, atr_pct_d, adv20, earn_event, earn_win4, pclass, letf_or_inverse,
    etb_rate, shortable_etb, liquid, tradable.
  - Labels: long/short_{h90,rod}_{atr,dec,ext,mae,toclose_atr} (the symbol's best move that day), up/dn950_{h90,rod}_atr (the move from the 09:50 close),
    to_close950_atr, rank_{side}_{hz}, top25_{side}_{h90,rod}, top10_{side}_h90.
- **live_capture.csv** (1,600 rows): moves.csv reshaped. Columns: primary_set (one catalogue per day: 'all' to 12-02, lite-* from 12-03), decision_bucket,
  caught, caught_by, r_captured, miss_class, miss_reason. On lite-* days caught_by holds account names, not setups.
- **precursor_lift_fit.csv**: every FIT decile and flag, per side: n_fit, prec_fit, lift_fit, n_val, lift_val. VALIDATE is shown and never used to choose.
- scripts/: build_pack.py, etb.py, live_capture.py, lift.py, score_rule.py.

## Definitions
- **Move**: research/bdi/moves/moves.py v1 adapted to 5-min frames. Decision = a 5-min bar close in 09:50..14:35. Long = max high of the bars closing in the next 90 min
  minus the decision close, divided by atr_d. Short mirrors this with lows. The best decision per symbol-day-side is kept. "Rest of day" = to 15:00.
- **Liquid universe** = moves.py floor: adv20 >= $95M, price >= $5 and ATR >= 1% of price. That is about 900 names per session.
- **tradable** = liquid, outside the earnings +-4-day window, and not a leveraged / inverse / volatility fund (pclass from research/owner1120/inverse/shadow.py).
- **earn_event** = report before the open / during market hours on the day, or after the prior session's close (research/bdi/earnings/data/earnings_yf.parquet, yfinance dates).
- **short_ok** = ETB in >= 90% of the 50 live universe.csv snapshots (2026-10-07..12-09). This is NOT point-in-time for 2024-25 and it is optimistic for delisted or hard-to-borrow names.

## Known gaps (read before you trust a number)
1. The frames END at the 15:00 bar. Moves are capped at 15:00 (moves.py caps at 15:55), and decisions after 14:35 are not catalogued. **The late-day rebound
   cluster (14 of 25 long movers on 12-09 at 14:25-15:54) is NOT covered by this pack.** Use the live session-tier 1-minute bars / moves.csv for that.
2. Nothing before 09:50 is in the frames. The 09:35-09:45 opening-drive frames are not available. The opening range is known only through dist_hod/lod_atr at 09:50.
   The 20-minute rel volume is not stored: volumeRatio / volumeSurge come from the 09:45-09:50 bar.
3. News: the headline log exists only from 2026-12-01 (research/steady_1201/newslog), so there is no news feature in the 2-year history. Pre-market data is not stored.
4. Prior-day features for 2025-03-03 skip back over the locked block.
5. The ETB rate is not point-in-time (see above).

## Base rates (top-25 per side per session in the liquid universe)
- FIT: 3.18% per side. VALIDATE: 2.64%. LIVE_OOS: 2.46%.
- Median move of a top-25 h90 mover: about 1.0-1.1 ATR. For the rest of the day it is about 1.3 ATR.
- Timing of the top-25 h90 decisions: 27% at exactly 09:50, 46% by 10:00, 66% by 10:30. Fewer than 1% are at or after 14:00 (gap 1).
- About 15% of big movers are earnings event days and about 8% are leveraged / inverse funds. 68% are `tradable`. 93.5% of short movers are short_ok (optimistic, see gap 5).

## Top single precursors (best FIT decile per feature, lift = rate / base; VALIDATE lift of the same bin in brackets)
The **long** and **short** lists are nearly the same. These features predict WHO moves (volatility), not WHICH WAY.
- earn_event: 12.4x (11.7x)
- or_range_atr > 0.76: 3.9x (3.1x)
- dist_lod_atr > 0.5: 3.0x (2.4x)
- |fromOpen| > 1.7%: 2.8x (2.0x)
- atrPct (bar) > 0.8: 2.8x (2.3x)
- volumeSurge > 4.1: 2.7x (2.0x)
- |gap| > 2.3%: 2.7x (2.2x)
- dist_hod_atr > 0.5: 2.7x (2.2x)
- volumeRatio > 1.63: 2.4x (1.9x)
- momentum > 1.75: 2.4x (1.9x)

Direction is weak. The best long-leaning bins (fromOpen > 1.1%, vwapDistPct > 0.54, rel_sector_fo > 1.0, sma20_dist > 1.5%) have long lift / short lift of only about 1.2-1.25 (VALIDATE 1.19-1.27).
**A big-move rule therefore needs a direction mechanism on top of a who-will-move filter.**

## How to score a candidate rule
1. **Pre-register first.** Write a file with the rule, side, decision window, stop / target geometry and pass bar BEFORE scoring. Count every configuration.
2. **Selection.** Report precision (the share of fired symbol-days that are top-25 movers in the rule's direction) against the base rate, on FIT. Then look at VALIDATE once.
3. **Money, with costs in.** Use the existing harness, the 2-year screen (E2 lab frames + mcf.research.gates.lab_trades: entry at the decision-bar close,
   lab exits t1s1/t05s1/t1s05/t05s05 in 0.25 x ATR units, LR8-basis production costs with the time-of-day multiplier, one trade per symbol-day):

       python -I /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack/scripts/score_rule.py \
         /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack \
         --side long --geom t1s1 --window 950 1455 --expr "liquid and tod <= 1030 and fromOpen > 1 and rel_sector_fo > 0.5"

   - It prints, per split: n, sessions, avg R, avg R w/o best day, best-day share, w/o top-2 days and day-clustered t.
   - It also prints the **RANDOM** baseline: the same symbol-days, a random bar in the window, the same side / geometry / costs.
   - Shorts are limited to short_ok names.
   - It takes about 3 min per run.
   - For a structural stop / target or bar-by-bar exits, use the ultimate_1119 bench engines. This needs data/cache_hist/1Min, which is absent from this container.
4. **Admission** follows research/ultimate_1119/top10/PLAN.md (Tier A / B / REALLY BAD) and RESEARCH_RULES. Every setup needs a mechanism.

## Harness smoke test (configuration #1, not a hypothesis)
- **Rule:** earn_event, liquid, 09:50, fromOpen > 1%, long, t1s1.
- **Result, rule vs RANDOM:**
  - FIT: n 556, -0.127R vs RANDOM -0.054R.
  - VALIDATE: n 1,306, -0.099R vs -0.070R.
  - LIVE_OOS: n 116, +0.156R vs -0.196R.
- **Reading:** a big earnings-day gap that keeps running at 09:50 is NOT a long edge on FIT or VALIDATE in this engine.
