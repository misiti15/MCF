# ARENA-1130: re-evaluate every testing arena (plan + prepared drafts only)

*Educational only — not financial advice.* Plan and drafts only. No config, setup, account, assignment or ledger
change on any branch. No orders. Alpaca was not called; every figure comes from the live journals
(`journal.db` on the `mcf-data*` branches, table `trades`, `run_id=1`, closed lots, LR8 R after costs, identical signals
across accounts counted once) and the `signals` table for skip reasons. Paper results.

- **Owner goal (11-30):** more independent exposure for every setup, the same governing rules for all setups, so a
  setup can earn a seat in a live-funds Primary, and every setup visible on the leaderboard with its own true metrics.
  Retire Primary and On Deck as special accounts. Every account except the Graveyard becomes a testing account.
- **Windows:** "window" = 10-23..11-27 (since ST-A, 25 sessions, 18,007 non-Graveyard lots). "TSZ window" =
  11-17..11-27 (since TSZ1 half lots, 8 sessions, 8,530 non-Graveyard lots). 11-30 is excluded (still trading).
- **Configurations tried:** 10 rule what-ifs (none, −2/−3/−4/−5R latch, 10/20/30 lots-per-day caps, two combos) on
  2 windows, plus 1 account map (21). PILEUP-1130's 97 came first: cumulative about 10,082 → **about 10,103**. No locked holdout was read.
- **Scripts:** `state.py` (merged configs), `extract.py`, `skips.py`, `analyze.py`, `primary_extra.py`, `map.py`,
  `board_preview.py`; outputs in `out/`. Drafts in `draft/` (not applied). Owner one-pager: `SUMMARY.md`.

## Rule-change context (owner rule 2026-11-02)
Every figure below mixes rule regimes. Inside the window: 10-29 Primary −2R latch and the testing cost filter (CF);
11-04 UNI1 / Testing B+C; 11-12 LR8 costs, halt 300R in testing, restructure; 11-16 ROT1; **11-17 TSZ1** (testing half
lots: R comparable, $ not); 11-18 GY-BENCH; 11-19 Epoch 1, C3-ROT/ROT2, EXIT100; 11-20 FOOTRACE-EXIT, stop rounding;
11-21 cost-basis fix; **11-23 BRAKE-BURST**, ST7 out of Primary, PSHADOW; 11-27 GYH, ROT-B3, GEN seed. Before: 10-23
ST-A (no per-setup stop in the arena). After: 11-30 AV50 / ETF-STOP50 (NM-ETF, Primary) and the Friday-review-1127
moves. **11-25** (one market day) dominates most what-ifs and is shown separately.

## 1. Current state: the governing rules differ by account
Merged configs (`default.yaml` + overlay, session 11-30; `out/state.json`), reps and skips over the TSZ window
(`out/analysis.json`, `out/skips_tsz.json`). Side counts read the setup id (ids without long/short not counted).

