Educational only — not financial advice

# KH-06 Big DOWN moves on SPY-up days — SKEPTIC (statistics)

Run 2026-12-31-02 KH, lane H, area KH-06. Written after the single holdout pass. **Everything below is post-hoc**
(both splits were open): counted, never a finalist, no verdict changes upward. Code: `code/skeptic_stats_01.py`
(re-fits on the builder's scratch files, 67 post-hoc configurations) and `code/skeptic_stats_02.py` (arithmetic on
the analysts' per-session files, 0 new configurations). Outputs: `skeptic_stats/`. Alpaca 0, MarcoFlow 0, locked
block 2024-11-01..2025-02-28 not read (asserted). Nothing committed.

Sources: bar study. DEV-score = 2-year history bars (175 sessions); HOLDOUT = 141 sessions (88 on 2-year history
bars + 53 on Live session bars). R numbers: engine "KH-04 bar-return event study with costs", LR8-strict, per-session
mean. Not Live trades, not a 2-year backtest. t = day-clustered t / carry t (Newey-West, 5 lags). No rule change
applies to a bar study; the only seam is the bar tier at 2026-10-06.

**In plain words.** The three FAIL verdicts stand; I could not break any of them. Three of the "what did hold"
side notes do not survive as written:
1. The % label lift (A6) is not side information. The same two rankers lift the UP list by the same amount.
2. The up-day timing finding is selection on the day's outcome. Split by what is known at 09:50, it is gone.
3. "Own earnings" marks movers, but adds 0.0 points to a list that already has the standing 09:50 facts.
Also: the 09:50 up-state used by A3 / C1 has no relation to the day ending up (23.4% against a base of 22.7%), so
this run has no decision-time handle on "SPY-up day" at all.

Configurations: 184 before this file + 67 here = **251 distinct** (other skeptics add their own).

## 1. Attacks and verdicts (failures of the report first)

| # | claim in HOLDOUT.md | attack | verdict |
|---|---|---|---|
| 1 | A6: side facts add +2.87 points on the % label ("holds overall", a lead at most) | mirror on the UP % list, common stocks, feature knock-out, tier and month path | **refuted as side information**; stands only as a "who" effect on funds and restricted names, 2-year history bars |
| 2 | BT: "the one robust up-day finding" (less fall left at 09:51 on up days) | same statistic split by the 09:50 state; size of the 25th move by day type | **refuted as a decision-time fact**; true only as an ex-post description, and mechanical |
| 3 | Own earnings: "strongest single who mark", precision 22.8% | shifted-calendar placebo, UP-list mirror, added to the fitted side-free ranker | **weakened**: real event mark, but redundant at 50 names and side-blind |
| 4 | B1: "the lean is toward a bounce" | pooled over all marks, other minimum counts, sign test, feed split | **weakened**: no lean. FAIL stands |
| 5 | A1: side facts "make the down list slightly worse" | pooled blocks, block bootstrap, 12 noise features, folded (both-ends) form | FAIL **stands**; "worse" is **weakened** to "no lift" |
| 6 | C1: −0.109R, 0.032R worse than a random short | pooled blocks, bootstrap, regression on the SPY outcome, state split | **stands** |
| 7 | Level: 6.3 of 25 in 50 names, 5.9x random | fitted prior-close baseline, next-session placebo | **stands**, with a better base rate beside it |
| 8 | A3 / C1 on up-state mornings answer the up-day question | cross-table of the 09:50 state against the ex-post day type | **refuted**: the state is not an up-day proxy |
| 9 | BB / BC / BD: nothing marked | expected false positives | **stands** |
| 10 | BA gap down "marked" (+2.98) | the matcher's own placebo | **weakened**: +1.6 net, under the 2-point rule |

## 2. Detail

### 2.1 A6 is "who", not "which side" (attack 1)

HOLDOUT unless stated; value = points of recall@50 on the % label, RDN950 minus RSF950.

| row | n sessions | avg | w/o best | w/o top 2 | best-day share | t day / carry | DEV-score avg (t) |
|---|---|---|---|---|---|---|---|
| A6 as scored (reproduced exactly) | 141 | +2.87 | +2.71 | +2.59 | 6% | 5.08 / 4.37 | +1.76 (3.25) |
| **mirror: same down-fitted rankers on the UP % list** | 141 | **+1.82** | +1.69 | +1.55 | 8% | 2.99 / 2.60 | **+2.10 (3.84)** |
| counted over common stocks only (10.6 movers a session) | 141 | +0.86 | +0.51 | +0.22 | 41% | 0.89 / 0.83 | +0.07 (0.10) |
| restricted flag removed | 141 | +0.94 | +0.86 | +0.78 | 9% | 2.08 / 2.20 | +0.59 (1.46) |
| restricted flag alone added to the side-free nine | 141 | +1.90 | +1.74 | +1.58 | 9% | 3.83 / 3.04 | +0.50 (1.10) |
| relative-strength facts removed (rs_spy, rs_sec, sec_mv) | 141 | +2.81 | +2.66 | +2.53 | 6% | 4.96 / 4.32 | +2.08 (3.78) |
| intraday side facts removed (gap, move, VWAP, low) | 141 | +2.92 | +2.77 | +2.65 | 6% | 4.95 / 4.20 | +1.85 (3.46) |
| tide alone added | 141 | −0.06 | −0.11 | −0.17 | n/a | −0.24 / −0.25 | −0.18 (−0.96) |
| Live tier, rankers refitted on DEV + the 88 earlier holdout sessions | 53 | +0.60 | +0.31 | +0.08 | 50% | 0.65 / 0.99 | — |

- The lift on the up list (+1.82 / DEV +2.10) is as large as on the down list (+2.87 / DEV +1.76). By the run's
  own W7 logic that is "who, not which side".
- Removing every relative-strength and every intraday side fact changes nothing. The lift comes from the
  restricted flag and the prior-day facts: markers of a name that is already moving a lot, in either direction.
- On common stocks it is +0.86 (t 0.89), DEV +0.07. The % list is 35% leveraged / inverse funds on the 2-year
  tier and 28% on the Live tier.
- Tier gap +4.41 against +0.30 = 4.11 points, Welch t 3.61. By month the lift is +6.1, +5.8, +5.0 (June-August
  2026), +1.9 (September, still 2-year history bars), −0.9, +1.3, 0.0 (October-December). DEV months range from
  −0.6 to +4.9. The fall starts before the tier seam, so it reads as time variation, not only a tier artefact;
  the two cannot be separated with this data (`skeptic_stats/A6_by_month.csv`).
- DEV: the lift is +4.75 on names absent from the last 20 packs (3.7 movers a session, t 2.82 / 2.71) and +1.06
  on survivors (t 1.87 / 1.95).

Verdict: A6 is not a lead for a down-side signal. HOLDOUT.md section 8's question ("tier artefact, unit effect or
decay?") has the answer "unit effect on funds and restricted names, side-blind, absent since September".

### 2.2 The up-day timing finding is selection on the outcome (attack 2)

Share of D25_950 names with at least 1 ATR of fall left after the 09:51 open:

| split | block | up | down | up − down | t day / carry | sessions |
|---|---|---|---|---|---|---|
| ex-post day type (known at 16:00) | HOLDOUT | 37.8% | 58.4% | −20.6 | −3.30 / −4.12 | 32 / 39 |
| ex-post day type | DEV-score | 49.1% | 72.8% | −23.7 | −4.38 / −3.80 | 54 / 35 |
| **09:50 state S950 (known at the decision)** | HOLDOUT | 48.9% | 44.7% | **+4.1** | 0.71 / 0.79 | 47 / 44 |
| **09:50 state S950** | DEV-score | 52.7% | 59.7% | −7.0 | −1.36 / −1.26 | 52 / 54 |

- Why it must be so: an ex-post up day is defined by SPY rising from 09:50 to the close, the same window the down
  moves are measured in. The 25th-biggest down move is 0.87 ATR on up days against 1.07 on down days (DEV 0.98
  against 1.24), so fewer names can have 1 ATR left. The up list's cut-off moves the other way (0.97 / 0.92).
- Split by the 09:50 state the cut-off is flat (0.95 / 0.94 / 0.94) and the difference changes sign between blocks.
- Same reading for "share of the fall already made by 09:49" (37.2% against 24.0%): a day that rises after
  09:50 puts lows early by construction.

Verdict: a true description of days already known to be up; zero content at the decision time. It should not be
called robust, and it is not an input for any timing idea.

### 2.3 The 09:50 state is not an up-day proxy (attack 8)

| block | sessions | S950 up-state | of those, ex-post up | ex-post up, all sessions |
|---|---|---|---|---|
| DEV-score | 175 | 52 | 19 (36.5%) | 30.9% |
| HOLDOUT | 141 | 47 | 11 (23.4%) | 22.7% |

Counts only (whether a state forecasts the close is KQ-14's question and is not answered here). Consequence for
this run: A3, BC and the up-state C1 row measure "SPY was up in the first 20 minutes", which on the holdout
shares 11 sessions with "SPY-up day". The owner's question about up days is answered only by the ex-post rows:
32 holdout sessions, 15 on Live session bars. Those are description without inference, as PREREG said.

Ex-post rows also mislead on levels: recall@50 is 29.4% on up days against 17.7% on down days (DEV 27.6 / 19.8),
but by the 09:50 state it is 26.7 / 22.5 / 26.8. The "easier on up days" look is the same selection.

### 2.4 Own earnings (attack 3)

| row (HOLDOUT, 09:50) | sessions | avg | w/o best | w/o top 2 | best-day share | t day / carry |
|---|---|---|---|---|---|---|
| D25 share minus matched controls (reproduced: 11.09% vs 3.29%) | 141 | +7.80 | +7.47 | +7.19 | 5% | 8.71 / 5.14 |
| placebo: calendar shifted 5 sessions (0.68% vs 0.92%) | 141 | −0.24 | −0.30 | −0.35 | n/a | −1.42 / −1.36 |
| mirror: U25 share minus its matched controls (11.06% vs 3.58%) | 141 | +7.48 | +7.11 | +6.88 | 6% | 8.25 / 5.15 |
| **F1 added to the fitted side-free ranker, recall@50 of D25** (fit 70 holdout sessions, purge 5, score 66) | 66 | **0.00** | −0.25 | −0.50 | n/a | 0.00 / 0.00 |
| the same on U25 | 66 | +0.67 | +0.49 | +0.31 | 27% | 1.09 / 1.38 |
| the same on the two-sided 50 | 66 | +0.35 | +0.17 | +0.04 | 53% | 0.81 / 0.86 |

- The shifted placebo is clean, so the mark is the event, not the kind of name. That part is stronger than the
  report's own placebo (P2 +2.48) suggested.
- It is equally strong on the up list, and 63.4% of the 1,714 earnings name-sessions are already in the
  side-free top 50. Added to the fitted baseline it moves recall@50 by 0.00 points (block-bootstrap 95% −1.4 to
  +1.4). Inside the top 50 an earnings name lands in D25 30.3% of the time against 9.9% without (U25 29.5% / 9.8%):
  it would sharpen a shorter list, on both sides equally (`skeptic_stats/F1_precision_by_sidefree_top50.csv`).
- Headlines (F3): the same fitted-baseline test is KH-10's question and was not run.

### 2.5 B1, the bad-earnings mark (attack 4)

| row (HOLDOUT) | sessions | avg points | t day / carry |
|---|---|---|---|
| B1 as scored (at least 3 marks) | 66 | −4.67 | −1.80 / −2.19 |
| every session with a mark, equal weight | 105 | +1.83 (w/o best +0.88, w/o top 2 −0.08, best-day share 52%) | 0.62 / 0.55 |
| at least 5 marks | 41 | −4.06 | −1.45 / −1.54 |
| pooled over all 836 marks (session-clustered ratio) | 105 | −1.67 (down 18.3%, up 20.0%) | −1.17 |
| back-filled calendar sessions | 40 | −6.00 | −1.77 / −2.22 |
| live-ingested sessions | 26 | −2.62 | −0.64 / −0.75 |
| common stocks only | 66 | −5.20 | −1.97 / −2.50 |

Sign test on the 66 sessions: 25 negative, 16 positive, 25 zero. Block-bootstrap 95% −9.2 to −0.4. What the
side-free rankers expect for the marked names: 10.7% down, 10.8% up; observed 18.3% / 20.0%. The mark roughly
doubles the chance of a big move and says nothing about its side. The "bounce" reading depends on the 3-mark
filter and equal session weights; pooled it is −1.7 points (t −1.17). FAIL stands; drop the word "lean".

### 2.6 A1 (attack 5)

- Reproduced exactly: DEV −1.37, HOLDOUT −0.79. Pooled 316 sessions: **−1.11**, w/o best −1.19, w/o top 2 −1.26,
  t −3.08 / −2.76, block-bootstrap 95% −1.90 to −0.35. The +2.0 floor is excluded at t −5.3 on the holdout alone.
- Up-state mornings pooled (99 sessions): −1.70, t −2.52 / −2.85, 95% −2.95 to −0.53; +2.0 excluded at t −4.0 on
  the 47 holdout sessions. The low power PREREG worried about did not matter: the sign is wrong.
- Not the cost of 12 extra weights: 12 pure-noise features move recall by −0.21 to +0.20 (5 seeds, both blocks).
- Both-ends form (signed facts plus distance from the middle): DEV +0.98 (t 1.70 / 1.64), HOLDOUT −0.74 (t −1.31
  / −1.39), and −0.65 on the up list. Distance only: +0.39 / −0.11. The fixed tree setting was +0.91 / +0.57.
- Reading: no specification adds a mover. The pooled −1.1 for the linear form does not clear the DEV bar of 3.14
  on both t and flips sign under other forms, so "side facts hurt" is too strong; "no lift, at most 1 point
  either way" is what the data supports. Side purity of the list: 6.31 down-movers and 6.05 up-movers in the 50
  (+0.26, t 0.89; DEV 7.02 / 7.53, −0.51, t −1.90).

### 2.7 Level and base rate (attack 7)

| list of 50 (recall of D25_950) | DEV-score | HOLDOUT |
|---|---|---|
| random (50 / eligible) | 4.5% | 4.3% |
| today's RDN950 list scored on the NEXT session's down list (stale placebo) | 9.6% | 9.1% |
| fitted on facts known at the prior close only (5 of the nine) | 13.7% | 11.4% |
| side-free nine at 09:50 (RSF950) | 29.4% | 26.0% |
| RDN950 | 28.1% | 25.2% |

"5.9x random" is correct but flatters the 09:50 work: a list that knows nothing of today already finds 2.1x to
2.7x random. The first 20 minutes add about 15 points (RSF950 minus the prior-close fit: +14.7, w/o best +14.4,
w/o top 2 +14.1, best-day share 3%, t 14.0 / 9.3; DEV +15.7, t 11.5 / 7.5). That is KH-04's result and it stands.

### 2.8 C1 (attack 6)

| row (LR8-strict) | sessions | avg R | w/o best | w/o top 2 | t day / carry | bootstrap 95% |
|---|---|---|---|---|---|---|
| C1, pooled DEV-score + HOLDOUT | 316 | −0.150 | −0.156 | −0.161 | −5.57 / −5.64 | −0.200 to −0.098 |
| C1 at the quote, pooled | 316 | −0.277 | −0.282 | −0.287 | −10.34 / −10.35 | −0.327 to −0.225 |
| excess over the matched random short, pooled | 316 | −0.045 | −0.050 | −0.054 | −2.19 / −2.19 | −0.084 to −0.005 |
| excess, HOLDOUT | 141 | −0.032 | −0.038 | −0.045 | −1.14 / −1.09 | −0.085 to +0.025 |
| C2 (10:31) excess, pooled | 316 | −0.034 | −0.037 | −0.040 | −2.13 / −1.93 | −0.068 to −0.001 |

- A required +0.05R excess lies outside every interval. The list is, if anything, slightly worse than a random
  short; that does not clear a multiple-testing bar and should stay worded "no better".
- C2's excess is −0.071 on DEV (t −3.4) and +0.012 on the holdout: a sign flip, no result.
- Up days: per +1% of SPY from 09:50 to the close the C1 short loses 0.235R and the random short 0.297R (316
  sessions, correlations −0.35 and −0.48). The excess has no relation to the day's outcome (+0.06R per 1%,
  correlation 0.12). So "−0.389R on up days" is the tide on any short, exactly as HOLDOUT.md says.
- By the 09:50 state the C1 R is −0.072 / −0.169 / −0.082 (up / flat / down, HOLDOUT) and −0.203 / −0.196 /
  −0.144 (DEV): no up-morning effect, in either direction. Tier gap of the excess −0.082, Welch t −1.46: noise.
- The largest single cell is post-hoc: on ex-post down days the list is 0.195R worse than a random short on DEV
  (35 sessions, t −2.87) and 0.049R worse on the holdout (39 sessions, t −0.80). Not repeated.

### 2.9 Multiple testing (attacks 9, 10)

- BB, BC, BD: 126 holdout rows, 1 with both t at or above 2.54 (BD gap up, 2.60 / 2.78; about 1.4 expected by chance) and 0 at the 3.03 row bar. "No fact
  separates the down list from the up list" stands without any correction.
- BA marked rows F1, F3 (live-ingested), F5 gap up have both t above 4.9 and clear a two-sided Bonferroni bar
  over all 306 scorings (3.76). F4 gap down is +2.98 with a matcher placebo of +1.39: +1.6 net, under the run's
  own 2-point rule, so it should not carry "marked".
- A6 clears any bar on the holdout (5.08 / 4.37) and still means nothing for the question (2.1): significance
  was never the issue there, the mirror was.
- A3's gate "sign and robustness, not t" never came into play.

## 3. Corrected headline numbers

| item | HOLDOUT.md | corrected |
|---|---|---|
| WHO (A1) | FAIL, −0.79 points | FAIL. Pooled −1.11 (316 sessions, t −3.08 / −2.76, 95% −1.90 to −0.35); worded "no lift in any form", not "worse" |
| A6, % label | +2.87, "holds overall", a lead at most | not a side signal: +1.82 on the UP list with the same rankers; +0.86 (t 0.89) on common stocks; 0 since October |
| WHICH WAY (B1) | FAIL, −4.67, "lean toward a bounce" | FAIL. Pooled over all marks −1.67 (t −1.17); no lean |
| Own earnings | 22.8% precision, strongest who mark | event mark confirmed (placebo −0.24), but +0.00 points of recall@50 over the fitted side-free list, and equal on the up list |
| Up-day timing | −20.6 points, "robust" | ex-post only; by the 09:50 state +4.1 (t 0.71), DEV −7.0 (t −1.36) |
| "Up day" at the decision | S950 up-state, 47 sessions | not an up-day proxy: 23.4% end up against a base of 22.7%; only 32 ex-post up sessions (15 Live tier) describe the owner's case |
| CAPTURE (C1) | FAIL, −0.109R, excess −0.032R | FAIL. Pooled −0.150R (95% −0.200 to −0.098), excess −0.045R (95% −0.084 to −0.005) |
| Level | 5.9x random | stands; beside it: 2.1x from yesterday's list, 2.7x from prior-close facts, 6.1x with the first 20 minutes |

Run verdict unchanged: **WHO FAIL / WHICH WAY FAIL / CAPTURE FAIL.** Nothing for the backlog. Rule 26: nothing here
is proposed as a day-type switch, a gate on proven setups, a hedge or a sizing tilt.

## 4. Limits of this review

- Every row here is post-hoc on an already-read holdout; the within-holdout fit for the earnings test uses 70
  sessions and is underpowered for effects under about 1.4 points.
- The Live tier is 53 sessions (15 ex-post up); tier and calendar time are confounded.
- I did not re-derive the builder's features, costs or the matched random short; those belong to the other
  skeptic lenses.
- Fences kept: KH-10 (headline lift), KH-16, KH-08, KQ-14 not answered.

## 5. Files

- `code/skeptic_stats_01.py`, `code/skeptic_stats_02.py`
- `skeptic_stats/stats_01.json`, `run_01.log`, `stats_02.json`, `A6_by_month.csv`, `A1_by_month.csv`,
  `A6_tier_composition.csv`, `F1_precision_by_sidefree_top50.csv`, `C1_by_daytype_expost_vs_state.csv`,
  `multiplicity_tally.csv`
