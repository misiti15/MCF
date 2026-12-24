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
| A2 | Session-input capsule pilot: design and dry-run a nightly archive of every input live used (quotes at decision, spread checks, universe, borrow), measure its size and cost, and prove FASTSIG-KA replay match rises above 95% on archived days (FASTVAL-1222) | done 2026-12-23-A-input-capsule — PROMISING, not PASS: 94.2% match / 9.0% extra (bar 95 / 2); most of the gain is a plain 54 s delay, not archived data; capsule works at 4.6 MB per session of new storage |
| A3 | Spread-check gap: live fetches its quote ~51 s after the decision. Measure how much R this lag costs or saves per setup family (fastval_1222 found most of the replay-vs-live trade gap is here) | dup guild/1112/obs-fillclock + guild/1112/fillcost — order lag costs about zero R (slope on lag changes sign by account, 14,615 Live trades); latency projects are also on the rule 26 stop list |
| A4 | Exit-side efficiency: across all live trades, how much R is left between exit and the best later price, by exit type (stop, target, time); is any exit class systematically early or late after costs? (watch rule 26 / STOP2: report only) | dup giveback_1119 + stopx_1127 — earlier exits, no-target exits and looser stops: 0 of 3,836 and 0 of 3 configs passed; holding to the set stop / target was best; earlier-exit tunes on gap-down short fades are also rule 26 (STOP2) |
| A5 | Cost model audit: compare LR8 cost_r to realised slippage per account, size bucket and time of day over the last 30 sessions; is it still conservative everywhere? | claimed 2026-12-24-01 |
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
| A16 | Daily-stop knife edge: how many Live setup-days since 12-02 ended within 0.5R of the -2R stop, and how much of a setup's record hangs on the exact second it fired? Report a range instead of one number for such days; no change to the stop (from A2) | open |
| A17 | Past replays on bad inputs: list every study that used Session replay or FASTSIG with the half-day 12-02 / 12-15 bar files or Testing H's wrong account file, re-run a fixed sample with corrected inputs, and say which published conclusions change (from A2) | open |
| A18 | Cost of dead air: the daily job hand-over leaves about 3.5 minutes without polls, and Testing B had 19.5 minutes on 12-14. Use recorded bars to count the signals and corrected what-if R missed in those gaps, per account; no speed project (from A2) | open |
| A19 | Fresh-session test of the stop fix: pre-register one FASTSIG run with quote-second fills and a stop check at every account signal, on 5 or more sessions after 12-23. Offline estimate for the honest version is 93.3% match / 5.4% extra, so expect a miss on match; does the extra-trade count really fall? (from A2) | open |
| A20 | Data-branch diet: the state branches grow about 59 MB per session and the repository is 20.9 GB. List every reader of polls/ and journal.db, measure checkout time and failure rate against branch size, and design a move of old poll logs to release files (design only) (from A2) | open |

## Track B — edge and setups

| # | Topic | Status |
|---|---|---|
| B1 | Up-day short edge: only 6 of 200 pool shorts were profitable on up days. What separates them (time of day, relative strength, sector, gap) and can that mechanism seed new up-day-robust shorts? | done 2026-12-23-B-upday-short-edge — FAIL: the 6 are a few market-reversal days, 0 of 12 new shorts pass, no factor makes an up-day short profitable |
| B2 | Long-side drought: why do longs underperform since ARENA? Test long setups anchored after 09:50 on up-day-confirmed sessions (direction research anchor rule) | dup upday_1218 — long setups on confirmed up mornings: 0 of 3,358 configs passed; Live arena longs about −0.15R on every day type (also upday_1127, usage/u4_longs). The untested "why since ARENA" part goes to a new row |
| B3 | Best-day dependence: 179/200 pool setups have best-day share ≥ 50%. Can a pre-registered "spread across days" filter in the generator find setups whose R is spread out? | done 2026-12-23-B-spread-filter — FAIL: 0 of 925 profitable random setups pass the planned filter; a looser one adds nothing (−0.002R); random rules make about 0 before costs and lose about 0.12R after |
| B4 | Sector / ETF rotation intraday: which sector ETFs lead or lag SPY after 09:50, and does the leader's strength persist into the afternoon on enough days to trade it? | claimed 2026-12-24-01 |
| B5 | Afternoon drift after a failed morning trend (SPY reverses through its 09:50 price): which names follow, which fade? | open |
| B6 | Earnings-day gap drift (s51 from the Outsider was PROMISING: +154bp, 39 trades) — expand to the earnings calendar sample with costs, pre-registered | open |
| B7 | Pre-holiday sessions (Outsider s37 was PROMISING) — check the 12-24 half day and the 2-year history, costs in | open |
| B8 | Mechanism map of the current top-30: for each, write the plain-English mechanism and test one falsifiable prediction it implies | open |
| B9 | Missed big moves: of the day's top 50 movers (Move Hunt), which ones could a simple rule have caught by 10:30 without hindsight? | open |
| B10 | Graveyard salvage: Graveyard setups with positive avg R in one regime (day type) only — is there a regime gate worth a testing copy (C3-WB rules apply; no losing parents with 100+ trades) | open |
| B11 | Spike-reversal mornings as ONE market trade: on 2025-04-07 and 2026-04-02 an early index spike reversed and carried most "up-day short" profit. Count such mornings in the longer SPY/QQQ history (after 09:50, locked block excluded): how often does a spike of a pre-set size reverse vs keep going, costs in? (from B1) | open |
| B12 | Signal pile-ups as information: when one setup fires on 50+ names in the same 5-minute bar (006 fired 279), what does the market do over the next 30-60 minutes, and does it differ by setup side? Study the burst itself, not a cap (from B1; see BURST-1222 first) | open |
| B13 | Tradable-short re-check of the pool: re-score the 111 pool shorts on easy-to-borrow common stocks with next-minute fills and equal-day averages. Which mechanisms survive, and how much of the pool's short edge was ETFs? (from B1) | open |
| B14 | Flat days: about 47% of sessions are flat from 09:50 and the pool loses on them on both sides. Which stock-level behaviour (range fade, failed break, peer catch-up) pays on such days, using only what is known at entry? (from B1) | open |
| B15 | Why have longs lost since ARENA (12-02)? Split the Live long loss into market direction, cost, and stock choice against a same-minute long in similar stocks, beside the same split for shorts. Diagnosis only (rest of B2; see upday_1218) | open |
| B16 | Edge before costs first: with a fixed list of entry events (not random rules), which move price by more than their round-trip cost at 15, 30, 60 and 120 minutes, before any stop or target is chosen? Only those go on to setup design (from B3) | open |
| B17 | Stop size against cost: for NEW setups only, does the same entry with a 0.5 or 1.0 daily-ATR stop keep its move while cost per R falls, or does the edge shrink with it? Check the earlier stop-floor and wide-stop studies first (from B3) | open |
| B18 | Shock weeks as their own market: 2025-04-02..04-11 made most of the older-period winners. Define a shock week from prior-day data only, then test which side and which mechanism paid in the other such weeks in the history (locked block excluded) (from B3) | open |
| B19 | Forced traders instead of indicators: pick 3-4 events with a known reason someone must trade (leveraged-ETF rebalancing, option expiry, index changes, halt reopenings), check which are already tested, and measure the move before costs after 09:50 (from B3) | open |
