Educational only — not financial advice

# GEN05-1120 — Workbench study of `GEN-261022-05-MACDhge0p079-UpWickge0p71-ORHdistlem0p38-PM-BRoplt0p35-holdtr-short`

Pre-registration, written 2026-12-08 BEFORE any engine run of this study (only the live facts below were known).

**Owner request (12-08):** double-check the 11-20 day; if it is real, keep it and send the setup to the Workbench to find
out why that day worked and whether its components can make a better copy or be added to other setups for volume.

**Known before this file (live, LR8 after costs; not re-derived here):** 11-20 is real (101 shorts in Testing B, 101
symbols, entries 13:16-14:03 ET, +121.1R, avg +1.20R, top-5 trades 11% of the day). Whole record 244 trades +104.6R over
9 traded sessions (10-30, 11-05, 11-13, 11-16, 11-17, 11-19, 11-20, 12-04, 12-07); without 11-20 143 trades −16.5R.
On 11-20 all short lots in every account averaged +0.85R (497 lots), longs −0.80R.

**Parent (live module research/generator/modules/GEN-261022-05-macdh-hi-pm-short.py, Testing B block):** short on the
first 5-minute bar closing 13:00-15:00 ET with (C1) `breadth_open < 0.35` (share of the lab universe above its open — a
market-level condition), (C2) `macd_hist >= 0.079`, (C3) `or_high_dist_atr <= -0.38` (below the 09:30-09:50 range high),
(C4) `upper_wick >= 0.71`; ADV >= $150M; exit `holdtr` (1R stop = 0.25 daily ATR, no target, 1R trail once +1R, flat 15:55).

## Engines (ENG1-A labels; no new simulator)
- **Live** — journals via `mcf.report.c20.read_journals` (LR8 `r`).
- **E1 2-year backtest** — the WB-TOP30-1204 lab-frame engine (research/workbench/wb_top30_1204/code: research/history2y
  frames + context, live module mask, first-hit chain, vectorised 1-minute walk = solo_1130 walk_ext rules, bench10
  `add_r` LR8-basis costs + borrow, testing book of ARENA U2: 100 lots, <= 3 per symbol, stop-cost filter 0.15R, -2R
  per-setup daily latch, shorts ETB >= 90%, price >= $5). Window 2024-10-01..2026-10-08; locked block 2024-11-01..
  2025-02-28 never read (lib guard + bench10 `no_locked`).
- **E1 live-era lab replay** — the same engine on 2026-10-09..2026-12-03 (last bars on disk). Used for the FIT choice.
- **E3 Session replay** — `python -m mcf.replay run --setup NAME --module PATH --alone` on the published session packs,
  for the CHECK leg of parent and copies (binding CHECK leg). If E3 cannot be run here, the E1 live-era lab replay
  is the CHECK leg and the report says so.
The only thing this study writes beyond the engine is the hit set it feeds the engine (feature table per bar; matched
controls are sampled hit sets walked by the same walk/cost code).

## Part 1 — decomposition (market move vs the setup's own components)
1. **Live.** Per lot: baseline = mean R of every OTHER setup's short lot (all accounts) on the same date with entry
   within ±15 min. Report setup R, baseline-implied R (sum of baselines), excess = R − baseline, per day, whole record,
   and without 11-20.
2. **E1 matched random controls** (2Y and live-era), costs in, trade-level (price/ETB/stop-cost filters, no cap/latch):
   - **C-MIN:** for each parent trade, 5 random other symbols eligible at the same date and 5-minute bar (ADV >= $150M;
     the breadth gate is market-level so it holds for them too); same `holdtr` exit.
   - **C-NAME:** for each parent trade, 3 random other bars of the same symbol-day inside 13:00-15:00 with
     breadth_open < 0.35 (not the entry bar); same exit.
   Seed 20261208. Excess per trade = parent R − mean of its matched controls; share of parent R explained by C-MIN.
3. **Day types (diagnosis only, uses hindsight, never a gate):** SPY 13:00 -> 15:55 return from SPY 1-minute bars:
   DA (down afternoon) <= −0.30%, UA >= +0.30%, FLAT between. Every Part 1/2 table is shown all days / non-DA / DA.

