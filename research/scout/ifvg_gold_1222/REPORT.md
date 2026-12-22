Educational only — not financial advice

# Gold Asia-open 15m IFVG (Reddit r/Daytrading, 2026-12-22): does it hold up?

**Engine:** three offline simulators written for this one study (replicate, robust, skeptic), not an MCF engine. **Data:** spot XAUUSD 1-minute bars (bid), 2020-01-02 to 2026-12-22 morning, 1,701 sessions, re-timed to US Eastern and checked against GLD (all 1,656 checkable sessions line up at lag 0). It is a proxy for GC/MGC futures. **Locked block:** every session dated 2024-11-01..2025-02-28 is excluded from the data files and also rejected in code. None of it was scored. **Missing:** 2026-11-11 08:12 to 2026-11-26 19:00 ET. **Costs (all numbers):** MGC $0.50 per side, 1 tick (0.10) slip on entry and on stops, target fills only when traded through by 1 tick, exits resolved on 1m bars (stop counts first if both are hit in one minute). **Configs tried in total: 2,938** (replicate 6, robust 2,882, skeptic 50), each pre-registered in its folder's PREREG.md before scoring.

## Verdict

**Not valid as written, not consistent, and no better version survives a fair check.** The poster's rules lose **-0.071R per trade after costs** over 1,701 days (t -2.9, profit factor 0.87, -121R total, 50% wins). Before costs they are break-even (about +0.01R), so the method itself picks direction no better than a coin, and the roughly 0.07-0.10R per trade in futures costs on a tiny median stop ($3.56) does the rest. It is no better than random entries: 84th percentile of the random baseline in one build, 52nd in another (bar was 95th). Only 2025-26 are flat-to-positive, mostly because gold's higher price made stops wider in dollars so costs shrank. His December **does** reproduce (16 trades, 69% wins, PF 2.13, +5.8R), but Nov 2025 (30% wins) and Dec 2025 (36% wins) show that's a good stretch, not the base rate: no 60-trade window in 6.9 years matches his 66.7% win rate and PF 1.69 together. The best of 2,880 tweaks (30-minute bars, 2:1 target) makes +0.057R per trade, but random-direction luck alone produces a "best config" that good 70% of the time (p = 0.70), and it **lost** over his own Oct-Dec 2026 window (-8.2R). Nothing goes to the backlog.

## Faithful replication (rules as written, plus 5 pre-registered readings)

1 trade per day, so day-clustered t = trade t. Best-day share is not defined where total R < 0.

| Config | n | avg R | w/o best day | w/o top 2 | day t | win | PF | total R | max DD (R) | longest losing streak | before costs |
|---|---|---|---|---|---|---|---|---|---|---|---|
| **P0 faithful** | 1701 | **-0.071** | -0.072 | -0.072 | -2.89 | 50.4% | 0.87 | -121 | 143 | 9 | +0.011 |
| V1 optimistic fills | 1701 | -0.054 | -0.055 | -0.056 | -2.21 | 51.3% | 0.90 | -92 | 114 | 9 | +0.027 |
| V2 stop at candle body | 1699 | -0.112 | -0.112 | -0.113 | -4.49 | 49.9% | 0.80 | -190 | 220 | 9 | -0.002 |
| V3 first gap only | 1494 | -0.056 | -0.057 | -0.057 | -2.22 | 50.3% | 0.89 | -84 | 109 | 11 | +0.011 |
| V4 entries 18:00-02:59 only | 1660 | -0.076 | -0.076 | -0.077 | -3.03 | 50.2% | 0.86 | -125 | 144 | 9 | +0.007 |
| V5 exits on 15m bars | 1701 | -0.074 | -0.074 | -0.075 | -2.99 | 50.3% | 0.86 | -125 | 147 | 9 | +0.008 |
| Random entries, 200 runs (same window, same stop sizes, 1:1) | 1701 | -0.096 (5th / 95th pct -0.135 / -0.059) | | | | | | | | | |

The two independent rebuilds agree: robust BASE -0.072R (1,605 trades, t -2.84), skeptic P -0.063R (1,664 trades, t -2.55).

