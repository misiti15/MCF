# STEADY_1201 ROUND 9 — pre-registration: an "in play" universe from the full Alpaca list (2026-12-02)

Educational only — not financial advice. Research only: no config, setup, account, assignment or ledger change; no
orders. Alpaca market-data GET only (daily and 1-minute SIP bars, SIP quotes) plus one read-only GET /v2/assets for the
symbol list. No secrets written. The locked block 2024-11-01..2025-02-28 is never requested (asserted in every fetch).

Written after the FIT iteration and **before any CHECK or T2 bar or quote was requested** (only the FIT daily-bar
segments 2024-06..2024-10 and 2025-03..2025-09 and FIT intraday data were fetched so far). CHECK
(2025-10-01..2026-11-27) and T2 (2023-01-03..2024-09-30) are each scored once with `final9.py` after the hashes in
`PREREG.sha256` are re-verified.

## Hypothesis
Rounds 1-8 used a fixed ~300-name liquid universe where the round trip costs ~0.045R and gross edge is ~0. On names
that are "in play" (gapping, heavy early volume, range expansion) moves are large relative to spread and fixed fees, so
the cost per R is lower; a small ensemble of the intraday indicators MCF already uses might then choose a side that
clears costs.

## Universe and in-play selection (point in time)
- **Symbols:** 13,210 = active + inactive (delisted) Alpaca us_equity assets on NASDAQ / NYSE / ARCA / BATS / AMEX,
  no OTC, no '.', '/', '-' symbols, no warrants / units / rights / preferreds / notes. Inactive names are included so T2
  is less survivor-biased; symbols that were renamed or reused are not mapped, so the bias is reduced, not removed.
- **Liquid names of the day** (`dfeat9.py`, daily bars before the session only): prior close ≥ $5, median 20-session
  dollar volume ≥ $10M, ≥ 15 of the prior 20 sessions traded; ≈ 2,650 per day on FIT. 2025-03-03 is dropped (its prior
  session is in the locked block). For the first weeks of March 2025 the 20-session lookbacks reach back to October
  2024 (stale but never locked or future data).
- **In-play scores at 09:45** (`open9.py`, `pool9.py`; eligible: ≥ 10 traded bars in 09:30-09:45, price ≥ $5),
  cross-sectional percentile ranks among the liquid names: |gap| (`agap`), |gap| / ATR20 (`gapz`), 09:30-09:45 volume /
  ADV20 (`rv15`), premarket volume / ADV20 (`pm`), prior-day range / ATR20 (`rx`), and the mean rank of the five
  (`comp`). News count (Alpaca news starts 2026-04-29) cannot exist on T2 or FIT and is not used. Short-interest /
  borrow history is not available point in time from Alpaca, so it is not used.
- **Decisions:** every 15 minutes 09:45..15:00 at the bar close; entry at the real NBBO at decision + 2 s (long buys
  the ask, short sells the bid); exit at the real NBBO at the exit time + 2 s; holds 15 / 30 / 60 / 120 / 240 minutes or
  to 15:55 (time stop 15:55 for every hold).
- **Costs:** the real spread at entry and exit, plus the LIVE-L non-spread items (round-6 `r6lib.nonspread`: 1 bp
  cushion, max(1 bp, $0.01) exit, SEC/TAF/CAT, LIVE-L b × w slippage, 1.2 bp borrow on shorts). Secondary: LR8 + spread
  (no b × w). R unit w = max(10 bps, 2 × σ30 × √minutes held) (round-6 convention).

