Educational only — not financial advice

# KH-03 Analyst C — independent check, nulls, Move Hunt capture, lead-lag (DEV only)

Written 2026-12-28. DEV block 2025-03-31..2026-05-21, 285 sessions. Every number is a **bar study on 2-year history
bars** (survivor-biased tier), not Live trades. Hedged drift is before costs, in basis points (bp); the LR8-strict
cost is shown beside it. Only `*_dev.parquet` tables and DEV / warm-up bar grids were opened: no holdout or
un-suffixed file, no other analyst's report. Alpaca requests: 0. Nothing committed.

**In plain words.**
1. **The primary test does not clear its bar.** After a 3-sigma bitcoin minute the 18 crypto stocks drift **+1.83 bp**
   further in the shock direction over the next 15 minutes, net of bitcoin and the market (753 events, 254 sessions,
   day t **+0.91**; bar 2.52). My own code, built from the minute bars, gives the same number as the builder's table
   (difference 0.002 bp, same 753 events). **Agreement: yes.**
2. **It is not different from ordinary minutes.** Matched quiet minutes drift about the same (placebo excess −0.77 bp,
   day t −0.30), and random minutes in the same sessions give +0.62 bp on average: the real number sits at the 76th
   percentile of that null. After SPY or QQQ shocks the same stocks do nothing (+0.40 / −1.02 bp).
3. **Three registered cells do clear the DEV bar**, all small and fast: the 4-sigma bitcoin shock on the 18 stocks at
   5 minutes (cell 7: +4.75 bp, t +2.70) and 15 minutes (cell 8: +7.68 bp, t +2.67), and the ether shock on the ether
   set at 5 minutes (cell 22: +2.98 bp, t +3.04). Each is above 99% of random-minute draws, but each is smaller
   than the cost of one round trip (about 6 bp for the cheapest names, 12 bp at the median).
4. **Capture:** the registered mover catalogue failed its overlap check (57.7% against 60%), so capture is INFRA. The
   numbers, shown for information only: shocks flag 37% of the big moves in these stocks against 26% for random
   minutes, but a shocked stock is no more likely than a quiet-minute stock to make a top-25 move next (0.28%
   against 0.35%).
5. **Lead-lag:** bitcoin and the stocks move in the same minute (correlation 0.53-0.62). About 10% of the stocks'
   response arrives 1-5 minutes late, against 5% for the 1x bitcoin funds, which cannot lag. That late 5% is real
   (t 4-9) and worth 1-2 bp after a 3-sigma shock.

## 1. Failures and problems first

- **P0 fails on DEV** (t +0.91 against 2.52). It is always scored on the holdout by PREREG; expect a FAIL there.
- **Capture is INFRA** on the registered catalogue. Every capture number below is descriptive, not valid evidence.
- **Placebo coverage is partial and it matters.** 128 of 753 P0 events have no placebo minute. Those 128 carry the
  drift (+9.22 bp, t +1.69, 72 sessions); the 625 with a placebo have +0.01 bp. So the placebo excess is measured
  on the part of the sample where nothing happens. The random-minute null (section 4) covers all 753.
- **The day mean and the per-event average disagree in the 4-sigma cells** (cell 8: +7.68 against +4.51 bp). The first
  shock of a session carries it (+8.50 bp); later shocks in the same session add +0.60 bp per event.
- **The passing cells are below cost.** LR8-strict round trip: 6.1 bp low tier, 16.5 bp high tier, 12.3 bp median row
  (18 stocks); 5.2 / 13.3 / 6.2 bp (ether set). Drift is 3-8 bp before costs. Holdout condition 5 (tradable) is
  unlikely to hold.
- **Convention difference found, not a bug:** on 27 of 16,691 P0-definition rows (0.16%) the follower's exit bar is
  1-2 minutes before the window end; I price the hedge at the follower's exit minute, the builder at the window
  end. Largest single-event difference 1.66 bp (P0), 10.3 bp (one ether event). Cell means move by 0.03 bp at most.
- **Beta grid reading.** PREREG says "last close at or before each grid point". Read as a clock time (the builder's
  reading: the close of the bar starting one minute earlier) my betas match the builder's to 0.0. Read as bar
  stamps, betas differ by 0.035 at the median and P0 becomes +1.87 bp, t +0.94 (exploratory). No conclusion changes.
- **My first random-time sampler could not finish** (one session has 11 shocks that must sit 31 minutes apart). It
  was replaced by an exact gap construction before any null result was read.
- Not edited (not named in my task): REGISTRY's KH-03 why-new line and the missing SC2 line in KNOWLEDGE.

## 2. Minimum detectable effect (filled before any event mean was printed)

- sd of the per-session mean from placebo minutes alone (one placebo minute per event): **32.1 bp**, 241 sessions.
- T = 254 sessions with a P0 event. **MDE = 2.49 x 32.1 / sqrt(254) = 5.0 bp** (80% power, one-sided 5%).
- LR8-strict cost, median P0 row: low tier 6.0 bp, high tier 16.7 bp. MDE < 2 x the low-tier cost: **not underpowered**.
- So a lead big enough to pay the cheapest names' costs would have been seen. What was measured is +1.83 bp.

## 3. Independent re-implementation (own code from `bars/<day>.npz`)

Rebuilt without the builder's module or outcome columns: trailing sigma, shock lists with the refractory rule, the
point-in-time list, two-factor betas, entry at the t + 2 open, the stale guard, exits and hedged drift.

| check | result |
|---|---|
| sigma, 4 series x 285 sessions | identical (relative difference 0.0) |
| shock lists, 6 definitions | identical: 753 / 325 / 479 / 832 / 826 / 843 events, same minute and side |
| point-in-time flag, 7,410 name-sessions | 0 mismatches |
| betas (clock reading) | identical to 0.0 (ETHU has no IBIT beta in my code: it is only in the ether set) |
| valid follower-rows, P0 definition | 16,691 in both; 0 valid in one and not the other; 0 entry minutes differ |
| **P0 mean** | **mine +1.827 bp, builder table +1.825 bp; n 753 = 753; day t +0.91 = +0.91** |
| PREREG tolerance (0.5 bp, 1% of n) | **met** for P0 and for all 24 cells (largest gap in a cell mean 0.03 bp) |

