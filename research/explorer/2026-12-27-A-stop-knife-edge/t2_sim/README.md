Educational only — not financial advice

# A16 T2: replaying the -2R daily stop, and shifting it a little

**1. The replica is good.** It gives Live's own label on 7,671 of 7,673 entries and refusals (99.97%, bar 95%; 299 setup-days) and the exact first refusal on 176 of 177 stop days.
Most labels sit far from the edge, so this bar is easy; within 5 polls of the first refusal it is 1,493 of 1,495. The one miss is Generator 12-11 GEN-261020-04 (left unpatched).

**2. B1 is missed: 130 of 1,082 traded setup-days are knife days (12.0%, bar 10% = 108).**

| Part of B1 | Days | Share |
|---|---|---|
| Earlier side changes the list (Live only) | 54 | 5.0% |
| Later side changes the list (offline) | 98 | 9.1% |
| Earlier side only / later side only / both | 32 / 76 / 22 | 3.0 / 7.0 / 2.0% |
| S1 one poll / S2 0.10R / S3 0.25R | 98 / 33 / 70 | 9.1 / 3.0 / 6.5% |
| S4 0.50R (described, not in B1) | 138 | 12.8% |
| Testing A-H / Generator | 121 of 963 / 9 of 119 | 12.6 / 7.6% |
| Of the 337 days that reached -2R | 124 | 36.8% |
| Without 12-02 and 12-15 / without 12-24 | 118 of 961 / 130 of 1,047 | 12.3 / 12.4% |

**It hangs on the mask.** For many refused signals we do not know whether another rule (spread, cost, borrow) would have stopped them anyway. Counting those as possible trades gives 12.0%.
Leaving them out [added] gives 93 days, 8.6%, which would meet the bar. The planned reading stays: missed.

**3. T2, how far a knife day's total R moves (max less min over the core versions; part offline)**

| Knife days | n | Median | 90th pct | Largest |
|---|---|---|---|---|
| All (part offline) | 130 | 1.03R | 3.17R | 20.19R |
| Only days with every version covered (part offline) | 106 | 1.10R | 4.27R | 20.19R |
| Earlier side alone (Live only) | 54 | 1.05R | 3.96R | 20.19R |
| Testing A-H / Generator (part offline) | 121 / 9 | 1.01 / 1.19R | 3.04 / 7.57R | 16.65 / 20.19R |
| Without unknown-mask signals [added] | 93 | 0.89R | 2.78R | 20.19R |

The largest is Generator 12-10, GEN-261021-02-BarRngATRge0p14-...-long: 25 of its 55 entries came in the poll just before a closed-R stop.
That poll was 167 s before the stop, not 60 s. The next largest (Testing A 12-10, NM-AR-AM-gapdown-capitulation-long) lost all 21 entries to a 348 s gap. In both the width comes from "one poll earlier" alone, not from the 0.10R or 0.25R shifts, so the largest widths come from bursts of entries and slow polls.
These are widths, not gains or losses, and are not summed (rule 26). The "all" row is on the low side: 24 of its days have a version without R, which is left out (15 of them then read 0).

**4. Offline coverage.** A core later version adds a signal on 98 days; all versions have R on 74 (75.5%, line 50%). Of the 24 others, 6 are on 12-02 or 12-15 (no Yardstick exists) and 18 hold a signal
whose key was already taken, was first blocked by another rule, or has no usable price. Core versions release 471 different signals: 359 with an offline R, 112 without; 316 have an unknown mask.

**5. S5 [added]** (closed lots booked at once): the latch time moves on 62 setup-days, the list changes on 4, all already knife days. The booking gap is common but rarely changes a list.

## Files
- `days.csv.gz`: 10,820 rows, setup-day x version (R0, S1-..S4+, S5). "-" = earlier, "+" = later. `total_r` = `live_r` + `offline_r`, blank when `covered` = 0. `n_added` = released signals admitted, `n_added_no_yard` = of them without R;
  masked, no-trade and repeat releases have their own columns. `latch_i` -1 = no stop. `stop_day` = Live refused at least one signal. `knife` = core set. `live_total_r` = the baseline.
- `days_nounknown.csv.gz`: the same without unknown-mask signals, **only for the 177 stop days**; take all other days from `days.csv.gz`.
- `changed_lots.csv`: every lot added or removed per version, R, source (Live / offline / none).
- `results.json`; `sim.py` (about 90 s); `verify.py` (latch recomputed another way: the same lots on S2, S3, S4 earlier; later releases agree up to the added-trade feed).

## Limits
- "One poll" is not always 60 s: one poll earlier is a median 60 s (90th percentile 162 s), one poll later a median 124 s (198 s). S1 later, the biggest part of B1, is thus about a two-minute shift.
- An added trade counts in the stop only once closed (no path for its open loss), so later stops come late and the range is wide on that side.
- Lot cap, burst count, account halt and reactions of other setups are not modelled.
- For closed-R stops (Generator, 12-02) a 0.10R or 0.25R mark error overstates the doubt; kept in as planned.
- First run left unknown-mask signals in the no-unknown reading on 12-02 and 12-15 (98 days); fixed to 93. No planned number changed.

Configurations: 9 planned (7 core + 2 S4) + S5 + no-unknown mask = 11. Rule changes in the window: ARENA 12-02; HALT-SCALE-1202 from 12-03 (stop counts open losses in Testing A-H, not the Generator); lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