| Account | Setups (L/S) | Slots | R per lot | $ per slot (equity x BP / slots) | Open lots per setup | Per-setup daily stop | Account halt | Burst brake | Cost filter | Twin block | Retry / longs first | Rotation | Lots/day | Setups traded/day | Worst day R | Skips: halt / stop / brake / CF / cap |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Primary | 4 (1/2) | 77 | 0.25% ($250) | $4,155 | 30 | -2.0R (closed, cost R) | -20R | 30/10 min | off | on | off / off | none (Friday epoch, BASE1, PSHADOW) | 30.1 | 4.5 | -42.3 | 5382 (1d) / 183 / 0 / 0 / 36 |
| On Deck (Testing 1) | 10 (4/3) | 400 | 0.25% ($250) | $950 | 150 | none | -300R | 30/10 min | 0.15R | on | on / on | none (OD-IN / OD-OUT) | 119.6 | 7.8 | -390.8 | 0 (0d) / 0 / 1210 / 325 / 109 |
| Testing A (Testing 2) | 21 (9/8) | 800 | 0.125% ($125) | $475 | 100 | none | -300R | 30/10 min | 0.15R | on | on / on | ROT2, FOOTRACE-EXIT, REPS2 shadow lane | 203.4 | 13.5 | -134.8 | 0 (0d) / 0 / 457 / 413 / 0 |
| Testing B (Explore 1) | 22 (8/11) | 400 | 0.125% ($125) | $500 | 100 | none | -300R | 30/10 min | 0.15R | off | on / on | ROT2, FOOTRACE-EXIT, low-rep home | 101.1 | 10.6 | -184.1 | 0 (0d) / 0 / 24 / 211 / 61 |
| Testing C (Live Lab) | 19 (7/8) | 400 | 0.125% ($125) | $500 | 100 | none | -300R | 30/10 min | 0.15R | off | on / on | ROT2, FOOTRACE-EXIT, low-rep home | 97.1 | 11.5 | -186.9 | 0 (0d) / 0 / 227 / 231 / 32 |
| Testing D | 22 (8/13) | 400 | 0.125% ($125) | $500 | 100 | none | -300R | 30/10 min | 0.15R | off | on / on | ROT2, FOOTRACE-EXIT | 114.9 | 7.0 | -33.1 | 0 (0d) / 0 / 380 / 215 / 0 |
| Testing E | 22 (10/11) | 400 | 0.125% ($125) | $500 | 100 | none | -300R | 30/10 min | 0.15R | off | on / on | ROT2, FOOTRACE-EXIT | 145.8 | 9.0 | -46.3 | 0 (0d) / 0 / 171 / 100 / 0 |
| Testing F | 22 (7/10) | 400 | 0.125% ($125) | $500 | 100 | none | -300R | 30/10 min | 0.15R | off | on / on | ROT2, FOOTRACE-EXIT | 147.4 | 11.2 | -261.4 | 0 (0d) / 0 / 145 / 480 / 29 |
| Setup Generator | 24 (15/9) | 300 | 0.25% ($250) | $600 | 150 | none | -300R | 30/10 min | off | on | off / off | ROT2 + GEN cap 6, FOOTRACE-EXIT | 106.9 | 6.0 | -128.7 | 0 (0d) / 0 / 221 / 0 / 0 |
| Graveyard | 34 (20/13) | 300 | 0.25% ($250) | $533 | 75 | -2.0R (closed) | -120R | 30/10 min | off | on | on / on | GY foot race | 330.1 | 19.9 | -191.0 | 1951 (2d) / 2550 / 327 / 25 / 338 |

Uniform today in every account: first entry 09:50, flatten 15:55 (PROT-03/05), burst brake 30 entries / 10 min per
setup, max 3 lots per symbol, spread cap 30 bps, ETB-only shorts, full universe, split-tape gate off. Scale-out caps
differ (Primary none, On Deck / Testing A 2, B-F 0) but are **inert**: no enabled setup uses a scale-out.

**Where the rules differ (and make records non-comparable):**
1. **Per-setup daily stop.** Primary has the −2R latch (cost R, closed lots); every testing account and Gen have none
   (ST-A 10-22). Primary's latch skipped 183 signals on 11 setup-days in 8 sessions. A Primary record is a *latched*
   record; an arena record is not. The two cannot be ranked side by side.
2. **Account halt.** Primary −20R vs −300R elsewhere. On 11-25 Primary's halt skipped 5,382 signal checks (499
   distinct setup/symbol pairs it never traded, 487 of them L3-fromopen). The same day On Deck closed −390.8R. A
   halt couples every setup in the account: one setup's basket stops the others' reps.
3. **Size.** Primary, On Deck, Gen: 0.25% per R; Testing A-F: 0.125% (TSZ1). R per lot is size-independent by
   construction (TSZ1 check: cost per R unchanged, fee rounding +0.0013R), so R records compare; **dollars do not**.
   $ per slot also differs ($475 to $4,155), so the share cap binds on different lots.
4. **Cost filter.** On in On Deck / Testing A-F (0.15R), off in Primary, Gen, Graveyard. It skipped 100-480 signals
   per account in 8 sessions: a setup's lots differ by home.
