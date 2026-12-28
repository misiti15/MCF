Educational only — not financial advice

# I1 VWAP: input for the Hunch synthesis (report only)

Nothing here changes Hunch v2, a setup, an exit or an order. Evidence: `NOTES.md`. Numbers are 2-year backtest bars unless marked Live.

**Short answer: take no new VWAP input into Hunch, and run no VWAP shadow variant.**

## Do not take
| Item | Why |
|---|---|
| The 13 extra VWAP readings | Skill on top of the v2-like model -0.0082% [-0.0163, -0.0001]; 6 of 15 full months positive |
| Market-wide VWAP readings (share of names above VWAP, SPY bands, QQQ distance) | Worse than guessing the average on their own (-0.008% to -0.011%). They caused the loss in the skeptic's refit (8 of 16 months) |
| VWAP std bands | No skill alone: -0.0003% [-0.0032, +0.0026] |
| Fresh VWAP cross | Real (+0.0052%, t 5.1), but the last bar's move already covers it (-0.0008% on top), and no skill is left after the next bar's first minute |
| Touched VWAP and held / rejected | Tiny and fragile: +0.0011%, t 3.1, or 2.7 once repeated stocks are counted; nothing left after the first minute |

## Leave as is
- **v2's two VWAP inputs** (`vwap_atr`, `vwap_z`). Keeping them is worth -0.0006% [-0.0027, +0.0015], so nothing measurable either way. Not worth changing v2 for.
- If the synthesis builds a new side-by-side shadow variant for other reasons, it can leave these two out to stay simpler. That was tested on a refit, not on the live v2.

## Take into the synthesis as method, not as an input
1. **Report Hunch's skill after the next bar's first minute, next to the normal score.** The v2-like model scores +0.314% on the whole next bar and +0.154% after the first minute. The two scores have different targets, so this only suggests that part of the skill sits in the first minute. It matters for anyone hoping to act on a guess.
2. **Make every later indicator beat the last bar's move**, not only the average. That control alone scores +0.0624%.
3. **Be strict with market-wide readings.** They have one value per bar for all 200 names, so they over-fit to a small number of days. Test them against scrambled dummy columns.

## Parked observation, no action
- Below -2 sd at 12:03-14:00, the next bar was up 1.84 points more often than average, and 1.27 after its first minute (t 3.0). It is one of about 108 cells looked at.
- A fair test would be one pre-registered check on sessions after 2026-12-24. It is not a reason for a shadow variant now.

## Setups: no proposal
- No filter, gate or ranking by VWAP distance. Live, none of the 4 main tests passed, and the closest one falls from +0.042 to +0.010 R per step without 2026-11-25.
- The 2-year screen (separate source) is flat on all four.
- This does not say that existing VWAP setups are wrong. The test asks whether the distance at entry sorts winners from losers inside a setup, not whether the setup's rule works.
