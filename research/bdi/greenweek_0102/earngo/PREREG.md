# GW7 EARN-GO-2 — earnings reaction day, structural stop, ride to 15:55 — PRE-REGISTRATION

Educational only — not financial advice. Research only: no order, config, setup, exit, seat or rule change.
Written 2027-01-02 (UTC) BEFORE any trigger below was scored (only schemas, date ranges and file hashes were read).

## Why this is not a repeat (prior work, cited)
- EARN-GO / ULT-28 (research/ultimate_1119/round4/ULT-28, research/crunch/wave2/earn/RESULTS.md): first with-gap HOLD
  bar 09:50-12:30, 0.25-dATR brackets or 60-min time cap -> FAIL (1,110 trades, -0.070R, t -2.44; signal minus
  same-name random bar -0.125R). Owner closed it (EARN-CLOSE, 2026-11-19).
- Move Hunt earn-catalyst S1-S4 (research/movehunt_1209/earn-catalyst/RESULTS.md, 40 configs, 2-year screen t1s1):
  event days are ~10x the base rate for top movers, but 0.25-ATR lab brackets on names that swing 1+ ATR lose
  (random event-day entry -0.05R long / -0.10R short). Its written next step: 1-minute bench with a STRUCTURAL stop
  (OR / session extreme) and a rest-of-day exit. That is this study.
- OD-D / EARN-ODD (research/movehunt_1209/open-drive/RESULTS.md): earnings gap-down held, OR-low break short,
  VALIDATE +0.092R; skeptic: the gain sits in short-sale-restricted (Rule 201) names. Owner chose "retest" (12-11):
  1-minute re-test with Rule-201-aware fills. Rule A-short below is that retest (with the structural exit).
- Daily ER study (research/bdi/earnings/NOTES.md): no close-to-close reaction edge after costs.

## Data (fixed)
- 1-minute SIP bars: data/cache_hist/1Min (read-only copy at /tmp/claude-0/s/804116598332/scratchpad/wbt/root/data/
  cache_hist/1Min, 1,226 symbols, 2024-09-16..2026-12-03). Bars in 2024-11-01..2025-02-28 are filtered out at read
  time (pyarrow filter) and asserted absent. Daily: research/history2y/data/daily.parquet (locked rows dropped; ATR
  and adv20 never bridge the locked gap).
- Earnings: research/bdi/earnings/data/earnings_yf.parquet (sha256 b80cdc46..., same file ULT-28 used). Reaction day
  by the ULT-28 module's reaction_days(): bmo -> report date, amc -> next session; dmh/unknown excluded; events whose
  reaction day is in the locked block dropped.
