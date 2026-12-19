Educational only — not financial advice.

# BD&I Saturday deep run 2026-12-19 (week 2026-12-14..12-18)

Reporting / research only: no setup, exit, risk or config change; no orders; Alpaca not called (journals + status.json
from the data branches); locked block 2024-11-01..2025-02-28 never read. Data source for every week number: **Live**
(paper journals run 1, R after costs on the LR8 basis; $ = Alpaca `alpaca_day_pl` from each branch's status.json).

**Rule / config changes inside the window (ledger, effective dates):** 12-14 Friday review 12-11 (FOOTRACE-EXIT: 2 arena
setups to the Graveyard, 1 from H, 1 from G); 12-15 ROT-B6 rotation, GENMOVE-1214 (2 Gen candidates -> Testing C),
GEN-BATCH-10 (10 GEN picks into A 4 / F 4 / C 2), OPS-POLL-A1214 shadow scan cut; 12-17 ST1-REVIVE (Graveyard -> G),
WBDEPLOY-1216 (5 Workbench copies into A, C, D (2), F). So every account's book changed mid-week; the
pre/post ROT-B6 split (before / from 12-15) is in out/scorecard.csv. Next changes: 12-21 FRIDAY-1218, ROT-B7, ORIGVAR-1218.

## 1. Discover (task 1)
discover.yml run 50505554980 (workflow_dispatch by catch-up 15:33:57Z; cron missed): **completed / success at 16:04Z**
(30 min, like the 12-12 run). Mining: 2,296 rules tried, 287 passed training, 98 replicated -> state/discovery. Bar
cache: restored + refreshed, "lab cache: 1226 symbols, 131 sessions 2026-06-15..2026-12-18 (locked block excluded)".
Backlog re-test: 400 runnable entries, 66 scored, 334 skipped (333 have no lab module; 1 mask error `KeyError: 'rsis_3'`
on `rw-vf2_rsis3_fast10` — a code gap, not a data fault). Published mcf-data e534c5e847 "discovery + backlog 2026-12-19".

## 2. Week scorecard (task 4) — Testing H first
Context check: the brief's "Testing A–H ≈ +74.0R (+$603, 1,996 trades) vs last week +14.9R" **verified from the
journals**: A–H +74.0R trade R, 1,996 trades, Alpaca +$602.8. A–H by day: +23.0 / **+116.0** / −10.6 / −31.8 / −22.2;
**without the best day (12-15) the week is −41.6R** ("1 day" tag: 12-15 = 156% of the week). Three red days to close.

| Account | Trades | R (trade) | Alpaca $ | avg R | avg w/o best day | day t | green days | pre / from ROT-B6 |
|---|---|---|---|---|---|---|---|---|
| **Testing H** | 201 | **−11.5** | −79.6 | −0.057 | −0.124 | −0.59 | 2 / 5 | +6.9 / −18.3 |
| Testing G | 195 | +20.8 | +191.7 | +0.107 | −0.081 (1 day: 12-16 = 145%) | +0.56 | 2 | −2.3 / +23.1 |
| Testing A | 270 | −2.7 | −104.5 | −0.010 | −0.182 | −0.06 | 2 | +2.6 / −5.3 |
| Testing B | 337 | +3.1 | +88.9 | +0.009 | −0.041 (1 day) | +0.13 | 2 | −5.9 / +9.0 |
| Testing C | 268 | −16.8 | −111.0 | −0.063 | −0.173 | −0.53 | 1 | −0.2 / −16.6 |
| Testing D | 228 | +23.0 | +57.6 | +0.101 | **+0.027** | +1.17 | 3 | +5.5 / +17.6 |
| Testing E | 272 | **+53.6** | **+525.6** | +0.197 | **+0.093** | +1.06 | 3 | +0.7 / +52.8 |
| Testing F | 225 | +4.5 | +34.1 | +0.020 | −0.128 (1 day) | +0.11 | 2 | +15.7 / −11.2 |
| Setup Generator | 486 | −19.7 | +133.0 | −0.041 | −0.095 | −0.38 | 3 | −32.3 / +12.6 |

**Testing H daily:** +6.9, +6.8, −7.7, −5.1, −12.3. c3score line (12-18): median day +0.44R (10 sessions), green 45% (20),
worst −42.3R and 4 days ≤ −10R (20), week −11.5R, w/o best day −18.3R, dashboard −11.5R vs account −0.5R (week).
H setups (week): best GEN-261029-07 UpWick LATE short +4.8R (20 tr, w/o best +0.155), RW5-heat30 +2.6R (37);
worst ULT-05-withgap-cont-long −6.7R (46), GEN-261028-05 −6.4R (15), L3-gap-slope-fromopen-FD −6.2R (33; latched 12-18).
Only D and E were positive without their best day. Week's top single setups elsewhere: Testing E GEN-261205-04
VolRatio LAM short +27.4R (47 tr, w/o best +0.87), Testing B GEN-261022-05 +18.1R (41, w/o best +0.40).
All c3score lines: out/c3score_lines.txt; the c3score account-R column uses the module's
0.25% basis (display only).

## 3. Weekly give-back review (task 5)
Method (unchanged since 1128): runner per-poll mark-to-market (closed + open, after costs) peak vs close per account-day;
attribution to open winners stopped, open losers, entries after the peak, same-symbol twins, last-hour tail.
Files: out/giveback_week.csv, out/giveback_setups.csv, out/caps_week.csv.

- **Two-thirds of the "give-back" is not give-back.** 245R of the 372R peak-minus-close sits on 28 account-days whose
  peak was small (< +5R, mostly set before 11:00); 24 of the 28 closed red. Entries after that tiny early peak lost
  −131R. That is losing days, not gains handed back. **Testing H had no +5R day at all**: its 27.1R "give-back" is
  12-16..12-18 (peaks +1.4 / +3.0 / +1.5R before 10:50, closes −7.7 / −5.1 / −12.3R; after-peak entries −14.7R).
- **Real give-back (peak ≥ +5R): 17 account-days, 127R.** 13 of the 17 peaked after 15:00 and kept most of it
  (A 12-15 +32.0 -> +31.4; E 12-15 / 12-18 closed above the last poll). The real hand-backs were open winners stopped in
  the last hour or after midday: Setup Generator 12-14 (+7.2 at 10:28 -> −32.3, after-peak entries −31.8R),
  12-16 (+37.1 -> +16.3), 12-17 (+26.8 -> +9.5), 12-18 (+28.1 -> +13.2); Testing G 12-16 (+43.1 -> +30.2);
  B 12-17 (+22.0 -> +11.9); C 12-17 (+26.5 -> +16.2). Open winners lost: Gen −51.2R, B −25.9R, C −14.0R, G −11.4R.
- **Twins:** the twin-exposure cap ("twin held") blocked **0** signals in any account (as in every week since 12-05);
  same-symbol same-side entries within 3 min by different setups: 11 lots, tail −0.9R. Not a give-back source.
- **Per-setup −2R stop (corrected what-if of blocked signals, mcf.report.c3score; positive = the stop cost R):**
  this week **+142.8R** (closed trigger −22.5R saved, open trigger +165.3R cost; biggest: Testing A GEN-261026-07 12-14
  and Testing H ULT-05 12-16, raw +106 / +80R). But the week before it **saved 220R**, so since the open trigger went
  live (12-03..12-18): closed +6.3R, open −20.9R, **net −14.6R = slightly helped**, noisy (latch_weeks_out.txt).
  Testing H: closed −28.8 / open +28.3 over the three weeks. Keep; no change proposed (owner ARENA choice).
- **Burst brake:** Testing E 176 blocked signals, corrected **−50.4R saved**; Testing A 23, +9.8R cost; net +40.6R saved.
  Lot cap 19 signals, +2.1R (noise).

### Proposals: 2 tested, 0 pass -> no change proposed
Pre-registered before scoring (giveback/PLAN.md, commit b6c59555be). No new remedy family: giveback_1119 (3,836 configs,
0 pass), GENTRAIL, SCP/SCB, TRAIL-LATCH, BTB already cover exits, locks, breakevens and trails. Rule-26 items (daily trade
caps, cross-setup entry caps, earlier exits on gap-down short fades, day-type switches; burst / lot caps beyond
BRAKE-BURST = PROT-23, prior result P8 daily caps −50..−100% of R, research/consultant_p3/RESULTS.md) not proposed.
The two closest prior misses were re-scored **forward, unchanged, on sessions their original tests never saw**:

| Candidate | Window | Result | Bar | Verdict |
|---|---|---|---|---|
| TRAIL-LATCH P1a (setup stops new entries after closed R peaked ≥ +3R and fell 2R) | 12-07..12-18 (10 sessions) | fired 2 setup-days, 16 lots (0.3%); **−11.8R**, w/o best day −7.4R, random mean −9.2R (pct 0.28), better 0 / worse 2 (worst RW7-gapdn-bounce-early −7.4R) | > 0 both halves, w/o best > 0, ≥ 70th pct | **FAIL** |
| BTB-3 book-turn breakeven (side curve ≥ +3R then ≤ 50% -> breakeven on open winners ≥ +0.25R) | 12-14..12-18 (5 sessions) | 29 triggers, 185 lots; **−23.4R**, w/o best day −26.2R, random-time pct 4, winners cut 33 (18%, −34.7R) vs saves 19 (+11.6R), better 4 / worse 16 | > 0, w/o best > 0, ≥ 90th pct, cuts ≤ 5% | **FAIL** |

Lineages now: TRAIL-LATCH 3 configs, BTB 3 configs — both closed (backlog notes updated). Reading: this week, as every
week since 11-19, the winners that came back were the same winners that would have run further; locking or
breakeven-ing them costs more than it saves. GB-NOEXIT / GB-NOLOCK stand.

## 4. Rule-18 rework round (task 2) — GUFAIL2
See rework/PREREG.md (commit 2c0fb0b57e, before scoring) and rework/rework_out.txt.
Chosen: GUFAIL (gap-up session, index fails below its 09:50 level, short gapped-up names below open and VWAP) — the only
recent failure with a relative edge in both halves. 28 configs (D 0.2/0.3/0.5 x F −0.5/−1.0 x window x geometry
holdtr/t1s1, + each condition removed), 2-year screen (E2 panel), costs in, locked block not read; lineage N 29, day-t
bar 2.595. Parity: C11 = the frozen rule reproduces GUFAIL-1214 exactly (n 4,815, +0.008, t −3.05).
- **Selection (TRAIN avg w/o top-2 days):** only C23 (D 0.5, F −1.0, 10:30–14:00, holdtr) was > 0 on TRAIN (+0.010).
  Plateau 0 of 4 neighbours > 0 -> **no plateau**. VALID (read once): n 392, avg −0.064, w/o top-2 −0.551, day t −1.79.
  Full: n 1,194 on 32 sessions, avg +0.106 but **day t −2.75**, w/o top-2 −0.021, positive months 37%. **FAIL**, not a near-miss.
- **Finalists (n >= 100, avg > 0, w/o best day > 0, best-day share < 50%): 4** — C08, C16, C23, C24 (avg +0.061..+0.106,
  w/o best day +0.004..+0.039). Every one has VALID avg < 0, w/o top-2 days < 0 and day t <= −2.75: the per-trade average
  comes from a few crash sessions with hundreds of trades; the average session loses.
- **What the rework learned:** the relative edge is real and stable — excess over random same-minute shorts is > 0 on
  VALID in all 28 configs (+0.012..+0.281) — but the absolute R is the index's direction (up-close sessions lose −0.01..−0.78
  per trade in 27 of 28 configs; C17 +0.069). Removing the stock gap or fromOpen condition makes it worse (−0.117 / −0.079), so the
  stock conditions carry the relative edge. A pair (long-short) construction would be the only way to keep it, and MCF
  does not run paired books: lineage closed (29 configs), backlog note updated, no arena suggestion, no forward shadow.
