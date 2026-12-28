Educational only — not financial advice

# KH-02 Mid-session single-stock news — ANALYST A (primary test, DEVELOPMENT block only)

**In plain words.**
1. FAILURES FIRST: on the development block a headline adds nothing to an equal-size move. The primary test (P0) excess is -0.0003 ATR over 60 minutes, day t -0.08; 0 of 24 gated cells reach the bar (day t >= 2.52), the best is +1.41.
2. The test was not blind: it could see an excess of about 0.010 ATR (3.2 bp, 0.04R), half the round-trip cost. Nothing that size is there.
3. Traded as written (T1), headline events lose -0.079R a trade after costs (before costs +0.014R); the no-news controls lose the same (-0.080R).
4. Capture: a headline flags about 1 in 150 of the day's top-50 movers before the bulk of the move (0.34 of 50 a session), no better than chance.
5. What is left to carry forward: nothing passes; the freeze is "P0 only" on the holdout. Two weak, un-gated leads are listed in section 8 (analyst-line moves fade; LEGAL headlines), neither is evidence.

Source of every number: bar study on **2-year history bars** (DEV sessions 2026-05-14..09-30, 93 scored sessions), headlines from the Alpaca news API (fiscal.ai). Not Live trades, not the MCF backtest engine. Costed numbers: engine **"KH-02 bar-return event study with costs"** (builder columns; nothing re-simulated here). Only `events_dev`, `controls_dev`, `catalogue_dev`, `pool_dev` were opened; no holdout or combined file. Other analysts' files were not read.

Code: `code/analyst_a.py` (sha256 `40af44c0a99b`...), output `analyst_a/results.json`, `analyst_a/mde_first.json` (written before any event mean was computed).

## 1. Failures and caveats (read before the tables)

- **P0 fails on DEV**: excess -0.0003 ATR (+0.44 bp), day t -0.08, negative without the best day (-0.0011) and without the top 2 (-0.0023). Both halves of DEV are flat (first 46 sessions -0.0004, t -0.07; last 47 -0.0003, t -0.05). 54% of sessions have a positive excess.
- **No cell passes the freeze bar.** 12 of 24 cells have a positive excess, 12 negative: what chance gives. Highest day t +1.41 (HARD, |X| >= 0.20, 15 minutes, 171 events, best-day share 71%, negative w/o top 2 days). Lowest −2.15 (ANALYST, |X| >= 0.10, 15 minutes).
- **After costs every gated cell but one is negative** on the event's own raw carry minus LR8-strict (the exception, ANALYST / >= 0.20 / 60, is +0.7 bp with day t +0.06 and −8.6 bp w/o top 2 days). T1 is negative after costs in all 24 cells.
- **Stale stamps (PREREG falsifier b) is what the data look like**: the median share of the batch-window move X that was made BEFORE the stamp minute is 94%; in 96% of P0 events more than half of X came before the stamp. The "reaction" is mostly a move that preceded the batch stamp, so there is little reason to expect it to behave differently from a no-news move. (Feature only, no forward data; the stamp-honesty pass owns this.)
- **The study is in effect "after the 14:01 and 11:01 batches"**: 1,096 of 1,842 P0 events are in the 14:00 batch, 449 in the 11:00 batch. Per-batch rows are in section 6; none stands out.
- **Matching is on size, clock, sign and terciles only.** Events are larger names than their controls on average (mean dollar volume $683M vs $507M; same tercile). Mean |X| 0.183 vs 0.180, ATR% 3.6% vs 3.8%, entry minute identical, median turnover 0.37 vs 0.38. Mean controls per event 3.98; 6.4% of P0-size events had no control and are dropped (1,968 -> 1,842).
- "No headline in this feed" is not "no news"; any contamination pulls the excess toward zero (PREREG caveat). December-2026 name list on May-September sessions (survivorship) and a survivor-biased bar tier.
- Best-day share is shown as "n/a (total <= 0)" when the summed excess is not positive, and can exceed 100% when the total is a small positive number.
- Statistic convention: "excess" and day t = mean and t of the PER-SESSION mean (PREREG section 6, `mcf.analytics.robust.day_t`); "avg per event", "w/o best day", "w/o top 2 days", "best-day share" follow `mcf/analytics/robust.py` (sessions ranked by their summed excess, per-event average of the rest).
- D15 (earnings days) has 7 matched events on 6 sessions: unreadable. D17's split uses `fresh_share` as built.