**P0, registered row (IBIT 1-minute |z| >= 3, 18 stocks, 15 minutes from the t + 2 open):** n 753 events, 254
sessions, day mean **+1.83 bp**, day t **+0.91**, avg per event +1.73, w/o best day +1.40, w/o top 2 days +1.12,
best-day share 20% (2025-04-04). Raw carry +1.14 bp (t +0.36); bitcoin's own continuation −1.44 bp (t −0.82).

**All 24 gated cells, my code** (builder's table beside it; DEV bar = day t >= 2.52, > 0 w/o top 2 days, best-day
share < 50%, >= 150 events on >= 60 sessions). "w/o best day" and "w/o top 2" are per-event averages.

| cell | definition | set | h | n | sessions | day mean bp | day t | avg / event | w/o best day | w/o top 2 | best-day share | raw carry | trigger cont. | builder day mean / t | largest event diff bp | DEV bar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | IBIT_1m_K3 | STK | 5 | 753 | 254 | +2.50 | +1.77 | +2.21 | +1.96 | +1.74 | 12% | +1.85 | -0.28 | +2.50 / +1.77 | 0.74 | no |
| 2 | IBIT_1m_K3 | STK | 15 | 753 | 254 | +1.83 | +0.91 | +1.73 | +1.40 | +1.12 | 20% | +1.14 | -1.44 | +1.82 / +0.91 | 1.66 | no |
| 3 | IBIT_1m_K3 | STK | 30 | 753 | 254 | +2.19 | +0.77 | +2.22 | +1.74 | +1.30 | 22% | +0.63 | -2.50 | +2.19 / +0.77 | 0.75 | no |
| 4 | IBIT_1m_K3 | MIN | 5 | 753 | 254 | +2.10 | +1.14 | +2.02 | +1.77 | +1.51 | 13% | +1.56 | -0.28 | +2.10 / +1.14 | 0.00 | no |
| 5 | IBIT_1m_K3 | MIN | 15 | 753 | 254 | +0.88 | +0.35 | +1.04 | +0.50 | +0.13 | 53% | +0.27 | -1.44 | +0.88 / +0.35 | 0.61 | no |
| 6 | IBIT_1m_K3 | MIN | 30 | 753 | 254 | +0.87 | +0.23 | +1.54 | +0.70 | +0.11 | 55% | -0.80 | -2.51 | +0.87 / +0.23 | 0.88 | no |
| 7 | IBIT_1m_K4 | STK | 5 | 325 | 161 | +4.75 | +2.70 | +4.29 | +3.81 | +3.48 | 12% | +4.37 | -0.28 | +4.75 / +2.69 | 0.45 | PASS |
| 8 | IBIT_1m_K4 | STK | 15 | 325 | 161 | +7.68 | +2.67 | +4.51 | +3.81 | +3.12 | 16% | +6.03 | -1.06 | +7.69 / +2.67 | 0.92 | PASS |
| 9 | IBIT_1m_K4 | STK | 30 | 325 | 161 | +9.43 | +2.25 | +5.35 | +4.45 | +3.64 | 18% | +5.95 | -1.29 | +9.44 / +2.25 | 0.69 | no |
| 10 | IBIT_1m_K4 | MIN | 5 | 325 | 161 | +5.18 | +2.18 | +4.94 | +4.43 | +4.05 | 12% | +4.89 | -0.26 | +5.18 / +2.18 | 0.00 | no |
| 11 | IBIT_1m_K4 | MIN | 15 | 325 | 161 | +6.43 | +1.71 | +3.93 | +2.82 | +1.74 | 29% | +4.96 | -1.05 | +6.43 / +1.71 | 0.08 | no |
| 12 | IBIT_1m_K4 | MIN | 30 | 325 | 161 | +7.59 | +1.27 | +4.47 | +2.95 | +1.76 | 35% | +4.29 | -1.28 | +7.59 / +1.27 | 0.76 | no |
| 13 | IBIT_5m_K3 | STK | 5 | 479 | 210 | +1.46 | +0.86 | +0.89 | +0.63 | +0.41 | 30% | +1.23 | -1.03 | +1.46 / +0.86 | 1.28 | no |
| 14 | IBIT_5m_K3 | STK | 15 | 479 | 210 | -0.56 | -0.20 | -1.30 | -1.75 | -2.19 | n/a | +3.79 | +1.24 | -0.56 / -0.20 | 0.70 | no |
| 15 | IBIT_5m_K3 | STK | 30 | 479 | 210 | +1.08 | +0.29 | -0.50 | -1.15 | -1.62 | n/a | +6.21 | +0.57 | +1.08 / +0.29 | 0.72 | no |
| 16 | IBIT_5m_K3 | MIN | 5 | 479 | 210 | +1.04 | +0.49 | +0.46 | +0.11 | -0.22 | 76% | +0.78 | -1.03 | +1.04 / +0.49 | 0.21 | no |
| 17 | IBIT_5m_K3 | MIN | 15 | 479 | 210 | -3.64 | -1.01 | -3.93 | -4.60 | -5.13 | n/a | +0.92 | +1.25 | -3.64 / -1.01 | 0.13 | no |
| 18 | IBIT_5m_K3 | MIN | 30 | 479 | 210 | -1.64 | -0.33 | -2.22 | -3.05 | -3.85 | n/a | +3.74 | +0.57 | -1.63 / -0.33 | 0.76 | no |
| 19 | IBIT_1m_K3 | LEV | 5 | 753 | 254 | +3.60 | +1.70 | +1.58 | +1.27 | +0.97 | 20% | +2.60 | -0.28 | +3.60 / +1.70 | 0.00 | no |
| 20 | IBIT_1m_K3 | LEV | 15 | 753 | 254 | +3.69 | +1.12 | +2.41 | +1.68 | +1.09 | 31% | +1.41 | -1.45 | +3.69 / +1.12 | 3.46 | no |
| 21 | IBIT_1m_K3 | LEV | 30 | 753 | 254 | +5.41 | +1.30 | +1.40 | +0.68 | -0.03 | 51% | +1.22 | -2.51 | +5.41 / +1.30 | 0.28 | no |
| 22 | ETHA_1m_K3 | ETH | 5 | 832 | 262 | +2.98 | +3.04 | +2.25 | +2.11 | +1.98 | 7% | +2.13 | -1.07 | +2.98 / +3.03 | 10.26 | PASS |
| 23 | ETHA_1m_K3 | ETH | 15 | 832 | 262 | +2.80 | +1.70 | +2.05 | +1.74 | +1.51 | 16% | +2.55 | -0.39 | +2.80 / +1.70 | 3.54 | no |
| 24 | ETHA_1m_K3 | ETH | 30 | 832 | 262 | +3.03 | +1.48 | +0.81 | +0.16 | -0.14 | 81% | +0.74 | -1.91 | +3.06 / +1.49 | 5.60 | no |

