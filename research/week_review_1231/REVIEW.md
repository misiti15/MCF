Educational only — not financial advice

# MCF — week review, sessions 2026-12-28 .. 12-31

Built 2026-12-31 by a six-area review swarm (results, losses and leaks, missed opportunity, ops, research output, setup lifecycle) plus one skeptic pass. Only items the skeptic marked KEEP or REVISE are carried here. The task list is in `WEEKEND_TASKS.md` (starts Sat 2027-01-02 after 06:00 ET).

**Sources.** Every R figure is **Live** (journal run 1 on the 10 state branches, heads of 12-31 ~16:00 ET), after costs on the LR8 basis (`mcf.costs.with_cost_r`), unless a line says Session replay, 2-year screen, 2-year backtest or SIMULATED what-if. The 12-31 figures come straight from the journals; the 12-31 nightly brief had not been written. Locked block not read.

**Rules in effect inside the window.** ARENA (from 12-02: Testing A–H equal accounts, 1R = 0.125% of equity, −2R per-setup stop), HALT-SCALE-1202 (12-03), ROT-B8 / ACCEL-K12 / GY-MOVE-1228 (12-28), seat fills GEN-WEEKLY-1227 (12-28), GEN-EXTRA-1228 (12-29), GEN-EXTRA-1229 and EXT-SL-1229 (12-30). No Friday review has run since 12-18 (12-25 holiday; FRIDAY-DATE card unanswered for 12-31). Research swarms and reports were paused 12-28 16:08 → 12-30 ~11:54 ET.

**How far to trust it.** Four sessions, one extreme day. The skeptic re-computed the Testing F and Testing A journals and re-read the config, decision and protected files; pooled A–H totals from the other journals, ops run counts, Move Hunt and the split-half figures stand on the reviewers' own runs. Time-of-day, family and class cuts are descriptive cuts of one month, not tested rules.

---

## 1. What happened

### In five lines

1. The Primary-candidates group (the top-10 card picked the night before, no hindsight) lost **−4.60R on 70 lots**: +5.30, 0.00, −1.84, −8.06. One green day of four.
2. Testing H lost **−27.6R on 139 lots** and Testing A–H together lost **−208.7R on 1,018 lots (−$1,180)**, the worst week since ARENA began. 78% of it came on 12-31 (−161.8R).
3. The loss was concentrated: shorts entered after 13:00 ET on 12-31 (206 lots, −118.5R) and one setup, RW7-gapdn-bounce-early-short-FD in Testing F (−54.0R on 162 lots, 26% of the week).
4. The safety rules were not the leak. Every large skip bucket (−2R stop, cost filter, borrow, spread) would have lost money this week on a SIMULATED corrected what-if. Trading ran clean: 4 of 4 sessions started in time and closed flat in all 10 accounts.
5. Research finished about 50 pre-registered studies since 12-23 with 0 tradable passes, and 22 new generator seats (all long) produced little: 14 of the 17 extra picks never signalled.

### Primary-candidates group

| | 12-28 | 12-29 | 12-30 | 12-31 | Week |
|---|---|---|---|---|---|
| R after costs | +5.30 | 0.00 (no trades) | −1.84 | −8.06 | **−4.60** |

- 70 lots, −$30, median day −0.92R, 1 green day of 4, worst day −8.06R, week without its best day −9.90R.
- The swing was GEN-261020-10 ORBfailDn AM short (Testing A): −13.76R on 26 lots, of which −12.86R on 12-31 from 16 lots entered 10:46–11:02 ET (10 stops).
  - Record across accounts: 286 lots / 14 days, +66.4R, avg +0.232, w/o best day +0.070, w/o top 2 days +0.013, best-day share 73% (`1 day`), day t 1.73, shrunk +0.118.
  - In Testing A alone: 91 lots / 4 days, +42.7R, w/o best day −0.098.
