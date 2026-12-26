Educational only — not financial advice.

# BD&I Saturday deep run 2026-12-26 (week 2026-12-21..12-24; 12-24 half day, 12-25 holiday)

Research and reporting only. No setup, exit, risk or config change, no orders, Alpaca not called (journals and
status.json read from the data branches). The locked block 2024-11-01..2025-02-28 was never read. Week numbers are
**Live** (paper journals run 1, R after costs on the LR8 basis); $ = Alpaca `alpaca_day_pl` from each branch's status.json.

**Rule and config changes in or near the window:** ARENA 12-02, HALT-SCALE 12-03 (A–H have no −20R halt; the per-setup
stop counts open R; 2.5R × setups backstop). Every account's lineup changed on **12-21**: FRIDAY-1218 (8 to the Graveyard,
6 retired), ROT-B7, ORIGVAR-1218 (C5-NMW-S-short into C), GEN-WEEKLY-1220 (G 3, D 1, B 1) and GEN-FILL-1221 (G 3, D 2,
B 2, C 2). So this week is the first week of a new lineup. With 3.5 sessions, the one-big-day checks are noisier than usual.

## 1. Discover workflow (task 1)
The discover.yml run 51968830153 (workflow_dispatch at 15:33Z; GitHub dropped the cron) **completed with success at
15:58:52Z** (25 min).
- **Mining:** 2,294 rules tried, 407 passed training, 154 replicated, written to state/discovery (last week: 98 replicated).
- **Bar cache:** restored and refreshed: "lab cache: 1226 symbols, 135 sessions 2026-06-15..2026-12-24 (locked block
  excluded)". 12-24 is now in the cache.
- **Backlog re-test finished:** 400 runnable entries, 66 scored, 334 skipped. Of the skips, 333 have no lab module.
  The other one is the same `KeyError: 'rsis_3'` on `rw-vf2_rsis3_fast10`, still open from 12-19 (housekeeping).
- **Published:** mcf-data b119632da6, "discovery + backlog 2026-12-26".

## 2. Week scorecard (task 4): Primary candidates first
**Primary candidates (group of 10, docs/live/primary_candidates.json, picked the night before each session):**
**−7.5R on 16 trades** (avg −0.469). 3 setups traded on 3 sessions, 0 green; w/o best day −6.4R.
Since ARENA the group stands at +47.9R on 468 trades (avg +0.102, w/o best day +0.034, "1 day": 12-10 = 73%).
The top-ranked members barely traded this week (GEN-261023-06 0, GEN-261020-10 0).

**Testing (all) = A–H + Setup Generator:** **−48.8R on 924 trades** (avg −0.053, w/o best day −0.129), Alpaca **+$6**,
1 green day of 4, day t −0.82.
- By day: −4.5 / −44.1 / **+36.9** / −37.2.
- A–H alone: −26.5R on 797 trades, +$145.
- Last week's A–H was +74.0R.

| Account | Trades | R (trade) | Alpaca $ | avg R | avg w/o best day | day t | green days | 12-21..23 / 12-24 half day |
|---|---|---|---|---|---|---|---|---|
| Testing H | 116 | **−27.0** | −107.3 | −0.233 | −0.266 | −6.37 | 0 / 4 | −18.1 / −9.0 |
| Testing G | 123 | +14.7 | +135.4 | +0.120 | −0.158 (1 day: 12-23 = 195%) | +0.43 | 1 | +17.3 / −2.6 |
| Testing A | 33 | −2.7 | −7.9 | −0.081 | −0.196 | −0.51 | 1 | −2.3 / −0.4 |
| Testing B | 138 | **+27.2** | **+270.8** | +0.197 | −0.103 (1 day: 12-23 = 127%) | +0.70 | 3 | +38.0 / −10.8 |
| Testing C | 63 | −6.0 | −37.0 | −0.095 | −0.193 | −1.29 | 2 | −1.8 / −4.1 |
| Testing D | 154 | +1.7 | +45.9 | +0.011 | −0.098 (1 day) | +0.11 | 1 | +4.5 / −2.8 |
| Testing E | 62 | −3.2 | +26.3 | −0.052 | −0.119 | −0.49 | 2 | −3.2 / 0.0 |
| Testing F | 108 | **−31.2** | −181.0 | −0.289 | −0.344 | −2.14 | 1 | −33.0 / +1.8 |
| Setup Generator | 127 | −22.3 | −138.9 | −0.176 | −0.184 | −2.39 | 0 | −13.0 / −9.3 |

