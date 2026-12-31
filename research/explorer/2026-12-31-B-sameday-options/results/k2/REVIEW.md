Educational only — not financial advice

# B22 skeptic review k2 — code and data lens (2026-12-31)

Source of every number: 10-year bars event study (5-minute bars; no simulator; nothing Live). Own code: `code/k2_common.py`, `k2_data.py`, `k2_score.py`, `k2_more.py`. Outputs here: `k2_data.txt`, `k2_score.txt`, `k2_more.txt`, `k2_slopes.csv`, `k2_more_slopes.csv`, `k2_trades.csv`, `k2_more_trades.csv`, `k2_more_trades2.csv`, `k2_c01_by_name.csv`. Nothing committed. The analysts' files were not changed.

Words: "slope" = how much of the morning move (09:50 to 13:00, in daily ranges) shows up again in the afternoon (13:00 to 15:55); negative = it comes back. "DiD" = the change in treated names minus the change in control names. "SE" = standard error. "Day t" = t of the per-day average.

## Bottom line
Nothing breaks. Every headline number was rebuilt from the raw bars and the daily file with separate code and matches. The data plumbing is clean. Five things weaken or need rewording (below).

## What was rebuilt, mine against theirs
| Item | Analyst | k2 |
|---|---|---|
| C01 primary DiD | -0.003 (SE 0.030), 14,553 rows / 404 days / 38 names | -0.0034 (SE 0.0302), same rows (K01) |
| C01 few-names check | p 0.466; chance spread 0.032 | p 0.461; spread 0.031 (own draws, K06) |
| C01, one vote per name | not run | -0.002 (SE 0.031 across names, K13) |
| C03 / C07 / C08 / C10 | +0.028 / -0.058 / +0.143 / -0.021 | +0.028 / -0.058 / +0.143 / -0.021 (K14-K16, K18) |
| C11 / C12 | -0.049 (0.067) / -0.083 (0.072) | -0.049 (0.067) / -0.083 (0.072) (K07, K08) |
| C19 / C20 placebos | -0.003 / -0.023 | -0.003 / -0.023 (K19, K20) |
| C23 CONFIRM | 74 trades / 45 days, +13.5 bp before, +7.6 after cost, +0.048R, Day t +0.37, w/o best day +0.022, w/o top 2 -0.004, best-day share 55% | same 74 trades; +13.5 / +7.2 bp, +0.044R, Day t +0.33, +0.019, -0.007, 59% (K11; hedge leg charged in full) |
| C29 CONFIRM | 74 / 45, +17.7 / +15.0 bp, +0.130R, Day t +1.15, +0.076, +0.046, 45% | +17.7 / +15.0 bp, +0.130R, Day t +1.15, +0.076, +0.046, 45% (K12) |
| C35 CONFIRM | 239 / 132, -2.2 / -4.4 bp, -0.086R, Day t -0.50 | -2.2 / -4.3 bp, -0.083R, Day t -0.46, w/o best -0.126, w/o top 2 -0.155 (K24) |

## Data checks (all pass unless said)
- **Locked block 2024-11-01..2025-02-28:** 0 rows in the panel, the bar files, the daily file, the expiry lists, the quotes sample and the option-volume file. Daily data stops 2024-10-31 and restarts 2025-03-03.
- **Clock and daylight saving:** SPY's 09:30 bar open equals the daily open (median difference 0; 99th percentile 1.3 bp) in winter and summer alike; volume peaks in the first and last bars in both seasons. Bar 42 is 13:00 and bar 77 is 15:55.
- **Half days:** the 21 short sessions seen in SPY volume are exactly the hard-coded list; none is in the panel.
- **Prices:** p0950, p1300, p1305, p1555 equal the raw bar opens on all 16,887 Block S rows. No fallback price was needed in Block S. The 9:30 open is never used.
- **Look-ahead:** ATR20, prior close and beta rebuilt from prior sessions only; ATR and prior close match to rounding, beta within 0.04 (variance convention). Control list and matching use 2025-09-02..2026-01-15 only.
- **Splits:** one in the window (NFLX 10-for-1, November 2025); handled. No 15:55 close differs from the daily raw close by more than 3%.
- **Duplicates:** none (block, wave, symbol, date). The E1 / E2 overlap is two labelled blocks, clustered by calendar day.
- **Flags:** treated / post / period match `expiry_check.csv`. INTC ends 2026-10-26. GOOG and the wave-2 names are not in the pool. Pool names show expiries from Monday to Thursday only on three holiday-shifted days.
- **Costs:** the stock leg equals `mcf.costs.lot_costs` trade by trade (entry and exit and fees). See finding 3 for the hedge leg.

