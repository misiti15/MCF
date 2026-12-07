# SWARM_1207 lane C - earnings-event patterns: pre-registration

Educational only - not financial advice. Research only (no orders, config, ledger or assignment changes).
Written and pushed BEFORE any scoring (2026-12-07). Data source label: 2-year backtest-type history (docs/GLOSSARY.md), never Live.

## Data and common settings

- Reports: `earnings_yf` via `swarmlib.earnings()` (1,018 names; EPS estimate / actual / surprise %, bmo / amc / dmh).
  The owner's "beat" and "prior reports positive" are tested on REAL EPS surprise (surprise_pct > 0), not a proxy.
  One family layer (C01 L6) also tests the price-only proxy (prior post-report reactions up) for names with no EPS data.
- Release timing, handled conservatively: `react_date` = the first full session that trades on the news (bmo -> report
  date, amc -> next session, dmh/unknown -> report date, i.e. the earliest session that could carry it; dmh/unknown
  rows are < 2%). The pre-report close = the close of the session before `react_date` (before the release for bmo and amc).
  Decisions are at the CLOSE of the react day or a later session (daily families), or at a snapshot time ON the react
  day / day 2 (intraday families), never before the release.
- Daily panel for this lane ("C panel"): Alpaca SIP daily bars (split-adjusted) for the 1,018 report names, already
  fetched by lane B (2019-01-02..2024-10-31 and 2025-03-01..2026-12-04; the locked block 2024-11-01..2025-02-28 was never
  requested and is asserted absent). Same windows as the harness: T3 2021-01-04..2022-12-30 (mine), T2
  2023-01-03..2024-09-13 (confirm), X 2024-09-16..2026-12-03 minus the locked block (check). Built with the harness's
  definitions (ATR14 simple mean of true range through yesterday = `atr`, incl. today = `atr_c`; adv20; rvol; segments
  break on a > 7-day gap; forward d1/d2/d3/d5 close-to-close in `atr_c` with MFE/MAE). Using the Alpaca panel instead of the
  bench_cache daily panel roughly doubles the T3/T2 report names (bench_cache has ~355 report names in T3).
  Survivorship caveat: the 1,018 names are today's names; dead names are missing in T3/T2 (biases longs slightly).
  The day-matched z (same date, all C-panel names) removes the market's day effect but not survivorship.
- Intraday families (C04, C09, C17) use the harness snapshot panels (`snap_<WIN>`, ~465 / 472 / ~1,180 names).
- Horizons: daily families d1, d2, d3, d5 (close 1/2/3/5 sessions later) unless stated. d5 is scored through the harness by
  aliasing the d5 columns into the d3 slots (costs then carry 3 borrow days and the options view uses H=3 nights - labelled
  approximate); horizon is recorded as "d5".
- Outcome `dir` in the pre-registered side unless stated. Universe = harness `default_universe` (price >= $5,
  adv20 >= $2M, ATR 0.3-25% of price) on both events and base. Base = all C-panel names at the same close (harness).
- Each record also carries a `layer_vs_parent` block: the hit rate / avg R of the parent event set (e.g. every post-report
  drop of the same size), so a context layer is judged against the plain event, not only against all stocks.
- Deflated bar = sqrt(2 ln N), N = every pattern scored in this lane (planned 740 -> bar ~3.64). Verdicts by
  `swarmlib.classify` + mechanism. 2024-26 (X) hit rate is the headline.
