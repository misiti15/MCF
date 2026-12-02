# Intraday options (entry 09:35-12:00 ET, exit same day) — pre-registration (2026-12-02)

*Educational only — not financial advice.* Research only: read-only GET on `data.alpaca.markets` (stock bars, stock
NBBO quotes, option bars, live option snapshots). No trading endpoints, no orders, no secrets written. The locked
block 2024-11-01..2025-02-28 is never requested (`idlib.assert_open` in every fetch path; FIT March 2025 starts
2025-03-04 because 2025-03-03's prior session is locked). No MCF live rule applies to options; LR8 fees
(2026-11-12) are stock-only and not used here.

Written after the FIT exploration and **before any CHECK or T2 option data was requested**. Already fetched for
CHECK / T2 at this point: underlying 1-minute and daily bars, underlying NBBO mids at 09:45 / 10:00 / 10:30 / 11:00 /
11:30 / 12:00 / 15:30, features and entry lists (`under.py`, `umid.py`, `feat.py`, `entries.py`). No outcome of
any of these was computed or looked at. After this file is committed: `chain.py SPLIT`, `opts.py SPLIT`, then
`partA.py SPLIT --kfile partA_k.json`, `practices.py SPLIT` and `score.py SPLIT`, each split scored once.

## Splits and universe
- FIT = 2024-10 + 2025-03-04..2025-09 (168 full sessions; exploration). CHECK = 2025-10-01..2026-11-27 (289 full
  sessions). T2 = 2024-01-18..2024-09-30 (176 full sessions; option-data part only). 13:00 early closes dropped.
- Names: SPY, QQQ, IWM, NVDA, TSLA, AAPL, AMZN, META, MSFT, GOOGL, AMD (no in-play additions).

## Prices and costs
- Real OPRA 1-minute option bars. A trade needs a real bar in the entry window (minutes g..g+2) and, for the
  headline, in the exit window (order minute .. +2). Exits with no bar there are priced by Black-Scholes at the entry
  IV (**fallback**), reported separately, never in the headline.
- Contract: calls for long, puts for short. Expiry per DTE bucket 0 / 1-2 / 3-7 / 8-14 = the listed expiry nearest
  0 / 1 / 5 / 10 calendar days. Strike = the strike that traded that day nearest the Black-Scholes strike for the
  target |delta| 0.3 / 0.5 / 0.7 at the 5-minute ATM IV known at the decision (no skew).
- Spread: full bid-ask % of mid, median by name x DTE bucket x delta bucket from live snapshots of 0-14 DTE contracts
  taken 2026-12-02 (11:03 ET taken; 12:00, 13:00 and, if available before scoring, 15:30 ET added; pooled median;
  `spreads.py`; the final table is committed with the results and is outcome-independent). Half spread each side x
  **1.5 stress**; entries before 10:00 pay x1.5 more on the entry side (no opening snapshot exists). Limit fills pay
  no entry half spread. + $0.05 per contract per side. Sensitivities reported: measured x1.0 (no open add-on) and
  x2.25. 10:00 ET snapshot could not be taken today (study started 11:03 ET).

## Part A — move map (descriptive, no strategy claims)
1. Break-even move per name x DTE x delta: MAP trades (10:00 entry at market, both calls and puts, exit at market
   15:30), isotonic fit of net return on the favourable underlying move (ATR14 units), zero crossing.
2. Share of name-days whose 10:00 -> 15:30 NBBO-mid move reaches the break-even up / down / either way, and whose best
   excursion reaches it.
3. Predictability at 09:45 / 10:00 / 10:30 / 11:00 / 11:30 / 12:00: target = mid move to 15:30 >= k x ATR14 in a
   direction, k per name frozen from FIT (`partA_k.json`, the 0.5-delta 3-7 DTE break-even). Directional features:
   gap continuation / fade (|gap| > 0.3 ATR), 15-min opening-range state, VWAP side, return since open |z| > 1,
   strength vs sector SPDR |z| > 1 (vs SPY for QQQ/IWM), Market Compass (SPY from open > +-0.3 %), 4-way momentum
   agreement. Magnitude features: RVOL > 1.5, |gap| > 0.5 ATR, prior-day range > 1.2 ATR, FOMC day, CPI day,
   weekday, |return since open z| > 1. Reported: hit rate, base rate, lift, day-clustered t.
   FIT result: no directional feature has lift outside 0.90-1.12 or |t| > 1.2; magnitude features do (prior-day
   range > 1.2 ATR lift 1.20, RVOL > 1.5 lift 1.13, |gap| > 0.5 ATR lift 1.10).

## Part B — entries, exits, grid
- Windows: W1 decisions 09:35-09:45, W2 10:00-10:29, W3 10:30-12:00. Decision at minute g uses closed bars m < g.
- Sources (`entries.py`, first qualifying decision per name-day-window): **MOM** R10F-style in-play momentum (top 3
  of the 11 by rank |gap|/ATR + rank RVOL, 4 momentum inputs agree, |S| >= 0.5, every 5 min; K and theta fixed a
  priori, not tuned); **ORB** opening-range break event (5-min range in W1, 15-min in W2/W3); **VWAP** reclaim /
  loss event (close crosses VWAP after 4 (W1) / 10 closes on the other side); **RAND** control = one uniform random
  decision minute and random side per name-day-window (seed 1202).
- Entry styles: MKT (bar vwap + half spread), LMT (limit at the contract's last bar vwap before g, filled at the
  limit if a print <= limit - $0.01 occurs within 5 minutes, else no trade), LMTC (LMT, unfilled -> market at g+5).
- Exits (all end 15:50 unless T1530): T1530, T1550, T60, T120; premium stop/target P30, P50, G50, G100, P30G50,
  P30G100, P50G50, P50G100; underlying stop/target in ATR14 U25_50, U25_100, U50_50, U50_100, U50 (stop only);
  trailing on the underlying TR25, TR50 (ATR from the best close); VWL (close on the wrong side of VWAP, >= 5 min
  after entry); SO50 (half at +50 % premium, rest 15:50); SO50V (half at +50 %, rest on VWL).
- Return = net $ / $ paid (premium + entry half spread + fee) = % of premium after costs.
- FIT grid: 3 sources x 3 windows x 3 styles x 4 DTE x 3 deltas x 22 exits = **7,128 signal cells** (plus RAND
  cells as controls). FIT: 156 cells had gap t >= 2.5 vs the matched random control; best day-clustered mean t 1.86.
  With 7,128 tries a max t near 4 is what chance gives; FIT is not evidence.

## Frozen configs (`configs.json`; FIT in sample, costs as above with the 11:03 table)
| id | rule | FIT n | mean | t | gap vs matched random (t) | green days |
|---|---|---|---|---|---|---|
| F1 | VWAP cross 09:35-09:45, 1-2 DTE 0.5 delta, market, underlying stop 0.5 / target 0.5 ATR else 15:50 | 337 | +5.9 % | 1.68 | +14.7 pts (3.73) | 48 % |
| F2 | F1 with limit at bar VWAP, chase at market after 5 min | 336 | +6.8 % | 1.86 | +14.6 (3.55) | 48 % |
| F3 | F1 with premium target +100 % else 15:50 | 337 | +4.2 % | 1.14 | +12.6 (2.59) | 50 % |
| F4 | F1 with 0 DTE | 297 | +1.5 % | 0.19 | +14.2 (1.81) | 49 % |
| F5 | 15-min opening-range break 10:00-10:30, 0 DTE 0.5 delta, market, premium target +50 % else 15:50 | 464 | +0.7 % | 0.20 | +6.3 (1.35) | 54 % |
| F6 | MOM 10:00-10:30, 0 DTE 0.5 delta, market, premium -30 % / +50 % else 15:50 | 120 | +5.9 % | 1.31 | +8.8 (1.42) | 51 % |
| F7 | VWAP cross 10:30-12:00, 1-2 DTE 0.5 delta, limit + chase, premium -50 % / +50 % else 15:50 | 608 | +0.9 % | 0.36 | +6.0 (1.98) | 52 % |
| F8 | F1 held to 15:50 (exit baseline) | 335 | +2.0 % | 0.47 | +10.2 (2.03) | 44 % |

F1/F2/F3/F8 differ only in entry style or exit (mechanics comparison); F4 only in DTE.

## Bar (each holdout separately, costs x1.5)
- **PASS:** gap vs the name-day-matched random-entry control (same window, style, contract and exit; cluster-robust
  t by date) **t >= 2.5 on CHECK and on T2**. Labelled **PASS-profitable** only if the mean after costs is also > 0
  on both.
- **Near-miss:** gap t >= 2.0 on both, or >= 2.5 on one with a positive gap on the other.
- Reported per config and split: n, mean % of premium after costs + day-clustered t, median, win rate, green days,
  green weeks, best-day share and mean without the best day, calls and puts separately (with their gaps), gap vs
  the all-name random control, fallback-included mean, the two cost sensitivities, per-name means.
- **Alert spec rule (fixed now):** the WATCH alert uses the config with the highest min(gap t CHECK, gap t T2) among
  configs with mean > 0 on both holdouts; if none, the config with the highest min(gap t) is offered as an
  unvalidated WATCH-only candidate, labelled as such.

## Disclosures
- FIT ATM IVs were computed with a per-contract bisection loop; before CHECK/T2 `chain.py` was switched to a
  vectorised bisection of the same quantity (same strikes, bars and formula) for speed.
- The FIT grid and these FIT numbers use the 11:03 spread table; the final table (more snapshots) will shift FIT
  numbers slightly; FIT is re-run with it for the report, the frozen configs do not change.

## Configurations
This study: 7,128 FIT grid cells + 133 Part-A feature cells (descriptive) + 8 frozen = **7,269**. steady_1201
cumulative about 3,134,233 -> **about 3,141,502**. The options_1201 swarm's 44 configs are part of the earlier count.

## Hashes
`PREREG.sha256` lists sha256 of this file, `configs.json`, `partA_k.json` and the code (`idlib.py`, `under.py`,
`chain.py`, `umid.py`, `feat.py`, `entries.py`, `opts.py`, `stats.py`, `partA.py`, `practices.py`, `score.py`,
`spreads.py`, `snap.py`, `explore.py`).
