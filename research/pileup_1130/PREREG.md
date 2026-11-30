# PILEUP-1130 pre-registration: how to weight pile-up days in setup records (written 2026-11-30 ~14:50 ET, before any scoring)

*Educational only — not financial advice.* Research only: no config, setup, account, assignment or ledger change, no
orders, no Alpaca calls (all data is already in the journals / caches), no secrets.

## Question (owner, 2026-11-30)
"I don't know if it's fair to weight those pile-up days or not ... if all those setups were operating independently,
then it just means there's a big flaw in some of those setups for those pile-up days ... it leans into more of it being
a bad setup." Goal: each setup on the leaderboard with its own true metrics, to find well-tested, fruitful setups.

**Fair test:** the fairest weighting is the one whose ranking best PREDICTS a setup's future results.

## Pile-up day rule (fixed here)
A setup-day is a **pile-up day** when that setup's lots that day > max(20, 3 x the setup's median lots per traded day).
The median is taken on the training window only (no look-ahead).

## Scoring methods (each gives one score per setup at each origin; higher = better)
Leaderboard house basis: `mcf.report.footrace.live_trades` (run 1, LR8 R after costs, identical signals once),
shrink n / (n + 20) (`scorecard.SHRINK_N`).
- **A** per-lot R, as today: avg R x n / (n + 20).
- **B1** per-setup-day: mean over traded days of (that day's avg R per lot), shrunk d / (d + 5).
- **B2** per-setup-day capped: mean over traded days of (that day's total R clipped to [-2R, +2R]), shrunk d / (d + 5).
- **C5 / C10** per-lot R with lots beyond K per setup-day dropped (first K by entry time; K = 5, 10), shrunk n / (n + 20).
- **D** per-lot R excluding pile-up days, shrunk n / (n + 20) on the remaining lots.
- **E** flaw-penalised: (R on non-pile-up days + min(0, R on pile-up days)) / (non-pile-up lots + 20) — pile-up losses
  count against the setup, pile-up wins do not help.

## Walk-forward (live)
- Data: non-Graveyard accounts, closed trades 2026-10-23..2026-11-27 (ST-A date; 11-30 is in session and excluded).
- Origins: end of each week; rank on all data from 10-23 up to the origin (expanding), score the next 1 week (H1) and
  next 2 weeks (H2). Origins 10-30, 11-06, 11-13, 11-20 (H1: 4 origins; H2: 3 origins).
- Eligible at an origin: >= 20 lots in training and >= 5 lots in the scored period.
- **Targets** (future results): **T-ALL** next-period avg R per lot as traded (all lots); **T-CAP** next-period avg R
  per lot using only the first 10 lots per setup-day (a uniform governing cap).
- **Measures:** Spearman rank correlation (score vs target), top-20 hit rate (share of a method's top 20 whose
  next-period total R > 0), and next-period total R of the method's top 10 (T-ALL lots and T-CAP lots).
- **Primary criterion:** mean Spearman across origins, H1 and H2 pooled, on T-ALL and T-CAP. A method "beats" A only
  if it is ahead on both targets by >= 0.05 mean rho AND its top-10 next-period R is not worse. Otherwise: "no clear
  winner" and the default is the simplest method that is not worse.

## Walk-forward (2-year bench)
- Existing engine only: SOLO-1130 lots (research/solo_1130/engine.py, bench10 signals + 1-minute exits, the 29 frozen
  candidates), RAW signals (no slot / per-setup cap: each setup operating independently), LIVE-L-style costs (bench10
  add_r, as in SOLO-1130). Split used: **T2 2023-01-03..2024-09-13** (the one block out of sample for every candidate).
  The locked block 2024-11-01..2025-02-28 is never read (bench10 guards). If the engine cannot be rebuilt in time this
  part is reported as not run.
- Origins every 4 weeks (expanding window, first origin after 8 weeks), horizons next 4 and 8 weeks, same methods,
  targets and measures (eligibility >= 20 lots training, >= 5 lots scored).

## Stability of pile-up (the owner's "flaw" idea)
- Per setup, half A vs half B of its data (live: 10-23..11-11 vs 11-12..11-27; bench T2: 2023 vs 2024): Spearman of
  (i) pile-up rate (pile-up days / traded days), (ii) R per lot on pile-up days, (iii) pile-up R share.
- Walk-forward: P(pile-up day next period | pile-up day before) vs P(... | none before); and among setups that piled up
  AND lost before, the share that lose on their next pile-up days, vs setups that did not lose.
- Market share: how much of all pile-up R falls on the top 3 dates (market-wide days).
- Reading: if (i)/(ii) are stable (rho >= 0.3 and the conditional rates differ), pile-up is a setup trait and should
  count AGAINST the setup; if not, it is mostly market noise.

## Configurations
7 methods x 2 targets x 2 horizons x 2 datasets = 56, plus 2 stability tests = **58**. Cumulative about 9,985 -> ~10,043.

## Rule-change context in the live window (from research/ledger.jsonl)
ST-A 10-23 (no per-setup daily stop in Testing / Gen), CF 10-30 (Testing cost filter), GX2 10-26 (Gen per-setup cap 16->48),
LR8 cost model 11-12, generic per-setup cap 10->30 (Testing B-F) 11-12, Gen per-setup cap 48->150 11-12, TSZ1 11-17
(Testing A-F half-size lots, 2x slots, per-setup cap 100). Per-setup lot caps rose during the window, so pile-up days
became possible / larger after 11-12 and 11-17.
