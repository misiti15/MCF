Educational only — not financial advice

# A11: what is a no-signal day? (Explorer-A, 2026-12-26)

**Verdict: PASS. The silence is real, so A1 stands.** Of 1,564 setup-days with no signal, 18 (1.15%) had a trigger the system never wrote down.
**But it does leak while trading:** 6.3% of trigger moments were never looked at, because no poll came at the minute that mattered.

Numbers are an **offline trigger recompute** (each setup's own code on recorded 1-minute bars) set against **Live** journals and poll logs. Not Live
results, not Session replay. No R was computed, and a missed trigger is not the same as a missed trade.
Window: 17 sessions, 12-02..12-24, Testing A-H and the Setup Generator, Graveyard out.

## 1. What the silent days were

![reasons](charts/1_what_silent_days_were.png)

| Reason | Setup-days | Share of the 1,468 standard ("lab") days |
|---|---|---|
| Its market or calendar condition was never true | 932 | 63.5% |
| No stock showed the pattern | 394 | 26.8% |
| Both came, never at the same moment | 99 | 6.7% |
| Could not be checked | 28 | 1.9% |
| **Missed: trigger, no row** | **15** | **1.0%** |

- Left out above: 44 half-day cases (12-24) whose trading hours never began, and 96 days of hand-coded setups (93 had no trigger, 3 were missed).
- The charts show 931 / 395; a checker later moved one day (LD6, 12-08). They use all 1,608 silent days, so the first bar reads 58%.
- The five index-dip (IDX) setups were silent on 85 of 85 days because the index never dipped far enough by the deadline.

## 2. The pre-registered bars

| Bar | Needed | Result |
|---|---|---|
| Missed, any cause | <= 5%, upper limit <= 5% | 1.15% (0.5-1.9% by session, 0.7-3.3% by setup family) |
| Missed, unexplained | <= 1% | 0 |
| Could not be checked | <= 5% | 1.8% |
| Finds the setup-days Live did signal | >= 95% | 1,303 of 1,303 |
| Finds Live's setup + name + day signals | >= 95% | 18,616 of 18,677 (99.7%) |
| Finds days with a single name | >= 90% | 285 of 285 |

- On the 1,363 days in the original question (to 12-22): 17 missed, 1.25%. Everything except the Generator family: 13 of 608, 2.1%.
- If every unchecked day were a miss, it would be 2.9%, with an upper limit of 3.9% by session and about 5.6% by family. The PASS relies on reporting them apart.
- **1.15% flatters the system.** Most silent days had nothing to miss. When a setup had exactly one triggering name all day, the day was lost 15 of 290
  times (5.2%). With two or more names: 0 of 1,028.

## 3. The leak

- **1,554 of 24,739 trigger moments (6.3%, range 5.3-7.2%) were never evaluated.** On active days, 5.4% of setup + name triggers left no row.
- **Main cause, 1,244 of the 1,554: a thin minute.** If a stock has no trade in the last minute of its 5-minute bar, the runner can only decide on that
  stock's next bar. But the poll after a 5-minute close comes 2 to 3 minutes later, so that next minute is usually skipped. About half of such triggers are lost.
- The coordinating run counted polls separately: 0.8% of bar-closing minutes had no poll, but 94% of the minutes right after them had none.
- Before the first poll: 183 (all accounts started at about 10:03 on 12-03, and at 09:53-09:55 on 12-17 and 12-18). No poll at the close itself: 126. Late bar: 1.
- **It is uneven.** $5-20M a day stocks lose 13%, over $200M 2.8%. Testing A loses 9.9%, Testing E 4.0%.
- **It leaves no trace.** For setups that act on a stock's first trigger only, one lost bar silences that stock for the day.
- BEG-GNG-gap-and-go-long is hit hardest: Live logged 27 of its 43 triggers. Outside the window (11-05..12-01), IDX lost 4 of 16 trigger setup-days this way.
- The 18 missed days: 11 thin minutes, 5 before the first poll, 2 with no poll on the trigger minute.

## 4. Eligible days (for rule 24's wording; report only)
- 154 of 212 lab setups wait for a market condition. They signalled on 40% of seated days and about 75% of the days it came true (higher by construction).
- Of the 88 with 15+ seated days, only 10 have had 15 days on which the condition came true.
- Two setups never saw theirs in 17 sessions (GEN-POD1022-01 and -02, breadth thrust). That is how they are built, not a reason to touch them.

## 5. Other faults found
1. **Testing B, 12-14:** after a 19-minute polling gap, every stock was at least one minute bar short until about 14:25. It fits 3 of 11 moments, all on
   active days, where the runner looked but wrote nothing. The other 8 are unexplained.
2. **Universe built after the open on 5 of 17 sessions** (12-03, 12-04, 12-17, 12-18, 12-21). 39-63 names were left out against 9-30 normally, mostly thin ones.
3. **Goldman Sachs is never tradable for us.** Our partnership filter drops any stock whose Alpaca tag contains "ptp", including `ptp_with_exception`.
   That tag covers GS ($1.8B a day), AGQ, UGL, KOLD, UUP, SVXY and 5 smaller funds. This was deliberate (ledger 2026-10-16-universe-exclude-ptp), but the
   losses behind the rule were ET and EPD, which today carry the other tag, `ptp_no_exception`.
4. **Stocks that moved to the new Texas exchange (TXSE) drop out,** because it is not on our exchange list: 10 names over $5M a day, e.g. DDS, CFR, CECO, IBOC
   (ET, SUN and USAC there are partnerships anyway).
- The skeptic also listed ROKU, KVUE and VAL as wrongly missing. They are not: none is an active listing today and their bars stopped between 10-30 and 11-30.

## Limits
- **Live and the recompute share the same trigger code and universe file.** An error in either would not show. This does not prove setups do what their descriptions say.
- Five Generator setups have never signalled anywhere. They were loaded, but nothing shows they can fire; they are in "could not be checked".
- One market, 17 December sessions. How often a condition came true here is not a long-run rate.
- "One condition short" (394 of 404 splittable days had such a stock, median 91) is weak evidence of a near miss, and no case for looser rules.
- The runner was not profiled, so why the poll after a 5-minute close is slow is not known.
- Rule changes in the window: ARENA 12-02, HALT-SCALE-1202 from 12-03, lineup changes 12-07, 12-09, 12-15, 12-17, 12-21.

## Method and honesty log
- PREREG.md was pushed (a60d4cea) before any trigger was recomputed. A critic then added 21 stricter points (AMENDMENTS.md) before scoring; they are only pushed with these results.
- 8 agents: critic, 4 tracks, 2 verifiers with their own code, 1 skeptic. A verifier re-ran all 1,512 silent lab days through the live code: the same 15 days and 26 trigger bars.
- The critic found two bugs in my indicator build (thin names only); fixed before scoring, along with missing daily data on 12-02 and 12-15.
- Slips: the edge tolerance was measured after the missed days were listed (it was never used). One track overwrote another's results.json and rebuilt
  it; its class tables match an untouched copy. The partnership list was not applied on top of the universe file, which can only add triggers.
- **Configurations: 11 tried** against 5 planned; none changes the verdict. Scratch data reached 6.8 GB, over the 5 GB limit; deleted at the end.
- Where a track file differs from this page, this page is the corrected version.

## Files
PREREG.md, AMENDMENTS.md, build/, t1_classes .. t4_coded, verify_*, skeptic/, lead_checks/, charts/ (2 PNG), PROPOSALS.md.

## Summary for the coordinating session (also here in case the message does not arrive)
- **A11 = PASS.** 18 of 1,564 no-signal setup-days (1.15%) hid a trigger, none unexplained. A1 stands.
- **Side finding:** 6.3% of trigger moments (1,554 of 24,739) were never evaluated, mostly because the poll after a 5-minute close comes 2-3 minutes later.
- **PROPOSALS (nothing applied):** ask the owner about testing a late look at a finished bar, in Session replay only (close to rule 26); partnership filter drops GS and
  10 others tagged `ptp_with_exception`; TXSE is not on the exchange list; report-only counters.
- **Topics:** A11 done, A49-A54 added.
- **Commits:** 1c681d8e (claim), a60d4cea (pre-registration), 671d205c (results), 6e483e1a (topics).
