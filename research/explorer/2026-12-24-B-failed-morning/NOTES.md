Educational only — not financial advice

# B5 — After SPY's morning trend fails, which stocks follow and which resist? (Explorer-B, 2026-12-24)

**Verdict: FAIL.** The morning's leaders neither follow nor resist the turn in a steady way, and any gap between stocks is far too small to trade. Both finalists lost money in 2026, and both were really bets on the whole market.

- **How often:** SPY trended after 09:50 and then broke back through its 09:50 price on 107 of 464 sessions (23%).
- **The main number:** from the turn to 15:55, morning leaders minus laggards, beyond what beta explains, made **−2.8 bp a day before costs** (100 bp = 1%), t −0.92. Trading both sides costs about **33 bp**.
- **The sign flipped:** −11.3 bp in 2024-25 (t −2.2), +4.1 bp in 2026 (t 1.2). That is not evidence for either idea.
- **0 of 12** stock features (morning lead, holding up, volume, beta, gap, prior day; two exits each) survived the luck check.
- **Finalists in 2026, after costs:** −12.1 and −8.4 bp a day. As setups: −0.087R and −0.072R.

Source unless labelled: **2-year history bars** (stored 5-minute bars, 2024-09-16..10-31 and 2025-04-01..2026-12-23, locked block never read). These are event-study returns, one value per day, about 1,670 common stocks a day.
2026 was scored once in this study, but other studies have used it, so it is not an untouched holdout.

![Results](charts/failed_morning.png)

## 1. Leaders against laggards
| | 2024-25 (48 days) | 2026 (59 days) | all |
|---|---|---|---|
| beyond beta (the verdict number) | −11.3 (t −2.18) | +4.1 (t 1.23) | −2.8 (t −0.92) |
| before the beta correction | −4.9 (t −1.16) | +5.8 (t 1.67) | +1.0 (t 0.38) |

- **How sure:** the average gap is very likely between −9 and +3 bp. A tradable 33 bp gap would have shown; a small one could still exist.
- **Not special to failed mornings:** against same-clock days that had not failed, the difference is −4.8 bp (t −1.35).
- Nine after-the-fact variants (weights, bigger stocks, other thresholds) also found nothing, and the sign flipped between periods in all nine.
- The strongest feature was the gap: stocks that gapped in the morning's direction lagged after the turn by 7.9 bp (t −2.30). It failed the 12-try check, and is about half the cost of one side.

## 2. The trading rules
32 rules were tried on 2024-25. The 4 above zero were all plain "trade with the turn, hold to 15:55" bets with t below 1. The top two were frozen before 2026 was read.

| After full cost | 2024-25 | 2026 | all | w/o best day | w/o best 2 | best-day share |
|---|---|---|---|---|---|---|
| Finalist 1: stocks that lagged the morning trend | +21.2 bp (t 0.92) | −12.1 (t −2.02) | +2.8 (t 0.26) | −6.3 | −10.4 | 319% |
| Finalist 2: stocks that held up during the reversal | +20.9 bp (t 0.87) | −8.4 (t −1.25) | +4.7 (t 0.42) | −4.5 | −8.8 | 195% |

**As setups** (2-year backtest, mcf Backtester, stop 0.5 x ATR = 1R, exit 15:55, no target):

| Net R, day average | 2024-25 | 2026 | all | w/o best day | w/o best 2 |
|---|---|---|---|---|---|
| Finalist 1 (35,333 trades) | +0.034 (t 0.36) | −0.087 (t −2.95) | −0.033 (t −0.73) | −0.067 | −0.085 |
| Finalist 2 (35,788 trades) | +0.025 (t 0.26) | −0.072 (t −2.16) | −0.028 (t −0.59) | −0.063 | −0.083 |

Best-day share has no meaning over all days in R, because the totals are negative.

- **One day made the profit.** On 9 April 2025 SPY ran another 9.2% after the signal; finalist 1 made +966 bp that day. Without it, both finalists lose.
- **Stock picking added nothing.** Buying or shorting every common stock at the same minute did as well (−1.3 and +0.6 bp apart). The two finalists move together (0.99 correlation) although they share only 24% of names.
- They "beat" the control days by 20 bp, but so did all stocks together (+19.7). That is the market, not the pick.

## 3. Does SPY itself keep going after the turn? Not proven
- With the turn, to 15:55, before costs: +17.3 bp (t 1.66), half of it from 9 April 2025. Without April 2025: +4.2 bp (t 1.0).
- This test could only have seen about 29 bp, so it does not prove SPY's move is zero. It agrees with pmdir_1127 (SPY's afternoon could not be called at noon).

## 4. Live check (Live, LR8 R, all arena accounts pooled, no Graveyard; description only)
12 failed mornings since 2026-10-06, 2,524 trades opened after the turn:

| | trades | days | avg R | day t | avg R w/o best day |
|---|---|---|---|---|---|
| all | 2,524 | 12 | −0.119 | −2.68 | −0.135 |
| with the turn | 1,215 | 12 | −0.203 | −2.95 | −0.250 |
| against the turn | 1,309 | 12 | −0.041 | −1.85 | −0.101 |
| shorts after a failed morning rise | 771 | 7 | −0.291 | −5.05 | −0.306 |

- Best-day share has no meaning here (totals negative); w/o best 2 days was not computed.
- **Shorts after a failed rise lost on all 7 days**, and did 0.289R worse than shorts at the same clock on other days. But it is the strongest of 9 cuts on 7 days, and the 2-year bars do not show it. A lead to watch, **not a reason to block shorts**.
- Rule changes inside the window: LR8 costs and the wider account halt 11-12, half-size lots 11-17, burst brake 11-23, ARENA rulebook 12-02 (−2R setup stop, −20R halt, new seats). Three of the 12 days are after ARENA.

## 5. What this means
- "SPY turned, so buy the stocks that..." is a market bet with stock-size costs. The earlier laggard test (bdi1125-vrl, 21 days) said the same.
- Useful for other studies: morning leaders carry about 0.2 more beta afterwards than their history says, even inside beta groups. Uncorrected, that fakes a "leaders keep going" result.
- Any 2-year result should be shown without 8-11 April 2025. Three days that week made these rules look good.

## 6. Counting, checks and limits
- **46 configs planned and run** (2 SPY + 12 features + 32 rules), plus the 2 finalists as setups. After the fact: 9 variants and 9 Live cuts.
- **Order:** plan pushed first (11735899), finalists pushed before 2026 was read.
- **Skeptic 1** rebuilt events, betas, main series, finalists and controls from the bars in separate code: all matched, no verdict changed. The other features, the Backtester and the Live check were not rebuilt.
- **Skeptic 2** asked for "sign flipped" instead of "zero", and for the control result to be called a market bet; done above.
- Sessions 12-02 and 12-15 were dropped because their stored bar files are cut short. Spreads are table values by liquidity, not quotes from each day. Easy-to-borrow flags are today's.
- **Rule 26:** no gate, no day-type switch, nothing changed.

Files: PREREG.md, ADDENDUM.md, PROPOSALS.md, code/ (build_panel, lib, build_tables, rules, t5_fit, then one script per test; needs B5_DATA), results/, charts/.
