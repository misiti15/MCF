# WB-NIGHT-1204 — Mechanic overnight Workbench round (2026-12-04 evening)

Educational only - not financial advice. Owner 12-04: work through the night to make MCF better. Rules: research/workbench/RULES.md (C3-WB reform),
docs/RESEARCH_RULES.md, CLAUDE.md rule 26 guardrails, WB2 hold (not applied), ≤ 2 changes per copy, mechanism first (C3-MECH).

**How it was tested.** Same as wb_top30_1204 (its code, data and split, unchanged): the parent's live module + live YAML block -> raw qualifying
bars -> copy change -> first-hit chain -> 1-minute exit walk -> LR8-basis costs + short borrow -> the testing book as live since 12-02
(100 lots / setup, <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch, shorts ETB, price >= $5). Parent and copy go through the
identical pipeline. **CHECK** = replay of every session after the parent's FIT half through 2026-12-03 (12-04 is not on disk); **2Y** =
2024-10-01..2026-10-08, locked block 2024-11-01..2025-02-28 never read. Diagnosis (choice) used only the live trades of the FIT-half sessions (+ 12-04,
which is in no scored leg), joined to the replay's bar features (code/feat.py), or the FIT-half replay (code/rfeat.py). Every copy was pre-registered
and pushed before it was scored (PREREG_W1/W2/W3.md + sha256).

**Pass rule.** Copy avg R after costs meets or exceeds the parent's on BOTH legs (within 0.01R or >= 95%), and not worse on avg R w/o best day or
worst day by more than 0.02R / 10%; < 10 CHECK trades = no evidence = FAIL. Tier A = PASS and avg R > 0 on both legs; Tier B = PASS but losing on a
leg. Final pass for any placed copy = paired shadow A/B (C3-WB rule 4).

**Totals.** Configurations scored: **18** (wave 1: 15, wave 2: 2, wave 3: 1; one more withdrawn before scoring, see PREREG_W1). Diagnosis
inspected ~55 bar features per parent on ~24 losers-vs-winners runs (FIT-half sessions only; no CHECK or 2Y number was computed in those). **Rule passes: 3** — Tier A 1
(GEN-261023-02-WB3, from the generic LATE1430-L test), Tier B 2 (GEN-261022-07-WB3, GEN-261027-01-WB9). 15 FAIL. **Seat-worthy: 0** — after the consultant's skeptic review (research/consultant_p4_1204/RESULTS.md W4) all 3 are 'rule pass, not seat-worthy' (stubs carry `seat_worthy: false`).

**Seat-worthy bar (coordinator, 12-04 evening; applied to everything from wave 4 on):** profitable after costs on BOTH legs, positive w/o best day, CHECK not overlapping the evidence that motivated the change, and not just a filtered subset that repeats the parent's bet. 'Meets parent' alone is on the rule-26 list.

**Rule-change context (research/ledger.jsonl) inside the live window 10-09..12-04:** LR8 + Testing D/E/F (11-12), TSZ1 / SPY-exit / WB copies
(11-17), GY-BENCH (11-18), C3 reforms (11-19), stop rounding + footrace exit (11-20), brake-burst / ww-protect (11-23), ETF stop50 (11-30), ARENA
U2 -2R latch + 100 lots, SHOCK-V (12-02), HALT-SCALE (12-03). The replay applies the 12-02 book to parent and copy alike on every session.

## 1. Cards (each cell: n / avg R / w/o best day / w/o top 2 days / best-day share / day t / worst day R)


