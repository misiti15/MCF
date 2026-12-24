Educational only — not financial advice

# B6 — Does a big news gap that holds keep going? (Explorer-B, 2026-12-24)

**Verdict: FAIL.** Stocks that gap 5% or more on five times normal early volume do drift a little further, but only by about what it costs to trade them. The Outsider's promising 39 trades did not carry over to new stocks.

- **The rule on new stocks and years:** 2,850 trades on 1,462 days made **−0.017R** a day after costs (day t −1.03). Best guess for the true value: between −0.05R and +0.02R. By the plan's wording this is "ruled out", not "unproven".
- **Why:** the move with the gap was **+33 bp before costs** (100 bp = 1%), and costs were **32 bp**.
- **The original lead was a small lucky sample.** We rebuilt its 39 trades exactly (+154 bp, +0.20R). The same rule on all other stocks made +0.8 bp.
- **0 of 12** versions passed. The only clear result is a loser: betting against a gap that failed made −0.052R (t −3.30).

Source unless labelled: **1-minute event backtest**, 2016-02..2024-10 and 2025-04..2026-12, real bid-ask spreads from recorded quotes. The locked block was never requested.

![Path after 10:00](charts/path.png)

## 1. The rule and the test
At 10:00, buy a stock that gapped up 5%+ on 5x normal early volume and sits above its first 15 minutes' high; short the mirror image. Stop at the other side of the first 30 minutes, exit 15:55. Copied unchanged from the Outsider's s51.

What was new: every US stock instead of 159, dead tickers included (3,159 found, such as Twitter and SVB), ten years, and measured spreads. Averages give each day one vote.

| Net R after costs | trades / days | avg R | day t | w/o best day | w/o best 2 | best-day share |
|---|---|---|---|---|---|---|
| **All new evidence** | 2,850 / 1,462 | **−0.017** | −1.03 | −0.021 | −0.025 | n/a (total negative) |
| 2016-2020, all names | 1,097 / 628 | −0.025 | −1.10 | −0.030 | −0.033 | n/a |
| 2021 to Oct 2024, new names | 1,071 / 554 | +0.006 | 0.19 | −0.005 | −0.014 | n/a |
| Apr 2025 to Dec 2026, new names | 682 / 280 | −0.046 | −1.34 | −0.055 | −0.063 | n/a |
| The Outsider's 159 names since 2021 (replication only) | 134 / 122 | +0.103 | 1.65 | +0.086 | +0.069 | 20% |

## 2. All 12 versions
| Version | trades / days | avg R | day t | w/o best day | best-day share | 2016-20 / 2021-24 / 2025-26 |
|---|---|---|---|---|---|---|
| V1 the rule | 2,850 / 1,462 | −0.017 | −1.03 | −0.021 | n/a | −0.025 / +0.006 / −0.046 |
| V2 volume 3x instead of 5x | 3,915 / 1,685 | −0.014 | −0.95 | −0.018 | n/a | −0.009 / +0.008 / −0.070 |
| V3 longs | 1,440 / 944 | −0.044 | −2.01 | −0.050 | n/a | −0.047 / −0.031 / −0.062 |
| V4 shorts | 1,410 / 905 | −0.004 | −0.18 | −0.010 | over 100% | −0.004 / +0.023 / −0.059 |
| V5 earnings gaps | 1,356 / 754 | −0.025 | −1.25 | −0.029 | n/a | −0.036 / +0.009 / −0.066 |
| V6 other news | 688 / 538 | +0.012 | 0.39 | +0.007 | n/a | −0.001 / +0.018 / +0.016 |
| V7 gap 5-10% | 1,623 / 1,051 | −0.052 | −2.49 | −0.058 | n/a | −0.079 / −0.018 / −0.063 |
| V8 gap 10%+ | 1,227 / 853 | +0.006 | 0.25 | +0.000 | 60% | +0.070 / +0.003 / −0.097 |
| V9 gap failed, trade against it | 2,511 / 1,418 | −0.052 | −3.30 | −0.054 | n/a | −0.074 / −0.032 / −0.041 |
| V10 not already running | 1,404 / 942 | −0.006 | −0.28 | −0.013 | n/a | −0.027 / +0.054 / −0.071 |
| V11 smaller ($20-100M a day) | 1,789 / 1,144 | −0.028 | −1.39 | −0.032 | n/a | −0.027 / −0.027 / −0.031 |
| V12 larger | 1,061 / 759 | −0.014 | −0.55 | −0.021 | n/a | −0.031 / +0.073 / −0.111 |

