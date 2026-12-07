# SWARM_1207 — pattern library report

## MCF — Swarm research: what the library found (SWARM_1207)

Educational only, not financial advice. All figures are 2-year-backtest-type history (GLOSSARY), with LIVE paper results shown separately.

### 1. The honest bottom line
- **6,452 patterns tried** across 6 lanes: intraday, swing, earnings, market context, MCF signals, and layers.
- Each one was pre-registered, mined on 2021-22, confirmed on 2023-24 and checked on 2024-26. The locked block was never touched.
- **Direction: 0 survived.** No pattern, stack or model says which way a stock goes with any edge out of sample.
  - The "8 of 9" direction patterns seen in 2021-22 were luck.
  - Example: a boosting model looked 10% -> 89% in-sample and ~50% afterwards.
- **Size survived.** "How far will it move today, either way" is predictable, strongly and repeatably.
  - An independent skeptic re-check of 28 claims: 3 CONFIRMED, 14 WEAKENED, 11 REFUTED.
  - Every survivor is a size or "stays quiet" reading.
  - None pays as a stock trade after costs.
- **What is not the problem:** we do have better data than the average trader. The "who goes which way" question is simply where markets are hardest to beat.
- **Where our data does give an edge:** knowing which names will be big movers today and which will be dead, and choosing the instrument and timing to match.

### 2. The strongest patterns (2024-26 headline; T2 in brackets)
- **CONFIRMED.** If SPY's first 30 minutes are quiet AND the stock's range so far is < 0.47 ATR AND its volume is < 0.63x normal, the stock stays inside +/-1 ATR until the close **20,146 of 20,959 times (96.1%)**, vs a normal 89.1% (T2 95.3%).
  - It pays nothing as a stock trade.
  - For options it says "don't buy premium here": a rough straddle loses -7%.
- **CONFIRMED.** If SPY's first 30 minutes are wide (top third), a stock's afternoon range is above its normal median **54.8% vs 47.5%** (n 103k over 152 days; T2 59.3%).
  - Real but small: +0.07 ATR of extra range.
- **CONFIRMED.** If SPY's first 30 minutes are quiet (bottom third), the afternoon range is narrower than normal **59.1% vs 52.4%** (T2 54.5%).
- **WEAKENED.** Volume >= 1.5x AND gap >= 0.84 ATR AND range so far >= 1.5 ATR at 10:00 -> touches +/-0.5 ATR either way by the close **2,604 of 2,701 times (96.4%)** vs 51.1% (T2 96.8%).
  - It is a coin flip on which way, so the stock payoff is about 0.