- **Process note:** the scoring script crashed after writing all 28 configs' numbers (a column named `drop`); the
  pre-registered selection was applied to the saved numbers by rework/select_fin.py (nothing re-scored) and the bug is
  fixed in gufail2_bt.py. A first run also stopped on a wrong ETB file path before any result (path fixed, same file). A run with 3 loader
  workers hit the machine's memory limit (the kernel killed a process; the weekly replay refresh was running beside it)
  and was restarted with 1 worker.
- **Configs tried 28, finalists 4, passed 0.**

## 5. Light scan (task 3)
Two web searches (intraday late-day momentum / reversal papers; quad-witching + rebalance studies), read-only.
1 new backlog idea: **scout-1219-idxadd-post-effective-fade-short** (IDXADD2; mechanism: one-off index-fund demand on the
inclusion effective date, then price-pressure reversal — the other side of IDXADD1; rare, ~20-40 events/yr, likely
forward-shadow only; status idea, 0 configs). Not added (duplicates by mechanism): last-30-min reversal of intraday losers
(EODREV1 lineage), market first-half-hour -> last-half-hour momentum, witching next-morning reversal (at the open, before
the 09:50 anchor). Sources: https://www3.nd.edu/~zda/EOD.pdf ; https://www3.nd.edu/~zda/intramom.pdf ;
https://www.home.saxo/en-gb/content/articles/options/the-years-biggest-options-expiry-is-on-18-december-what-expires-what-usually-happens-and-what-to-watch-17122026 ;
https://rpc.cfainstitute.org/research/financial-analysts-journal/1987/program-trading-and-expiration-day-effects

