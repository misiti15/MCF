Educational only — not financial advice

# GEN05-1120 — why 11-20 worked for `GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short`

Owner request 12-08. Pre-registration: PREREG.md (pushed before any engine run; copies added and pushed before any
CHECK / 2-year scoring). Full numbers: results.json. **Configurations tried: 37** (parent + 26 FIT parts + 1 FIT
combination + 5 leave-one-out sets + 2 exit alternatives + 2 matched controls; the 2 copies are 2 of the FIT parts).

## Verdict (plain English)
**The 11-20 day is real and stays in the record — but it was the market, not the setup.** On 11-20 SPY fell 1.58% from
13:00 to the close. Random other stocks shorted at the very same minutes, with the same exit, did *better* than the
setup's own picks (+1.19R vs +1.05R per trade, 2-year-backtest engine on 11-20). Live, other setups' shorts entered
within 15 minutes averaged +0.79R per lot that day; this setup's extra +0.41R per lot came mostly from holding to the
close on a straight-down afternoon.

**What the setup really is:** a "short in a broad selloff afternoon" bet. Its breadth condition (fewer than 35% of
stocks above their open) is a market-level day-type condition. On down afternoons it makes money; on every other
afternoon it loses, and its bar-shape parts (MACD histogram, upper wick, below the opening-range high) do not fix that.

| 2-year backtest (E1, booked, costs in) | trades | days | avg R | w/o best day | w/o top 2 | day t | best-day share |
|---|---|---|---|---|---|---|---|
| all days | 1816 | 106 | +0.037 | −0.004 | −0.034 | −0.46 | 110% |
| down afternoons (SPY 13:00→close ≤ −0.30%) | 576 | 31 | **+0.449** | +0.370 | +0.307 | 1.96 | 29% |
| every other afternoon | 1240 | 75 | **−0.154** | −0.186 | −0.218 | **−2.48** | – |

Live record: 244 trades +104.6R over 9 sessions, avg +0.429, w/o best day −0.116, w/o top 2 days −0.233, day t 0.31,
best day (11-20) = 116% of total R; without 11-20: 143 trades −16.6R, day t −0.44. Worst 2-year day −89R (2025-04-10: 100 open shorts squeezed at once).

## 1. How much is the market move? (matched controls)
| | engine | trades | setup avg R | control avg R | excess / trade | excess day t |
|---|---|---|---|---|---|---|
| other setups' shorts, same date ±15 min | Live | 244 | +0.43 | +0.32 | +0.105 (w/o best day −0.108, w/o top 2 −0.181) | 0.27 |
| same, without 11-20 | Live | 143 | −0.116 | −0.008 | −0.108 | −0.08 |
| random other names, same minute (C-MIN), all days | E1 2-year | 2606 | +0.019 | −0.030 | **+0.049** (w/o best +0.039, w/o top 2 +0.030) | **2.00** |
| C-MIN, non-down afternoons | E1 2-year | 1831 | −0.194 | −0.251 | +0.058 | 2.83 |
| C-MIN, down afternoons | E1 2-year | 775 | +0.521 | +0.492 | +0.029 | 0.12 |
| C-MIN, all days | E1 live era | 559 | +0.297 | +0.359 | **−0.062** | −0.78 |
| same name, other minute (C-NAME), all days | E1 2-year | 2584 | +0.022 | −0.099 | +0.121 | 6.86 |

Reading: ~75% of the live R is what any short at those minutes earned (live baseline share 0.755); in the 2-year
backtest the trigger beats a random same-minute short by about +0.05R per trade (day t 2.0), which is real but far
too small to offset the −0.25R a random afternoon short loses on non-down afternoons; in the live era it does not
show at all (−0.06R). Picking *the right minute* for a given name (C-NAME, +0.12R) is the setup's clearest own skill.

## 2. Each component on its own (E1, leave-one-out: the setup without that part, split by whether the part holds)
Same-session difference "part true − part false" (mean R, t over sessions) — the cleanest test of a part's own edge:

