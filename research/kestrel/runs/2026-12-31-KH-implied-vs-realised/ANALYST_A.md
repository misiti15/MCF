Educational only — not financial advice

# KH-09 ANALYST A — SIZE: realised 09:50 -> close move against the option-implied move, DEV only

Written 2026-12-31 about 17:15-17:40 ET by the lane A analyst. **DEV-score only (175 sessions, 2025-09-09 ..
2026-05-21). No `*_holdout` file and no un-suffixed outcome file was opened.** Source of every number: a **bar
study** (2-year history bars + Alpaca option bars, OPRA 1-minute trade prints; DEV has no Live session bars).
Not Live trades, not a 2-year backtest, not Shadow, not Session replay. Prior carried: **options as an MCF
overlay: 0 of 206 cells** (`research/options_1206/REPORT.md`). MCF trades stock; nothing here is a setup, gate,
filter, hedge or sizing tilt. Alpaca / MarcoFlow requests by this analyst: 0. Locked block: not read (asserted).

Units: Q = realised |move| / implied move (capped at 5); X = Q − 1. X = 0 means the name moved exactly what its
straddle charged, before any cost. Lane A has no cost line (no trade in it): every number is BEFORE option
costs; the after-cost trade is lane C.

## 1. Failures and problems first

1. **The flagged names do NOT beat their price. A4 (level) = −0.005, day t −0.20** (1,757 name-sessions, 173
   sessions; w/o best day −0.013). Flagged names realise 1.00 x their implied move on average, median 0.82, and
   42% of them beat it. A straddle buyer starts at zero before the spread. The pre-registered check S4 (A4 > 0
   on DEV) already fails on DEV, so **the best SIZE verdict still reachable is PROMISING, never PASS**
   ("less over-priced than other names, still not above the price").
2. **The clean same-day line A2 misses the DEV t bar by a hair: +0.168, day t 2.71 against 2.72** (carry t
   3.45; 345 names, 36 sessions). It is positive (all S5 asks), but it is a third smaller than A1 and thin.
3. **The big A1 number is mostly the controls being over-priced, and part of it may be a model artefact.**
   Matched controls realise only 0.76 x their implied move (X −0.240); all unflagged optionable names 0.83.
   A1 grows with time to expiry: +0.156 same-day, +0.213 at 1-2 sessions, +0.307 at 3+ sessions. For a
   straddle that expires later, the time rule R1 hands today a share of events priced for later days (earnings
   later in the week): that pushes controls' X down. DEV has no earnings calendar, so this cannot be split on
   DEV; the HOLDOUT rows DA13 (no earnings names) and DA12 will show it. Treat +0.16 to +0.17 (same-day,
   no model) as the honest size of the effect, not +0.24.
4. **The matching is not exact on price:** flagged names still carry a 3.4% higher implied move than their
   controls (ln IM gap +0.034, post-hoc PH4c) and +0.06 ATR more (PH4b). This works AGAINST A1 (a higher price
   to beat), so it does not inflate it.
5. **The repricing story (mechanism M2) is not what DEV shows.** Flagged names' volatility is 9% LOWER than
   yesterday's against their controls (DA8 −0.091, day t −6.35), not higher. The list is full of names whose
   event already happened (gap, heavy open): the option price fell from yesterday and the name still moves a
   full implied move. The stale control is missing for half the pairs (849 of 1,751 have yesterday's value on
   both sides).
6. **Coverage is thin:** 1,761 of 8,750 flagged name-sessions (20%) have a valid 09:50 straddle; 10 a session.
   Everything below describes the optionable fifth of the list (bigger, more liquid names), not the list.
7. Sub-rows with the 3-names-a-session rule lose many sessions (rank bands 93-141 sessions, lists 14-165);
   the 1-name versions are shown post-hoc beside them.
8. Option prices are trade prints inside 09:45-09:49, not quotes; an implied move from a stale or one-sided
   print is noise in Q. VWAP legs (DA2) give the same answer (+0.221).