5. **Open lots per setup:** 30 (Primary), 75 (GY), 100 (A-F), 150 (On Deck, Gen). Primary's cap bound 36 times.
6. **Twin block / retry / longs-first:** on in Primary, On Deck, A, Gen; off in B-F (twin), off in Primary and Gen
   (retry, longs-first). Small (twin cap bound 0 times in the week of 11-23, BDI-1128), but not uniform.
7. **Rotation and exits:** Primary = Friday epoch + C3-BAR2 demotion; On Deck = OD-IN / OD-OUT (no rotation);
   A-F + Gen = ROT2 + FOOTRACE-EXIT; Graveyard = foot race. ROT2's family caps fire only where resource skips exceed 5%;
   every arena account is at 0.2-2.4% (`docs/live/arena_resources.json`), so the cap is **inert** today.
8. **Reps are not the bottleneck room-wise.** Peak open lots in 8 sessions: 33 of 77 (Primary), 252 of 400 (On Deck,
   11-25), 106-178 of 400 (B-F), 147 of 800 (A). Slot / buying-power skips: 0 everywhere. The rep limits are how often
   setups fire (25 live non-Graveyard setups took 0 lots in 8 sessions; 32 under 1 lot/week; median 5.6 lots/week)
   and entry filters (spread / quote, borrow, CF).

