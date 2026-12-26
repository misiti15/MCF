Educational only — not financial advice

# B13 — which pool shorts survive on stocks we can actually short? (Explorer-B, 2026-12-26) — verdict: **FAIL**

**Short answer: none. On 2021 to 2024, years they were not picked on, the 111 pool shorts made nothing before costs and lost 0.128R a trade after costs. Funds and late fills were not the problem. The rules had been picked on two years when shorting almost any stock at those moments paid.**

- **Recent years, tradable basis:** 2 of 111 rules pass a simple health check (POOL1222-158 and -067). Pure luck would pass about 10.
- **Older years:** both fail. So do all 7 kinds of idea in the pool.
- **3 of the 111** are above zero on the older years. All 111 were above zero in the pool file.
- **Nothing trades Live from this list,** so no seat is affected.

![By year](charts/by_year.png)

- **Tradable basis:** easy-to-borrow ordinary shares, filled at the next minute's open, costs at least as strict as LR8.
- **RECENT** = 2024-10 to 2026-12, the years the generator picked on. **OLD** = 2021-01 to 2024-09. B12 had already looked at the pooled 60-minute move in OLD; this is the first scoring with the rules' own stops and targets.
- Unless labelled Live or 2-year screen, every number comes from a **one-off 5-minute simulator (E4, B13)**. It reproduces the published pool for 108 of 111 rules, and a separate rebuild matched all 955,015 trades. The locked block was never read.

## 1. The main result
Mean of 111 rule averages, R per trade:

| | OLD | RECENT | RECENT without 3-11 April 2025 |
|---|---|---|---|
| Trades / days | 449,486 / 936 | 285,548 / 457 | 259,733 / 450 |
| Before costs | **−0.000** (range −0.035 to +0.037) | +0.155 | +0.099 |
| Average stock shorted at the same minutes, before costs | −0.006 | +0.120 | +0.060 |
| Cost | 0.128 | 0.102 | 0.103 |
| **After costs** | **−0.128** (−0.165 to −0.089) | +0.053 (−0.031 to +0.130) | −0.004 |
| Day t | −6.7 | 1.2 | −0.1 |
| W/o best day | −0.132 | +0.017 | −0.018 |
| Best-day share | none, total negative | 69% | none, total negative |

- **It was mostly the timing, not the stock.** About three quarters of the recent before-cost profit also went to an average stock shorted at the same minute. Shorting SPY at those moments did as well.
- **It is not only the bull market.** 2022, a falling year, lost 0.086R after costs.
- **Better fills or lower costs cannot fix it:** before costs there is nothing on OLD.
- **Past rank says nothing useful.** RECENT and OLD ranks are unrelated (−0.07), and the gaps between rules are no bigger than noise. Only a rule's cost carries over.

## 2. The two survivors
| | n | days | avg R | day t | each day equal | w/o best day | best-day share |
|---|---|---|---|---|---|---|---|
| POOL1222-158, RECENT | 581 | 85 | +0.175 | 1.81 | +0.043 | +0.119 | 37% |
| POOL1222-158, OLD | 339 | 112 | +0.032 | 0.30 | +0.018 | **−0.035** | 199% |
| POOL1222-067, RECENT | 508 | 64 | +0.065 | 1.18 | +0.016 | +0.041 | 42% |
| POOL1222-067, OLD | 517 | 108 | **−0.229** | −2.06 | −0.062 | −0.247 | none, total negative |

- **067 is a real fail.** Its recent profit also vanishes (+0.001R) if a target must be traded through rather than just touched.
- **158 is not shown, not disproved.** The test could only see about +0.30R for a single rule. By the letter of the plan this adds the label **UNDERPOWERED**; it applies to these two rules only.
- The 7 idea types were tested well enough, and all lost clearly: −0.112 to −0.143R, with the top of every range below zero. This is about these rules, not every possible short of that kind.

## 3. Was it the funds? No
| | RECENT | OLD |
|---|---|---|
| Funds' share of short trades / of the published profit | 21% / 22% | 20% / – |
| Taking funds out changes the average by | −0.002R (−0.009 to +0.008) | – |
| Stocks minus funds, same rule, before costs | −0.071 (picked years, biased) | +0.006 (−0.023 to +0.035) |
| Stocks minus funds, same rule, after costs | −0.024 | **+0.057** (+0.027 to +0.087) |

- Funds cost more per R (0.179 against 0.128 on OLD), so they are the worse shorts after costs, but their share of the profit was ordinary.
- **Next-minute fills cost 0.004R; the stricter cost model cost 0.037R.** Filling 1 or 2 minutes later changed the pool by −0.002R and +0.006R before costs, both within noise.
- **The borrow list is steady for shares:** 98 to 99% of the listed shares were still easy to borrow on each of 17 recorded days since November.