## 2. MDE line (PREREG 6, printed before any cell)

Control-against-control (DA10): per-session sd 0.271 over 173 sessions -> **MDE = 2.49 x sd / sqrt(sessions) =
0.051** in units of the implied move. DA10 itself: +0.017, day t 0.80 (inside ± 0.03: the matcher is clean).

## 3. Gated cells (DEV-score; DEV t bar 2.72 on both the day-clustered t and the carry t)

| cell | n | sessions | mean | w/o best day | w/o top 2 | best-day share | day t | carry t | levels (flagged / controls) | DEV bar |
|---|---|---|---|---|---|---|---|---|---|---|
| **A1** X flagged − controls, R1 | 1,751 | 173 | **+0.236** | +0.230 | +0.223 | 3% | **8.00** | 8.21 | −0.004 / −0.240 | clears; ≥ +0.05 floor |
| A2 same-day X0, no model | 345 | 36 | +0.168 | +0.152 | +0.138 | 12% | 2.71 | 3.45 | +0.007 / −0.160 | > 0; t bar missed (2.71) |
| A3 share beating the price, points | 1,751 | 173 | +14.3 | +14.0 | +13.7 | 3% | 8.02 | 8.16 | 42.3% / 28.0% | clears |
| **A4** level, mean X of flagged | 1,757 | 173 | **−0.005** | −0.013 | −0.020 | n/a (sum < 0) | −0.20 | −0.25 | — | **fails (not > 0)** |

Sessions left out by the 3-name rule: 2 (A1, A3, A4), 5 of 41 (A2; a 2-name minimum gives the same 36 sessions).
A1 worst session −0.77, best session 2025-12-02.

## 4. Descriptive rows (no gate; none can be a finalist)