- Eligible reaction day (all known before 09:30): prior close >= $10; adv20 through RD-1 >= $30M; dATR = 14-day mean
  true range through RD-1 (>= 10 bars, no locked bars); gap = 09:30 bar open / prior close - 1, 3% <= |gap| < 25%.
  Shorts only in easy-to-borrow names (data/universe.csv today's flag; optimistic for 2024-25, caveat).
- OR = high / low of the 09:30..09:49 1-minute bars; ORmid = their midpoint. VWAP = session cumulative
  (H+L+C)/3 x volume from 09:30.

## Rules (3 rules x 2 sides = 6 counted configurations; nothing else is counted)
Trigger bars are 1-minute bars starting 09:50..11:30 (B: ..12:00); entry = OPEN of the next bar (so entries >= 09:51);
one trade per symbol-day per rule; exit = stop, else the CLOSE of the 15:54 bar (flat by 15:55). No target.
Risk sanity (all rules): skip if |entry - stop| < 0.15 dATR or > 1.5 dATR. R = |entry fill - stop|.
- **A EG-CONT (continuation ORB with the gap).** Long: gap >= +3%, bar close > OR high and > VWAP. Short: gap <= -3%,
  close < OR low and < VWAP (ETB). Stop = ORmid.
- **B EG-FAILFADE (failed fade, with the gap).** Long: gap >= +3%; armed when a bar >= 09:50 has low < OR low and
  close < VWAP (the fade broke the opening range); trigger = first LATER bar (<= 12:00) closing > VWAP. Stop = lowest
  low since 09:50 at the trigger bar. Short mirror on gap <= -3% (high > OR high and close > VWAP arms; close < VWAP
  triggers; stop = highest high since 09:50; ETB).
- **C EG-GAPFAIL (rejected reaction, against the gap).** Long: gap <= -3%, bar close > OR high and > VWAP.
  Short: gap >= +3%, close < OR low and < VWAP (ETB). Stop = ORmid.

## Fills and costs (ULT-28 round-4 chassis, LR8 basis; `cost_R` imported from ULT-28 bt.py unchanged)
- Entry cost (1c + 1 bp) x time-of-day multiplier x 1.5 before 10:30 (reaction-day surcharge); exit (1c + 1 bp) market,
  x1.5 before 10:30; stop fills at the worse of the bar open and the stop, +2c; borrow on shorts 5 bp of notional
  (8 bp under $20).
- **Rule-201 (SSR) aware short fills:** SSR is active for a short entry if the stock traded <= 90% of the prior close
  at any minute up to the trigger bar, or the prior session's low was <= 90% of its own prior close. An SSR-active
  short fills at the HIGH of the entry minute instead of its open (conservative uptick proxy). Reported both pooled
  and split SSR / non-SSR.

## Controls (not counted)
- RANDOM: each signal trade re-entered on the same symbol-day and side at a uniformly random minute 09:51..11:31
  (seed 20270102), stop at the same price distance, exit 15:54 close, same costs. Signal minus random reported.
- No-trigger population: every eligible reaction-day name, entered at 09:51 open on the gap side (A/B population) and
  against it (C population), stop at ORmid / same risk rule — shows what the trigger adds.

## Splits and statistics
FIT = 2024-09-16..2024-10-31 + 2025-03-01..2025-09-30; CHECK = 2025-10-01..2026-12-03 (walk-forward by date; both
scored in one run since nothing is selected). Per config and split: n, trades/session, win, avg R, avg R w/o best day,
best-day share, avg R w/o top 2 days, day-clustered t (mcf/analytics/robust.py), total R, worst day; by season; SSR split.

## Pass bars (binding)
- **EDGE (my bar):** pooled avg R > 0; FIT and CHECK avg R > 0; avg R w/o best day > 0 with best-day share < 50%;
  day t >= 1.5; signal minus random > 0 on both halves; n >= 60.
- **Testing admission (CLAUDE.md 2026-11-19):** the top-10 benchmark standard (research/ultimate_1119/top10/PLAN.md:
  T1 combined avg R >= -0.0383, check >= -0.0464, w/o best day >= -0.0674 / -0.0781, total R/session >= -0.4862 /
  -0.5218; FIT+CHECK stand in for T1 combined, CHECK for T1 check; T2 not scored -> "MET on T1 only"), or debatable
  + a promising parent — there is none (EARN-GO is a failed backtest, no live record), so only the standard route.
  Because the standard's medians are negative, a config that meets it but fails EDGE is reported as "meets the
  standard, no edge shown", never as profitable.
- Multiple testing: 6 configs here; earnings lineage (ULT-28 13 + RT-EARN 1 + earn-catalyst 44 + OD-D 24 + ER daily
  204) = 292 -> sqrt(2 ln 292) = 3.37 reported beside every t (informational; the admission rule does not use it).

## January 2027 note (not counted)
From the same calendar snapshot (fetched 2026-12-04; later dates may be estimates), count eligible reaction days per
week 2027-01-11..2027-02-26 (price/adv/ETB as of the last daily bar) and apply each rule's historical trigger rate
per eligible event (Jan-Feb 2026 season and pooled) to estimate signals per week.

## Guardrails
Live use would need an exception to the 4-day earnings blackout (owner 2026-10-07; C3-EARN exception withdrawn by
EARN-CLOSE 2026-11-19): any proposal is "owner must ask". No day caps, day-type switches or sizing tilts proposed.
