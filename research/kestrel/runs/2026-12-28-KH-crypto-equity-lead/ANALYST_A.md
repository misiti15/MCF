Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — ANALYST A (registered cells, DEVELOPMENT block only)

**In plain words.**
1. FAILURES FIRST: the primary test (P0: bitcoin fund IBIT 1-minute 3-sigma shock, 18 stocks, 15 minutes, hedged) is **+1.8 bp with day t +0.91** on 753 events / 254 sessions. The bar is t >= 2.52. P0 does not clear it. 21 of 24 gated cells do not clear it.
2. Nothing is tradable unhedged as measured here: the stocks' raw carry after a shock is +0.6 to +2 bp, against a round-trip cost of 6 bp (cheap names) to 18 bp (miners). Raw carry minus LR8-strict cost is −11 to −13 bp, day t −2.9 to −5.6.
3. Three cells do clear the DEV bar, all small before costs: cell 7 (4-sigma shock, stocks, 5 min: +4.8 bp, t +2.69), cell 8 (same, 15 min: +7.7 bp, t +2.67), cell 22 (ether fund ETHA shock, ether names, 5 min: +3.0 bp, t +3.03).
4. Speed: at the close of the shock minute the stocks have made 86% of their beta-implied move, 91% at the entry two minutes later, 97% five minutes after that. The 1x bitcoin funds are at 99% / 102%. So there is a real but small lag (about 2-3 bp of a 37 bp move left at the entry), and it is used up within 5 minutes.
5. The 5-minute-shock cells (13-18, the ones closest to guild SC2) are flat to negative (day t −1.01 to +0.86): the earlier "no lead after a slower shock" finding is repeated.

Source of every number: **bar study on 2-year history bars**, DEV sessions 2025-03-31..2026-05-21 (285 scored). Not Live trades, not the MCF backtest engine. Costs beside a number are LR8 (`mcf.costs` formulas as built in `rows_dev`) and LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp, from the builder's per-row columns. Only `shocks_dev`, `rows_dev`, `placebo_dev` were opened. No holdout or un-suffixed file was opened; other analysts' files were not read.

Code: `analyst_a/analyst_a.py` (sha256 `d71562fbb70a`...), `analyst_a/analyst_a_expl.py` (`3f3083f8a98d`...). Output: `analyst_a/mde_first.json` (written from placebo rows before any event row was loaded), `analyst_a/results.json`, `analyst_a/results_expl.json`.

**Configurations scored by this analyst: 24 gated + 8 descriptive (D1, D2, D3, D4, D5, D14, D16, D17) + the speed table (D15, shared with Analyst B) = 33 registered, + 6 exploratory (section 8) = 39.**

## 1. Failures and caveats (read before the tables)

- **P0 fails the DEV bar.** +1.82 bp (mean of day means), +1.73 per event, median event +2.89, day t +0.91, 52% of sessions positive. It is positive without the best day (+1.39) and without the top 2 (+1.11), best-day share 20% (2025-04-04). It is under the size the test could see (section 2).
- **The whole P0 result is the up side.** Up shocks (D1) +4.3 bp, t +1.54; down shocks (D2) −0.7 bp, t −0.27 at 15 minutes.
- **P0 is the second half of DEV only** (exploratory): first 127 sessions +0.46 bp (t +0.15), last 127 sessions +3.19 bp (t +1.20).
- **Costs are 3 to 10 times the drift.** Mean LR8-strict cost of a P0 follower-row 13.6 bp (low tier 6.2, high tier 18.4); LR8 6.3 bp (2.7 / 8.7). No gated cell's hedged drift exceeds the low-tier cost except cells 8, 9, 11, 12 (4-sigma shocks, 6.4-9.4 bp on the day-mean basis, 3.9-5.4 bp per event), and a hedged trade pays costs on two legs. Trade forms are Analyst B's.
- **Two averages differ in the 4-sigma cells.** "avg" (the registered one: per-session mean first) is 7.7 bp in cell 8, the per-event average is 4.5 bp. Sessions with one event carry larger values than busy sessions. The day t uses the first; "w/o best day" and "w/o top 2" use the per-event form (`mcf/analytics/robust.py`).
- **The drift is partly the trigger giving back.** After a shock IBIT itself drifts −0.3 / −1.4 / −2.5 bp against the shock over 5 / 15 / 30 minutes (not significant, t −0.25 to −1.06) while the stocks' raw carry is +1.9 / +1.1 / +0.6 bp. The hedged number adds the two. A too-low beta would not create this (it would need IBIT to continue), but the hedged drift is not money a long-only trade collects.
- **The beta may be too high for miners in shock minutes.** Miners reach only 92-95% of the implied move even 30 minutes later (stocks overall 96-98%, 1x funds 101%). A 5-minute-return beta applied to a 1-minute shock is the likely cause; the speed shares for miners are a floor, not proof of a lasting lag. The skeptic's 60-session beta re-score is not done here.
- **Leveraged funds: the drift is not shock-specific.** Cells 19-21 show +3.6 to +5.4 bp, but ordinary placebo minutes show +2.1 to +2.9 bp for the same funds (placebo day t +1.14 to +1.96). BITX (2x bitcoin) is −0.24 bp; the drift is in MSTU / MSTX / CONL, the 2x funds on stocks.
- **Per-name spread is wide and unstable.** P0's summed drift is led by SBET, BMNR, HUT (50% of the total from 3 of 18 names; the top 5 give 71%); IREN, BLSH, CIFR, BTDR are negative. No single name has day t >= 2 at 15 minutes.
- **D4 (treasury group) minimum is 2 followers, D3 (exchange group) 3**, as the builder counted them; PREREG's general rule is 3. TRE has only 3 names (MSTR alone before 2025-06-25 cannot form an event). Descriptive only.
- **MDE from placebo minutes understates the noise at shocks.** Placebo sd of the day mean 20.3 bp gives MDE 3.2 bp; the realised sd at shock events is 31.9 bp, MDE 5.0 bp. Both are shown.
- Half of P0 shocks coincide with a SPY move of 2 sigma or more (builder); D10 / D11 / D12 / D6 belong to Analyst C and are not scored here. The equity list and the easy-to-borrow flag are December 2026 facts; the bar tier is survivor-biased. DEV includes April 2025 (row D14: no change).
- Best-day share reads "n/a (total <= 0)" when the summed value is not positive.

