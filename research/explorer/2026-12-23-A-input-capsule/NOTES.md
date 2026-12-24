Educational only — not financial advice

# A2: nightly session-input capsule pilot (Explorer-A, 2026-12-23)

**Verdict: PROMISING for the replay match (not PASS). INFRA: the capsule works and is cheap.** On five sessions the replay
took 94.2% of live's trades with 9.0% extra. The bar was at least 95% with at most 2% extra. Most of the gain comes from a plain
54-second delay, not from archived data. Archiving inputs will not get the replay to the bar on its own.

"Live" = paper trades (run 1). "Replay" = FASTSIG-KA, the fast one-setup engine from fastval_1222, which never sees the
tested setup's own quotes. LR8 costs in. Test sessions: 12-02, 12-15, 12-21, 12-22, 12-23 (all under the 12-02 ARENA rules; the
-20R halt was dropped in Testing A-H from 12-03). Only 12-21..12-23 had never been scored by an earlier study ("fresh").

## 1. Does the replay match live?

![match](charts/match_vs_live.png)

| Version of the replay | Match | Extra | Fresh days only |
|---|---|---|---|
| K0: quote taken at the decision second (fastval's method, inputs corrected) | 91.91% | 11.18% | 93.77 / 13.66 |
| K1: plain 54-second delay | 93.58% | 9.14% | 95.09 / 10.34 |
| **K2: delay worked out from other setups' archived quotes (chosen before the test)** | **94.19%** | **8.96%** | 95.49 / 10.34 |
| LEAK: fed live's own quotes. A ceiling, never a result | 98.64% | 4.08% | 99.34 / 4.64 |
| Bar | >= 95% | <= 2% | same |

- 1,619 live trades, 835 setup-sessions. K2 beats K0 by 4.51 points (match minus extra), better on 5 of 5 days. On the three fresh days alone the daily range includes zero.
- **The archived quotes themselves: no gain we can show.** K2 beats K1 by 0.80 point (range -1.48 to +2.69, 3 of 5 days). K1 needs no archive and would also have been rated PROMISING.
- K2 by day, match / extra: 12-02 93.2/6.2, 12-15 92.9/9.5, 12-21 94.3/21.9, 12-22 95.7/8.0, 12-23 96.3/3.3. Leaving out any one day: 93.8-94.6 / 7.0-10.1.
- Signals are nearly solved: 99.2% match, 0.07% extra.
- R: K2 is 0.016R below live per matched trade, after the engine's fixed -0.036R haircut (about 0.020R above live without it). Setup averages: correlation 0.97, same sign on 96% of 49 setups.
- 12 setups (38 live trades) cannot run in this engine. Counted as missed, K2 is 92.0 / 8.8.
- **Do not compare with fastval's published 89.6 / 11.6:** different days and different inputs.

## 2. What still differs (K2: 239 mismatched trades)

| Cause | Missing | Extra | Would archiving fix it? |
|---|---|---|---|
| Spread check, quote read at the wrong second | 69 | 67 | Yes, if the exact second were known |
| -2R daily stop fires at another moment | 5 | 62 | Mostly not: the engine's fills are slightly better, so it stops later |
| Burst brake | 1 | 10 | No, engine side |
| Everything else | 19 | 6 | Partly |

- The delay is mostly the runner walking about 5,000 names from A to Z: roughly 89 s for a full pass. An order itself adds only 0.15-0.25 s.
- One setup, CWT14-failbrk-orl-p10-long-WB5, makes 32 of the 66 extras that remain even with live's own quotes.
- [added] A clock built on the A-to-Z walk scored 94.6 / 7.4, or 95.7 / 7.0 with archived quotes on top. It was tried on the same test days, so it is an idea for new sessions, not a result.

## 3. The capsule

- 8 sessions built. Every file passes its checksum. A replay from the capsule equals one from the live branches (36 setup-sessions, 0 differences; bars, priors and code were shared).
- **Packing the inputs does not raise the match.** It buys one checked file per day that cannot be lost.

| What is stored | MB per session | GB per year |
|---|---|---|
| Pilot, everything | 36.8 | 9.3 |
| **Only what is not already stored, no priors** | **4.6** | **1.2** |
| The same plus one copy of the priors live used | 17.6 | 4.4 |

- Poll logs shrink from 50.6 to 3.1 MB with nothing lost. The data branches grow about 59 MB per session today and the repository is 20.9 GB. A capsule only slows that if poll logs move off the branches.
- **Really lost today:** the priors object live used. Also not recorded: signals dropped without a row. The pilot's priors are rebuilt, not recorded.
- **Borrow is not a gap.** That morning's universe.csv reproduces 21,158 of 21,159 live short decisions. The separate borrow snapshot is stale or late on every one of the 25 sessions and should not be used for replays.
- Not self-sufficient yet: SIP quotes (about 55 kB per session) and the code checkout came from outside.

## 4. Faults found on the way (these matter more than the capsule)

1. **Half-day bar files.** The published 1-minute files for 12-02 and 12-15 stop at 12:02 and 10:43 ET. GitHub started the previous night's store-bars run late, it saved a session still trading, and later runs never overwrite. First flagged in factory_1218, still unrepaired. They also damage the next day's replay: on 12-16, trades went from 70.5 / 39.3 to 92.4 / 15.3 once the full file was used.
2. **Replays of Testing H use the wrong account settings from 12-02.** `mcf/replay/harness.py` skips `account_primary.yaml` (77 slots instead of 400, 0.25% risk instead of 0.125%). In 21 setup-sessions the right file cut extra trades from 88.8% to 37.1%. This affects replays, not live trading.
3. **A 19.5-minute gap without polls** on Testing B, 12-14 10:08-10:27 ET, inside a job GitHub reports as successful.
4. **Loophole in the effective-session table.** Its 0.2 tier has no limit on extra trades, so the three fresh days would earn 0.2 with 10% extra. This study does **not** claim any weight. It stays at 0.

## Limits
- Five sessions, three fresh. Ranges are weak.
- Every tested setup was live, so its own work sits inside the recorded timing. **Nothing here shows the result holds for a setup that never traded live.** On the 269 cleanest rows K2 and K1 score the same.
- The trade book is live's own: results are for one setup added beside it, not a whole account.
- No setup is judged better or worse here. Replay match is not a pass for any setup (rule 26).

## Method and honesty log
- PREREG.md was pushed before scoring (dbce6f0c), critic amendments too (e40952ae). My first version wrongly said no study had scored the five test days; the critic found two had been. PASS then also had to hold on the three fresh days.
- **Deviation 1:** the frozen choice (`t3_clock/frozen.json`, 17:47 ET) should have been committed before the test. It was not; only file times and hashes show the order. One diagnostic line in the scoring script was fixed after the freeze.
- **Deviation 2:** the network was on during the test runs, to fetch SIP quotes.
- The port check used three days (12-17 added) because the two planned ones held only 93 setup-sessions. Daily signal match was within 0.21 point of fastval, extra within 0.63.
- **Configurations: 36 tried (25 tracks, 4 verifiers, 7 skeptic) against 11 planned.** Everything beyond the 11 is [added] and carries no verdict.
- 11 agents: critic, 6 track agents, 3 verifiers with their own code, 1 skeptic. All seven replay versions were re-scored independently with identical counts. Not independently checked: build times, and the branch side of the capsule comparison.
- Where a track file differs from this page, this page and verify_*/ and skeptic/ hold the corrected version (borrow "gap", 17,984 orders which should read 16,768, "most any archive could fix").
- Scratch data peaked at about 5.9 GB, over the 5 GB limit; deleted at the end.

## Files
PREREG.md, build_tables.py, t1_capsule .. t5_residual, verify_*, skeptic/, charts/, PROPOSALS.md. Scripts need the scratch data rebuilt first.
