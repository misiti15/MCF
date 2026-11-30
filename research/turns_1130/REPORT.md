# Which indicators call the turn? (2026-11-30)

Educational only — not financial advice. Full numbers are in results.json ("summary"). The pre-registration (PREREG.md) and ADDENDUM_A.md were committed before CHECK/T2 were read. The locked block 2024-11-01..2025-02-28 was never read.

## Question
The owner asked: after a stock or ETF stretches down (or up), which point-in-time indicators say it will swing back, rather than keep going?

## Data
- Intraday: 180,231 stretches of at least 1 daily ATR from the session high or low.
- Daily: 89,988 stretches of at least 2 ATR from the 10-day high or low.
- Universe: 1,226 + 469 liquid stocks and ETFs, no sampling.
- Splits: FIT, CHECK and T2. There is no EARLY split, because pre-2023 single-stock minute data is missing.

## Answer: no indicator calls the direction of the turn well enough to beat costs
- **The base rate is a coin flip.** Among stretches that later moved half an ATR either way, price came back 47-48% of the time on CHECK and T2. The average move 15, 30 and 60 minutes later was 0 to ±2bp.
- **Strongest features "on paper":** speed of the drop, time of day, stretch size, and volume relative to its time-of-day norm.
  - They scored AUC 0.60-0.69 with t 12-17, stable across splits, months and stock/ETF type.
  - But they predict that a big move happens (AUC 0.73-0.77), not its direction.
  - On turn vs. continue only, the best AUC is 0.52, and the best fifth of events turns 49-51% of the time against a 47-48% base. Breaking even after costs needs about 55%.
- **RSI(2/5):** more oversold readings go with *fewer* turns. RSI turning up adds 1-2 points. RSI(14), relative strength vs SPY and the gap add nothing.
- **Weak (decided-only AUC 0.50-0.51):** VWAP reclaim, higher low, engulfing, hammer wick, MACD turn, Bollinger, stochastic, capitulation volume.
- **After costs:** 0 of 92 indicator tests were positive on both CHECK and T2; the best fifths lose −0.04 to −0.20R. All 8 frozen models (logistic regression and tree) lose −0.05 to −0.14R in their top 20%.

## Setups (frozen after FIT, scored once)
| Setup | CHECK | T2 | Verdict |
|---|---|---|---|
| SET-L1 long: fast drop, then a higher low | −0.101R (n 8,233) | −0.143R (n 3,909) | FAIL |
| SET-S1 short: fast rise, then a close below the 3-bar low | −0.126R (n 6,325) | −0.097R (n 2,888) | FAIL |

- Both beat random entry timing by 0.01-0.07R. Gross is about 0, and costs are about 0.10-0.12R.
- The pre-registered random-entry control turned out to be biased toward the control. ADDENDUM_A disclosed this before scoring and adds a fair version.
- The daily clock also fails: models drop to AUC 0.50 out of sample, and the ±1 ATR bracket loses −0.07 to −0.17R.

## What may be salvaged (not tested)
- The big-move forecast could set stop width or position size on existing setups.
- After a 2-ATR stretch, price drifts back about 0.13 ATR over 5 days on both sides. This was seen after the fact and needs overnight holding, so it needs its own pre-registration.

## Self-check
- No lookahead was found in the indicator calculations, and no overlap problem.
- Survivorship in the symbol lists would flatter dip-buying, and that side still loses.
- The multiple-testing "passes" (29 of 92 above the 4.29 bar) come from the label effect described above.
- 70 events with gaps over 40% (likely unadjusted splits, 0.04% of events) were kept in.
- The stock/ETF tags come from a name rule and are for information only.

**Configs:** 116 (92 indicator tests, 8 models, 16 setup triggers). Cumulative is about 9,906. The backlog has one "parked" line, so this family is not re-run blindly.

This REPORT.md was written by the main session from the study agent's results, because the agent's tool harness blocked report files.

Educational only — not financial advice.