## 2. Minimum detectable effect (filled before any event mean)

sd = standard deviation of the per-session mean of the cell value at placebo minutes (placebo rows only; duplicate placebo minutes removed; 1,555 placebo minutes on 268 sessions for the IBIT 1-minute 3-sigma definition). MDE = 2.49 × sd ÷ sqrt(T), T = DEV sessions with an event in the cell. 80% power, one-sided 5%.

| cell | definition, set | h | T | placebo sd (bp) | MDE (bp) | realised sd at events | realised MDE (bp) |
|---|---|---|---|---|---|---|---|
| 1 | IBIT 1m K3, STK | 5 | 254 | 12.3 | 1.9 | 22.6 | 3.5 |
| **2 (P0)** | IBIT 1m K3, STK | 15 | 254 | 20.3 | **3.2** | 31.9 | **5.0** |
| 3 | IBIT 1m K3, STK | 30 | 254 | 26.9 | 4.2 | 45.4 | 7.1 |
| 7 | IBIT 1m K4, STK | 5 | 161 | 16.3 | 3.2 | 22.4 | 4.4 |
| 8 | IBIT 1m K4, STK | 15 | 161 | 28.1 | 5.5 | 36.5 | 7.2 |
| 22 | ETHA 1m K3, ETH | 5 | 262 | 10.6 | 1.6 | 15.9 | 2.5 |

- P0 follower-row cost (LR8-strict, at the entry price): low tier 6.2 bp mean (5.9 median), high tier 18.3 bp (16.8), all 13.0 bp. LR8: 2.7 / 8.7 bp.
- **P0: MDE 3.2 bp (5.0 realised) < 2 × the low-tier cost (12.4 bp): not "underpowered"** by the registered rule. A drift the size of one low-tier cost (6.2 bp) would show at about t 3-5; nothing that size is in P0.
- Placebo level of P0: −0.03 bp, day t −0.03 (unpaired; Analyst C owns the paired excess, row D12).
- MDE for the other cells is in the table of section 3 (placebo basis).

## 3. The 24 gated cells (DEV, hedged drift H in bp, with the shock)

DEV bar: **day t >= 2.52** (N = 24), AND avg > 0 without the top 2 days, AND best-day share < 50%, AND >= 150 events on >= 60 sessions. All 24 cells meet the count floor. "avg" = mean of per-session means (PREREG section 6). "per event", "median", "w/o best day", "w/o top 2" are per-event figures (sessions ranked by summed value). Raw carry and trigger continuation are means of day means, unhedged, before costs. Placebo = the same cell value at placebo minutes (unpaired level).