| part | 2-year non-down-afternoon | 2-year down-afternoon | live era non-down | live era down |
|---|---|---|---|---|
| C1 breadth_open < 0.35 | -0.161 (t -2.09, 44 d) | -0.413 (t -2.25, 16 d) | +0.547 (t None, 2 d) | – |
| C2 macd_hist >= 0.079 | +0.170 (t 3.76, 75 d) | +0.062 (t 0.55, 31 d) | -0.031 (t -0.18, 6 d) | -0.022 (t -0.2, 4 d) |
| C3 or_high_dist_atr <= -0.38 | +0.085 (t 1.37, 70 d) | -0.215 (t -1.55, 25 d) | +0.223 (t 1.19, 6 d) | -0.107 (t -1.1, 4 d) |
| C4 upper_wick >= 0.71 | +0.037 (t 0.39, 65 d) | +0.084 (t 0.59, 21 d) | +0.081 (t 0.32, 5 d) | +0.083 (t 0.44, 4 d) |
| window 13:00-15:00 (vs 09:50-12:55) | +0.054 (t 0.87, 65 d) | +0.001 (t 0.0, 21 d) | -0.175 (t -0.71, 6 d) | +0.025 (t 0.09, 4 d) |

C1 (breadth) is a whole-market number, so its same-session test only compares bars before vs after breadth crossed
0.35 on the same day; its real test is across days: without it (LOO-C1) the trades on sessions where breadth stayed
>= 0.35 averaged −0.153R (5951 trades, day t −2.32) vs +0.020R where it held (2-year backtest).

Group stats with all robustness columns (n, avg, w/o best, w/o top 2, day t, best share) are in results.json
`components`. Exit part (trade level, same entries): hold-to-close **without** the trail earns most on down afternoons
(+0.638 vs holdtr +0.521) and loses most elsewhere (−0.217 vs −0.194); a 1R target (t1s1) is the reverse (−0.160 / +0.419).
The exit choice only moves R between day types; it does not create edge.

**Answer to "does any part carry edge on its own outside big down-afternoon days?"** Only the MACD-histogram part
shows it in the 2-year backtest (+0.17R per trade same-session, t 3.76), and it does not show in the live era (−0.03R,
6 sessions). The breadth part *is* the day-type bet. Upper wick, opening-range distance and the afternoon window add
nothing distinguishable from zero outside down afternoons. **No part meets the pre-registered add-on criterion**
(non-down-afternoon edge with t ≥ 1.5 in 2 years AND > 0 in the live era), so no add-on is proposed.

## 3. Workbench copies (chosen on FIT only, then scored)
FIT (E1 live-era lab replay 10-09..11-17): parent 186 trades avg −0.232. Picks: **WB1 = drop the MACD-histogram part**
(FIT 763 trades, −0.053), **WB2 = upper wick ≥ 0.781** (FIT 95, −0.119). Both were "less bad" picks, still negative.

| leg (engine) | variant | trades | days | avg R | w/o best day | w/o top 2 | day t | best-day share | worst day | verdict | paired vs parent (R/day, t) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CHECK 11-18..12-07 (E3 Session replay) | PARENT | 95 | 4 | +0.533 | +0.338 | +0.261 | +3.830 | +0.640 | +1.290 |  |  |
| CHECK 11-18..12-07 (E3 Session replay) | WB1 | 323 | 4 | +0.330 | +0.138 | +0.039 | +1.420 | +0.690 | -11.000 | FAIL avgR w/o-best worst-day | 13.987, 1.27 |
| CHECK 11-18..12-07 (E3 Session replay) | WB2 | 92 | 4 | +0.641 | +0.306 | +0.241 | +2.630 | +0.800 | +0.370 | FAIL worst-day | 2.077, 0.49 |
| CHECK 11-18..12-03 (E1 live-era lab replay) | PARENT | 76 | 2 | +0.706 | +0.425 | – | – | +0.720 | +14.890 |  |  |
| CHECK 11-18..12-03 (E1 live-era lab replay) | WB1 | 169 | 2 | +0.679 | +0.429 | – | – | +0.650 | +40.360 | PASS | 30.583, None |
| CHECK 11-18..12-03 (E1 live-era lab replay) | WB2 | 114 | 2 | +0.977 | +0.487 | – | – | +0.940 | +6.820 | FAIL worst-day | 28.826, None |
| 2-year backtest (E1) | PARENT | 1816 | 106 | +0.037 | -0.004 | -0.034 | -0.460 | +1.100 | -89.070 |  |  |
| 2-year backtest (E1) | WB1 | 8080 | 123 | -0.119 | -0.135 | -0.149 | -4.770 | – | -95.500 | FAIL avgR w/o-best | -8.343, -3.57 |
| 2-year backtest (E1) | WB2 | 1168 | 102 | -0.042 | -0.073 | -0.096 | -0.590 | – | -92.920 | FAIL avgR w/o-best | -1.088, -1.7 |

- **WB1: FAIL (check CHECK_E3: FAIL avgR w/o-best worst-day; 2y: FAIL avgR w/o-best)**
- **WB2: FAIL (check CHECK_E3: FAIL worst-day; 2y: FAIL avgR w/o-best)**

