Educational only — not financial advice
# t4: does LR8 charge at least what the tape says? By the letter: PASS
Source: Live (Alpaca paper) vs SIP tape, 11-12..12-23, 29 sessions; unfilled targets and missed stops are Live + 1-min counterfactual.
M = LR8 charge minus tape cost, R per trade; plus = we charged enough. [ ] = 90% range, whole sessions resampled (low end = one-sided 95%).

**Pooled testing M +0.0293R [+0.0265, +0.0319]**, 18,110 lots, day-clustered t 17.6. LR8 charged 0.0323R; the tape cost was 0.0030R.
Equal weight per account +0.0283 [+0.0257, +0.0308]; $-weighted +0.0209 [+0.0181, +0.0238]; median lot +0.0193. Graveyard (info) +0.0414 [+0.0374, +0.0460].
**Cells:** all 18 testing cells are above zero, none UNDER-CHARGED / WATCH / THIN (Holm p = 1.0 in each). Lowest: E +0.0203 [+0.0171, +0.0245], D +0.0221
[+0.0199, +0.0244], after 15:45 +0.0232 [+0.0221, +0.0243]. Highest: 50+ shares +0.0494 [+0.0425, +0.0559], Gen +0.0479 [+0.0391, +0.0595].
**Rule change 12-02 (ARENA: 1R halved, -2R stop everywhere):** before +0.0299 [+0.0254, +0.0339]; from +0.0283 [+0.0264, +0.0300]. No cell below zero in either part
(50+ shares from 12-02 is THIN, 81 lots). Smaller changes also fall inside: 11-19 target check, 11-20 stop rounding, 11-21/23 burst brake, 12-03 halt scale.
**Days:** 29 of 29 above zero; worst 11-23 +0.0164; leave-one-day-out +0.0281 to +0.0300. Best day 11-25 = 15% of the total; without it +0.0286 [+0.0258, +0.0316].

**What to read before trusting the PASS**
1. Paper fills copy the quote, and our tape price is that quote too. [added] Paper equals the tape price exactly on 72% of entries, 64% of market exits, 55% of stops.
   So a small tape cost is largely built in. This shows paper is not better than the quote; it cannot show what a real order would lose. Not "safe for real money".
2. [added] Break-even: LR8's cushion is used up by about 2.0 bp [1.8, 2.1] of extra real cost on each market order (entry and non-target exit).
3. The plus is not on every leg. Own-lot margins: entry +0.0081 [+0.0075, +0.0087], stop +0.0522 [+0.0481, +0.0579], market exit +0.0134 [+0.0126, +0.0143],
   **target -0.0049 [-0.0062, -0.0035]** (3,873 lots; still minus from 12-02, -0.0030 [-0.0040, -0.0022]). Five targets that would not have filled cost 4.6R of it; the rest is
   mostly the limit's rounding to the cent. With the entry charge, target lots are +0.0035 [+0.0020, +0.0049]. Stops give over half of the pooled margin (+0.0157).
4. Orders above the displayed size: 0.3% of entries (50+ shares: 6.5%); with same-minute orders added up 0.6% (7.4%). At 10x size 12%, at 50x 70%: this audit says nothing there.

**Variants (pooled M; all PASS, no cell flagged):** target always filled +0.0296 [+0.0268, +0.0322]; latency 0 s +0.0338 [+0.0304, +0.0369], 1 s +0.0289 [+0.0262, +0.0317],
2 s +0.0283 [+0.0255, +0.0312]; [added] odd lots trigger +0.0320 [+0.0287, +0.0352]; stop at the paper exit time +0.0279 [+0.0254, +0.0305]; without wide / stale quotes +0.0293
[+0.0266, +0.0320] (130 lots out); borrow 1.2 bp on shorts +0.0238 [+0.0213, +0.0261]; missed stops +0.0288 [+0.0260, +0.0314] (20 lots, -9.6R; 12 in the flatten window).
**Secondary:** weakest cuts are target lots (above), time stops +0.0114 [+0.0100, +0.0131], spread < 2% of the stop +0.0174 [+0.0151, +0.0195]. Long +0.0286 [+0.0258, +0.0314],
short +0.0298 [+0.0252, +0.0344]. Stop cases a / b / c: +0.0521 [+0.0481, +0.0578] / +0.0372 [+0.0091, +0.0538] / +0.0542 [+0.0464, +0.0611]; c (547 lots) cannot show paper's lag.

**Setups:** 9 of 142 with >= 30 lots change sign, all from minus (LR8) to plus (tape), none the other way. All 9 are noise around zero: best day is above 100% of the tape total in each,
all are minus without the best day, day-clustered t between -0.64 and +0.87. Names and figures: results.json `setups`. No setup is judged here.
Testing average R stays below zero either way: LR8 -0.113 [-0.205, -0.026], tape -0.084 [-0.174, +0.001].

**LR8b (one refit, fitted 11-12..12-07, scored once 12-08..12-23, 12 sessions):** entry 0.04 bp, stop 0, market 0.01 (0.01c / 0.01 bp), target new charge 0.8 bp.
Out of sample pooled M +0.0023 [+0.0016, +0.0029] vs LR8 +0.0300 [+0.0286, +0.0312]; mean |M| over 19 cells 0.0031 vs 0.0326. "Good" by the letter.
Not a reason to cut charges: near-zero constants only say paper copies the quote (point 1). The useful part is the target charge LR8 lacks.
**Configs: 14** (6 planned, 5 in the amendments, 3 here: borrow, missed stops outside the flatten window, break-even). Re-run: `python3 analyze.py table.parquet [--png]` (~6 s).