## 2. Minimum detectable effect (filled before any event mean)

Placebo: for each P0 event, its rank-1 control minus the mean of its other controls (1,672 pairs, 93 sessions). MDE = 2.49 × sd of the per-session mean ÷ sqrt(sessions), 80% power, one-sided 5%. 1 ATR = 312 bp of price (median P0 event); 1R = 0.25 ATR.

| horizon | sd of day mean (placebo, ATR) | MDE ATR | MDE bp | MDE R | placebo mean | placebo day t |
|---|---|---|---|---|---|---|
| 5 | 0.0132 | 0.0034 | 1.1 | 0.014 | +0.0012 | +0.91 |
| 15 | 0.0224 | 0.0058 | 1.8 | 0.023 | -0.0015 | -0.65 |
| 30 | 0.0307 | 0.0079 | 2.5 | 0.032 | +0.0004 | +0.11 |
| 60 | 0.0401 | 0.0104 | 3.2 | 0.041 | +0.0008 | +0.20 |
| close | 0.0737 | 0.0190 | 5.9 | 0.076 | -0.0042 | -0.55 |

- Round-trip cost on P0 events: **LR8-strict 6.5 bp mean (5.2 median) = 0.084R = 0.0210 ATR**; LR8 3.1 bp = 0.040R = 0.0099 ATR. Spread proxy (median 1-minute range before the decision) 7.2 bp.
- **P0 at 60 minutes: MDE 0.0104 ATR < cost 0.0210 ATR.** An excess the size of the round-trip cost would be visible (about 5 standard errors); the run is NOT underpowered for P0 (rule: underpowered if MDE > 2 × cost = 0.042).
- The realised sd of the event day-mean excess matches the placebo (0.0373 vs 0.0401), so the P0 MDE stands at 0.0096-0.0104 ATR.
- Sub-cells are much weaker (realised MDE, 60 minutes): ALL >= 0.20: 0.028 ATR; HARD >= 0.10: 0.018; HARD >= 0.20: 0.047; ANALYST >= 0.10: 0.026; ANALYST >= 0.20: 0.056. The >= 0.20 cells cannot see a cost-sized effect (only an excess of 1.3-2.7 costs would show there); P0 to CLOSE (0.019) is just under one cost.
- HOLDOUT with 53 sessions (same sd): MDE about 0.0137 ATR (4.3 bp, 0.055R), still below one cost.
- Placebo control-vs-control excess is ~0 at every horizon (day t inside ±1.0; skeptic item 5 bar ±1.5).

## 3. The 24 gated cells (DEV, follow direction, excess = event adj carry − mean of its matched controls, ATR units)

DEV bar: day t >= 2.52, excess > 0 w/o top 2 days, best-day share < 50%, >= 150 events on >= 40 sessions. **Cells passing: 0.**
Columns "event carry" / "control carry" are market-adjusted, ATR units, mean of day means. "raw bp" is the event's own signed raw carry before costs; next to it the same minus LR8-strict (per-event cost, mean 6.0-6.5 bp = 0.082-0.086R). T1 = stop 1R (0.25 ATR), time exit at the cell's horizon, LR8-strict plus stop-fill cost.