### Wave 1a — near-contender (exit only, proven parent)

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261029-06…-WB2` | target 1.0R -> 0.5R (stop 1R unchanged) | 152 / +0.303 / +0.181 / +0.216 / 54% / +1.89 / -1.00 | 152 / +0.248 / +0.290 / +0.193 / 45% / +2.03 / -1.29 | 4422 / -0.015 / -0.039 / -0.053 / – / -0.36 / -77.00 | 4686 / -0.023 / -0.035 / -0.045 / – / -0.71 / -77.13 | FAIL (check: FAIL avgR worst-day; 2y: PASS) |

### Wave 1b — Tier B copies + ONE mechanism change

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `RW5-heat30-fl…-WB7` | WB6 (SPY from open <= 0) + QQQ from open > -1.0% | 116 / -0.179 / -0.244 / -0.296 / – / -1.32 / -8.03 | 35 / -0.279 / -0.395 / -0.545 / – / -1.03 / -7.94 | 3373 / -0.058 / -0.065 / -0.070 / – / -2.25 / -16.44 | 1336 / +0.019 / +0.007 / -0.000 / 63% / +0.52 / -10.24 | FAIL (check: FAIL avgR w/o-best; 2y: PASS) |
| `GEN-261022-07…-WB3` | WB1 (gap up only) + day range so far <= 0.8 daily ATR | 41 / -0.473 / -0.489 / -0.474 / – / -3.92 / -5.57 | 19 / -0.112 / -0.214 / -0.550 / – / -0.82 / -1.21 | 2209 / +0.033 / -0.004 / -0.024 / 113% / +0.54 / -26.56 | 893 / +0.025 / -0.009 / -0.034 / 134% / +0.32 / -25.48 | **PASS Tier B** |
| `GEN-261028-07…-WB4` | WB2 (R unit x1.25) + breadth < 0.5 | 28 / -0.595 / -0.781 / -0.772 / – / -1.06 / -15.10 | 11 / -0.071 / -0.413 / -0.451 / – / -0.16 / -2.70 | 367 / -0.034 / -0.079 / -0.113 / – / -0.36 / -10.78 | 328 / -0.077 / -0.113 / -0.141 / – / -1.01 / -10.62 | FAIL (check: PASS; 2y: FAIL avgR w/o-best) |

### Wave 1c — Graveyard promise parent

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261022-08…-WB4` | QQQ from open < +1.0% | 28 / +0.679 / +0.583 / +0.561 / 48% / +2.44 / +0.59 | 26 / +0.630 / +0.486 / +0.410 / 56% / +1.87 / -1.00 | 1053 / +0.020 / -0.064 / -0.118 / 394% / +0.17 / -41.06 | 931 / +0.054 / -0.040 / -0.100 / 168% / +0.40 / -33.29 | FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS) |

