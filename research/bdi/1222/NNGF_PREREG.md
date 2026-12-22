# NNGF-1222 — no-news gap-up fade short (BDI 2026-12-22, step 3 COVERAGE) — PRE-REGISTRATION

Educational only — not financial advice. Research only: no config, setup, exit, seat, ledger or account change.
Written and pushed BEFORE any trade of this rule is scored.

## Why (COVERAGE: a short that can make money on SPY-up days)
Owner goal 12-22: shorts are fine, even 100%, if they are profitable on up days. Today's three up-day-short rounds
(research/bdi/upshort_1222, _r2, _r3: 64 configs, none viable) all shorted WEAKNESS (relative laggards vs SPY or
sector, VWAP / PDH failures, late laggards, prior-day news drops, hedged pairs) and found "weak" names are bought back
in an up tape. This test shorts the opposite: STRENGTH that has no reason behind it.

Mechanism (named before the test): big price moves WITHOUT news tend to reverse, while moves WITH news drift
(Chan 2003, "Stock price reaction to news and no-news: drift and reversal after headlines"; the liquidity-shock
reading: a no-news gap is order-flow pressure that liquidity providers fade). A stock that opens far above its prior
close AND far above SPY's own gap, with no headline and no earnings release, and that has already slipped back under
its open by 09:50, is a liquidity overshoot being unwound; the reversal is stock-specific, so it should not need SPY
to fall. New ingredient: the 12-22 earnings calendar and news-count table (research/earnings_cal_1222), which the
earlier gap / opening-swing fades never had.

Prior results cited (same family, opening fades / gap fades): backlog `bdi-fade-opening-swing` (864 configs: shorts
after a big opening rip beat the same-time control +0.03R train / +0.07R valid but stayed negative after costs);
upshort_1222 live diagnosis (gap-up / strength was not measured; gap-DOWN names were the worst up-day shorts, −0.62R);
earnings_cal_1222 H3 split (news vs no-news did not separate next-day DRIFT shorts). Not a repeat of any upshort
round: no relative-weakness, news-drop, sector or hedge rule. Not a guarded area (rule 26): a NEW setup's entry rule,
no gate / cap / filter on a live setup, no day-type switch (the rule never reads SPY's direction; SPY's gap is used
only to measure how idiosyncratic the stock's gap is).

## Data and engine (2-year screen engine on the open lab frames; label "2-year screen")
- Frames: research/history2y/data/frames (5-min, decision bars 09:50-15:00, lab exits, outcomes `r_short_t1s1`),
  months 2026-05 .. 2026-12 (frames end 2026-12-03). The news table starts 2026-04-29, so the scored window is
  **2026-05-01 .. 2026-12-03** (about 150 sessions). The locked block 2024-11-01..2025-02-28 is never read
  (`lib.load_month` on non-locked months only, asserted).
- Costs: `mcf.research.gates.prod_r` (production + time-of-day costs) on t1s1, plus 1.2 bp borrow — exactly
  upshort_1222/score.py.
- Universe: adv20 >= $95M, close >= $5, atr_d > 0, easy-to-borrow common stocks (data/universe.csv, ETF / trust /
  fund names out; the upshort_1222 STOCKS set), not SPY / QQQ / IWM.
- News (research/earnings_cal_1222): NONEWS = no `news_daily.csv.gz` row with n_news >= 1 for (symbol, session) AND
  no `earnings_calendar.csv` event with reaction_date == session. **Look-ahead caveat (disclosed now):** a session's
  news bucket runs from 16:00 the day before to 16:00 that day, so a headline published after 09:50 also removes the
  name. The mirror group (same rule, WITH news) is reported to show whether the split matters.

## Rule (ONE config)
At the 09:50 bar (tod 950) only, short when ALL hold:
1. gap >= +3.0% (open vs prior close, frame column `gap`) AND gap − SPY's gap >= +2.5 points;
2. fromOpen <= 0 (at or below its own open at the 09:50 close) AND vwapDistPct < 0;
3. NONEWS (above).
Exit: lab t1s1 (1R = 0.25 × daily ATR stop, 1R target, else the lab's timed exit), costs as above. At most one trade
per symbol-day (one bar). No per-day cap.

## Reported (pass items in bold)
n, sessions, **avg R**, win %, **day-clustered t**, w/o best day, w/o top-2 days, best-day share, **excess vs the
same-minute random short** (same universe, tod 950, same costs) with its day-clustered t; halves H1 = 2026-05..08,
H2 = 2026-09..12-03; day types by SPY 09:50 → close (up > +0.3%, down < −0.3%, else flat; upshort_1222 method);
**up-day n / avg / w/o best up day**. Descriptive only (not part of the pass): the WITH-news mirror group, the
no-news-filter-off group, and t05s1 on the same entries.

## Pass bar (fixed now)
PASS needs ALL: n >= 100 on >= 30 sessions; avg R > 0 overall AND > 0 in both halves; day t >= **3.68**
(`t_required(865)`: lineage = the 864 opening-fade configs + this one); excess vs random > 0 with t >= 2.0;
w/o best day > 0 AND w/o top-2 days > 0, best-day share < 50%; SPY-up days n >= 30 with avg > 0 AND w/o best up
day > 0. NEAR-MISS = avg > 0, both halves > 0, up-day avg > 0, day t >= 1.5. REALLY BAD (11-19 admission rule) =
avg <= −0.05 with t <= −2, or < −0.03 on both halves.
Configs: 1. One run, no fixes after scoring. If it passes: backlog finalist + forward shadow, then a DECISION for an
arena seat (promotion hold respected). If not: backlog line parked with the config count.