**What drove the week: shorts lost, longs won.**
- Shorts: −81.6R on 399 trades. Longs: +32.8R on 525.
- 12-23 was the up day: longs +63.2R that day. The winners were GEN-261220-03 UpWick PM long in G (+20.5R, new
  12-21) and GEN-261029-01-WB1 in B (+19.0R, but its w/o best day is −0.415).
- **The gap-down short-fade family (10 setups, 180 trades) made −52.8R. The other 744 trades made +4.0R.**
- **Testing H daily:** −3.9 / −7.2 / −7.0 / −9.0. H setups: L3-gap-slope-fromopen-FD −11.9R (18 trades),
  GEN-261029-05 BearDiv long −6.2R (6), RW5-heat30 −6.0R (27), RW3-gapdn −3.6R (29), ULT-05 −2.0R (29).
- Testing H's avg w/o best day has now been negative for 3 weeks running. That goes in the report only: no
  human-in-the-loop on losing days. Files: out/scorecard.csv, out/per_setup.csv, out/week_out.txt.

## 3. Weekly give-back review (task 5)
Method unchanged since 11-28 (week.py): the runner's per-poll mark-to-market (closed + open, after costs), intraday peak vs
close per account-day, with the drop attributed to open winners stopped, open losers, entries after the peak, same-symbol
twins and the last-hour tail. Files: out/giveback_week.csv, out/giveback_setups.csv, out/caps_week.csv.

**Most of the "give-back" was days that were never up.** 206R of peak-minus-close in total.
- 146R of it sits on 28 account-days whose peak was under +5R; 21 of those 28 closed red. Those are losing days, not
  gains handed back.
- **Real give-back (peak ≥ +5R) was 8 account-days and 60R.** Four of them held: G 12-23 (+23.5 → +28.6), B 12-23
  (+38.8 → +34.4), D 12-21 (+12.6 → +11.8), B 12-21 (+6.4 → +2.5).
- **The three real hand-backs were all on 12-22, and all from gap-down short fades caught by the afternoon rally:**
  - **Testing H**: +8.5R at 15:20 → −7.2R. Open winners lost 14.8R. RW3 / RW5 / L3 were held into the 15:56 flatten
    (last-hour tail −9.0R).
  - **Testing F**: +8.4R at 12:30 → −14.3R. RW7-gapdn-bounce-early-short-FD made 35 trades, −13.1R; its open winners
    lost 14.2R.
  - **Testing C**: +9.4R at 12:30 → +0.8R. Entries after the peak lost 6.9R.
- Across the week, gap-down-fade setups account for −42.0R of open winners lost (non-fade setups −43.0R).
- **Twins:** the twin-exposure cap blocked **0** signals again (every week since 12-05). Same-symbol same-side entries
  within 3 minutes: 8 lots, tail −6.5R (Testing H −5.5R). Not a main source.
- **Per-setup −2R stop (corrected what-if, mcf.report.c3score; negative = the stop saved R): it saved 17.9R this week**
  (closed trigger −3.0R, open trigger −14.9R).
  - Almost all of it was Testing F, RW7-gapdn-bounce-early-short-FD: 12-21..12-23, 74 blocked signals, −20.4R saved.
  - Since the open trigger went live (12-03..12-24): closed +3.3R, open −35.8R, **net 32.5R saved**. It helped; keep
    it (giveback/latch_weeks_out.txt).
- **Burst brake:** 11 blocks, +0.7R. **Lot cap:** 5 blocks in H, −1.8R. Noise.

### Proposals: 2 checks tested, 0 proposed
Every lever that would have cut this week's hand-back is on the rule-26 Stop list:
- earlier exits on gap-down short fades (STOP2, 2026-11-18);
- day-type switches and live per-setup filters from short samples;
- day-level locks and exits: GB-NOLOCK / GB-NOEXIT, giveback_1119 3,836 configs, 0 pass (research/giveback_1119/REPORT.md);
- TRAIL-LATCH and BTB lineages, closed 12-19.

So none is proposed. Two checks were scored on the live record instead:

