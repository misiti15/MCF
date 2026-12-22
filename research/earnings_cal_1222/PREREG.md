# earnings_cal_1222 — pre-registration of the H3 split (written BEFORE any split was scored)

*Educational only — not financial advice. Research only (Tue 2026-12-22): no config, setup, exit, ledger or account
change. Data: Alpaca news (GET only) and the live earnings lists on the data branches; bars only after 16:05 ET.*

## Question
Round 1 of the up-day short study (research/bdi/upshort_1222, H3 NEWS-DRIFT) used "prior session fell <= Z on >= 2x
its 20-day volume" as a news proxy. Its edge over the random short was the only one that held (+0.03..+0.08R excess),
but it was not positive. Is the edge concentrated in drops that came from EARNINGS (a real event with known post-
earnings drift), or in the other drops?

## Data and window (fixed now)
- Calendar: this folder's news-derived table `earnings_calendar.csv` (Alpaca news feed, source fiscal.ai, earliest
  article in this account 2026-04-29). Nasdaq lists (nasdaq_ref.csv, 2026-10-02..12-22) are for validation only.
- Bars: the open lab frames are not in this container, so frames are rebuilt in the scratchpad with the SAME pipeline
  (research/history2y/build_frames.py functions: Alpaca SIP 1-minute bars -> 5-minute -> mcf.research.setup_lab.build)
  for `research/lab_symbols.txt`, bars 2026-02-17..2026-12-21 (warm-up for ATR / adv20 / 20-day volume). Label:
  **2-year screen engine, rebuilt frames**. No date in the locked block 2024-11-01..2025-02-28 is touched.
- Scored sessions: 2026-05-01..2026-12-21 (the drop session must be on or after 2026-04-30, inside news coverage).
- Rule, costs, exits, universe, random baseline, day type: exactly round 1's score.py H3 (prior close-to-close <= Z,
  prior volume >= 2x its 20-day average, bar 10:00-13:00, rs <= 0, vwapDistPct < 0, rsi5 >= 60, first hit per
  symbol-day, prod_r + 1.2 bp borrow, adv20 >= $95M, price >= $5, easy-to-borrow common stocks). All 4 configs
  (Z in {-4%, -7%} x {t1s1, t05s1}); the PRIMARY config is round 1's finalist, prior<=-4% t05s1.

## Split (fixed now)
Drop session P = the session before the trade date.
- **EARN**: the calendar has an earnings event for the symbol whose reaction session == P (released before 09:30 ET on
  P, during P's session, or after 16:00 ET on the session before P / over the weekend or holiday before P).
- **OTHER-NEWS**: not EARN, and >= 1 article tagged with the symbol between 16:00 ET of the session before P and 16:00
  ET of P.
- **NO-NEWS**: neither.
- Info only (not a gate): EARN-WIDE = an earnings reaction session in {P-1, P}.

## What is reported (every config, every group)
n, sessions, avg R, avg R w/o best day, avg R w/o top 2 days, day-clustered t, excess over the same-minute random short
(and its day t), SPY-up-day avg R (09:50 -> close > +0.3%), best-day share. EARN minus non-EARN difference with a
day-block bootstrap (2,000 draws, seed 1222) 90% interval.

## Reading (fixed now)
- "Earnings carries the edge": primary config EARN excess > non-EARN excess by >= 0.05R with the bootstrap 90%
  interval above 0, and EARN n >= 100.
- "No difference": the interval contains 0.
- Either way this is research data only: no setup, admission or backlog line is written by this study. A lead goes
  to PROPOSALS.md as a suggestion for the lead / owner (pre-registration needed before any new setup test).
- Configs tried in this step: 4 (x 3 groups). Cumulative with round 1 (18): the split adds no new entry rule.
