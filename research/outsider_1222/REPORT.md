Educational only — not financial advice

# Outsider intraday study — REPORT (2026-12-22)

A fresh look at intraday setups from outside sources only: 201 sources scouted, 84 setups built and pre-registered,
backtested on 1-minute bars with costs, checked once on untouched data, then attacked by independent skeptics.

## Bottom line (numbers first)

- **84 setups, 154 configurations, plus a 3,070-configuration condition screen.** 175,710 check-period trades.
- **0 PASS, 2 PROMISING, 76 FAIL, 6 TOO FEW** on the untouched check period (2025-03-03 → 2026-12-21), after costs
  and after fixing 4 bugs the skeptics found (v2). Before the fixes (v1) one setup had passed; it dropped to PROMISING.
- **18 of 84 setups were positive on the check period after costs; none survives multiple-testing control**
  (Benjamini-Hochberg min q = 1.0; best deflated-Sharpe probability 0.07, needs > 0.95).
- **Why they fail:** the median setup earned **+0.5 bp gross per trade** but paid **5.8 bp in costs**. 54% of setups
  were positive before costs (a coin flip), 21% after.
- **Fit results did not predict check results** (Spearman rho −0.16 between fit and check avg return across setups).
- **The one family worth more work: big event gaps** (earnings/news-type gaps ≥ 5% with extreme early volume),
  where moves are 10–30× the cost. Best example s51: +154 bp per trade on 39 check trades, but t = 1.45 and half of
  it from one day.
- **Fastest honest pipeline:** NumPy signals + a Numba trade simulator on a dense symbol×day×minute array:
  0.12 s for 1.65 M bars (14 M bars/s), median 0.06 s per configuration for the whole 159-symbol, 6-year universe;
  identical trades to a hand-written reference loop. vectorbt was 50× slower here and matched only 1,626 of 4,118 trades
  out of the box (different stop handling); backtrader matched 4,115 of 4,118 but was ~2,200× slower (263 s).

## What was done

| Step | Detail |
|---|---|
| Sources | 5 scout tracks (arXiv, SSRN/journals, quant blogs, practitioner/retail, sector/ETF/leading indicators) + a backtesting-tools survey: **201 unique sources** (54 read in full, 109 search-snippet only, 34 blocked, 4 idea-level citations). SOURCES.md. |
| Data | Alpaca SIP 1-min bars, regular hours, split/dividend adjusted, **159 fixed symbols** (52 ETFs: index, sector SPDRs, industry, leveraged/inverse, VXX/UVXY, bonds, commodities, international; 107 liquid/popular stocks). 1.7 GB parquet. **Fit 2021-01-04 → 2024-10-31; check 2025-03-03 → 2026-12-21; 2024-11-01 → 2025-02-28 never downloaded.** 1,410 sessions after dropping 9 half days. |
| Costs | per side 1 bp slippage + half-spread max(½¢, 0.5 bp) (×2 for volatile names), +1 bp on stop exits, +0.25 bp sell fee, short borrow 2 bp per trade (5 bp for leveraged/inverse ETFs, VXX/UVXY, volatile names). Round trip ≈ 3.5 bp (SPY-class) to 15 bp (meme/crypto names). |
| Rules | Decide on closed bars only, enter at the next 1-min bar's open, stop checked first, flat by 15:59. Every setup has a stop; R = stop distance. ≤ 3 configs per setup, chosen on fit only, check scored once. PREREG.md (4 dated addenda, each committed before scoring). |
| Rounds | **1:** 51 setups (time-of-day, ORB, VWAP, gaps, cross-section, lead-lag, breadth, calendar, technical). **2:** 21 setups from the scout results (end-of-day reversal, rest-of-day momentum with a gamma proxy, vol-ETP close, lunch clock, LETF flows, Chan buy-on-gap, IBS, flash-drop rebound…). **3:** 12 "large-move event" setups. **4:** systematic condition screen (gap × relvol × move × VWAP side × SPY trend at 4 times, Bonferroni gate). |
| Skeptics | 4 independent agents: code audit, re-implementation from rule text on raw bars, robustness attack, multiple-testing attack. |

## Top setups ranked by the check-period result after costs (v2)