- Best on the card: GEN-261026-03 LUNCH short (F) +4.92R / 4 lots; GEN-261205-04 LAM short (E) +2.20R / 16 lots on 12-31.
- By week (forward, no hindsight): +50.2 (4 carded days), +10.4, −7.5, −4.6. Since ARENA the group is +51.4R forward against +188.2R with hindsight membership, so most of the apparent edge of the top list is selection after the fact.
- C20 top-10 board as it stood before the week (snapshot 12-24): −2.35R on 53 lots (+10.9, 0, −3.4, −9.8); only 6 of the 10 traded.

### Accounts (R after costs per day)

| Account | 12-28 | 12-29 | 12-30 | 12-31 | Week R | Lots | Green days | $ |
|---|---|---|---|---|---|---|---|---|
| Testing H | −5.57 | −4.10 | −0.07 | −17.87 | −27.60 | 139 | 0/4 | −$113 |
| Testing G | −0.14 | −2.44 | −2.18 | −14.16 | −18.91 | 43 | 0/4 | −$99 |
| Testing A | −0.91 | −16.58 | −4.60 | −39.52 | −61.61 | 228 | 0/4 | −$348 |
| Testing B | +0.41 | −5.42 | −4.60 | −14.65 | −24.27 | 53 | 1/4 | −$169 |
| Testing C | +1.02 | −2.34 | −4.10 | −22.29 | −27.70 | 88 | 1/4 | −$205 |
| Testing D | +4.03 | −0.76 | −15.16 | −9.31 | −21.19 | 131 | 1/4 | −$171 |
| Testing E | +4.87 | +0.31 | +26.31 | −4.36 | +27.13 | 127 | 3/4 | +$145 |
| Testing F | −5.28 | −13.64 | +3.99 | −39.66 | −54.58 | 209 | 1/4 | −$221 |
| **A–H pooled** | −1.6 | −45.0 | −0.4 | −161.8 | **−208.7** | 1,018 | 0/4 | −$1,180 |
| Gen | +2.09 | −1.26 | +1.08 | +3.73 | +5.63 | 56 | 3/4 | +$34 |

- Testing H by week: +6.4, −11.5, −27.0, −27.6 (0 green days in the last 8 sessions).
- Testing E's week is one setup on one day (GEN-261205-04 short, +25.1R on 12-30); without its best day E is +0.8R.
- In account terms A–H lost about 0.16% of equity while SPY fell 2.2% close to close.
- The Graveyard (−119.1R / 472 lots) is recorded for completeness only; it is not a verdict on MCF.

### This week against the prior three (A–H pooled)

| Week of | Lots | R | Avg R | Green days | Worst day | W/o best day | Win % | Short R | Long R | SPY |
|---|---|---|---|---|---|---|---|---|---|---|
| 12-07 | 1,704 | +14.9 | +0.009 | 2/5 | −43.3 | −42.6 | 52.5 | +195.9 | −181.0 | −3.1% |
| 12-14 | 1,996 | +74.0 | +0.037 | 2/5 | −31.8 | −41.9 | 54.1 | +54.0 | +20.0 | +3.1% |
| 12-21 | 797 | −26.5 | −0.033 | 1/4 | −34.4 | −66.7 | 50.1 | −72.1 | +45.6 | +1.7% |
| 12-28 | 1,018 | −208.7 | −0.205 | 0/4 | −161.8 | −208.3 | 35.3 | −155.5 | −53.2 | −2.2% |

- All four weeks are negative without their best day; the positive weeks were single-day weeks (12-15 alone was +115.9R).
- What changed this week: win rate 35%; targets on 10% of lots (26% and 21% in the two weeks before the holiday week); flattened lots summed to −10R (+112R and +356R before); 41% of lots never reached +0.25R in their favour.
- Costs were 38.7R (0.038R per lot, the highest of the month on a thin holiday tape), but raw R was −170R, so costs were not this week's story.

### Where the loss sat

