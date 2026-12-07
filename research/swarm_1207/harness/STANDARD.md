# SWARM_1207 evaluation standard (harness)

Educational only - not financial advice. Research only: no orders, no config / ledger / assignment changes.

## The standard (verbatim from the swarm brief, 2026-12-07)

- **Mine on T3 only. Confirm on T2, then check on 2024-26 (excluding the locked block).**
- **Event definition:** each pattern = (trigger conditions known at decision time t) -> (outcome over a fixed horizon). Horizons:
  - rest of day (t -> 15:55);
  - next 60 min;
  - next day close;
  - 2-day and 3-day close.
  - Plus MFE/MAE in ATR over the horizon (is a +0.5 ATR move reached before a -0.5 ATR one).
- **Point-in-time features only.** No feature may use data after t.
- **For each pattern report, on EACH window:**
  - n events and distinct days;
  - base rate of the outcome in the same universe and time slot (the unconditional rate);
  - conditional hit rate;
  - lift = hit - base;
  - day-clustered t / z;
  - mean and median forward return in ATR and %;
  - best-day share;
  - stock payoff after LR8 costs (mcf.costs) per trade in R, with a 1-ATR stop unless the pattern defines one;
  - an options view: would a 0.50-delta 7-DTE or 2-3-DTE option pay, using the break-even moves in research/options_hold_1206/charts.json (chooser cube) as approximate thresholds.
- **RELIABLE pattern** (all required):
  - T3: z above the deflated bar for the number of patterns that lane tried (expected max of N null z, e.g. sqrt(2 ln N));
  - on T2 AND on 2024-26: same direction; lift >= 5 points; day-clustered z >= 2; n >= 100 events over >= 30 distinct days in each;
  - 2024-26 hit rate is reported as THE headline hit rate, never the mined T3 one;
  - a stated mechanism (why it should work).
- **PROMISING:** passes T3 and one of the two checks. **NOISE:** anything else.
- **HIGH-CONFIDENCE ("8 of 9"-type) claims** only if the 2024-26 hit rate is >= 80% with n >= 100 AND T2 agrees within 5 points.
- **Always show how much a high hit rate pays.** A 90% pattern that makes +0.1 ATR and loses -1.5 ATR when wrong is worthless.
- **Count every pattern / config tried.** Pre-register each lane's family list in research/swarm_1207/<lane>/PREREG.md and push it before scoring.
- **Green-day % / smoothness is never a selection criterion** (rule 26).

## Concrete choices made by the harness (swarmlib.py)

