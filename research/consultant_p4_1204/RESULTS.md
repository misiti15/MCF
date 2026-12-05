Educational only — not financial advice

# Consultant Part 4 — overnight 2026-12-04 → 12-05: results

Research + housekeeping only. Nothing in setups, exits, risk or config was changed. Plan: `PLAN.md`, written before any
result was seen.

**Data.** Live journals (runs.kind = 'paper') of all 10 `mcf-data*` branches, pulled 12-04 ~17:30 ET with gh api.
- Period: 2026-10-06..2026-12-04, 39,267 lots after the identical-signal de-dup; 26,254 outside the Graveyard.
- R after costs on the LR8 basis (`mcf.costs.cost_r_lr8`).
- Entry and exit times converted from UTC to ET.

**Rules in effect inside the windows** (`research/ledger.jsonl`):
| Dates | Rule |
|---|---|
| 10-23..12-01 | ST-A: no per-setup stop in the testing accounts |
| 11-12 | LR8 cost model; per-setup caps 10 → 30 (B-F), Gen 48 → 150 |
| 11-17 | TSZ1: half-size lots, per-setup cap 100 |
| 11-23 | Burst brake (30 entries / 10 min) |
| from 12-02 | ARENA-1201: −2R per-setup stop in A–H, Primary renamed Testing H |
| from 12-03 | HALT-SCALE-1202: no fixed −20R halt in A–H, LATCH-OPEN, 2.5R × setups backstop |

These matter most for the pile-up and stop numbers below.

**Configurations tried tonight (consultant): 45** (W3b 1, the C10 / first-10 walk-forward 6 and the GEN exit-type check 1 were added after the list below).
- W1: 8 pre-registered + 2 baselines.
- Persistence study: 15, post-hoc.
- Step-1 check: 1.
- Open-lot cap: 4 caps × 3 windows, counted as 4.
- Day type: 2 label schemes.
- Late-long check: 1.
- Ops checks: 5 descriptive.

---

## W1. Walk-forward test of the candidate-group picking rule (reporting only)

**Method.** Each session, members are picked from non-Graveyard lots dated before that session only. Their lots that
day are then scored.
- Scoring starts 10-27, the first session with ≥ 5 eligible setups under today's rule: 28 sessions to 12-04.
- "Live now" is approximated as "traded in the 5 sessions before".
- The Graveyard-origin filter is not applied back in time.