## Consistency (P0)

| Year | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| avg R | -0.012 | -0.091 | -0.171 | -0.164 | -0.077 | -0.018 | +0.051 |
| win | 53% | 52% | 47% | 48% | 51% | 51% | 53% |
| total R | -3 | -23 | -44 | -42 | -17 | -4 | +12 |

- 31 of 80 months positive; 8 of 28 quarters; 4 of 14 half-years. Rolling 182-day avg R is above 0 in only 21% of windows (range -0.27 to +0.13).
- His months: Oct 2026 +0.057R (55% win), Nov 2026 -0.217R (10 trades, data gap), **Dec 2026 to date +0.361R, 69% win, PF 2.13**. A year earlier: Nov 2025 -0.427R (30% win), Dec 2025 -0.256R (36% win).
- Long -0.101R (766), short -0.046R (935, t -1.40). Neither side has an edge. Forced always-short at the same entries: -0.038R. The only cell above zero is shorts during gold up-trends (+0.015R, n 302), which is noise.
- Time after 18:00: the first two hours are worst (60-120 min: -0.156R, t -3.1; the 19:00 hour alone -0.152R on 431 trades). After 8 hours: +0.065R (n 77).
- Gap size: gaps of $0.50 or less (57% of trades) lose -0.122R (t -3.7). Gaps over $4: +0.342R on 81 trades. But 69 of those 81 come from 2025-26, the ATR-scaled version is -0.05R before mid-2023, and it is 1 of ~30 cells looked at after the fact. A lead at most, not an edge.

Chart: `charts/monthly_R.png`.

## Robustness: is there a better version? (2,880-config grid)

Grid: 3 bar sizes (5/15/30m) x 4 targets (0.75/1/1.5/2 R) x 3 stops (swing, swing+10%, candle body) x breakeven on/off x market vs limit entry x 5 start times x first vs first-two gaps x time cut on/off = 2,880, plus 2 fill variants.

| | Rules as written (robust BASE) | Best: TOP1 | TOP2 |
|---|---|---|---|
| Setup | 15m, 1:1, swing stop, 18:00 | 30m, 2:1, swing+10%, from 20:00, first only | 30m, 2:1, swing, 18:00, first two |
| Trades | 1,605 | 1,201 | 1,366 |
| avg R | -0.072 | **+0.057** | +0.047 |
| w/o best day / w/o top 2 | -0.073 / -0.073 | +0.055 / +0.053 | +0.044 / +0.041 |
| Day t | -2.84 | 1.43 | 1.25 |
| Best-day share | n/a | 2.9% | 6.3% |
| Win / PF | 48.5% / 0.87 | 39.1% / 1.09 | 37.8% / 1.07 |
| Max DD / losing streak | 151R / 9 | 34.7R / 14 | 52.9R / 12 |
| R per hour held | -0.028 | +0.008 | +0.007 |
| Years positive | 2 of 7 | 6 of 7 | 5 of 7 |
| Oct-Dec 2026 (his window) | +6.4R | **-8.2R** (30% win) | -6.4R |

**Deflation for 2,880 tries:** flipping trade directions at random (same coin per day across all configs), 1,000 times, the luck-only best config averages +0.067R (95th pct +0.106) and best day t 2.35 (95th pct 3.32). The real best is +0.057R / t 1.43: **p = 0.70 on avg R, 0.97 on t.** Only 50 of 2,880 configs are above 0 after costs; none has avg R w/o best day > 0 together with day t > 2.

**Plateau check:** the 30m / 2:1 area is a soft ridge near zero, not a plateau: the 60 neighbouring configs have median -0.023R and only 20% are positive. 1:1 targets, 5m bars, candle-body stops, limit entries or a time cut each push it negative.

**Best single efficiency tweak:** a **2:1 target** is the only change that passes every pre-registered overfit check (improves both halves, 5 of 7 years, smooth rise from 1 to 1.5 to 2 R): avg R -0.072 -> -0.034, R/hour -0.028 -> -0.008. Still negative. 30m bars help more (+0.062R) but fail the both-halves check. His dropped "breakeven at 68%" rule is roughly neutral at 1:1 (+0.011) and hurts the 2:1 versions; dropping it was fine.

