Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — NOTES (final write-up)

1. **What was asked:** when bitcoin or ether jumps hard inside one minute in the middle of the US session (after 09:50 ET), do Coinbase, Strategy, Robinhood, the miners and the leveraged funds still have part of "their" move left to make over the next 5 / 15 / 30 minutes, beyond what bitcoin and the stock market do in those minutes?
2. **The answer: no.** The primary test failed on the development sessions and on the locked holdout sessions. The stocks have made about 86-91% of their move two minutes after the shock and the rest within five minutes. Nothing that is left pays a round trip: every trade form of every tested cell loses after costs, in both blocks.
3. **The key numbers:** primary test (3-sigma bitcoin minute, 18 stocks, 15 minutes, hedged against bitcoin and SPY) = +1.8 bp on development (753 shocks, 254 sessions, day t +0.91; bar 2.52) and +2.0 bp on the holdout (431 shocks, 128 sessions, day t +0.68; −0.6 bp per shock). Traded: −0.061R to −0.100R after costs on the holdout. A measured round trip in these stocks costs 18-19 bp.
4. **The one thing that repeated is not a bitcoin lead.** After the very biggest bitcoin minutes (4 sigma) the stocks beat their beta by +4.8 bp (development) and +6.3 bp (holdout) over 5 minutes. It only exists on minutes when the stock market (SPY) jumped too: after bitcoin-only shocks it is +1.4 and +1.0 bp (day t +0.52 and +0.27). It is a market-jolt effect, a quarter to a twentieth of its cost, and absent on the newest 42 sessions.
5. **What next:** no setup is proposed. A bitcoin shock does say that a big move in a crypto stock is more likely nearby, but not which way. Three follow-up questions go to the registry (the market-jolt effect across all high-beta groups, a direction-free "this group is in play" tag from a group fund's shock, and how much of the day's big down-moves a short seller can really take), plus one cost-measurement proposal: the cost lines used in bar studies leave out the spread.

**Verdict: FAIL** (the pre-registered verdict; all three skeptic passes agree with it for the run and for each of the three frozen cells; none asked for PROMISING or INFRA).

Run 2026-12-28 KH, lane H (Move Hunt), area KH-03. RESEARCH ONLY: nothing in the trading system was changed.

**Source of every number:** a **bar study** — development (DEV) on **2-year history bars** (2025-03-31..2026-05-21, 285 scored sessions); HOLDOUT 2026-06-01..2026-12-23, 141 scored sessions = 88 on **2-year history bars** (to 2026-10-05) + 53 on **Live session bars** (from 2026-10-06), shown apart where it matters. The cost skeptic added one more source, the **Alpaca SIP quotes sample** (the quote in force at the entry and exit instants of 160 holdout shocks). These are NOT Live trades and not the MCF backtest engine. Every costed number comes from one engine, **"KH-03 bar-return event study with costs"** (the builder's columns; no other simulator was written). Costs: **LR8** (`mcf.costs` formulas as copied in the KH-02 run's `lr8_cost_per_share`), **LR8-strict** = 2 × (1 cent + 1 bp) + 1.4 bp (the registered gate), and the skeptic's **Q1** = fills at the quoted bid / offer + plain LR8 (bar study + quotes sample; section 4). 1R = 0.25 × ATR14 (about 212 bp of price at the median on the holdout).