| cell | shock | set | h | n | sessions | avg | per event | median | w/o best day | w/o top 2 | best-day share | day t | raw carry | trigger cont. | placebo | MDE | clears bar |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | IBIT 1m K3 | STK | 5 | 753 | 254 | +2.50 | +2.21 | +2.34 | +1.96 | +1.74 | 12% | +1.77 | +1.85 | −0.28 | +0.46 | 1.9 | no |
| **2 P0** | IBIT 1m K3 | STK | 15 | 753 | 254 | **+1.82** | +1.73 | +2.89 | +1.39 | +1.11 | 20% | **+0.91** | +1.14 | −1.44 | −0.03 | 3.2 | **no** |
| 3 | IBIT 1m K3 | STK | 30 | 753 | 254 | +2.19 | +2.22 | +2.92 | +1.74 | +1.30 | 22% | +0.77 | +0.63 | −2.50 | +1.20 | 4.2 | no |
| 4 | IBIT 1m K3 | MIN | 5 | 753 | 254 | +2.10 | +2.02 | +2.26 | +1.77 | +1.51 | 13% | +1.14 | +1.56 | −0.28 | −0.10 | 2.5 | no |
| 5 | IBIT 1m K3 | MIN | 15 | 753 | 254 | +0.88 | +1.04 | +1.97 | +0.50 | +0.13 | 53% | +0.35 | +0.27 | −1.44 | −0.41 | 4.1 | no |
| 6 | IBIT 1m K3 | MIN | 30 | 753 | 254 | +0.87 | +1.54 | +1.69 | +0.70 | +0.11 | 55% | +0.23 | −0.80 | −2.51 | +1.03 | 5.6 | no |
| **7** | IBIT 1m K4 | STK | 5 | 325 | 161 | **+4.75** | +4.29 | +2.46 | +3.81 | +3.48 | 12% | **+2.69** | +4.37 | −0.27 | +0.21 | 3.2 | **YES** |
| **8** | IBIT 1m K4 | STK | 15 | 325 | 161 | **+7.69** | +4.52 | +7.60 | +3.81 | +3.12 | 16% | **+2.67** | +6.03 | −1.06 | −0.82 | 5.5 | **YES** |
| 9 | IBIT 1m K4 | STK | 30 | 325 | 161 | +9.44 | +5.35 | +8.56 | +4.45 | +3.65 | 18% | +2.25 | +5.95 | −1.30 | +0.81 | 7.4 | no (t) |
| 10 | IBIT 1m K4 | MIN | 5 | 325 | 161 | +5.18 | +4.94 | +3.53 | +4.43 | +4.05 | 12% | +2.18 | +4.89 | −0.26 | +0.79 | 4.4 | no (t) |
| 11 | IBIT 1m K4 | MIN | 15 | 325 | 161 | +6.43 | +3.93 | +6.52 | +2.82 | +1.74 | 29% | +1.71 | +4.96 | −1.05 | −0.55 | 7.4 | no |
| 12 | IBIT 1m K4 | MIN | 30 | 325 | 161 | +7.59 | +4.48 | +7.07 | +2.95 | +1.76 | 35% | +1.27 | +4.29 | −1.28 | +0.31 | 10.1 | no |
| 13 | IBIT 5m K3 | STK | 5 | 479 | 210 | +1.46 | +0.89 | +0.76 | +0.62 | +0.41 | 30% | +0.86 | +1.23 | −1.03 | −0.10 | 2.6 | no |
| 14 | IBIT 5m K3 | STK | 15 | 479 | 210 | −0.56 | −1.30 | −1.08 | −1.75 | −2.19 | n/a (total <= 0) | −0.20 | +3.79 | +1.24 | −0.90 | 4.7 | no |
| 15 | IBIT 5m K3 | STK | 30 | 479 | 210 | +1.08 | −0.50 | +3.01 | −1.14 | −1.61 | n/a (total <= 0) | +0.29 | +6.21 | +0.57 | +1.20 | 5.6 | no |
| 16 | IBIT 5m K3 | MIN | 5 | 479 | 210 | +1.04 | +0.46 | +1.68 | +0.11 | −0.22 | 76% | +0.49 | +0.78 | −1.02 | −0.35 | 3.6 | no |
| 17 | IBIT 5m K3 | MIN | 15 | 479 | 210 | −3.64 | −3.93 | −4.78 | −4.60 | −5.13 | n/a (total <= 0) | −1.01 | +0.92 | +1.25 | −2.27 | 6.4 | no |
| 18 | IBIT 5m K3 | MIN | 30 | 479 | 210 | −1.63 | −2.22 | +0.64 | −3.05 | −3.85 | n/a (total <= 0) | −0.33 | +3.74 | +0.57 | +0.73 | 7.7 | no |
| 19 | IBIT 1m K3 | LEV | 5 | 753 | 254 | +3.60 | +1.58 | +1.51 | +1.27 | +0.97 | 20% | +1.70 | +2.60 | −0.28 | +2.07 | 2.7 | no |
| 20 | IBIT 1m K3 | LEV | 15 | 753 | 254 | +3.69 | +2.41 | +3.93 | +1.67 | +1.09 | 31% | +1.12 | +1.41 | −1.44 | +2.72 | 4.4 | no |
| 21 | IBIT 1m K3 | LEV | 30 | 753 | 254 | +5.41 | +1.40 | +1.32 | +0.68 | −0.03 | 51% | +1.30 | +1.22 | −2.51 | +2.90 | 6.5 | no |
| **22** | ETHA 1m K3 | ETH | 5 | 832 | 262 | **+2.98** | +2.25 | +1.76 | +2.10 | +1.98 | 7% | **+3.03** | +2.13 | −1.07 | +0.10 | 1.6 | **YES** |
| 23 | ETHA 1m K3 | ETH | 15 | 832 | 262 | +2.80 | +2.06 | +2.93 | +1.74 | +1.51 | 16% | +1.70 | +2.55 | −0.40 | +0.02 | 2.8 | no |
| 24 | ETHA 1m K3 | ETH | 30 | 832 | 262 | +3.06 | +0.82 | +0.66 | +0.16 | −0.13 | 80% | +1.49 | +0.74 | −1.92 | +0.59 | 3.8 | no |

