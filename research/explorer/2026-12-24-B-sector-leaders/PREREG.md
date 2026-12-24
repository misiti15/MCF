Educational only — not financial advice

# PREREG — B4: do sector ETF leaders after 09:50 keep leading? (Explorer-B, 2026-12-24)

Written before any score of this study was computed. Two critics (statistics; data, code and prior work) attacked the first draft; their fixes are in this version.

**Question.** After 09:50, which sector ETFs lead or lag SPY, and does the lead (or lag) carry on for the rest of the day, often enough and by enough to trade after costs?
**Mechanism for "yes":** big funds rotate between sectors in slices over the whole day, so a sector pulling away from SPY by late morning still has buyers waiting.
**Rival (fade):** the lead is a one-off order and the gap closes. **Null:** ETF arbitrage makes the relative price fair at every moment.

**Prior work: B4 is partly answered already.** outsider_1222 s33 (strongest minus weakest sector since the open, at 10:00 / 10:30 to 15:55, no hedge) FAILED: before costs −0.3 bp (2021-24) and −1.4 bp (2025-26), after costs −6.2 / −6.4 bp.
s34 (15:00 fade of the same ranks) FAILED: +0.9 / +0.8 bp before costs. indexlink: residual open-to-10:30 vs 10:30-15:55 correlation −0.034.
Stocks traded by their sector's lead (SECDIR, SECPERSIST, SECGAP, MOVEHUNT SX1/2/4) and stock vs sector ETF (PAIRS-1127) also failed.
**New here:** the 09:50 anchor, the beta hedge, z ranking, 11:30 and 13:00, the 60-minute hold, conditions, sector-to-SPY lead-lag, and 2016-2020.
So 2021-2026 has been looked at for a close cousin: TEST is "scored once in this study", **not** an untouched holdout. Only 2016-04..2020-12 (**UNSEEN**) is new for this idea.
**Rule 26:** no gate on a live setup, no day-type switch, no book choice, no hedge promotion. The SPY leg is a measuring tool and one tested form.

## Data
**10-year ETF bars** (source label; event-study returns, not a simulator): Alpaca SIP 5-minute bars, raw prices, 09:30-16:00, 2016-01..2026-12-23. The locked block 2024-11-01..2025-02-28 is never requested. 20 half days are excluded.
CORE = XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC (XLC from 2018-06). EXT = SMH XBI KRE IGV GDX XOP ITB XRT IYT IBB OIH KBE.
**FIT** 2016-04..2021-12. **VALID** 2022-01..2024-10. **TEST** 2025-04..2026-12-23. 2025-03 is warm-up only.

## Signal (all known at the decision)
- c = 10:30, 11:30, 13:00. Lead = ETF return from 09:50 (open of that bar) to c (close of the bar ending at c) minus beta x SPY's return over the same window.
- beta = slope of 5-minute returns on SPY over the 60 previous available sessions, clipped 0.2-2.5. z = lead / root mean square of the same lead over those 60 sessions, recomputed with today's beta.
- An ETF is ranked only with the 09:50 bar, the last bar before c, and 95% of its bars in those 60 sessions. At least 8 names. Nothing is filled in.
- Leader = highest z, if > 0. Laggard = lowest z, if < 0. Strong = z >= 2 / z <= −2.
- **Entry = open of the bar starting at c + 5 minutes** (10:35, 11:35, 13:05), so the print that made the rank is not the print we trade. Missing entry bar = no trade.
- Exit = 60 minutes after entry, or 15:55 (open of that bar; if missing, the last close before it).
- Shown as checks only: entry at the open of the bar at c, and at the close of the entry bar.

## Costs (always in; per round trip and leg, in that day's raw dollars)
LR8 entry 1 bp + LR8 market exit max($0.01, 1 bp) + one full quoted spread (T4, median per ETF and year, at least $0.01) + today's fees for all years (SEC $20.60 per $1M, TAF, CAT). SPY leg the same, times beta.
Three numbers side by side: before costs, spread and fees only, full cost. The verdict uses full cost. Positive on the second only = COST-LIMITED.
1R = 0.25 x 14-session ATR (regular-hours high-low bars, split-adjusted), the 2-year-screen unit.

