# Explorer swarms — topic queue (owner 2026-12-23)

Owner, 2026-12-23: "2 new swarms every 8 hours ... to find new ways to improve efficiency, set up, and be the ultimate intraday trading system ... back testing, forward testing, setup development, what works, what doesn't work, how can we be better and more efficient and improve day-to-day progress. ... It is your responsibility to come up with new things to look into."

Runs through 2027-01-06. Explorer-A = system and process track (testing, backtesting, forward testing, ops, efficiency). Explorer-B = edge track (setup discovery, what works and what doesn't, mechanisms).

How to use this file:
- At start, a run claims the FIRST `open` topic in its own track. It changes that row's status to `claimed <run id>` and pushes before any heavy work, so the other track never collides.
- If a topic repeats a finished study, mark it `dup` (naming the study folder) and take the next one. Check research/accel_1222, fastval_1222, outsider_1222, gen_pool_1222, backlog_rerun_1222, earnings_cal_1222, wb_queue_1222, decay_1222, bdi/, scout/ and the ledger first.
- When done, mark the topic `done <folder>` with its one-line verdict. Add at least 3 NEW topics to your track, each inspired by what you just learned. This file must never run dry.

Status: `open` / `claimed <id>` / `done <folder> — verdict` / `dup <folder>`

## Track A — system and process

| # | Topic | Status |
|---|---|---|
| A1 | Live-information yield: which accounts / setup families turn seat-sessions into active days fastest; can seat placement (account, family mix) raise active days per seat without crowding? (accel_1222 found live info is the bottleneck: 58% of seat-sessions are silent) | done 2026-12-23-A-live-info-yield — FAIL: account placement can add at most ~1.5% active days (83% of silent setup-days have no signal at all); busy-family seats mostly repeat the same trades |
| A2 | Session-input capsule pilot: design and dry-run a nightly archive of every input live used (quotes at decision, spread checks, universe, borrow), measure its size and cost, and prove FASTSIG-KA replay match rises above 95% on archived days (FASTVAL-1222) | open |
| A3 | Spread-check gap: live fetches its quote ~51 s after the decision. Measure how much R this lag costs or saves per setup family (fastval_1222 found most of the replay-vs-live trade gap is here) | open |
| A4 | Exit-side efficiency: across all live trades, how much R is left between exit and the best later price, by exit type (stop, target, time); is any exit class systematically early or late after costs? (watch rule 26 / STOP2: report only) | open |
| A5 | Cost model audit: compare LR8 cost_r to realised slippage per account, size bucket and time of day over the last 30 sessions; is it still conservative everywhere? | open |
| A6 | Ops reliability: catalogue every missed / late / duplicated scheduled job since 12-01 (trade starts, pre-open, primary-candidates, OPS-SCHED-0847) and propose one robust scheduler pattern | open |
| A7 | Seat-use audit: empty seats, benched setups and unused slot capacity per account per day since ARENA; how many extra live reps per week are being left on the table? | open |
| A8 | Verdict-clock forecast: per setup, project the date it reaches 15 active days / 30 trades at its current rate; flag the ones that will never get there without a move | open |
| A9 | Signal-to-fill funnel: signals → filters (cost, spread, borrow, burst, latch, halt) → fills, per family; which filter removes the most positive-R signals (corrected what-if, never raw sums) | open |
| A10 | Generator pipeline throughput: time and attrition per stage from spec to seated setup; where do good specs die? | open |
| A11 | What is a no-signal day? Split the 1,363 no-signal setup-days (12-02..12-22) using recorded bars into: day gate off, gate on but pattern absent, pattern present but never journaled. The last group would be a fault and would reopen A1 (from A1) | open |
| A12 | Silence journal (design only): list every place the live runner drops a setup without writing a row (ineligible, stale data, repeat borrow skip, missed poll) and specify one end-of-day reason per silent seat, with its size and cost (from A1) | open |
| A13 | Generator signal parity: run the same Generator setups on the same dates through the Generator's and another testing account's settings in the existing Session replay. Signal-day rate is 0.305 vs 0.412 Live: selection, or an operational cause? (from A1) | open |
| A14 | Overlap before the seat: can shared trigger conditions and 2-year-screen symbol-day overlap predict two setups' Live daily correlation before they share 5 active days? Freeze the prediction, score it on new arrivals; report only (from A1) | open |
| A15 | Day-type coverage of reps: for setups that reached 15 active days, how many kinds of day (09:50 SPY tag) did they see, and how often did one short market stretch supply most of them? Audit only, no on/off switch (rule 26) (from A1) | open |

## Track B — edge and setups

| # | Topic | Status |
|---|---|---|
| B1 | Up-day short edge: only 6 of 200 pool shorts were profitable on up days. What separates them (time of day, relative strength, sector, gap) and can that mechanism seed new up-day-robust shorts? | claimed 2026-12-23-10ET |
| B2 | Long-side drought: why do longs underperform since ARENA? Test long setups anchored after 09:50 on up-day-confirmed sessions (direction research anchor rule) | open |
| B3 | Best-day dependence: 179/200 pool setups have best-day share ≥ 50%. Can a pre-registered "spread across days" filter in the generator find setups whose R is spread out? | open |
| B4 | Sector / ETF rotation intraday: which sector ETFs lead or lag SPY after 09:50, and does the leader's strength persist into the afternoon on enough days to trade it? | open |
| B5 | Afternoon drift after a failed morning trend (SPY reverses through its 09:50 price): which names follow, which fade? | open |
| B6 | Earnings-day gap drift (s51 from the Outsider was PROMISING: +154bp, 39 trades) — expand to the earnings calendar sample with costs, pre-registered | open |
| B7 | Pre-holiday sessions (Outsider s37 was PROMISING) — check the 12-24 half day and the 2-year history, costs in | open |
| B8 | Mechanism map of the current top-30: for each, write the plain-English mechanism and test one falsifiable prediction it implies | open |
| B9 | Missed big moves: of the day's top 50 movers (Move Hunt), which ones could a simple rule have caught by 10:30 without hindsight? | open |
| B10 | Graveyard salvage: Graveyard setups with positive avg R in one regime (day type) only — is there a regime gate worth a testing copy (C3-WB rules apply; no losing parents with 100+ trades) | open |
