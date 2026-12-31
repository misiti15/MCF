Educational only — not financial advice

# B23 — configurations counted (source of every number: "10-year bars event study")

Scored so far: **0**. Listed: **14** (PREREG section 6). `score.py` counts the table rows below (lines that start with `| C` or `| X`); the Day t bar for PASS is sqrt(2 ln N) = 2.30 at N = 14 and only goes up. Any new cut, threshold, window or re-run with a changed definition gets a new row (`| X01 | ...`) BEFORE it is run.

| # | Family | What | Scored |
|---|---|---|---|
| C01 | primary | D0..D3, all eligible ipo names, short 09:50 -> 15:55, SPY-hedged | no |
| C02 | secondary | D0 only | no |
| C03 | secondary | run-in D-3..D-1 | no |
| C04 | secondary | C01 on names easy to borrow today | no |
| C05 | secondary | C01 on DV20 >= $50M | no |
| C06 | secondary | C01 on run-up >= 1.20x first-day close | no |
| C11 | secondary | after-drift D4..D8 | no |
| C12 | secondary | long mirror of C01 | no |
| C07 | placebo | fake lock-up day at +150 calendar days, identical pipeline | no |
| C08 | placebo | fake lock-up day at +210 calendar days, identical pipeline | no |
| C09 | description | overnight part (prior close to 09:50), gross | no |
| C10 | description | C01 on direct / despac names | no |
| C13 | description | C01 without ADRs (added by the pre-scoring review) | no |
| C14 | description | C01 with news days kept (added by the pre-scoring review) | no |

List rules tried: 1 (results/list_method.md), fixed before any outcome for placeholder bars, open-step order, pre-market prints, relisting suspects, the D-32 window and name-filter losses.