| cell | n | sessions | excess (mean of day means, ATR) | avg per event | w/o best day | w/o top 2 days | best-day share | day t | event carry | control carry | raw bp | raw − strict cost bp | T1 net R | T1 day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| ALL / >=0.10 / 15 | 1842 | 93 | -0.0037 | -0.0029 | -0.0037 | -0.0042 | n/a (total <= 0) | -1.60 | -0.0028 | +0.0009 | -0.7 | -7.2 | -0.097 | -8.74 |
| ALL / >=0.10 / 30 | 1842 | 93 | -0.0038 | -0.0021 | -0.0030 | -0.0038 | n/a (total <= 0) | -1.37 | -0.0042 | -0.0003 | -2.1 | -8.7 | -0.104 | -8.44 |
| ALL / >=0.10 / 60 | 1842 | 93 | -0.0003 | +0.0003 | -0.0011 | -0.0023 | 425% | -0.08 | +0.0048 | +0.0051 | +1.6 | -4.9 | -0.079 | -4.60 |
| ALL / >=0.10 / close | 1842 | 93 | -0.0066 | -0.0077 | -0.0094 | -0.0112 | n/a (total <= 0) | -0.86 | +0.0026 | +0.0093 | +2.7 | -3.8 | -0.103 | -4.02 |
| ALL / >=0.20 / 15 | 498 | 90 | +0.0053 | +0.0030 | +0.0016 | +0.0004 | 49% | +0.76 | -0.0002 | -0.0055 | +0.3 | -5.7 | -0.091 | -3.38 |
| ALL / >=0.20 / 30 | 498 | 90 | +0.0061 | +0.0063 | +0.0034 | +0.0017 | 46% | +0.66 | +0.0004 | -0.0057 | -0.7 | -6.7 | -0.100 | -2.85 |
| ALL / >=0.20 / 60 | 498 | 90 | +0.0077 | +0.0109 | +0.0068 | +0.0050 | 39% | +0.68 | +0.0128 | +0.0051 | +3.6 | -2.5 | -0.068 | -1.42 |
| ALL / >=0.20 / close | 498 | 90 | -0.0027 | +0.0019 | -0.0028 | -0.0075 | 244% | -0.14 | +0.0042 | +0.0069 | +3.1 | -2.9 | -0.096 | -1.49 |
| HARD / >=0.10 / 15 | 618 | 91 | -0.0019 | -0.0004 | -0.0016 | -0.0026 | n/a (total <= 0) | -0.41 | -0.0024 | -0.0005 | +0.2 | -6.3 | -0.098 | -5.02 |
| HARD / >=0.10 / 30 | 618 | 91 | -0.0021 | +0.0019 | +0.0007 | -0.0006 | 65% | -0.36 | -0.0050 | -0.0029 | -0.8 | -7.2 | -0.099 | -4.43 |
| HARD / >=0.10 / 60 | 618 | 91 | +0.0039 | +0.0058 | +0.0043 | +0.0028 | 27% | +0.53 | +0.0093 | +0.0054 | +3.8 | -2.6 | -0.053 | -1.82 |
| HARD / >=0.10 / close | 618 | 91 | +0.0050 | +0.0062 | +0.0033 | +0.0004 | 48% | +0.40 | +0.0083 | +0.0033 | +4.8 | -1.6 | -0.070 | -1.73 |
| HARD / >=0.20 / 15 | 171 | 80 | +0.0164 | +0.0044 | +0.0013 | -0.0008 | 71% | +1.41 | +0.0050 | -0.0114 | +1.6 | -4.2 | -0.082 | -1.86 |
| HARD / >=0.20 / 30 | 171 | 80 | +0.0160 | +0.0140 | +0.0113 | +0.0086 | 22% | +1.06 | +0.0014 | -0.0146 | -1.4 | -7.2 | -0.092 | -1.64 |
| HARD / >=0.20 / 60 | 171 | 80 | +0.0076 | +0.0076 | +0.0046 | +0.0017 | 40% | +0.40 | +0.0121 | +0.0044 | +1.9 | -3.9 | -0.075 | -1.14 |
| HARD / >=0.20 / close | 171 | 80 | +0.0185 | +0.0098 | +0.0035 | -0.0025 | 65% | +0.64 | +0.0263 | +0.0078 | +4.9 | -0.9 | -0.116 | -1.30 |
| ANALYST / >=0.10 / 15 | 456 | 89 | -0.0138 | -0.0054 | -0.0074 | -0.0089 | n/a (total <= 0) | -2.15 | -0.0088 | +0.0050 | -2.8 | -9.2 | -0.124 | -5.46 |
| ANALYST / >=0.10 / 30 | 456 | 89 | -0.0157 | -0.0063 | -0.0082 | -0.0098 | n/a (total <= 0) | -2.08 | -0.0110 | +0.0047 | -6.6 | -13.0 | -0.134 | -4.53 |
| ANALYST / >=0.10 / 60 | 456 | 89 | -0.0078 | -0.0081 | -0.0098 | -0.0116 | n/a (total <= 0) | -0.73 | -0.0048 | +0.0030 | -3.4 | -9.8 | -0.119 | -2.63 |
| ANALYST / >=0.10 / close | 456 | 89 | -0.0245 | -0.0321 | -0.0375 | -0.0402 | n/a (total <= 0) | -1.58 | -0.0064 | +0.0180 | -4.3 | -10.7 | -0.188 | -2.88 |
| ANALYST / >=0.20 / 15 | 126 | 64 | +0.0154 | +0.0073 | +0.0044 | +0.0019 | 44% | +1.27 | +0.0062 | -0.0093 | +5.3 | -0.7 | -0.074 | -1.39 |
| ANALYST / >=0.20 / 30 | 126 | 64 | +0.0004 | +0.0049 | +0.0011 | -0.0024 | 79% | +0.02 | -0.0058 | -0.0062 | -2.3 | -8.3 | -0.129 | -1.73 |
| ANALYST / >=0.20 / 60 | 126 | 64 | +0.0202 | +0.0190 | +0.0138 | +0.0098 | 28% | +0.90 | +0.0154 | -0.0048 | +6.6 | +0.7 | -0.057 | -0.61 |
| ANALYST / >=0.20 / close | 126 | 64 | -0.0212 | -0.0202 | -0.0337 | -0.0419 | n/a (total <= 0) | -0.60 | -0.0067 | +0.0146 | +3.0 | -3.0 | -0.166 | -1.31 |

