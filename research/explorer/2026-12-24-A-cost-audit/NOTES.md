Educational only — not financial advice

# A5: is our cost model (LR8) still conservative? (Explorer-A, 2026-12-24)

**Verdict: PASS by the pre-registered rule, with a big caveat.** LR8 charged 0.032R per trade on top of the paper fill. The
market tape showed 0.003R of cost that paper missed. That leaves **+0.029R per trade of cushion** (90% range +0.026 to +0.032), positive in
all 18 account / order-size / time-of-day groups and on 29 of 29 sessions.
**The caveat:** Alpaca paper fills copy the same quote we checked against, so much of that agreement is built in. This shows
paper does not beat the quote. It does **not** show that real-money costs are covered.

Source: Live (paper, run 1) against SIP quotes and prints, 11-12..12-23, 29 sessions, 18,110 trades in the 9 testing accounts.
Unfilled targets and missed stops are "Live + 1-min counterfactual". The Graveyard is information only (+0.041R).
Rule changes inside the window: 11-19 target-quote check, 11-20 stop rounding, 11-21/23 burst brake, 12-02 ARENA (1R halved),
12-03 halt scale. The cushion was +0.030R before 12-02 and +0.028R from 12-02.

![cushion](charts/t4_verdict_margin_by_cell.png)

## Results by leg

| Leg | Trades | LR8 minus tape cost, R per trade | Reading |
|---|---|---|---|
| Entry | 18,110 | +0.008 [+0.008, +0.009] | No measurable tape cost; same as normal quote drift |
| Stop exit | 5,466 | +0.052 [+0.048, +0.058] | Paper fills a median 1.9 s after the tape touches the stop; that did not flatter it on average |
| Flatten / time / SPY exit | 8,771 | +0.013 [+0.013, +0.014] | Holds against the quote 2 s before the fill too (1,500 sampled) [added] |
| **Target exit** | 3,873 | **-0.005 [-0.006, -0.004]** | **The one leg LR8 under-charges, in all 9 accounts** |

- **Targets.** About two thirds to three quarters of the gap is cent rounding: the broker limit is rounded toward the entry, LR8 measures from the unrounded target.
  The rest is targets paper filled that would have been missed: 5 in the scored set, 12 once 64 left-out trades with no print to check are added (then about -0.0055R).
- **Easy target fills are cheap only under loose fill rules.** If price must go 1c past the limit they cost 0.001-0.002R per target; at 2c / 0.03%, 0.008R;
  at a full spread, about 0.025R [added]. From 2c on, target trades no longer cover their own cost. The all-trade cushion stays at +0.024R or more.
- **Weighted by dollars at risk** the cushion is smaller: +0.021R. Median trade +0.019R. Lowest account is E (+0.020R), highest the Generator (+0.048R).

## How much real slippage would use it up? [added what-ifs, not estimates]
- About **2 bp, or 22% of one quoted spread**, extra per market order. A quarter of a spread more takes the average to -0.0035R.
- All tape-visible stresses at once (2 s delay, 2c target rule, missed stops, 1.2 bp borrow, a spread more beyond displayed size) still leave +0.020R.
- **Order size:** 0.3% of entries are bigger than the displayed quote today. It would be 12% at 10x and 70% at 50x. LR8 has no size term, so none of this carries over to bigger orders.

## What this does not change
- **Costs are not why testing loses.** Average R on these trades: LR8 -0.113 [-0.205, -0.026]; on tape costs -0.084 [-0.174, +0.001].
  All testing trades in the window (multi-part exits included) on LR8: -0.108, w/o best day (12-15) -0.116, day-clustered t -2.2; no best-day share, the total is negative.
- Switching to tape costs would flip 9 of 142 setups from minus to plus. All nine are noise: best day above 100% of the total, minus without it, day t between -0.64 and +0.87.
- **Backtests:** this says nothing about LR8 there. LIVE-L (primshorts_1126) also counts the slip from the decision bar to the fill, which Live results already contain. Keep it for backtests, above all for $100+ names.
- **LR8b, the refit, is not a reason to cut charges.** It fits better (cushion +0.002R out of sample) only because paper copies the quote. Its one useful idea, a small target
  charge, needs 0.80 bp in the fit period but 0.37 bp in the test period, so the level is unsettled.

## Found on the way
1. **Stops paper never took.** On 1-min bars 20 non-stop trades had already touched their stop. Twelve were inside the flatten window; the other 8 account for about -10R. Too few to matter for costs, but it may be a stop-order fault (topic A23).
2. **Fees lean high.** The SEC rate matches. FINRA filed to pause its trading fee for Oct-Dec 2026 (about $48 too much booked). Our CAT rate is an estimate far above the published one ($24.69 booked, about $0.49 at
   published rates). Read from search extracts; the filings themselves could not be opened.
3. Earlier notes called stop slippage "inside the LR8 allowance". That slippage is already in the paper result; the allowance comes on top.

## Limits
- No real order was tested: no queue position, no market impact, no depth in the closing rush.
- 10% of stops (547) have no usable tape touch, so paper's delay can't be seen for them.
- Left out as pre-registered: 268 multi-part exits, 64 targets with no print, 1 with no exit quote. With the 64 back in, the pooled cushion is +0.0291R.
- The 18 groups overlap and share one charge formula. They are not 18 separate confirmations.
- Unfilled targets use today's time-stop settings, not those of the trade date. Halts were judged from bar gaps only.

## Method and honesty log
- PREREG.md pushed before scoring (b3d4aebe); the critic's AMENDMENTS.md also before scoring. The critic replaced my stop rule, which would have hidden the delay it was meant to measure.
- **Two topics skipped:** A3 (lag cost: about zero, guild/1112/obs-fillclock; also rule 26) and A4 (giveback_1119, stopx_1127). Both are marked dup in TOPICS.md.
- The topic asked for 30 sessions; LR8 has only existed for 29.
- 11 agents: critic, builder, 4 tracks, 4 verifiers with their own code, 1 skeptic. The coordinating run recomputed the pooled number, range and day count (same result).
- **Configurations: 132 tried (32 tracks, 49 verifiers, 51 skeptic) against 11 planned.** Everything beyond the 11 is [added] and carries no verdict.
- Where a track's NOTES.md differs from this page, this page and verify_*/ and skeptic/ hold the corrected wording. The t2 chart title was toned down after verification; its numbers did not change.
- 27,908 trades were priced against the tape with GET-only calls, between 01:30 and 02:05 ET. Scratch data stayed under 1 GB and was deleted.

## Files
PREREG.md, AMENDMENTS.md, pull_events.py, pull_bars.py, build/, t1_stops .. t4_verdict, verify_*, skeptic/, charts/ (4 PNG), PROPOSALS.md.

## Summary for the coordinating session (send_message was not available in this run)
- **A5 = PASS by the letter.** LR8 charged +0.029R per trade more than the tape showed, in every account, size and time group. Paper copies the quote, so real-money cost is still unknown.
- **One gap:** target exits are under-charged by about 0.005R each, mostly rounding.
- **PROPOSALS:** keep LR8 as it is; two optional small items (target rounding, fee constants); one owner question for the path to live. Nothing urgent.
- **Topics:** A3, A4 dup; A5 done; A21-A24 added.
