Educational only — not financial advice.

# GW5 / FWDSELECT — picking beforehand (pre-registration, written before any scoring)

Study of the BDI green-week push (research/bdi/greenweek_0102). Research only: no config, rank, seat or code change.

## Question
Since ARENA the Primary-candidates group made +51.4R forward vs +188.2R with hindsight membership
(research/week_review_1231/REVIEW.md). Which ranking rule, computed only on data before a cutoff, best predicts the
NEXT period's R of the setups it puts on top?

Prior results (cited, not repeated): DECAY-1222 (research/decay_1222/NOTES.md): over 15-session horizons no past measure
predicted the future (rank corr avg −0.05, C20 −0.02, day t +0.01, shrunk −0.09; 540 cases); after ARENA a first sign
(slope +0.28, k≈530, prior≈0, 2 cutoffs). Split-half (REVIEW.md E): odd vs even days rank corr −0.04 / +0.17.
RANK-BIAS (owner 12-22 = KEEP, it was about the short-heavy list) and TOP30 `arena_priority` (ARENA 12-02) use C20;
any change would need an owner card. This study differs from DECAY-1222 in horizon (next week / next day), in scoring
the PICKED BOOK (top-10 / top-20) and in using the post-11-01 window through 12-31.

## Data (Live only)
Closed live lots, journal run 1 (kind 'paper'), all accounts except the Graveyard (primary, testing, testing2, gen,
livelab, explore1, testingd, testinge, testingf), LR8 R after costs (mcf.costs.cost_r_lr8), identical signals
(setup|symbol|date|entry minute) once. Lots with entry date 2026-11-02 .. 2026-12-31. Journals fetched 01-02 ~01:22 UTC.
Rules in window: LR8 11-12 (one basis on every row), Epoch 1 11-19, ARENA-U2 12-02 (1R = 0.125% everywhere, −2R
per-setup stop everywhere), HALT-SCALE 12-03, FRIDAY-1218/ROT-B7/GEN-WEEKLY-1220/GEN-FILL-1221 (seat changes 12-21).

## Folds (walk-forward, expanding history from 11-02)
- WEEK: cutoffs at the close of the last session of weeks ending 11-13, 11-20, 11-25(Thanksgiving wk), 12-04, 12-11,
  12-18, 12-24; the test period is the next calendar week's sessions (7 folds, last = 12-28..12-31).
- DAY: cutoff = every session from 11-13 to 12-30; test = the next session (~33 folds).
- Eligible at a cutoff: ≥ 20 lots in history (as the C20 research rule) AND traded in the last 5 sessions before the
  cutoff (walk-forward proxy for "live now outside the Graveyard"; assignments history not used).

## Rules (7 pre-registered, plus C20 = current)
R0 C20 as today: R of the first 20 lots per setup-day / (those lots + 20) (mcf/report/c20.py board()).
R1 C3-BAR2 shrunk: n/(n+150)·avg + 150/(n+150)·(−0.10).
R2 avg R w/o top 2 days (mcf.analytics.robust.wo_top_days).
R3 day-clustered t (robust.day_t_daily).
R4 last-10-sessions: R in the last 10 market sessions / (lots there + 20) (C20 shrink on a recent window).
R5 post-ARENA shrink (DECAY-1222 post-ARENA fit): n/(n+530)·avg + 530/(n+530)·0.
R6 combo A: mean of the percentile ranks of R2 and R3.
R7 combo B: mean of the percentile ranks of R0 (C20) and R4 (recent).
Ties / missing values rank last. Configs: 8 rules × 2 folds types × 2 views = 32 scored cells; plus reference rows
(equal-weight all-eligible, random-pick expectation = same). No parameter is tuned.

## Views
V1 non-Graveyard, GEN included (main). V2 non-Graveyard, GEN-* setups removed from the universe (eligibility and picks).

## Scores (per rule, per view)
- Top-10 and top-20 picked book: next-period total R, R per lot, and per-day R of the book (sum over picked setups).
- Spearman rank correlation of score vs next-period avg R per lot (setups with ≥ 5 next-period lots; DAY folds: ≥ 3).
- Green-day rate of the top-10 book's daily R (REPORTED ONLY, never an objective — C3-BAR2 guardrail).
- Reference: all-eligible book R per lot.
- Robust columns for the winning book: avg R, w/o best day, best-day share, day t, w/o top 2 days.

## Pass bar ("clearly beats C20 out of sample") — all must hold, in V1 AND V2
1. Top-10 next-week R per lot − C20's top-10 R per lot > 0 in ≥ 5 of 7 WEEK folds, and the pooled DAY-fold paired
   difference of top-10 book R per day has mean > 0 with t ≥ 2.0.
2. Mean WEEK Spearman of the rule > C20's mean Spearman, and > 0.
3. Its top-10 book beats the all-eligible reference R per lot (pooled over WEEK folds).
With 7 challengers, a lone pass at t≈2 is read as PROMISING, not PASS, unless it also wins on top-20.
If no rule passes: report which (if any) beats the all-eligible reference at all, i.e. whether ANY ranking picks
beforehand.