P0 detail (ALL / >= 0.10 / 60): excess +0.44 bp; event raw carry +1.6 bp before costs (day t +1.01); after LR8 -1.4 bp; after LR8-strict -4.9 bp (day t -3.04; w/o best day -5.4, w/o top 2 -5.9). 727 symbols. Top 5 symbols by summed excess: SPOT +1.54, AS +1.13, CRL +1.07, ASX +0.98, OMC +0.77 against a total of +0.59 and a sum of absolute symbol totals of 140.8: no name carries anything.

## 4. Descriptive rows D1-D17 (no gate; all at P0's size and 60 minutes unless said)

| cell | n | sessions | excess (mean of day means, ATR) | avg per event | w/o best day | w/o top 2 days | best-day share | day t | event carry | control carry | raw bp | raw − strict cost bp | T1 net R | T1 day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 class EARN | 94 | 58 | +0.0141 | +0.0208 | +0.0171 | +0.0130 | 20% | +0.86 | +0.0011 | -0.0129 | -5.9 | -11.8 | -0.066 | -0.89 |
| D2 class MNA | 78 | 53 | -0.0215 | -0.0165 | -0.0231 | -0.0295 | n/a (total <= 0) | -1.04 | -0.0004 | +0.0210 | -5.6 | -12.4 | -0.138 | -1.56 |
| D3 class OFFER | 30 | 26 | +0.0187 | +0.0155 | -0.0009 | -0.0080 | 106% | +0.84 | +0.0169 | -0.0017 | -4.5 | -11.9 | -0.144 | -1.39 |
| D4 class FDA | 55 | 43 | -0.0090 | -0.0083 | -0.0177 | -0.0252 | n/a (total <= 0) | -0.28 | +0.0040 | +0.0131 | +3.5 | -3.1 | -0.051 | -0.43 |
| D5 class LEGAL | 45 | 36 | +0.0440 | +0.0377 | +0.0267 | +0.0175 | 31% | +1.56 | +0.0456 | +0.0017 | +22.9 | +14.2 | +0.083 | +0.88 |
| D6 class ANALYST | 456 | 89 | -0.0078 | -0.0081 | -0.0098 | -0.0116 | n/a (total <= 0) | -0.73 | -0.0048 | +0.0030 | -3.4 | -9.8 | -0.119 | -2.63 |
| D7 class DEAL | 316 | 87 | +0.0018 | +0.0037 | +0.0007 | -0.0017 | 83% | +0.16 | +0.0079 | +0.0061 | +7.9 | +1.8 | -0.025 | -0.61 |
| D8 class OTHER | 768 | 92 | -0.0008 | +0.0009 | -0.0005 | -0.0018 | 156% | -0.12 | +0.0049 | +0.0056 | +2.5 | -4.1 | -0.075 | -3.15 |
| D9 h=5min | 1842 | 93 | -0.0006 | -0.0004 | -0.0008 | -0.0011 | n/a (total <= 0) | -0.40 | -0.0023 | -0.0017 | -0.8 | -7.3 | -0.095 | -14.95 |
| D10 long (up-move) events | 882 | 93 | -0.0046 | -0.0034 | -0.0054 | -0.0069 | n/a (total <= 0) | -0.75 | -0.0087 | -0.0041 | -2.2 | -8.7 | -0.134 | -5.27 |
| D11 short (down-move) events | 960 | 93 | +0.0036 | +0.0038 | +0.0024 | +0.0010 | 37% | +0.59 | +0.0125 | +0.0089 | +3.2 | -3.2 | -0.045 | -1.52 |
| D12 short events, ETB names | 956 | 93 | +0.0035 | +0.0034 | +0.0020 | +0.0006 | 41% | +0.57 | +0.0122 | +0.0088 | +3.1 | -3.3 | -0.045 | -1.55 |
| D13 headline only  / X / <0.10 | 2997 | 93 | -0.0006 | +0.0002 | -0.0006 | -0.0013 | 337% | -0.19 | +0.0030 | +0.0036 | -0.2 | -7.0 | -0.076 | -5.49 |
| D14 volume-matched control | 1479 | 93 | -0.0011 | -0.0033 | -0.0047 | -0.0057 | n/a (total <= 0) | -0.24 | +0.0049 | +0.0060 | +1.6 | -5.0 | -0.078 | -4.21 |
| D15 earnings symbol-sessions | 7 | 6 | +0.1396 | +0.1359 | +0.0664 | -0.0247 | 58% | +0.96 | +0.0779 | -0.0617 | +30.2 | +24.1 | -0.164 | -0.30 |
| D16 decision delayed 5 min | 1939 | 93 | +0.0005 | +0.0007 | -0.0010 | -0.0021 | 244% | +0.11 | +0.0026 | +0.0021 | -0.8 | -7.3 | -0.084 | -4.58 |
| D17a fresh >= 50% in last 10 min | 473 | 93 | -0.0027 | -0.0032 | -0.0061 | -0.0076 | n/a (total <= 0) | -0.29 | +0.0006 | +0.0033 | -0.2 | -6.6 | -0.079 | -1.81 |
| D17b fresh < 50% | 1369 | 93 | -0.0003 | +0.0015 | -0.0006 | -0.0017 | 137% | -0.07 | +0.0053 | +0.0056 | +1.8 | -4.8 | -0.081 | -4.51 |