- **Cells clearing the DEV bar: 3 of 24 (cells 7, 8, 22).** Chance alone gives about 0.14 cells above t 2.52 in 24 independent tests; cells 7 and 8 share the same 325 events.
- Sign count: 21 of 24 cells positive. The three negative ones are all 5-minute shocks.
- No cell has a large negative t (lowest −1.01, cell 17): no fade to report.
- Pattern against the registered mechanism: bigger shock → bigger drift (yes: K4 > K3 at every horizon); miners > COIN / MSTR / HOOD (**no**: MIN is below STK at K3, about equal at K4); largest at 5-15 minutes and flat after (yes at K3; at K4 the day-mean keeps rising to 30 minutes but the per-event figure is flat at 4.3-5.4 bp).

## 4. Repricing speed (row D15; P0 shocks, DEV; share of the beta-implied move made, measured from the pre-shock reference)

Pooled share = sum(side × follower move) ÷ sum(side × [b_T × IBIT move + b_S × SPY move]). Rows valid at all three horizons. The first two columns use no forward data. In brackets: the median per-event share.

| group | follower-rows | implied move at entry (bp) | close of shock minute t | **entry (t + 2 open)** | entry + 5 | entry + 15 | entry + 30 |
|---|---|---|---|---|---|---|---|
| 1x bitcoin funds (control) | 2,257 | 29.0 | 99% (99%) | **102%** (102%) | 101% | 102% | 101% |
| EX exchanges / brokers | 3,499 | 29.5 | 87% (81%) | **94%** (89%) | 99% | 98% | 108% |
| MIN miners | 6,138 | 40.0 | 86% (83%) | **90%** (86%) | 95% | 92% | 94% |
| TRE treasury | 1,785 | 42.7 | 84% (84%) | **93%** (88%) | 103% | 105% | 97% |
| **STK all 18 stocks** | 11,422 | 37.2 | 86% (83%) | **91%** (89%) | 97% | 96% | 98% |
| LEV leveraged funds | 3,011 | 72.4 | 91% (89%) | **93%** (92%) | 96% | 97% | 95% |

- Per name at the entry: COIN 94%, HOOD 93%, MSTR 90%, CRCL 94%, MARA 91%, RIOT 92%, CLSK 90%, HUT 90%, IREN 93%, CORZ 86%, CIFR 86%, WULF 87%, BLSH 88%, SBET 95% (74% at the shock-minute close), BMNR 95%, BITX 101%, FBTC / GBTC / BITO 101-102%.
- Reading: the registered "fast leg" prediction (liquid names at about 100% by the entry) is close but not met: COIN / HOOD / MSTR are at 90-94%, the same as the miners. The gap left at the entry is about 3 bp for the 18 stocks (9% of 37 bp), most of it closed within 5 minutes; that matches cell 1's +2.5 bp. The miners' lasting 5-8% shortfall is more likely a beta that is too high in shock minutes than a tradable lag (section 1).

## 5. Descriptive rows at P0's definition (no gate, never finalists)