- **WEAKENED.** Busy count of 4+ out of 6 readings -> touches +/-0.5 ATR **90.3%** vs ~50%.
- **Why "weakened":**
  - The yardstick is a 14-day ATR on a day that is already unusually busy.
  - "Range so far >= 1.5 ATR" alone does 92.8%.
  - Against a fresh yardstick (0.5 x max(ATR, today's range)), most of the lift disappears.

### 3. The owner's earnings-bounce scanner
- **Built as close to the spec as the data allows:**
  - a 3/5/8/12% drop within 3 sessions of the report;
  - EPS beat;
  - >= 3 of the last 4 reports beat (real EPS surprise);
  - up over 1 year;
  - plus week-band, volume and three more stacked confirmations.
- **Result: no edge.**
  - 5% version, 3-day hold: **54.3% vs a 52.2% normal** on 2024-26 (n 556, z -0.35); 51.5% vs 53.1% on T2.
  - Every version sits at 43-58%, nowhere near 8 of 9.
  - Each added layer made it no better.
  - Drops with no report nearby bounce just as often (53.6%).
  - The more consistent sign points the other way: after a post-report drop the stock tends to keep lagging for about 2 days.
- **One watch item, not a pass:** the same scanner plus a calm reaction day (volume < 2x) was up 66.4% (89 of 134) in 2024-26, but 52.7% in 2021-22 and 58.9% (n 73) in 2023-24. It is the best of 32 versions, so luck is likely. Worth a forward check only.
- **"No major news" could not be tested:** news data starts 2026-04-29.

### 4. Layering: does stacking help?
- **For SIZE, yes,** cleanly and out of sample. Busy readings aligned at 10:00 -> touches +/-0.5 ATR by close:

| aligned | 0 | 1 | 2 | 3 | 4+ |
|---|---|---|---|---|---|
| 2024-26 | 41.6% | 51.3% | 60.3% | 72.3% | 90.8% |
| T2 | 46.1% | 56.4% | 66.1% | 81.1% | 92.2% |

  - Each added condition costs 3-4x fewer events.
  - One strong reading (range >= 1.5 ATR) gets you most of the way.
- **For DIRECTION, no:** 0 of 48 direction stacks, votes or models passed.
- **For MCF signal wins, no:**
  - Stacking raises "reaches 1R either way" (59.9% vs 40.7%), but not the win rate.
  - After-cost R stays negative on 2021-22, 2023-24 and LIVE.

### 5. What this means for MCF signals
- The likelihood scores rank "will it move" (AUC ~0.62) but not "will it pay".
- On T2 and LIVE, avg R falls as the predicted hit rate rises.
- The top decile is -0.14R on T2 and -0.23R LIVE.
- A score filter would hurt more setups than it helps (LIVE: 49 improve, 76 worse).
- **Recommendation:** no signal-process change.
  - A size scorecard can be shown as context, report only. STOP2 forbids live filters from short samples.
  - The steadiest R hint, that high-ATR names beat their setup average, did not survive the skeptic (T2: 19 setups better, 22 worse).

### 6. What this means for options (expiry chooser)
- **There is no directional call/put edge anywhere,** so the chooser's "if the move comes" table still lacks a reliable "how often it comes" input for direction.
- **What we do have is a size input:**
  - **Busy stacks:** the move to clear the chooser's same-day break-even (~0.10-0.20 ATR) comes far more often. That points to direction-neutral long premium (straddles), same-day or 2-3 DTE.
  - **Quiet stacks:** don't buy premium (about -4 to -7%).
- **Caveat:** the +18-30% straddle figures assume implied volatility does not reprice. At 1.5x IV they fall to about 0-9%, and at 2x to about 0 or negative. They need real option quotes (OPRA bars, as in options_hold_1206) before anyone believes them.

### 7. What failed and why
- **Direction at every horizon** (rest of day, 60 min, 1-3 days), in every lane: z-scores are spread like pure chance.
- **Calendar effects:** FOMC, turn of month, opex and holidays have too few days to judge.
- **VIX-spike patterns:** they passed 2021-22 on only 4 days, then collapsed.
- **Signal-likelihood "hits":** pure travel, with no direction.
- **High hit rate is not payoff:**
  - 42 directional patterns hit >= 60% on 2024-26, and all 42 failed the earlier windows.
  - Their R mostly came from WHEN they fired (bull-tape days).

### 8. How to keep building the library
- **Weekly re-check (Friday after close):**
  - Re-score the 3 CONFIRMED and 14 WEAKENED entries on the newest 2024-26 weeks with the same harness (swarmlib.evaluate_all).
  - Flag any whose hit rate drifts more than 5 points from LIBRARY.json.
- **Forward-track the watch items** (earnings + calm reaction day, C15 52-week-high jump, D23 low dispersion) as journal-only. Never trade them.
- **New ideas:** each one enters via the backlog with pre-registration, the same 3-window test, the deflated bar and a day-count minimum (>= 30 days on T3 too).
- **Highest-value next data:**
  - real option quotes for IV-aware straddle checks on busy stacks;
  - the news feed as it accumulates (to finally test "no major news");
  - pre-market moves (not yet in the panels).

### 9. Data limits
- 2024-26 covers 457 usable sessions; the locked block was never read.
- News only from 2026-04-29.
- The earnings names (1,018) are today's survivors.
- No implied-volatility or option-quote data in the swarm, so option views are approximate.
- Lane A's size reading and lane D's round 2 were defined after the first look at the data.
- The signal lane covers 58 roster setups.

Files: research/swarm_1207/LIBRARY.json, charts.json (5 board panels: tried vs reliable per lane, hit vs base, layering curve, payoff vs hit scatter, earnings scanner), synthesis/build.py.

---

## Skeptic verdicts (verbatim)

SWARM_1207 SKEPTIC: verdicts on 28 claims. Educational only, not financial advice. All numbers come from history (2-year-backtest-type), with LIVE paper results kept separate.

**Result: 3 CONFIRMED, 14 WEAKENED, 11 REFUTED.** Every pattern that survives is a SIZE effect (volatility clustering). None of them predicts direction or how likely an MCF signal is to win.

**What I checked**
- **SIZE claims (lanes A, D and layers):** I rebuilt these from the raw 1-minute bars with my own code: my own ATR14, adv20 and rvol; ETFs and half days dropped. I ran 2024-26 (1,226 files) and T2.
- **Signal claims (lane F):** I re-added them with my own code from lane F's per-signal files. I did not re-simulate the signals.
- **Locked block:** every parquet read filters it out and the code asserts it is absent.
- **Lookahead:** none found. The snapshots only use bars that start before t, and ATR is through yesterday. I spot-checked F's rng_atr against the raw bars on 4 events and it matched exactly.
- **Configs tried by me:** 17 conditions × 2 windows, plus 5 F cells × 4 windows.

**Findings that apply to all claims**
1. **Stale yardstick.** The 80-97% "touch ±0.5 ATR" rates are measured with a 14-day ATR on a day that is already unusually busy. If the threshold is 0.5 × max(ATR, today's range so far) instead, the rates drop to 27-66% against bases of about 31-50%.
   - F02 (shock hour) and L1b (11:00 triple) go negative: 29.4% vs 30.9% and 27.2% vs 30.9%.
   - The afternoon range is actually smaller than usual relative to the morning range (about 0.5-0.86 vs a base of 0.80-1.31).
2. **The straddle gains assume implied volatility does not reprice.** Using the same chooser-cube curve with volatility scaled by k:
   - At 1.5× volatility the best triples keep about +9% of premium, and the other claims fall to about -3% to +6%.
   - At 2× they are about 0 or negative.
   - The "+18-30% of premium" figures should not be quoted as a trade.
3. **Layering adds almost nothing over one reading.** "Range so far ≥ 1.5 ATR" on its own hits 92.8% on 2024-26 (n 5,338) and 93.0% on T2. The stacks add at most about 4.5 points on top of it.
4. **Lane A's size mechanism came after the data.** Lane A pre-registered direction only. The "touch either way" reading came from a later diagnostic (diag_touch.py). Volatility clustering is a well-known effect.
5. **Survivorship.** The 2024-26 universe is today's lab list, so delisted names are missing. This matters little for range outcomes.

**Verdicts with my 2024-26 hit / n (T2 in brackets)**

Lane A — all WEAKENED: the hit rates replicate, but they shrink under the stale-yardstick test, have no payoff and the size reading came after the data.

| Claim | 2024-26 hit / n | T2 | Note |
|---|---|---|---|
| F22_F03_1_9+rvol | 0.892 / 2,562 | 0.907 | The trigger is an UP move of 1-9 ATR, not "moved" either way. Lift after the stale-yardstick test is about +5 points. |
| F02_1100_-9_-1 | 0.819 / 1,090 | 0.826 | Stale-yardstick lift is negative. |
| F20_1100_ext_dn | 0.808 / 2,739 | 0.798 | Decays within 2024-26: 86% → 76% → 76%. |
| F12_1030_rv3_up | 0.789 / 4,909 | 0.812 | Up-first 0.42 vs down-first 0.37 (base 0.21 each), so its up-first "RELIABLE" is a size effect. |

Lane D:
- **D23_spyrng_hi_stk_wider — CONFIRMED.** 0.548 vs 0.476, n 103,497. The honest unit is days: 152 days, day t 4.2 (T2 0.593, 93 days). Extra range is only +0.07 ATR, not the +0.12 claimed.
- **D23_spyrng_lo_stk_narrower — CONFIRMED.** 0.591 vs 0.525, 158 days, t 4.9 (T2 0.545). Small effect.
- **D23_disp_hi_stk_wider — WEAKENED.** 0.562, 149 days (T2 0.612). Overlaps the stock's own size reading, and nothing shows it adds to it.

Lane F, positive-lift claims — REFUTED: rng_atr D10, rvol D10, mom30_a D1, vwap_a D1, day_a D1, gap_a D10, k 30-60, the rvol & mom30 stack, M1-logistic and M2-gbm.
- The share of resolved trades that hit +1R first equals the setup's own base in every window. The lane's own dir1R and win verdicts are NOISE for every cell.
- On T3, -1R first is more common than +1R first. Only 2024-26 tilts positive.
- Payoff after LR8 is negative on T3, T2 and LIVE. On 2024-26 it is about 0 and negative without the best day.
- My re-count matched, for example rng_atr D10: 2024-26 hit 0.506 / n 39,310; T2 0.457; LIVE 0.358 vs base 0.267, with R -0.28.

Lane F, fewer-touch claims — WEAKENED: rng_atr D1, rvol D1, the late quiet stack and atrp D10.
- These are true but mechanical: quiet names simply travel less.
- atrp D10's claim of "better final R in all four windows" does not hold up. T2 lift is +0.010, with 19 setups better and 22 worse. Absolute R is negative on T3, T2 and LIVE.
- In T2, the 5,009 high-ATR signals (my count, before any universe filter) average about -0.42R.

Layers:
- **L4 count 4+ — REFUTED.** T3 direction share is 43% (-1R first 0.526 vs +1R 0.401); LIVE z is 0.68; the win verdict is NOISE.
- **L1_busy count 4+ — WEAKENED.** 0.903 / 7,193 (T2 0.918). It is mostly the single range reading.
- **L1_busy GAPBIG+RNGWIDE+SPYRNG_HI — WEAKENED.** 0.973 / 1,218 over 141 days (T2 0.981 / 263 over 73 days).
- **L1_busy RVOL15+GAPBIG+RNGWIDE — WEAKENED.** 0.964 / 2,701 (T2 0.968).
- **L1b SHOCKHR+EXT+RVOL15 — WEAKENED.** 0.905 / 666 (T2 0.937). It is entirely the stale-ATR effect.
- **L1_logit top10 — WEAKENED.** I did not re-fit it. Its 75% top decile is below the single range reading's 92.8%.
- **L1_quiet SPYRNG_LO+RNGQUIET+RVOLLO — CONFIRMED.** 0.961 vs 0.891, n 20,959 (T2 0.953 vs 0.891), stable in all three 2024-26 sub-windows (96.5 / 95.4 / 97.8). It is a small lift that reads as "don't buy premium"; premium selling was not modelled.

**Bottom line:** the 80-97% "will move ±0.5 ATR" rates are real counts. But they mostly say that a stock already moving more than its 14-day ATR suggests keeps moving. Option prices would usually already reflect that, through higher implied volatility. No claim gives a direction or signal-quality edge that pays after costs.

Files are in /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/wt_skeptic/research/swarm_1207/skeptic/, pushed to claude/charming-mccarthy-i3rhhr in commit 6b95582e0a:
- verdicts.json
- code/build.py
- code/analyze.py
- code/fcheck.py
- code/mkv.py

I deleted the large snapshot files; scratch is now 116 KB.


---

## Lane report: A_intraday

**I found no pattern that predicts direction.** Lane A tested 1,732 ways of reading the intraday price path, and not one predicted which way a stock goes next (rest of day, next hour or next day) better than chance once 2021-22 was used to pick the patterns. What did hold up very strongly is **how much** a stock will move: a stock that has already moved a lot or traded heavily early keeps moving a lot. That is a size reading, not a direction call.

Educational only - not financial advice. All numbers come from the 2-year backtest history (2021-22 to find the patterns, 2023-24 to confirm, 2024-26 to check), not Live.

## What I tested
- **Setup:** 21 families of price-path triggers plus a layering family.
  - The pre-registered list (PREREG.md) went up before any scoring.
  - In total: 206 triggers × (up or down) × 4 outcomes, plus 84 layered combinations = **1,732 configurations**.
  - With that many tries, a pattern needs a strength score (z) of at least 3.86 on 2021-22 before it counts.
- **Families:**
  - % and ATR moves in a given hour (including your shape: "falls 0.5-1% between 10:00 and 11:00").
  - Opening-range breaks and failed breaks.
  - VWAP stretched, reclaimed or lost.
  - When the day's high or low was set.
  - Trend-day signatures.
  - Gap-fill progress.
  - Midday reversals.
  - Late-day momentum.
  - Relative strength vs SPY.
  - Early volume surges.
  - NR7 breakouts.
  - Prior-day high/low tests.
  - Round-number prices.
  - Steady one-way pushes.
  - Multi-day turns.
  - Breadth divergence.
  - Index ETFs.
  - Exhaustion.
  - Your 10-11 drop with 6 layers on top.

## Direction: nothing passed
- 0 of the 1,248 direction configs cleared the bar on 2021-22. Their scores are spread exactly like coin flips; the best was 3.36.
- The nearest misses were small and lose money after costs. One example: a stock gaps down 1%+ and is still below its open at 10:00; it is lower again by 11:00 53.5% of the time vs 49.9% normally.
- **Your example:** "fell 0.5-1% between 10:00 and 11:00 → higher by the close" happens 49.8% (2021-22), 52.6% (2023-24) and 50.7% (2024-26) of the time. That is a coin flip.
  - Adding "still above VWAP", "market up", "market down", "heavy volume" or "20-day up-trend" did not change it beyond noise.

## The 164 "passes" are size, not direction
- 205 configs passed 2021-22. All of them use the "touches +0.5 ATR before -0.5 ATR" outcome, and the harness labelled 144 RELIABLE.
- I checked whether that outcome was really about direction:
  - The touch-either-way rate is what goes up.
  - Given that a stock did touch one side, the chance it was the up side is no better than normal for **0 of 163** triggers on both later windows.
  - So I relabelled them SIZE_ONLY in library.jsonl.
  - Trading them as stock trades pays about 0R or worse after costs.

## Size: strong and stable (your "8 of 9" exists, but for size)
- 122 of the 163 triggers pass a size test on all three windows. The best ones, with 2024-26 as the headline number:

| Trigger | Touches ±0.5 ATR by the close (2024-26) | Normally | 2023-24 | Count (2024-26) |
|---|---|---|---|---|
| Moved ≥ 1 ATR from the open by 10:00 on heavy volume | 88.6% | 49.3% | 89.9% | 3,425 |
| Fell ≥ 1 ATR between 10:00 and 11:00 | 80.9% | 32.6% | 82.4% | 1,688 |
| ≥ 2 ATR below the prior close at 11:00 | 80.9% | 32.6% | 78.3% | 3,451 |
| Volume ≥ 3x normal by 10:30 | about 76% | about 40% | about 79% | 6,990 |

- In the first row, the average move from 10:00 to the close is 0.70 ATR vs 0.36 ATR normally.
- **Which way is still 50/50 in every row.**

## Options
- **Calls and puts:** there is no directional edge.
- **Straddles:** a rough same-day straddle estimate from the options chooser data looks positive on these size triggers: +6% to +19% of premium vs -3% to -6% normally.
  - This is **optimistic**: the chooser data does not include the higher option prices (implied volatility) these stocks carry on such days.
  - It needs a real option-price check before anyone trusts it.

## How this could still help
- Size readings could judge MCF signals: wider targets and stops when the name is "hot", or skip trades where the expected move is too small to cover costs.
- They could also feed a non-directional options scanner.
- Direction will have to come from information outside the price path, such as earnings surprises, news or flows. That is the work of other lanes.

## Files (research/swarm_1207/A_intraday)
- PREREG.md
- families.py
- run_a.py
- library.jsonl: 1,731 rows; one row with fewer than 30 events is summarised in small_n.json.
- diag_touch.py and diag_touch.json: the post-hoc check of direction vs size.
- diag_straddle.py and diag_straddle.json
- results.json

The post-hoc diagnostics are labelled as such and were not used to select anything.

---

## Lane report: B_swing

## SWARM_1207 lane B: swing patterns (next 1-3 days)

*Educational only - not financial advice. These are history backtest numbers, not Live.*

**What I tried**

- **Pre-registration:** the family list (PREREG.md) was pushed before any scoring.
- **Count:** 816 patterns across 21 families. Each family's triggers were scored for a higher or lower close 1, 2 and 3 sessions later.
- **Families:**
  - losing / winning streaks;
  - dips in a 1-year uptrend;
  - 52-week highs and lows;
  - big gap days and day 2;
  - close location in the day's range;
  - volume climax days;
  - distance from the 20/50/200-day average;
  - RSI(2) and RSI(14) extremes with a trend filter;
  - weekly reversal;
  - quiet days after a big move;
  - relative-strength rank changes;
  - turn of the month;
  - FOMC;
  - the owner's earnings bounce, plus earnings-beat drift;
  - FINRA short volume;
  - a stock moving against the market;
  - NR7 / inside days in a trend;
  - VIX-spike oversold;
  - rejected gaps;
  - strong or weak into 15:00;
  - 21 stacked pairs built from the best T3 member of each family.
- **Method:**
  - Patterns were mined on 2021-22 (T3), checked on 2023-24 (T2), then checked on 2024-26.
  - The locked block (2024-11-01..2025-02-28) was never touched.
  - Costs are always in, and the deflated bar is z 3.66.

**Result: 0 RELIABLE, 0 PROMISING, 816 NOISE.**

**Near misses (none qualifies)**

- **Rank-drop short** (a stock's 20-day return rank falls 0.4-0.6+ in 5 sessions, short for 3 days).
  - It cleared T3 (z 5.4) and had a significant z on T2 (2.7), but the T2 lift was only 2.5 points, below the 5-point bar.
  - On 2024-26 it hit 49.8% against a 47.7% base (z 1.3).
  - It pays nothing after costs (about -0.03R), and 7-DTE puts lose about 10% of premium.
- **VIX-spike buys** (VIX up 25%+ and the stock down 1-2 ATR, buy for the next day).
  - They hit 78-84% in 2021-22, but on only 4 days.
  - They collapsed to 39-42% on T2 and 35-45% on 2024-26.
  - This is the "8 of 9 by luck" trap in its purest form.
- **Owner's earnings bounce** (down 5%+ after the report, EPS beat, 3 of the last 4 beats, up over 1 year, held 3 days).
  - 2024-26: hit 55.7% vs a 52.2% base, n=479, not significant.
  - T2: 49.7% vs 53.3%.
  - None of the 99 earnings versions beats a coin flip by a reliable margin.

**Patterns that paid but don't pass**

These 8 are a watch list, not a verdict. I picked them by looking at all three windows, so this is not an out-of-sample result. They beat simply holding every stock by at least +0.05R after costs in every window, but they fail the same-day comparison. Their edge is mostly timing: they fire after broad market sell-offs that then bounce.

| Pattern | 2024-26 hit vs base | 2024-26 payoff | Blind hold |
|---|---|---|---|
| 5+ down closes while above the 200-day average, hold 3 days | 57.2% vs 52.2% | +0.17R | +0.05R |
| RSI(2) <= 5 in an uptrend, hold 3 days | 57.8% vs 52.2% | +0.19R | +0.05R |
| Gap up 1+ ATR that closes in the top half, hold 3 days | 55.9% vs 52.2% | +0.15R | +0.05R |

Hit rates are only 55-60%, and the latest 2026 slice (X_LIVE) is weaker. For example, the RSI(2) pattern hit 48% there.

**Plain takeaway**

- The classic swing rules we tested (streaks, RSI, dips, gaps, 52-week levels, earnings, calendar, short volume) do not reliably pick the right stock for the next 1-3 days.
- Their high hit rates come from luck or from the market's direction, and no "8 out of 9" pattern exists in this lane.
- What does persist is market-level mean reversion after broad sell-offs. That is a question about market timing, not stock picking, and might be worth a dedicated market-level study.
- Harness note: the T3 pass should also require at least 30 distinct days.

---

## Lane report: C_earnings

MCF swarm lane C: earnings patterns. Educational only, not financial advice. Research only.

**Bottom line:** I tested 740 pre-registered earnings patterns, including the owner's post-earnings bounce scanner. None held up out of sample: 0 RELIABLE, 0 PROMISING, 740 NOISE. No earnings pattern comes close to "8 out of 9"; the best results were about 54-61%, against same-day bases of about 50-53%.

## What was tried
- **Pre-registration:** `research/swarm_1207/C_earnings/PREREG.md`, pushed before any scoring. It lists 20 families and 740 patterns.
- **Bar:** the deflated T3 bar was z 3.64.
- **Data:**
  - Report dates and EPS surprises come from earnings_yf: 1,018 names, with real beat/miss data.
  - Daily bars are the Alpaca SIP split-adjusted bars that lane B had already fetched. The locked block was never requested.
  - This gives about 7,200 reports in T3, 6,500 in T2 and 7,400 in 2024-26. That is roughly 2.6x the report names in the bench_cache panel.
- **Timing:** decisions are made at or after the first full session that trades on the news.
- **Comparison:** each pattern is compared with all stocks on the same day.

The 20 families:
- **C01 – the owner's scanner:**
  - Trigger: a drop of 3, 5, 8 or 12% from the pre-report close, either on the react day or at the first close within 3 sessions.
  - Context layers: beat now; at least 3 of the prior 4 reports beat; 1-year return above zero; a week band; heavy volume; and a price-only proxy.
  - Bounce measured over 1, 2, 3 and 5 sessions.
- **C02–C20:**
  - post-earnings drift by surprise and by reaction size;
  - gap-and-go vs gap-fade on report day;
  - pre-report run-up;
  - day-2 continuation;
  - reaction vs the market;
  - peer sympathy (stocks that usually move with the reporter);
  - first-hour reversal;
  - actual move vs the name's typical report move;
  - beat-but-dropped / missed-but-rose;
  - beat streaks;
  - short-volume squeeze;
  - where the react day closed in its range;
  - breakout to a 52-week high;
  - week-after drift;
  - day-2 open;
  - reaction volume;
  - a control with no report;
  - stacked layers.

## Results
**The owner's scanner (C01, C20).**
- Bounce hit rates were 48-56% against same-day bases of 51-54%. The day-matched lift was about 0 on all three windows.
- The full-context version (beat, at least 3 of the prior 4 beats, 1-year uptrend, drop of at least 5%, first close within 3 sessions, 3-day hold) on 2024-26: **54.3% vs a 52.2% base**, z -0.35, n 556.
  - It pays +0.13R per trade after costs in 2024-26, but -0.03R in T3 and -0.01R in T2.
  - The 2024-26 gain is the bull market, not the pattern.
  - When the bounce comes it averages about +0.94 ATR; when it fails, about -0.78 ATR.
- Adding the owner's extra conditions never raised the bounce rate.
- The full stack of three more confirmations happened only 2-10 times per window, too few to judge.

**A drop without a report behaves the same (C19).** 2024-26: 53.6% vs 52.2%, z -0.46. Being an earnings drop does not predict a bounce by itself.

**The data leans the other way.**
- After a post-report drop the stock tends to keep lagging for about 2 days (classic post-earnings drift).
- 13 patterns had z of -1 or lower in all three windows, against about 2.4 expected by chance.
- The edge is only 2-4 hit-rate points, below the bar, and it was not pre-registered as a short. It is an observation, not a setup.

**Weak watch item (fails the T3 bar).** An earnings jump of at least 3 ATR that closes at a 52-week high was up the next day:

| window | hit | same-day base | z |
|---|---|---|---|
| T3 | 61.7% | 50.3% | 1.7 |
| T2 | 60.9% | 52.0% | 2.4 |
| 2024-26 | 54.3% | 50.9% | 2.1 |

It pays only +0.03R per trade in 2024-26, and one day carries 48% of its total. Not tradable as it stands.

**Options angle.**
- The report-day move is bigger than the name's typical report move only 44-57% of the time.
- A name's past report moves predict its next one weakly (correlation about 0.2).
- After a report, the next day's move clears the 3-DTE 0.50-delta break-even (0.23 ATR) 74-78% of the time, against 68-71% on normal days. That counts a move in either direction, so a buyer still has to get the direction right, and the direction tests above found no edge.

## What failed, and why it matters
Every directional earnings idea fell into the same 50-60% hit band that chance produces across 740 tries.

The owner's scanner idea is sensible, but the price data cannot separate "the market just reacted randomly" drops from real bad news. The "no major news" filter could be the missing piece, but it can only be tested from 2026-04-29.

Next steps that could still help:
- Score the scanner forward with the news filter once enough events since 2026-04-29 build up. This must be judged as a new pre-registered test.
- Treat earnings as a SIZE signal (how big the move will be) rather than a direction signal. That matches the swarm finding that size readings work and direction readings do not.

## Files (research/swarm_1207/C_earnings/)
- `PREREG.md`
- `library.jsonl` (740 rows; rows with n < 30 are summarised)
- `summary.json`
- `consistency.json`
- `options_desc.json`
- scripts: `build_panel.py`, `score.py`, `summarize.py`, `options_desc.py`

Data source label: 2-year backtest-type history, never Live. No rule or config changes were made.

---

## Lane report: D_context

SWARM_1207 lane D: market context and cross-asset signals. Educational only, not financial advice.

**What was tried**
- 1,180 pre-registered configs in two rounds; registrations pushed before each round was scored (PREREG.md).
- Round 1: 21 market-context families, 184 triggers, each scored long and short at 3 horizons (1,104 configs).
  - Intraday triggers: rest of day, next 60 min, next-day close.
  - Daily-close triggers: 1, 2 and 3 days ahead.
  - The families were: SPY first 30 min, QQQ vs SPY, breadth extremes, breadth divergence, sector laggard catch-up, semis lead, TLT/rates, oil (XLE), gold risk-off, beta x market, day of week, turn of month, opex/triple witching, holidays, prior trend + gap, volatility regime, SPY at a 20-day extreme, dispersion, Monday after a big Friday, relative strength vs the tape, and late-day index state.
- 30 stacking (layer) configs.
- 6 SIZE positive controls.
- Round 2: 40 configs asking whether market context predicts how much stocks move.
- Method:
  - Mined on 2021-22 (T3) only. Deflated bar 3.75-3.76.
  - Survivors confirmed on 2023-mid 2024 (T2), then on 2024-26 (X, locked block excluded).
  - First decision at 10:00 (after the 09:50 anchor). LR8 costs, 1-ATR stop.
  - Market-wide triggers are scored on SPY/QQQ/IWM, or on all stocks, with a day-clustered z against the slot base rate.

**Direction: nothing survived**
- 0 of 1,104 direction configs, and 0 of 30 layered configs, passed the T3 bar. The best T3 z was 3.67, about what pure luck produces from roughly 1,100 tries.
- The best-looking T3 patterns fell apart on T2. One example:
  - "SPY well above VWAP at 15:00 -> closes higher" hit 67% in 2021-22.
  - It hit 48% in 2023-24 and 48% in 2024-26.
- A few near-misses agreed with 2024-26 but not with T2. These are worth a fresh, pre-registered look at most, and none is a pattern:
  - semis lagging SMH catch up (54% vs 50%);
  - opex-week weakness next day;
  - 11:00 breadth collapse -> down rest of day (75% vs 46%, but only 17 days).
- No high-confidence ("8 of 9") direction pattern exists in this lane.

**Size: what is real**
- The positive control worked, so the harness is being used correctly. All 6 SIZE controls were RELIABLE. For example, relative volume >= 2 at 10:00 -> wider rest of day 71% vs 45% base in 2024-26.

| Pattern | Trigger at 10:00 | 2024-26 hit vs base | Extra range | n (2024-26) | T2 hit vs base |
|---|---|---|---|---|---|
| RELIABLE: busy SPY morning -> stocks move more | SPY range in its top third | 53% vs 45% (z 5.2) | +0.12 ATR | 175k | 59% vs 50% |
| RELIABLE: quiet SPY morning -> stocks move less | SPY range in its bottom third | 61% vs 55% (z 4.3) | - | 184k | 56% vs 50% |
| RELIABLE: high dispersion -> stocks move more | moves from the open widely spread (top 15% of days) | 59% vs 45% (z 7.8) | +0.16 ATR | - | 64% vs 50% |
| PROMISING: low dispersion -> stocks move less | moves from the open tightly bunched (bottom 15%) | 80% vs 55% (z 9.3) | - | - (37 days) | 75% vs 50% |

- The high-dispersion pattern overlaps "the average stock had a big morning".
- The low-dispersion pattern is only PROMISING because T2 had 27 such days, below the 30-day gate. It is not high-confidence because T2 and 2024-26 differ by 6 points, more than the 5 allowed.
- What did not predict range (in each stock's own ATR): volatility regime, weekday, holidays, opex, turn of month, big SPY gaps, big prior days.

**What it pays**
- The size patterns pick no direction, so there is no stock-R figure.
- For options they argue for structure: long straddles or long premium on busy or high-dispersion mornings, and staying out of long premium or selling it on quiet ones.
- The edges are modest, about +0.1 to +0.16 ATR of extra range on average. No option P/L was computed for range outcomes.

**Takeaway for MCF**
- Market and cross-asset context tells us how big the rest of the day will be, not which way it goes. This confirms the weekend result (direction 0/34, SIZE passes).
- The realistic uses are sizing, choosing between straddle and directional structures, and filtering MCF signals by expected range. Scoring signal direction this way is not supported.
- A sensible next pre-registered test: does SPY range or dispersion add range information beyond the stock's own morning range and relative volume?

**Data gaps**
- No USO before 2024, so oil = XLE. No VIX (proxy = SPY ATR). No macro calendar. No news before 2026-04.
- Sector map is correlation-based and taken from another window.
- Calendar families are too thin to reach the gates at index level.
- The breadth-divergence thresholds almost never triggered (0-2 days); reported as untestable, not retuned.

**Files**
- Library: research/swarm_1207/D_context/library.jsonl (1,180 lines, 2 MB).
- Also: PREREG.md, results.json, nearmiss.json, and the code (features.py, families.py, run_d.py, run_d2.py, nearmiss.py).
- Commit 8353c8091b on claude/charming-mccarthy-i3rhhr. Scratch parquets deleted.

---

## Lane report: F_signal (MCF signal likelihood)

# SWARM_1207 lane F: MCF signal likelihood

*Educational only, not financial advice. Research only: no live filter, config, ledger or assignment change (STOP2).*

## The question
When an MCF setup fires, can conditions known at that moment tell us how likely the signal is to win? If we build a likelihood score, is it calibrated, and does trading only its top bucket pay after costs?

## What was tried
**Signals**
- Every walked trade of the 58 roster setups from the round-5 bench engine:
  - T3 (2021-22): 109,679 signals, used for mining.
  - T2 (2023 to 2024-09): 67,200 signals, used for confirming.
  - 2024-26 bench replay: 240,999 signals, locked block excluded, used for checking.
- Plus 33,886 live paper trades (10-06..12-03) as an extra check.
- One feature function computed every condition from 1-minute bars that start before the signal minute, so bench and live features are identical.

**Outcomes**
- hit1R: the trade touches +1R before -1R by 15:55.
- win: final R after LR8 costs > 0.
- dir1R (added in addendum 1): +1R first, among signals that touched one side first.
- Base rates are setup-matched, so every lift is a within-setup lift.

**What was scored**
- 21 families, 3 scopes (all / long / short), 7 cells each.
- Layered pairs of the top 10 cells, plus a count of stacked conditions.
- Two likelihood models fit on T3 only: logistic and gradient boosting.
- Total: 1,671 configs. Deflated bar z = 3.85. Both pre-registrations were pushed before scoring.

## Results
### What passed
- **46 RELIABLE and 35 PROMISING patterns, all on hit1R.** None passed on win, and none on dir1R.
- Every pass is a volatility reading. Signals in busy, stretched, wide-range states reach +1R first more often:
  - volume above 2x normal;
  - range so far above 1.5 ATR;
  - a fast move against the trade in the last 30 min;
  - more than 0.5 ATR from VWAP.
- The catch: those same signals also reach -1R first more often. Quiet states mostly end with neither side touched.
- When we isolate direction (dir1R), nothing holds.
- Best 2024-26 hit rate: about 51-53% vs a 39-42% base. The best stack (busy volume + fast counter-move) hits 53.3% vs 38.9%, with T2 at 46.3%.
- **No pattern is anywhere near 80%.**

### What the passing patterns pay
After LR8 costs, with the setup's own exits:
- **T3 and T2:** negative in every top cell, roughly -0.05 to -0.20R.
- **Live:** negative, -0.14 to -0.35R.
- **2024-26:** small positives (+0.01 to +0.09R), but each turns negative once its best day is removed.
- **Options:** the chooser view (0.50 delta, same day) looks slightly positive only on 2024-26, at about +2 to +9% of premium.

### Likelihood score
- **Ranking:** it does sort signals, with AUC 0.62 on T2, 0.61 on 2024-26 and 0.64 on live.
- **Calibration:**
  - Calibrated on the bench (predicted 0.36 vs actual 0.35-0.36).
  - Live over-predicts by about 10 points (0.40 predicted vs 0.30 actual).
  - The top decile predicts about 0.56 and wins 0.43-0.53. A predicted 70% never occurs.
- **Top bucket after costs:** not positive.
  - Logistic top 10%: T2 -0.137R, 2024-26 +0.037R (-0.015 without its best day), live -0.225R.
  - On T2 and live, average R falls as the predicted hit rate rises.
- **Per setup** (top 20%): improve / worse is 21/30 on T2, 26/31 on 2024-26 and 49/76 live, so a filter would hurt more setups than it helps.

### One thing worth keeping
- Very high-ATR names (ATR at least 10% of price) beat their own setup's average R in all four windows, by +0.01 to +0.05R.
- 44 of 57 setups improve on 2024-26, and 65 of 100 live.
- This mirrors the pockets_1205 finding that ATR% under 2% is worst. It is report-only remedy information, and absolute R is still negative.

## What failed
- Final-R win: 0 passes out of 557.
- Direction given a touch (dir1R): 0 passes out of 557.
- Crowding (signals already today), the setup's last-5-session form, the symbol's earlier signals, SPY / sector / relative strength, price, ADV and prior day: none carried to payoff.

## Bottom line
- At signal time, MCF can predict fairly reliably how much a signal will move. That repeats the earlier waves' finding that SIZE readings work.
- It cannot predict which way the signal will go, or whether it pays after costs.
- A likelihood score built on these readings ranks movement, not profit. It should not feed the signal process as a win filter.
- It could inform sizing or the choice of option expiry (bigger expected movement), which would need its own pre-registration.

Files:
- research/swarm_1207/F_signal/ (PREREG.md, PREREG_ADD1.md, library.jsonl, summary.json, lr_coef.json, code/).
- Signal tables: /tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/swarm/F_signal/sig_*.parquet.

---

## Layers

## Layers lane: what happens when the pieces line up (SWARM_1207)

**Bottom line:** stacking works very well for **how far** a stock will move. It does not help with **which way** it will move. All direction stacks and models failed out of sample. Educational only, not financial advice.

**Scale:** 313 stacks pre-registered (bar 3.39). Results: 187 RELIABLE, 21 PROMISING, 105 NOISE. All 187 RELIABLE are size or travel readings; none of the 48 direction stacks, votes or models passed.

### Calibration: count of 'busy' readings at 10:00 -> touches +/-0.5 ATR by 15:55

| aligned | 2024-26 hit | n | T2 hit | mean abs move (ATR) |
|---|---|---|---|---|
| 0 | 41.6% | 247,411 | 46.1% | 0.32 |
| 1 | 51.3% | 170,789 | 56.4% | 0.37 |
| 2 | 60.3% | 71,117 | 66.1% | 0.41 |
| 3 | 72.3% | 18,134 | 81.1% | 0.49 |
| 4+ | 90.8% | 8,506 | 92.2% | 0.70 |

- The unconditional rate is 49.3%.
- Quiet stacks work the same way in reverse: with 3 or more quiet readings, the stock stays inside +/-0.5 ATR 70% of the time (base 51%).
- The 11:00 shock stack (big last hour, >= 2 ATR from the prior close, heavy volume) touches +/-0.5 ATR 90.0% of the time vs a 32.6% base.

### Best stacks (all about size, 2024-26 headline)

| stack | hit | n | days | T2 hit |
|---|---|---|---|---|
| gap >= 0.84 ATR + range >= 1.5 ATR + busy SPY morning | 96.3% | 1,568 | 143 | 97.7% |
| volume >= 1.5x + gap >= 0.84 ATR + range >= 1.5 ATR | 95.8% | 3,463 | 413 | 97.0% |

- Each costs about 3-4x fewer events per added condition.
- 92 stacks meet the '8 of 9' high-confidence rule, all of them about size.

### Direction
- Net-vote buckets sit at 48-51%.
- The logistic direction score is flat to slightly inverted out of sample.
- The gradient-boosting model shows 10% -> 89% across its deciles on T3 but about 50% on T2 and 2024-26. That is the overfitting trap.

### MCF signals
- Market and stock volatility stacks raise how often a signal reaches 1R (4+ aligned: 59.9% vs 40.7% setup-matched).
- They do not raise the win rate.
- After-cost R stays negative on T3, T2 and LIVE.
- Report only, no filter (STOP2).

### Options
- Direction-neutral long premium looks favoured on busy stacks: the rough straddle comes out at +19% to +31% at 2-DTE. This is optimistic because IV repricing is not modelled; check it with real quotes.
- Quiet stacks say don't buy premium.