- **By side (D10-D12):** up-move events −0.0046 (t −0.75), down-move events +0.0036 (t +0.59), ETB-only shorts the same (956 of 960 are ETB). No side effect.
- **By class (D1-D8):** nothing beyond noise. LEGAL is the largest (+0.044 ATR, t +1.56, 45 events on 36 sessions; raw +22.9 bp, T1 +0.083R with t +0.88): too few events, one of 8 classes, not gated. ANALYST is negative (−0.008, t −0.73), in line with NEWSMID's sign (−0.024, t −1.83).
- **D9:** nothing in the first 5 minutes (−0.0006, t −0.40). **D16:** waiting 5 minutes changes nothing (+0.0005, t +0.11). **D14:** volume-matched controls give the same answer (−0.0011, t −0.24). **D13:** a headline without a move means nothing either (−0.0006, t −0.19, 2,997 events). **D17:** "fresh" moves (>= 50% of X in the last 10 minutes) are no better (−0.0027 vs −0.0003).
- Mechanism check (PREREG falsifier d): the excess is not larger for HARD than for ANALYST in a way that survives (HARD +0.0039 t +0.53; ANALYST −0.0078 t −0.73; difference inside noise), and not reliably larger for the big-move bucket (ALL >= 0.20: +0.0077, t +0.68; S1 0.10-0.20: −0.0048, t −1.07).

## 5. Trade form T1 on P0 (engine "KH-02 bar-return event study with costs"; 1R = 0.25 × ATR14; LR8-strict 6.5 bp = 0.084R mean, plus max($0.02, 4 bp) on stopped trades)

| row | n | sessions | mean of day means | avg per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| events, after costs | 1842 | 93 | -0.079 | -0.076 | -0.086 | -0.090 | n/a (total <= 0) | -4.60 |
| events, before costs | 1842 | 93 | +0.014 | +0.017 | +0.007 | +0.003 | 60% | +0.82 |
| matched controls, after costs | 1842 | 93 | -0.080 | -0.081 | -0.086 | -0.090 | n/a (total <= 0) | -6.18 |
| matched controls, before costs | 1842 | 93 | +0.011 | +0.010 | +0.004 | +0.001 | 57% | +0.86 |
| events minus controls, after costs | 1842 | 93 | +0.001 | +0.006 | +0.001 | -0.004 | 89% | +0.08 |

Stopped: 13.2% of events, 12.9% of controls. Before costs the trade is worth about +0.014R with one day (2026-09-16) making 60% of it; costs of 0.084R+ take it to −0.079R. Following a mid-session move for an hour is a cost-loser with or without a headline.