| row | h | n | sessions | avg | per event | median | w/o best day | w/o top 2 | best-day share | day t | raw carry | trigger cont. |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 up shocks | 5 | 367 | 189 | +3.74 | +3.33 | +4.40 | +2.95 | +2.57 | 12% | +1.94 | +2.82 | −0.61 |
| D1 up shocks | 15 | 367 | 189 | +4.34 | +4.54 | +4.86 | +3.94 | +3.36 | 14% | +1.54 | +5.10 | −2.17 |
| D1 up shocks | 30 | 367 | 189 | +5.78 | +3.01 | +1.75 | +2.25 | +1.69 | 26% | +1.55 | +10.37 | −2.56 |
| D2 down shocks | 5 | 386 | 199 | +1.80 | +1.15 | +1.40 | +0.77 | +0.40 | 34% | +1.02 | +1.88 | +0.77 |
| D2 down shocks | 15 | 386 | 199 | −0.70 | −0.94 | +0.71 | −1.44 | −1.91 | n/a (total <= 0) | −0.27 | −0.41 | +0.52 |
| D2 down shocks | 30 | 386 | 199 | +0.27 | +1.48 | +4.01 | +0.75 | +0.03 | 50% | +0.08 | −3.01 | −0.61 |
| D3 group EX | 5 | 631 | 208 | +1.21 | +1.36 | −0.22 | +1.01 | +0.67 | 26% | +0.83 | +0.44 | −1.06 |
| D3 group EX | 15 | 631 | 208 | +3.04 | +2.05 | +2.58 | +1.66 | +1.31 | 19% | +1.34 | +3.23 | −1.39 |
| D3 group EX | 30 | 631 | 208 | +7.63 | +5.94 | +6.07 | +5.52 | +5.17 | 8% | +2.45 | +5.32 | −3.46 |
| D4 group TRE | 5 | 609 | 202 | +6.35 | +5.63 | +3.13 | +5.07 | +4.58 | 11% | +3.29 | +5.11 | −0.94 |
| D4 group TRE | 15 | 609 | 202 | +7.71 | +6.07 | +5.42 | +5.38 | +4.86 | 12% | +2.53 | +7.14 | −1.46 |
| D4 group TRE | 30 | 609 | 202 | +4.60 | +2.84 | +1.92 | +2.04 | +1.26 | 29% | +1.25 | +0.91 | −3.44 |
| D14 without April 2025 | 5 | 702 | 237 | +2.64 | +2.57 | +2.31 | +2.30 | +2.07 | 11% | +1.82 | +2.02 | −0.68 |
| D14 without April 2025 | 15 | 702 | 237 | +2.02 | +1.82 | +3.73 | +1.55 | +1.28 | 16% | +0.97 | +1.11 | −1.89 |
| D14 without April 2025 | 30 | 702 | 237 | +2.28 | +2.60 | +3.48 | +2.09 | +1.62 | 20% | +0.76 | −0.70 | −3.66 |
| D17 low-cost tier (cost 6.2 bp strict / 2.7 LR8) | 5 | 753 | 254 | +2.87 | +2.31 | +1.65 | +2.03 | +1.82 | 13% | +2.23 | +2.27 | |
| D17 low-cost tier | 15 | 753 | 254 | +2.61 | +1.99 | +4.16 | +1.60 | +1.21 | 20% | +1.31 | +2.17 | |
| D17 low-cost tier | 30 | 753 | 254 | +3.62 | +2.59 | +4.34 | +2.21 | +1.83 | 15% | +1.39 | +2.46 | |
| D17 high-cost tier (cost 18.4 bp strict / 8.7 LR8) | 5 | 753 | 254 | +2.16 | +1.97 | +2.13 | +1.72 | +1.47 | 14% | +1.28 | +1.50 | |
| D17 high-cost tier | 15 | 753 | 254 | +1.65 | +1.84 | +4.52 | +1.49 | +1.14 | 20% | +0.70 | +0.81 | |
| D17 high-cost tier | 30 | 753 | 254 | +1.83 | +2.44 | +0.41 | +1.81 | +1.29 | 26% | +0.52 | +0.06 | |

- **D4 (treasury names MSTR, BMNR, SBET) is the strongest descriptive row**: +6.4 bp at 5 minutes (t +3.29), +7.7 bp at 15 (t +2.53), best-day share 11-12%, positive w/o top 2 days. It is descriptive, cannot be a finalist, and rests on BMNR (+7.7 bp, t +1.90, cost 10 bp) and SBET (+10.7 bp, t +1.58, cost 20 bp, not easy-to-borrow); MSTR alone is +3.1 bp (t +1.14).
- D3 at 30 minutes (+7.6 bp, t +2.45) is one of 21 descriptive figures; EX is flat at 5 minutes.
- D17: the drift is not in the expensive names. The low-cost tier is a little higher (+2.6 vs +1.7 bp at 15 minutes), both far below their cost.
- The mechanism's "miners lag most" prediction fails: MIN +0.9 bp (cell 5) vs TRE +7.7, EX +3.0 at 15 minutes.

