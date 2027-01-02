Educational only — not financial advice.

# WK-09 item 2 — split-half re-run (independent script `splithalf.py`)

Source: **Live**, every account incl. the Graveyard, 2026-10-06..2026-12-31 (61 sessions), LR8 R after costs on one
basis, setup id pooled over accounts. Eligible: ≥ 30 lots and ≥ 10 traded days = **171 setups** (same count as the
12-31 review), 44,056 lots. Configurations: 1 (two splits, both shown). Rule changes inside the window: LR8 11-12,
Epoch 1 11-19, ARENA 12-02, HALT-SCALE 12-03, ROT-B8 / seat fills 12-28 (halves mix them: odd / even evenly,
first / second not).

| split | rank corr, trade avg | rank corr, day avg | positive half → other half positive | negative half → other half positive | gap | reading |
|---|---|---|---|---|---|---|
| odd / even days (the original cut) | **+0.089** | +0.149 | 30.2% (26 / 86) | 23.4% (60 / 256) | 6.8 pts | stands (< +0.10 and within 10 pts) |
| first / second half of each setup's days | +0.106 | +0.128 | 35.3% (30 / 85) | 21.4% (55 / 257) | 13.9 pts | misses both bars, narrowly |
| odd / even, both halves ≥ 30 lots (131 setups, descriptive) | −0.003 | +0.059 | 14.8% (8 / 54) | 22.1% (46 / 208) | −7.3 pts | |
| first / second, both halves ≥ 30 lots (132 setups, descriptive) | −0.030 | +0.032 | 21.4% (12 / 56) | 21.2% (44 / 208) | +0.2 pts | |

**Verdict by the pre-registered reading: the original finding STANDS** on the cut it was made on (odd / even), but
closer to the line than first reported (review: −0.04 / +0.17, 30% vs 29%; this run: +0.09 / +0.15, 30% vs 23%; the
difference is most likely how the days were numbered and the cost basis before 11-12). The first-half / second-half
cut lands just over both bars (+0.106, 13.9 points), so the honest wording is: **a setup's own half-record carries
little to no information about its other half; at most a faint persistence (rank correlation about +0.1), and none at
all among setups with ≥ 30 lots in each half.** Only about 1 half in 4 is positive at all (25%).

What it means: a single setup's 30-lot record is mostly noise, so seat decisions should lean on pooled evidence
(family / class, mechanism) and on what gets seated, not on one setup's short record. That is why the class list is
frozen and scored forward (CLASS_FREEZE.md) rather than used now. Nothing live changes.

Files: `out/splithalf.json`, `out/splithalf_odd_even.csv`, `out/splithalf_first_second.csv`.
