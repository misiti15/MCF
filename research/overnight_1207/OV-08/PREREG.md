# OV-08 "The new night session" — pre-registration (written before any scoring, 2026-12-08)

Educational only — not financial advice. Research only: Alpaca GET (stock bars), no orders, no config/ledger changes.

**Question.** For overnight gappers, does how much of the gap was already made in extended hours (vs at the 09:30 open),
and how heavy extended-hours volume was, predict whether the gap continues or fades after 09:50?

**Proxy.** The 23-hour session (from 2026-12-06/07) has no history, so the closest proxy is the old extended hours:
after-hours 16:00-20:00 ET of day D-1 and pre-market 04:00-09:30 of day D (Alpaca SIP 30-minute bars, adjustment=split).

**Data.** "2-year backtest"-type history (GLOSSARY): X window 2024-09-16..2026-12-03, locked block 2024-11-01..2025-02-28
never requested and excluded (also day D whose D-1 is inside it). Gap, prior close, open, ext prices/volumes all from the
same API bars (prior close = close of the 15:30 bar, open = open of the 09:30 bar). 09:50 -> 11:00 and 09:50 -> 15:55 moves,
MFE/MAE from the swarm_1207 harness X cache (RTH 1-minute); ATR14 and adv20 from the harness X daily panel.
Universe: the 300 names with the highest median $ volume in the X daily panel (price >= $10, >= 400 sessions), minus
leveraged/inverse ETFs. Events: |gap| >= 2%.

**Features.** E1 `ext_share` = (last pre-market price - prior close) / (open - prior close) (share of the gap already made
before the open; 1 - E1 = share made AT the open), clipped to [-1, 2]. E2 `ah_share` = (last after-hours price - prior close) /
(open - prior close) (the part made the evening before, i.e. the part a night session would extend). E3 `ext_vol` =
(after-hours + pre-market $ volume) / adv20.

**Split.** TRAIN = 2024-09-16..2025-09-30 (lock removed), TEST = 2025-10-01..2026-12-03, scored once.

**Configs (36 cells).** 3 features x 2 horizons (H1 09:50->11:00, H2 09:50->15:55) x 3 TRAIN-tercile buckets x 2 sides
(continue = trade in the gap's direction, fade = against). Plus 2 unconditional baselines per horizon (all gappers continue / fade)
— baselines are reference, not counted as tries. The TRAIN cell with the best avg R after costs per feature x horizon is the
finalist (6 finalists), scored once on TEST. Trade = harness `stock_r`, 1-ATR stop, LR8 costs (gap tier x3 at |gap| >= 20%).
Every finalist is reported, plus all 36 TRAIN cells. Deflated bar sqrt(2 ln 36) = 2.68 (TRAIN), TEST bar 1.89 (6 finalists).
PASS = TEST avg R > 0 after costs with day t >= 1.89, beats the unconditional same-side baseline by >= 0.03R, avg R w/o best day
> 0, best-day share < 50%. PROMISING = right sign, t >= 1.0, beats baseline. Else FAIL.

**Night-session availability check.** Ask Alpaca for 2026-12-07 21:00 -> 2026-12-08 04:00 ET bars (feeds sip, boats, iex)
for a few names; report what comes back and propose a logging plan for MCF.

## Addendum A (2026-12-08, before any scoring; after the availability check only)
The availability check showed Alpaca's `boats` feed (Blue Ocean ATS, the pre-launch overnight venue, 20:00-04:00 ET) has bars
for the whole X window, and that SIP carries night-session bars (21:00-04:00) only from Sunday 2026-12-06 evening. Blue Ocean
overnight is therefore a closer proxy for the new night session than after-hours. Added, same rules, same split:
E4 `night_share` = (last boats price 20:00 D-1 .. 04:00 D - prior close) / (open - prior close), clipped [-1, 2];
E5 `night_vol` = boats overnight $ volume / adv20. 2 features x 2 horizons x 3 terciles x 2 sides = 24 more cells
-> **60 cells in total, 10 finalists** (one per feature x horizon). Deflated bars: TRAIN sqrt(2 ln 60) = 2.86; TEST
sqrt(2 ln 10) = 2.15 (replaces 1.89 in the PASS rule). Events lacking boats prints get E4/E5 = NaN and drop from those configs only.
