Educational only — not financial advice

# Skeptic check of T5 (simulation and verdict). 17 sessions 12-01..12-23
Own code from raw run, job and poll records: `sim_check.py` -> `sim_results.json`; `sim_night.py`. No T3 / T4 model file used. The author's code was read first, so this is a rebuild, not a blind one. My "corrected" rows are [added] and decide nothing.

**Verdict I would publish: P2 = PROMISING by the letter only (design worth a dry run, not evidence that it reaches 99 / 98). P0, P1 = FAIL. P3 = also PROMISING by the same letter, untested. P4 cannot pass. No winner is shown between P2 and P3.**

## Reproduced
- Start / evening of 17: Actual 12 / 14, P0 0 / 1, P1 strict 7 / 9, P1 generous 9 / 11, P2 17 / 17. The missed days match too.
  Evening 14 for Actual counts the compass table when a nightly task saved it outside the workflow (7 days had no workflow run in time). From workflow runs alone I get 9 of 17.
- Published P2 model, my draws: 99.7 / 100 (December), 94.9 / 99.1 (1 of 79 hops), 79.0 / 96.7 (stress). Within 0.5 point of the author.
- Created before 08:52: 10 of 10 on time; 09:21: 2 of 2; after 09:30: 0 of 5. Clean sessions for 99 / 98%: 299 / 149.

## What does not hold, or needs a line
1. **P2's advantage is an assumption.** With no failed relay put in, no date can fail the start bar. P3 and P4 score the same 17 / 17. What the records do show: a trade run sent by 09:21 was ready every time (12 of 12). They do not show that a clock would send it.
2. **"Night and long-chain hops were never tried" is wrong.** The store-bars month chain handed itself on at night on 11-16..11-19: 22 bot runs, 0 startup failures, up to 7 bot runs in a row; 2 ended "cancelled", cause not in the record. Weekends: none. Adding them: 1 failure in 101, simulated start about 96%, still under 99%.
3. **The model leaves out part of its own faults, in P2's favour.**
   - The 12-07 fault window (14:11-15:33) covers P2's own 15:30 hop, but the replay does not break the clock there. If it did, the evening is 16 of 17 and P2 misses the bar. Against that reading: a Hunch run sent at 15:30:38 that day started in 7 s, so the fault looks limited to the watchdog queue. 17 of 17 is defensible, but it hangs on that.
   - A clock that died overnight is restarted at 09:35 by "the trade jobs' own loop", even when no trade job was started. With this and the 15:30 point corrected, at 1 of 79: evening about 95%, not 98.9%, so both bars are missed.
   - Faults begin at 08:30 only, so most already running at 08:50 are left out. "Early successor, faults at stress" falls from 98.9% to about 98.0% start.
4. **One failed hop at 07:00 costs the start every time** (23 of 23 placements), 01:30 in 20 of 23, 20:00 in 15 of 23. A Monday start depends on 13 hops in a row, other days on 3.
5. **99% is out of reach for the data.** It needs a per-hop failure rate under about 0.2%, i.e. about 1,400 clean hops. Given 1 of 79, the chance that the true start rate is 99% or better is about 5% (hop risk only, weak prior).
6. **Shared outage.** If GitHub Actions is down, clock, guard, hand-over and the Claude dispatch all fail together. The model has only short faults seen here. 0 full-morning outages in 37 sessions still allows up to 7.8%. No in-GitHub pattern can be shown to reach 99%.
7. **Cap.** 12-02 had 9 trade bot sends against 8 because of the stale run list. P2 would add its own 08:50 send, so 10 on that day. "Respects the cap" holds only once the hand-over remembers its own sends.

## Is the rule applied literally?
AMENDMENTS 16 (binding) defines PROMISING as 17 of 17 in the replay plus the conditions on secrets, caps and order risk, and the untested assumption named. P2 meets that, with the cap point above open. PREREG's "meets the bars at measured rates" is not met once the November failure counts (94.7%), but its other branch ("rests on an assumption we could not test") applies. So the label stands. Applied evenly, P3 gets the same label. Neither label says the pattern works.

## Cheaper reading
Keeping the rescue that really happened as a backup to the clock [added]: about 98% start at 1 of 79, 93% in stress. An on-time send with a check and re-send is the part the records support; the clock is one way to get it.
