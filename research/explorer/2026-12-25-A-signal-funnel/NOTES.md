Educational only — not financial advice

# A9: which entry rules stop signals that would have paid? (Explorer-A, 2026-12-25)

**Verdict: FAIL (nothing to loosen was found).** None of our entry rules was shown to block money-making signals. The two spread rules block
losers. For the two biggest rules of our own, the daily loss stop and the cost filter, 15 sessions are too few to tell.

**Yardstick** = an offline estimate after costs, never Live: the existing backtest engine on recorded 1-minute bars, half the quoted spread
in and out (not on targets), LR8 costs. On 5,893 trades we did take it reads 0.0065R above Live, correlation 0.963 (needed: within 0.05R
and 0.80). It is good for averages, not for single trades (typical gap 0.13R).

## 1. Where the signals go (Live counts, Testing A-H + Setup Generator, 12-02..12-24, 17 sessions)

![funnel](charts/funnel.png)

- 19,073 signals became 6,749 trades (**35.4%**). One signal = one setup, stock, side and day, counted at the first rule that stopped it.
- Longs fill 43.2%, shorts 29.6%. Most of that gap is borrow, and borrow-blocked shorts could not have been traded.
- "Account halted" is one account: 502 of 504 are the Setup Generator, 12-09..12-15. It kept the -20R halt that Testing A-H dropped on 12-03.
- Graveyard, separate: 7,827 signals, 49.3% filled.

## 2. What the blocked signals would have made (Yardstick, 15 sessions; 12-02 and 12-15 have only partial bars)

![gates](charts/gates_r.png)

Only signals that no later rule was known to stop. One value per stock and day, every session weighted equally.

| Rule | Signals | Avg R (95% range) | Day t | Corrected p | w/o best day | w/o top 2 days | Smallest effect visible | Result |
|---|---|---|---|---|---|---|---|---|
| Spread over 30 bps | 518 | -0.170 (-0.274 to -0.066) | -3.50 | 0.018 | -0.196 | -0.213 | 0.15 | earns its keep, fragile |
| Spread over 25% of the stop | 515 | -0.301 (-0.406 to -0.196) | -6.15 | 0.0006 | -0.321 | -0.342 | 0.15 | **earns its keep** |
| Cost filter (over 0.15R) | 2,328 | -0.076 (-0.189 to +0.037) | -1.44 | 0.69 | -0.110 | -0.132 | 0.16 | could not tell |
| Daily loss stop (-2R) | 2,154 | -0.064 (-0.196 to +0.068) | -1.05 | 0.95 | -0.108 | -0.130 | 0.19 | could not tell |
| *Signals we took* | 5,893 | *-0.049 (-0.115 to +0.017)* | | | | | | *reference* |

- Best-day share does not apply: every total is negative. Without the 12-24 half day all four results stay the same.
- Burst brake and "already holding the name": 6 and 3 usable days, not scoreable.

## 3. What we learned
1. **Spread against the stop is the solid one.** It passed in every after-cost variant tried, without any one day, without any one of its 40
   busiest setups, and even at half the spread charge.
2. **The 30 bps rule passes, but only just.** It needs close to the full spread charge. In 2 of 13 variants it narrowly misses (p 0.055): without
   its busiest setup, or with a narrower exit spread plus the calibration gap added back.
3. **The damage is mainly the spread itself.** Before costs the blocked signals are about flat (-0.01R and +0.05R, neither different from zero).
4. **Cost filter and daily stop: not proven either way.** On the same days their blocked signals did about as badly as the trades we took
   (-0.03R and -0.01R apart). The data still allow up to +0.04R and +0.07R per blocked signal. Seeing 0.10R would take about 38 and 45 sessions.
5. **Raw what-if averages flatter the spread rules' blocked signals.** The journal what-if charges no quoted spread. It reads 0.30R per signal too high for
   spread-against-stop, 0.14R for the 30 bps rule and 0.11R for the daily stop; for the cost filter it is about right.
6. **Wide spreads rarely narrowed in time.** Of 1,866 signals blocked as wide, only 77 were quoted again for the same setup; 32 were then narrow, 22 filled.

## 4. Limits
- 15 sessions in one month. The Mon/Thu blocked audits had already shown what-if sums for these days, so nothing here is "confirmed".
- No taken trade has a spread over 30 bps, so beyond that the Yardstick is stretched. Paper fills copy the quote; real-money cost stays unknown.
- 9% of the signals blocked for wide spread had no bar within 2 minutes. They are the thinnest names and are not scored.
- 57% of daily-stop signals have no usable quote, so their spread is a guess. At least 28% would have been stopped by a later rule anyway.
- Rules act together. Removing one would change the others, so **no total "this rule cost or saved us X R" can be drawn from this.**
- Some mask and spread estimates used quotes from after the signal; without them the verdicts are the same.
- Rule changes in the window: ARENA 12-02; **HALT-SCALE-1202 from 12-03** (Testing A-H daily stop counts closed + open R; the Generator stayed on
  closed R); lineup changes 12-09, 12-15, 12-17, 12-21. The "25-seat cap 12-07" in PREREG.md has no ledger row we could find.
- The spread limits are protected (PROT-01, PROT-19), and per-setup filters or exemptions are rule 26. Nothing here argues for touching either. One setup
  family looked positive among the blocked signals; it is 7 usable days and one of many looks, not a lead.

## 5. Method and honesty log
- PREREG.md was pushed (981f9b785) before scoring. A critic then wrote AMENDMENTS.md, before scoring by run order; it is pushed only with these results.
  It replaced a comparison that would have favoured the daily stop's blocked signals by design, and made one stock-day count once.
- The Yardstick was frozen on taken trades, then run once on blocked ones. One bug (wrong unit in quote times) was fixed before that.
- 10 agents: critic, builder, 5 tracks, 2 verifiers with their own code, skeptic. Both verifiers: holds. The coordinating run recounted the funnel and
  the four averages from the opportunity, Yardstick and mask tables: same results.
- **Configurations: 647 statistics tried** (T3 253, T2 2, T4 5, T5 23, verifiers 152, skeptic 212) against 18 planned. None upgrades a verdict.
- Track files keep their first wording. Where they differ from this file (the daily-stop -0.075R gap, afternoon hours, 0.30R for the 30 bps rule), this file is right.
- Re-running needs the state branches, the bars-2026-12 release and new scratch paths in the scripts.

## Files
PREREG.md, AMENDMENTS.md, build (opps.csv.gz), t1_funnel, t2_yardstick, t3_score, t4_mask, t5_context, verify_*, skeptic, charts/, PROPOSALS.md.

## Summary for the coordinating session (not delivered: send_message was missing and the peer message was refused)
- **A9 = FAIL.** No entry rule was shown to block money-making signals. No owner decision needed.
- **Live counts:** 19,073 signals, 6,749 trades (35.4%). First stop: daily loss stop 17%, no borrow 14%, cost filter 14%, spread over 30 bps 10%.
- **Yardstick, average per blocked signal:** spread against stop -0.30R (solid), spread over 30 bps -0.17R (fragile), cost filter -0.08R and daily stop
  -0.06R (could not tell). Signals we took: -0.05R.
- **PROPOSALS:** no rule change; one optional wording fix for the Mon/Thu audit.
- **Topics:** A9 marked done; A39-A42 added.
- **Commits:** 8bca3542 (claim), 981f9b785 (pre-registration), ae983e15c (results).