## 4. A few crowded days made the record
- **Counting each day once, 101 of 111 rules lose on RECENT** (−0.079R on average). Costs do much of that: before costs 29 of 111 are negative.
- The busiest tenth of days held 45% of trades and made +30,937R. The other nine tenths lost 23,515R. 2025-04-08 alone made more than the whole net total.
- **A capped account would not have earned the average.** With at most 10 trades per rule per day the recent average is −0.043R (n 89,568, day t −1.8, w/o best day −0.056).
- **Heavy days are no signal either.** On OLD the busiest days did no better than the rest (−0.128 against −0.122R).

## 5. Live (description only)
Live 2026-10-06 to 12-23, 55 sessions, no Graveyard, LR8 R. None of the 111 pool rules has traded Live.

| Live shorts | n / days | avg R | day t | each day equal | w/o best day | best-day share |
|---|---|---|---|---|---|---|
| Stocks | 11,580 / 55 | −0.108 | −1.45 | −0.103 | −0.144 | none, total negative |
| Funds, not inverse | 1,881 / 54 | −0.103 | −0.91 | −0.052 | −0.132 | none, total negative |
| Setup Generator shorts, all kinds | 3,495 / 44 | +0.002 | 0.02 | −0.078 | −0.083 | over 100% |
| – since ARENA (12-02) | 1,235 / 16 | +0.109 | 1.17 | −0.030 | +0.030 | 78% |

- **Stocks and funds did about the same Live.** Within the same setup the difference is not reliable (−0.030R on the same day, t −0.62).
- **Borrow skips hit funds, not shares:** 40% of fund signals and 81% of inverse-fund signals were skipped, against 0.7% for shares.
- **The Generator's Live short average leans on busy days.** 11-20 alone made +288R on all Live names, while the whole record sums to about −16R. With 44 days this is a direction, not a result.
- Rule changes in the window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA 12-02, HALT-SCALE 12-03.

## 6. What to take from this
1. **A good 2-year-screen result is a reason to test a setup, not evidence that it works.** The same 111 rules went from +0.080R published to −0.128R on years they were not picked on.
2. **Check generator rules on 2021 to 2024 before giving them seats.** It takes about 20 minutes for the whole pool. Proposed in PROPOSALS.md as information shown beside the rule, not a pass mark (rule 26).
3. **What not to conclude:** this does not say all shorting fails, that the opposite trade works (a mirror-image long also lost, −0.101R, n 120,597, day t −4.9, w/o best day −0.113), or that any Live short should be switched off.
4. **For B8's "stock picking is real but small":** here that part was +0.035R before costs on the picked years and +0.005R on the older ones. Against stocks of similar volatility it is +0.002R after costs (t 0.4). B8 used a different set of rules.

## Counting, checks and limits
- **Configs:** 111 (health check) + 2 + 7 planned tests, on top of the 66,000 behind the pool. Roughly 700 post hoc cells by analysts and skeptics are description only. Rule 148 is above zero in both periods, but it is one of 111 seen afterwards and failed the health check.
- **Rule 31:** the screen's simulator has no next-minute fill, so this study used its own path code. It matched the original on 40,000 made-up trades and on the published pool.
- **Dead names are missing** (today's symbol list), which makes shorts look worse. At 5 to 10% of trades they would need to average +1.2R or more to change the result.
- **Today's borrow list** is applied to the past; the largest stocks alone also lose (−0.087R, n 85,360, day t −3.9, w/o best day −0.092).
- OLD costs weigh more because stocks moved less (daily range 3.05% against 3.84%).
- Deviations, method warnings and small data defects are in ADDENDUM.md.

Files: PREREG.md, ADDENDUM.md, PROPOSALS.md, code/ (build and factor make the trades; gate, p2, t1–t5 = analysts; sk_* = skeptics), results/ (t3_rules_old.csv lists all 111), charts/. The bars were scratch and are deleted; B12's fetch.py, factor.py and build.py rebuild them.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B13 is done: FAIL. No testing-admission candidates, no setup changes; none of the 111 rules has a seat.
- PROPOSALS.md has one process proposal for the owner (a 2021-2024 check shown beside new Generator picks, information only), a housekeeping note on bar packs and one backlog line.
- New topics B49-B52 are in TOPICS.md; the short half of B44 is answered. Commits: plan 0ba35ed5, frozen survivor list 7eba7816, results and topics 7c2c862a.