| row | n | sessions | mean | w/o best | w/o top 2 | best-day share | day t | carry t | levels (flagged / controls) |
|---|---|---|---|---|---|---|---|---|---|
| DA1 A1 under R2 (calendar clock) | 1,751 | 173 | +0.330 | +0.320 | +0.312 | 4% | 7.86 | 8.02 | +0.408 / +0.078 |
| DA2 A1 with VWAP legs | 1,574 | 171 | +0.221 | +0.214 | +0.207 | 4% | 7.17 | 7.29 | −0.030 / −0.251 |
| DA3 A1, other matching (ATR x price tercile, nearest volume) | 1,747 | 173 | +0.197 | +0.190 | +0.182 | 4% | 6.92 | 7.13 | −0.004 / −0.201 |
| DA4 A1 uncapped | 1,751 | 173 | +0.237 | +0.230 | +0.223 | 4% | 7.97 | 8.25 | −0.003 / −0.240 |
| DA5 largest excursion / implied move | 1,751 | 173 | +0.327 | +0.322 | +0.317 | 2% | 11.62 | 12.55 | 1.56 / 1.23 |
| DA7a stale A4 (yesterday's volatility) | 931 | 149 | −0.057 | −0.073 | −0.081 | n/a | −1.66 | −1.59 | today's A4, same names: +0.014 |
| DA7b stale A1 (same pairs) | 849 | 142 | +0.198 | +0.184 | +0.177 | 8% | 4.84 | 4.65 | today's A1, same pairs: +0.255 |
| DA8 repricing ln(σ / σ yesterday) | 849 | 142 | −0.091 | −0.094 | −0.096 | n/a | −6.35 | −4.06 | −0.095 / −0.004 |
| DA9 shuffled-session placebo (20 seeds) | 989 a seed | — | **+0.019** | — | — | — | — | — | seed sd 0.021, range −0.033 .. +0.049; 8% of A1 |
| DA10 control against control | 1,748 | 173 | +0.017 | +0.012 | +0.008 | 27% | 0.80 | 0.74 | −0.229 / −0.246 |
| DA11 rank 1-10 | 387 | 93 | +0.247 | +0.225 | +0.207 | 10% | 4.34 | 4.21 | −0.012 / −0.259 |
| DA11 rank 11-25 | 421 | 98 | +0.202 | +0.190 | +0.177 | 7% | 3.92 | 5.61 | −0.055 / −0.258 |
| DA11 rank 26-50 | 691 | 141 | +0.213 | +0.207 | +0.201 | 3% | 6.28 | 6.52 | −0.013 / −0.226 |
| DA12 same-day expiry | 345 | 36 | +0.156 | +0.141 | +0.127 | 12% | 2.54 | 3.15 | −0.003 / −0.159 |
| DA12 1-2 sessions to expiry | 715 | 72 | +0.213 | +0.201 | +0.191 | 7% | 4.78 | 3.99 | −0.001 / −0.214 |
| DA12 3+ sessions to expiry | 683 | 65 | +0.307 | +0.290 | +0.274 | 7% | 6.07 | 5.14 | −0.011 / −0.317 |
| DA12 spread list A-C | 313 | 80 | +0.157 | +0.142 | +0.128 | 11% | 2.92 | 3.19 | −0.097 / −0.254 |
| DA12 spread list D | 1,148 | 165 | +0.229 | +0.220 | +0.212 | 4% | 6.48 | 7.79 | −0.021 / −0.250 |
| DA12 no spread row | 50 | 14 | +0.243 | +0.182 | +0.125 | 31% | 1.76 | 2.15 | −0.014 / −0.258 |
| DA14 no leveraged / inverse funds | 1,724 | 173 | +0.232 | +0.225 | +0.219 | 3% | 7.73 | 8.03 | −0.004 / −0.236 |
| DA14 common stocks only | 1,494 | 173 | +0.237 | +0.231 | +0.224 | 3% | 7.80 | 8.05 | −0.002 / −0.239 |
| DA16 salvage window (first straddle 09:50-10:29) | 753 | 138 | +0.130 | +0.122 | +0.114 | 7% | 3.14 | 3.28 | −0.104 / −0.234 |
| DA13 earnings, DA15 bar tier | HOLDOUT only | | | | | | | | code path tested on DEV with `--selftest` |

The A-C list (the names lane C can trade) is the weakest group and its flagged level is the lowest: X −0.097.
DA16 level: flagged salvage names realise 0.90 x their implied move (X −0.104, day t −3.00): names whose options
only start printing after 09:50 are over-priced even when flagged.

**DA6 levels inside the optionable universe** (mean of per-session means; median pooled). Known anchor: SPY
median 0.73, above its price on 35% of days (`research/options_1201/intraday/REPORT.md`).

| group | n | sessions | mean Q | median Q | share Q > 1 | mean implied | mean realised | implied / ATR | day t of mean X | excursion / implied |
|---|---|---|---|---|---|---|---|---|---|---|
| flagged (rank 1-50) | 1,761 | 175 | 1.00 | 0.82 | 42.2% | 3.05% | 2.94% | 0.63 | −0.11 | 1.57 |
| buffer (51-100) | 1,291 | 175 | 0.95 | 0.75 | 37.2% | 2.65% | 2.50% | 0.54 | −1.94 | 1.49 |
| unflagged (> 100) | 17,040 | 175 | 0.83 | 0.65 | 31.8% | 2.32% | 1.92% | 0.46 | −6.99 | 1.34 |
| SPY | 101 | 101 | 0.94 | 0.81 | 39.6% | 0.57% | 0.54% | 0.43 | −0.71 | 1.49 |
| QQQ | 156 | 156 | 0.89 | 0.72 | 33.3% | 0.67% | 0.60% | 0.42 | −1.79 | 1.47 |

SPY here is higher than the 0.73 anchor (different months, 101 sessions with a valid same-rule straddle).

## 5. Exploratory, post-hoc (counted; none can be a finalist)

| row | n | sessions | mean | w/o best | w/o top 2 | best-day share | day t | carry t | note |
|---|---|---|---|---|---|---|---|---|---|
| PH1 A2 with a 2-name minimum | 345 | 36 | +0.168 | +0.152 | +0.138 | 12% | 2.71 | 3.45 | identical to A2 |
| PH2 re-matched on YESTERDAY's implied move, X_stale | 929 | 149 | +0.171 | +0.158 | +0.151 | 8% | 4.57 | 4.39 | same pairs today's X +0.188; repricing −0.042 (t −2.88) |
| PH3 A1 with a 1-name minimum | 1,755 | 175 | +0.237 | +0.231 | +0.225 | 3% | 8.13 | 8.31 | sub-rows: rank 1-10 +0.325 (level +0.061), 11-25 +0.216, 26-50 +0.230; D 0 +0.167, 1-2 +0.216, 3+ +0.307; list A-C +0.255, D +0.241, none +0.331 |
| PH4 realised move in ATR, flagged − controls | 1,751 | 173 | +0.206 | +0.203 | +0.199 | 2% | 11.95 | 12.78 | 0.61 against 0.41 ATR; implied gap +0.059 ATR, ln IM gap +0.034 |
| PH5 A1 with Q capped at 2 | 1,751 | 173 | +0.201 | +0.196 | +0.192 | 3% | 8.18 | 8.27 | not a tail effect |

## 6. Configurations counted

- Registered for lane A: **20** (4 gated + 16 descriptive). Scored on DEV: **18** (DA13 and DA15 are
  HOLDOUT-only; their code path was run on DEV as a code test, where they equal A1 / A4 by construction).
- Post-hoc, labelled: **5** (PH1-PH5; PH3 carries 9 sub-rows of one aggregation change).
- Total looked at by this analyst: 23. DEV t bar 2.72 (all 40 registered configurations of the run) is cleared
  by A1 and A3 with a wide margin (8.0); a Bonferroni bar over 40 + every post-hoc row would be about 3.2-3.3
  and they clear that too. A2 does not clear 2.72. A4 is not positive.
- The DA12 3-name rows for D buckets differ slightly from A2 / A1 by construction (X against X0).

## 7. What DEV says about the mechanism

- **M1 (the list knows something the straddle has not priced): half true.** Against other optionable names
  with the same straddle price, flagged names move more per unit of price: +0.24 implied moves (R1), +0.17 on
  the model-free same-day line, 42% against 28% beating the price. It is today's information, not a name
  effect: the shuffled-session placebo is +0.019 (8% of A1), and the effect is the same in every rank band, with
  and without funds, with either matcher, and it is not one day (best-day share 3%, w/o top 2 +0.223).
- **But the option market is not wrong about the flagged names: it is right about them and rich on the others.**
  Flagged names realise 1.00 x implied; the rest realise 0.76-0.83 x implied (the usual premium a straddle
  seller collects, same as the SPY anchor). The list finds the names where that premium is absent, not names
  that are cheap. A long straddle on flagged names is a zero-edge bet before the spread, so after the
  options_1206 cost model it should lose (lane C measures it).
- **M2 (repriced inside the first 20 minutes): not supported in the form written.** Flagged names' volatility
  is lower than yesterday's against controls (−9%), and with yesterday's volatility the flagged level is worse
  (−0.057), not better. The reading that fits: the list holds post-event names (the gap already happened), their
  options are marked down from yesterday, and the mark-down is about right.
- **M4 (selection is not a trade): supported on DEV** by the level alone (A4 = 0 before costs).
- The largest excursion is 1.57 x the implied move on flagged names (1.23-1.34 on the others): the names travel
  far and come part of the way back, which a held straddle does not collect. That is a stock-side Move Hunt
  fact, already known from KH-04, not an option edge.

## 8. What would salvage the idea

1. **The honest, usable reading is a relative one:** "on names the 09:50 list flags, the usual 17-24% premium in
   short-dated straddles is gone". That is a reason NOT to sell premium on them. MCF does not sell premium and
   the mirror (selling the unflagged names' straddles) is undefined risk with the 0-of-206 prior: not proposed.
2. **Rank 1-10 is the only place the level is above zero (post-hoc, 1-name rows: X +0.061, 489 name-sessions;
   with the 3-name rule −0.012).** Not significant and post-hoc. If anything is carried forward it is a forward
   paper measurement on the top 10 with live option quotes, a new pre-registration, nothing else.
3. **For Move Hunt (stock side):** the implied move is not needed to know the flagged names move more (0.61
   against 0.41 ATR after 09:50, day t 12). Whether the implied move ADDS to the list is lane B's question.
4. **The HOLDOUT will settle the artefact question** (earnings-pending controls): if DA13 and the same-day rows
   keep about +0.15 and the 3+ sessions row shrinks, the true effect is the same-day number.
5. No gate, filter, switch, hedge or sizing tilt follows from any row here.

## 9. Freeze for the holdout scorer

- Script: `code/holdout_A.py` (one engine for both blocks; reads `results/frozen_A.json` and asserts its
  parameters equal the script constants; lane A fits no coefficient; the script re-runs the matcher and asserts
  it equals the stored pairs, and re-derives Q from raw prices). No free parameter is left.
- Tested end to end on the DEV files only: `--block dev` (-> `results/lane_A_dev.{txt,json,csv}`),
  `--block dev --posthoc` (-> `results/lane_A_dev_posthoc.*`; registered rows identical in both runs) and
  `--block dev --selftest` (the HOLDOUT-only DA13 / DA15 code paths, on DEV data). **Never run with
  `--block holdout` by this analyst.**
- Holdout command (scorer only, once, from the worktree root):
  `/home/user/kh09-scratch/venv/bin/python research/kestrel/runs/2026-12-31-KH-implied-vs-realised/code/holdout_A.py --block holdout --data /home/user/kh09-scratch`
  It opens `opt09_holdout`, `outcomes09_holdout`, `controls09_holdout`, `universe09_holdout` (session, symbol,
  rank only), prints every registered lane A number, the bar checks (t bar 2.50; S1-S3, S5-S7 inputs) and writes
  `holdout/lane_A_holdout.{json,csv}`. Add `--posthoc` only for description.
- Choices fixed before any score was seen: A2 uses the general 3-names-a-session rule (the 2-name version is
  identical on DEV); A4 = all flagged names with a valid straddle, sessions with ≥ 3; DA2 / DA7 / DA14 / DA13
  keep the main pairs and drop a side that lacks the value (no re-match); DA9 donors are drawn inside the
  scored block, at least 10 sessions away, pseudo-unflagged = donor rank > 100.
- sha256 (first 12): `holdout_A.py` and `frozen_A.json` are hashed into every output's META block; the
  freeze agent should hash them again at the freeze.

## 10. Data problems found

- None that changes a number: stored main controls equal a fresh match (5,258 pairs on DEV-score, exact); Q
  re-derived from `s_close`, `s0`, `IM` equals the stored Q (< 1e-9); 0 optionable rows lack an outcome; 6 of
  1,761 flagged valid names have no control (0.3%).
- `sig_prev` is present on both sides for only 849 of 1,751 pairs: DA7 / DA8 describe half the sample.
- DEV has only 41 sessions with a flagged same-day name (36 with ≥ 3): A2 is thin by design of the listing
  calendar (same-day expiries are mostly Fridays on DEV; BUILD says the HOLDOUT has more same-day names).
- DA9's pseudo-flagged set is smaller than the real one (989 against 1,751 names): another day's list
  names less often have a fresh print today. The placebo mean (+0.019) is under the MDE (0.051).