- **12-31 afternoon shorts.** SPY bottomed at −1.26% from the open near 12:45–12:50 ET and rose about +0.6% into the close. 150 A–H short lots were entered 13:00–14:00 (−94.4R) and 54 more 14:00–15:00 (−23.7R); 119 short stops cost −123.3R. The book was 79% short by lots.
  - Not a December pattern: shorts' P/L after 15:00 over all 20 December sessions is −13.1R at day t −0.07. A "close shorts at 15:00" rule would have cost about 156R in the 16 sessions before this week (approximate, from the intraday P/L series). The STOP2 guardrail stands.
  - Over the 19 ARENA sessions with afternoon shorts, per-lot R of shorts entered after 13:00 correlates −0.59 with SPY's 13:00-to-close move: the afternoon short book is one bet on the afternoon tape.
- **Setups that lost the week** (record = whole Live record, all accounts):

| Setup (account) | Week R / lots | Record lots / days | Record R | Avg R | W/o best day | W/o top 2 | Best-day share | Day t |
|---|---|---|---|---|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD (F) | −54.0 / 162 | 1,568 / 55 | −121.6 | −0.078 | −0.107 | −0.132 | n/a | −2.51 |
| GEN-261026-07 PM short (A) | −34.1 / 106 | 462 / 17 | +67.5 | +0.146 | −0.070 | −0.100 | 140% | 0.12 |
| GEN-261022-05 PM short (B) | −21.6 / 35 | 340 / 16 | +102.1 | +0.300 | −0.080 | −0.129 | 119% | −0.17 |
| GEN-261022-05-WB2 (C) | −20.0 / 33 | 33 / 3 | −20.0 | −0.606 | −0.610 | n/a | n/a | −3.85 |
| GEN-261227-01 OPEN long (A, new) | −17.1 / 21 | 21 / 3 | −17.1 | −0.814 | −0.785 | n/a | n/a | n/a |

  - The five worst sum to −146.8R of the −203.1R lost across A–H + Gen. 87 setups traded; 39 were positive.
  - RW7 note: `docs/live/footrace.json` counts 58 active days against 55 here. RW7 alone since 12-02 in Testing F: 474 lots / 21 days, −71.0R; since 12-03: 441 lots / 20 days, −53.8R, w/o best day −0.220, day t −2.51. Last 10 sessions −91.3R.
  - The -WB2 copy and GEN-261227-01 have 3 days each: below reps, no verdict.
- **Setups that made the week:**

| Setup (account) | Week R / lots | Record lots / days | Record R | Avg R | W/o best day | W/o top 2 | Best-day share | Day t | Shrunk |
|---|---|---|---|---|---|---|---|---|---|
| GEN-261205-04 LAM short (E) | +27.3 / 83 | 179 / 6 | +60.4 | +0.338 | +0.316 | +0.156 | 42% | 2.20 | +0.138 |
| GEN-261125-08 LAM short (Gen) | +8.2 / 8 | 22 / 6 | +10.2 | +0.465 | +0.249 | +0.128 | 56% | 1.21 | −0.028 |
| GEN-261205-08 LUNCH short (A) | +7.9 / 32 | 35 / 5 | +9.4 | +0.267 | +0.043 | −0.130 | 94% | 0.42 | −0.030 |
| GEN-261205-20 ORBfailUp LAM long (E) | +6.0 / 9 | 49 / 10 | +16.4 | +0.335 | +0.034 | −0.145 | 92% | 1.27 | +0.007 |
| GEN-261026-03 LUNCH short (F) | +4.9 / 4 | 64 / 18 | +22.8 | +0.357 | +0.164 | +0.066 | 60% | −0.20 | +0.037 |

  - GEN-261205-04 has 6 days: reps, not a verdict. Its mechanism test QLAG-1230 failed on the 2-year screen (10,964 trades, −0.002R, day t −0.03).

### What was not the leak (SIMULATED corrected what-if of signals not taken; evidence only, never "the rule cost us R")