- **Clear the DEV bar: cells 7, 8 and 22.** Cell 9 (t +2.25) and cell 1 (t +1.77) do not.
- The 5-minute-shock cells (13-18, the ones close to guild SC2) are flat to negative: SC2's "no lead" repeats.
- Miners are not slower than the whole list (cells 4-6 sit below cells 1-3): the "slow leg = miners" prediction fails.
- Bitcoin's own continuation after entry is zero or negative everywhere, so the raw carry is not a bitcoin follow-on.

## 4. Placebo and null rows for P0 (hedged drift, bp, 15 minutes unless said)

| row | n events | sessions | day mean | day t | avg / event | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| D6_ctl_3funds | 752 | 254 | -0.04 | -0.39 | -0.07 | -0.09 | -0.11 | n/a |
| D6_ctl_FBTC_GBTC | 752 | 254 | -0.13 | -1.13 | -0.17 | -0.19 | -0.21 | n/a |
| D6_P0_minus_ctl | 752 | 254 | +1.94 | +0.97 | +1.93 | +1.58 | +1.28 | 19% |
| D6_ctl_h5 | 752 | 254 | -0.05 | -0.44 | -0.06 | -0.10 | -0.12 | n/a |
| D6_ctl_h30 | 751 | 253 | -0.23 | -1.70 | -0.13 | -0.17 | -0.20 | n/a |
| D7_confirmed | 465 | 149 | +3.28 | +1.38 | +1.65 | +1.22 | +0.80 | 27% |
| D7_eligible_all | 472 | 150 | +2.85 | +1.22 | +1.54 | +1.13 | +0.72 | 27% |
| D7_not_eligible | 281 | 104 | +0.35 | +0.10 | +2.06 | +1.16 | +0.38 | 45% |
| D10_SPY_h5 | 826 | 232 | +0.74 | +0.51 | +0.32 | +0.10 | -0.09 | 68% |
| D10_SPY_h15 | 826 | 232 | +0.40 | +0.16 | -1.15 | -1.66 | -1.92 | n/a |
| D10_SPY_h30 | 826 | 232 | +0.35 | +0.11 | -0.51 | -1.07 | -1.48 | n/a |
| D10_SPY_raw15 | 826 | 232 | -2.03 | -0.56 | -1.72 | -2.50 | -2.99 | n/a |
| D10_SPY_builder15 | 826 | 232 | +0.40 | +0.16 | -1.15 | -1.66 | -1.92 | n/a |
| D18_QQQ_h5 | 843 | 244 | +0.92 | +0.62 | +0.22 | +0.03 | -0.15 | 86% |
| D18_QQQ_h15 | 843 | 244 | -1.02 | -0.44 | -0.30 | -0.67 | -1.00 | n/a |
| D18_QQQ_h30 | 843 | 244 | -2.04 | -0.73 | -0.04 | -0.49 | -0.93 | n/a |
| D18_QQQ_raw15 | 843 | 244 | -4.38 | -1.25 | -1.91 | -2.40 | -2.88 | n/a |
| D18_QQQ_builder15 | 843 | 244 | -1.02 | -0.44 | -0.30 | -0.67 | -0.99 | n/a |
| D11_no_spy2 | 380 | 187 | +2.66 | +1.07 | +2.33 | +1.88 | +1.48 | 20% |
| D11_with_spy2 | 373 | 180 | -1.22 | -0.36 | +1.12 | +0.28 | -0.32 | 76% |
| D12_placebo_level | 1601 | 268 | +0.01 | +0.00 | +0.29 | +0.03 | -0.19 | 90% |
| D12_placebo_level_by_parent_session | 1601 | 241 | +0.39 | +0.26 | +0.29 | +0.10 | -0.07 | 66% |
| D12_excess | 625 | 241 | -0.77 | -0.30 | -0.58 | -0.97 | -1.34 | n/a |
| D12_events_with_placebo | 625 | 241 | +0.01 | +0.01 | +0.49 | +0.17 | -0.15 | 65% |
| D12_events_without_placebo | 128 | 72 | +9.22 | +1.69 | +7.81 | +5.90 | +4.48 | 27% |
| D12x_excess_STK_h5 | 625 | 241 | +0.11 | +0.06 | +1.09 | +0.75 | +0.45 | 32% |
| D12x_excess_STK_h30 | 625 | 241 | -1.04 | -0.28 | -0.92 | -1.53 | -2.13 | n/a |
| D12x_excess_MIN_h15 | 625 | 241 | -1.07 | -0.33 | -0.90 | -1.45 | -1.94 | n/a |
| D12x_excess_LEV_h15 | 625 | 241 | -2.52 | -0.60 | -2.75 | -3.87 | -4.66 | n/a |
| D13_G_pos | 740 | 252 | +1.93 | +0.85 | +1.34 | +0.98 | +0.61 | 28% |
| D13_G_nonpos | 705 | 247 | +1.99 | +0.81 | +2.61 | +2.00 | +1.46 | 24% |
| D13_diff | 692 | 245 | -1.50 | -0.65 | -1.98 | -2.40 | -2.78 | n/a |