**D16 raw carry, unhedged, P0 events (bp; mean of day means).** Mean cost per event: LR8-strict 13.6 bp, LR8 6.3 bp.

| h | raw carry (day t; w/o best; w/o top 2; share) | IBIT's own continuation (day t) | SPY (day t) | raw − LR8-strict (day t) | raw − LR8 (day t) | up: raw / net strict | down: raw / net strict |
|---|---|---|---|---|---|---|---|
| 5 | +1.85 (t +0.87; +2.13; +1.77; 16%) | −0.28 (−0.25) | −0.25 (−0.48) | **−11.85** (−5.59) | −4.56 (−2.15) | +2.82 / −10.83 | +1.88 / −11.69 |
| 15 | +1.14 (t +0.36; +1.48; +0.88; 35%) | −1.44 (−0.82) | +0.20 (+0.28) | **−12.56** (−4.02) | −5.27 (−1.69) | +5.10 / −8.55 | −0.41 / −13.98 |
| 30 | +0.63 (t +0.14; +3.80; +2.95; 23%) | −2.50 (−1.06) | +0.40 (+0.39) | **−13.07** (−2.85) | −5.78 (−1.26) | +10.37 (t +1.66) / −3.28 | −3.01 / −16.58 |

- Bitcoin itself does not continue after a 1-minute 3-sigma shock (−0.3 to −2.5 bp, a mild give-back). SC2's "what is left is bitcoin continuing" does not apply to this trigger: there is no continuation to ride. n 753, 254 sessions in every cell of this table (up 367 / 189, down 386 / 199).

**D5 per name, P0 events, hedged drift at 15 minutes (bp).** One configuration. Day t is per name, session-clustered.

