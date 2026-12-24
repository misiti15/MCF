Educational only — not financial advice
# Skeptic: can the A5 PASS be broken?
Source: Live (Alpaca paper) vs SIP tape, 11-12..12-23, 29 sessions, 9 testing accounts; run-ons = Live + 1-min counterfactual. [ ] = 90% session bootstrap. All checks here are [added].
Rule changes inside the window: 11-19 target check, 11-20 stop rounding, 11-21/23 burst brake, 12-02 ARENA, 12-03 halt scale.

**Result: the PASS stands by the letter, but the test could hardly fail.** If the tape had matched paper exactly, M would be +0.0323R; we got +0.0293R. The finding is the 0.0030R tape cost, not the size of the margin.

1. **Whose quote?** Paper entry = far-side quote (within 0.1c) most often at its own fill time (78%), less at submit + 0.25 s (73%) or fill + 2 s (58%).
   Quote moved between the two on 27% of entries: there paper matches the fill-time quote 31%, the submit quote 11%; cost +0.0003R [-0.0006, +0.0010].
2. **Placebo.** Quote drift with no paper fill in it is as small as the measured cost: entry fill to +2 s +0.0003R, market exit -0.0003R. So no detectable cost on these legs.
   After a stop fill the quote drifts another +0.0019R [+0.0008, +0.0028] against us in 2 s: small, but real.
3. **Exit clock (new pull, 1,500 random market exits).** Quote 2 s BEFORE the paper fill: cost +0.0003R [-0.0002, +0.0009], leg margin +0.0126R (at the fill +0.0133R).
   The order-to-fill delay does not flatter market exits on average. Match falls from 64% to 52%, so the quote does move in between.
4. **Positive control.** If paper had filled at mid, M would be -0.036R and 17 of 18 cells negative. The test catches a missing spread; it cannot catch impact or queue.
5. **Break-even.** Paying 22% of one quoted spread more on each market order removes the margin (18% in D, 19% after 15:45). At 10% extra: +0.0162R. At 25%: -0.0035R [-0.0057, -0.0016].
6. **Target rule ladder** (all 3,937 single-part targets, no-print lots decided by bars; lot M includes the entry charge; time stops not applied):

| Fill needs price beyond the limit by | not filled | cost per target | target-lot M | pooled M |
|---|---|---|---|---|
| 0c (touch) | 6 | 0.0009R | +0.0037 | +0.0293 |
| 1c (headline) | 10 (verifiers: 12) | 0.0018R | +0.0029 | +0.0291 |
| 2c or 0.03% | 54 | 0.0080R | -0.0033 [-0.0071, +0.0009] | +0.0277 |
| 5c | 171 | 0.0270R | -0.0223 | +0.0236 |
| one entry spread | 183 | 0.0255R | -0.0208 | +0.0240 |
| 1c, later full bars only | 147 | 0.0192R | -0.0145 | +0.0253 |

   "Almost nothing" is true only for the loose rules. Target lots go negative from 2c on; the pooled number and all 18 cells stay positive.
7. **One day / account / lots.** Leave one account out: +0.0257R (no Gen) to +0.0305R. Without the 5 best days +0.0262R. Without Gen and the 2 best days +0.0237R. 1% trimmed each end +0.0290R.
   The 333 excluded lots would need an average M of -1.6R each to bring the pooled number to zero.
8. **Everything at once** (2 s, 2c rule, missed stops, 1.2 bp borrow, one more spread beyond displayed size): +0.0204R [+0.0179, +0.0229], lowest cell G +0.0145R.
   Plus 10% of a spread per market order: +0.0073R [+0.0051, +0.0095], lowest G +0.0011R (low end below zero).
9. **By the letter.** Rechecked in t4 results.json: pooled low end above zero, 18 of 18 cells ok, no WATCH, all variants PASS. "Conservative everywhere" covers account / size / time cells only: the target leg is under-charged.
10. **Prior studies.** No real conflict, but two must be named. LIVE-L (primshorts_1126) charges about 0.03-0.04R more than LR8 because it adds the slip from the decision bar to the fill.
    Live P/L already holds that slip, so this PASS says nothing about LR8 in backtests: LIVE-L stays the backtest basis, above all for $100+ names (M here +0.0269R).
    stopx_1127 and consultant_p4 (stop slip 0.037-0.045R "inside" the LR8 allowance) compared a slip already in paper P/L with an extra charge; that is why the stop leg shows +0.052R.
    consultant_p4 "OK for paper, unknown for real money" is confirmed, not improved.
11. **Rule 26 / owner rules.** Measuring is fine. A latency or limit-entry follow-up would need the owner first. Cutting LR8 on this evidence would go against "underestimate potential" (DQ-P3).

**Limits.** Paper and tape share the quote feed; no real order exists here. Item 3 is a sample. Spread and depth stresses are what-ifs, not estimates. **Configs: 51** [added] (18 clocks, 6 pre-fill, 6 drift / moved-quote, 2 controls, 4 break-even / spread / depth, 6 target rules, 7 concentration / exclusion, 2 stacks).
Re-run: `prefill.py <scratchpad>` (GET only), then `skeptic.py <datadir> <prefill.json>` (~8 s).