| Skip reason, A–H, this week | Signals | What-if R |
|---|---|---|
| −2R per-setup stop | 571 | −97.5 |
| Cost filter 0.15R | 452 | −101.9 |
| Borrow / ETB | 302 | −75.1 |
| Spread filters | 307 | −36.4 |
| Burst brake | 50 | +16.9 |

- The −2R stop figure is one day (12-31 alone −108.4R). Over the 20 HALT-SCALE sessions it is −96.7R at day t −0.34 and +83.8R without its single most-saved day: a coin-flip in total, strongly day-clustered. Spread (−871.5R, day t −6.12) and cost (−460.7R, day t −4.10) filters are clearly protective over the same 20 sessions.
- The burst brake does not select: across 59 events its skipped and taken lots have the same sign 85% of the time. It cuts size on one-bet bursts. It missed +24.9R on GEN-261205-04 over two days.
- Slots are not binding (peak 2–95 open lots per account against 400). Lot-cap and opposite-side skips are 65 signals and about +3R in 20 sessions.
- Cost: only 7 lots cost more than 0.15R this week.

### Since ARENA (21 sessions, 6,670 A–H lots)

- Net −266R = gross −55R plus 211R of costs (0.032R per lot). The pooled book has roughly zero gross edge.
- By group: non-GEN longs −138.6R / 1,065 lots (day t −3.11); non-GEN shorts −151.1R / 2,310 (day t −1.44); GEN October batches −62.8R / 2,342; GEN 12-05 batch +114.1R / 765 (w/o best day +0.091; day t reported as 1.04 and 1.41 by two reviewers, so treat it as a 1–2 day record); GEN 12-20+ seat fills −30.3R / 179.

### Setup pipeline

- 22 generator picks were seated in three batches, all long. Live: 1227 batch 32 lots, −23.9R; 1228 batch 3 lots, +0.9R; 1229 batch 1 lot, −1.2R. Their pre-live Session replay (weight 0, record only) was negative: 1229 batch 990 trades at −0.131R, 10 of 12 negative. 24 of the 36 picks seated 12-20..12-29 fire only on an up tape or strong breadth.
- 13 seats were free on 12-30 (F 6, G 3, A 2, D 2). Workbench, backlog, Gen graduates and Graveyard produced 0 seat candidates all week.
- 85 of the 199 setups seated outside the Graveyard (43%) had no signal in any of the 4 sessions; 64% of non-Graveyard signals were skipped (cost 560, −2R stop 478, spread 345, borrow 338).
- Exits waiting on a review: FOOTRACE-EXIT 4 (GEN-261125-09, RW7-…-FD, ST7-…-WB1, CWT14-failbrk-orl-p10-long-WB5), GY-LIFE archive 1, RETIRE-R3 7 (all Graveyard).
- Split-half finding (pipeline reviewer, not yet re-run independently): across 171 setups with ≥ 30 lots and 10 traded days, odd days against even days give a rank correlation of −0.04 (trade average) / +0.17 (day average). A positive half is followed by a positive other half 30% of the time; a negative half, 29%. If it holds, a single setup's record at 30 trades is mostly luck, and the rate of finding good setups is set by the quality of what gets seated.

### Move Hunt (12-31 not yet run)

- Week: 8 of 150 top moves caught (5.3%, +4.4R). Since ARENA: 57 of 950 (6.0%, +44.4R).
- 52% of misses are "no setup signalled"; filters blocked 6. 62.9% of moves are decided before 09:50 (capture 3.8% against 9.7% for later ones), and about 81% of the median move's duration falls after 09:50. How much is left at the 09:50 price has never been measured.

### Research

- About 50 pre-registered studies finished since 12-23; every PASS is a measurement or a tool (HAR range forecast, market-adjusted R, sessions-needed, cost audit), none a tradable setup.
- The common wall: who moves and how far is predictable, which way is not. Stock picking earns 0.072R per trade before costs against a 0.108R cost (2-year screen).
- Forward logs scored this week all failed, including the B8 net-beta cap (781 blocked, −37.6R, day t −0.72, scored once on 12-30). The Compass gate log (25 of 40 sessions; 6,761 blocked lots at −0.183R, session t −2.35) is the only one still alive, and it has no control yet.
- 20 runs are claimed with pre-registration done and 0 configurations scored (pause damage plus a claim-first rule). Indicator Explorer is 1 of 20 with 5 days left. Kestrel M and the Indicator Explorer last failed on USAGE_LIMIT_REACHED.

