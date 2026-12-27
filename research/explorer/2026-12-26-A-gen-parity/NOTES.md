Educational only — not financial advice

# A13: does the Setup Generator account make its setups quieter? (Explorer-A, 2026-12-26)

**Verdict: PASS (parity). The Generator account cost no measurable signal-days.** It wrote down a signal on 153 of the 153 days its setups had one.
**The gap itself is not proven** (34 setups, 15 sessions). What there is comes from which setups sit there. Once a signal exists, though, this account turns fewer of them into trades.

Window: 12-02..12-22, 1,374 setup-days of Generator-made (GEN) setups. "Signal-day" = the setup wrote at least one signal row that day, traded or not. No R was computed.

![gap](charts/1_where_the_gap_is.png)

## 1. The gap

| Share of setup-days | Generator account (440) | Testing A-H (934) | Gap |
|---|---|---|---|
| A trigger came (Offline recompute) | 153, 34.8% | 390, 41.8% | -7.0 points |
| Signal written (Live) | 153, 34.8% | 385, 41.2% | **-6.5** |
| Traded (Live) | 109, 24.8% | 326, 34.9% | -10.1 |

- The topic quoted 0.305 against 0.412. The 0.305 is A1's count, which leaves out signals refused by the halt. Counted like Testing A-H, it is 0.348.
- Range of the -6.5: -10.4 to -1.9 if other days had been drawn, **-13.6 to +0.7 if other setups had been**. Chance alone gives a gap this size about 5% of the time.
- Three setups (GEN-POD1022-01, -02, -03) make up nearly half of it. Without them it is -3.5 points (p 0.28). For -01 and -02, the market condition they wait for never came.

## 2. The pre-registered bars

| Bar | Result | |
|---|---|---|
| B1 Every difference between the accounts listed | Settings that act: the fixed -20R halt, and a daily stop on closed R only. Both act after the signal row is due | held, by a ruling (below) |
| B2 Give each setup the other 8 accounts' stock lists and inputs | 0 of 3,520 swaps change a signal-day | held, but **weak: the inputs are practically the same** (at most 2 names differ) |
| B3 Give them the other accounts' poll times | -0.2 points on average, worst -0.45 (limit 1) | held; the most informative swap |
| B4 Signal-days written when a trigger came | 153 of 153 against 385 of 390 | held |
| B5 Share of the gap already in the triggers | 108% (80-120% needed) | held on the point value; follows from B4 |
| B6 Session replay, settings swapped, 6 account-days | 0 of 153 seats and 0 of 1,231 setup + name pairs differ | held, but close to true by construction |
| Trigger moments never looked at (added before scoring) | 4.7% against 6.2% | held; only Testing A and C make the others look worse |

- Planted faults were caught in B2, B3 and B6: names removed, polls removed, entries stopped.
- **Do not read this as six proofs.** B4 and B5 are one piece of evidence, and B2 and B6 could hardly fail.
- The replay with each account's own settings matched Live on all 153 seats and 1,231 pairs.

## 3. Which setups sit there
- Scoring every GEN setup on the same 15 sessions puts **-7.0 points on the mix of setups** (range -13.8 to -0.3), 0.0 on the days, 0.0 on inputs and +0.5 on the account.
  This is partly built in: 58% of seat-days belong to setups seated on every session.
- It describes these 15 sessions and is no forecast. Split into odd and even days, the mix effect is -4.0 or -10.5.
- **Did the busy ones leave?** Not shown. In the big 11-16 move the 65 leavers signalled on 37.7% of days before it and the 23 stayers on 35.2% (p 0.59).
- **Do setups get busier after leaving?** Not shown: +1.6 points against stayers (range -16 to +20); other versions gave +5.7 to +10.1.
- Found afterwards: the 14 October setups still there on 12-02 hold the whole gap (24.1%); the 20 newer ones match Testing A-H (41.0%). Eight of the 14 are still there.
  Their earlier quietness explains only part of it.

