Educational only — not financial advice

# B8 — do the top-30 setups work for the reason we would give? (Explorer-B, 2026-12-25) — verdict: **NOT CONFIRMED** (0 of 29 stories passed; not PASS, not PROMISING)

**Short answer: we can tell a story for each setup, but no story passed its test. Most of the before-cost profit is the average stock moving our way at that minute, not the stock we picked.**

- **0 of 29 stories supported, 28 unproven, 1 contradicted.** The 30th (CWT09) could not be tested.
- **The label by our own rules is UNDERPOWERED.** That flatters it: if every story were worth +0.10R, the test had about a 93% chance of passing at least one. Use it as a FAIL. Single stories mostly stay open, because one setup alone needed an effect of 0.14 to 1.24R to be seen.
- **Live gave no support either:** 5 of 15 stories pointed the right way.
- **Picking the stock earns less than it costs:** +0.072R against 0.108R per trade on the 2-year screen.

![map](charts/stock_part_vs_cost.png)

The story, prediction, results and records of every setup are in **[MAP.md](MAP.md)**. No setup, filter, exit or seat change follows from this study (rule 26).

## 1. What was tested
23 of the 30 are random Setup Generator rules: the rule came first and the story afterwards. If a story is true, something else must be true too.
Example: "trapped buyers sell when the price gets back to average" means a stock with more trapped buyers should fall further. We froze one such prediction per setup before scoring.

| Test | Result | Reading |
|---|---|---|
| Story test, per setup (2-year screen) | 0 of 29 pass the 10% false-discovery control; 1 fails in the wrong direction (#29) | no story confirmed |
| Story test, all together, equal weights | +0.086R (range +0.013 to +0.159, p 0.009), 20 of 29 signs right | a hint only |
| Same, more weight on the precise setups (post hoc) | −0.001R | **the hint goes away** |
| Same, comparing stocks within one day | about +0.006R | it does not help pick the better stock |
| Same, without RWN5 and GEN-261205-07 (post hoc) | +0.026R, p 0.18 | two noisy setups carried it |
| Story test, Live, 15 setups with enough trades | −0.22R (t −2.2), 5 of 15 signs right | not confirmed. Three thin setups drive the size (−0.05R without them); the precision-weighted figure is −0.09R |
| Trigger knocked out (28 setups) | generator rules +0.03R on average; only the VWAP cross in RWN3 and RWN5 passes | the 200 pool rules do as well (+0.034R) |

## 2. Where the money comes from
R per trade, setups weighted equally:

| | Before costs | Market average at that minute | Picking the stock | Cost | After costs | After costs, market part removed |
|---|---|---|---|---|---|---|
| 2-year screen (59,290 trades) | +0.161 | +0.089 (55%) | +0.072 (day t 6.7) | 0.108 | +0.053 (day t 1.4, w/o best day +0.019, best day 65%) | **−0.036** (day t −3.3) |
| Live (2,944 matched trades, 46 days) | +0.271 | +0.164 (60%) | +0.106 (day t 3.3) | 0.075 | +0.196 (day t 4.1, w/o best day +0.160, best day 24%) | +0.032 (day t 1.0) |

- **The stock-picking skill is real but small.** It covers its cost in 8 of 29 setups on the screen, clearly only in RWN5.
- **Live looks better because these 30 were chosen on that same Live record.** Against stocks of similar volatility and similar move that day, the Live remainder is −0.017R (day t −0.7).
- **The generator setups' screen profit sits in a few crowded market days.** The 23 average +0.045R after costs, −0.025R without 2025-04-03..04-11, and −0.070R if every day counts once.
- "Market part removed" is arithmetic, not a trade we could place; a real hedge would add its own cost. This is no case for hedging or a day-type switch.

## 3. The one trigger that stood out: mostly selection
Shorting a stock down 2%+ that climbs back over its average price (VWAP) beat look-alikes by +0.22R (RWN3, t 2.9) and +0.31R (RWN5-WB3, t 3.9). They are one idea, not two, and were picked from about 165,000 configs on this same data. Post hoc follow-up:
- **Without the "SPY up" and "Monday" filters** the same event made +0.029R after costs (n 1,098, day t 0.5, w/o best day +0.009, best-day share 69%).
- **After 2026-10-07** that event made −0.038R (n 257, day t −0.4), and the cross added nothing over look-alikes.
- **Mondays** stayed positive after 10-07 (+0.234R), but 90 of 112 trades fall on two days, and similar stocks that did not cross did as well.
- **Live:** RWN3 +0.28R (29 trades, w/o best day +0.10, best day 73%, day t 1.4). RWN5-WB3 +0.32R on 3 days (w/o best day +0.01, best day about 100%). The two older versions of the idea, NS3 and NS3-FD, lost −0.19R and −0.11R.
- Seeing +0.28R per Monday reliably needs about 49 Mondays. They keep their seats; nothing new is needed.

## 4. The one contradicted story
#29 (GEN-261022-10): "a taller rebound has more to give back". Taller rebounds did worse: −0.35R (t −3.2). It is fragile: without 2026-04-08 it just misses the bar, and Live points the other way. It is not a reason for a filter.

## 5. What to take from this
1. **A good-sounding reason written after the rule is not evidence.** Nothing here supports ranking or admitting generator setups by how convincing their story is.
2. **Show the "average stock" result beside every setup.** A setup can look skilled just because it fired when everything moved. This answers part of B26.
3. **Cost is still the wall.** Stock choice is worth about 0.05 to 0.07R per trade, and the round trip costs about 0.11R.

## Counting, deviations and limits
- **Configs:** 109 planned (30 story tests, 18 wider versions, 30 knock-outs, 30 Live, 1 Monday check; CWT09's could not run). About 340 further post hoc readouts by analysts and skeptics; none may be used as a finding of its own.
- **Checked:** a separate rebuild matched all 29 slopes. 330 trades rebuilt by hand from raw 1-minute bars gave 0 mismatches. The rebuilt rules match the setups' own code on 98.5 to 100% of trades.
- **Deviations** are in ADDENDUM.md: one unit slip in the Live test (fixed), a random comparator that did not work for shorts, and pooling weights not stated in advance.
- **Tilted data:** the generator chose these rules on this same screen, so its averages are flattered. The symbol list is today's, so dead names are missing. The locked block was never read.
- **Live:** 73% of trades could be matched. The window spans LR8 costs (11-12, applied to all rows), the burst brake (11-23) and ARENA (12-02: new size, −2R stop everywhere). The Live slope was −0.34R before 12-02 and +0.06R after (before the unit fix, few days). 12-02, 12-03, 12-15, 12-16 and half days are left out of the tests.
- **A weak test is not a false story.** The thing we chose to measure may be a poor stand-in for the real reason.

Files: PREREG.md, ADDENDUM.md, MAP.md, PROPOSALS.md, code/ (build_panel, lib, t1–t3, t6, p1 = VWAP follow-up, sk1–sk4 = skeptics), results/, charts/. The panel (7 GB) was scratch and is deleted; build_panel.py rebuilds it from the release bar packs.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B8 is done: not confirmed. B7 was marked a duplicate; its untested 10-year part is row B33.
- No owner decisions, no testing-admission candidates, no setup changes. PROPOSALS.md has two display ideas and one backlog line.
- New topics B34-B38 are in TOPICS.md. Commits: PREREG 8901c76c, results 84389ca3, topics 3bdf3d39.
