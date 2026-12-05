# SMALLCAP_1205 — small-cap / catalyst universe study: pre-registration (2026-12-05 ~09:45 ET, before any score)

Educational only — not financial advice. Research only: no config, ledger, assignment, account or order changes.
Owner request 2026-12-05 "Run smallcap." Predecessor: round6_1205 (73 configs, 0 pass, bench/lab names only).
Locked block 2024-11-01..2025-02-28 is never requested or read (every fetch asserts; corporate actions queried by
quarter outside it; daily features computed per contiguous segment so no rolling window spans it).

## 0. Question
Round 5/6, the generator re-mine and the pocket miner found ~0 gross edge out of sample on ~470 bench names / 1,182 lab
names. Is there gross (and after-cost) intraday edge in the real small-cap universe, where the big intraday moves are?

## 1. Universe (point in time, per session d; all inputs from sessions < d)
- Symbols: Alpaca `/v2/assets` active + inactive, us_equity, exchange NASDAQ / NYSE / AMEX; symbols alphabetic, <= 5
  chars; names with warrant / unit / right / preferred / notes / debenture / % dropped; ETFs / ETNs / funds / trusts
  dropped by name words (sclib.ETF_WORDS); the 474 bench_cache names (t2 + t3) dropped.
- Survivorship patch: old tickers of merger acquirees and worthless removals from Alpaca corporate actions
  (2020-09..2024-10, 2025-03..2026-12), daily bars kept only before the delisting date. Name-change old tickers are not
  added (Alpaca maps their history onto the new ticker — checked on 13 pairs).
- Session filter: prior close $1–$50; 20-day average dollar volume (ADV20, sessions < d) >= **$2M**; ATR14 (simple mean
  true range, sessions < d) available. ADRs kept (they trade as common shares on these exchanges).
- In-play download selection (necessary-condition superset, so no trade is lost by it): daily bar of d has
  (H − min(O, PC)) >= 1.2 ATR or (max(O, PC) − L) >= 1.2 ATR, OR day-2 candidate (|prior-day return| >= 1.5 ATR and
  prior-day volume >= 2x its 20-day mean). Every config below requires, at decision time, an RTH move of >= 1.5 ATR
  (or the day-2 condition), so its triggers are inside the selection. Check: a fixed random control sample of 3,000
  NON-selected universe name-days (seed 1205) is downloaded and run through every config; expected triggers = 0
  (reported; any trigger there is reported as a selection leak).
- Data: SIP 5-minute bars 04:00–16:00 ET (split-adjusted) for selected name-days; daily bars for everything. Timestamps
  are UTC bar starts from Alpaca, converted to minutes from 09:30 ET of the same date. 1-minute bars only for finalist
  name-days.

## 2. Windows (fixed)
1. MINE on **T3** 2021-01-04..2022-12-30 (regime caution: 2021 small-cap mania).
2. CHECK on **T2** 2023-01-03..2024-09-13 — finalists only, scored once.
3. CHECK on **2024-26** = 2024-09-16..2024-10-31 + 2025-03-01..2026-12-04 (locked block excluded; features restart
   after it, so trades begin ~2025-03-31) — finalists only, scored once.

## 3. Engine ("SC5 walk", disclosed deviation from ENG1-A: the lab engine needs 1-minute lab frames of bench names;
these names have none, so a minimal 5-minute walk is used and labelled SC5 everywhere)
- Decision at the close of RTH 5-minute bar k (time = bar start + 5 min). Entry at the OPEN of bar k+1. No decision
  before 09:50 ET (owner rule) except config GG0 (information only, never deployable).
