Educational only — not financial advice

# B22 skeptic K1 — identification and statistics review

Source of every number: **10-year bars event study** (the analysts' scratch panel; no simulator, nothing Live, no network call). Locked block 2024-11-01..2025-02-28 never read (guard in the loader). Code: `code/k1_checks.py`. Numbers: `results/k1/k1_checks.csv` and the small csv files next to it. 33 extra statistics were computed; all are after the fact and exploratory.

Words. *Slope* = share of the 09:50-13:00 move that carries on (+) or comes back (−) from 13:00 to 15:55. *DiD* = change in treated names minus change in control names. *SE* = standard error.

## What did NOT break (confirmed)
1. **C01 reproduces.** −0.0034, SE 0.0302 (analyst: −0.003, 0.030).
2. **The SE is not too small.** By day 0.030; by name 0.028; by day and name together 0.027; allowing for carry-over between days 0.026; random labels 0.030. Day scores are not positively linked from one day to the next (−0.11).
3. **No one name or month makes it.** Without any one treated name: −0.016 (no GOOGL) to +0.011 (no AMZN). Without any one control: −0.009 to +0.002. Without any one month: −0.016 (no 2026-06) to +0.010 (no 2026-02).
4. **Other ways to measure "comes back" give the same null.** Ranks −0.036 (t −0.84); signs only +0.003; big mornings only +0.028; raw bp +0.022; against the 15 calmer controls −0.018; against the 15 wilder ones +0.012; treated expiry days only −0.013. None beyond 1 SE.
5. **News-day rule does not select differently.** 4.4% / 4.8% (treated before / after), 4.9% / 5.1% (control). 0.01% of rows clipped.
6. **Analyst 3's Day t values reproduce from the trade file** (all 18 CONFIRM cells; the "at zero cost" values too).
7. **One family for everything looked at** (17 mechanism tests + the Feb-Mar hint): smallest p 0.113 (C13), Holm p 1.00. Nothing survives.

## Findings (what the write-up must change)

**F1 — WEAKENS. "A 2026 fact, not an options fact" says more than the design can show.**
- The control design can only see an effect that is LARGER in the treated names. If hedging in the eight largest stocks spills into the rest of the market, both groups move and the DiD is zero.
- The shift in the pooled 38 names is largest exactly at the listing month: of 14 possible monthly cut dates, 2026-02 has the most negative t (−3.0). But 6 of the 14 cuts have t below −2, so the timing is not sharp.
- It is not a mechanical effect of the SPY hedge: without the hedge the controls still move (+0.006 to −0.039; C05 cells).
- Evidence against a lasting option effect: the expiries stayed, the reversal did not. Control slope Feb-Jun 2026 −0.057 (SE 0.022), Jul-Dec −0.039 (0.021), Oct-Dec +0.002 (0.034). Treated: −0.108, −0.062, −0.027.
- Correction: write "no EXTRA reversal in the treated names; a common shift started in the listing month and faded by Oct-Dec 2026; this design cannot tell a coincidence from a spill-over". Do not write that options are ruled out as the cause of the common shift.

**F2 — WEAKENS. "Market-wide" is too wide, and "2026" is too long.**
- Where it shows: 30 control stocks −0.055 (SE 0.021, t −2.7; 22 of 30 names more negative, sign test p 0.008; name-level t −4.1). 11 sector ETFs on the same two windows: +0.009 to −0.060, change −0.070 (SE 0.031, t −2.2).
- Where it does not show: SPY itself −0.019 (SE 0.111); QQQ + IWM −0.042 (SE 0.057). These cannot confirm or deny.
- Mornings were also bigger after: SPY average morning move 31.5 bp before, 39.8 bp after. A volatility change is mixed in.
- It is one before / after comparison found after looking, and it was gone in the last quarter.
- Correction: "in Feb-Sep 2026 liquid stocks and sector ETFs (measured against SPY) pulled back more in the afternoon; not visible in SPY; back to about zero in Oct-Dec 2026". Label it exploratory.

**F3 — WEAKENS. "Not underpowered" (Analyst 1) and "all underpowered" (Analyst 2) must be one statement.**
- With SE 0.030 the bars could show only large effects. If the true extra pull-back were 0.05: chance of "leaning" (p < 0.10) 64%, chance of passing Holm 28%. If it were 0.03: 39% and 11%.
- The NOT SUPPORTED bar could be met only if the estimate came out at about zero or above: 50% chance when the true effect is exactly zero, 5% when it is −0.05. "Misses by 0.003" is therefore not a near-refutation.
- Correction: "an extra pull-back of 0.10 is ruled out (interval −0.053..+0.046; random labels −0.051..+0.048). Effects of 0.03-0.05 could not be seen. The B4-sized drift in sector ETFs is about 0.03." Do not write "a hair from NOT SUPPORTED".

**F4 — WEAKENS (already hedged by Analyst 1). The Feb-Mar 2026 hint.**
- Treated-minus-control gap in Feb-Mar 2026 minus the BEFORE gap: −0.087. Random-label p for that window alone 0.039. After allowing for the four AFTER windows that were looked at: 0.163.
- Correction: if mentioned, give both p values and say "not a finding". It may be listed as a pre-registrable idea ("effect in the first weeks after a listing") for the XLF / XLE and wave-2 events, nothing more.

**F5 — WEAKENS. Analyst 2's X1 (sector ETFs, 2022-26 minus 2016-21, t −2.4).**
- Without 2026: t −1.75. With years as the unit (11 years): t −2.1, two-sided p about 0.06; year-shuffle p 0.035 one-sided.
- The break fits better at 2021 (t −3.2) than at 2022 (−2.4). This is the best of 8 break years, so it is searched; it does support "started before any relevant listing".
- 10 of 11 sector ETFs are negative.
- Correction: quote "t −2.4 on B4's own split; −1.75 without 2026; about 0.03 in size", and say the timing argument rests on a searched break year.

**F6 — cosmetic. Controls are not twins.** Treated names already pulled back more BEFORE the listing: gap −0.033 (SE 0.022); after −0.036. First half / second half of BEFORE: −0.031 / −0.034 (no drift). A monthly trend in the gap has t −1.6 (toward the story, so it does not hide an effect). Controls are more volatile (median daily range 3.6% against 2.9%) and trade a fifth of the dollars. Say so in one line.

**F7 — cosmetic. "6 of 8 estimates negative"** is not evidence: the eight share days and names. Analyst 2 says this; the final write-up should not turn it into a count.

**F8 — cosmetic. C08 (+0.143, two-sided p 0.074)** has 1 treated ETF and day-clustered errors only. Keep it as description; not OPPOSITE.

## Labels
- Mechanism **UNDECIDED (underpowered), not leaning** — CONFIRMED (both analysts), with the wording changes in F1 and F3.
- Trade grid **FAIL, 18 of 18** — CONFIRMED.
- "The 2026 shift is market-wide and not an options fact" — DOWNGRADE to "exploratory; common to stocks and sector ETFs in Feb-Sep 2026; cause not identified" (F1, F2).
- "C01 a hair from NOT SUPPORTED" — DOWNGRADE to "effects of 0.10 ruled out, 0.03-0.05 not testable" (F3).
- Analyst 2 X1 — keep as description with the weaker numbers (F5).

## Count
33 extra statistics (K02: 3, K03: 3, K04: 2, K05: 2, K06: 1, K07: 9, K09: 7, K10: 5, K12: 1). K01 and K11 are reproductions; K08 is a description of the inputs. No trade simulated; no Alpaca call.