| Check | Window | Result | Verdict |
|---|---|---|---|
| **T1 whole-book clock exit at 15:20** (12:45 on the half day) = close − curve at 15:20, 9 accounts | 12-07..12-24, 126 account-days | Would have saved **25.2R this week** but cost **33.6R the week before**: net **−5.1R** over 3 weeks; the late tail is positive on 57 of 126 days. Gen −34.3R, E +27.8R, A +12.9R, B +13.3R. | **No.** It cuts winners (A / E 12-15 +14R each, G 12-23 +8.7R) as often as it saves; it matches the giveback_1119 O4 clock-exit FAIL. giveback/late_tail_out.txt |
| **T2 per-setup −2R stop counting open R** (already live, owner ARENA choice) | 12-03..12-24 | net 32.5R saved (this week 17.9R) | **Keep as is.** It is the one rule that already cuts gap-down-fade give-back without an exit change. |

**Reading:** this week's hand-back is one family (gap-down short fades) on one rally afternoon (12-22), in a holiday week
with a rising tape. The tools allowed to act on it already fired: the −2R stop saved 20R on RW7 alone. Arena
verdicts on these setups come from FOOTRACE-EXIT / RETIRE-R3 at the Friday review (≥ 15 active days / 30 trades), not
from one week.

## 4. Rule-18 rework round (task 2)
Pre-registered in rework/PREREG.md (sha256 in PREREG.sha256, pushed in commit 86457b6fa0 before any scoring). Script
rework/rework_bt.py; output rework/rework_out.txt and rework/rework_configs.csv. Engine: **2-year screen** (lab frames +
daily bars, gates.lab_trades, t1s1 long, flat 15:55, production + time-of-day costs). Locked block not read.
Parity check: the breakaway-day count reproduces BRKGAP1 exactly (brk2 5,835, ctl2 24,247 symbol-days).