## 6. Exploratory, NOT counted toward a pass (10 extra configurations; all at 60 minutes unless said)

| cell | n | sessions | excess (mean of day means, ATR) | avg per event | w/o best day | w/o top 2 days | best-day share | day t | event carry | control carry | raw bp | raw − strict cost bp | T1 net R | T1 day t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X1 size bucket S1 0.10-0.20 | 1344 | 93 | -0.0048 | -0.0036 | -0.0046 | -0.0056 | n/a (total <= 0) | -1.07 | -0.0007 | +0.0041 | -0.0 | -6.6 | -0.095 | -4.51 |
| X2 batch 10:00-10:30 | 146 | 75 | +0.0115 | +0.0108 | +0.0063 | +0.0019 | 42% | +0.64 | +0.0079 | -0.0036 | -7.1 | -13.9 | -0.129 | -1.77 |
| X2 batch 11:00 | 449 | 92 | -0.0031 | -0.0049 | -0.0081 | -0.0100 | n/a (total <= 0) | -0.28 | +0.0118 | +0.0149 | +1.5 | -3.6 | -0.065 | -1.64 |
| X2 batch 11:30-13:30 | 151 | 77 | -0.0152 | -0.0104 | -0.0134 | -0.0159 | n/a (total <= 0) | -1.14 | -0.0118 | +0.0034 | -4.7 | -12.1 | -0.160 | -3.23 |
| X2 batch 14:00-14:30 | 1096 | 92 | +0.0015 | +0.0026 | +0.0015 | +0.0004 | 43% | +0.26 | +0.0004 | -0.0011 | +2.6 | -4.3 | -0.077 | -3.36 |
| X3 controls = no item up to decision (skeptic 4) | 1849 | 93 | -0.0001 | +0.0008 | -0.0005 | -0.0017 | 168% | -0.03 | +0.0046 | +0.0047 | +1.6 | -4.9 | -0.079 | -4.63 |
| X4 P0 with >= 3 controls | 1485 | 93 | -0.0027 | -0.0014 | -0.0028 | -0.0041 | n/a (total <= 0) | -0.58 | +0.0047 | +0.0074 | +0.2 | -6.3 | -0.092 | -4.70 |
| X5 P0 outcomes clipped at +-3 ATR | 1842 | 93 | -0.0003 | +0.0003 | -0.0011 | -0.0023 | 425% | -0.08 | +0.0048 | +0.0051 | +1.6 | -4.9 | -0.079 | -4.60 |
| X6 long events to CLOSE | 882 | 93 | -0.0051 | -0.0073 | -0.0111 | -0.0130 | n/a (total <= 0) | -0.43 | -0.0239 | -0.0188 | -8.6 | -15.1 | -0.231 | -5.39 |
| X7 short events to CLOSE | 960 | 93 | -0.0086 | -0.0080 | -0.0106 | -0.0131 | n/a (total <= 0) | -0.81 | +0.0188 | +0.0275 | +7.8 | +1.4 | -0.030 | -0.72 |

- X1/X2 answer the lens question "by reaction size and clock time": no bucket and no batch hour has |day t| above 1.2.
- X3 (controls defined by "no item up to the decision" only, skeptic item 4): same answer as P0, so the "no item until 16:00" rule creates no visible look-ahead effect.
- X5: clipping outcomes at ±3 ATR changes nothing (no outlier beyond it).
- X7: down-move events drift further to the close (+0.019 ATR market-adjusted) but their no-news controls drift more (+0.028): a general afternoon continuation of down-moves in this sample, not a headline effect.

## 7. Move Hunt capture (descriptive; catalogue = rebuilt top 25 long + 25 short per session, 93 DEV sessions)