The four rules:
- **R0 (today's card):** ≥ 20 trades, avg R w/o best day > 0, ranked by C20.
- **R1:** R0 + best-day share < 50%.
- **R2:** R1 ranked by the C3-BAR2 shrunk estimate (full record, not the non-overlap record).
- **R3:** R0 ranked by the shrunk estimate.

| Rule | N | Lots | Total R | Avg R/lot | Median day | Green days | Worst day | Total w/o best day | Day t |
|---|---|---|---|---|---|---|---|---|---|
| Every non-GY setup | – | 19,483 | −3,342.9 | −0.172 | −91.3 | 18% | −1,202.4 | −3,409.5 | −2.77 |
| R0 today's rule | 10 | 1,331 | **−291.6** | −0.219 | −3.67 | 39% | −199.0 | −322.6 | −1.41 |
| R0 | 5 | 878 | −218.4 | −0.249 | −2.24 | 29% | −164.0 | −248.3 | −1.27 |
| R1 + best-day share < 50% | 10 (= 5) | 260 | −57.0 | −0.219 | 0.00 | 14% | −36.9 | −73.9 | −1.29 |
| R2 R1 ranked by shrunk | 10 (= 5) | 260 | −57.0 | −0.219 | 0.00 | 14% | −36.9 | −73.9 | −1.29 |
| R3 R0 ranked by shrunk | 10 | 1,743 | −548.7 | −0.315 | −3.67 | 39% | −424.2 | −579.7 | −1.28 |
| R3 | 5 | 915 | −117.4 | −0.128 | −3.67 | 36% | −52.4 | −147.4 | −1.42 |

Without 11-25, the L3 blow-up day (pre-ARENA, no −2R stop in testing):
| Rule | Total R | Avg R/lot | Day t |
|---|---|---|---|
| R0 N10 | −92.6 | −0.086 | −1.33 |
| R1 / R2 | −20.0 | −0.092 | −0.79 |
| R3 N5 | −65.0 | −0.076 | −0.98 |
| R3 N10 | −124.4 | −0.107 | −1.51 |
| Every setup | −2,140.5 | −0.124 | −4.84 |

Since ARENA (12-02..12-04, 3 sessions, too few to judge): R0 N10 **+11.1R** on 87 lots; R1 / R2 +2.8R on 63 lots.

**Reading.**
1. **No rule is positive walk-forward.** Today's card shows a positive history only because it applies today's members
   back over the window: hindsight membership, stated on the card.
2. **Picked from records through the prior day, the group lost:**
   - **−0.22R per lot**, median day −3.7R, green on 39% of days.
   - That is only slightly better than the average setup (−0.17R per lot overall; −0.12 without 11-25).
3. **The best-day-share filter (R1) mostly empties the group.**
   - It held 0-3 setups on every day (0 on 13 of 28 days), so N = 5 and N = 10 are identical.
   - Per lot it lost the same (−0.219R). It "won" on total R only because it traded 80% fewer lots.
   - Not a pass. Because it empties the group, it is not a usable rule today.
4. **Ranking by the shrunk estimate (R3) did not help.** Better at N = 5, worse at N = 10. That is noise, not signal.
5. **Where R0's losses came from:**
   - L3-gap-slope-lowdist-FD −144.4R over 9 member-days, mostly 11-25.
   - MF2-open-rsimidhi-flowsell-FD −29.4R.
   - GEN-261027-07 −24.0R on its one member-day.
   - RW5-heat30-FD −22.7R.
   - 75 of 207 member-days had no trade at all.

**Persistence check (post-hoc, 7 weekly origins, 389 setup-weeks).** Each metric at the Monday was compared with the same
setup's next-week avg R per lot (rank correlation):
- C20 −0.006; avg R −0.023; avg R w/o best day −0.010; shrunk −0.008; best-day share +0.049; day t −0.040;
  w/o top-2 days +0.013; last-10-session avg R −0.028.
- Weekly means were +0.04..+0.08, positive in 4 of 7 weeks.
- **No record metric predicts next week.** This confirms PILEUP-1130 (rho −0.18..+0.02 live) and P5 of Part 3
  (30-trade records vs the next 30: Spearman 0.03).
- Setups with w/o-best-day > 0 lost −0.199R/lot the next week (1,835 lots), against −0.095R for setups with avg ≤ 0.
- Without the 11-23 week the order flips (−0.035 vs −0.098): a weak relative edge, still negative in absolute terms.

**vetted_book.json (PR #298, coordinator input) agrees** (as-of-Monday picks, Live, LR8):
| Book | Weeks | Total R | Green weeks | Day t | Detail |
|---|---|---|---|---|---|
| 30/15 | 4 (11-09..11-30) | −322.5 | 1 of 4 | −1.30 | −18.9 / +9.4 / −295.4 / −17.6; first-20-lots R −35.2 / +2.4 / −106.1 / −11.0 |
| 20/8 | 6 | −365.3 | 0 of 6 | −1.45 | — |

Both books stay negative without the 11-23 week.

**C10 ranking and the governed-cap view (post-hoc, 6 configs).** Each rule is scored two ways: as traded, and on only
the first 10 lots per setup-day (the uniform governing cap from PILEUP-1130, the vetted book's "first 20 R" idea).
| Rule | As traded R (avg) | First-10 R (avg) | First-10 w/o 11-25 | First-10 worst day |
|---|---|---|---|---|
| R0 (C20) | −291.6 (−0.219) | −109.5 (−0.152) | −80.0 (−0.117) | −29.5 |
| R4 (C10 rank) | −266.0 (−0.218) | −106.9 (−0.155) | −81.6 (−0.124) | −28.7 |
| R5 (C10 rank, no w/o-best filter) | −337.1 (−0.211) | −135.6 (−0.147) | −111.6 (−0.128) | −35.0 |

- The cap removes the catastrophic days: worst day −199 → −29.5R. The 30/15 vetted book's first-20 R is −150R against
  −322R as traded.
- Per lot it stays negative (−0.12 to −0.16R). The rank change does nothing.
- So pile-ups explain the size of the losses, not their sign.

**Why selection on the past live record does not carry forward** (plain words):
1. **The field is losing.**
   - Every non-GY setup together lost −0.17R per lot walk-forward.
   - Picking the "best" of a field with no rank persistence returns the field's average, minus regression to the mean.
2. **The records are short and carried by one or two days.**
   - Only 1 of today's 10 candidates has a best-day share < 50%.
   - On the full live record, **0 of 258 setups** have ≥ 15 active days, ≥ 60 trades, avg R > 0 and avg R w/o best
     day > 0 together.
   - A 20-to-40-trade record that is +0.3R per lot is mostly its best day. That day does not repeat on schedule.
3. **Pile-ups decide the totals.**
   - Pile-up days (one setup taking 20-90 lots of the same bet) make the big records and the big losses (11-25, 12-02
     RW7).
   - A setup's sign is driven by how its pile-up days fell, not by its per-signal edge. See W3 leak 1.
4. **Rules changed under the records:** ST-A, the cap changes and TSZ1 all fall inside the window. A record built under
   one rulebook does not transfer to another.

**What selection rule would work (honest answer):**
- None tested on live data does yet. The fix is longer, cleaner samples, not a cleverer ranking.
- The owner's path-to-live gate (W2) already asks for this: ≥ 15 active days and ≥ 60 trades on the regime-clean
  ARENA record, best-day share < 50%, day t ≥ 1.5, plus 4 frozen Virtual-Primary weeks.
- The best evidence-backed tweak is to score records under one governing cap (C10, from PILEUP-1130: never worse than
  per-lot, top 10 lost −0.12 vs −0.19R/lot the next week).
- Recommendation for the candidate card:
  - Keep R0 as the display rule (no churn).
  - The card already has a weekly walk-forward block (`progress[].top`: picked from lots before each Monday). Week of
    11-30: −2.6R over 251 trades, 3 of 5 green; week of 11-23: −239.4R.
  - Lead the card's text with that walk-forward number next to the hindsight windows, so a positive hindsight number
    is never read as the group's track record. Housekeeping, reporting only.
  - Do not adopt R1/R2 as the group rule: they empty the group.

Code: `code/` (load.py builds the lot table; wf.py, persist.py). Outputs: `out/wf_days.csv`, `out/persist.csv`.

---

## W2. Live-funds readiness audit (gate = research/arena_1130/PLAN.md section 5)

**Verdict: MCF is not ready for live funds and cannot be by Monday.** Step 1 of 4 has 0 setups passing. The earliest
honest date for live money is about **mid-to-late March 2027**, and only if contenders appear on schedule.

| Gate step | Bar | Where MCF stands (12-04) | Status | Earliest date |
|---|---|---|---|---|
| 1 Contender | ≥ 15 active days, ≥ 60 trades on the regime-clean (ARENA) record; avg R > 0; w/o best day > 0; best-day share < 50%; C10 > 0; R w/o pile-ups > 0; R under −2R latch > 0; shrunk > 0; day t ≥ 1.5; no FOOTRACE-EXIT | ARENA record = 3 sessions (max 3 active days for any setup). On the full live record (10-06..12-04, not regime-clean), 258 setups: 45 have ≥ 15 days; 34 also have ≥ 60 trades; 4 also have avg R > 0; **0** also have w/o best day > 0. Nearest: CWT14-failbrk-orl-p10-long-WB5 (286 tr, 12 days, avg +0.073, w/o best day +0.058, best day 41%, shrunk +0.014, day t 1.62), short only on days. | **FAIL (0 pass)** | Close of **12-22** (15th clean session) at the soonest |
| 2 Virtual Primary book | 4 consecutive frozen weeks: R/day > 0, w/o best day > 0, best-day share < 50%, ≥ 3/4 green weeks, ≥ 95th pct of random-N control | Not built before tonight. The nearest proxy, vetted_book.json (30/15 and 20/8 bars, full record), was green in 1 of 4 and 0 of 6 weeks (−322R / −365R, day t −1.30 / −1.45). Shipped tonight: the "contender" bar (PR #300) = this book, with the control. | **NOT STARTED (no contenders)** | Weeks of 12-28, 01-04, 01-11, 01-18 → **~01-22** |
| 3 Real rehearsal | Full Primary size and rules in one paper account, ≥ 15 sessions: R/day > 0, w/o best day > 0, ≥ 3/4 green weeks, max DD < 20R, ≤ 1 halt, live − VP replay within ±0.03R/lot | Testing H (old Primary) last 20 sessions: Stage-1 card 20-session floor **−134.6R**; week of 11-30 −17.8R. ARENA 3 days (identical-signal basis): −10.0 / +11.2 / −13.0R. | **FAIL** | ~02-12 |
| 4 Live funds | Rehearsal bar held 20 sessions; each member's 2-year bench positive on CHECK and T2 (LIVE-L costs); locked block scored once; owner's yes | — | **NOT REACHED** | ~03-12 at the soonest |

**Live record and bench disagree.** The cross-check uses the 2-year bench already run tonight for 52 top-30 parents
(research/workbench/wb_top30_1204/results.json; replay engine, LR8-basis costs, locked block not read):
- **The one setup nearest step 1 on its live record fails step 4's bench.** CWT14-failbrk-orl-p10-long-WB5 is −0.029R
  per trade on 15,511 bench trades (−445.6R, w/o best day −0.031). It belongs to the CWT14 family (−1,235R live in
  Part 3).
- Parents with a robust bench (2Y avg > 0, w/o best day > 0, best day < 50%):
  - GEN-261023-06 +0.199, GEN-261023-02 +0.163, GEN-261019-02 +0.047.
  - NM-ETF-late-dip-di-long +0.151 (day t 2.43).
  - NM-RWN5-WB3 +0.302, on 123 trades only.
  - **None of them has a robust live record yet.** NM-ETF's CHECK is −0.254 on 37 trades.
  - The GEN setups were mined by the generator on the same 2-year history, so for them a positive 2Y bench is
    in-sample. It is weak evidence; the T2 block (2023-24) would be the real test.
- **Today no setup has both a clean live record and a positive out-of-sample bench.** That, more than the calendar, is
  why live funds are far away.

**The fastest legitimate path.** There is no shortcut that keeps the gate honest.
1. Let the arena build regime-clean reps under one rulebook. Consistency over churn: no rule changes to the ARENA
   accounts mid-sample unless a fault forces one.
2. Make sure the step-2 book starts counting the first week a contender exists. Done tonight in PR #300, report only.
3. Pre-run each likely contender's 2-year bench (CHECK + T2, LIVE-L costs) now, so step 4 is not the bottleneck.
4. Fix operations (below) now, because steps 3-4 allow ≤ 1 halt and need a clean execution record.

### Operational readiness, last 10 sessions (11-20..12-04)

| Area | Finding | Live-funds grade |
|---|---|---|
| Session start | **2 late starts in the last 3 sessions.** 12-03: trade.yml started 09:59 ET through session-guard (GitHub cron silent from 21:21 ET 12-02 to ~11:00 ET 12-03); first entry 10:05 instead of 09:50 in every account; coverage 96.3% (99.3% without the outage). 12-04: started 09:43 ET **by the owner by hand**. The 08:40 / 09:05 / 09:35 Claude start guards fired (wake delivered) but their prompts call the retired `mcp__github__*` tools, so they cannot dispatch. Two gh-api tasks added 12-04 (09:21 start, hourly catch-up) are the working fallback; both fire into one long-lived session and wait if a turn is running. | **NOT READY**: a live account cannot depend on an owner's manual start |
| GitHub cron reliability | Scheduled runs fire far less often than configured. Since 11-20: watchdog 0-2 scheduled runs/day against ~54 configured; it runs only through ~45 dispatches/day since 11-30, and had **no runs at all 11-20..11-27**. Trade cron runs land at 04:10, 06:14 and 22:02 ET. The session survives through handover dispatches (`mcf/execution/handover.py`). | Needs an external scheduler of record |
| Flatten / phantom / mismatch | None in 10 sessions: hourly glitch checks show flatten_failed empty, 0 mismatches. Half-day 11-27 flatten clean. | OK |
| Poll coverage | 12-02: Testing A 76% and Graveyard 78% of Testing H's polls (gaps 5.7 / 5.4 min at handovers, OPS-HANDOVER). 11-25: one 5.8-min gap (A). | Minor; handover gaps recur |
| Data staleness | data_stale null at every hourly check. | OK |
| Cost model (paper) | Entry fills vs decision ask/bid since 11-20 (11,170 lots): median 0.000R, mean −0.0001R (paper fills at the touch). Stop exits (3,643): median slip 0.037R (5.3 bps) against the LR8 allowance of max(2¢, 4 bps) ≈ 0.048R; booked LR8 cost 0.034R/lot. | OK for paper. **Unknown for real money**: paper fills at the quote with no queue or impact, so step 4's first trade confirmations must re-measure it. |
| −2R per-setup stop | It stops new entries as designed: a simulation of the closed-R latch matches live since 12-02 within 10 lots. It does **not** bound a setup's day loss when many lots are open at once. Since 12-02, 44 of 200 setup-days ended below −2R, losing **−131.3R beyond −2R** (the whole arena lost −79R). Since LATCH-OPEN (12-03): 27 of 139, −67.3R beyond. Worst: RW7-FD-WB3 (Testing E) −18.2R on 32 lots 12-02; RW7-FD (Testing F) −17.3R 12-02 and −15.6R 12-03. Journal check of 12-03 Testing F: LATCH-OPEN fired as coded at the 10:55 poll and blocked the next 87 signals (to 15:00). By then the 10:45 poll alone had submitted 8 lots and the 10:50 poll 5 more, each about 1R at risk and none closed before 10:56. | **Design gap: the latch is poll-to-poll, so it cannot see a burst inside one poll** (W3 leak 1) |
| HALT-SCALE backstop / SHOCK-V | Neither fired 12-03 or 12-04. Testing E's −20R halt fired 12-02 (before HALT-SCALE). No test of the backstop under stress yet. | Untested |
| Burst brake | Caps at 30 then pauses as designed: GEN-261125-05, 12-03, 30 entries 10:35-10:37, then none until 11:00. A rolling count by entry minute can show up to 45 in 10 min across two windows. | OK |

---

## W3. Top leaks by category, with remedies (Remedies rule: targeted, effect per setup)

Data: non-Graveyard Live lots, LR8 R after costs. Windows: 11-20..12-04 (10 sessions), the same without 11-25, and
ARENA 12-02..12-04 (3 sessions, small).

### Leak 1: simultaneous-lot pile-ups overshoot the −2R per-setup stop (the biggest leak under today's rules)
**Size.** Since ARENA, setup-days below −2R lost **−131.3R beyond the −2R line**, more than the arena's whole −79.0R.
- The stop counts closed R (from 12-03, open R too). A setup that opens 6-12 lots of the same bet within minutes still
  loses about 1R per lot when the move turns. Each lot is open before any closes.
- Same mechanism: 11-25 (L3, pre-latch), RW7 on 12-02 / 12-03, GEN-261026-07 on 12-04 (9 shorts in 6 minutes).

**Remedy tested: an "open-risk budget" per setup-day.** A new lot is taken only if closed R − open lots − 1 ≥ −B; the
normal −2R latch is kept. Configs: B = 2 / 4 / 6, plus a plain open-lot cap of 3 / 5 / 8 / 12.

| Window | Rule | ΔR | Lots cut | Setups better (R) | Setups worse (R) | Largest single worsening | Worst day before → after |
|---|---|---|---|---|---|---|---|
| ARENA 12-02..04 | B4 | **+30.0** | 753 | 28 (+127.4) | 26 (−97.4) | −31.2 (GEN-261125-05) | −87.6 → −20.3 |
| ARENA | B2 | +41.5 | 1,002 | 41 (+164.3) | 33 (−122.8) | −31.3 | −87.6 → −19.2 |
| ARENA | open-lot cap 5 | +29.3 | 649 | 22 (+111.7) | 23 (−82.4) | −32.4 | −87.6 → −21.8 |
| 11-20..12-04 w/o 11-25 | B4 | +169.2 | 3,575 | 57 (+628.5) | 49 (−459.3) | −118.6 (GEN-261022-05) | −125.3 → −50.5 |
| 11-20..12-04 w/o 11-25 | open-lot cap 5 | +138.4 | 3,139 | 52 (+563.6) | 41 (−425.2) | −117.4 | −125.3 → −49.5 |

**Verdict: PARTIAL.**
- Net positive in every window. Worst days are cut by 60-75%, and median days improve (−35.5 → −20.3R without 11-25).
- It fails the "not so broad it hurts many" test: about 45% of changed setups get worse. It trades pile-up winners
  (GEN-261022-05 +122R, GEN-261026-07, GEN-261125-05 +32.6R on 12-03) for pile-up losers (RW7, GEN-261027-06,
  GEN-261019-04).
- **Guardrail (rule 26, STOP2 / P8):** caps are on the "ask first" list. Prior results:
  - Part 3 P8, research/consultant_p3/RESULTS.md: daily caps cut R 50-100%.
  - PILEUP-1130, research/pileup_1130/REPORT.md: C10 scoring never worse than per-lot; no weighting predicts well.
- **Owner question, not applied.** A narrower variant worth one pre-registered test, if the owner wants it: the budget
  only for setups whose own pile-up days are net negative on records before the day (walk-forward, C20 `pile_r` < 0).
  That spares the pile-up winners.

**W3b, the targeted variant (registered in PLAN.md before it ran; 1 config).** Budget B = 4 only for setups whose
pile-up days were net negative on their record before that day (walk-forward; 39-59 setups flagged per day).
| Window | ΔR | Lots cut | Setups better (R) | Setups worse (R) | Largest worsening | Worst day before → after | Median day before → after |
|---|---|---|---|---|---|---|---|
| ARENA 12-02..04 | **+43.2** | 251 | 12 (+70.6) | 7 (−27.3) | −7.8 (GEN-261021-04) | −87.6 → −37.9 | −14.8 → −26.5 (3 days only) |
| 11-20..12-04 w/o 11-25 | **+118.0** | 1,343 | 23 (+222.3) | 21 (−104.3) | −17.4 | −125.3 → −93.6 | −35.5 → −30.2 |
| 11-20..12-04 | +1,006.5 | 2,857 | 31 (+1,248.7) | 20 (−242.1) | −77.0 | −1,202.4 → −313.9 | −50.5 → −34.0 |

**Reading.**
- Far more targeted than the blanket budget: it cuts 3× fewer lots and spares the pile-up winners. GEN-261125-05 and
  GEN-261022-05 are untouched.
- Losses for the setups made worse are small, at most −17.4R without 11-25.
- Caveat: since ARENA, RW7 alone is +50.1R of the +43.2R, and 21 of 44 changed setups were worse without 11-25. Part of
  it is "RW7 should not pile up" (leak 2).

**Status: owner question (guarded: caps).** Candidate for one testing-arena field test or a journal-only shadow first. It
is not proposed for any change before the owner's yes.

### Leak 2: RW7 family (gap-down bounce early short)
- Since 11-20: 456 lots, **−127.2R**. Since ARENA: RW7-FD −38.1R / 61 lots, RW7-FD-WB3 −22.2R / 41 lots; both live
  (Testing F, Testing E).
- Record 1,155 trades, w/o best day −0.117R, day t −0.94. FOOTRACE-EXIT (t ≤ −1.5) will not remove it on its own.
- Remedy = the open decision RW7-REEVAL (card since 12-02). Effect: both RW7 setups only. Removing both since ARENA
  = +60.2R; no other setup changes, apart from freed slots.
- This is a Friday-review item. It is not a new rule.

### Leak 3: time of day (late longs)
- Long entries 14:30-15:00 ET since 11-20 without 11-25: 180 lots, −87.8R (−0.49R/lot). Longs 13:00-14:30: −0.20R/lot.
- The Mechanic's check (wb_night_1204) shows it is a **weak-setup mix, not a time effect**:
  - The biggest contributors lose at every hour: GEN-261026-02 −0.84R/lot before 14:30; CWT13-vwapstretch −1.11;
    GEN-261022-06 −1.18.
  - The long parents in the top 30 are mixed at 14:30+.
- Remedy: none new. FOOTRACE-EXIT / RETIRE-R3 already cover those setups. A time cutoff would be broad and is not
  supported.

### Leak 4: day type (SPY), hindsight labels, descriptive only
10-27..12-04, 28 sessions:
| Day type | Side | Lots | R | R/lot |
|---|---|---|---|---|
| Bear | longs | 3,223 | −1,040.4 | −0.323 |
| Bear | shorts | — | — | +0.081 |
| Bull | shorts | 2,961 | −1,700.3 | −0.574 |
| Bull (w/o 11-25) | shorts | — | — | −0.303 |
| Quiet | shorts | — | — | −0.268 |
| Quiet | longs | — | — | −0.107 |

- Hindsight labels cannot be traded.
- The decision-time version is the Compass gate (journal-only, frozen RULE.md): 9 scored sessions, 2,862 blocked lots,
  −753.9R; 6 sessions left to the 15-session score.
- Remedy: none new. Let the frozen forward test finish (consistency over churn). Day-type switches are also on the
  guardrail list.

### Leak 5: side and account
- Shorts −0.254R/lot against longs −0.109 since 11-20. Since ARENA: shorts −0.116, longs +0.025.
- Since ARENA by account: Testing E −38.1R, F −31.5R, A −24.5R; Gen +40.8R.
- These are setup-mix effects. There is no account-level remedy. The −131R pile-up overshoot (leak 1) is the common
  thread in E and F (RW7).

### What is NOT leaking
- Execution: entry slip ≈ 0 on paper; stop slip within the model.
- Flattens, mismatches and data staleness: clean for 10 sessions.
- Costs: the LR8 basis is close to measured.

---

## W4. Skeptic review

### Pyramid PM round 4 (research/pyramid_1124/round4_1204/, commit 122f5f3f42)
Source: `out/wave1_results.json`, `out/wave2_results.json` and `out/wave3_out.txt`. The PM's harness blocks report
.md files, so the tier table below is rebuilt by me from those outputs.

**Process.** 25 configs: 16 in wave 1, 6 in W2, 3 in W3 SQZ2. The 16 wave-1 configs were pre-registered and the PREREG
pushed before scoring (sha256 on file). The locked block was not read; T2 was rebuilt tonight with GET-only bars. LIVE-L
is the verdict cost basis, with LR8 and gross shown. The ETB filter uses today's list applied backward, a stated
survivorship caveat.

**Result: 0 TIER A, 0 TIER B, 0 finalists.** I confirm it from the outputs.

| Lane | Best config | FIT avg / w/o best day | CHECK avg / w/o best day | T2 avg / w/o best day / day t | Verdict |
|---|---|---|---|---|---|
| B BearDiv (seed B1) | B1 | −0.023 / −0.094 | +0.001 / −0.024 | +0.050 / +0.018 / 0.5 | FAIL. **The live record (+0.314, 27 tr) is not confirmed** |
| B BearDiv mirror long (B4/B5) | — | −0.125 | −0.113..−0.147 | −0.04..−0.11 | FAIL, clearly negative |
| B NM1 (seed B6) | B6 | +0.173 / +0.135 | +0.061 / +0.017 | **−0.253 / −0.283 / −2.53** | FAIL. **T2 strongly negative**; NM1 variants B7-B9 −0.19..−0.30 on T2 |
| D SQZFLIP | D1-D3 | −0.35..−0.53 | −0.18..−0.27 | −0.86..−0.98 | FAIL. Book worst days not helped |
| W3 SQZ2 | S1 | +0.160 (9 days) | +0.222 / −0.089 (9 days, best day 126%) | −0.161 (1 day) | FAIL. One-day records |
| A' vol-ETP gate | A1 / A2 | gate random pct 6-46 on CHECK / T2 | | | FAIL |
| W2 exit variants of BearDiv (post-hoc design, T2 fixed as the deciding window before T2 existed) | W2 | +0.025 / −0.024 | +0.038 / +0.004 | +0.163 / +0.130 / 1.54, best day 24% | Lead only. Fails the pre-registered finalist gate |

**Skeptic findings.**
1. **Both live "near-gate" leads named in the 12-04 check-in fail their bench.** BearDiv is about 0 out of sample. The
   NM1 mechanism loses on T2 at t −2.5 to −3.5. They stay in testing only to gather reps; neither should be called a
   near-contender. The 12-04 check-in line "nearest steady one: NM1…" should be read with this.
2. **The W2 lead is weak.**
   - It is 1 clean window out of 3, the best of 6 post-hoc exit variants of the same seed, and t 1.54 is far below the
     lineage bar of ~4.3.
   - It qualifies at most as "debatable / derived from <parent>" under the 11-19 admission rule. The parent's live
     record is avg > 0 and w/o best day > 0 on 27 trades, but its bench is ~0.
   - It is not a priority for a seat.
3. **Cost-basis gap, important for live funds.**
   - LIVE-L costs about 2× LR8 on this lane: 0.162 vs 0.073R per trade. Target fills cost 0.156 against 0.045R (not
     filled at the touch), and $100+ names have volatility-scaled floors.
   - Paper journals on LR8 would read such setups about 0.09R per trade better than LIVE-L would.
   - For path-to-live step 4 (LIVE-L benches), every contender's live LR8 record should be re-read on LIVE-L. I add
     that to the Monday plan.
4. Engine caveat: these are 5-minute label-engine results (R = 0.25 × daily ATR, first touch on 5-minute bars), not
   the 1-minute live exits. The PM is re-checking W1/W2 on 1-minute exits. The FAIL verdicts are large enough that the
   engine choice does not change them.

**Verdict on the PM's work: sound and honestly reported.** It is a clean null on 25 configs. Cumulative count
≈ 11,887 (PM).

### Mechanic — Workbench night (research/workbench/wb_night_1204/)
Source: `RESULTS.md`, `cards.csv`, `results.json`, PREREG_W1-W3 (sha256 on file).

**Process.** 18 copies scored, 1 more withdrawn before scoring, all pushed before scoring. The diagnosis used only
FIT-half live trades. 2Y = 2024-10-01..2026-10-08 with the locked block never read. Parent and copy run through the same
replay with the 12-02 book. Module parity 3/3. Rule-change context is listed. The process is sound.

**Result: 3 PASS by the Workbench rule (Tier A 1, Tier B 2), 15 FAIL.** My skeptic verdict on each pass follows.

| Copy | Mechanic | Consultant (skeptic) | Why |
|---|---|---|---|
| GEN-261023-02-…-hold-long-WB3 (no long entries after 14:30) | Tier A | **PASS on paper, little value. Do not give it a seat beside its parent.** | 2Y +0.190 vs +0.163 (821 vs 967 trades), w/o best day +0.110 vs +0.094, day t 1.63 vs 1.63. The 146 dropped trades averaged ≈ +0.01R, so 2Y total R is the same (156.2 vs 157.7R): the copy is the parent minus break-even trades. CHECK is 4 sessions, all after 11-20 (overlaps the evidence that motivated it), w/o top-2 days −0.122, best day 87%. It is 1 pass of 10 in a generic test whose family effect is ~0 (2Y 6 better / 4 worse, mean +0.010; CHECK disagrees on 6 of 10), so it is close to chance. Beside the parent it would double the same bet on ~85% of signals. If the owner wants it, the Mechanic's own next step is right: a paired shadow A/B (40+ trades, 5+ sessions), journal-only. |
| GEN-261022-07-…-short-WB3 | Tier B | **No seat** | Negative on CHECK (−0.112 on 19 tr, 6 days). 2Y w/o best day −0.009 (parent −0.004), best day > 100%. It passes only through the "meets parent within 0.01R" tolerance, and "replay / 2-year 'meets parent' as a pass" is on the rule-26 guardrail list. Small losing parent (80 live, −11.7R in Testing F). |
| GEN-261027-01-…-long-WB9 | Tier B | **No seat** | Negative on both legs (CHECK −0.091, 2Y −0.013, w/o best day −0.042). "Better than a losing parent" does not add a setup that is expected to make money. C3-WB: refire only on setups with avg R > 0. |

**Other findings checked.**
1. **LATE1430-L (my leak 3) is correctly rejected as a general remedy.** I agree: a weak-setup mix, not a time effect.
2. **Lower targets on late fades fail:** 0.5R and 0.4R, 2 configs. GEN-261029-06's CHECK w/o best day rose
   (+0.181 → +0.290) while its avg fell. That is not a pass.
3. **Correction to the Mechanic's "near-contenders" paragraph.** It calls GEN-261021-01 BearDiv and
   NM1-cwt09-g10-vwaploss-short "clean, the only gap is active days". The PM's bench says otherwise:
   - BearDiv: LIVE-L T2 +0.050 (t 0.5), CHECK +0.001.
   - NM1 seed: T2 −0.253 (t −2.53), variants −0.19..−0.30.
   - Their live records are too short (27 and 13 trades) to outweigh that. Keep them playing for reps, but they are not
     near-contenders. The only setup within one bar of step 1 on its live record is CWT14-failbrk-orl-p10-long-WB5
     (W2).
4. **The GY copies failed.** The GY-LIFE label is applied correctly.
5. **The guardrail items are flagged, not tested.** GEN-261020-09 breadth / window gate (gate on a proven setup;
   best-day share 95%) and the cluster cap. That is correct handling.

**Verdict on the Mechanic's work: sound and honestly reported.** No copy should take a seat on Monday on this
evidence. The seat fill's rule (a) "Workbench copies that passed" would place WB3, WB3 and WB9 automatically, so it
should be told about this review (Monday plan item 5).

Educational only — not financial advice.

### Addendum, 12-05: out-of-sample T2 bench of the 5 bench-positive live setups (Pyramid R5, lane T)
Pre-registered in research/pyramid_1124/round5_1205/PREREG.md (commit c0a3f549f8) before any score. Engine: the
WB-TOP30 pipeline, unchanged; it reproduces the 2Y LR8 numbers exactly. T2 = 2023-01-03..2024-09-13, with a 472-name
rebuild using GET-only bars. Figures are T2 avg R per trade on LIVE-L (LR8 in brackets).

| Setup | T2 n | T2 avg | Verdict |
|---|---|---|---|
| GEN-261023-06 (short) | 40 | −0.463 (−0.404), day t −1.78 | FAIL |
| GEN-261023-02 (hold long) | 233 | +0.038 (+0.079); w/o best day −0.035, best day 188% | FAIL (one-day carried; breadth input from 472 names) |
| GEN-261019-02 (long) | 106 | −0.160 (−0.103), t −2.32 | FAIL |
| NM-ETF-late-dip-di-long | 239 (100 of 124 ETFs) | −0.103 (−0.028), gross ≈ 0, t −1.61 | FAIL |
| NM-RWN5-WB3 (Mondays only) | 18 | −0.128 | FAIL (low power) |

**Reading.**
- The positive 2-year records of the GEN setups were in-sample, and they do not carry to 2023-24.
- 0 of 5 hold. The readiness conclusion stands, now stronger:
  - **No setup has both a clean live record and a positive out-of-sample bench.**
  - Step 4 of the path to live is the binding constraint, not the calendar.
- Monday-plan item 7 is answered: no current candidate would pass the step-4 bench.

### Addendum 2, 12-05: whole WB-TOP30 roster on two clean windows (Pyramid R5, lane 6)
Pre-registered in PREREG_ADD2 and pushed before scoring. The pipeline and testing book were the same as
in lane T, and LIVE-L decides. Two clean windows:
- **T2:** 2023-01..2024-09.
- **T3:** 2021-01..2022-12. This is a new GET-only rebuild that no earlier round has seen.

Output: research/pyramid_1124/round5_1205/out/lane6_roster.json.

| Measure | Result |
|---|---|
| Positive on both windows | **0 of 58** |
| Positive on T2 / T3 | 5 and 8 of 58 (on the LR8 cost basis: 14 and 17) |
| Mean avg R per trade | T2 −0.133, T3 −0.091 |
| Best setup, both windows pooled | GEN-261026-02, +0.017 (t 0.18) |

**Why: there is no edge before costs, so the costs are not the main problem.**
- Out of sample, gross R is about zero in every price bucket and every stop-width quintile (+0.00 to +0.04R).
- LIVE-L costs on the same trades are 0.08 to 0.18R.
- On T1, which is in-sample for the GEN setups, gross R is +0.09 to +0.19R.
- Lane 2 tried a 2× wider stop with hold to the close on 12 parents:
  - Cost in R fell about 35%.
  - Gross R fell about 50%.
  - The edges come early in the trade, so holding longer does not help.
- BearDiv W2 fails T3: −0.265 per trade, t −2.77. It is not seated.

**Consultant review.**
- The plan was registered before scoring, the locked block was not read, and 58 configurations were counted.
- The outcome is 0 finalists. The result agrees with lane T.
- For path-to-live step 4: with T3 added, no current roster setup has a positive out-of-sample bench.
- **The next research should look for new sources of edge (new mechanisms), not cheaper execution.**

Educational only — not financial advice.