## Indicators (`feat9.py`; bars that closed by the decision only)
gap sign; VWAP distance (σ units); 15-minute opening-range break (+1 / −1 / 0) and failed break; return since open
minus β60 × SPY; return since open minus the best-correlated SPDR sector ETF (60 prior sessions); RVOL trend (last
15 minutes vs the session's average 15 minutes); EMA20 vs EMA60 trend; pullback to EMA20; last-15-minute return; SPY
trend. MCF's own Market Compass / Hunch / setup counts are not re-used: round 7 found them ≈ 0 out of sample.

## FIT iteration (in sample; `explore9.py`, `explore9b.py`, tables in `out/`)
- **Selection effect (random time and side, `out/fit_diag.json`):** on the top-10 `comp` names the LIVE-L cost is
  0.042-0.072R and the spread 0.03-0.10R (by hold), vs 0.068-0.148R and 0.05-0.18R on 10 random liquid names. In-play
  selection roughly halves the cost per R, as hoped. Random entries still lose −0.065 to −0.16R per trade.
- **Stage 1:** 6 scores × K 5/10/20 × 17 indicator families (6-vote and 8-vote momentum / fade with thresholds,
  gap-and-go, gap fade, trend pullback, VWAP reversion) × 3 windows × 6 holds = **5,508** cells. **23 positive**;
  best t = 1.10 (n = 105).
- **Stage 2:** relative-strength-vs-sector z at a fixed time (60-270 min) × momentum / fade × vote filter × hold × N
  × 3 scores × 2 K = **1,620** cells. **17 positive**; best t = 0.82.
- **Feature diagnostics:** 12 signed features × 2 holds (24) on top-20 `comp` names. Only RS vs sector (+0.025R to
  the close, t 2.8) and ORB / return since open (t ≈ 2.1) carry anything; each is about a third of the round trip.
- **Trials this round:** 5,508 + 1,620 + 24 + 12 random diagnostics + 6 frozen = **7,170**. Cumulative about
  3,074,529 → **about 3,081,699**.
- **Expectation:** nothing on FIT clears the bar; the six are the best of each family on FIT and are registered to
  test in-play selection honestly, not because they passed.

## Frozen configs (`out/configs9.json`; FIT in-sample, LIVE-L)
| Config | In-play set | Rule | Window / hold | FIT n | FIT R (t) | Green days | Trades/day |
|---|---|---|---|---|---|---|---|
| R9A | top 20 by \|gap\| | gap-and-go: OR break, VWAP side, RS vs sector all in the gap direction, RVOL trend ≥ 1 | first signal 10:30-13:30, hold 240 min | 588 | +0.021 (0.65) | 40 % | 3.5 |
| R9B | top 10 by \|gap\| | gap fade: failed OR break in the gap direction, back across VWAP, RS vs SPY against the gap | first signal 09:45-10:30, hold 120 | 105 | +0.039 (1.10) | 21 % | 0.6 |
| R9C | top 5 by comp | gap fade (as R9B) | first signal 09:45-15:00, hold 120 | 142 | +0.022 (0.45) | 23 % | 0.8 |
| R9D | top 20 by \|gap\| | RS-vs-sector momentum at 11:30: 5 largest \|z\| with ≥ 5 of 6 votes agreeing | 11:30 → 15:55 | 693 | +0.015 (0.75) | 46 % | 4.1 |
| R9E | top 10 by comp | as R9D, 10 largest | 11:30 → 15:55 | 481 | +0.017 (0.66) | 47 % | 2.9 |
| R9F | top 20 by \|gap\| | 6-vote momentum ensemble, all 6 agree (gap, VWAP, ORB, RS SPY, RS sector, EMA) | first signal 10:30-13:30 → 15:55 | 1241 | +0.000 (0.02) | 46 % | 7.4 |

Votes for R9D/E/F: gap sign, VWAP side, OR break, RS vs SPY, RS vs sector, EMA trend (3-10 indicators each: R9A 5,
R9B/C 4, R9D/E 7, R9F 6, plus the in-play score).

## Bars (each split separately; a pass needs CHECK and T2)
- **Strict:** R > 0 with day-clustered t ≥ 2.5; ≥ 60 % green days; ≥ 70 % green weeks; ≥ 75 % positive months;
  positive mean R on SPY up / down / flat days (±0.3 % open → close); best-day share < 20 %; R above the p95 of the
  random-entry control (same in-play names traded by the config, random decision time in the config's window — 10:30-
  13:30 for R9D/E — random side, same hold, 200 reps). Days without trades count as not green.
- **SOLID (information):** R > 0, t ≥ 2, ≥ 55 % green days, ≥ 60 % green weeks, annualised Sharpe ≥ 1.5.
- **Also reported:** LR8 + spread, random-direction control (same entries), the decomposition (random entry on the
  same in-play names vs the system = indicator effect), random entries on in-play vs random liquid names (selection
  effect on cost per R), deflated Sharpe over about 3,081,699 trials, long / short, per-criterion misses.
- **Rule-change context:** bench simulation under today's cost rules over every window; LR8 fee rates went live
  2026-11-12, inside CHECK, and are applied uniformly. No live ledger change touches these rows.

## Scoring procedure
For CHECK and T2: `daily9.py`, `dfeat9.py`, `open9.py`, `pool9.py SPLIT frozen` (top 20 by |gap| and by comp + 10
random liquid names), `bars9.py`, `quotes9.py`, `feat9.py`, then `final9.py SPLIT` once.