How to read them:
- **D6 (1x bitcoin funds):** −0.04 bp. The bar-timing floor is zero at a t + 2 entry, so the stocks' +1.83 bp is not a
  bar-stamp artefact. P0 minus control: +1.94 bp, t +0.97.
- **D7 (spot-confirmed):** 465 of 472 eligible events confirmed, 7 not; +3.28 bp, t +1.38. In effect the same sample.
- **D10 / D18 (SPY / QQQ shocks of equal sigma):** +0.40 bp (t +0.16) and −1.02 bp (t −0.44). No drift after market
  shocks, so the little there is after bitcoin shocks is crypto-specific.
- **D11 (no market shock in the minute):** +2.66 bp, t +1.07 on 380 events; with a market shock −1.22 bp.
- **D12 (placebo minutes):** excess **−0.77 bp, t −0.30** on the 625 events that have one. Placebo level +0.01 bp.
  My values against the builder's placebo rows: largest difference 1.0 bp on one minute (the exit convention above).
- **D13 (catch-up):** 62% of rows had under-reacted at the decision (median gap +5.7 bp). They drift +1.93 bp against
  +1.99 bp for the rest (difference −1.50 bp, t −0.65). Fill slope 0.008 (jackknife se 0.068; 0.016 with the gap
  winsorised). **No catch-up:** the gap at the decision is noise, as SC2 and crypto_found said.

**Shuffled-shock-time null (exploratory, 5,000 draws).** Same sessions, same number of minutes per session, at least
31 minutes apart, drawn at random between 09:50 and 15:25.

| null | mean of the null | 5% .. 95% | actual +1.83 bp sits at | actual day t sits at |
|---|---|---|---|---|
| side = sign of bitcoin in the random minute | +0.62 bp | −2.23 .. +3.52 | **76th percentile** | 71st |
| side = the real events' sides, reshuffled | −0.08 bp | −2.87 .. +2.69 | 87th percentile | 84th |
| as the first, but 30 minutes away from any real shock | +0.62 bp | −2.91 .. +4.09 | 72nd percentile | 74th |

**Every DEV minute by the size of the bitcoin move (exploratory; no refractory; n = minutes):**

| bitcoin minute | n minutes | sessions | day mean | day t | avg | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| all with abs z < 2 | 85150 | 285 | +0.55 | +3.81 | +0.55 | +0.51 | +0.49 | 6% |
| abs z 0-1 | 64807 | 285 | +0.38 | +2.43 | +0.37 | +0.34 | +0.31 | 8% |
| abs z 1-2 | 20343 | 285 | +1.04 | +3.40 | +1.12 | +1.05 | +0.99 | 6% |
| abs z 2-3 | 4610 | 283 | +1.74 | +1.95 | +1.67 | +1.53 | +1.41 | 9% |
| abs z 3-4 | 1285 | 242 | +0.95 | +0.50 | -0.17 | -0.53 | -0.76 | n/a |
| abs z 4 or more | 625 | 161 | +7.74 | +3.28 | +4.23 | +2.94 | +2.23 | 33% |

- There is a small standing drift at every minute (+0.55 bp, t +3.81): the stocks finish reacting to bitcoin a
  little late, always. P0's +1.83 bp is that standing effect scaled up, not a separate shock effect.
- Between 3 and 4 sigma the drift is nil (+0.95 bp, t +0.50; avg −0.17). Only the 4-sigma minutes stand out
  (+7.74 bp, t +3.28), which is why the K = 4 cells pass and the K = 3 cells do not.

## 5. The same nulls for the cells that clear the DEV bar (exploratory, post-hoc, counted)

Not registered for these cells on DEV; run so the freeze knows what it is sending to the holdout.

**Cell 7 — IBIT 1-minute |z| >= 4, 18 stocks, 5 minutes**

| row | n events | sessions | day mean | day t | avg / event | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| all | 325 | 161 | +4.75 | +2.70 | +4.29 | +3.81 | +3.48 | 12% |
| up | 170 | 115 | +3.61 | +1.51 | +3.87 | +3.40 | +2.98 | 13% |
| down | 155 | 102 | +6.12 | +1.96 | +4.76 | +3.63 | +3.00 | 24% |
| no_spy2 | 131 | 98 | +1.45 | +0.53 | +2.27 | +1.63 | +1.09 | 29% |
| with_spy2 | 194 | 111 | +6.13 | +2.70 | +5.66 | +4.87 | +4.34 | 15% |
| wo_apr2025 | 303 | 151 | +4.58 | +2.58 | +4.51 | +4.17 | +3.85 | 9% |
| first_event_of_session | 161 | 161 | +5.55 | +2.37 | +5.55 | +5.14 | +4.74 | 8% |
| later_events | 164 | 84 | +4.04 | +1.53 | +3.06 | +2.21 | +1.72 | 29% |
| placebo_level | 993 | 248 | +0.23 | +0.22 | +1.35 | +1.07 | +0.89 | 21% |
| placebo_excess | 311 | 160 | +2.10 | +1.03 | +1.92 | +1.48 | +1.07 | 23% |
| ctl_1x_funds | 325 | 161 | -0.23 | -1.32 | -0.22 | -0.28 | -0.33 | n/a |

Random-minute null: mean +0.28 bp, 95% point +2.72, 99% point +3.80; actual +4.75 bp is at the **99.8th percentile**.
Cost (LR8-strict): low tier 6.1 bp, high tier 16.5 bp, median row 12.3 bp; 44% of rows are in the low tier.

**Cell 8 — the same at 15 minutes**