**Session replay vs live (E3, CHECK sessions).** The replay found 69 of the 156 live lots (44%); on those, R agrees
(live +0.605 vs replay +0.600 per lot). It takes fewer lots mainly because the replay applies today's testing rules:
on 11-20 the −2R per-setup daily latch (ARENA U2, live only from 12-02) blocked 129 of the setup's signals after the
early stop-outs, so the replay of 11-20 is 41 trades +32.5R instead of live's 101 trades +121.1R. In other words,
**under the current rules the 11-20 day would have been about a quarter of what it was.** For the two copies the E3 runs
skipped 11-24, 11-25, 12-01 and 12-03, sessions on which full-universe breadth never went below 0.44 in the afternoon
(the shared breadth gate cannot fire; the parent made 0 trades on them).

**Why both copies fail:** WB1 (no MACD part) quadruples volume but loses −0.119R per trade over 2 years (8,080 trades,
day t −4.77; paired −8.3R per session, t −3.57) — the MACD part is the one part that does filter something. WB2
(stricter wick) is level with the parent on the replay (+0.641 vs +0.533, worst day +0.37R vs +1.29R fails the
worst-day clause on a 4-session sample) but is worse over 2 years (−0.042 vs +0.037). Neither is proposed.

Rule-change context inside the live window (research/ledger.jsonl): LR8 costs + Testing D/E/F (11-12), setup moved
Gen → Testing B (from 11-16), C3 reforms (11-19), footrace exit / stop rounding (11-20), burst brake (11-23), ARENA U2
testing rules: −2R per-setup latch, 100 lots, SHOCK-V (12-02). The live record before 11-16 is the Gen account (−33.9R,
60 trades) and after it Testing B (+138.5R, 184 trades); the engine legs apply the 12-02 rules to every session alike.

## Rule conflicts flagged (the owner decides; nothing was changed or deployed)
1. **C3-WB rule 1 (no copies of a losing parent with 100+ live trades).** 244 live trades; avg R +0.43 overall, but
   −0.115 without its best day (−0.18 without its top 2 days). On the "w/o best day" basis it is a losing parent; on
   plain avg R it is not. The owner must say which applies before any copy could be admitted. (Both copies fail here
   anyway.) FOOTRACE-EXIT does not fire (avg R > 0).
2. **Rule 26 day-type switch guardrail.** The finding is "it only works on down afternoons". A day-type switch for it
   is NOT built: prior result research/consultant_p3/RESULTS.md line 84 ("day-type switches … no classifier keeps its
   sign"), research/crunch/WAVE2.md #12 (UPDAY-PIT, backlog only). The setup's own breadth part is already a crude
   real-time day-type gate (it fires on 106 of 427 two-year sessions; 31 of those were down afternoons).
3. **GEN output without a mechanism.** The mechanism this study found ("broad selloff afternoon -> hold shorts to the
   close") is a market-direction mechanism, i.e. Market Compass territory (GY-LIFE high-volume big-day-cluster idea),
   not a stock-selection one.

## What can be salvaged (optimistic, honest)
- The value is in **recognising a down afternoon early**, not in this setup's bar shapes: on those afternoons almost
  any liquid short held to the close paid (+0.49R random same-minute shorts, 2 years). That is a Market Compass /
  direction-research question (anchored after 09:50, owner 2026-11-14) — it needs the owner's yes under rule 26.
- The MACD-histogram stock-selection effect (+0.17R same-session in 2 years) is worth watching in the live era before
  anyone builds on it; with 6 non-down live sessions it cannot be judged yet.
- Keep the parent running as is (no change proposed): its record is its record; FOOTRACE / RETIRE rules apply as usual.

## Reproduce
Engine root = a WB-TOP30-1204 work dir (lab frames + 1-minute cache; `WB_CODE=research/workbench/wb_top30_1204/code`,
`WBT=<work dir>`): `code/pool.py` (feature table) -> `code/fit.py` (FIT screen, fit.json) -> `code/diag.py` (one walk:
parent, LOO sets, exits, copies, matched controls) -> `code/live_decomp.py` (Live) -> E3:
`python -m mcf.replay prep --dates 2026-11-18..2026-12-07` then `python -m mcf.replay run --account explore1 --setup
<name> --module <module> --block '{"context":["breadth_open"],"min_adv":150000000,"window":[1300,1500],"refire":false}'
--alone --universe live` for the parent (research/generator/modules/...) and modules/GEN05-WB1/WB2 (research copies,
in no config) -> `code/analyze.py` (results.json) -> `code/tables.py` (tables above). The locked block is never read.