Ranked by the check-period day-sum t (t of daily P&L), setups with ≥ 30 check trades. "w/o best day" = average
per trade after removing the best day's trades. Up/flat/down = SPY open→close > +0.25% / between / < −0.25%.

| # | Setup | Check trades (days) | Avg net bp | Avg R | Win % | w/o best day bp | Best-day share | Day t (mean) | Day-sum t | SPY up / flat / down bp | Configs | Verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | s35 Turn of month (SPY/QQQ/IWM long 09:45–15:55) | 264 (88) | +14.7 | +0.12 | 55 | +12.2 | 18% | 1.89 | 1.89 | +64 / −8 / −52 | 1 | FAIL (fit −1.7 bp) |
| 2 | **s51 Earnings-type gap drift** | 39 (37) | **+154.0** | +0.20 | 62 | +72.0 | 54% | 1.45 | 1.56 | +98 / +293 / +31 | 2 | **PROMISING** |
| 3 | r14 Gap-down velocity short | 119 (62) | +49.0 | +0.08 | 51 | +31.1 | 41% | 0.57 | 1.40 | −93 / −114 / +124 | 2 | FAIL (fit −37 bp) |
| 4 | t06 Big gap-down ETF bounce | 134 (62) | +27.9 | +0.19 | 57 | +15.0 | 52% | 0.64 | 1.30 | +104 / −23 / −74 | 2 | FAIL |
| 5 | s10 15-min ORB with relvol ≥ 2 | 3,947 (441) | +11.7 | +0.01 | 48 | +5.9 | 51% | −0.20 | 1.30 | +29 / −3 / +6 | 2 | FAIL (fit −1.8 bp) |
| 6 | **s37 Pre-holiday long** | 48 (16) | +34.6 | +0.22 | 58 | +13.8 | 63% | 1.28 | 1.28 | +117 / +14 / −58 | 1 | **PROMISING** |
| 7 | r04 Vol-ETP into the close (VXX) | 49 (49) | +23.7 | +0.13 | 57 | +13.7 | 44% | 1.15 | 1.15 | +29 / +153 / −9 | 2 | FAIL (fit −12.6 bp) |
| 8 | r15 Attention gap-up fade | 578 (209) | +30.3 | +0.10 | 56 | +3.2 | 90% | 0.09 | 0.99 | +23 / −7 / +69 | 1 | FAIL |
| 9 | r10b Chan sell-on-gap | 122 (60) | +33.6 | +0.02 | 52 | +14.2 | 61% | −0.13 | 0.97 | −54 / +9 / +119 | 1 | FAIL |
| 10 | r07 Next-morning LETF-close fade | 514 (242) | +10.8 | −0.04 | 32 | +3.3 | 69% | 0.32 | 0.96 | +41 / +8 / −23 | 1 | FAIL |