**Rule-change context:** no Live rule affects a bar study. Inside the window: the bar tier changes at 2026-10-06 (the last 53 holdout sessions are Live session bars; everything before is 2-year history bars, a survivor-biased tier); the SEC fee part of LR8 starts 2026-04-04 (inside DEV); ARENA (from session 2026-12-02, 1R = 0.125% of equity) covers the last 14 holdout sessions and has no effect here (this study's 1R is a price distance, not an account R).

Where the reports disagree, the three skeptic passes win (`SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`). All three rebuilt the registered numbers with their own code and got identical figures (3,012 events to 1e-11 bp; 21 of 21 verdict flags; 12,098 holdout and 19,987 DEV trade rows to 9e-16).

Words used below: *shock* = one minute in which the bitcoin fund IBIT (or the ether fund ETHA) moves at least 3 (or 4) times its usual one-minute size, bar start 09:50-15:25 ET, no second shock for 31 minutes. *Entry* = the open of the stock's bar two minutes after the shock bar (earliest 09:52). *Hedged drift* = the stock's move from the entry, in the shock's direction, minus its usual share of bitcoin's move and of SPY's move over the same minutes (betas from the prior 20 sessions), in basis points (bp, 1 bp = 0.01%), before costs. One shock = one event (the average over the stocks valid at that minute). *avg* = mean of the per-session means (the registered form). *Day t* = day-clustered t, the t-statistic of the per-session mean. *Per event, w/o best day, w/o top 2 days, best-day share* are per-event figures with sessions ranked by their summed value (`mcf/analytics/robust.py`); "n/a" = the total is not positive. *P0* = the one primary test. *18 stocks* = COIN, HOOD, CRCL, GLXY, FIGR, BLSH, MARA, RIOT, CLSK, HUT, CIFR, IREN, WULF, CORZ, BTDR, MSTR, BMNR, SBET (each only on sessions where it passed a liquidity rule on the prior 20 sessions).

---

## 1. Failures, corrections and caveats first

1. **The primary test fails in both blocks.** DEV day t +0.91 against a bar of 2.52; HOLDOUT day t +0.68 against 1.5, −0.55 bp per event, negative without the best day, negative on the Live-session-bar tier, no better than placebo minutes, and −0.061R to −0.100R as a trade.
2. **21 of 24 pre-registered cells failed on DEV.** The three that cleared the bar (cells 7, 8, 22) were 3-8 bp before costs. Two were frozen with P0 for the single holdout run (cell 8 shares cell 7's shocks and stocks). On the holdout cell 22 failed and cell 7 cleared its drift bar but nothing else that matters.
3. **No trade form is above zero after costs anywhere.** Holdout: 0 of 15 registered rows positive after LR8-strict; 0 of 9 at the quote. Cell 7's stock trades make +0.007R and +0.009R BEFORE any cost (zero without the best day).
4. **The costs in the analyst and holdout reports are too low** (cost skeptic, high severity, verdict unchanged). LR8 was built to sit on top of paper fills that already pay the quote; this study fills at bar prints, which carry no spread. Measured round trip on sampled holdout trades: 18.0 bp (P0), 15.0 bp (cell 22), 19.1 bp (cell 7), against 14.1 / 11.6 / 14.2 charged as LR8-strict and 6.7 / 5.5 / 6.8 as LR8. Every "after LR8" number below is therefore kinder than a Live record would be; the Q1 column is the honest one.
5. **Statements in the earlier reports that are withdrawn or corrected (old → new):**
   - "A real, small, fast lag after the biggest bitcoin shocks" (HOLDOUT.md) → a 5-minute drift on minutes when bitcoin AND SPY both jump; nothing after bitcoin-only shocks in either block (section 3).
   - "Cell 7 also misses the placebo test" as a finding → that test had a 19-46% chance of passing even if the effect were real; against quiet minutes of the same sessions the drift is not chance (p 0.001). The mechanical FAIL stands (the registered statistic is t +1.38 against 1.5), but the miss says nothing about the market.
   - "Low-cost tier 6.1 bp / high-cost tier 18.3 bp" → measured 16.9 / 20.0 bp. The tiers are nearly the same; only 15.8% of P0 rows have a measured round trip of 10 bp or less.
   - "A cost below 5 bp a leg, which only MSTR has" → no name has it. Cheapest: HOOD 8.6 bp, MSTR 9.8 bp. Dearest: HUT 35.7 bp.
   - "The only honest open thread: treasury names keep 4-5 bp for 5 minutes" → dropped. It is a different group in each block (DEV: BMNR and SBET; holdout: MSTR and BMNR), is +1.94 bp (day t +0.83) after bitcoin-only shocks on the holdout, and has no member cheap enough to trade.
   - Analyst B's DEV lead "exchange group, long after up-shocks, 30 minutes, +0.019R after LR8-strict (day t +2.12)" → −0.032R at the quote on the same 1,688 trades / 189 sessions (w/o best day −0.036, w/o top 2 −0.040, best-day share n/a, day t +0.50; rough: 2026 spreads on 2025-26 trades). Its hedged-drift form did not repeat on the holdout (−0.1 bp at 30 minutes against DEV +7.6).
   - DEV cell 7's two small positives on plain LR8 (+0.006R, +0.009R) → −0.054R (n 2,658 / 115 sessions, w/o best −0.060, w/o top 2 −0.065, day t −3.12) and −0.053R (n 2,187 / 102, −0.065 / −0.072, day t −3.49) at the quote.
   - "Cell 22 did not repeat" → weaker, not gone: +0.89 bp (day t +0.60) on the registered average, +2.19 bp per event (session-clustered t +1.98). It still fails the bar-tier, placebo and trade conditions, and is t +0.19 without BMNR.
   - "86% of the move is made at the shock-minute close" → about 1 bp of the missing part is bar timing (a 1x bitcoin fund priced the same way shows a fake +0.6 to +0.75 bp "lead", day t +3.7 to +4.3). At the registered entry that artefact is gone.
   - "Shorts on easy-to-borrow names are tradable" → 20.8% (P0), 20.6% (cell 7) and 9.6% (cell 22) of those holdout short rows sit in a name already 10% under its prior close, where the short-sale restriction stops a market short. Without them the short forms are still negative (−0.043R, −0.043R, −0.019R after LR8-strict).
   - "190 configurations" → 190 KINDS of cut; the scripts wrote 2,095 statistic rows on DEV and 308 on the holdout (section 8).
6. **The trigger is the bitcoin fund, not spot bitcoin.** Alpaca's BTC/USD venue is thin (60%+ of bars hold no trade, sparse from 2025-03-14 to 2025-09-15, bad prints). IBIT and spot move in the same minute (28.8 against 30.1 bp; correlation 0.951 at lag 0, under 0.04 one minute either way), all 431 holdout P0 shocks are confirmed on spot, and spot as the clock gives the same null (DEV +0.93 bp, day t +0.37, n 442 / 143 sessions, w/o best day −0.38, w/o top 2 −0.86, best-day share 496% of a near-zero total; HOLDOUT +1.93 bp, t +0.73, n 435 / 129, w/o best +0.39, w/o top 2 −0.09, share 57%).
7. **What one-minute bars cannot see:** a lead of seconds. That would be a latency project (rule 26, ask first), not a setup, and nothing here supports one: even with the entry priced at the shock bar's own close (not takeable) P0 is +3.7 bp on DEV and +4.2 bp on the holdout (+1.1 bp per event), against 18 bp of cost.
8. **Capture is INFRA** (the rebuilt mover catalogue overlaps the stored one at 57.7%; the registered floor was 60%). Capture numbers are shown for information only (section 5).
9. **Cell 22 (ether) had two controls not built** (1x-fund control and SPY-shock rows for the ether hedge); they counted as not met and decided nothing (it fails four other conditions).

---

## 2. DEV vs HOLDOUT: the three frozen cells (hedged drift, bp, before costs)

| cell | block | n events / sessions | avg (mean of day means) | per event | w/o best day | w/o top 2 days | best-day share | day t | bar |
|---|---|---|---|---|---|---|---|---|---|
| **P0 = cell 2**: IBIT 1-minute, 3 sigma, 18 stocks, 15 min | DEV | 753 / 254 | **+1.82** | +1.73 | +1.39 | +1.11 | 20% | **+0.91** | 2.52 |
| | HOLDOUT | 431 / 128 | **+2.02** | −0.55 | −1.23 | −1.61 | n/a | **+0.68** | 1.5 |
| | ... 2-year history bars | 260 / 81 | +3.67 | +1.47 | +0.87 | +0.33 | 41% | +0.89 | |
| | ... Live session bars | 171 / 47 | −0.83 | −3.63 | −5.47 | −6.54 | n/a | −0.22 | |
| **Cell 22**: ETHA 1-minute, 3 sigma, ether set (BMNR, SBET, ETHU, COIN, HOOD), 5 min | DEV | 832 / 262 | +2.98 | +2.25 | +2.10 | +1.98 | 7% | +3.03 | 2.52 |
| | HOLDOUT | 410 / 126 | +0.89 | +2.19 | +1.87 | +1.59 | 16% | +0.60 | 1.5 |
| | ... 2-year history bars | 262 / 77 | +2.38 | +2.84 | +2.43 | +2.08 | 17% | +1.36 | |
| | ... Live session bars | 148 / 49 | −1.44 | +1.03 | +0.08 | −0.38 | 93% | −0.54 | |
| **Cell 7**: IBIT 1-minute, 4 sigma, 18 stocks, 5 min | DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 | 2.52 |
| | HOLDOUT | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 | 1.5 |
| | ... 2-year history bars | 128 / 62 | +9.26 | +7.30 | +6.41 | +5.74 | 14% | +2.72 | |
| | ... Live session bars | 95 / 41 | +1.86 | +0.64 | −0.71 | −1.89 | 206% | +0.40 | |

- The rest of the DEV grid: cells 1-3 (3 sigma, 18 stocks) day t +1.77 / +0.91 / +0.77; cell 8 (4 sigma, 15 min) +7.69 bp, t +2.67; cell 9 (30 min) t +2.25; cell 10 (4 sigma, miners, 5 min) t +2.18; the other 16 cells t −1.01 to +1.71. The 5-minute-shock cells (the ones closest to the earlier guild SC2 test) are flat to negative on DEV (t −1.01 to +0.86).
- Minimum detectable effect for P0 on DEV: 5.0 bp (80% power). A cost-sized drift would have shown: not underpowered.

### Verdict, condition by condition (HOLDOUT; PREREG section 9 as fixed in FROZEN.md before the run)

| condition | P0 | cell 22 | cell 7 |
|---|---|---|---|
| 1. drift > 0 with day t >= 1.5 | no (+0.68) | no (+0.60) | yes (+6.31, t +2.27) |
| 2. > 0 w/o best day and w/o top 2 days; best-day share < 50% | no | yes | yes |
| 3. same sign as DEV; >= 100 events on >= 40 sessions; > 0 on both bar tiers | no (Live session bars −0.83) | no (−1.44) | yes, thinly (Live session bars +1.86, t +0.40, negative without its best day) |
| 4a. beats placebo minutes with t >= 1.5 | no (−0.18, t −0.05; n 343 / 116) | no (+0.81, t +0.43; n 319 / 121) | no (+4.68, t +1.38; n 213 / 101; w/o best +2.51, w/o top 2 +1.99, share 18%) |
| 4b. larger than the 1x bitcoin funds | yes (+0.03) | not built = no | yes (+0.19; paired difference +6.13 bp, day t +2.24) |
| 4c. larger than after SPY shocks | yes (+0.49) | not built = no | yes on the point values (+2.71); as a difference +3.6 bp, Welch t +1.05: not shown |
| 5. a trade form > 0 after LR8-strict, also w/o best day, also at the +5-minute entry | no (0 of 5) | no (0 of 5) | no (0 of 5) |
| **cell verdict** | **FAIL** | **FAIL** | **FAIL** |

Run verdict = the best cell verdict = **FAIL**. No INFRA floor is breached (141 holdout sessions, 431 P0 holdout events; floors 100 / 100). PROMISING would have needed all of condition 4 (cell 7 has two of three parts) or condition 5 (no cell has it). Two skeptics note that cell 7 would read PROMISING under a different placebo design (backward-only placebo minutes: +6.37 bp, day t +1.93, n 221 / 103, w/o best +3.53, w/o top 2 +3.04, share 13%); the design was fixed before the run, and both skeptics still call it FAIL on substance (section 3).

---

## 3. What cell 7 really is (the only thing that repeated)

| cell 7 row (hedged drift, 5 min, bp) | block | n / sessions | avg | per event | w/o best day | w/o top 2 days | best-day share | day t |
|---|---|---|---|---|---|---|---|---|
| all 4-sigma shocks (registered) | DEV | 325 / 161 | +4.75 | +4.29 | +3.81 | +3.48 | 12% | +2.69 |
| all 4-sigma shocks (registered) | HOLDOUT | 223 / 103 | +6.31 | +4.46 | +3.93 | +3.43 | 13% | +2.27 |
| **bitcoin-only shocks** (SPY did not move 2 sigma in that minute or the one before) | DEV | 131 / 98 | **+1.44** | +2.27 | +1.63 | +1.08 | 29% | **+0.52** |
| **bitcoin-only shocks** | HOLDOUT | 111 / 64 | **+0.98** | +1.65 | +0.98 | +0.29 | 41% | **+0.27** |
| SPY also moved 2 sigma | DEV | 194 / 111 | +6.13 | +5.66 | +4.87 | +4.34 | 15% | +2.70 |
| SPY also moved 2 sigma | HOLDOUT | 112 / 65 | +10.32 | +7.25 | +6.23 | +5.51 | 16% | +3.01 |
| part: the stocks' own move | HOLDOUT | 223 / 103 | +2.89 | +1.14 | +0.29 | −0.48 | 75% | +0.64 |
| part: credit from the bitcoin-fund hedge | HOLDOUT | 223 / 103 | +3.26 | +2.28 | +1.55 | +1.25 | 35% | +1.88 |
| June-September 2026 | HOLDOUT | 127 / 61 | +9.59 | +7.45 | +6.55 | +5.88 | 13% | +2.79 |
| October-December 2026 | HOLDOUT | 96 / 42 | +1.55 | +0.51 | −0.82 | −1.99 | 252% | +0.34 |
| without July 2026 (the best month) | HOLDOUT | 207 / 90 | +3.57 | +3.05 | +2.46 | +1.89 | 20% | +1.23 |

- **Not a bitcoin lead:** nothing after bitcoin-only shocks in either block. About half of all bitcoin shocks coincide with a SPY jolt, and all of the drift sits there.
- **Not the same effect in both blocks:** on DEV the stocks carried it (+4.37 bp) and the hedge added +0.42; on the holdout the stocks' own move is +2.89 bp (day t +0.64) and the larger half is the bitcoin fund giving back 4.25 bp while the stocks stand still.
- **Not stable in time:** it rests on June-September 2026. The newest tier (Live session bars) and bitcoin's falling months are the same sessions (only 5 of 41 Live-tier sessions have a rising 20-session bitcoin trend), so feed and period cannot be told apart.
- **Not a lone lucky pick either:** viewed as robustness only, all seven bitcoin-fund cells at 5 minutes have holdout day t +1.86 to +2.74 (they share shocks and the hedge leg; day means correlate +0.3 to +0.9), and the same with-SPY / without-SPY split holds for the 3-sigma cells on the holdout (cell 1: +6.70 bp, t +2.45, n 186 / 84, w/o best +4.37, w/o top 2 +3.92, share 12% with a SPY jolt; +2.47 bp, t +0.98, n 245 / 103, w/o best +0.77, w/o top 2 +0.33, share 49% without). The 15- and 30-minute cells fade.
- **Not tradable by a wide margin:** 1-2 bp per stock trade before costs against 19 bp; the best form (short side of the hedged pair) +6.4 bp against a two-leg cost of 24.6 bp.
- Same in the names nobody picked with hindsight: the 8 names eligible on the first DEV session give DEV +4.21 bp (t +2.43, n 325 / 161, w/o best +2.64, w/o top 2 +2.38, share 16%) and HOLDOUT +6.28 bp (t +2.41, n 223 / 103, w/o best +3.89, w/o top 2 +3.42, share 12%).

So the registered question, "do bitcoin shocks lead the crypto stocks beyond their beta", is answered **no**. What is left is a market-shock question: on minutes when the market and bitcoin both jump, the crypto stocks out-run their betas by 6-10 bp for five minutes. That is registry row KH-14, not KH-03.

---

## 4. R if traded (HOLDOUT; avg R per trade, session = cluster; 1R = 0.25 × ATR14)

T1 = buy after up-shocks (long) or short after down-shocks (easy-to-borrow names only), stop at 1R, out at the horizon. T2 = the stock against the bitcoin fund, costs on both legs. Q1 = fills at the quoted bid / offer + plain LR8, each name's mean measured offsets applied to all rows (bar study + Alpaca SIP quotes sample).

| cell | form | n trades / sessions | before costs R (day t) | before costs w/o best / w/o top 2 / best-day share | after LR8 | **after LR8-strict** (day t) | strict w/o best / w/o top 2 | **Q1, at the quote** (day t) | Q1 w/o best / w/o top 2 |
|---|---|---|---|---|---|---|---|---|---|
| P0 | T1-long | 3,765 / 106 | −0.026 (−0.72) | −0.033 / −0.039 / n/a | −0.056 | **−0.089** (−2.96) | −0.096 / −0.102 | **−0.109** (−3.72) | −0.116 / −0.122 |
| P0 | T1-short | 3,035 / 92 | +0.000 (+0.78) | −0.008 / −0.014 / n/a | −0.029 | **−0.061** (−1.23) | −0.069 / −0.075 | **−0.081** (−1.94) | −0.088 / −0.094 |
| P0 | T2 pair | 6,849 / 128 | −0.004 (+0.70) | −0.007 / −0.010 / n/a | −0.049 | **−0.100** (−4.57) | −0.103 / −0.105 | **−0.114** (−5.37) | −0.117 / −0.119 |
| 22 | T1-long | 919 / 102 | +0.018 (+1.17) | +0.012 / +0.006 / 36% | −0.010 | **−0.041** (−1.40) | −0.048 / −0.053 | **−0.063** (−2.40) | −0.069 / −0.074 |
| 22 | T1-short | 570 / 95 | +0.023 (+0.87) | +0.012 / +0.003 / 50% | +0.001 | **−0.025** (−1.08) | −0.037 / −0.046 | **−0.055** (−2.31) | −0.067 / −0.076 |
| 22 | T2 pair | 1,704 / 126 | +0.017 (+0.70) | +0.014 / +0.012 / 17% | −0.030 | **−0.084** (−8.90) | −0.087 / −0.088 | **−0.111** (−11.31) | −0.112 / −0.114 |
| 7 | T1-long | 2,127 / 80 | +0.007 (+0.04) | −0.000 / −0.007 / 104% | −0.022 | **−0.053** (−2.23) | −0.061 / −0.068 | **−0.080** (−3.25) | −0.087 / −0.095 |
| 7 | T1-short | 1,397 / 63 | +0.009 (+0.56) | −0.000 / −0.007 / 104% | −0.019 | **−0.051** (−1.59) | −0.060 / −0.066 | **−0.078** (−2.60) | −0.087 / −0.094 |
| 7 | T2 pair | 3,545 / 103 | +0.019 (+1.79) | +0.015 / +0.012 / 22% | −0.026 | **−0.077** (−3.93) | −0.081 / −0.083 | **−0.097** (−5.12) | −0.099 / −0.101 |

- Best-day share after costs is n/a in every row (totals negative). Q1 rows have 1-3 fewer trades (late entries have no sampled quote).
- The only row at or above zero on any cost line is cell 22's short side on plain LR8 (+0.001R; −0.011R without the best day).
- Entry one minute earlier or three minutes later: negative in every form in every cell (after LR8-strict; +5-minute entry −0.042R to −0.125R).
- With MCF's own conservative shadow fill level (fills B) on top: −0.106R to −0.206R.
- **DEV, P0, after LR8-strict:** T1-long −0.046R (n 5,495), T1-short −0.073R (n 5,492), T2 pair −0.078R (n 11,422); before costs +0.023R / −0.004R / +0.018R. Every trade form of every frozen cell is below zero after LR8-strict on DEV too.
- **Costs are not what makes it fail.** At zero cost the best single-stock form is +0.023R (cell 22 short, n 570 / 95 sessions, w/o best day +0.012, w/o top 2 +0.003, best-day share 50%, day t +0.87).

### Measured round-trip cost by name (P0 holdout rows; charged LR8-strict → measured at the quote, bp)

HOOD 5.6 → 8.6 · MSTR 5.3 → 9.8 · IREN 10.8 → 9.9 · BMNR 14.9 → 13.5 · RIOT 13.7 → 14.2 · CRCL 6.3 → 14.9 · WULF 16.8 → 15.0 · CORZ 15.6 → 15.5 · COIN 4.8 → 15.8 · CIFR 21.2 → 20.7 · CLSK 24.0 → 22.6 · BTDR 22.4 → 24.0 · MARA 25.5 → 24.3 · GLXY 14.5 → 25.0 · FIGR 10.4 → 30.5 · SBET 31.2 → 31.5 · HUT 6.0 → 35.7.

- LR8-strict is right within about 2 bp for penny-spread names under about $30 and 1.5 to 6 times too low for the higher-priced names.
- Sample: 160 holdout shocks drawn with a fixed seed before any quote was seen (4,166 symbol quotes, 85 sessions, 2026-06..12; median quote age 0.19 s). Displayed size at the quote is small on the multi-cent names (median 100-200 shares), so this is a floor.
- 4.8% of sampled entry quotes are wider than the live 30 bp spread gate (HUT 44%, FIGR 38%, GLXY 8%): those trades would not exist in a Live record.

---

## 5. Move Hunt capture (catalogue = each session's 25 biggest up-moves + 25 biggest down-moves over 90 minutes; INFRA, information only)

**How many of the day's big movers did a bitcoin shock flag in advance** (same-direction shock with its entry before the move's extreme and at least half the move still to come)?

| measure | DEV (285 sessions) | HOLDOUT (141 sessions) |
|---|---|---|
| catalogue moves that are in the 18 stocks at all | 255 of 14,250 (1.8%; 0.9 a session) | 97 of 7,050 (1.4%; 0.7 a session) |
| of those, flagged by a shock | 94 (36.9%) | 51 (52.6%) |
| flagged out of the 50 daily movers | 0.33 a session (0.66%) | 0.36 a session (0.72%) |
| chance: random minutes of the same sessions (expected flagged; 5%-95%) | 65.6 (53-78); p < 0.001 | 28.8 (18-41); p 0.0005 |
| registered form: flags per event minus placebo minutes of neighbouring sessions | +0.006, day t +0.16 (n 625 / 241 sessions) | +0.070, day t +2.55 (n 343 / 116; w/o best day +0.056, w/o top 2 +0.039, best-day share 30%) |
| flagged by a shock in the OPPOSITE direction | 91 | 46 |
| shock in the 30 minutes BEFORE the move starts: same direction / opposite | 18 / 31 | 20 / 21 |
| precision: share of follower-rows that reach the session's 25th-ranked move, lift over placebo | −0.18 points, day t −1.48 | +0.10 points, day t +1.52 (w/o top 2 +0.01) |

- **Reading:** a bitcoin shock can speak to under 2% of the day's 50 movers. For those it does better than chance at saying a big move is nearby, in both blocks, but a shock in the opposite direction "flags" as many: volatility clusters, direction is not given. Same-direction shocks are ahead only inside moves already under way, where the shock is a piece of the move.
- The registered event-minus-placebo number flipped between blocks because of which sessions were compared (holdout event sessions hold 1.41 times the catalogue moves of their placebo sessions; DEV 0.96 times), not because capture appeared.
- **R if traded on the flagging set** = the P0 trade forms in section 4 (negative). Precision is nil.

---

## 6. Repricing speed (P0 shocks; share of the beta-implied move already made; a 36-37 bp implied move on average)

| group | block | at the shock-minute close | at the entry (2 minutes later) | +5 min | +15 min | +30 min |
|---|---|---|---|---|---|---|
| 18 stocks | DEV | 86% | 91% | 97% | 96% | 98% |
| 18 stocks | HOLDOUT | 86% | 88% | 96% | 85% | 75% |
| miners | HOLDOUT | 84% | 85% | 94% | 78% | 66% |
| 1x bitcoin funds (control) | HOLDOUT | 98% | 101% | 102% | 101% | 101% |

- About 2-5 bp of a 36-37 bp move is left at the entry and it is made up within 5 minutes. About 1 bp of the "missing" share at the shock-minute close is bar timing (section 1, item 5).
- After 5 minutes the holdout stocks fell behind bitcoin again (85% → 75%); DEV shows no such thing. Cause not studied; it is the opposite of a tradable lag.
- Catch-up split (stocks that had under-reacted at the shock close against the rest): difference +2.2 bp, day t +0.74 on the holdout, −0.3 bp per event. No catch-up effect.

---

## 7. Other registered rows worth knowing (hedged drift, bp)

| row | DEV: n / sessions / avg / day t | HOLDOUT: n / sessions / avg / day t |
|---|---|---|
| P0, up shocks | 367 / 189 / +4.34 / +1.54 | 238 / 106 / +4.15 / +1.11 |
| P0, down shocks | 386 / 199 / −0.70 / −0.27 | 193 / 92 / +0.29 / +0.07 |
| P0, stocks' raw carry (no hedge) | 753 / 254 / +1.14 | 431 / 128 / +1.12 / +0.22 |
| P0, the bitcoin fund's own continuation | 753 / 254 / −1.44 | 431 / 128 / −2.15 / −0.88 |
| P0, entry at the +1-minute open | 753 / 254 / +3.24 / +1.50 (per event +3.70, w/o best +3.33, w/o top 2 +3.01, share 11%) | 431 / 128 / +4.09 / +1.40 (+0.83, +0.18, −0.28, 79%) |
| P0, entry at the +5-minute open | 753 / 254 / +1.82 / +0.86 (w/o best +0.84, w/o top 2 +0.52, share 29%) | 431 / 128 / −1.43 / −0.49 (per event −4.06) |
| P0, 1x bitcoin funds (control) | 752 / 254 / −0.03 / −0.25 | 430 / 128 / +0.03 / +0.14 |
| P0, same stocks after SPY 3-sigma shocks | +0.40 / +0.16 | 418 / 116 / +0.49 / +0.17 |
| P0, same stocks after QQQ 3-sigma shocks | −1.02 | +0.19 / +0.06 |
| P0, placebo excess | 625 / 241 / −0.78 / −0.31 | 343 / 116 / −0.18 / −0.05 (w/o best −3.30, w/o top 2 −3.92) |
| P0, 60-session beta instead of 20 | 657 / 220 / +2.08 / +1.00 (w/o best +1.55, w/o top 2 +1.26, share 17%) | 431 / 128 / +2.51 / +0.82 (w/o best −0.97, w/o top 2 −1.54, share n/a) |
| treasury group (MSTR, BMNR, SBET), 5 min | 609 / 202 / +6.35 / +3.29 (per event +5.63, w/o best +5.07, w/o top 2 +4.58, share 11%) | 431 / 128 / +5.40 / +2.53 (+4.04, +3.59, +3.37, 12%) — withdrawn as a thread, section 1 |
| exchange group, 30 min | +7.6 / +2.45 | −0.1 / −0.02 |

- No single name has day t >= 2 at 15 minutes in either block. P0 is name-heavy (SBET + BMNR are 40% of its DEV sum); cell 7 is not (leave-one-name-out holdout t +2.16 to +2.36).
- P0 on DEV is the second half only (first 127 sessions +0.46 bp, t +0.15; last 127 +3.19 bp, t +1.20; exploratory).

---

## 8. Configurations tried, and the bar

| who | count | note |
|---|---|---|
| pre-registered in PREREG | 47 | 24 gated cells + 18 descriptive rows + 3 trade forms + 2 capture counts |
| analysts and the freeze, exploratory | 143 | A 6, B 23, C 102, freeze 12 |
| **run total as first reported** | **190** | kinds of cut, not rows |
| skeptic, timing / leaks | 46 | robustness rows, post-hoc |
| skeptic, costs | 62 | robustness rows, post-hoc |
| skeptic, statistics | about 45 kinds (about 700 statistics) | robustness rows, post-hoc |
| **run total with the skeptics** | **about 343 kinds** | family (crypto → equity lead) 28 before the run → about 371 |

- **As the statistics skeptic counted them:** the analysts' and freeze scripts wrote **2,095 statistic rows on DEV (1,440 distinct signals) and 308 on the holdout (182 distinct)**. "190" understates what was looked at by 7 to 11 times. With the skeptics' rows the run wrote about 3,200 statistic rows.
- Holdout tests: **3 cells, scored once.** The skeptics re-cut the holdout only as robustness on those three cells (no new finalist, window or threshold).
- **Bars** (day t >= max(1.5, sqrt(2 ln N))): 2.52 for the 24 gated DEV cells (a 13% chance that some null cell passes) and 1.5 for the 3 frozen holdout cells (18.7%): both stay valid for those tests. For anything picked out of the wider tables: 3.24 at 190, 3.42 at 343, 3.81 at the 1,440 distinct DEV signals, 3.23 at the 182 distinct holdout signals. **No DEV cell clears 3.24** (best: cell 22 at +3.03). On the holdout only cell 7 also clears a Bonferroni test for 3 (p 0.038). Every "salvage" row read off the holdout tables (treasury 5 min t +2.53, capture +2.55, cell 7 on SPY minutes +3.01, cell 22 high-cost tier +2.79) is a best-of-182 pick and none clears 3.23.

---

## 9. Skeptic findings and what they changed

| skeptic | main findings | changed |
|---|---|---|
| timing / leaks (`SKEPTIC_LEAK.md`) | No look-ahead, clock error or stale-bar artefact: all 3,012 events rebuilt to 1e-11 bp from own code; sigma and betas read earlier sessions only; reduced grids equal the raw packs on 255,039 bars; bar stamps are bar starts in both clock regimes; 0 entries at or before the decision; locked block never read. Cell 7's placebo miss depends on how placebo minutes are picked (t +1.38 / +1.44 / +1.93). No hidden lead at one-minute resolution; spot and the fund move together. 1x funds show a bar-timing "lead" at the shock-bar close. Process: the dispatcher counted two-bar spike-and-revert minutes on the SPOT series across all dates before the pre-registration (not a follower outcome); holdout outcome tables were on disk 37 minutes before the freeze (analyst scripts open only `_dev` files; the scorer hash matches the commit; cannot be proven either way) | verdict: nothing. Reading: cell 7 is a market-jolt effect; the "86%" figure carries about 1 bp of bar timing |
| statistics (`SKEPTIC_STATS.md`) | Verdict applied by the book (21 of 21 flags, script hash matches the commit pushed before the run). Cell 7 = joint bitcoin + SPY shocks, hedge-leg credit, June-September 2026. Placebo condition had 19-46% power. Real count of statistic rows. The two averages disagree for P0 and cell 22. Capture is volatility clustering without direction. The name list does not make or hide the result. The cells are not independent (55% of cell-7 shocks are P0 shocks) | verdict: nothing. Five wording corrections (all taken in section 1); treasury thread dropped; count restated |
| costs (`SKEPTIC_COSTS.md`) | Costs understated (LR8 on bar prints omits the spread; LR8-strict too low above about $50). No before-cost move is larger than its cost. 21% of "tradable" shorts under the short-sale restriction. 4.8% of entries wider than the live spread gate. Entry minute calm (range 1.35-1.5 times an ordinary minute; spreads back to normal by the entry). Cost arithmetic, 1R and stops as registered | verdict: condition 5 fails by more. Four report statements corrected (section 1); the Q1 column added (section 4) |

---

## 10. What can be salvaged, and the next step

Honest size first: nothing here is a setup or evidence for one. What the run did buy:

1. **A clean "do not chase" fact.** A sharp bitcoin or ether minute is already in the crypto stocks two minutes later. This closes the 1-minute end of a question the guild's SC2 test (15-minute shocks, 0 of 12) and mh-1121 (daily state, 0 of 16) had closed at slower speeds. Time saved on every future "crypto leads the miners" idea.
2. **A market-jolt lead worth one clean test (registry KH-14).** On minutes when the market and a sector's driver both jump, high-beta stocks out-ran their betas by 6-10 bp for five minutes, in both blocks (DEV t +2.70, HOLDOUT t +3.01; best-of-many, below the 3.2-3.8 bar, absent on the newest 42 sessions, a third of its cost). The useful version is not a 5-minute trade: it is whether the jolt marks WHO keeps moving for the next 30-90 minutes across ALL high-beta groups, on new sessions.
3. **A direction-free "this group is in play" tag (registry KH-15).** Bitcoin shocks sat next to big crypto-stock moves more often than chance in both blocks (94 against 65.6 expected; 51 against 28.8). No direction, tiny coverage (under 2% of the catalogue) for one group. Across 8-10 theme funds the coverage could be useful to setups that bring their own direction.
4. **How much of the short side can really be taken (registry KH-16).** A fifth of this study's "easy-to-borrow" shorts were under the short-sale restriction. The owner's up-day-short goal and every down-move capture number need to know what share of the catalogue's down-moves happens after the restriction trips.
5. **A cost lesson that reaches past this run:** every Kestrel bar study that quotes "after LR8" on bar prints (KH-02 included) leaves out the spread. Proposal B1 in `PROPOSALS.md`.

Do not re-run 1-minute crypto-shock → equity cells without a new mechanism; the spent holdout (2026-06-01..12-23) must not be re-cut. Any follow-up uses sessions from 2026-12-28.

---

## 11. Deviations from PREREG and process notes (every one)

1. The trigger is the bitcoin fund IBIT (and ETHA), not spot BTC/USD (thin venue); spot is a cross-check row. Fixed in PREREG before scoring.
2. Finalist cap: 3 cells including P0 (tighter than the task's example).
3. The third PROMISING clause is empty when the bar is exactly 1.5; fixed in FROZEN.md before the run.
4. Cell 22's 1x-fund and SPY-shock controls were not built (count as not met); cell 7's SPY comparison uses 3-sigma SPY shocks (the only list built); placebo minutes for cells 7 and 22 were built "by analogy" to the P0 rule (stated in BUILD.md before scoring).
5. The treasury group row uses a minimum of 2 followers (PREREG general rule is 3); descriptive only.
6. Capture is INFRA: catalogue overlap 57.7% against 60% (dollar volume summed from 1-minute bars is 0.79 of the stored daily figure, so the $95M floor acts like about $120M). An exploratory $75M-floor catalogue (62.3%) gives the same picture.
7. Holdout outcome tables were written at build time, 37 minutes before the freeze commit (leak skeptic F8); next run: write them only at the holdout step.
8. The dispatcher's spot spike-and-revert count covered all dates before the pre-registration (leak skeptic F7).
9. **Alpaca use:** dispatcher 183 crypto-bar GETs (at most 37 a minute, before the open); cost skeptic 330 GETs to the historical quotes endpoint (at most 18.8 a minute, holdout dates, a seeded sample of 160 events). The quotes sample was not in PREREG or in the run's data plan ("no bulk equity pulls"); it is small and paced, and is flagged here so the orchestrator knows. No bars pulled from Alpaca for equities, no order endpoint, no key in any file.
10. Build choices listed in `BUILD.md` section 6 (16 items).
11. This close-out did not edit HOLDOUT.md, FROZEN.md or the analyst reports; their corrected statements are in section 1 above, which supersedes them.

## 12. Data caveats

- **Bar tiers:** DEV and the first 88 holdout sessions are 2-year history bars (survivor-biased: almost no dead names); the last 53 holdout sessions are Live session bars. No session exists in both tiers. All three cells are weaker on the Live tier; feed and period cannot be separated. Bar signatures are continuous across 2026-10-05 / 10-06; only BITO is price-adjusted at the boundary (BITO has three adjustment breaks; it is used in bp only, as a control).
- **Name list and borrow flag are December 2026 facts.** The point-in-time liquidity rule removes names by session (BLSH eligible on 0 holdout sessions, SBET on 37) but cannot add names that died. BITF, BTBT, CAN, SMLR, ETQ are in none of the 451 packs. Names left off that pass the liquidity rule (ASST, ETOR, and the funds ARKB, BITB, ETHE, BITU, MSTY) were not scored (the reduced bars hold the 30 listed symbols only). No borrow fee is charged; 4.3% of DEV P0 short rows are in a name's first 60 sessions after listing.
- **Excluded sessions:** half-days 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24; short packs 2026-12-02, 2026-12-15; warm-up 2025-03-03..03-28; purge 2026-05-22..05-29. Locked block 2024-11-01..2025-02-28 never read (earliest stamps 2025-03-01 00:00 UTC crypto, 2025-03-03 14:30 UTC packs). No entry or decision before 09:50 (earliest shock bar 09:50, earliest entry 09:52).
- **Bitcoin fell over the span** (the fund went 48.9 → 44.0 at the end of DEV → 26.7 on 2026-12-23), so the holdout is a falling market for the group; long and short are shown apart.
- **Spot crypto bars** (Alpaca's own venue): sparse 2025-03-14..2025-09-15, 42% of spot bars at shock minutes are built from quotes with no trade; used only as a cross-check.
- **Placebo coverage:** 128 of 753 DEV P0 events and 88 of 431 holdout P0 events have no usable placebo minute (cell 22: 91 of 410; cell 7: 10 of 223).
- **Quotes sample:** 2026-06..12 only; applying it to DEV rows is rough; leveraged funds other than ETHU not sampled; the short-sale restriction is rebuilt from regular-session bars (an approximation).
- **Hedged drift is not money:** it needs a second leg in the bitcoin fund and pays costs twice.

## 13. Files

- Plan and freeze: `PREREG.md`, `DISPATCH.md`, `FROZEN.md`. Build: `BUILD.md`, `build/`, `code/`.
- Reports: `ANALYST_A.md`, `ANALYST_B.md`, `ANALYST_C.md`, `HOLDOUT.md`, `SKEPTIC_LEAK.md`, `SKEPTIC_STATS.md`, `SKEPTIC_COSTS.md`. Proposals: `PROPOSALS.md`.
- Numbers and scripts: `analyst_a/`, `analyst_b/`, `analyst_c/`, `holdout/` (`score_frozen.py`, sha256 `69e6aa6e…f8724efa1`, committed before the run), `skeptic_leak/`, `skeptic_stats/`, `skeptic_costs/`.
- Data tables are not in git. The scratch folder (reduced 1-minute grids, event / row / placebo tables, crypto bars, quotes sample; 1.7 GB) was deleted at close-out. Everything except the quotes sample rebuilds from the code above and the public bar packs; the quotes sample rebuilds with `skeptic_costs/03_quotes_sample.py` (330 paced GETs, seed 20261228).

**Verdict: FAIL** — sharp bitcoin / ether minutes after 09:50 do not lead the crypto stocks beyond their beta in any tradable way (primary: DEV +1.8 bp, day t +0.91; HOLDOUT +2.0 bp, day t +0.68, −0.6 bp per event; −0.061R to −0.100R after LR8-strict, −0.081R to −0.114R at the quote); the one repeating cell is a joint bitcoin + SPY jolt effect worth a quarter to a twentieth of its cost.
