Educational only — not financial advice
# t3: entries and market exits (flatten, time stop, SPY exit)
Source: Live (Alpaca paper) vs SIP quotes. 18,110 usable lots, 9 testing accounts, 29 sessions (11-12..12-23). Ranges = session bootstrap, 5th-95th.
Rule changes inside the window: 11-19 target-quote check, 11-20 stop rounding, 11-21/23 burst brake, 12-02 ARENA (1R halved), 12-03 halt scale.
**Answer: on these legs LR8 charges more than the quote shows, at today's order sizes.** Not a statement about stops, targets or real money.

| Leg | lots | Quote worse than paper by (bp) | LR8 charges (bp) | LR8 minus quote (R per lot) |
|---|---|---|---|---|
| Entry | 18,110 | -0.06 [-0.08, -0.03] | 1.00 | +0.0081 [+0.0076, +0.0087] |
| All market exits | 8,771 | -0.02 [-0.10, +0.04] | 2.33 | +0.0134 [+0.0126, +0.0143] |
| - flatten | 7,439 | -0.02 [-0.11, +0.06] | 2.37 | +0.0145 [+0.0137, +0.0153] |
| - time stop | 1,256 | -0.05 [-0.16, +0.03] | 2.11 | +0.0071 [+0.0062, +0.0084] |
| - SPY exit | 76 | -0.13 [-0.32, +0.03] | 1.50 | +0.0161 [+0.0143, +0.0179] (thin) |

- Paper already pays the spread: 72% of entries fill exactly at the far-side quote 0.25 s after submit; 14% better, 14% worse. So LR8's 1 bp is a true extra.
- Entry delay 0 / 1 / 2 s: quote gap -0.06 / -0.02 / +0.03 bp; LR8 still +0.008R ahead. Market exits 1 / 2 s later: +0.014R both.
- Every account, size, price, side, period and spread cell is positive on both legs, and so is every session. Smallest entry cells: spread 20 bp+ +0.0039R, price < $10 +0.0042R, 50+ shares +0.0049R. One lot in 11 (entry) and one in 14 (market) is still charged too little.
- Before / from 12-02: entry +0.0078 / +0.0086R, market +0.0135 / +0.0133R. Best session removed: +0.0084 / +0.0136R. Equal weight per account: +0.0080 / +0.0134R.
**Closing minutes [added cuts]:** 15:55 +0.0140R (3,794 lots), 15:56 +0.0154R (2,770), 15:57 +0.0158R (252, 6 sessions), 15:58-59 +0.0150R (180, 2 sessions), half-day 11-27 +0.0131R (283, 1 session). No sign that paper flatters the closing rush.
**The exceptions:** 4 next-morning exits (all Gen, entered 11-13, closed 11-17): -0.087R, from one lot (VMRK -0.42R). 15 after-close exits (11-13): quote 6.5c worse, LR8 +0.003R, too few to judge. Worst entry: MP 12-04, -1.0R, stop only 7c away and a 2.6 s old quote.

**Size (scaling note for real money).** Share of orders bigger than the displayed quote:
| | today (median 6 shares) | 10x | 50x | part of the $ beyond the quote, today / 10x / 50x |
|---|---|---|---|---|
| Entry | 0.28% [0.15, 0.40] | 12.1% [9.6, 14.2] | 69.8% [68.5, 71.2] | 0.5% / 9.9% / 45% |
| Market exits | 0.03% [0.01, 0.07] | 6.6% [5.3, 7.9] | 54.3% [52.6, 56.3] | 0.03% / 5.3% / 34% |
| Stop exits | 0.49% [0.20, 0.73] | 13.1% [8.8, 16.8] | 71.2% [68.1, 73.8] | 0.7% / 10.8% / 47% |
[added] Same-minute orders added up over the testing accounts: 0.56% entries, 0.34% market exits, 1.5% stops. All 51 entries too big for the quote are in H (47) and G (4).
So this result holds near today's size. At 10x about 1 entry in 8, and at 50x most orders, need more than the top quote; LR8 has no size term.

**Fees** (sec.gov and finra.org could not be opened from here: rates below are from search extracts of those pages, not a full read)
- SEC Section 31: config $20.60 per $1M from 2026-04-04 = SEC advisory 2026-2; stays until 60 days after the FY2027 appropriation. No newer rate found.
- FINRA TAF: config $0.000195 per share, max $9.79 = FINRA 2026 schedule (SR-FINRA-2024-019). FINRA filed SR-FINRA-2026-021 to pause the fee for Oct-Dec 2026; whether it took effect is NOT confirmed. If so, LR8 overcharges by $48 over the window.
- CAT: config $0.00005 per share per side is an own estimate. Filings: CAT Fee 2026-1 $0.000001 + Historical 1A $0.000002 per share, one third per side = $0.000001. A December filing (Historical 2, $0.000021) would lift it to $0.000008; start date not found. LR8 books $24.69, published rates about $0.49.
- Booked fees match the config to the cent ($305 total, 0.0021R per lot). [added] Not modelled: if every fee were rounded up to a cent on every lot, about +0.0049R [0.0045, 0.0054] more (worst case; a daily roll-up would cost less).
- Borrow at 1.2 bp on shorts (LR8 books 0) = 0.0100R [0.0091, 0.0113] per short, more than the entry cushion of +0.0081R but less than entry + market together.
**Limits:** quotes have no queue, no impact and no missed fills. The paper-to-quote gap says nothing about signal-to-order delay. No cell verdicts here; the pooled verdict belongs to the scoring track.
**Configurations: 7** = 4 planned (headline, 0 s, 1 s, 2 s) + 3 [added]: wide/stale dropped (no change: +0.0081 / flatten +0.0145R), added-up size, penny rounding. Borrow is the planned sensitivity.