### Ops

- Sessions: 4 of 4 started in time (all by dispatch) and closed flat in all 10 accounts.
- GitHub's schedule delivered 0 of 4 session starts; scheduled runs arrived 6–10 h late. The late-start alert has never fired on time, and its webhook is empty.
- Watchdog cover stopped at 15:29 ET on 12-31, 36 minutes before the close (`WATCHDOG_MAX_DISPATCHES = 45`; about 46–47 are needed).
- Graveyard `journal.db` is 80.1 MB against GitHub's 100 MB per-file limit (47.0 MB on 11-30). No size alarm exists.
- Disk 93–97% full; about 30 GB is stale scratch and worktrees.

---

## 2. Verified improvement areas

Nothing below is shown to add R. Items A and E remove or avoid a known negative; the others are reliability fixes or measurements that settle open questions. Task ids refer to `WEEKEND_TASKS.md`.

### A. The exit rules have not acted for two weeks, and the largest loser was already on the exit list (WK-01)

- Evidence: RW7-…-FD lost −54.0R this week. It met FOOTRACE-EXIT at the 12-04, 12-11 and 12-18 reviews and stayed because the RW7-REEVAL card is open (`docs/live/decisions.json`, `docs/live/footrace.json` `exit_review`). The owner's provisional 12-11 tap carried the condition "needs green 12-14 and 12-15"; both were green (+18.3R, +11.3R); the next 11 sessions summed to −95.7R.
- Mechanism: an open card suspended an automatic rule, and two holiday Fridays plus the unanswered FRIDAY-DATE card left no review window.
- Honest size: about −2.7R per session since 12-03 for RW7 alone, not the −94R family figure. RW7 is a FOOTRACE-EXIT (Graveyard move), not a RETIRE-R3 case.
- Needs the owner: yes. Two open cards, and a Saturday run may conflict with "Friday-after-close only". It goes to the owner as a rule-based review item, not a losing-day ask.
- Counterweight: market-adjusted R may flip some exit candidates, so that column is built first and shown beside raw R.

### B. Watchdog cover runs out before the flatten (WK-02)

- Evidence: last watchdog 15:29 ET on 12-31; `mcf/execution/handover.py` caps dispatches at 45 with an 8-minute minimum gap; the cap was reached before the close on 14 of 17 December sessions (`research/explorer/2026-12-24-A-ops-schedule/NOTES.md`).
- Fix: raise the cap (do not widen the gap) and pin it with a simulation test. Not a protected item; live-path code, so rule-27 skeptic review and an off-hours merge.

### C. The Graveyard journal will hit GitHub's 100 MB limit in roughly 13–25 sessions (WK-03)

- Evidence: 80,121,856 bytes (verified), +33 MB in 22 sessions; the runway is an extrapolation.
- Fix now: a size alarm. Fix later: a monthly archive, which needs the owner because it sits next to "journals never rewritten".

### D. Evening jobs depend on a schedule that arrives hours late (WK-04)

- Evidence: `primary_candidates.json` refreshed 17:33–23:02 ET; each evening job ran twice; the dispatch-driven EOD chain has worked 170 of 170.
- Fix: dispatch the evening jobs from the EOD chain, keeping the cron lines as backups. Session-start and in-session changes stay with the owner (D6 unconfirmed; PROT-03 / PROT-13 adjacent).

### E. The generator screen ranks specs on trades Live refuses, and all 22 picks were long (WK-06)