## Part 2 — does each component carry edge on its own, outside big down-afternoon days?
Leave-one-out sets (E1, trade-level, first hit per symbol-day on the other conditions, `holdtr`):
LOO-C1..C4 (drop one condition), LOO-WIN (all four conditions, window 09:50-15:00 instead of 13:00-15:00). Each set is
split by whether the dropped part holds (component true vs false); report both groups and the difference.
Exit component: the parent's trades with `holdtr` vs `hold` (1R stop, no trail) vs `t1s1`.
Required columns everywhere: n, avg R, avg R w/o best day, avg R w/o top 2 days, day-clustered t
(`mcf/analytics/robust.py` day_t), best-day share.
**Add-on criterion (fixed now):** a component is proposed as an add-on for other setups only if, on NON-DA days, its
C-MIN excess (or true-vs-false difference) is > 0 with day-clustered t >= 1.5 in the 2-year backtest AND > 0 in the
live era. Testing it inside a host setup would be a separate pre-registration (host modules are outside this study).

## Part 3 — Workbench copies (C3-WB reform)
- **Split (rule 3):** D = 9 live traded sessions; FIT = first ceil(9/2) = 5 (10-30..11-17); CHECK = sessions after 11-17.
  Choice uses ONLY the E1 live-era lab replay of 2026-10-09..2026-11-17 (testing book as above).
- **Parts menu (single parts, 26):** thresholds ±10% / ±20% for C2, C3, C4 (12); C1 0.35 -> 0.28 / 0.315 / 0.385 / 0.42
  (4); drop C1 / C2 / C3 / C4 (4); window 1200-1500, 1300-1430, 1330-1500 (3); exit `hold`, `t1s1` (2); refire on with a
  30-min cooldown (parent live avg R > 0) (1).
- **Pick rule:** a part qualifies when FIT n >= max(8, 40% of the parent's FIT n), FIT avg R >= parent + 0.02 and FIT avg
  R w/o best day >= parent's. Rank by (avg gain + w/o-best gain). WB1 = best part; WB2 = best part from a different group,
  replaced by the WB1+WB2 combination when that beats both singles on FIT (max 2 copies, <= 2 changes each).
  The chosen copies are appended to this file (and pushed) BEFORE any CHECK or 2Y scoring.
- **Pass (C3-WB rule 4 + Workbench clarification):** on CHECK and on 2Y the copy's avg R meets or exceeds the parent's
  (within 0.01R or >= 95%) and is not worse on avg R w/o best day or worst day by more than 0.02R / 10%; < 10 CHECK trades
  = no evidence = FAIL. Paired day difference reported. Final pass would still be the paired shadow A/B.

## Configurations counted
Parent 1 + 26 FIT parts + <= 1 FIT combination + 5 LOO sets + 2 exit alternatives + 2 matched controls = <= 37.
Any later addition is listed and counted in NOTES.md.

## Flags fixed in advance (owner decides; nothing is deployed)
- C3-WB rule 1: 244 live trades, avg R > 0 but avg R w/o best day ≈ −0.115 -> whether this is a "losing parent with 100+
  live trades" (no copies) is the owner's call; any copy here is a research result, admission only after the owner.
- Rule 26 guardrails: if the edge is only on down-trend afternoons, a day-type switch is NOT built (prior result:
  research/consultant_p3/RESULTS.md line 84, "no classifier keeps its sign"; research/crunch/WAVE2.md #12 UPDAY-PIT).
  C1 (breadth_open < 0.35) is itself a market-level condition built into the GEN spec; tuning it is reported as such.

## Addendum 2026-12-08 — copies chosen on FIT (pushed before any CHECK / 2Y / diagnostic scoring)
FIT screen (E1 live-era lab replay, 2026-10-09..2026-11-17, ARENA U2 testing book; fit.json): parent 186 trades, avg R
−0.232, w/o best day −0.340, day t −1.61. 26 parts + 1 combination scored = **27 FIT configurations + parent**.
Qualifying parts (n >= 74.4, avg >= parent + 0.02, w/o best >= parent): drop_c2, drop_c4, c4_t10, c4_t20, c4_l20,
exit_t1s1, c2_l10, c2_l20, drop_c3.
- **WB1 = drop C2 (no MACD-histogram condition)** — FIT 763 trades, avg −0.053, w/o best −0.099 (1 change).
- **WB2 = C4 upper_wick >= 0.71 -> 0.781 (+10%)** — FIT 95 trades, avg −0.119, w/o best −0.220 (1 change).
  The combination drop_c2 + c4_t10 (649 trades, avg −0.064) did not beat both singles on FIT, so WB2 stays single.
Both copies are still negative on FIT: they are "less bad than the parent" picks under the pre-registered rule, not
evidence of an edge. Ids if ever admitted: `<parent>-WB1`, `<parent>-WB2` (no lineage file / config written here).