| item | choice |
|---|---|
| Windows | T3 = 2021-01-04..2022-12-30 (bench_cache t3, 465 names); T2 = 2023-01-03..2024-09-13 (bench_cache t2, 472 names); X = 2024-09-16..2026-12-03 (wbt cache_hist, ~1,180 names) minus 2024-11-01..2025-02-28. X carries sub-labels X_FIT (..2025-09-30), X_CHECK (..2026-10-08), X_LIVE (..2026-12-03) in `x_sub_hit`. |
| Locked block | filtered inside every parquet read (pyarrow filter on the timestamp) and asserted absent (`no_locked`) on every panel load; locked-block research-data files are refused by `research_data()`. |
| Segments | a calendar gap > 7 days starts a new segment; rolling stats (ATR, adv20, rvol) and forward outcomes never cross it. X therefore has no ATR for its first ~10 sessions after 2024-09-16 and after 2025-03-03 (warm-up). |
| Bars / time | 1-minute RTH bars, index = bar START (ET). Decision time t (HHMM) = the bars starting before t are known; entry price `px` = close of the bar starting at t-1 min. Snapshots at 10:00, 10:30, 11:00, 12:00, 13:00, 14:00, 15:00. Half days: snapshots after the last bar are dropped. |
| Daily bars | built from the 1-minute RTH bars (o = first open, h/l = extremes, c = last close, v = sum) - one consistent source per window. |
| ATR | ATR14 = simple 14-day mean of true range (min 10 days). `atr` = known at the open (through yesterday); daily panel `atr_c` includes the decision day (known at its close). |
| Horizons | `rod` = px -> close of the 15:54 bar (the 15:55 price); `60` = px -> close of bar t+59 (capped at 15:55); `d1/d2/d3` = px (or the daily close) -> the close 1/2/3 sessions later. MFE/MAE over the same span (multi-day spans include the rest of today and the next days' highs/lows). |
| First touch | `ft05` / `ft10`: +1 if +0.5 / +1 ATR is touched before -0.5 / -1 ATR over the rest of the day, -1 the reverse, 0 neither, 2 both in the same minute (counted as a miss by `touch05`/`touch10`). |
| Base universe | `default_universe`: price >= $5, ATR known, adv20 >= $2M, ATR 0.3-25% of price (drops bad prints); same filter on events and base. Lanes may pass their own `universe_mask` (it is applied to BOTH events and base). |
| Base rate | unconditional hit rate in the base universe at the same time slot(s), weighted by the events' time-of-day mix. |
| Day-clustered z | `z_dm`: per event, hit minus the base rate of the same date and slot (removes "this was just an up day"); averaged per day; t = mean / (sd / sqrt(days)). `lift` (headline) = hit - slot base; `lift_dm` = day-matched lift. The RELIABLE gates use `lift` >= 0.05 and `z_dm` >= 2 (same sign). |
| Deflated bar | `deflated_bar(N)` = max(1.96, sqrt(2 ln N)), N = configs the lane tried (count everything). |
| Stock payoff | enter at px, stop 1 ATR (or lane's), exit at the horizon close; stopped whenever the adverse excursion over the horizon reaches the stop (conservative: no intrabar luck). Costs = LR8 research basis (bench10 add_r arithmetic with the mcf.costs live_model parameters: entry (1c + 1 bp) x time-of-day multiplier from mcf.research.gates; exit 1c + 1 bp, + 2c on a stop; x3 for price < $5 or gap >= 20%; borrow 1.2 bp per short trade-day). Reported: avg R, total, day t, avg w/o best day, avg w/o top 2 days, best-day share, stopped share. |
| Options view | chooser cube (options_hold_1206/charts.json), group A by default (ETF for SPY/QQQ/IWM lanes), 0.50 delta, H = nights held (rod/60 -> 0, d1 -> 1, d2 -> 2, d3 -> 3), expiries 2, 3 and 7 DTE: break-even ATR, share of events clearing it, and the interpolated median after-cost option return (% of premium) over wrong-way 1 ATR / no move / +0.5 / +1 / +2 / +3 ATR. Approximate; labelled. |
| Verdict | `classify`: T3 pass = z_dm >= deflated bar and n >= 100; checks on T2 / X = n >= 100, >= 30 days, same sign, lift >= 0.05, z_dm >= 2. RELIABLE = all three (+ the lane's mechanism), PROMISING = T3 + one check, else NOISE. `high_confidence` = X hit >= 0.80, n >= 100, |X hit - T2 hit| <= 0.05. Headline = X hit. |
| Data sources | every number here is a "2-year backtest"-type history number (docs/GLOSSARY.md), never mixed with Live. |

## Built panels and timings (2026-12-07)

| window | daily rows | snapshot rows | snapshot dates with ATR | build |
|---|---|---|---|---|
| T3 | 228,986 | 1,596,881 | 2021-01-04..2022-12-30 | 327 s |
| T2 | 199,198 | 1,390,284 | 2023-01-03..2024-09-13 | 234 s |
| X | 573,444 | 3,839,294 | 2024-09-30..2024-10-31 and ~2025-03-19..2026-12-03 (457 sessions; ATR warm-up after each segment start) | 637 s |

Panel files ~1.66 GB (zstd). Load one tod of all three windows: ~1.1 s; one `evaluate_all` over 3 windows with
panels preloaded: ~0.5-0.9 s (selftest.py, selftest.jsonl). Both toy patterns score NOISE, as expected.