## 2. Uniform rules proposal (every non-Graveyard account, Gen included)
Shared by all three options: first entry 09:50 / flatten 15:55 (setup-level windows stay part of each setup);
burst brake 30 entries / 10 min per setup (BRAKE-BURST, PROT-23); 3 lots per symbol; CF 0.15R in every account
(PROT-22: today on in the arena); twin block **off** (the map below keeps twins apart, so it would bind ~never;
off keeps each setup's lots its own); retry-after-release and longs-first on; scale-out cap 0 (inert);
**lot size 1R = 0.125% of equity** with $500 per slot (400 slots x BP 2.0), min 3 shares; ROT2 rotation + FOOTRACE-EXIT
in every testing account (benched sessions logged and excluded from per-session stats, playing-time rule);
**no per-setup daily lot cap** (see below).

What-ifs remove the lots a rule would have blocked from the journals (a blocked lot frees nothing; no new lots are
invented). They are descriptive, not a forward test. "Better / worse" = setups whose total R rises / falls by more
than 0.05R (remedies rule 11-05).

| Rule (window 10-23..11-27, 18,007 lots) | Lots removed | ΔR | ΔR w/o 11-25 | Setups better / worse | Worst-hit setup | Setups losing > 20% of lots | Avg R of removed lots |
|---|---|---|---|---|---|---|---|
| none (arena today) | 0 | 0 | 0 | 0 / 0 | — | 0 | — |
| −2R closed latch (Primary / GY today) | 3,606 (20.0%) | +1,232.4 | +255.8 | 62 / 31 | RW7-gapdn-bounce-early-short-FD −29.3 | 35 | −0.342 |
| −3R closed latch | 2,937 (16.3%) | +1,073.8 | +156.0 | 54 / 23 | RW7-FD −32.8 | 25 | −0.366 |
| −4R closed latch | 2,577 (14.3%) | +945.0 | +107.3 | 41 / 24 | RW7-FD −26.3 | 22 | −0.367 |
| −5R closed latch | 2,349 (13.0%) | +893.0 | +94.6 | 36 / 21 | RW7-FD −25.1 | 18 | −0.380 |
| cap 10 lots / setup / day | 9,648 (53.6%) | +1,946.5 | +912.9 | 87 / 38 | GEN-261022-05 −104.4 | 94 | −0.202 |
| cap 20 lots / setup / day | 6,445 (35.8%) | +1,446.7 | +551.7 | 59 / 28 | GEN-261022-05 −107.6 | 56 | −0.224 |
| cap 30 lots / setup / day | 4,582 (25.4%) | +1,166.1 | +366.8 | 38 / 24 | GEN-261022-05 −95.7 | 39 | −0.254 |
| −4R latch + cap 20 | 6,731 (37.4%) | +1,500.2 | +601.7 | 67 / 33 | GEN-261022-05 −107.6 | 61 | −0.223 |

TSZ window (8 sessions, 8,530 lots): −2R latch removes 27.4%, ΔR +1,027.6, **w/o 11-25 +51.0**, 36 better / 16 worse;
−4R latch removes 21.3%, ΔR +828.3, **w/o 11-25 −9.4**; cap 20 removes 45.7%, ΔR +1,082.7, w/o 11-25 +187.7.
No rule removes a whole session (sessions lost 0 for every latch), so traded-session counts do not change.
Account-days (non-GY, window, 165): 47 closed ≤ −20R, 16 ≤ −60R, 9 ≤ −100R, 5 ≤ −150R, 1 ≤ −300R (On Deck 11-25).

### Option A1 (recommended): "arena standard everywhere" + a journal-computed latch column
- **Per-setup daily stop: none** (ST-A extended to every account). **Account halt −300R** (bug / disaster backstop:
  1 of 165 account-days). **Open lots per setup 100.** Lot size, CF, brake, twin, rotation as above.
- **Latched metric without throttling:** the leaderboard adds "R under a −2R latch" computed from the journal
  (`board_preview.py` shows it is exact for a closed-R latch: the latch's decision depends only on the same setup's
  earlier closed lots, which are taken in both regimes). The record keeps the full tail AND shows what a Primary would
  have booked. The reverse is impossible: a latched record cannot show the tail it cut.
- **Reps:** On Deck's 10 and the arena: unchanged lot counts. **Primary's 4 gain:** 35 setup/symbol-days in 7
  sessions outside 11-25 (+~25 lots/week, about +17% on their ~150/week) plus up to 499 on 11-25 (upper bound; the
  burst brake caps a basket at 30 per 10 min). **Gen** loses an estimated ~10% of signals to the CF (arena skip rate,
  repsrot_1125) and trades half-size lots.
- **Pros:** most reps; least change for 7 of 9 accounts; every record judged on full results (ST-A's reason); one rule
  set; the latched figure is still on the board for promotion. **Cons:** paper P/L tails stay large (11-25: −390.8R in
  one account); records are dominated by pile-up days (below) unless the board shows them; Primary's latch / −20R halt /
  cap 30 are no longer rehearsed anywhere at full size (VPRIMARY Part 4 wanted Primary kept for exactly that).
- **Owner rules touched:** Primary is the scoreboard (OUT-SCORE 11-20); Friday epoch / BASE1 (C3-EPOCH, PROT-31);
  promotion hold (PROT-14); Testing 1 = Testing 2 (widened to all testing accounts); ST-A (extended, not reversed);
  PROT-07 / 21 / 22 / 23 / 24 / 25 (Primary keys change); playing time (unchanged: no in-session throttle).

### Option A2: "Primary rules everywhere"
- −2R closed per-setup latch (cost R), open lots per setup 30, halt 5R x enabled setups (90R at 18), rest as A1.
- **Reps:** −20% of lots (−27% since TSZ1); 35 setups lose > 20% of their lots; sessions unchanged. **R:** +1,232
  (79% from 11-25; +256 without it); 62 setups better, 31 worse (worst RW7-FD −29.3R). The 90R halt would have closed
  9 of 165 account-days at −100R or worse (more at −90R), stopping every other setup in that account.
- **Pros:** every record is directly "as a Primary would run it"; smaller paper drawdowns; matches the Graveyard.
  **Cons:** reverses ST-A (owner 10-22); cuts in-session lots, which the playing-time rule (11-03) forbids as a
  starvation fix and which here costs 35 setups a fifth of their reps; hides each setup's basket tail; halt couples setups.
- **Owner rules touched:** ST-A (reversed), playing time, Testing 1 = 2, PROT-21 / 23 / 25 extended to the arena.

### Option A3: "catastrophe latch" (−4R closed per setup), otherwise A1
- **Reps:** −14% of lots (−21% since TSZ1); 22 setups lose > 20%. **R:** +945 (+107 without 11-25; −9 since TSZ1
  without 11-25); 41 better / 24 worse.
- **Pros:** caps the worst basket days at a level few ordinary days reach; less rep loss than A2.
  **Cons:** still reverses ST-A in part; outside 11-25 it is roughly R-neutral since TSZ1, so it buys little except
  on disaster days; adds a second latch level the future Primary would not use.
- **Owner rules touched:** ST-A (partly reversed), playing time (milder), PROT-21.

### Not proposed: a per-setup daily lot cap
PILEUP-1130: a 10-lot cap makes records comparable but is not a remedy (R per lot −0.180 → −0.161 live, −0.090 →
−0.095 bench; 58 better / 61 worse); C10 on the board gives the same comparability without trading it. Cap 20 / 30 removes 36% / 25% of all lots and costs 56 / 39 setups more than a fifth of their reps. It is in-session
throttling, which the playing-time rule rules out, and it cuts winners on basket-up days (GEN-261022-05 −107.6R).
The burst brake (30 / 10 min) already stops runaway entries.

## 3. Account map (A1; `out/account_map.csv`, `out/account_map.json`)
- **Primary → "Testing H"**, **On Deck → "Testing G"**: same Alpaca accounts, keys, COID prefixes (`mcf-`, `mct-`) and
  data branches (`mcf-data`, `mcf-data-testing`). No CI matrix change. Display names and the Primary-only code paths
  change (see `draft/TESTS.md`).
- Primary's 4 setups **stay in their account** (it changes rules, they do not move), so promotion = move is not
  triggered for them. Gen keeps its own 24 setups (GEN intake, FOOTRACE pre-consent) under the uniform rules.
  The Graveyard keeps its own rules (−2R latch, −120R halt, foot race) and setups.
- **Grouping rules applied** (soft, conflict check `analyze.py` part 4): parent / WB / RQa copies of one idea apart;
  long and short members of one family apart; daily-R correlation ≥ 0.75 on ≥ 6 shared days apart; ≥ 25% shared
  symbol-days apart (covers same-symbol opposite sides: 15 opposite-side pairs flagged, none left in one account).
  Low-rep setups (< 20 live trades) stay in the low-rep homes Testing B / C (owner ROLL1); no graduated setup moves in.
- **Result:** 27 of 142 movable setups move. Conflict pairs inside one account: **24 → 1** (L3-fromopen and
  L3-lowdist, both in Testing H: corr 0.76 on 16 days, 29% shared symbol-days; L3-lowdist has no conflict-free home left,
  owner may prefer to leave it in Testing G). Setups per account: H 16, G-F 18 each.

| Account | Setups | Long / short (journal side) | Lots/week of its setups (11-17..11-27 rate, old homes) | Median lots/week per setup | Conflicts inside |
|---|---|---|---|---|---|
| Testing H (was Primary) | 16 | 8 / 8 | 725 | 17.2 | 1 |
| Testing G (was On Deck) | 18 | 8 / 9 | 460 | 6.2 | 0 |
| Testing A | 18 | 8 / 10 | 566 | 10.9 | 0 |
| Testing B (low-rep home) | 18 | 7 / 11 | 302 | 5.0 | 0 |
| Testing C (low-rep home) | 18 | 8 / 10 | 338 | 8.7 | 0 |
| Testing D | 18 | 7 / 11 | 448 | 3.2 | 0 |
| Testing E | 18 | 9 / 9 | 336 | 3.4 | 0 |
| Testing F | 18 | 5 / 12 | 498 | 4.1 | 0 |
| Setup Generator | 24 | unchanged | 270 | 0.9 | (not re-mapped) |

**Moves (setup id → account):**

| Setup | From | To | Why |
|---|---|---|---|
| L3-gap-slope-lowdist-FD | On Deck | Testing H | corr ≥ 0.75 with L3-rsi5hi / RW1 / CWT09-vwaploss |
| GEN-261029-07-UpWickge0p59-DayRngVsPrevle0p42-LATE-SPYltm0p5-t05s1-short | Testing F | Testing H | corr with RW7-FD, GEN-261019-10, GEN-261022-03 |
| ULT-05-withgap-cont-long | Testing E | Testing H | family long/short, symbol-days |
| ST3-rsi5up-short-pm-t1s1-FD | Testing B | Testing H | ST family long/short |
| ST7-rsi50dn-long-pm-t1s1-FD-WB1 | Testing C | Testing G | ST family long/short |
| CWT04-backside-vwaptest-a25-short | Testing D | Testing G | CWT04 family long/short |
| CWT14-failbrk-pdl-p10-lowvol-long-WB3 | Testing F | Testing H | CWT14 family long/short |
| MF2-open-rsimidhi-flowsell-FD-WB3 | Testing A | Testing H | shared symbol-days with NM-MF3 |
| NM-RWN5-ns3-mon-weakrs-short-WB3 | Testing E | Testing G | shared symbol-days with NS3 |
| GEN-261026-05-Ret15mATRge0p042-FromPCATRge0p28-ORHdistlem0p38-OPEN-BRopgt0p5-hold-short | Testing E | Testing G | corr 0.82, opposite side to GEN-261027-01 |
| GEN-261026-08-RSIslopege19-Ret5mge0p063-DayRngVsPrevge1p2-OPEN-SPYup-holdtr-short | Testing B | Testing G | corr 0.88 with MF2 base |
| ULT-HV1-etf-late-pop-fade-short-X | Testing A | Testing G | shared symbol-days with MF4 |
| CWT05-flush-m05-v5-long | Testing B | Testing H | CWT05 family / corr with NS1 |
| ULT-14-snap-long | Testing F | Testing H | ULT family long/short (then balance) |
| ETFDISP-late-dip-hidisp-long | Testing D | Testing G | balance |
| IDX2-spy075-0945-3x-trail | Testing D | Testing G | balance |
| CWT04-backside-vwaptest-a15-short | Testing A | Testing G | balance |
| GEN-261028-05-EMAdChgge0p093-ORLdistlem0p42-LAM-QQQgt0p6-holdtr-long | Testing B | Testing H | balance |
| GEN-261023-01-VWAPxUp-VWAPatrge0p33-LAM-SPYgt0p5-t05s05-short | Testing D | Testing H | balance |
| GEN-261021-10-MACDhge0p079-VWAPbarslem7-OPEN-QQQup-t1s05-long | Testing E | Testing H | balance |
| GEN-261029-05-BearDiv-RSI14ge78-Compress6le0p091-AM-BRopgt0p5-t05s05-long | Testing F | Testing H | balance |
| CWT09-gapdn-bounce-g10-lowerhalf-short | On Deck | Testing A | swap: 61% shared symbol-days with CWT09-vwaploss |
| GEN-261020-08-FlowShiftlem0p41-Compress6le0p077-OPEN-QQQup-t05s05-long | Testing A | Testing G | swap partner |
| L3-gap-slope-fromopen-FD-RQa-1230 | Testing F | Testing D | swap: copy of L3-fromopen idea vs L3-lowdist-WB4 |
| GEN-261026-03-NewLOD-Flow3lem0p37-FromOpenATRlem0p78-LUNCH-BRopgt0p5-holdtr-short | Testing D | Testing F | swap partner |
| ST7-rsi50dn-long-pm-t1s1-FD | On Deck | Testing A | swap: parent and WB1 copy apart |
| ULT-13-st7-sharp-long | Testing A | Testing G | swap partner |

Every other setup stays where it is (full list with side, family, live trades and lots/week: `out/account_map.csv`).

**How many more setups get reps.** Honestly: the map switches on no new setup, and room was never the limit (0 slot
skips). What changes:
- **14 setups** (Primary's 4 + On Deck's 10) move onto the common rules, so their records become comparable with the
  other 128 arena setups; Primary's 4 gain about +17% lots outside disaster days.
- **Independence:** in-account conflict pairs 24 → 1; one setup's basket no longer halts another's reps at −20R.
- **Free room:** 8 testing accounts at 18 setups vs ~22 today in B-F = **~34 free setup homes** for admissions
  (GEN2 5/week, backlog items passing the 11-19 testing-admission rule, the 7 ROT-B3 On Deck cards).
- **Expected trades per setup per week** at today's rates: median **5.6** (mean 23.7, skewed by baskets); 25 setups
  0 and 32 under 1 a week (rare triggers: the REPS2 shadow lane stays their extra exposure). At these rates, from a 12-01 switch, **58** setups
  reach 60 regime-clean trades by 12-31 (4.4 weeks) and **75** by about 02-02 (9 weeks).

## 4. Leaderboard "true metrics" (aligned with PILEUP-1130, PR #280)
PILEUP-1130 (`research/pileup_1130/REPORT.md`) is adopted as written; nothing here re-scores it.
- **Pile-up day:** lots > 20 **and** > 3x the setup's median lots per traded day. Live 10-23..11-27 that flags 84 of 1,682
  setup-days (5.0%), 28% of lots, −1,276R; 11-25 alone is −997R of it. Those days lose −0.251R a lot vs −0.148R on the
  rest. (A broader "> 20 OR > 3x" cut flags 321 days / 67% of lots / −2,454R of −3,183R; it catches normal days of busy
  setups, so it is not used.)
- **Habit vs outcome:** the pile-up habit repeats (39% next period after one, vs 14% without); whether a pile-up day
  wins or loses follows the market day. So the habit counts through exposure (a capped score), symmetric for wins and
  losses; a separate pile-up "verdict" would mostly score market noise.

**Proposed columns** (per setup, all accounts merged, identical signals once, LR8 R after costs):
1. `#` rank on **C10**: first 10 lots per setup-day by entry time, avg R x n/(n+20). PILEUP-1130's only method never
   worse than per-lot R; live, its next-week top 10 lost −0.12R a lot vs −0.19 per-lot. It is also, by construction,
   "the same governing limit for every setup", whatever account rules the lots were taken under.
2. Avg R as traded (all lots) and Total R.
3. Pile-up days (n) and **pile-up lot share**; **"piles up" tag** at ≥ 2 pile-up days or share ≥ 50%.
4. **Flaw score** = signed R on pile-up days; **R without pile-up days**.
5. Avg R w/o best day + `1 day` tag (≥ 50%), Avg R w/o top 2 days (owner 10-25, WW-CLUSTER).
6. **Regime tag** + the rule-change note for the window (owner 11-02): `U1` when every lot is under the uniform rules,
   else `mixed` with the dates.
7. ARENA additions: **R per setup-day**, **R under a −2R latch** (journal-computed; what a Primary would have booked),
   lots/week, active / traded / benched sessions, day t.

Preview, top 20 by live total R since start (`out/board_preview_top20.csv`, PILEUP-1130 day rule):
- **20 of 20 carry the `1 day` tag**; 7 of 20 get the "piles up" tag; 6 are ≤ 0R without pile-up days; 10 are > 0 w/o
  their best day; only **11 of 20 stay in the top 20 on C10** (of setups with ≥ 20 lots); the −2R-latch column is higher
  than the raw total for 5; the median record spans 5 rule regimes.
- GEN-261022-05: +99.3R raw, flaw score +121.1R on 1 pile-up day, −21.8R on the rest, C10 rank 51.
  L3-gap-slope-fromopen-FD: +33.4R raw, +67.3R on 6 pile-up days, −33.9R on the rest, C10 rank 36, +42.0R under the
  latch. GEN-261023-06: +23.9R, no pile-up day, C10 rank 1. GEN-261020-10: +11.0R raw, flaw −45.3R, C10 rank 2.

**Regime-clean view:** a toggle that counts only lots dated on/after the switch session in an account running the
uniform rules (and drops benched sessions). Rows show "provisional" until ≥ 15 active days and ≥ 30 clean trades. The
all-history view (C10-ranked, regime-tagged) stays the default until 12-31. Reporting only (RESEARCH_RULES 15): a code
change to `mcf/report/scorecard.py` `leaderboard()` and `docs/live/index.html`, not part of this PR.

**A uniform 10-lot daily cap as a TRADING rule** (PILEUP-1130 cap effect): it makes records comparable but is not a
remedy. R per lot −0.180 → −0.161 live and −0.090 → −0.095 on the bench; 58 setups better, 61 worse; 45% of live lots
kept. ARENA's own what-if agrees (cap 10: 54% of lots removed, 94 setups lose > 20% of reps). Because C10 already gives
every setup the same 10-lot view on the board, ARENA proposes **no trading cap**: the board gets the comparability,
the setups keep their reps (playing-time rule).

## 5. Path to live (gate from leaderboard to a future live Primary)
Bars fixed now, before any data under the new rules (from VPRIMARY-1130 Part 4 and C3-BAR2):
1. **Contender (leaderboard, regime-clean only):** ≥ 15 active days and ≥ 60 trades under U1; avg R > 0 after costs;
   avg R w/o best day > 0; best-day share < 50% (no `1 day`); C10 score > 0; R w/o pile-up days > 0; R under −2R latch > 0; shrunk avg
   > 0; day t ≥ 1.5; FOOTRACE-EXIT not triggered.
2. **Virtual Primary book** (nightly scorecard, frozen Friday lists of contenders): 4 consecutive frozen weeks with
   R/day > 0 and w/o best day > 0, best-day share < 50%, ≥ 3 of 4 green weeks, ≥ 95th percentile of its random-N control.
3. **Real rehearsal** at full Primary size and Primary rules (−2R latch, −20R halt, cap 30) in one paper account
   switched for it (owner exception to "promotion = move" if the setups also keep testing), ≥ 15 sessions: R/day > 0,
   w/o best day > 0, ≥ 3/4 green weeks, max drawdown < 20R, ≤ 1 halt, live minus VP-book replay within ±0.03R per lot.
4. **Live funds:** the rehearsal bar held for 20 sessions; each member's 2-year bench positive on CHECK and T2 with
   LIVE-L costs; the locked block scored once at the rule-18 bar; the owner's yes. 1-3 accounts, a few non-conflicting
   setups each (owner idea) only if a member passes step 1 alone (SOLO-1130: 0 of 29 viable today).
Today 0 setups pass step 1 (VPRIMARY: 0 of 152 have w/o best day > 0 without a `1 day` tag). The first regime-clean
contenders can be judged 15 sessions after the switch: **12-19** if the switch is 12-01, **12-29** if it is 12-07
(12-25 closed). Step 2 needs 4 more frozen weeks, so a rehearsal cannot start before late January.

## 6. Prepared drafts (`draft/`, NOT applied)
- `apply_draft.py`: applies A1 / A2 / A3 (+ the map) to a checkout and checks every account's enabled set.
- `config_A1.diff` (rules + map), `config_A2.diff`, `config_A3.diff` (rules only; the map is the same).
- `ASSIGNMENTS_NOTE.md`, `LEDGER_DRAFT.jsonl` (4 lines with `<EFFECTIVE>` / `<DATE>` / owner-approval placeholders), `TESTS.md`.
- **Dry run of A1** in a throwaway detached worktree (deleted, never committed):
  - The apply step passed its enabled-set check.
  - `python -m mcf.report.assignments` ran clean (27 changes).
  - `pytest -q`: **76 failed / 1000 passed**, against a baseline of **1 failed / 1075 passed**. The one baseline failure
    is a timing test that fails in both runs, so **75 failures come from the change**.
- About half of the 75 are execution tests that use default.yaml (= Primary) as their fixture. The cleaner
  implementation keeps default.yaml neutral and adds a `config/account_primary.yaml` overlay (a one-line loader
  change); see `draft/TESTS.md`.
- **Timing:** applying needs those test and reporting updates plus a merge outside 09:30-16:00. Primary's part is an epoch
  change (C3-EPOCH). Recommended: build the code during the week and apply at the **12-04 Friday-after-close** window.

## Self-check
- What-ifs only remove lots; they cannot add lots a rule would have let through, and slot / brake interactions are
  not modelled. The latch what-if is exact for a closed-R latch; the cap what-if keeps the first N lots by entry time.
- 11-25 is the best day of every latch what-if (79-101% of ΔR). Outside it the latch gains are small (+51R in 8 sessions
  for −2R) or negative (−4R).
- The map uses correlations on 6-17 shared days: noisy. It is a soft grouping, never a cap.
- Lots/week of moved setups were measured in their old homes.
- No tuning after seeing results; one map pass, no alternatives scored.

*Educational only — not financial advice.*
