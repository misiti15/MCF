Educational only — not financial advice.

# GW5 / FWDSELECT — can any ranking pick next week's winners beforehand?

BDI green-week push, study GW5. Research only: no config, rank, seat, TOP30 or code change.
Pre-registration: `PREREG.md` (commit 651601465f, pushed before scoring). Scripts: `load.py`, `score.py`,
`summarize.py` (pre-registered), `extra.py` (**added after scoring**: post-ARENA subset + robust columns).
Results: `out/summary.md`, `out/extra_post_arena.txt`, `out/folds.csv` (picks per fold), `out/book_daily.csv`.

**Source: Live** only — closed lots, journal run 1, every account except the Graveyard (9 journals fetched 01-02),
LR8 R after costs, identical signals once: 24,016 lots, 281 setups, sessions 11-02..12-31. Walk-forward, expanding
history from 11-02; eligible = ≥ 20 lots and traded in the last 5 sessions (69-105 setups per weekly cutoff in V1,
32-56 in V2). 8 rules × 2 fold types (7 weekly, 32 daily) × 2 views × top-10/top-20 = 64 scored cells, no tuning.
Rules in window: LR8 11-12 (one basis on all rows), Epoch 1 11-19, **ARENA-U2 12-02** (1R = 0.125%, −2R per-setup
stop everywhere), HALT-SCALE 12-03, FRIDAY-1218 / ROT-B7 / GEN-WEEKLY-1220 / GEN-FILL-1221 (seat changes from 12-21).

## Verdict: FAIL — no rule clearly beats C20 out of sample; no rule reliably picks beforehand

Pass bar (PREREG): beat C20 top-10 R per lot in ≥ 5 of 7 weeks AND day-fold paired t ≥ 2 AND higher mean rho, in
both views. **No rule meets it.** Best challenger = day-clustered t (R3): highest mean rank correlation in both views
but only 3/7 (V1) and 4/7 (V2) weeks ahead of C20, day-fold paired t +1.02 / +0.92.

### Whole window (7 weekly folds, test weeks 11-16..12-31), top-10 book, next-week R after costs

| Rule | V1 (GEN in) R / lots / per lot | V1 rho | V2 (GEN out) per lot | V2 rho |
|---|---|---:|---:|---:|
| all eligible (reference) | −1,197R / 10,692 / **−0.112** | — | **−0.173** | — |
| R0 C20 (today) | −293R / 1,426 / −0.206 | +0.07 | −0.165 | +0.13 |
| R1 shrunk 150 / −0.10 | −461R / 2,205 / −0.209 | +0.03 | −0.182 | +0.07 |
| R2 w/o top 2 days | −459R / 2,207 / −0.208 | −0.01 | −0.201 | +0.13 |
| R3 day t | −226R / 1,179 / −0.192 | +0.09 | −0.143 | +0.17 |
| R4 last 10 sessions | −430R / 1,541 / −0.279 | −0.12 | −0.353 | −0.12 |
| R5 shrunk 530 / 0 | −421R / 2,124 / −0.198 | +0.04 | −0.274 | +0.04 |
| R6 rank(w/o top2)+rank(day t) | −226R / 1,968 / −0.115 | +0.03 | −0.129 | +0.16 |
| R7 rank(C20)+rank(last 10) | −365R / 1,464 / −0.249 | −0.03 | −0.190 | −0.00 |

- In V1 every top-10 book was **worse per lot than simply taking every eligible setup** (−0.19 to −0.28 vs −0.112):
  the top of any list is mostly last week's luck. Weekly rho ranges −0.57..+0.49 and flips sign week to week.
- "Recent form" (R4 last 10 sessions) is the worst rule everywhere (rho −0.12, −0.28/lot V1): hot streaks revert.
- Daily folds say the same: mean next-day rho −0.04..+0.08 (V1), −0.06..+0.14 (V2).
- Top-20 books: no rule ahead of C20 with t ≥ 2 either (R3 +7.4R/day vs C20, t +1.40 V1; +1.08 V2).
- Matches DECAY-1222 (15-session horizon, rank corr C20 −0.02, day t +0.01; research/decay_1222/NOTES.md) and the
  split-half rank corr −0.04/+0.17 (research/week_review_1231/REVIEW.md E). Now shown for the 1-day and 1-week
  horizons and for the picked book itself.

### Post-ARENA only (added after scoring; 4 weekly folds, test weeks 12-07..12-31)
- V1 C20 top-10: **+65.0R / 503 lots = +0.129/lot** vs all eligible −170.6R / 4,596 = −0.037/lot (rho +0.10). That is
  the one place C20 picks look useful — but robust columns say it is one day: w/o best day +0.032, **best-day share 82%
  (12-15, +53.1R) `1 day`**, day t +0.83, w/o top 2 days −0.031. Day-fold version: +68.2R / 452, share 61%, day t +0.37.
- V2 (GEN-excluded) C20 top-10: **−56.9R / 396 = −0.144/lot**, worse than all eligible (−0.073). So C20's post-ARENA
  forward edge is all GEN setups (GEN-261020-10, -261023-06, -261026-03 ...) and one session.
- Day t (R3) post-ARENA: V1 +0.4R / 377 (≈ 0); V2 +3.5R / 269 = +0.013 (the only positive GEN-out book), too small.
- Green days of the top-10 next-day book post-ARENA (**reported only, never an objective — C3-BAR2**): C20 9/18 (V1),
  8/18 (V2); day t 5/18 (V1), 10/18 (V2).

## Proposal
**None.** No ranking change is proposed: nothing beats C20 out of sample, so RANK-BIAS (owner 12-22 = KEEP) and TOP30
`arena_priority` stay as they are and no owner card is needed. Two honest notes for readers of the top-10 card /
TOP30: (1) the card's forward record is expected to sit near the pool average, not near its hindsight record
(+51R forward vs +188R hindsight is what this predicts); (2) day t is the least-bad single ranker here (best mean rho in
both views); if DECAY-SHRINK's re-run on 01-06 (KEEP-RERUN) revisits the rank, it could carry day t as a comparison
column — not a switch, and it would need its own pre-registered forward test.

## Green-day impact
None shown. Re-ranking does not move next-week R: the forward value of any top-10 list is about the pool average, and
the pool (all eligible, Live) was −0.037R/lot post-ARENA. Green days have to come from what gets seated / traded, not
from how the board is ordered.

## Limits
7 weekly folds (only 4 post-ARENA); eligibility uses "traded in last 5 sessions" as a walk-forward proxy for live-now
(assignment history not replayed); Graveyard journal not included (task scope), so setups moved to the Graveyard drop
out of later folds (their next-week R there is missing, which flatters no rule in particular); pre-ARENA weeks
(11-16..11-27, −1,027R in the pool) dominate the whole-window totals — hence the separate post-ARENA section.