**Why these two:** both parents had a positive same-day random entry above their own entry ("good day selection, bad
timing"). One change each: an **afternoon-acceptance entry**, the first bar in a window whose close is above VWAP and
above the open (A 12:00-13:25, B 13:30-15:00). C3-WB: neither parent is live; no -FD copies.

| Config | n | avg R | w/o best day | w/o top 2 | day t (bar) | best-day share | TRAIN / VALID / LATE | control | verdict |
|---|---|---|---|---|---|---|---|---|---|
| BRKGAP2 g2 A | 3,115 | −0.048 | −0.077 | −0.087 | −2.56 (1.835) | – | +0.024 / −0.097 / −0.152 | −0.056 | fail |
| BRKGAP2 g2 B | 3,048 | −0.104 | −0.116 | −0.126 | −2.52 | – | −0.156 / −0.027 / −0.247 | −0.064 | fail ("really bad": ≤ −0.05, t ≤ −2) |
| BRKGAP2 g4 A | 1,344 | −0.020 | −0.069 | −0.083 | −1.69 | – | +0.074 / −0.090 / −0.134 | −0.093 | fail |
| BRKGAP2 g4 B | 1,313 | −0.131 | −0.139 | −0.148 | −1.77 | – | −0.210 / −0.034 / −0.289 | −0.081 | fail |
| PEAD-D2 X4 A | 801 | −0.025 | −0.035 | −0.045 | −0.24 (2.067) | – | +0.097 / −0.118 / −0.205 | −0.007 | fail |
| PEAD-D2 X4 B | 807 | −0.045 | −0.060 | −0.066 | −0.57 | – | +0.004 / −0.071 / −0.168 | −0.052 | fail |
| **PEAD-D2 X8 A** | 375 | **+0.061** | **+0.050** | +0.039 | +0.76 | 21% | +0.157 / +0.002 / −0.183 (n 38) | −0.007 | **near-miss** (fails t and random pct) |
| PEAD-D2 X8 B | 395 | −0.028 | −0.036 | −0.044 | −0.70 | – | +0.023 / −0.029 / −0.300 | −0.052 | fail |

**Configs tried: 8. Finalists: 1 (PEAD-D2 X8 A, n ≥ 100 with avg, w/o best day and w/o top 2 all > 0 and best day < 50%). Passed: 0.**

- **BRKGAP lineage closed** (8 configs). Afternoon entries are worse than the parent's first-hour-high break.
- **PEAD-D2 X8 A is a near-miss, not a candidate:**
  - day t +0.76 against a bar of 2.07;
  - VALID is flat (+0.002) and LATE is −0.183 (n 38);
  - it is long beta (up days +0.262, down −0.068).
  - The parent is not live or top-10, so the testing-admission rule does not apply.
  - Backlog note only (mh-1209-earn-s4, lineage 14). A further round needs a new ingredient (for example surprise
    size), not another timing grid.
- **Process lesson (important):** the same-symbol-day random baseline in this harness, inherited from SCOUT-1224 and
  the 12-09 swarm, is look-ahead biased. The day set is conditioned on the rule firing later in the day, so a random
  earlier bar captures the move that made the rule fire. In every config the random mean (+0.06..+0.20) beats the rule
  by about the same margin. So "random beats the entry" was not clean evidence of bad timing, and that weakens the
  premise of both reworks. New backlog ideas now specify a non-look-ahead baseline (random bar at or after the
  earliest entry time).

## 5. Light scan (task 3)
Three web searches (read-only): intraday peer / sector spillover; opening-drive continuation; short-interest covering on up
days. Two ideas added to research/backlog.jsonl as status `idea` (0 configs):
- **scout-1226-crowdsq1-crowded-short-gapup-cover-long** (COVERAGE gap-up / up-day long): crowded-short names
  (top-decile short interest % float or 20-day FINRA short-volume ratio) that gap up ≥ 2% and hold above VWAP and the
  open after 10:30.
  - Mechanism: forced covering through the session.
  - Needs a point-in-time short-interest data check first.
  - Distinct from SQZR2 (day-2 fade short) and LD3.
- **scout-1226-peerspill2-intraday-only-peer-momentum** (sector moves, both sides): rework idea for
  mh-1121-peer-cluster-laggard (16 configs, parked).
  - Peer moves are measured from the 09:50 anchor only, excluding the overnight gap. Wang (JFE) finds that intraday
    peer returns continue into linked firms while overnight peer returns reverse.
- **Not added (duplicates by mechanism):**
  - opening-drive continuation for single stocks: the literature says it reverses in the cross-section; the
    index-level version is already covered (ix-oe, EODREV1);
  - first-30-minute option flow (guild-1111-optflow-call-share, parked).

Sources:
- https://www3.nd.edu/~zda/etf.pdf
- https://www.cambridge.org/core/product/EB6BE5A096753108881E1514E54035DF/core-reader
- https://www3.nd.edu/~zda/intramom.pdf
- https://www3.nd.edu/~zda/EOD.pdf
- https://www.nber.org/papers/w21166.pdf
- https://www.spglobal.com/marketintelligence/en/mi/research-analysis/high-short-interest-us-equities-generate-alpha-amid-selloff.html

## 6. Plan for next week (12-28..12-31, 1-1 holiday; 12-31 is a full session)
- **Factory week-1 build continues (measurement / display only, from research/factory_1218):**
  F11 τ re-estimate → F12 trial-count logging → F13 shadow days with the −2R stop and burst brake → FPS-1 page →
  Thompson dry run. None of these changes trading.
- **Fix the harness baseline:** add a non-look-ahead random baseline (random bar at or after the rule's earliest entry
  time on the same symbol-days) to the scout / rework harness. Re-read BRKGAP1 / EC-DAY2 / the swarm picks with it
  (report only; nothing re-scored as a pass).
- **Data check for CROWDSQ1:** is there point-in-time short interest / FINRA short volume for the 2-year window
  (mcf-data-borrow branch, FINRA files)? Score it only if yes (≤ 4 configs, pre-registered).
- **Housekeeping:** the `rsis_3` KeyError in the backlog re-test is open for the second week; route it to housekeeping.
  The discover cron was dropped again; the 15:33Z catch-up dispatch worked.
- **Scorecard watch (report only):** Testing H has been negative w/o its best day for 3 weeks, and the gap-down
  short-fade family made −52.8R this week. The Friday 01-01 review cannot run on the holiday, so FOOTRACE-EXIT /
  RETIRE-R3 run at the next Friday-after-close window, per the rules.

Configs this run: rework 8 + give-back checks 2 (no tuning) = **10**. Educational only — not financial advice.
