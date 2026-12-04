Educational only — not financial advice

# Monday plan (weekend 12-05 / 12-06, after hours) — consultant, 2026-12-05

These are ranked by expected effect on daily R and on the path to live, then by effort. The evidence is in `RESULTS.md`
in this folder. **Nothing here has been applied by the consultant.**
- **OWNER YES**: setup, exit, risk or config changes, protected or guarded items.
- **SHIP**: housekeeping (reports, automation) that can go in with tests green.
- **NO CHANGE**: examined and deliberately left alone (consistency over churn).

Rules in effect for every number: ARENA-1201 from 12-02, HALT-SCALE-1202 from 12-03 (ledger). The ARENA sample is
3 sessions.

| # | Item | Type | Evidence (Live, LR8 R after costs) | Expected effect (honest) | Ask |
|---|---|---|---|---|---|
| 1 | **Make the session start not depend on a person.** Rewrite or disable the 08:40 / 09:05 / 09:35 start-guard scheduled tasks: they call the retired `mcp__github__*` tools, so they cannot dispatch. Make the 09:21 gh-api start a fresh-session task. Dry-check it Monday ~09:25. | SHIP (automation; scheduled tasks are the coordinator's) | 12-03: started 09:59 ET (GitHub cron silent 21:21 ET 12-02 → ~11:00), first entry 10:05 vs 09:50 in all 10 accounts. 12-04: started 09:43 by the owner by hand. Old guards fired (wake delivered) but could not act. | No R claim. Removes the single biggest operational risk for steps 3-4 of the path to live. | — (sent to the coordinator 12-04 evening) |
| 2 | **Virtual Primary book tracker** (path-to-live steps 1-2): a "contender" bar in docs/live/vetted_book.json on the regime-clean ARENA record, with a random-N control. | **SHIPPED** (PR #300, merged; report only, 1193 tests passed) | Step 1 bar: 0 of 258 setups pass even on the full live record; first possible contender week is 12-28. | Step 2 starts counting the first week a contender exists. No week is lost. | — |
| 3 | **RW7 family decision** (RW7-REEVAL card, open since 12-02). Remove or bench RW7-gapdn-bounce-early-short-FD (Testing F) and -WB3 (Testing E). | OWNER YES (existing decision; Friday-review item) | Since ARENA: −38.1R / 61 lots and −22.2R / 41 lots. Since 11-20: family 456 lots −127.2R. Record 1,155 tr, w/o best day −0.117R, day t −0.94 (FOOTRACE-EXIT needs ≤ −1.5, so it will not trigger). It caused 3 of the 4 worst setup-days since ARENA (−18.2 / −17.3 / −15.6R). | About +20R per session on ARENA days like 12-02 / 12-03. Affects only these 2 setups, plus freed slots. | RW7-REEVAL: yes / no / condition |
| 4 | **Pile-up guard, targeted (W3b): shadow it first.** Run journal-only: a new lot of a setup is "would-skip" when closed R − open lots − 1 < −4R, applied ONLY to setups whose pile-up days are net negative on their record before that day. Score at 15 sessions; a field test in one testing account only after that. | OWNER YES (guarded: caps, rule 26 STOP2 / P8) | The −2R stop is poll-to-poll: 8 RW7 lots went in at one 10:45 poll (Testing F 12-03). Since ARENA, setup-days below −2R lost −131.3R beyond the line (the arena total was −79R). W3b ARENA +43.2R (12 better +70.6 / 7 worse −27.3, max −7.8R); w/o 11-25 +118.0R (23 better +222 / 21 worse −104, max −17.4). Prior results: Part 3 P8 (daily caps cut R 50-100%), PILEUP-1130 (C10 never worse). Blanket version (B4) was +30R ARENA but 26 setups worse: rejected. | Planning number: worst setup-days for flagged setups capped near −4 to −6R (from −15 to −18R); total effect uncertain (+0 to +15R a session), and RW7-led on the ARENA sample. A shadow costs nothing. | "PILE-SHADOW yes / no / condition" |
| 5 | **Workbench night (Mechanic): seat none of the 3 passes.** Tell the daily seat fill (rule (a) places passing copies automatically). Optional: journal-only paired shadow of GEN-261023-02-WB3 beside its parent. | NO CHANGE (seat) / SHIP (shadow is journal-only) | 18 copies scored, 3 pass by the rule. Skeptic review: WB3 (Tier A) = the parent minus break-even trades (2Y total 156.2 vs 157.7R), and its CHECK overlaps the motivating window. The 2 Tier B copies lose on CHECK or on both legs and pass only on the "meets parent" tolerance (rule-26 guardrail). | Avoids filling seats with copies that add no expected R. | — (sent to the coordinator) |
| 6 | **Pyramid PM round 4: nothing to admit.** At most, W2 (BearDiv exit variant) as "debatable / derived from GEN-261021-01" if a seat is free and nothing better is queued. | NO CHANGE | 25 configs, 0 TIER A/B, 0 finalists. BearDiv seed ≈ 0 on bench; NM1 seed T2 −0.253 (t −2.53); SQZFLIP and the vol-ETP gate fail. W2 is +0.163 on T2 only (t 1.54, best of 6 post-hoc exits). | — | — |
| 7 | **Pre-run the 2-year bench (CHECK + T2, LIVE-L costs) for the 5 setups nearest the contender bar, and re-read their live LR8 records on LIVE-L (PM: LIVE-L costs ~2x LR8 on target-heavy setups in $100+ names)**, starting with CWT14-failbrk-orl-p10-long-WB5 (286 tr, 12 days, avg +0.073, w/o best day +0.058, best day 41%, day t 1.62). Step 4 then is not the bottleneck. | SHIP (research) | Path-to-live step 4 requires it. | Saves ~1-2 weeks at step 4. Already known: the nearest one, CWT14-orl-p10-WB5, is −0.029R/trade on the 2Y bench (15,511 trades) and would fail step 4. For GEN setups run T2 (2023-24), because their 2Y is in-sample. | — |
| 8 | **Candidate card text:** lead with the walk-forward number (`progress[].top`, already on the dashboard) before the hindsight windows. | SHIP (report text) | Walk-forward R0 top-10, 10-27..12-04: −291.6R, −0.219R/lot, median day −3.7R; hindsight windows look positive. | Stops a hindsight number from being read as a track record. | — |
| — | Change the candidate rule to "best-day share < 50%" or "rank by shrunk estimate" | NO CHANGE | R1 empties the group (0-3 members; 0 on 13 of 28 days), same −0.219R/lot. R3 is noise (±). No record metric predicts next week (rank corr −0.04..+0.05). | — | — |
| — | Late-long time cutoff (14:30) | NO CHANGE | 14:30-15:00 longs −0.49R/lot, but they are weak setups that lose at every hour (Mechanic). | — | — |
| — | Day-type rules | NO CHANGE | Hindsight: Bear-day longs −0.32R/lot, Bull-day shorts −0.30 (w/o 11-25). The decision-time Compass gate forward test has 6 sessions to its score (guardrail: day-type switches). | — | — |
| — | GEN "holdtr" exit as a default | NO CHANGE | +82.7R all-time, but −14.3R w/o best day, −82.6R w/o top 2, day t 0.53: carried by 11-20. | — | — |

## Readiness in one line
**Not ready for live funds:** 0 setups at gate step 1, and the earliest honest live date is about mid-March 2027.
- What makes Monday better is reliability, not new rules:
  - item 1: an unattended start;
  - item 3: RW7;
  - item 4: knowing whether the pile-up guard works, without changing trading.
- Then let the ARENA sample grow cleanly.