| name | group | n | sessions | avg | per event | median | w/o best day | w/o top 2 | best-day share | day t | raw carry | H 5 min | H 30 min | cost strict (bp) | share done at entry |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| COIN | EX | 753 | 254 | +1.89 | +1.28 | +0.92 | +0.56 | +0.07 | 57% | +0.78 | +1.05 | +4.40 | +4.20 | 4.2 | 94% |
| HOOD | EX | 753 | 254 | +2.26 | +2.01 | +0.87 | +1.30 | +0.72 | 36% | +0.94 | +2.05 | +2.51 | +2.41 | 5.7 | 93% |
| CRCL | EX | 592 | 195 | +0.75 | +2.59 | +1.79 | +1.82 | +1.05 | 30% | +0.17 | +1.15 | +0.35 | +10.69 | 5.5 | 94% |
| GLXY | EX | 631 | 208 | +2.54 | +1.97 | +3.12 | +1.23 | +0.78 | 38% | +0.78 | +2.49 | −1.31 | +6.71 | 11.1 | 91% |
| FIGR | EX | 424 | 138 | +4.22 | +0.56 | +1.05 | −0.90 | −2.08 | 260% | +0.61 | +6.32 | +3.19 | +11.69 | 8.4 | 104% |
| BLSH | EX | 346 | 96 | −2.60 | −2.87 | +2.31 | −3.89 | −4.94 | n/a (total <= 0) | −0.51 | −1.82 | +1.32 | +3.18 | 8.4 | 88% |
| MARA | MIN | 753 | 254 | +0.73 | +0.68 | +2.48 | +0.02 | −0.57 | 97% | +0.26 | −0.50 | +1.55 | +2.33 | 19.5 | 91% |
| RIOT | MIN | 753 | 254 | +0.19 | +1.79 | −1.40 | +1.44 | +1.10 | 20% | +0.07 | −0.55 | +0.04 | −1.63 | 18.5 | 92% |
| CLSK | MIN | 753 | 254 | +2.35 | +2.37 | +4.90 | +1.55 | +1.03 | 36% | +0.74 | +1.17 | +2.76 | +1.73 | 21.3 | 90% |
| HUT | MIN | 716 | 245 | +3.00 | +3.74 | +4.45 | +2.39 | +1.83 | 37% | +0.83 | +3.30 | +3.83 | −1.29 | 9.7 | 90% |
| CIFR | MIN | 581 | 191 | −1.88 | −1.33 | +0.38 | −2.17 | −2.98 | n/a (total <= 0) | −0.41 | −1.02 | +1.82 | +1.67 | 19.3 | 86% |
| IREN | MIN | 753 | 254 | −2.50 | −2.70 | −0.75 | −3.29 | −3.84 | n/a (total <= 0) | −0.59 | −2.99 | +1.06 | −1.35 | 13.2 | 93% |
| WULF | MIN | 570 | 188 | −1.11 | +0.97 | +0.44 | −0.10 | −1.11 | 110% | −0.24 | −0.03 | +1.15 | +3.06 | 20.2 | 87% |
| CORZ | MIN | 753 | 254 | +4.96 | +2.59 | +1.35 | +2.13 | +1.72 | 18% | +1.64 | +4.95 | +2.51 | +4.50 | 17.2 | 86% |
| BTDR | MIN | 506 | 154 | +0.24 | −1.60 | +2.93 | −2.85 | −3.81 | n/a (total <= 0) | +0.05 | −1.35 | +3.18 | +2.53 | 18.5 | 91% |
| MSTR | TRE | 753 | 254 | +3.07 | +2.06 | +2.77 | +1.48 | +0.94 | 28% | +1.14 | +1.98 | +1.69 | +3.74 | 4.3 | 90% |
| BMNR | TRE | 552 | 184 | +7.69 | +5.08 | +1.87 | +4.02 | +3.14 | 22% | +1.90 | +7.40 | +7.18 | +0.02 | 10.2 | 95% |
| SBET | TRE | 480 | 147 | +10.73 | +9.54 | +5.71 | +7.91 | +6.60 | 18% | +1.58 | +9.64 | +8.77 | +6.88 | 20.2 | 95% |
| BITX | LEV | 753 | 254 | −0.24 | −0.45 | −0.28 | −0.51 | −0.57 | n/a (total <= 0) | −0.80 | −3.09 | −0.25 | −0.01 | 10.0 | 101% |
| MSTU | LEV | 753 | 254 | +5.27 | +3.82 | +5.34 | +2.73 | +1.69 | 29% | +1.01 | +2.97 | +2.88 | +6.77 | 4.9 | 90% |
| MSTX | LEV | 752 | 254 | +5.39 | +3.40 | +2.67 | +2.31 | +1.35 | 32% | +1.02 | +3.11 | +3.53 | +6.68 | 6.7 | 90% |
| CONL | LEV | 753 | 254 | +4.41 | +2.87 | +3.18 | +1.51 | +0.42 | 48% | +0.93 | +2.71 | +8.38 | +8.56 | 16.5 | 94% |
| FBTC | control | 752 | 254 | −0.12 | −0.17 | −0.03 | −0.19 | −0.21 | n/a (total <= 0) | −0.92 | −1.59 | −0.19 | −0.11 | 5.9 | 102% |
| GBTC | control | 753 | 254 | −0.09 | −0.13 | −0.15 | −0.15 | −0.18 | n/a (total <= 0) | −0.62 | −1.48 | +0.01 | −0.33 | 6.2 | 101% |
| BITO | control | 753 | 254 | +0.13 | +0.14 | +0.08 | +0.11 | +0.07 | 25% | +0.71 | −1.28 | +0.01 | −0.24 | 14.4 | 102% |

- The 1x funds and BITX (a 2x fund on bitcoin itself) show 0.1-0.2 bp: there is no bar-timing artefact at the t + 2 open. (Analyst C owns row D6; these three lines are part of D5.) What drift there is sits in stocks and in funds on stocks, not in copies of bitcoin.
- Ether-treasury names BMNR and SBET lead the IBIT-shock table; they are also in cell 22's ether set. Share of P0's summed drift by name: SBET 21%, BMNR 15%, HUT 14%, HOOD 11%, CLSK 10% (top 5 = 71%); IREN −6%, BLSH −4%, CIFR −3%, BTDR −2%.

## 6. The three cells that clear the DEV bar

| | cell 7 (IBIT 4-sigma, STK, 5 min) | cell 8 (IBIT 4-sigma, STK, 15 min) | cell 22 (ETHA 3-sigma, ether set, 5 min) |
|---|---|---|---|
| n / sessions / follower-rows | 325 / 161 / 5,030 | 325 / 161 / 5,030 | 832 / 262 / 3,535 |
| avg (day means) / per event / median | +4.75 / +4.29 / +2.46 | +7.69 / +4.52 / +7.60 | +2.98 / +2.25 / +1.76 |
| w/o best day / w/o top 2 / best-day share | +3.81 / +3.48 / 12% | +3.81 / +3.12 / 16% | +2.10 / +1.98 / 7% |
| day t (bar 2.52) | +2.69 | +2.67 | +3.03 |
| sessions positive | 54% | 53% | 56% |
| placebo level (unpaired) | +0.21 (t +0.21) | −0.82 (t −0.46) | +0.10 (t +0.15) |
| *exploratory:* up / down, avg (day t) | +3.61 (1.51) / +6.12 (1.96) | +5.65 (1.28) / +7.16 (1.56) | +3.89 (3.01) / +1.81 (1.38) |
| *exploratory:* first / second half of sessions | +3.46 (1.43) / +6.03 (2.35) | +3.05 (0.76) / +12.27 (2.99) | +3.77 (2.38) / +2.19 (1.88) |
| *exploratory:* raw carry (day t) | +4.37 (1.43) | +6.03 (1.09) | +2.13 (1.13) |
| *exploratory:* mean LR8-strict cost, follower leg | 13.4 bp | 13.4 bp | 8.5 bp |
| *exploratory:* raw carry − LR8-strict (day t) | **−9.04** (−2.96) | **−7.37** (−1.33) | **−6.15** (−3.26) |

