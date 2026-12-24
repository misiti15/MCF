Educational only — not financial advice

# B4 — Do sector ETF leaders after 09:50 keep leading? (Explorer-B, 2026-12-24)

**Verdict: FAIL.** The gap between the leading and the lagging sector ETF is far too small to trade, whether you follow it or bet on it closing. 0 of 124 trading rules passed; both finalists lost money in 2022-2026.

- **The main number:** from the decision to 15:55, leader minus laggard (market move removed) made **−1.25 bp a day before costs** (100 bp = 1%), t −1.38, 2,578 days. The trade costs **13.4 bp**, or 9.9 bp if the two SPY hedges are netted.
- **In R** (1R = 0.25 x daily ATR): −0.015R before costs, against a cost of 0.385R.
- **Often enough? Yes.** Every session has a leader; a strong one comes on 22-23% of sessions (about 55-70 days a year). Size is the problem, not frequency.
- **The sign changed.** 2016-21: +0.8 bp (t 0.6). 2022-26: −3.8 bp (t −2.9, looked at after the fact). Lately the gap has tended to close, but betting on that still loses 8.3 bp after full cost, 5.1 bp with netted hedges and about 0.1 bp at spread and fees only.
- **No sector ETF was seen to lead SPY.** 0 of 46 tests survived; chance alone would give about 2 near-misses, and we got 2.

**How new is this?** Mostly a repeat. outsider_1222 s33 and s34 had already failed on sector ranks in 2021-2026. New here: the 09:50 anchor, the beta hedge, later decision times, extra conditions, the sector-to-SPY test and 2016-2020.
So the last period was scored once in this study, but it was **not** an untouched holdout.

Source for every figure: **10-year ETF bars** (Alpaca 5-minute SIP bars, 2016-04..2026-12-23, locked block never requested). These are event-study returns, not live or simulated fills; T5 is the Backtester on the same bars.
No Live figures are used, so no rule or config change falls inside these numbers.

![Gap by year](charts/primary_by_year.png)

## 1. The gap by period (before costs, bp a day)
| Period | gap | t | full pair cost |
|---|---|---|---|
| 2016-04..2021-12 (FIT) | +0.77 | 0.62 | 14.5 |
| of which 2016-20, new for this idea | +1.60 | 1.14 | 14.9 |
| 2022-01..2024-10 (VALID) | −2.89 | −1.85 | 12.6 |
| 2025-04..2026-12 (TEST) | −5.28 | −2.33 | 11.4 (8.8 netted) |
| All | −1.25 | −1.38 | 13.4 (9.9 netted) |

- Planned label: **NO EFFECT SEEN / TOO SMALL TO TRADE.** With netted hedges TEST alone becomes "size unresolved": its range (−9.7 to −0.9) just reaches the 8.8 bp cost.
- 2026 is the strongest year (−10.2 bp, t −3.4), spread over 11 of 12 months. Without 2026 the later reversal is −2.05 bp (t −1.5).
- Entering 5 minutes later gives the same picture. The study could have seen a gap of about 2.5 bp, so a tradable one would have shown. A planted 10 bp effect was found.

## 2. The trading rules
- **2016-21:** 3 of 96 main rules were above zero after cost, 0 of 48 hedged. The best t (1.14) is well inside luck for 96 tries (3.18).
- **Conditions** (sectors spread out, quiet SPY, early lead, heavy volume): 0 of 16 above zero; none clearly helped.
- **23 ETFs instead of 11:** 0 of 12 above zero. At 10:30 following made +3 to +4 bp before costs, against about 8.5 bp of cost.

**Two finalists, really one bet.** Both short a sector ETF at 13:05 for 60 minutes. They share 272 days (correlation 0.64), and their early profit was a falling market plus spring 2020: without 2020 both lose.

| Finalist, after full cost | FIT (n, bp, R, t) | VALID + TEST (n, bp, R, t) | FIT w/o best day | FIT best-day share | years up |
|---|---|---|---|---|---|
| Short the strong leader | 314, +2.95, −0.033R, 1.14 | 250, −6.60, −0.153R, −2.96 | +1.86 bp | 37% | 2 of 11 |
| Short the strong laggard | 339, +2.34, +0.001R, 0.98 | 281, −10.39, −0.213R, −4.34 | +1.58 bp | 33% | 2 of 11 |

- VALID + TEST w/o best day: −7.11 and −10.75 bp. Best-day share has no meaning there because the totals are negative.
- **As a setup** (Backtester, 0.5 x ATR stop = 1R, exit 15:55): short leader −0.083R (t −2.25), short laggard −0.140R (t −3.59) on VALID + TEST. Both were already negative on FIT. This holds longer than the finalists' 60 minutes, so it is a related trade, not a replication.
- **One small trace:** the strong 13:00 leader, hedged, gives back +2.3 bp before costs (t 2.4, up in 10 of 11 years). Spread and fees alone are 2.3 bp, so nothing is left. It came out of 124 rules: no setup, no copy.

## 3. What this means
- Together with SECDIR, SECPERSIST, SECGAP, PAIRS-1127 and s33 / s34, "follow or fade the leading sector" has now failed for stocks and for ETFs. **Stop testing sector rank as a direction signal** unless costs change or there is a new reason.
- The mechanism "funds keep buying the leading sector all day" is not supported at a tradable size. We did not prove why, nor that prices are perfectly fair.
- Most of the cost is the LR8 safety cushion, not the spread: about 3.6 bp of the 11.4 bp in TEST is spread and fees.
- For SPY lead-lag, "none seen" is right, "none exists" is not: 8 of 46 ranges still reach SPY's 2.6 bp cost.

## 4. Counting, checks and limits
- **173 scored:** 96 + 46 + 16 + 12 = 170 configs, 1 primary test, 2 setups. The 3 earlier s33 / s34 configs come on top. Skeptic cuts (2022+ split, netted hedge, without 2020 or 2026) are post hoc.
- **Order:** the plan was committed before scoring and the finalists before VALID / TEST (e0748a53). oos.py ran four times for chart labels; its numbers did not change.
- **Skeptic 1** rebuilt signals, picks, costs, the main series and both finalists from the raw bars: all matched. The lead-lag tests, the condition tests and the Backtester's after-cost figures were not rebuilt.
- **Skeptic 2** asked for the sign change, the netted cost and the "one bet" wording to be stated; done above.
- **Known flaws, no verdict changes:** OIH was overcharged in early 2020 (worth at most 0.45 bp on the wide list); dividend drops count as range in the R unit (at most 0.004R).
- Spreads are medians from 5 random days a year. Borrow cost for shorts is not charged, which flatters the shorts slightly.
- **Rule 26:** no gate on a live setup, no day-type switch, no hedge promotion.

Files: PREREG.md, PROPOSALS.md, code/ (fetch, panel, lib, t1-t5, finalists, oos, skeptic1, skeptic2; needs B4_DATA), results/, charts/.