- Evidence: 64% of non-Graveyard signals skipped; Live never took 63% of the screen's signals; 100 of 284 tier-1 specs lose on their 2026 block once LR8 is charged (`research/explorer/2026-12-25-A-generator-throughput/NOTES.md`); `--min-long 5` on a batch of 5 forces every pick long (`mcf/research/generator/__main__.py`); 5 of the 22 picks are ORB-fail-up longs, a family PROT-17 says returns "only through a mechanism change".
- Fix: a side-by-side masked pick list (report only) and tags on the seat-fill line. Switching the pick basis, changing `--min-long` (owner default 10-27; "long-focused" ask 12-29) and excluding ORB-fail picks (PROT-17) are owner questions.
- Caveats: masking removes losers, so the masked tier 1 looks better by construction; it must be judged on Live reps. Generator shorts are also negative without their best day (−0.017 since ARENA), so side balance is a reps fix, not an edge claim.

### F. Research runs start but do not finish (WK-05)

- Evidence: 20 claimed-unscored runs; Indicator Explorer 9 claimed, 1 done; 115 + 44 open rows; backlog 1,319.
- Fix: a resume-before-claim rule in the Explorer prompt, score the three runs that matter most (KQ-10, KH-08, KQ-04), release stale claims, tag the queue. Changing the add-rows rule is the owner's D7.

### G. Disk (WK-07)

- Evidence: 93–97% full; about 30 GB of scratch older than a week.
- Fix: an age-gated clean-up that checks for unpushed commits first, plus a free-space line in the nightly loop.

### H. Diagnostics worth one pass each (WK-08)

- Four new generator seats average −0.6 to −0.8R on 2–3 days: a defect check against the generator's own backtest, not a verdict.
- GEN-261022-05 (B) and its -WB2 copy (C) took nearly the same trades (35 vs 33 lots; both 15 lots 13:10–14:01 on 12-31): a "stacked same-bet" flag for the owner.
- `latch_counts_open.hits` was `{}` at 15:57 in Testing F on a day with 28 "(open)" skips: possible real fault.
- Pre-live replay finished at 09:35 ET, after the open: timing fix only. Replay stays at weight 0 (PROT-16); REPLAY-FILTER-1227 found nothing in 15 configs.
- Seat audit: Testing H fails at 5/435 = 1.15% because L3-gap-slope-fromopen-FD blocks its own refire (94 of 95 lot-cap skips); it passed at 0.63% three days earlier. Show the own/other split; no rule change. `arena_resources.json` is stale (asof 11-18).

### I. Measurements that settle open questions (WK-09, WK-10)

- Compass gate: freeze a control before session 40, with the disclosure that 25 sessions were already tallied; the afternoon-short split is exploratory.
- Split-half result: re-run independently before it drives anything; freeze the class list and score it once at 40 or more sessions.
- −2R stop 20-session readout, report only, to answer the PILE-SHADOW card.
- 09:35–09:45 decision-frame harness (owner-approved 11-18, still pending): one go/no-go number with a same-minute control.
- Burst-brake K6 paired test: cheap, expected to fail, closes a backlog item.

### Dropped or not proposed (prior results)

- Net-beta shadow: already scored FAIL on 12-30. Pre-live replay as a screen: REPLAY-FILTER-1227, rule 26, PROT-16. Seat-audit rule change for Testing H. Lot or burst caps: PROT-23, rule 26. New −10R flatten code: the owner refused LATCH-CLOSE on 11-21 and PILE-SHADOW is already an open card. Day-type or whole-side gates: PROT-28, rule 26. Earlier exits on short fades: STOP2. Easing cost, spread or borrow filters: PROT-19 / 20 / 22. Early-kill verdicts on the new seats: rule 26.
- Backlog only, no run this weekend: early-longs paired study (real excess about −0.05R; PROT-05 and STOP2 on any change); cost-bucket readout (fold into the unscored A21 run; PROT-22); family ledger for non-GEN setups as a report (the "+224R" figure was a raw what-if sum and is struck; RW3 does not meet its PROT-07 guard).
