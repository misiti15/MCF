# VPRIMARY-1130 pre-registration (written 2026-11-30 ~12:00 ET, before any book was scored)

*Educational only — not financial advice.* Research/design only: no config, setup, account, assignment or ledger
change, no orders. Alpaca market data GET only.

## Data
- Live journals of every non-Graveyard account (Primary, On Deck, Testing A = testing2, Explore 1, Live Lab, Testing D/E/F,
  Gen), run 1, closed lots, 2026-10-23..2026-11-27, LR8 R after costs (`cost_r_lr8`). Identical signals across accounts
  kept once (footrace key). `extract.py`.
- Only the lot counts per account were looked at before this file (18,007 lots, 217 setups, 152 with >= 20 trades).
- Open marks for the halt / LATCH-OPEN: Alpaca SIP 1-minute closes for the lots' symbol-days (GET only), lot mark =
  side x (close - entry) / risk-per-share, after the lot's own average cost (r - gross r), clipped to [-1.5, +3]R.

## Weeks and lookahead
- Selection is frozen each **Friday after the close**, using only lots dated up to and including that Friday.
- Scored weeks: W2 11-02..11-06, W3 11-09..11-13, W4 11-16..11-20, W5 11-23..11-27 (19 sessions; 11-26 holiday).
  W1 (10-26..10-30) is not scored: its selection window would be a single session (10-23).
- Eligible: a setup with >= 20 closed live trades in the selection window. A setup with no lot in the scored week simply
  contributes 0 (it may have been switched off or benched; this is a lot replay, not a signal re-generation).

## Scores
- `SHRUNK_WOBD` = n/(n+150) x (avg R without its best day) + 150/(n+150) x (-0.10)   (C3-BAR2 shrink, on the w/o-best-day mean)
- `TOTAL_WOBD` = total R minus its best day (rule 33: rank by total R, not avg R)
- `G3` = share of green rolling 3-traded-session windows (guardrail flag: rule 23/26 say never choose a Primary book by
  green-day % or smoothness - prior result fit 92% -> check 31% green, -75.6R in P1, research/consultant_p3. Scored here
  only because the owner asked for "most consistent" on 2026-11-30; it is one config and is reported whatever it shows.)

## Book rules (Primary's, one Alpaca account each)
<= 77 open lots (slots; buying power at Primary size: lot notional <= $4,156 = $100k x 3.2 / 77, so 77 lots <= $320k and
buying power binds exactly when slots do); <= 30 open lots per setup; burst brake 30 entries / 10 min per setup;
<= 3 open lots per symbol, same side only (stacking); **netting**: a signal on a symbol held on the opposite side by any
lot is skipped; per-setup -2R latch on closed R after costs; -20R account halt on closed + open marks; entries in
entry-minute order, ties by the frozen rank. Lot R as journaled (LR8). Account R also shown: lot R x (Primary-size $ risk / $250),
Primary size = min($250 / risk per share, $4,156 / price) shares.

## Configurations (counted)
| # | Code | Book |
|---|---|---|
| 1 | T5-SH | top 5 by SHRUNK_WOBD, one account |
| 2 | T10-SH | top 10 by SHRUNK_WOBD, one account (headline) |
| 3 | T5-TOT | top 5 by TOTAL_WOBD, one account |
| 4 | T10-TOT | top 10 by TOTAL_WOBD, one account |
| 5-8 | *-LO | 1-4 with LATCH-OPEN (latch on closed + open R <= -2) instead of the closed-R latch |
| 9 | T10-SH-2B-MIN | T10-SH split into two 5-setup accounts minimising (pre-week) same-symbol-day overlap + 2 x opposite-side overlap + positive daily-R correlation (exhaustive over the 126 splits) |
| 10 | T10-SH-2B-SIDE | T10-SH split into a long account and a short account |
| 11 | SB1 | top 1 by SHRUNK_WOBD alone (owner 11-30 addendum) |
| 12 | SB2-SEP | top 2, one setup per account (2 accounts) |
| 13 | SB3-SEP | top 3, one setup per account (3 accounts) |
| 14 | SB2-ONE | top 2 in one account |
| 15 | SB3-ONE | top 3 in one account |
| 16 | SB3-G3-SEP | top 3 by G3 (green 3-session rate, >= 20 trades), one per account (guardrail flag above) |

16 configs. Cumulative ~9,920 -> ~9,936.

## Controls (not counted)
(a) naive independent sum of the selected setups' journaled lots (no book rules);
(b) actual Primary over the same sessions (its journal);
(c) random-N: for each rule, 500 draws of N setups from the same week's eligible pool, same book rules; the rule's
percentile among them.

## Report for every config
R/day, R/week, green days, green 3-session windows (rolling, consecutive sessions), green weeks, worst-5 days, max
drawdown (closed daily curve), avg R/day without the best day and best-day share (`1 day` tag at >= 50%), per-setup
contribution, signals lost to each book rule (slots, per-setup cap, symbol cap, netting, latch, halt, brake).
Multi-account structures: R summed over accounts AND per $100k of capital (R / number of accounts), because each
separate account needs its own slots and buying power.

## Pass bar for "worth a rehearsal" (fixed now)
A config is called a *virtual leader* only if over W2-W5: R/day > 0 after costs, avg R/day without best day > 0,
best-day share < 50%, >= 3 of 4 green weeks, and >= 95th percentile of its random-N control. Otherwise it fails,
whatever else it shows.

## Part 3 (single setups; descriptive, 0 configs)
Every setup with >= 20 trades over 10-23..11-27: green traded-day rate, green rolling-3-traded-session rate, green-week
rate, max losing streak (traded sessions), avg R w/o best day, best-day share, day-clustered t; bench10 summary
(research/ultimate_1119/top10/benchmark.json and variants.json, FIT / CHECK / T2, LIVE-L costs) where it exists.
The locked block 2024-11-01..2025-02-28 is never read (only those committed summaries are used).