### Wave 1d — generic remedy LATE1430-L (consultant item 2), every long parent

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261023-02…-WB3` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 37 / +0.468 / +0.130 / -0.122 / 87% / +1.17 / -1.29 | 35 / +0.513 / +0.130 / -0.122 / 87% / +1.16 / -1.29 | 967 / +0.163 / +0.094 / +0.053 / 45% / +1.63 / -9.01 | 821 / +0.190 / +0.110 / +0.060 / 45% / +1.63 / -9.01 | **PASS Tier A** |
| `GEN-261019-02…-WB2` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 18 / +0.085 / +0.018 / -0.050 / 83% / +0.95 / -0.31 | 16 / +0.068 / +0.016 / -0.058 / 80% / +0.79 / -0.33 | 535 / +0.046 / +0.030 / +0.019 / 39% / +1.14 / -7.95 | 407 / +0.012 / +0.001 / -0.009 / 96% / +0.27 / -7.95 | FAIL (check: FAIL avgR; 2y: FAIL avgR w/o-best) |
| `GEN-261028-04…-WB4` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 38 / +0.051 / -0.164 / -0.341 / 262% / +0.25 / -4.39 | 26 / -0.010 / -0.383 / -0.398 / – / -0.04 / -3.73 | 718 / +0.026 / -0.051 / -0.089 / 291% / +0.27 / -24.15 | 481 / +0.092 / -0.022 / -0.079 / 123% / +0.69 / -13.69 | FAIL (check: FAIL avgR w/o-best; 2y: PASS) |
| `GEN-261125-10…-WB4` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 16 / +0.535 / +0.411 / – / 81% / – / +1.64 | 10 / +0.437 / +0.349 / – / 92% / – / +0.35 | 2506 / +0.014 / -0.005 / -0.026 / 137% / +0.29 / -39.24 | 2165 / +0.033 / +0.012 / -0.012 / 66% / +0.64 / -39.24 | FAIL (check: FAIL avgR w/o-best worst-day; 2y: PASS) |
| `NM-ETF-late-d…-WB7` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 37 / -0.254 / -0.353 / -0.409 / – / -0.76 / -11.88 | 29 / -0.328 / -0.420 / -0.495 / – / -0.77 / -11.88 | 458 / +0.151 / +0.114 / +0.099 / 33% / +2.43 / -6.48 | 281 / +0.168 / +0.103 / +0.083 / 49% / +1.73 / -5.04 | FAIL (check: FAIL avgR w/o-best; 2y: PASS) |
| `GEN-261027-01…-WB9` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 36 / -0.118 / -0.195 / -0.218 / – / -1.01 / -2.81 | 30 / -0.091 / -0.203 / -0.351 / – / -0.55 / -2.61 | 3245 / -0.039 / -0.056 / -0.073 / – / -0.87 / -66.32 | 2012 / -0.013 / -0.042 / -0.068 / – / -0.20 / -66.32 | **PASS Tier B** |
| `CWT05-flush-m…-WB3` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 22 / +0.073 / +0.009 / -0.047 / 89% / +0.46 / -2.25 | 19 / +0.176 / +0.120 / +0.068 / 43% / +1.26 / -1.15 | 817 / -0.070 / -0.079 / -0.084 / – / -1.87 / -12.89 | 739 / -0.083 / -0.094 / -0.099 / – / -2.06 / -12.89 | FAIL (check: PASS; 2y: FAIL avgR) |
| `CWT12-flag-s1…-WB3` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 21 / -0.172 / -0.331 / -0.389 / – / -1.08 / -1.43 | 17 / -0.145 / -0.345 / -0.428 / – / -0.83 / -1.18 | 1016 / -0.057 / -0.066 / -0.073 / – / -2.24 / -6.30 | 923 / -0.074 / -0.082 / -0.086 / – / -2.94 / -6.30 | FAIL (check: PASS; 2y: FAIL avgR) |
| `GEN-261026-02…-WB4` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 16 / -0.542 / -0.853 / – / – / – / -7.68 | 12 / -0.801 / -0.853 / – / – / – / -7.68 | 854 / +0.036 / +0.010 / -0.007 / 74% / +0.61 / -21.04 | 485 / +0.062 / +0.018 / -0.001 / 75% / +0.77 / -21.04 | FAIL (check: FAIL avgR; 2y: PASS) |
| `ST4-emadn-lon…-WB3` | LATE1430-L: no new long entries after 14:30 ET (window end -> 1430) | 55 / -0.029 / -0.123 / -0.218 / – / -0.09 / -14.54 | 55 / -0.029 / -0.123 / -0.218 / – / -0.09 / -14.54 | 762 / +0.135 / +0.087 / +0.064 / 37% / +1.67 / -6.45 | 644 / +0.117 / +0.069 / +0.041 / 43% / +1.34 / -6.45 | FAIL (check: PASS; 2y: FAIL avgR) |

### Wave 2a — near-contender (exit only)

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261029-07…-WB2` | target 0.5R -> 0.4R (stop 1R unchanged) | 31 / +0.346 / +0.227 / +0.145 / 66% / +2.02 / +1.45 | 31 / +0.281 / +0.196 / +0.095 / 64% / +2.10 / +0.95 | 955 / +0.002 / -0.058 / -0.069 / 2896% / +0.03 / -7.63 | 955 / -0.019 / -0.069 / -0.077 / – / -0.40 / -7.83 | FAIL (check: FAIL avgR w/o-best worst-day; 2y: FAIL avgR) |