- "No major news" (owner's filter) is NOT testable: news exists only from 2026-04-29. Stated, not proxied.
- Side legend: L = long, S = short; cont = continuation of the reaction, rev = reversal.

## Families (mechanism, grid, count)

| id | family | mechanism | grid | patterns |
|---|---|---|---|---|
| C01 | OWNER'S SCANNER: post-report drop bounce | a sharp drop after a good report in a stock with a strong record and an uptrend is an overreaction (liquidity demand, de-risking); buyers who trust the record step in -> corrective bounce | drop since pre-report close <= -x, x in {3,5,8,12}% x timing {react-day close; first close within react..react+2 that crosses -x} x context {L0 none; L1 beat now; L2 L1 + >= 3 of the prior 4 reports beat; L3 L2 + 1-year return > 0; L4 L3 + 5-session return >= -15% (week band); L5 L3 + react-day rvol >= 2; L6 PROXY: >= 3 of the prior 4 post-report reactions up + 1-year return > 0} -> L x h {d1,d2,d3,d5} | 4x2x7x4 = 224 |
| C02 | PEAD by EPS surprise | investors under-react to surprises; prices drift in the surprise direction for days/weeks | surprise >= {10,25}% -> L; <= -{10,25}% -> S; x reaction {any; agrees in sign} x h4 | 4x2x4 = 32 |
| C03 | PEAD / reversal by reaction size | big information moves drift (under-reaction) or overshoot (liquidity) | react move (pre close -> react close) >= {2,3,4} ATR or <= -{2,3,4} ATR x side {cont, rev} x h4 | 6x2x4 = 48 |
| C04 | gap-and-go vs gap-fade (intraday, react day) | a report gap that holds its open by 10:00 is accepted (continuation); one that fails is rejected (fade) | gap >= +{3,6,10}% or <= -{3,6,10}% x tod {10:00, 10:30} x state {hold -> cont side, fail -> fade side} x h {rod, d1} | 6x2x2x2 = 48 |
| C05 | pre-report drift / run-up | attention and anticipation lift prices into reports; big run-ups into a report get sold on the news | (a) close 6 sessions before react day -> L, triggers {all, >= 3/4 prior beats, 20d return > 0, 20d return < 0} x h {d3, d5 (= exits at the last pre-report close)}; (b) pre-report close: 20d return >= +{10,20}% -> S, <= -{10,20}% -> L x h {d1, d3} | 8 + 8 = 16 |
| C06 | day-2 continuation | a second day in the same direction confirms the news is absorbed by real holders; a day-2 reversal marks exhaustion | close of react+1: react >= +{2,3} ATR or <= -{2,3} ATR x day-2 return {same sign, opposite} x side {react direction, against} x h4 | 4x2x2x4 = 64 |
| C07 | reaction vs market | an idiosyncratic drop on a green market day is stock-specific information (drift); a drop on a red market day is partly beta (reverts) | react <= -2 or >= +2 ATR x SPY react-day return {>= +0.5%, <= -0.5%} x side {cont, rev} x h4 | 2x2x2x4 = 32 |
| C08 | peer sympathy (point-in-time correlation peers) | information in a reporter's numbers spills to its peers with a lag (slow cross-firm diffusion) | leader react move >= {2,3} ATR, up or down; peers = leader's 5 most correlated names (120 prior sessions, re-estimated monthly) not reporting within +-3 sessions; peer state at its react-day close {lagged: same-direction move < 0.25x leader's ATR move; followed: >= 0.5x} x side {leader direction, against} x h {d1, d3} | 2x2x2x2x2 = 32 |
| C09 | report-day first-hour reversal / extension (intraday) | early report-day order flow overshoots; a VWAP reclaim against the gap shows the gap is being rejected, a range extreme shows it is accepted | gap >= 1 ATR up / down x tod {10:30, 11:00} x state {VWAP reclaimed against the gap -> fade side; price in the top/bottom 20% of the day's range in the gap direction -> cont side} x h {rod, 60} | 2x2x2x2 = 16 |
| C10 | realized vs typical move (options angle) | an outsized reaction vs the name's usual report move is more likely an overshoot; a tiny one leaves the information to be priced later | ratio = abs react move / median abs react move of its prior 4-8 reports (>= 4 needed), bins {>= 2, >= 1.5, <= 0.5, <= 0.3} x react up / down x side {cont, rev} x h {d1, d3}; plus a descriptive (uncounted) table: how often the react-day move clears the chooser options break-even | 4x2x2x2 = 32 |
| C11 | beat-but-dropped / miss-but-rose | when price disagrees with the fundamental surprise, the disagreement resolves (owner's thesis: toward the fundamentals) or the price knew better (guidance) | surprise >= {5,15}% with react <= -{1.5,3} ATR; surprise <= -{5,15}% with react >= +{1.5,3} ATR x side {toward fundamentals, with price} x h {d1, d3, d5} | 2x2x2x2x3 = 48 |
| C12 | beat streaks | consistent beaters keep beating and are bought; a broken streak disappoints holders who expected more | >= 4 consecutive beats incl. now -> L x react {any, up, down}; >= 4 prior beats then a miss -> S x react {any, down} x h4 | 5x4 = 20 |
| C13 | short-volume squeeze after a drop | heavy short-sale volume into a drop is short-term liquidity provision / crowded shorts; covering lifts the price | react drop <= -{5,10}% and FINRA short-volume ratio (pre-report session, published before the react close) >= {0.5, 0.6} -> L x h4 | 2x2x4 = 16 |
| C14 | react-day close location | a big reaction that closes at its extreme shows persistent demand (cont); one that closes away from it shows rejection (rev) | abs react >= 2 ATR, up / down x close location {top 20% of range, bottom 20%} x side {cont, rev} x h {d1, d3} | 2x2x2x2 = 16 |
| C15 | earnings breakout to a 52-week high | new highs on news face no overhead supply (anchoring; George-Hwang) -> drift | react >= +{2,3} ATR x close at a 52-week closing high {yes, no} -> L x h4 | 2x2x4 = 16 |
| C16 | week-after drift | slow diffusion continues after the first week | close of react+5: react >= +3 or <= -3 ATR x side {cont, rev} x h {d3, d5} | 2x2x2 = 8 |
| C17 | day-2 open (intraday, react+1 10:00) | a day-2 extension past the report close is follow-through buying/selling; a day-2 reversal is exhaustion | react >= +2 / <= -2 ATR x day-2 10:00 state {extends >= 0.5 ATR past the react close in the react direction -> cont side; reverses >= 0.5 ATR -> rev side} x h {rod, 60} | 2x2x2 = 8 |
| C18 | reaction volume | a big move on modest volume is fragile (rev); on very heavy volume it is institutional repositioning (cont) | react <= -2 or >= +2 ATR x react-day rvol {< 2, >= 4} x side {cont, rev} x h {d1, d3, d5} | 2x2x2x3 = 24 |
| C19 | control: same drop WITHOUT a report | tests whether the earnings context matters at all for the owner's bounce | 1-day drop <= -{5,8}% (pre close -> close), no report within +-10 sessions, 1-year return > 0 -> L x h4 | 2x4 = 8 |
| C20 | stacked layers on the owner's scanner | the owner's "if all these pieces fall into place" - more independent confirmations should raise the bounce rate | C01 L3 (first-cross timing) with x in {5, 8}% + one of {SPY 5-session return > 0; react-day rvol < 2; decision-day close in the top half of its range (buyers stepped in); all three} -> L x h4 | 2x4x4 = 32 |

Planned total: 740 patterns (deflated bar sqrt(2 ln 740) = 3.64). If a family is cut for time, the count used for the
bar stays the FULL planned 740 (conservative) and the cut is reported.

## What is not testable / limits (stated up front)

- "No major news": news only from 2026-04-29 - untestable on T3/T2.
- Implied volatility / option prices are not available: the options angle uses the options_hold_1206 chooser break-evens.
- Sector membership is not in the data: peers are point-in-time return-correlation peers.