None reaches a daily-P&L t of 2 on the check period (r09's per-day-mean t of 4.3 is the measurement artifact described below). Several "positive" check results (r14, s10, r04, r15, r10b, r07)
lost money on the fit period, so they flipped sign between periods — that is what noise looks like.

### The two PROMISING setups, honestly

**s51 Earnings-type gap drift** — liquid stock, |gap| ≥ 5%, first-15-min relative volume ≥ 5 (an earnings/news proxy);
at 10:00 trade in the gap direction if price is beyond the 15-min range; stop = other side of the 30-min range; exit 15:55.
- v1 (before bug fixes) it PASSED with the rv ≥ 3 config: 94 trades, +140 bp, t 2.33. The skeptics showed the fit-period
  selection between rv ≥ 3 and rv ≥ 5 hinged on one halted AMC bar; with halt fills removed (v2) the pre-registered rule
  picks rv ≥ 5: 39 trades, +154 bp, t 1.45 → PROMISING.
- Robust to costs (2× and 3× costs still +128–134 bp in v1), to a 1–2 bar entry delay (+122–127 bp), works long and short.
- Fragile: fit evidence is one meme day (AMC 2021-06-02 = 106% of fit profit; fit without AMC −2.8 bp; fit 2024 −87 bp);
  check 2025 strong (t 2.5) but 2026 weak (t 0.9); without the best 3 days t falls to ~1.7 (v1).
- Only ~4 trades a month on 159 names. A full liquid US universe would give an estimated 35–70 a month (skeptic estimate,
  not measured) — that is the obvious next test, on survivorship-free data.

**s37 Pre-holiday long** — SPY/QQQ/IWM 09:45 → 15:55 on the last full session before a market holiday.
- 16 check days, +34.6 bp per trade, but 63% of profit from one day (2026-11-25); 2025 was −2.4 bp; fit +3.7 bp (t 0.3).
  The skeptic's call: noise lifted by one or two strong days. Cheap to watch, not to trade.

## What did not work (plainly)

| Family (setups) | Check setups positive after costs | Median check bp/trade | Median gross bp | Median cost bp | Notes |
|---|---|---|---|---|---|
| Time-of-day & ETF flow (13): first-half-hour→last-half-hour, noise-area breakout, LETF close, rest-of-day momentum, opening drive, lunch clock, last half hour | 1 / 13 | −6.8 | −2.5 | 5.0 | The well-known SPY intraday-momentum effect (Gao et al.) lost in both periods here (check −6.8 bp, day t −4.1); noise-area breakout −7.9 bp (t −3.2); rest-of-day momentum −8.1 bp (t −4.8). |
| Opening range (5): 5/15/30-min ORB, failed-ORB fade | 2 / 5 | −0.1 | 6.6 | 6.5 | Gross edge exists but equals the cost. The 5-min ORB on stocks in play (reported Sharpe 2.8 in its paper): −0.1 bp, t 0.3. |
| Leading indicators, lead-lag, cross-asset (8): VXX risk-off, HYG credit lead, breadth, risk-on pairs, SMH→QQQ, oil→energy, SPY→laggards, safe haven | 1 / 8 | −5.5 | −1.1 | 5.1 | No lead survived; signals fire after the move. |
| Momentum, breakouts, relative strength (6) | 0 / 6 | −13.8 | −7.9 | 6.6 | HOD/LOD breaks, 20-day breakouts, real-relative-strength leaders all lost. |
| Mean reversion, cross-section, closing, pairs (9) | 0 / 9 | −5.0 | +1.8 | 6.1 | End-of-day reversal (academic, ~3 bp/day gross) cannot pay 6–7 bp costs on our large caps: check −5.0 bp, t −6.2. Half-hour periodicity −8.0 bp, t −18.8 (costs on 30-min holds). |
| VWAP, technical, sector rotation, order-flow proxies (15) | 2 / 15 | −4.6 | +0.9 | 5.3 | VWAP flip (QQQ "holy grail"): −3.7 bp per trade; its day-mean t looked +4.3 but its daily P&L t was −3.7 (see warning in FASTEST_BACKTESTING.md). |
| Gaps, events, calendar, volatility ETFs (28) | 12 / 28 | −5.0 | +2.1 | 6.3 | Where the positives live — and still nothing significant. |

**Round 4 condition screen:** 1,535 cells, 3,070 configs; the best fit cell reached t 2.2 (the Bonferroni gate was 4.0);
nothing selected. The 10 best fit cells, checked anyway as an exploratory look, did not carry over (check t −1.0 to +0.7).

**Market map (time of day, hot/cold ETFs, day of week)** — descriptive, gross, `results/map_*.csv`, chart 04:
- Half-hour drifts across all 159 names are ~±1–3 bp and their fit-vs-check correlation is only 0.19. Only 09:30–10:00
  (+1.0 / +2.9 bp) and 10:00–10:30 (−1.2 / −1.2 bp) kept their sign — both far below a 4 bp round trip.
- "Always hot/cold" ETFs did not exist: open→close drift by symbol correlated −0.02 between periods; trend-vs-revert
  (variance ratio) −0.17. Leveraged/vol ETFs looked "cold" in 2021–24 (UVXY −19 bp/day, LABU −28) and turned positive in 2025–26.
- Overnight (prior close → open) averaged +4.4 / +4.6 bp per night in both periods, while the full intraday session was
  ~0 — consistent with the literature that most equity gains come overnight (outside this intraday-only brief).
- Monday open→close was positive for SPY (+9.8 / +10.7 bp) and QQQ (+14.6 / +14.5 bp) in both periods, but with
  t ≈ 1.3–1.9; 0 of 265 ETF×weekday cells had t > 2 in both periods. A lead, not a result.

## What the skeptics found (and what was fixed)

| Finding | Effect | Fix (v2) |
|---|---|---|
| Entry-bar stop fill: if the entry open was already past the stop, the trade booked a fill AT the stop (a free profit) | t10 had 129 such trades (+96 bp each); s18, s48, s45, r07, r12, t09, s16 also hit | exit at the entry open (gross 0) |
| 2025-03-03 "gap" was measured against 2024-10-31 (a 4-month return across the locked block) | s20 had 61 fake trades worth +295 bp each; s14, s47, s24, s23, r15, s10 also hit | no prior close / gap on the first session after the lock |
| Half days kept: after-hours prints in the 13:00–16:00 window looked like regular bars | trades exited at thin after-hours prices on 9 days | 9 half days dropped (volume test) |
| Halted / missing bars were forward-filled, so a setup could "enter" at a price nobody could trade; a missing 09:30 bar leaked the next bar's open | AMC 2024-05-15 halt decided the s51 config choice | no entry on a no-volume bar; a session needs a real 09:30 bar |
| New listings' 20-day volume averages counted pre-listing days as zero (inflated relative volume) | RIVN 2021-11 etc. | 20 real prior sessions required |
| No look-ahead found in the signal code; s51 reproduced 94/94 trades from raw bars by an independent rebuild | — | — |

v1 → v2: 4 verdicts changed (s51 PASS → PROMISING; s42, t08, t09 between FAIL types); 13 setups moved > 5 bp.
`results/v1_vs_v2.csv`, `results/v1_before_bugfix/`.

**Multiple testing (v2):** no setup reaches a check-period daily-P&L t of 2 (best 1.89, s35, which lost on the fit period);
~1.9 setups would reach t ≥ 2 by pure chance; PBO (CSCV, 12,870 splits) = 0.31; deflated Sharpe for s51 = 0.07; BH min q = 1.0.

## Caveats

- **Survivorship:** the 159 names are 2026's liquid names; no delisted stocks. Flatters long stock setups.
- Equal weight per trade; no capacity, position limits, or slippage that grows with size. Spreads are modelled, not
  measured (event-day spreads are wider; the skeptic's +10 bp/side stress cut s51 v1 from 140 to 120 bp).
- 1-min bars cannot see the order of high/low inside a bar; the simulator assumes the stop first (conservative).
- FOMC dates were typed from public calendars (s36, r19); pre-holiday days are inferred from the calendar.

## Recommended next steps

1. **Event gaps on a full, survivorship-free universe** (FirstRate/Norgate-style data, ~1,500–2,000 liquid names) to
   lift s51-type trades from ~4 to an estimated 35–70 a month; pre-register before looking; fetch 1-min bars only for
   event days (cheap: daily bars find the events first).
2. **Measure real spreads on event days** (bbo-1m quotes) before believing any gap result.
3. Forward-track s51 and s37 on paper with a sequential test (mSPRT) instead of more backtests.
4. Drop small-edge intraday families (time-of-day drifts, VWAP flips, lead-lag on ETFs, end-of-day reversal on large
   caps): their gross edge is below a realistic round-trip cost.

## Files

- `SOURCES.md` (201 sources) · `SETUPS.md` + `setups.csv` (84 setups: rules, mechanism, conditions, sources, configs, results)
- `PREREG.md` (round 1 + addenda 2, 3, 4, v2 bug-fix rerun) · `FASTEST_BACKTESTING.md` (survey, benchmarks, pipelines)
- `results/` all_results.csv, summary_*.csv, fit_all_configs_*.csv, screen_*.csv, map_*.csv, bench.csv, overfit.json,
  v1_vs_v2.csv, v1_before_bugfix/ · `code/` (download, panel, engine, setups 1–3, run, screen, marketmap, bench, overfit, build)
- Charts: `charts/01_check_t_all_setups.png`, `charts/02_fit_vs_check.png`, `charts/03_s51_cumulative.png`,
  `charts/04_time_of_day_map.png`