| row | n events | sessions | day mean | day t | avg / event | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| all | 325 | 161 | +7.68 | +2.67 | +4.51 | +3.81 | +3.12 | 16% |
| up | 170 | 115 | +5.65 | +1.28 | +4.11 | +3.25 | +2.67 | 21% |
| down | 155 | 102 | +7.15 | +1.56 | +4.95 | +3.65 | +2.68 | 28% |
| no_spy2 | 131 | 98 | +6.28 | +1.35 | +5.92 | +4.85 | +3.86 | 19% |
| with_spy2 | 194 | 111 | +6.09 | +1.52 | +3.56 | +2.41 | +1.47 | 33% |
| wo_apr2025 | 303 | 151 | +8.63 | +2.91 | +5.31 | +4.56 | +4.01 | 15% |
| first_event_of_session | 161 | 161 | +8.50 | +2.05 | +8.50 | +7.62 | +6.84 | 11% |
| later_events | 164 | 84 | +3.69 | +0.89 | +0.60 | -0.39 | -1.36 | 165% |
| placebo_level | 993 | 248 | -0.77 | -0.43 | +0.69 | +0.32 | +0.04 | 54% |
| placebo_excess | 311 | 160 | +4.17 | +1.29 | +1.09 | +0.41 | -0.25 | 63% |
| ctl_1x_funds | 325 | 161 | -0.08 | -0.38 | -0.09 | -0.16 | -0.19 | n/a |

Random-minute null: mean +0.68 bp, 95% point +4.96, 99% point +6.51; actual +7.68 bp is at the **99.7th percentile**.

**Cell 22 — ETHA 1-minute |z| >= 3, ether set (BMNR, SBET, ETHU, COIN, HOOD), 5 minutes**

| row | n events | sessions | day mean | day t | avg / event | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| all | 832 | 262 | +2.98 | +3.04 | +2.25 | +2.11 | +1.98 | 7% |
| up | 412 | 205 | +3.91 | +3.03 | +2.98 | +2.76 | +2.55 | 9% |
| down | 420 | 208 | +1.80 | +1.37 | +1.54 | +1.28 | +1.03 | 17% |
| no_spy2 | 444 | 201 | +1.36 | +1.22 | +1.58 | +1.29 | +1.04 | 19% |
| with_spy2 | 388 | 173 | +5.20 | +3.21 | +3.02 | +2.79 | +2.58 | 8% |
| wo_apr2025 | 748 | 241 | +2.81 | +2.73 | +2.19 | +2.03 | +1.89 | 8% |
| first_event_of_session | 262 | 262 | +5.23 | +3.01 | +5.23 | +4.76 | +4.43 | 9% |
| later_events | 570 | 203 | +2.31 | +2.41 | +0.88 | +0.69 | +0.52 | 21% |
| placebo_level | 1637 | 267 | +0.03 | +0.05 | -0.08 | -0.25 | -0.34 | n/a |
| placebo_excess | 671 | 252 | +2.00 | +1.59 | +2.12 | +1.88 | +1.69 | 11% |

Random-minute null: mean +0.55 bp, 95% point +1.99, 99% point +2.66; actual +2.98 bp is at the **99.6th percentile**.
Cost: low tier 5.2 bp, high tier 13.3 bp, median row 6.2 bp; 71% of rows are in the low tier.
Per name (day mean, day t): BMNR +5.23 (t +2.41), SBET +5.23 (t +1.43), COIN +2.94 (t +2.44), HOOD +1.81 (t +1.25),
ETHU +0.66 (t +1.26). The 2x ether fund barely lags; the two ether treasury stocks carry the cell.

Reading:
- All three beat random minutes clearly, on both sides and without April 2025, and no day carries them (best-day
  share 7-16%).
- **Against matched placebo minutes the excess is thinner:** cell 7 +2.10 bp (t +1.03), cell 8 +4.17 bp (t +1.29),
  cell 22 +2.00 bp (t +1.59). The holdout asks for t >= 1.5 there; only cell 22 would meet it on DEV.
- Cell 7 lives on market-shock minutes (+6.13 bp, t +2.70 with a SPY move of 2 sigma; +1.45 bp without), and so
  does cell 22 (+5.20 bp, t +3.21 with; +1.36 bp, t +1.22 without). Cell 8 does not depend on them (+6.09 / +6.28 bp).
- Per name in the K = 4 cells the latecomers are the smaller listings: SBET, CIFR, BMNR, HUT, CORZ, BTDR at
  5 minutes; SBET, BMNR, CRCL, FIGR, CIFR at 15. MSTR does not lag. That fits "fewer market makers watching
  bitcoin", but these are per-name cuts of a passing cell: exploratory.

## 6. Move Hunt capture (C1 / C2) — INFRA on the registered catalogue; numbers for information only