### Wave 2b — Graveyard Tier A copy + ONE change

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261029-01…-WB3` | WB1 (QQQ from open > +0.5%) + QQQ from open <= +1.0% | 127 / +0.195 / -0.125 / -0.123 / 126% / +0.75 / -4.00 | 28 / -0.143 / – / – / – / – / -3.99 | 5631 / +0.161 / +0.029 / -0.016 / 82% / +1.11 / -44.64 | 2745 / +0.281 / +0.016 / -0.067 / 94% / +1.00 / -33.60 | FAIL (check: FAIL avgR; 2y: PASS) |

### Wave 3 — reps (frequency) for a clean near-contender

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261021-01…-WB1` | window 10:30-12:00 -> 10:30-14:00 (frequency: more active days) | 8 / +0.178 / -0.281 / – / 198% / – / -1.41 | 8 / +0.178 / -0.281 / – / 198% / – / -1.41 | 383 / +0.076 / +0.052 / +0.027 / 34% / +1.22 / -6.38 | 390 / +0.076 / +0.053 / +0.029 / 33% / +1.23 / -6.38 | FAIL (check: FAIL (only 8 trades: no evidence); 2y: PASS) |

## 2. What it means (plain words)

**The 3 rule passes — NOT seat-worthy (do not place; stubs + modules kept for the record, `seat_worthy: false`, module parity 3 / 3 OK on 2026-09):**
- **`GEN-261023-02-…-hold-long-WB3` — Tier A** (no new long entries after 14:30; parent Setup Generator). CHECK +0.513 vs +0.468 (35 tr; w/o best day
  equal +0.130), 2Y +0.190 vs +0.163 (821 tr; w/o best +0.110 vs +0.094; worst day equal). **Flags:** it came from a generic test where only 1 of 10
  setups passed, so on its own it is close to chance level; its CHECK leg (all sessions after 11-20) overlaps the live evidence that motivated the test
  (consultant skeptic point), so **judge it on the 2Y leg** (+0.027 per trade, 15% fewer trades). Consultant review: the 146 dropped 2Y trades averaged ~+0.01R, 2Y total R 156.2 vs 157.7 - it is the parent minus break-even trades, the same bet. Not seat-worthy; a paired journal-only shadow is the only sensible next step.
