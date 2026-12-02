# STEADY-1201 / mechanism leg — pre-registration (committed before any candidate is scored)

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change, no
orders. Alpaca used for GET market data only (1-minute SIP bars the caches lack). No secrets written.

Owner ask (2026-12-01): "a setup that can be green and positive R daily ... any market conditions ... high frequency ...
not massive gains per trade, but enough that after costs it is sustainable."

Settled and cited, not redone: edgehunt (exploration 11-27: gross ≈ 0..+0.09R/lot, cost-share levers +0.01..+0.04R,
0/20), turns_1130 (turn direction ≈ coin flip), ultimate_1119, solo_1130 (0/29 viable solo), pileup_1130, lockin_1130,
options_1201 (no option entry beats random), BDI SECDIR / SECPERSIST, scout_1127 MEREB1 (SPY 14:00/15:00 → 15:55
unconditional legs ≈ 0 gross, −0.25..−0.29R after LIVE-L at a 0.25 × daily-ATR stop).

## Splits (fixed)
- EARLY: 2018-01-02..2022-12-30 (SPY/QQQ/IWM only; 2018-01..2022-09 fetched GET-only for this study) — information only.
- T2: 2023-01-03..2024-09-30. FIT: 2024-10 + 2025-03..2025-09. CHECK: 2025-10-01..2026-11-27 (index ETFs fetched
  11-05..11-27; single names end 2026-11-04, the cache end).
- **Locked block 2024-11-01..2025-02-28 is dropped in `common.load` before any frame is used and asserted absent.**

## Costs
- **Pass bar: LIVE-L** (`research/primshorts_1126/cells_live.json`: cost_R = a / stop-width-bps + b by price bucket ×
  exit kind). Alongside (not for the pass): LR8 (`mcf/costs.py` live model, 2026 fee rates) and LR8 + the full median
  quoted spread per symbol (journal decision quotes 10-06..12-01, `spreads.py`).

## Common trade mechanics
- Signal on the close of the bar ending at minute T; fill at the open of bar T.
- Disaster stop = 3 × ATR5 (14-period ATR of 5-minute bars completed before entry), checked on 1-minute high/low; fill
  at the stop or at the bar open when gapped through. 1R = that stop distance.
- Time exit at the 15:55 bar open unless stated. Half days (13:00 close) skipped.
- Every trade is also simulated with the opposite side: that is the **random-side control** (500 coin-flip draws of the
  side on the same entries and exits; the candidate must beat the 95th percentile).

## Candidates (14 configs) — mechanism and literature (citations from memory, not re-verified today)
**M1 LETF-EOD — leveraged/inverse-ETF rebalancing and dealer gamma hedging push the close in the day's direction.**
Cheng & Madhavan (2009, J. Investment Management) — LETFs must trade in the direction of the day's return near the close,
size ∝ L(L−1)·r·AUM; Shum, Hejazi, Haryanto & Rodier (2016, Review of Finance) — late-day volatility/continuation linked
to LETF rebalancing; Ivanov & Lenkey (2018, J. Futures Markets) — sceptical, effect small vs total volume; Baltussen, Da,
Lammers & Martens (2021, JFE) — negative dealer gamma drives market intraday momentum.
- SPY, QQQ, IWM. At T ∈ {15:00, 15:30}: r = price(T)/prior close − 1. Trade sign(r) if |r| ≥ θ·σ20 (σ20 = 20-day std of
  close-to-close returns, known before the session), θ ∈ {0, 1.0}. Exit 15:55. **4 configs.**

**M2 Intraday momentum — first half-hour → last half-hour** (Gao, Han, Li & Zhou 2018, JFE "Market intraday momentum").
- SPY, QQQ. r1 = prior close → 10:00. Enter 15:30 in sign(r1), exit 15:55. M2a: all days. M2b: only when sign(r12) =
  sign(r1), r12 = 15:00 → 15:30 (the paper's second predictor). **2 configs.**

**M3 VWAP reversion in index ETFs on calm days** (liquidity provision / mean reversion when no informed flow; SPY context).
- SPY, QQQ, IWM. Calm gate (both): SPY 09:30-10:30 range below its 20-day median; and at decision time |SPY/prior close
  − 1| < 0.5 σ20. Decisions 10:30-15:00 every minute. z = (close − session VWAP) / ATR5. Enter against z when |z| ≥ Z
  (re-armed after |z| < Z/2); exit when a bar closes back through VWAP, after 30 minutes, at the stop, or 15:55.
  One position per symbol at a time. Z ∈ {1.5, 2.5}. **2 configs.**

**M4 Opening-drive continuation, entry 09:50, low-cost zone** (order-flow persistence after the open; Heston, Korajczyk &
Sadka 2010 JF intraday periodicity; the low-cost zone makes a small continuation affordable).
- Names: the low-cost zone from COSTMAP (rule fixed now): in both caches, FIT median price ≥ $5 and dollar volume ≥ $20M,
  LIVE-L market-exit cost at 3 × ATR5 ≤ 0.04R; if fewer than 40 names qualify, the 40 lowest-cost names (written to
  `lcz_names.txt` by `lcz.py`, from FIT descriptive data only — no outcome used).
- drive = close(09:49)/open(09:30) − 1; z = |drive|/σ20. Enter 09:50 in sign(drive) if z ≥ D, D ∈ {0.5, 1.0}; exit
  15:55 or after 60 minutes. **4 configs.**

**M5 Strike pinning on SPY/QQQ** (dealers long gamma at heavily-held strikes hedge toward the strike into expiry: Avellaneda
& Lipkin 2003 Quantitative Finance; Ni, Pearson & Poteshman 2005 JFE; Golez & Jackwerth 2012 JFE). No historical open
interest exists (options_1201/data/DATA.md), so the $5 strike grid is the high-OI proxy.
- At 14:30: K = nearest multiple of $5; d = (K − P)/P. If 0.05% ≤ |d| ≤ 0.35%, trade toward K; exit at K (limit, filled at
  K), the stop, or 15:55. M5_all: every session (daily SPY/QQQ expiries from late 2022; EARLY is information only).
  M5_opex: third-Friday monthly expiry only. **2 configs.**

## Metrics reported per config and split (LIVE-L primary)
R/trade, trades/day, day-clustered t, green-day %, green-week %, positive-month %, R by SPY day type (prior close → close:
up ≥ +0.25%, down ≤ −0.25%, flat between), best-day share of total R and R/trade without the best day, random-side
control percentile; gross R, cost, stop rate; LR8 and LR8+spread alongside.

## Pass bar (same as the other two agents), on CHECK and on T2, LIVE-L
t ≥ 2.5; green days ≥ 60%; green weeks ≥ 70%; positive months ≥ 75%; positive mean R in every SPY day type; best-day
share < 20%; mean R above the 95th percentile of the random-side control. FIT and EARLY are reported, not gated.

## Count
14 configs. Cumulative ≈ 10,161 → ≈ 10,175. The COSTMAP (part A) is descriptive and not counted. Anything added after
this file is labelled post-hoc and counted.