The builder's `fwd90` columns were re-derived from the bar grid on 3,000 random P0 rows: largest difference 0.0 ATR.
A move is "flagged" when a P0 shock on the same side has its entry before the move's extreme, with at least half
the move still to come from the entry price. Followers = the 18 stocks (P0's set).

**Registered catalogue (top 25 long + 25 short per session; overlap check 57.7% < 60% = INFRA)**
- 14,250 catalogue moves on 285 sessions (50 a session). **255 are in the 18 stocks** (0.9 a session, on 119
  sessions); 84 more are in the leveraged or 1x funds. A bitcoin shock can speak to 1.8% of the day's top 50.
- **Of all 50 movers a session, 0.33 are flagged (0.66%).**

| form | moves in the 18 stocks | flagged by a P0 shock | recall | random-minute recall (mean; 5%-95% count) | flags per event | flags per placebo minute | event minus placebo |
|---|---|---|---|---|---|---|---|
| **C1 registered form**, top 25 | 255 | 94 | 36.9% | 25.9% (54-78 moves) | 0.163 | 0.144 | +0.006, t +0.16 (n 625 / 241) |
| C1, top 25, entry within 90 min of the extreme (exploratory) | 255 | 68 | 26.7% | 16.9% (32-56 moves) | 0.092 | 0.083 | +0.008, t +0.35 (n 625 / 241) |
| crypto-group big movers >= 1.0 ATR (exploratory) | 310 | 167 | 53.9% | 34.9% (86-131 moves) | 0.247 | 0.176 | +0.040, t +0.67 (n 625 / 241) |
| crypto-group big movers, within 90 min (exploratory) | 310 | 136 | 43.9% | 24.1% (52-98 moves) | 0.158 | 0.062 | +0.093, t +2.54 (n 625 / 241) |

**C2 precision** (share of P0 follower-rows whose next-90-minute move in the shock direction reaches the session's
25th-ranked move; 11,430 event rows, 23,549 placebo rows; values are shares, 0.0028 = 0.28%):

| row | n events | sessions | day mean | day t | avg / event | w/o best day | w/o top 2 days | best-day share |
|---|---|---|---|---|---|---|---|---|
| precision_events | 753 | 254 | +0.0028 | +3.95 | +0.0027 | +0.0025 | +0.0023 | 10% |
| base_rate_placebo | 1601 | 268 | +0.0035 | +5.11 | +0.0036 | +0.0033 | +0.0031 | 8% |
| lift | 625 | 241 | -0.0018 | -1.48 | -0.0006 | -0.0009 | -0.0012 | n/a |
| precision_up | 367 | 189 | +0.0040 | +3.01 | +0.0035 | +0.0030 | +0.0026 | 14% |
| precision_down | 386 | 199 | +0.0024 | +2.52 | +0.0021 | +0.0016 | +0.0013 | 25% |

**Exploratory catalogue `catalogue_alt75` ($75M floor, 62.3% overlap; a post-hoc deviation):** 233 moves in the 18
stocks; C1 recall 36.9% (86 flagged) against 25.5% for random minutes; event minus placebo +0.004 (t +0.14);
big movers within 90 minutes 44.6% against 24.2%, event minus placebo +0.093 (t +2.40); C2 precision 0.24% against a
base of 0.29%, lift −0.12 points (t −1.14). The picture is the same on both catalogues.

Reading:
- Recall beats random minutes in the same sessions (94 flagged against 54-78 in 90% of draws; above all 400 draws).
  Part of that is mechanical: a big move in a crypto stock is largely a bitcoin move, and a 3-sigma minute in that
  direction is one of its pieces.
- Against placebo minutes in neighbouring sessions the registered form shows nothing (+0.006 flags per event, t +0.16).
- **Precision lift is negative (−0.18 points, t −1.48):** following a bitcoin shock into a crypto stock does not
  raise the odds of catching a top-25 move. Shocks describe big crypto moves; they do not predict them.
- The one positive row is exploratory: big movers (>= 1.0 ATR) reached within 90 minutes, +0.093 flags per event
  over placebo (t +2.54, n 625 events / 241 sessions, w/o best day +0.104, w/o top 2 days +0.088, best-day share 14%).

## 7. Lead-lag cross-correlation (EXPLORATORY, descriptive context)

1-minute log returns, DEV sessions, 09:50-15:54. Positive lag k = bitcoin in minute t against the group in minute
t + k (bitcoin leads). Only real consecutive bars are used, so a stale follower bar cannot fake a lead. Group return
= equal-weight mean of eligible members. Values are the mean over sessions of the per-session correlation; t is the
day-clustered t over sessions. "Delayed share" = the lag 1-5 coefficients over the lag 0-5 coefficients in a pooled
regression of the group's return on bitcoin's current and 5 previous minutes (block jackknife over sessions).
Spot rows: Alpaca BTC/USD, sessions from 2025-09-16 without 2026-03-12 (thin venue; 60% of bars built from quotes).

| pair | sessions | -5 | -4 | -3 | -2 | -1 | +0 | +1 | +2 | +3 | +4 | +5 | t at +1 | t at +2 | t at -1 | delayed share of the response (lags 1-5) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| IBIT -> EX | 285 | +0.000 | +0.000 | -0.003 | +0.003 | +0.010 | +0.534 | +0.042 | +0.015 | +0.004 | +0.003 | -0.002 | +8.8 | +3.9 | +2.3 | 12.3% (se 1.5) |
| IBIT -> MIN | 285 | +0.003 | +0.001 | -0.006 | +0.003 | +0.008 | +0.547 | +0.021 | +0.013 | +0.002 | +0.005 | -0.002 | +4.4 | +3.4 | +2.0 | 9.2% (se 1.5) |
| IBIT -> TRE | 285 | +0.001 | -0.001 | -0.007 | +0.003 | +0.009 | +0.623 | +0.038 | +0.018 | +0.003 | +0.005 | -0.000 | +8.0 | +4.7 | +2.2 | 10.4% (se 2.2) |
| IBIT -> LEV | 285 | +0.000 | -0.001 | -0.007 | -0.001 | +0.005 | +0.738 | +0.032 | +0.008 | -0.001 | -0.002 | -0.004 | +7.5 | +2.1 | +1.2 | 6.2% (se 0.9) |
| IBIT -> CTL 1x funds | 285 | -0.004 | +0.001 | -0.006 | +0.002 | -0.006 | +0.950 | +0.053 | -0.001 | -0.006 | -0.000 | -0.003 | +11.3 | -0.3 | -1.4 | 4.7% (se 0.5) |
| IBIT -> STK | 285 | +0.003 | +0.001 | -0.006 | +0.003 | +0.009 | +0.609 | +0.035 | +0.017 | +0.004 | +0.005 | -0.001 | +7.4 | +4.4 | +2.2 | 10.6% (se 1.2) |
| BTC/USD spot (Alpaca) -> EX | 169 | -0.004 | -0.000 | -0.002 | +0.003 | +0.030 | +0.510 | +0.049 | +0.010 | +0.000 | +0.007 | +0.001 | +8.1 | +2.1 | +5.3 | 25.9% (se 3.6) |
| BTC/USD spot (Alpaca) -> MIN | 169 | -0.000 | +0.003 | -0.006 | +0.005 | +0.030 | +0.501 | +0.015 | +0.009 | +0.000 | +0.009 | +0.001 | +2.4 | +1.8 | +5.9 | 20.9% (se 3.7) |
| BTC/USD spot (Alpaca) -> TRE | 169 | -0.001 | +0.003 | -0.007 | +0.004 | +0.036 | +0.646 | +0.027 | +0.010 | -0.004 | +0.009 | +0.001 | +4.3 | +2.0 | +6.8 | 20.3% (se 3.7) |
| BTC/USD spot (Alpaca) -> LEV | 169 | -0.000 | +0.001 | -0.006 | +0.003 | +0.028 | +0.696 | +0.033 | +0.003 | -0.004 | +0.004 | +0.000 | +5.8 | +0.7 | +5.2 | 19.4% (se 3.5) |
| BTC/USD spot (Alpaca) -> CTL 1x funds | 169 | -0.003 | +0.001 | -0.005 | +0.001 | +0.016 | +0.895 | +0.027 | -0.004 | -0.009 | +0.001 | -0.004 | +4.9 | -0.7 | +3.1 | 15.7% (se 3.9) |
| BTC/USD spot (Alpaca) -> STK | 169 | -0.001 | +0.002 | -0.005 | +0.005 | +0.034 | +0.572 | +0.028 | +0.010 | -0.000 | +0.009 | +0.001 | +4.5 | +2.0 | +6.4 | 22.1% (se 3.6) |
| BTC/USD spot -> IBIT | 169 | -0.005 | +0.001 | -0.005 | +0.001 | +0.023 | +0.908 | -0.003 | -0.001 | -0.011 | +0.001 | -0.005 | -0.6 | -0.1 | +4.4 |  |
| SPY -> STK | 285 | -0.007 | +0.005 | -0.006 | -0.001 | -0.008 | +0.601 | +0.018 | +0.007 | +0.002 | +0.002 | -0.004 | +3.2 | +1.7 | -1.8 |  |

Regression coefficients (group move per unit of bitcoin move, by lag in minutes):

| pair | b0 | b1 | b2 | b3 | b4 | b5 |
|---|---|---|---|---|---|---|
| IBIT -> EX | 0.954 | 0.077 | 0.023 | 0.019 | 0.009 | 0.006 |
| IBIT -> MIN | 1.277 | 0.065 | 0.028 | 0.018 | 0.016 | 0.003 |
| IBIT -> TRE | 1.339 | 0.088 | 0.035 | 0.017 | 0.010 | 0.005 |
| IBIT -> LEV | 2.321 | 0.121 | 0.022 | 0.011 | -0.003 | 0.003 |
| IBIT -> CTL 1x funds | 0.946 | 0.046 | -0.000 | -0.000 | 0.000 | 0.000 |
| IBIT -> STK | 1.183 | 0.076 | 0.029 | 0.018 | 0.012 | 0.004 |
| BTC/USD spot (Alpaca) -> EX | 0.615 | 0.142 | 0.040 | 0.019 | 0.006 | 0.008 |
| BTC/USD spot (Alpaca) -> MIN | 0.877 | 0.145 | 0.042 | 0.019 | 0.018 | 0.009 |
| BTC/USD spot (Alpaca) -> TRE | 0.948 | 0.163 | 0.047 | 0.015 | 0.013 | 0.003 |
| BTC/USD spot (Alpaca) -> LEV | 1.643 | 0.295 | 0.071 | 0.017 | 0.007 | 0.007 |
| BTC/USD spot (Alpaca) -> CTL 1x funds | 0.721 | 0.115 | 0.023 | 0.002 | -0.002 | -0.003 |
| BTC/USD spot (Alpaca) -> STK | 0.801 | 0.147 | 0.042 | 0.018 | 0.013 | 0.008 |

Per name against IBIT:

| name | sessions | lag -1 | lag 0 | lag +1 | lag +2 | t at +1 |
|---|---|---|---|---|---|---|
| COIN | 285 | +0.006 | +0.536 | +0.014 | +0.011 | +3.2 |
| HOOD | 285 | +0.005 | +0.443 | +0.010 | +0.008 | +2.3 |
| CRCL | 219 | +0.009 | +0.380 | +0.035 | +0.009 | +6.3 |
| GLXY | 232 | +0.006 | +0.411 | +0.031 | +0.012 | +6.2 |
| FIGR | 153 | -0.000 | +0.231 | +0.064 | +0.009 | +11.9 |
| BLSH | 102 | +0.011 | +0.300 | +0.084 | +0.017 | +11.4 |
| MARA | 285 | +0.003 | +0.539 | +0.016 | +0.014 | +3.6 |
| RIOT | 285 | +0.007 | +0.486 | +0.009 | +0.008 | +2.0 |
| CLSK | 285 | +0.003 | +0.503 | +0.014 | +0.014 | +3.2 |
| HUT | 276 | +0.010 | +0.442 | +0.026 | +0.007 | +5.9 |
| CIFR | 214 | +0.008 | +0.432 | +0.012 | +0.007 | +2.2 |
| IREN | 285 | +0.008 | +0.447 | +0.017 | +0.009 | +3.9 |
| WULF | 211 | +0.004 | +0.409 | -0.001 | +0.004 | -0.1 |
| CORZ | 285 | +0.003 | +0.354 | +0.015 | +0.005 | +3.6 |
| BTDR | 170 | +0.010 | +0.375 | +0.036 | +0.014 | +6.4 |
| MSTR | 285 | +0.007 | +0.639 | +0.017 | +0.010 | +4.2 |
| BMNR | 213 | +0.011 | +0.541 | +0.031 | +0.021 | +5.5 |
| SBET | 162 | +0.003 | +0.387 | +0.052 | +0.014 | +7.9 |
| BITX | 285 | -0.005 | +0.956 | +0.020 | +0.001 | +4.9 |
| MSTU | 285 | +0.004 | +0.623 | +0.026 | +0.006 | +6.2 |
| MSTX | 285 | +0.008 | +0.616 | +0.032 | +0.007 | +7.6 |
| CONL | 285 | +0.006 | +0.532 | +0.028 | +0.009 | +6.5 |
| FBTC | 285 | -0.005 | +0.946 | +0.032 | +0.001 | +7.2 |
| GBTC | 285 | -0.006 | +0.911 | +0.068 | -0.003 | +13.0 |
| BITO | 285 | -0.005 | +0.881 | +0.052 | +0.001 | +11.6 |

Who leads, and for how long:
- **Same minute:** 0.53-0.62 for the stock groups, 0.74 for the leveraged funds, 0.95 for the 1x funds.
- **One minute later:** 0.02-0.04 for the stocks, but **0.053 for the 1x funds**, which hold bitcoin and cannot lag.
  So the lag-1 number is mostly where in the minute each last trade falls, not a lead that can be traded.
- **Two to five minutes later:** the 1x funds are at zero; the stocks keep a small positive tail (lag 2: +0.013 to
  +0.018, t 3.4-4.7; lags 3-4: +0.002 to +0.005). In the regression the stocks get 10.6% (se 1.2) of their response
  in lags 1-5 against 4.7% (se 0.5) for the 1x funds. **About 5% of the response is truly late, done by minute 4-5.**
- **The stocks do not lead bitcoin** in any useful way: lag −1 is +0.008 to +0.010 (t about 2).
- Slowest names at lag +1: BLSH (0.084), FIGR (0.064), SBET (0.052), BTDR (0.036), CRCL (0.035), GLXY (0.031) — the
  newer and smaller listings. Fastest: WULF, RIOT, HOOD, CIFR, COIN, CLSK, MARA (all under 0.02).
- **Alpaca spot does not lead IBIT** (spot → IBIT at lag +1: −0.003); if anything the spot bars are a touch late
  (lag −1: +0.023, t +4.4). Keeping spot as a cross-check only was the right call.
- Size check: 5% of a beta-1.2 response to a 25-30 bp bitcoin minute is 1.5-2 bp. That is P0's +1.83 bp.

## 8. Configurations counted (this analyst)

| kind | count | what |
|---|---|---|
| registered, scored here | 9 | D6, D7, D10, D11, D12, D13, D18, C1, C2 (C1 / C2 are INFRA) |
| registered, re-implemented | 24 | the gated cells (Analyst A's; no new configurations) |
| exploratory, P0 robustness | 28 | alternative beta grid (1); placebo excess at other sets / horizons (4); winsorised fill slope (1); random-time nulls (3); quiet-minute baseline (1); size-bucket profile (1); extra control cuts (17): 1x funds at 5 / 30 minutes, two-fund control, P0 minus control, spot eligible / not eligible, SPY and QQQ at 5 / 30 minutes and raw, with-market-shock half, placebo levels, with / without placebo |
| exploratory, passing-cell nulls | 50 | cells 1, 7, 8, 9, 22 x 10 cuts (up, down, market shock yes / no, without April 2025, first / later event, placebo excess, 1x-fund control, random-time null, per-name table) |
| exploratory, capture | 9 | within-90 form, big movers, big movers within 90 (3); the same 5 rows on `catalogue_alt75`; random-minute recall null (1) |
| exploratory, lead-lag | 15 | 12 driver x group tables, spot → IBIT, SPY → stocks, per-name table |
| **total** | **9 registered + 102 exploratory** | no exploratory row can be a finalist |

## 9. Finalists for the holdout

By the registered rule (P0 always; plus up to 2 DEV-passing cells with the highest day t, at most one per follower
set), on my numbers, which equal the builder table's:

1. **P0 (cell 2)** — mandatory. DEV +1.83 bp, t +0.91. Expect a FAIL.
2. **Cell 22 — ETHA 1-minute |z| >= 3, ether set, 5 minutes.** Highest t on DEV (+3.04); n 832 events / 262 sessions;
   day mean +2.98 bp; w/o best day +2.11; w/o top 2 days +1.98; best-day share 7%; placebo excess +2.00 bp (t +1.59);
   99.6th percentile of random minutes. Weakness: +2.98 bp against a 5.2-6.2 bp round trip; there is no 1x-fund
   control for ether; the SPY-shock control was built with the IBIT hedge only; most of it sits on minutes
   where SPY also moved 2 sigma (+5.20 bp with, +1.36 bp without).
3. **Cell 7 — IBIT 1-minute |z| >= 4, 18 stocks, 5 minutes.** t +2.70; n 325 events / 161 sessions; day mean +4.75 bp;
   w/o best day +3.81; w/o top 2 days +3.48; best-day share 12%; 99.8th percentile of random minutes. Weaknesses:
   placebo excess only +2.10 bp (t +1.03); mostly on market-shock minutes; +4.75 bp against a 6-16 bp round trip.

Cell 8 (same set as cell 7, t +2.67) is the alternate if cell 7 is dropped. It has the larger drift (+7.68 bp day
mean, +4.51 per event) and does not depend on market-shock minutes, but its day mean rests on the first shock of
the session. The rule picks cell 7 on t; I would not override the rule.

**What can be salvaged.** There is a real, small, fast lag in crypto stocks after the largest bitcoin and ether
minutes: 3-8 bp over 5-15 minutes, concentrated in the smaller and newer listings. It is below one round trip of
costs as a stand-alone trade, so the honest best case on the holdout is PROMISING, not PASS. A use that pays no
extra cost — a timing or direction input for setups that already trade these names — is the only form worth a
backlog thought, and it would need its own pre-registration.

## 10. Files

- Scripts: `analyst_c/c_lib.py` (own bars, sigma, betas, shocks, drift maps, statistics), `c1_build_maps.py`,
  `c2_primary_controls.py`, `c3_leadlag.py`, `c4_candidates.py`, `c5_capture.py`, `c6_tables.py`.
- Results (scratch, not git): `/home/user/kh03-scratch/analyst_c/c2_results.json`, `c3_results.json`,
  `c4_results.json`, `c5_results.json`; logs `c1_main.log`, `c1_alt.log`, `c2.log` .. `c5.log`.
- Re-run with `/home/user/kh03-scratch/venv/bin/python analyst_c/<script>` in the order above (`c1_build_maps.py 1`,
  then `c1_build_maps.py 0`); about 9 minutes; seeds fixed.