## 4. Where the account does differ: trades
- Of its 44 signal-days without a trade, 14 had only halted signals. The halt fired on 5 dates (12-09, 12-10, 12-11, 12-14, 12-15) and touched 27 setup-days; 17 of those had no trade, 9 on 12-10 alone.
- Signal-days that became trades: 71% against 85%. The difference is not proven once 12-10 is left out.
- **Session replay of 12-10:** 55 trades with its own settings, 111 with Testing E's. On 12-18 it goes the other way, 121 against 98, because Testing E's daily stop also counts open losses.
- These are counts. They say nothing about whether the halt helps or hurts, and are no case for changing it (the Generator kept it on purpose, ledger 2026-12-03-halt-scale-1202).
- For readers of the record: active days in this account are not collected under the same rules as in Testing A-H.

## 5. Side findings
1. **Testing A's shadow lane is an incomplete record.** On 82 GEN setup-days Live signalled; the lane, running the same setups, had a signal on 43. It never had one that Live lacked.
2. **Volume-profile list (code reading only):** `mcf/execution/session.py:129` loops over each setup's `symbols`. Where the config says `symbols: module`, it loops over the letters of
   that word, so those ETF setups may miss their exact volume profile. No effect was measured.
3. **A signal on an older bar is dropped without a row** in every account (also seen in A12). In the 6 replays this hit 50 of 1,281 setup + name pairs and silenced no seat.

## Limits
- **Live, replay and recompute share the same setup code.** A fault common to all accounts would not show here.
- A day counts as written down if any one name got through. By name it is 95.3% in this account and 93.8% in the others.
- 153 of 153 still allows a true loss of up to about 2.4% of signal-days.
- Five GEN setups in Testing A-H (12 setup-days) have never signalled anywhere, and nothing shows they can fire. If all 12 days hid a trigger, B5 would be missed, but that would mean
  the *other* accounts lose signals.
- There is no offline recompute for November, so the 11-16 comparison can't tell a setup change from a market change.
- Rule changes in the window: ARENA 12-02, HALT-SCALE-1202 from 12-03 (Testing A-H only), lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21. Without 12-02 the gap is -5.9.

## Method and honesty log
- PREREG.md was pushed (2a85d9c6) before any swap was scored. A critic then added 21 stricter points (AMENDMENTS.md), also before scoring; they are only pushed with these results.
- 11 agents: critic, input rebuild, 5 tracks, 3 verifiers with their own code, 1 skeptic. The rebuilt inputs repeat A11's class on 1,512 of 1,512 silent setup-days.
- **Two judgement calls; either one the other way gives PROMISING, not FAIL:**
  - B1. The verifier found two unlisted code paths (setups' own named stocks skip a filter; the old-bar drop). The pre-registration alone would call that missed. The amended text asks whether
    they can change a row; the skeptic showed the first can't here, and the second is the same in every account and is already counted in B3.
  - The 12 never-signalled setup-days stay in, as amendment 8 says, although A11 called them "not tested".
- The check of Live against the shadow lane was planned but skipped by the tracks. The skeptic ran it after the other results were known. It had no bar.
- **Configurations: 40 tried** (tracks 18, verifiers 19, skeptic 3) against 10 planned.
- Corrected after checking: "setups that never left" (only 5 of the 14 stayed throughout) and "the exit rules made them quiet" (not supported). Track files keep their first wording; this page is the corrected version.
- Scratch data peaked at about 3.7 GB and was deleted at the end.

## Files
PREREG.md, AMENDMENTS.md, build/, t1_settings .. t5_replay (tracks), verify_* (checks), skeptic/, charts/, PROPOSALS.md.

## Summary for the coordinating session (also here in case the message does not arrive)
- **A13 = PASS.** The Generator account loses no signal-days (153 of 153 written). The gap (34.8% against 41.2%) is not proven; what there is comes from which setups sit there.
- **It trades less per signal-day,** partly because of its fixed -20R halt. Counts only, no R.
- **PROPOSALS (nothing applied):** report-only note on the different stop rules; check the shadow lane before using its days; check `session.py:129`.
- **Topics:** A13 done, A59-A62 added.
