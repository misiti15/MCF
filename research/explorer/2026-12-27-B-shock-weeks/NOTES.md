Educational only — not financial advice

# B18 — do shock weeks pay the same way every time? (Explorer-B, 2026-12-27) — verdict: **FAIL**

**Short answer: no. We tried seven simple trades in 26 other weeks when the market suddenly got wild, and none beat its cost in both periods. The one idea that worked in 2016-2020 lost money in 2021-2026.**

- **The one idea picked on 2016-2020:** bet against SPY and QQQ's 09:50-11:00 move, hold 11:00 to 15:50. It made +7.2 bp a day after costs there (100 bp = 1%) and **−5.4 bp a day** in 2021-2026. It lost even before costs (−3.0 bp).
- **No side was steady.** Buying the average stock at 10:00 won in 15 of 26 shock spells before costs. After costs neither buying nor shorting paid.
- **This is "nothing big enough to trade was found", not "shock weeks have no edge".** The two index trades swing too much to rule out a small gain.

![Each shock spell](charts/episodes.png)

Source: **10-minute event study** (returns, not a simulator, not Live). About 1,080 liquid stocks a day, dead tickers included. The locked block was never read.
**Shock day:** SPY's average daily range over the last 3 sessions was at least twice its normal and at least 1.5%, known the evening before; it lasts 5 sessions. That gives 371 full days in 27 spells. April 2025 raised the question, so it is shown but never counted.
**Order:** plan pushed (442f96dc), pick frozen (26d3bc71), then 2021-2026 opened once (d2bc9ff2).

## 1. The frozen trade: fade the 09:50-11:00 index move
| | days / spells | before costs, bp | after costs, bp | day t | w/o best day | best-day share | spells positive |
|---|---|---|---|---|---|---|---|
| 2016-2020 (choose) | 212 / 12 | +9.6 | +7.2 | 0.94 | +4.5 | 38% | 6 of 12 |
| 2021-2026 (check) | 149 / 14 | −3.0 | **−5.4** | −0.75 | −7.1 | n/a, total negative | 6 of 14 |

- **The first period leaned on early 2020:** without January-April 2020 it is +2.6 bp.
- **A stricter shock definition would not even have picked it** (2.5x instead of 2x, or a 2% range floor).
- **One day moves the size, not the verdict.** On 2026-11-25 the morning move was almost zero. Reading 09:50 a moment later gives −7.8 instead of −5.4 bp.

## 2. All the trades, before costs (bp per day; cost in the last column)
| Trade | 2016-2020 | 2021-2026 | Cost | What we can say |
|---|---|---|---|---|
| Buy SPY and QQQ at 10:00 | +5.1 | −6.4 | 2.8 | not shown |
| Follow the 09:50-11:00 index move | −9.6 | +3.0 | 2.4 | not shown |
| Buy the morning's weakest, short its strongest (11:00) | +1.8 | +6.8 | 10 | below cost* |
| Buy big gaps down, short big gaps up (10:00) | −0.4 | −7.2 | 12 | below cost* |
| Buy yesterday's losers, short its winners (10:00) | +1.7 | +1.7 | 12 | ruled out |
| Buy calm stocks, short jumpy ones (10:00) | +9.1 | +5.5 | 12 | not shown; best case about break-even |
| Follow the day's strongest and weakest from 15:00 | −2.1 | −1.7 | 10 | ruled out |
| Follow the index from 15:20 (repeat of old tests, not judged) | +1.2 | +0.9 | 2.4 | below cost on average |

"Ruled out" follows the plan's rule on 2021-2026 alone. *Ruled out only when both periods are pooled, which was decided afterwards.
- **After costs, every trade lost in 2021-2026** in the direction chosen on 2016-2020.
- **The weakest-against-strongest bounce is not proven.** Half of its total comes from November-December 2026. Corrected for the tries its p is 0.57.
- **The short side of jumpy stocks is the best lead before costs** (+15 bp on shock days, +7.6 on calm days). So it is not a shock-week effect. Corrected p for the pair is 0.16 to 0.34.

## 3. April 2025
- Fading the 11:00 index move made **+146 bp a day before costs** (10 days, day t 1.33). **9 April alone is 75%** of it; without that day it is +41.
- **In basis points no other spell comes close.** The next largest is 81. Measured against how wild the market already was, October 2022 was just as extreme.
- The other 26 spells split 14 to 12 on the direction, a coin flip.
- **We did not test the pool setups that won in April 2025,** so this does not say whether those wins were luck. That is now topic B69.

## 4. Real costs are higher than the plan's
Sampled quotes on 30 shock and 30 calm days (half a spread per side, mean, bp; up to 60 stocks per cell):

| Time | Shock days | Plan |
|---|---|---|
| 10:00 | 11.9 | 5.1 |
| 11:00 | 7.5 | 3.5 |
| 15:50 | 4.1 | 2.8 |

- A stock round trip costs about 5 bp more than planned from 11:00, and about 8 bp more from 10:00. Medians are closer (2 and 5 bp). This makes the FAIL firmer.
- **Calm days at 10:00 were also above plan** (10.0 against 5.3), so this is mostly about the clock, not about shocks.
- Shock days offer only a little more room: the average stock moves 12.4 times the planned cost, against 10.5 on calm days.

## 5. Limits
- **Power is low.** A true gain of 5 bp a day after costs would have passed only 8 to 11% of the time for the index trades and the calm-against-jumpy trade, 24 to 33% for three stock trades and 63% for the last. The plan's own power table was too hopeful for the stock trades.
- **The definition finds sudden jumps, not long rough markets.** It flags only 6 of 31 days with a 3% range in 2022, and none in March 2023. It starts on 7 April 2025, not 3 April. 73 of 376 flagged days turned out quiet (range under 1%).
- **Not untouched data:** most of these trades had been scored before without the shock condition (table in PREREG).
- November-December 2026 was already seen Live. Without it the frozen trade still loses 1.6 bp.
- One variant in the plan was not run: the looser 1.75x definition needs bars we did not download.

## 6. Counting and corrections
- **Configs:** 8 planned tests, two directions each; 1 went on to the check. About 1,540 later looks by four checkers are description only.
- **Rebuild:** separate code matched all 376 shock days and every daily value once the definitions agreed. No look-ahead in 2,968 scrambled runs. Re-pulled bars matched.
- **Bug, disclosed and not re-scored:** a price filter also dropped stocks with no 09:30 bar, 535 of 1,099 on 2020-03-16. Corrected 2016-2020 averages for the five stock trades, in table order: +2.1, −0.3, +1.0, +8.5, −2.2 bp. 2021-2026 moves by at most 0.03. No verdict changes.
- **Wording slip:** the plan says spells "less than 10 sessions apart" are merged; the code also merges at exactly 10. By the text there are 28 spells. The same trade is picked and the check is unchanged.
- **Left open in the plan:** 09:50 means the last price before 09:50; the gap and yesterday's-loser rankings use the plain beta, the others the shrunk one.
- No Live results are used, so no Live rule change affects these figures.

Files: PREREG.md, PROPOSALS.md, code/ (lib, s0-s2, score, stats; sk1-sk3 = skeptics, an1 = description), results/ (fit.csv, frozen.json, hold.csv, hold_all.csv, april.csv), charts/. The bars were scratch and are deleted; s0 to s2 rebuild them.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B18 is done: FAIL. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has one method note (stock spreads at 10:00 look about twice our cost line, on calm days too) and one backlog line (record only).
- New topics B69 to B72 are in TOPICS.md. Commits: plan 442f96dc, pick frozen 26d3bc71, check opened d2bc9ff2, results e01211dd.