Chart: `charts/cumulative_R.png` (rules as written vs random baseline vs TOP1).

## What breaks it (skeptic, 50 readings)

1. **Every reading loses after costs**: 50 of 50, from -0.020R (t -0.68; gaps at least 0.10 ATR, first gap only) to -0.263R. Body-based gaps and body stops are worst (tighter stop, bigger cost share).
2. **Not above random**: 52nd percentile of same-day random entries.
3. **Fills**: +1 extra tick on entry and stop -> -0.113R; +2 ticks -> -0.162R. Break-even needs a 53.5% win rate at the median stop; it wins 50.7%. The Asia reopen is exactly where spreads are widest.
4. **The claim doesn't reproduce as a base rate**: no 60-trade window shows 66.7% wins with PF >= 1.69 (best window 65%; 95th pct PF 1.45). A 60-trade sum swings from -20R to +18R on luck alone. His numbers are internally consistent with a 1:1 strategy paying real futures costs (PF 1.69 implies win/loss 0.84; the cost model gives 0.87), so nothing looks invented, just a good run.
5. **Power**: R spread is about 1.0, so his ~60 trades have a standard error of 0.13R. Proving a 0.10R edge needs ~810 trading days (3.2 years); a 0.05R edge ~3,240.

## Data caveats

- **Proxy:** spot XAUUSD bid candles, not GC/MGC trade prices. Futures reopen candles, the carry premium and the roll (about every 2 months) are not modelled. Bid-only candles widen at the reopen and probably add tiny gaps.
- **Asia-open liquidity:** the first 15m bar is usually partial (feed starts 18:00-18:05); real spreads and slippage at the reopen are likely worse than 1 tick, which the fill test shows matters a lot.
- **DST:** 2020-03-09..03-27 (US/EU clock mismatch) the feed reopens at 19:05 ET; 6 sessions with mixed timestamps were dropped. Overnight timing is checked only indirectly (whole-session shift verified against GLD).
- Missing 2026-11-11..11-26; 15 in-session holes of 17-201 min; locked block excluded.
- His discretion ("which gap counts", "which swing") can't be coded exactly; the 50 skeptic readings and 2,880 grid configs are the best attempt to bracket it.

## Relevance to MCF

- **Not tradable here:** Alpaca does not trade futures. GLD trades only US hours (no 18:00 ET session); PAXG trades 24/7 on Alpaca crypto but is thin and was not tested. Nothing changes in MCF.
- **The useful analogy:** this strategy enters right after a market reopens, and the worst trades are in the first 1-2 hours after 18:00 (60-120 min: -0.156R; the 19:00 hour -0.152R), while later entries are flat to slightly positive. That matches MCF's 2026-11-14 rule of never entering at its own 09:30 open and anchoring direction work after the first ~20 minutes: reopen noise plus wide spreads eats small-stop setups.
- **Cost lesson:** a raw signal near +0.01-0.03R before costs dies on a $3.5 stop. Same reason MCF's 0.15R cost filter exists.
- **Short-heavy goal:** no help. Shorts were less bad than longs (-0.046R) but not positive; the "shorts beat longs" pattern in the top tweaks comes from the selected configs only.
- **Backlog:** no line added. No version clears a fair bar (best tweak p = 0.70 after deflation; gap > $4 is post-hoc and concentrated in 2025-26).

## Files (research/scout/ifvg_gold_1222/)

- `REPORT.md` (this), `charts/` (2 PNGs + script)
- `data_build/`: SOURCE.md and data scripts
- `replicate/`: PREREG.md, bt.py, stats.py, report.py, rnd.py, report_out.txt, trades_P0.csv, random baseline npy
- `robust/`: PREREG.md, engine/grid/analyze/plateau/nullfw scripts, out/final.json, out/final_gross.json, out/grid_all_2880.csv, out/trades_TOP1.csv
- `skeptic/`: PREREG.md, bt.py, extra.py, gross.py, extra.json, grid.log, P_trades.csv

Research only: no MCF config, setup or order changes.
