Educational only — not financial advice

# PREREG — B1 up-day short edge (Explorer-B, 2026-12-23)

Written before any score of this study was computed. Already known (GEN-POOL-1222, same data): 6 of 111 pool shorts are
positive on up days (POOL1222-006, -117, -128, -144, -166, -188), and their definitions. Already failed and NOT repeated:
weakness / laggard / news-drift / hedge-pair shorts (research/bdi/upshort_1222, r2, r3, 1222/NNGF: 0 of 65).

**Observation that motivates the study:** all 6 carry a market-ALREADY-UP entry condition (spy_fo, qqq_fo or breadth high) and
most sell a stretched name. In pool.csv 28 of 111 shorts have such a condition: 6 of those 28 are up-day positive, 0 of the other 83. Two rival explanations:
- **Artefact:** a short that only trades in an up tape has most of its trades on up days, so the pool's own "overall avg > 0"
  filter forces up-day avg > 0. With 66,000 specs a few would pass by luck.
- **Mechanism ("spent buyers"):** once the tape is already up and a name has run beyond its opening range, late buyers are
  exhausted and SPY's remaining move is small, so the fade is not fighting the drift.

## Data and basis
Source for every number: **2-year screen** (generator panel; 5-min bars 09:50-15:00, first qualifying bar per symbol-day; 1R = 0.25 x
daily ATR) unless labelled Live. FIT = open days <= 2025-12-31, VALID = 2026-01-01..2026-12-22. Both windows were already
seen by the generator pool, so neither is a clean holdout for the 6. Locked 2024-11-01..2025-02-28 never read (asserted).
Costs: production-cost R minus an LR8 top-up in R: (1.4 bp borrow + SEC fee, plus 3 bp on every stop fill) / (0.25 x daily ATR in bp).
Stop fill = panel r <= -(stop size). This is at least as strict as LR8. Day type (after the fact, reporting only): SPY 09:50 -> close, up > +0.3%, down < -0.3%.
**Up tape** (known at entry) = spy_fo > 0.25. It is an entry condition of new setups, not a day-type switch on existing ones.

## Part 1 — are the 6 real? (audit)
1a. Reproduce the pool shorts (panel cost basis, avg R within 0.005 where the data end date matches), then re-cost.
1b. Fresh random specs from the generator's own `random_spec` (seeds 2026122351..56, 3,000 each, shorts only kept). For shorts with an
    up-context condition (spy_fo / qqq_fo / breadth / breadth_open ">"), and separately for all other shorts:
    share with up-day avg > 0 before and after the tier-1 filter; Spearman of FIT up-day avg vs VALID up-day avg; VALID up-day avg of those
    with FIT up-day avg > 0 (>= 30 up-day trades in FIT and >= 15 in VALID) vs the rest.
    **Real if** the FIT-selected group's pooled VALID up-day avg is > 0 with day-clustered t >= 2. **Artefact if** it is <= 0.
1c. POOL1222-006 plateau: or_high_dist_atr {0.3,0.42,0.55} x range_exp {1.4,1.6,1.8} x spy_fo {0.25,0.5,0.75}, exit holdtr (27 cells).
    Plateau if >= 20 of 27 are positive overall AND on up days in VALID.

## Part 2 — what separates them (mechanism)
2a. Prediction: on up days, SPY's move from entry to close is much smaller for the 6 than for the 91. Report both, and regress up-day avg R on it across the 111.
2b. One-factor cuts in the up tape at fixed decision bars (10:00, 10:30, ... 15:00), short, exits t1s1 and hold, adv20 >= $95M. Terciles cut on FIT.
    10 factors: time bucket, ret_since950_atr, or_high_dist_atr, relative strength (fromOpen - spy_fo), gap, range_exp, rvol_day, bars_since_hod,
    atr_d_pct, sector (sector_map.csv). Score: up-day top-minus-bottom excess over the same-minute random short; a factor counts only if
    FIT |t| >= 2.8 (0.05/10) and VALID has the same sign with |t| >= 2.

## Part 3 — new setups (12 configs: 4 ideas x exits t05s1, t1s1, holdtr)
All: short, up tape at entry, adv20 >= $95M, first hit per symbol-day. Round-number thresholds fixed now:
- **S1 CLIMAX** 09:50-11:00: or_high_dist_atr >= 0.5, range_exp >= 1.5, upper_wick >= 0.5. A wide bar far above the opening range that is rejected: last buyers.
- **S2 STALL** 11:00-14:00: ret_since950_atr >= 0.5, bars_since_hod >= 3, ret3 < 0. A leader that stops making highs while the tape is still up: buyers are done.
- **S3 SPENT** 14:00-15:00: fromOpen_atr >= 1.0, day_vs_prev_range >= 1.25, ret3 < 0. The day's normal range is used up; holders take profit into the close.
- **S4 THIN** 10:30-14:00: bear_div == 1, fromOpen_atr >= 0.5, rvol_day <= 1.0. A new high on weak momentum and no unusual volume: no news behind it.

**PASS** (every item): FIT and VALID avg R > 0; day-clustered t >= 2.87 (two-sided 0.05/12); avg R w/o best day > 0; best-day share < 50%; up-day avg > 0 in FIT
and VALID and > 0 w/o the best up day; above the 95th percentile of 200 random same-minute draws.
**PROMISING**: avg R > 0 overall and in VALID; w/o best day > 0; up-day avg > 0; excess over the same-minute random short > 0 in FIT and VALID. Otherwise **FAIL**.
Admission wording (owner 11-19) is checked separately; "really bad" = avg <= -0.05 with t <= -2, or < -0.03 on every test.

## Part 4 — Live cross-check (descriptive, no config)
Arena shorts from the mcf-data* journals (read only, no Graveyard, LR8 basis, duplicates once): up tape at entry vs not, by day type and stretch. No verdict from < 15 sessions.

## Part 5 — fill stress
Finalists (best FIT config per idea) and POOL1222-006 re-run on 1-minute bars: entry at the next minute's open and one minute later, stop first inside a bar.

## Counting
12 new setup configs + 27 plateau cells + 10 factors x 2 exits, all reported. Fresh random specs are a null distribution: none may be proposed as a setup. Skeptics try to break every
conclusion before it is written. Any change after this commit goes in a dated ADDENDUM and is labelled post hoc.