Best-day share is over all trades' total R; "n/a" means that total is negative. V9 is the only one that survives the 12-try luck check, and it is a loss. Earnings gaps did no better than other gaps; 806 of the 2,850 trades could not be labelled either way.

## 3. What the gap really does after 10:00 (after the fact)
- **The direction is right, slightly.** Before costs: +0.038R (t 2.34). Flipping sides at random did worse in 99% of draws. It is real information, too small to pay for itself.
- **Nearly all of it is stocks already down 10% or more**, where US rules only allow shorting above the bid. Those 1,172 shorts made +71 bp before costs (t 3.27) and +0.026R after (t 1.11; w/o best day +0.018R; best-day share 17%), and lost 0.072R in 2025-26. Our fills there are uncertain.
- **Everything else** (1,678 trades) made −0.063R (t −3.07; w/o best day −0.068R).
- **Holding is not proven to matter:** held gaps beat unheld ones by 23 bp (t 1.42; the plan needed 2). The R gap looks huge (−0.307R for unheld), but tiny stops cause most of it.

## 4. Why the original looked good
- One day (19 Aug 2026, Moderna +3,258 bp) and counting trades instead of days made much of the +154 bp. It was also picked as one of the best of 84 setups on those same months.
- On the same 159 names outside those months: +0.053R, t 0.98 (w/o best day +0.039R, best-day share 33%).
- Is the list itself special? Old against new names since 2021: +0.115R, t 1.74. Suggestive, not proven, and nearly all from 2025-26. Hindsight in the list does not look like the main cause.

## 5. Live check (Live, LR8 R, 9 testing accounts pooled, no Graveyard, 2026-10-06..12-23; description only)
| | trades | avg R per trade | day t | w/o best day | best-day share |
|---|---|---|---|---|---|
| stock gapped 5%+, trade with the gap | 1,686 | −0.187 | −1.96 | −0.219 | n/a |
| stock gapped 5%+, trade against it | 999 | +0.068 | −0.64 | −0.010 | 110% |
| stock did not gap | 19,884 | −0.133 | −6.34 | −0.146 | n/a |

- With-the-gap trades did about the same as other trades that day on the same side (−0.021R, t −0.33). "Against" is one day (11-23), and the order flips after 12-02. **No reason to change any setup.**
- Live skips stocks within 4 days of earnings, so this says little about earnings gaps.
- Rule changes inside the window: LR8 costs and the account halt 11-12, half-size lots 11-17, burst brake 11-23, ARENA rulebook 12-02.

## 6. Checks and limits
- **Order:** plan pushed (86b5b13f), then labels and scorer, committed (5b1e9e34) before scoring; that commit reached GitHub only with the first results, because the push was rejected. Two critics fixed the plan first (dead tickers, spin-offs posing as gaps, the uptick rule).
- **Skeptic 1** rebuilt V1-V4 and V9 in separate code: every shared trade's entry and exit matched; V1 −0.0185R. 60 trades pulled fresh from Alpaca all matched. V5-V8, V10-V12 and the comparison groups were not rebuilt.
- **Skeptic 2** tried to rescue it: even with free spreads V1 makes +0.022R, t 1.37. The 10:00 fills sit where the quotes say.
- **Spreads:** 14% of V1 trades lacked a quote at entry or exit and got a wide (75th percentile) spread. Using only trades with both quotes gives −0.017R.
- **Small flaws, no effect on the verdict:** the scorer uses one flat SEC fee before May 2025 (about 0.0003R). The spin-off and ticker-type labels came from agents: one saw later price moves for about 15 names while searching news, and seven odd gaps stayed unexplained and were kept in.
- **Dead tickers** of five letters were not searched. Easy-to-borrow flags are today's.
- **Configs: 12 planned, all run**; the idea's family is now about 911 tries. After the fact: about 74 cost / timing checks, 4,860 overlapping path cells, about 35 Live cuts. None is evidence for a rule.
- Earlier studies said the same: SC1 (0 of 12), ULT-28 (−0.048R), ER5 (−0.098R).
- **Rule 26:** nothing here is a gate, day-type switch or entry-speed project. Nothing was changed.

Files: PREREG.md, PROPOSALS.md, code/ (s0-s4 build, score.py, sk1-3 skeptics, an1-2 analysts; needs EG_DATA and Alpaca keys), results/, charts/. Raw data deleted; the build takes about 25 minutes.