## Tests
**T1 primary (1 test).** Daily mean over the three c of [leader minus laggard, each beta-hedged, entry to 15:55, before costs]. m = mean, standard error Newey-West 5 lags, K = full cost of the two hedged legs.
PERSISTS: t >= 2 on all days and m > 0 in FIT, VALID and TEST. REVERTS: the mirror. UNSTABLE: |t| >= 2 but a period has the other sign. NO EFFECT SEEN: |t| < 2. A verdict other than the last also needs the same sign and |t| >= 2 with the late entry.
Tag: TOO SMALL TO TRADE if the whole 95% range is inside ±K; TRADABLE SIZE if fully outside; else SIZE UNRESOLVED. UNSEEN years shown separately. Per c, per ETF and rank correlation: descriptive.
**T1 grid (96 configs).** c (3) x leg (leader / laggard) x form (outright / SPY-hedged) x strength (every day / strong) x hold (60 min / 15:55) x direction (follow / fade). Follow and fade are mirrors before costs.
**T2 lead-lag (46 configs).** SPY's next 30 or 60 minutes on one ETF's hedged last-30-minute move (z), controlling for SPY's own last 30 minutes and the time of day; 23 ETFs x 2 horizons; decisions 10:30..14:30 half-hourly, entry 5 minutes later; clustered by day. False-discovery control 10% on FIT, then same sign and t >= 2 on VALID, then TEST. Evidence only, never a finalist.
**T3 conditions (16 configs).** c = 11:30, hedged, every-day rule, to 15:55, both legs, follow and fade, only when: (a) sectors are spread out (standard deviation of z across CORE above its previous-60-session median); (b) SPY is quiet since 09:50 (absolute move below that median); (c) the ETF's 09:30-09:50 hedged move has the same sign; (d) its dollar volume so far is >= 1.2 x its 20-session mean. Condition on minus off is shown.
**T3b wider list (12 configs).** Every-day hedged rule to 15:55 on CORE + EXT: c (3) x leg (2) x direction (2).
**T4.** Historical quotes on 5 fixed random days a year: the real spread. Measured before scoring because it is a cost input.
**T5 as a setup.** Finalists through the existing Backtester: 0.5 x ATR stop, 15:55 exit, no target, in R. No finalist = the best FIT config is shown, report only.

## Order of scoring
(1) FIT only: grid, T2, T3, T3b, FIT part of the primary. (2) Finalists written to results/finalists.json and committed. (3) VALID, then TEST in one run, for the primary and every listed finalist, whether or not VALID was good. No VALID or TEST number is ever shown for a grid config that is not a finalist.

## Finalists and bars
From the 124 trading configs: per leg and form the config with the best FIT day t after full cost, if its FIT mean is > 0 and it trades >= 40 days in every full FIT year. At most 4.
**PASS (all):** FIT, UNSEEN, VALID and TEST means > 0 after full cost; pooled VALID + TEST day t >= 3.1 (sqrt(2 ln 124), deliberately strict; the need for 4 finalists fixed on FIT is 2.24); mean w/o best day and w/o best 2 days > 0; best-day share < 50%;
>= 7 of 11 calendar years positive and > 0 without the best year; positive on SPY-up and SPY-down days, judged on the hedged twin; beats the same-minute mean of the other sectors; > 0 at the close of the entry bar.
An outright finalist whose hedged twin lacks a pooled mean > 0 before costs with t >= 2 is labelled MARKET DRIFT and cannot pass.
**PROMISING:** every period mean > 0, pooled t >= 2.24, at most one other bar missed. Otherwise **FAIL**. Detectable size (3.94 x SE for PASS, 3.08 x for PROMISING, 2.8 x for the primary) is printed next to each result.
If no config is positive on FIT after costs, there is no finalist and the trading question is FAIL.

## Counting
96 + 46 + 16 + 12 = 170 configs + 1 primary + at most 4 setups; the 3 earlier sector-rank configs (s33, s34) are named beside them. Robustness line without the 2020 halt days (03-09, 03-12, 03-16, 03-18).
Skeptics rebuild the result from raw bars before anything is concluded. Any later change goes in ADDENDUM.md, dated.