- **`GEN-261022-07-…-short-WB3` — Tier B** (WB1's "gap up only" + day range so far <= 0.8 ATR). CHECK -0.112 vs parent -0.473 (and vs WB1 -0.192);
  2Y +0.025 vs +0.033 (meets at 95%: by the tolerance). Still loses on CHECK (19 trades) and on 2Y w/o best day. Not seat-worthy.
- **`GEN-261027-01-…-long-WB9` — Tier B** (LATE1430-L). Better than parent on both legs, still losing on both (CHECK -0.091, 2Y -0.013). Not seat-worthy.

**The generic late-entry remedy (LATE1430-L, consultant item 2).** Same change (window end 14:30) on all 10 long parents. 2Y: 6 improve
(+0.017..+0.066 per trade: GEN-261028-04 +0.066, GEN-261023-02 +0.027, GEN-261026-02 +0.027, GEN-261027-01 +0.026, GEN-261125-10 +0.019, NM-ETF
+0.017), 4 get worse (GEN-261019-02 -0.035, ST4 -0.018, CWT12 -0.017, CWT05 -0.014); CHECK: 5 better / 4 worse / 1 unchanged, and it disagrees
with 2Y on 6 of 10. Live: the 14:30-15:00 long leak since 11-20 (-88.8R / 182 lots) comes from setups that lose at every hour (GEN-261026-02
-0.84R/lot before 14:30, CWT13-vwapstretch -1.11, GEN-261022-06 -1.18). **Verdict: not a general remedy; a weak-setup mix, not a time-of-day
effect** (consultant agrees). The CHECK split at 11-20 is in results.json (`check_split_1120`); 7 of 10 parents have no CHECK session before 11-20.

**Near-contenders (path-to-live, priority 1).**
- GEN-261021-01 BearDiv short and NM1-cwt09-g10-vwaploss-short: clean (w/o best day > 0, best-day share < 50%); their only gap is ACTIVE DAYS.
  Correction (consultant): the PM's bench (research/pyramid_1124/round4_1204, LIVE-L costs) has BearDiv T2 +0.050 (t 0.5) and the NM1 seed T2
  -0.253 (t -2.53; variants -0.19..-0.30), so their live records are not backed by the 2-year history - 'clean live' is not 'only reps missing'.
  Not tuned. Wave 3 tested the only frequency lever that adds active days for BearDiv (window to 14:00): **it adds 7 trades in two years** (383 ->
  390) - the conditions, not the window, make it rare. Keep both playing every session; time is the only fix.
- GEN-261029-06 target 1R -> 0.5R: FAIL (CHECK avg +0.248 vs +0.303) — but it lifts CHECK w/o best day +0.181 -> +0.290 (less one-day
  dependence); 2Y -0.023 vs -0.016. GEN-261029-07 target 0.5R -> 0.4R: FAIL both legs. **Lowering targets on late fades does not pay.**
  Parent record (consultant flag): best day 62% of R, top 2 days 88%; Testing D +46.0R, 7 of 7 days green, best day 48% of D, top-2 68%.
- GEN-261026-07: the 12-04 -8.4R was 9 shorts in 6 minutes on a squeeze (a cluster), not lateness (its 14:30-15:00 shorts are +0.17R on 50).
  A per-setup cluster / open-lot cap is close to the rule-26 list -> owner question, not a tune (consultant's numbers: open-lot cap 5 since 11-20
  +138R net but 52 setups better / 41 worse, GEN-261022-05 alone -117R; since ARENA +29R, 22 / 23).
- **Guardrail item for the owner (not tested):** GEN-261020-09 (proven, best-day share 95%): FIT-half losers came on weak-breadth days (0.16 vs
  0.37) and later in the window (11:45 vs 11:05). A breadth gate / window cut on a proven setup is on the rule-26 list; ask before testing.
- GEN-261023-06, GEN-261026-03, NM-RWR4: no loser pattern in the FIT-half trades; nothing pre-registered.

**Tier B (priority 2).** RW5-WB6 + QQQ > -1%: 2Y turns positive (+0.019 vs parent -0.058, w/o best day +0.007) but CHECK falls (-0.279 on 35):
FAIL. GEN-261028-07-WB2 + breadth < 0.5: CHECK much better (-0.071 vs -0.595) but 2Y worse: FAIL. ST5 / ST6 / CWT09-lowerhalf / GEN-261023-09 /
GEN-261027-01-WB7: 2-22 FIT trades live or in replay, no mechanism to stand on; ST5-WB3 already has 2 changes; CWT09-lowerhalf and ST6 have used
their one gate step (small losing parents).

**Graveyard (priority 3).** GEN-261022-08 + QQQ < +1%: 2Y better (+0.054 vs +0.020) but CHECK 93% of parent and a worse worst day: FAIL (and the
record is carried by 3 Graveyard days: any copy needs the owner's yes under GY-LIFE). GEN-261029-01-WB1 + QQQ <= +1%: FAIL (CHECK 28 trades,
-0.143). GEN-261022-01, GEN-261027-03: no mechanism in FIT (one-day FIT records). NS2-*: losing with 100+ live trades -> no copies (C3-WB).

## 3. What I would run next
1. Optional: paired journal-only shadow for GEN-261023-02-WB3 beside its parent (40+ paired trades / 5+ sessions) - low expected value (same bet).
2. Owner question: GEN-261020-09 breadth / timing gate (guardrail list) — the strongest loser pattern found tonight on a proven setup.
3. Owner question: per-setup cluster / open-lot cap (with the consultant's per-setup better / worse numbers).
4. Re-run CHECK when 12-04 and next week's sessions are on disk (one more week doubles most CHECK legs).

## 4. Wave 4 (diagnosis only, nothing pre-registered) and the parents that already clear both replay legs

**Wave 4 diagnosis** (raw hits built for 4 more parents, FIT-half live trades vs the seat-worthy bar): GEN-261022-05 (FIT 55 trades -0.38R;
crash-day dependence, non-monotone terciles), GEN-261027-10 (63, -0.42R; every gap tercile negative), RW6-ns2-up3-short-FD (74 over 17 sessions,
-0.37R; losers short into a rising QQQ since 09:50, +0.54% vs +0.01%, but even the best tercile is -0.10R), NM-RWN5-ns3-mon-weakrs-short (8
FIT trades). No change could plausibly make any of them profitable on both legs, so none was pre-registered (no grid hunting, C3-MECH).

**Parents that are ALREADY profitable with positive w/o-best-day on both replay legs (no tune needed; same pipeline, CHECK / 2Y avg, w/o best):**
GEN-261021-04 (+1.019 / +0.005; +0.043 / +0.009), NM-RWN3-ns3-spyup-early-short (+0.315 / +0.114; +0.072 / +0.037), GEN-261023-02 (+0.468 /
+0.130; +0.163 / +0.094), GEN-261028-05 (+0.642 / +0.120; +0.113 / +0.056), GEN-261019-02 (+0.085 / +0.018; +0.047 / +0.030). Their LIVE records
(LR8, to 12-04) are all carried by one day (w/o best day -0.008 / +0.021 / -0.068 / -0.095 / -0.034) and the replay matches only 28-85% of their
live symbol-days (wb_top30_1204 parity.csv), so this is a watch list for the arena's playing time, not a promotion list. Also near: GEN-261022-01
(GY; replay CHECK +0.484, 2Y +0.239 / +0.078, but CHECK w/o best -0.086 and live +0.021 with a -63.6R pile-up day).


### Prior Tier A copies (wb_top30_1204) re-carded with the robustness columns (no new configuration)

| copy | change (vs parent) | CHECK parent | CHECK copy | 2Y parent | 2Y copy | verdict |
|---|---|---|---|---|---|---|
| `GEN-261021-04…-WB2` | window ends 30 min earlier (1130) | 37 / +1.019 / +0.005 / -0.782 / 100% / +0.98 / -4.45 | 36 / +1.067 / +0.034 / -0.800 / 98% / +1.01 / -3.75 | 454 / +0.043 / +0.009 / -0.023 / 81% / +0.39 / -24.87 | 393 / +0.042 / +0.007 / -0.027 / 84% / +0.35 / -24.87 | **PASS Tier A** |
| `GEN-261028-04…-WB3` | no-progress exit: out at entry + 30 min unless it has reached +0.5R + tighten rsi <= 22 -> 17.6 (20%) | 38 / +0.051 / -0.164 / -0.341 / 262% / +0.25 / -4.39 | 25 / +0.097 / +0.014 / -0.120 / 93% / +0.80 / -1.25 | 718 / +0.026 / -0.051 / -0.089 / 291% / +0.27 / -24.15 | 394 / +0.019 / -0.026 / -0.067 / 232% / +0.29 / -6.95 | **PASS Tier A** |
| `GEN-261029-01…-WB1` | tighten qqq_fo > 0.3 -> 0.5 (0.20) | 127 / +0.195 / -0.125 / -0.123 / 126% / +0.75 / -4.00 | 115 / +0.225 / -0.136 / -0.138 / 121% / +0.76 / -4.00 | 5631 / +0.161 / +0.029 / -0.016 / 82% / +1.11 / -44.64 | 3604 / +0.246 / +0.051 / -0.011 / 80% / +1.17 / -33.60 | **PASS Tier A** |
| `GEN-261027-03…-WB1` | window starts 30 min later (1100) | 47 / +0.044 / -0.323 / -0.339 / 594% / +0.11 / -10.52 | 38 / +0.112 / -0.283 / -0.304 / 260% / +0.27 / -7.00 | 851 / +0.123 / +0.018 / -0.019 / 85% / +1.01 / -11.08 | 682 / +0.211 / +0.060 / +0.032 / 72% / +1.29 / -9.07 | **PASS Tier A** |
| `GEN-261027-03…-WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 47 / +0.044 / -0.323 / -0.339 / 594% / +0.11 / -10.52 | 11 / +0.270 / +0.113 / – / 70% / – / +0.90 | 851 / +0.123 / +0.018 / -0.019 / 85% / +1.01 / -11.08 | 429 / +0.128 / +0.071 / +0.039 / 47% / +1.37 / -6.48 | **PASS Tier A** |

Educational only - not financial advice.