- R per share = max(0.25 x ATR14, mean (high − low) of the last 6 RTH 5-minute bars up to and including bar k).
  (0.25 ATR alone sits inside one bar's noise on in-play small caps.) Flat risk: $125 (0.125% of $100k).
- Exits: **hold** = stop 1R, flat at 15:55 (close of the 15:50 bar); **holdtr** = stop 1R, once the bar high (long)
  reaches +1R the stop trails at best − 1R, updated at bar close for later bars, flat 15:55; **t1s1** = target 1R /
  stop 1R, time stop 60 min (close of the 12th bar after entry), flat 15:55.
- Fills (pessimistic): stop fills at the stop, or at the bar open if the bar opens through it; a target fills only if
  traded THROUGH by max($0.01, 0.03%); if stop and target are both inside one bar, the stop is taken first.
- Book per config: first qualifying bar per symbol-day (no refire); <= 100 open positions; per-config −2R daily latch on
  closed SC-cost R; arena cost filter: skip the trade if its estimated SC cost for a stop exit > 0.15R (section 4
  NOTE); shorts only on names with ETB rate >= 0.9 in scratchpad/borrow/etb_rate.parquet (2026 snapshots: historical
  borrow is UNKNOWN; delisted names have no snapshot and are never shorted); capacity filter: skip if the position
  notional ($125 / R x entry price) > 1% of bar k's dollar volume (close x volume).

## 4. Costs (all shown; SC decides)
- gross; LR8 (r4lib.lr8_cost); LIVE-L (r4lib.livel_cost, cells_live.json; price < $5 uses the $5–10 cells, the most
  expensive per-bps cells) + 1.2 bp borrow on shorts.
- **SC (small-cap cost, decides)** = LIVE-L + spread term: spread_bps(cell) x (1 + 0.5 if the exit is a stop) / width_bps,
  width_bps = R / entry x 1e4. spread_bps(cell) = MEAN (not median: pessimistic) quoted relative spread (ask−bid)/mid of
  the prevailing SIP NBBO at 10:00, 12:00 and 14:30 ET on a fixed random sample of SELECTED in-play name-days: 40 per
  cell per window (T3, T2), seed 1205, cells = price {1–2, 2–5, 5–10, 10–20, 20–50} x ADV20 {2–5M, 5–20M, 20M+};
  quotes with ask <= bid or spread > 20% of mid dropped. Our live journals hold too few trades in these names to
  calibrate (they trade the bench / lab list), so the quote sample is the calibration. Table frozen in PREREG_ADD_COST.md
  before any config is scored. LIVE-L already contains some spread from larger names; adding the full quoted spread on
  top double-counts a little — deliberately pessimistic.
- NOTE (cost filter): the arena 0.15R filter is applied to the SC estimated cost of a stop exit; trades it removes are
  counted and their gross shown (information).
- Finalist check SC-Q: finalist trades re-costed at the real NBBO at entry and exit time (prevailing quote): reported.
- Finalist check 1M: finalist trades re-walked on 1-minute bars: reported (5-minute walk decides).

## 5. Mechanisms (14 configs + 1 info-only; each with its reason). Notation at decision bar k: O = RTH open, PC = prior
close, A = ATR14, VWAP from 09:30 (typical price x volume), HOD/LOD so far (RTH), cv = cumulative RTH volume / ADV20 shares,
pmv = 04:00–09:29 volume / ADV20 shares, bar vol share = bar volume / ADV20 shares.
| id | family | side | window (decision) | conditions | exit |
|---|---|---|---|---|---|
| GG1 | gap-and-go continuation, high RVOL (catalyst demand persists; shorts / late buyers chase) | long | 09:50–10:30 | gap O/PC−1 >= +10% and (O−PC) >= 1.5A; pmv >= 0.10; close > prior HOD (new high) and close > VWAP | holdtr |
| GG0 | same, INFO ONLY (never deployed) | long | 09:35–09:45 | same | holdtr |
| FP1 | first pullback after high-RVOL breakout (dip buyers on a fresh catalyst) | long | 09:50–13:30 | HOD − PC >= 2A; cv >= 0.5; HOD set >= 2 bars ago; 0.5A <= HOD − close <= 1.5A; close >= VWAP; close > previous bar high | holdtr |
| XF1 | parabolic over-extension fade (round 6 X1b retest: exhaustion of late momentum buyers) | short | 10:00–12:00 | (close − O) >= 2.5A | hold |
| VL1 | VWAP loss after a morning spike (spike buyers trapped, VWAP as the day's fair value) | short | 10:00–14:00 | HOD − O >= 1.5A with HOD set before 10:30; first bar closing below VWAP | hold |
| VR1 | VWAP reclaim after a morning flush (capitulation done, shorts cover) | long | 10:00–14:00 | O − LOD >= 1.5A with LOD set before 10:30; first bar closing above VWAP | holdtr |
| HCL | halt-proxy shock bar, continuation up (information shock not yet priced) | long | 09:50–14:30 | bar k: close_k − close_{k−1} >= 0.75A, bar vol share >= 0.05, close − min(O,PC) >= 1.5A | t1s1 |
| HFS | shock bar up, fade (liquidity-driven overshoot) | short | 09:50–14:30 | same as HCL | t1s1 |
| HCS | shock bar down, continuation | short | 09:50–14:30 | close_{k−1} − close_k >= 0.75A, bar vol share >= 0.05, max(O,PC) − close >= 1.5A | t1s1 |
| HFL | shock bar down, fade | long | 09:50–14:30 | same as HCS | t1s1 |
| D2CL | day-2 continuation of a big day-1 mover (slow diffusion of catalyst news) | long | 09:50–10:30 | day-1 return >= +15% and >= 2.0A, day-1 volume >= 3x its 20d mean, day-1 close in top 30% of its range; close > VWAP and close > prior HOD | holdtr |
| D2FS | day-2 fade of a big day-1 mover (overnight euphoria unwinds) | short | 09:50–11:00 | same day-1 condition; close < VWAP and close < O | hold |
| D2CS | day-2 continuation of a big day-1 loser | short | 09:50–10:30 | day-1 return <= −15% and <= −2.0A, volume >= 3x, close in bottom 30%; close < VWAP and close < prior LOD | holdtr |
| LSL | late-day squeeze into the close (short covering / momentum into the auction) | long | decision 15:00 only | (close − O) >= 1.5A; close in top 10% of the day range; cv >= 1.0 | hold |
| LSS | late-day flush into the close (forced selling) | short | decision 15:00 only | (O − close) >= 1.5A; close in bottom 10% of the day range; cv >= 1.0 | hold |

## 6. Selection and verdicts (fixed)
- **T3 finalist**: T3 gross avg R >= +0.15 AND T3 SC avg R > 0 AND >= 50 T3 trades.
- **One refinement wave (T3 only)**: for a family whose best T3 config has gross >= +0.08R, up to 2 extra configs per
  family, each <= 2 pre-stated changes, in PREREG_ADD1.md committed + pushed BEFORE they are scored. Families: GG, FP,
  XF, V, H, D2, LS.
- **BENCH PASS** (all required, SC costs): avg R > 0 on T3 AND T2; avg R w/o best day > 0 on each; best-day share < 50%
  on each; pooled (T3+T2) day-clustered t >= 2.0; 2024-26 avg R >= 0; >= 0.1 trades per session (pooled T3+T2);
  capacity: every taken trade <= 1% of the bar's 5-minute dollar volume (enforced by the filter; filtered share shown).
- Reported for every config on T3 and every finalist on every window: trades, trades/session, avg R gross / LR8 / LIVE-L /
  SC, w/o best day, w/o top 2 days, best-day share, day t, green-day % and median day R (information only, rule 26),
  trades removed by the cost filter and by the capacity filter, sub-$5 vs >= $5 split, shorts reported separately.
- A BENCH PASS gets a deploy stub under deploy/ (round-6 stub format) for the Sunday 18:07 seat fill; nothing is placed.
- Configs tried = 14 (+ GG0 info) + refinements; all reported.
- Comparison with bench names: each config's T3 gross is set next to the round-6 median gross (+0.012R) as context.