## Findings
1. **Shared 13:00 price (WEAKENS, small).** The morning ends and the afternoon starts on the same print, which adds a little false reversal. With the afternoon starting at the 13:05 open: C01 goes from -0.003 to +0.003 (SE 0.030, K02); C12 from -0.083 to -0.070 (SE 0.070, one-sided p 0.16, K10); C11 is unchanged (-0.049, K09). Cell levels shrink by about 0.005-0.01 (treated after: -0.085 to -0.075). The before-cost fade drops by about 2 bp of 15 (control after +14.9 to +12.8 bp; treated +15.0 to +12.2 bp; K25-K28). Correction: state this, and quote fade sizes from the 13:05 entry.
2. **The primary label is on a knife edge (WEAKENS the wording, not the label).** The lower end of C01's 90% interval is -0.053 as scored, -0.045 with the 5-minute gap after (K02), -0.056 with the gap before (K03), -0.052 from random labels (K06), -0.053 by name (K13). The bar is -0.05. Correction: keep UNDECIDED by the letter, but say plainly that an effect of 0.06 or more is ruled out and that C01 was NOT underpowered (smallest visible effect 0.09). Analyst 2's line "all tests are underpowered" is true of C11-C18 only and must not be written about the primary.
3. **Hedge leg cost is light (cosmetic).** The analysts charge 2.0 bp x beta. The full LR8 line on the SPY leg, fees included, is 3.59 bp against 3.25 bp per trade. C23 goes from +0.048R to +0.044R. No label changes. Also: the SEC fee is charged before 2026-04-04, when `mcf.costs` has it at zero (0.2 bp too strict in early FIT).
4. **Analyst 1's salvage note understates the cost (WEAKENS the salvage).** "About +0.15R before costs, cost about 0.06R" becomes, with entry at 13:05 and both legs plus the hedge charged: controls 770 trades / 197 days, +5.5 bp, +0.053R, w/o best day +0.027, w/o top 2 days +0.012, best-day share 51%, Day t +1.58 (K27b). Treated 189 / 121, +6.9 bp, +0.058R, w/o best +0.034, w/o top 2 +0.019, share 43%, Day t -0.04 (K28b). Cost is 0.08R (controls) and 0.07R (treated). By half-year, controls: +0.087R (February to 10 July), +0.007R (13 July to December; K29: 328 / 95, Day t +0.54, w/o best -0.019). Analyst 3's "gone after July" holds on all weekdays, not only on its Monday / Wednesday / Friday subset (K30 -0.052R, theirs -0.049R). Correction: no trade idea follows from the 2026 fade.
5. **C08 is more clearly the wrong sign (WEAKENS any "most estimates are negative" spin).** IWM against SPY + QQQ: +0.143 (two-sided p 0.074); with the 5-minute gap +0.158 (SE 0.075, t +2.11, two-sided p 0.035, K17). Three names, so not OPPOSITE by the bars, but the write-up must not count Block E as mild support.
6. **"A 2026 fact" needs its dates (cosmetic to WEAKENS).** All 38 names pooled, slope after minus before: -0.057 (SE 0.019, t -3.0; without its 2 most influential days -0.045, t -2.6; K21, K22). October-December 2026 against before: -0.005 (SE 0.032; K23). Correction: say "February-September 2026, back to zero in the last quarter", one period comparison made after looking.
7. **Expiry calendar, two odd Tuesdays (cosmetic).** After a Monday holiday the wave-1 names show a Tuesday expiry on 2026-05-26 but none on 2026-02-17 or 2026-09-08. Either the programme skipped them or Alpaca's list has a gap. At most 16 rows on the comparison side of C11 (675 rows). One stub day (INTC 2026-10-19, 1 contract) is flagged as an expiry day; 1 row in C13, no trade.
8. **Not rechecked:** C13-C18, C21, C22, the option-volume pull behind C18, C24-C28, C30-C34, C36-C40, and the measured spreads (taken as given).

## Labels
- Analyst 1, mechanism UNDECIDED, not leaning: **CONFIRM** (wording per finding 2 and 5).
- Analyst 2, UNDECIDED, placebos clean, dose wrong sign: **CONFIRM** for C11, C12, C19, C20; C18 not rechecked. Drop "6 of 8 negative" as salvage: the estimates share rows and the 2026 period.
- Analyst 3, FAIL on all 18 cells: **CONFIRM** (C23, C29, C35 rebuilt).
- Analyst 1's salvage note: **DOWNGRADE** to "no tradable salvage" (finding 4).

## Configurations added by k2: 33
K01-K13 (C01 rebuilt, four bar-alignment variants, own few-names check, by-name view, C11 / C12 rebuilt and with a gap, C23 / C29 rebuilt), K14-K24 (C03, C07, C08, C08 with a gap, C10, C19, C20, pooled 2026 change, without 2 days, last quarter, C35), K25-K26 (C02 cells rebuilt), K27a / K27b / K28a / K28b (fade from 13:05, before and after cost), K29-K31 (control fade in the second half by weekday set). One first run of K27-K31 had a bug in my own code (SPY prices taken from a filtered table, so some hedge legs were empty); it was fixed and re-run with a guard, and only the corrected numbers are reported.