**C1 recall** ("headline-flagged" = non-earnings first-headline event with decision minute before the move's extreme and >= half of the move still to come). Base rate = the same flag over ALL ranked symbol-sides of the catalogue universe that session (a mover is flagged no more often than any name).

| row | flagged per session | recall | base rate | lift | day t (recall − base) | sessions with any flag |
|---|---|---|---|---|---|---|
| any event, all 50 names | 0.34 of 50.0 | 0.69% | 0.89% | 0.78 | -1.65 | 26 of 93 |
| direction-matched, |X| >= 0.10 | 0.13 of 50.0 | 0.26% | 0.16% | 1.66 | +1.41 | 11 of 93 |
| any event, lab-universe names only | 0.34 of 39.3 | 0.83% | 1.18% | 0.71 | -2.44 | 26 of 93 |
| direction-matched, lab-universe names only | 0.13 of 39.3 | 0.33% | 0.21% | 1.63 | +1.36 | 11 of 93 |
| (reference) had a first headline at any time that day | 2.41 of 50.0 | 4.82% | 4.50% | 1.07 | +0.86 | 83 of 93 |

A headline flags 0.34 of the day's 50 big movers in advance (0.69%); 67 of 93 sessions flag none. 2.4 of the 50 had a mid-session first headline at all, the same rate as any other name (4.8% vs 4.5%). The timing explains it: the median catalogue move is decided at 10:10, 72% before 11:00, and 86% have already reached their extreme before the 14:03 decision minute, where 60% of the headline events sit.

**C2 precision** (label = forward 90-minute move from the decision, either side, >= that session's 25th-ranked catalogue move; events restricted to catalogue-universe names; base = no-news, feed-covered catalogue-universe names at the same decision minute).

| events | n | sessions | precision | base rate (same minute, no news) | base rate, no news and |X| >= 0.10 | matched controls | lift (ratio of means) | day t vs base | day t vs controls |
|---|---|---|---|---|---|---|---|---|---|---|
| headline only, |X| < 0.10 | 3270 | 93 | 0.36% | 0.17% | 0.35% | 0.06% | 2.14 | +1.24 | +1.95 |
| |X| >= 0.10 | 1884 | 93 | 0.38% | 0.20% | 0.35% | 0.14% | 1.84 | +1.22 | +1.66 |

- Precision is 0.36-0.38%: 16 label-1 events out of 5,154 in 93 sessions. The lift ratio (1.8-2.1) rests on 7 and 9 events; day t vs the base rate is +1.2, vs matched controls +1.7 to +1.9. The per-session mean ratio (7.1 and 2.1) is unstable for the same reason and should not be quoted.
- T1 (60-minute exit, after LR8-strict) on these event sets: headline-only -0.071R (n 3,270, 93 sessions, avg per trade -0.062, w/o best day -0.065, w/o top 2 -0.067, best-day share n/a, day t -5.02; before costs +0.010R); |X| >= 0.10 -0.089R (n 1,884, 93 sessions, avg -0.083, w/o best day -0.090, w/o top 2 -0.094, best-day share n/a, day t -5.15; before costs +0.001R).
- The T1 R of the 16 label-1 events themselves is a hindsight number (the label is the outcome) and is left in `results.json` only.
- Capture verdict (descriptive): mid-session headlines from this feed do not find the day's movers in numbers. 0.34 of 50 a session is not a Move Hunt source.

## 8. What can be salvaged (optimistic, honest)

- **Nothing reaches a gate.** The two shapes below are leads for a future pre-registration at most, post-hoc here:
  1. *Analyst-line moves fade in the first 15-30 minutes*: ANALYST / >= 0.10: −0.014 ATR at 15 minutes (t −2.15), −0.016 at 30 (t −2.08), same sign as NEWSMID. A fade of 0.014 ATR is about 4 bp, below the 6.3 bp LR8-strict cost: not tradable as a fade either; at best a "do not chase analyst-line moves" filter idea.
  2. *LEGAL headlines* (D5): +0.044 ATR, t +1.56, 45 events. Too few to mean anything; the holdout pass will show D5 once (about 9 events there: unreadable).
- The clean, useful result is the null with power: at 0.010 ATR resolution, a mid-session fiscal.ai headline adds nothing to an equal move, at any horizon, size, side, class set or batch hour, and waiting 5 minutes or matching volume does not change that. The likely reason is the stamp: 94% of the move precedes it.

## 9. Configurations tried

- Pre-registered: **44** (24 gated cells + D1-D17 + T1 + 2 capture counts). D17 is one configuration shown as two halves.
- Exploratory, not counted toward a pass: **10** (X1 size bucket S1; X2 four batch-hour groups; X3 S4 controls; X4 >= 3 controls; X5 clipped; X6 / X7 side to CLOSE).
- **Total scored by this analyst: 54.** News-family count after this analyst: 147 + 54 = 201 (PREREG's 191 + 10 exploratory).
- Freeze: see `FROZEN.md` (no finalist; holdout scored once on P0 only).