## 6. Plan for next week (12-21..12-24/26; holiday-shortened)
- **Mon 12-21 (changes take effect, nothing new from BD&I):** FRIDAY-1218 (FOOTRACE-EXIT 8 to the Graveyard, RETIRE-R3
  6), ROT-B7 (6 more to the Graveyard, 26 tagged rare -> shadow lane), ORIGVAR-1218 C5-NMW-S-short into Testing C
  (labelled "debatable / derived from NM1-cwt09-g10-vwaploss-short"; first-day check only: fills, latch, errors; no
  verdict before 15 active days / 30 trades). ~25 open seats: fill only from the queue (WB passes, admission-rule
  items), never pad. Ops: dispatch the trade run by ~09:15 ET (09:49-09:50 dispatch on 12-17/12-18 missed the 09:50 bar).
- **Holiday week:** 12-24 half day (13:00 close) and 12-25 closed — treat 12-24 as a reduced session in every per-day
  stat; one-big-day checks will be noisier on a 3.5-session week.
- **Factory study week-1 build steps (research/factory_1218/design/FACTORY.md "Week 1", measurement / display only):**
  (1) F11 re-estimate τ by epoch on all setups with any live trade, SE-weighted, separate rare-lane prior
  (research/src_value/score.py); (2) F12 trial-count / design-date logging (GEN, Workbench, backlog fields);
  (3) F13 shadow days scored with the −2R stop and burst brake applied (mcf/research/shadow_calib.py); (4) FPS-1 page
  (research/factory/fps.py -> docs/live/factory.json, own page, weight 0) **only after F11**; (5) Thompson order as a
  **dry run** beside footrace.json (listed as week 2 in the plan, owner-gated; build the dry-run harness only).
  Order: F11 -> F12 -> F13 -> FPS-1 -> Thompson dry run. None changes trading.
- **BD&I research next week:** GUFAIL2 follow-up only if it was a near-miss (see section 4); IDXADD2 event list shares
  the IDXADD1 build (S&P DJI releases); the `rsis_3` lab-module KeyError in the backlog re-test goes to housekeeping.
- **Scorecard watch:** Testing H w/o best day is negative for 2 weeks running (−0.124 this week); D and E were the
  only accounts positive without their best day. No action (no human-in-the-loop on losing days); report only.

Configs this run: give-back 2 (forward checks, no tuning) + rework 28 = 30. Educational only — not financial advice.