- Cell 7 is the steadier of the two 4-sigma cells: both halves positive, both sides positive, 12 of 14 months positive per event. Cell 8 is the second half only (first half +3.05, t +0.76, negative w/o best day) and swings by month (−9.2 bp in February 2026 on 49 events, +35.4 bp in January 2026 on 25).
- Cell 22 is the cleanest statistically (7% best-day share, both halves, both sides, 11 of 14 full months positive) and the smallest: +3.0 bp against an 8.5 bp cost on one leg. The ether set is BMNR, SBET, ETHU, COIN, HOOD; SBET and ETHU are not easy-to-borrow.
- **None of the three is near its cost.** They are evidence of a short, small lag (matching the speed table), not of a trade.

## 7. Finalists I would nominate for the holdout (PREREG section 9: up to 2 DEV-passing cells with the highest day t other than P0, at most one per follower set; P0 always goes)

1. **Cell 2 (P0)**: goes by rule. DEV +1.82 bp, t +0.91, n 753 / 254 sessions, w/o best day +1.39, best-day share 20%. Expect a fail.
2. **Cell 22** (ETHA 1-minute 3-sigma, ether set, 5 minutes): highest day t (+3.03), n 832 / 262, w/o best day +2.10, w/o top 2 +1.98, best-day share 7%. Follower set ETH.
3. **Cell 7** (IBIT 1-minute 4-sigma, STK, 5 minutes): day t +2.69, n 325 / 161, w/o best day +3.81, w/o top 2 +3.48, best-day share 12%. Follower set STK. Cell 8 (t +2.67) is in the same follower set and is ranked below it by the rule; it is also the less stable one.

Honest expectation: holdout conditions 1-4 are open for cells 22 and 7; condition 5 (tradable after LR8-strict) looks out of reach on DEV for all three (drift 3-5 bp, costs 8-13 bp on one leg). The realistic best outcome is PROMISING ("a real lead, too small or too fast for costs").

## 8. Exploratory rows (post-hoc, counted, never finalists): 6

- X1: P0 by halves of its sessions (split at 2025-10-24): +0.46 bp (382 events / 127 sessions, t +0.15, w/o best day +0.15) and +3.19 bp (371 / 127, t +1.20, w/o best day +2.15).
- X2: up / down split of cells 7 and 8. X3: up / down split of cell 22. X4: raw carry minus LR8-strict for cells 7, 8, 22. X5: halves and months of cells 7, 8, 22 (all in section 6).
- X6: unpaired placebo level for all 24 cells (section 3 column; a by-product of the MDE step). Only the leveraged-fund cells have a placebo level away from zero (+2.1 / +2.7 / +2.9 bp, t +1.96 / +1.56 / +1.14).

## 9. What can be salvaged (optimistic reading, honest size)

- The lag is real in the speed table and has the right shape (1x funds 100%, stocks 91% at the entry, 97% five minutes later). It is worth 2-5 bp, a third to a fifth of the cost. As a stand-alone trade it is not there on DEV.
- Where it is largest: 4-sigma shocks, the treasury names (BMNR, SBET, MSTR), ether shocks into ether names, up shocks, the first 5 minutes. A possible use that needs no new trade: as a timing input for setups that already hold these names (enter with, not against, a fresh 4-sigma crypto shock), which would need its own pre-registration.
- Not supported on DEV: miners as the slow leg, 5-minute shocks, anything at 30 minutes in miners, down shocks at 15-30 minutes, the leveraged funds (drift equals their placebo level).

## 10. Reproduce

```
S=/home/user/kh03-scratch; cd research/kestrel/runs/2026-12-28-KH-crypto-equity-lead/analyst_a
$S/venv/bin/python analyst_a.py --scratch $S --out .
$S/venv/bin/python analyst_a_expl.py $S
```
Event counts were asserted equal to the builder's `shocks_dev` counts for all 24 cells. Nothing was committed.
