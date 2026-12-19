# UP1218-GEN - Setup Generator batch with the SPY-OPN60 gate forced first (pre-registration)
Written 2026-12-19 BEFORE any spec is scored. Educational only - not financial advice.

Owner 12-18: "base newly developed long setups with that rule first, then go into the auto generation".
Gate status: DEBATABLE (Study A 0/240, Study B 0/46 passed). Used only as a pre-declared gate; every pick is ALSO
reported gate-off (same spec on the non-gated days) so the gate's on/off effect is visible. Not a proven edge.

## Gate (rule #1 of every spec)
SPY-OPN60: every SPY 1-minute close 09:30-10:29 > SPY 09:30 open (day flags: work/gate_days.csv, from Study A).
Entries only at 5-min bar close tod >= 1030. No entries 09:30-09:50 in any case. OPN45 fallback not in the grid.

## Engine / mechanism (existing generator, no new simulator)
`mcf.research.generator` (data.build_month, screen.generate/screen/rank/pick/evaluate, spec.random_spec) on the open
two-year lab frames, production costs (LR8-equivalent prod cost model of the generator: 1c + 1bps x tod mult, +2c stop,
x3 extended tier), first qualifying bar per symbol-day, day-clustered t, random baseline = same-date same-minute
universe mean (long, same geometry). Locked block 2024-11..2025-02 never read (lib refuses it).
The gate is applied as a fixed precondition: the generator panel is built from SPY-OPN60 days only (rows tod >= 1030).
Hence per_day = trades per GATED session; tier-1 band 1..40 trades per gated session (generator default band).

## Grid (fixed)
- side: long only (spec.SIDES patched to ("long",))
- windows: LAM 10:30-12:00, MID 11:00-13:00, LUNCH 11:30-14:00, PM 13:00-15:00, LATE 14:00-15:00
  (OPEN and AM removed: they start before 10:30)
- everything else = generator defaults: 1 context filter (spy_fo/qqq_fo/breadth/breadth_open default levels),
  1-2 triggers, 0-2 states, 6 geometries, ADV floors 20/50/95/150M, train-quantile thresholds, registry + prior
  families avoided, 3,000 random specs, seed 20261218, no Setup-lab seeds (--no-seeds).
- Splits: TRAIN 2024-10 + 2025-03..2025-12 / VALID 2026-01-01..2026-10-05 / FWD 2026-10-06..end (COMPASS-LEARN
  boundaries). The generator ranks on TRAIN + VALID only; FWD is reported once for picks, never used to pick.
- Ranking / tier / score: generator defaults (min 30 train / 15 valid trades).
- Pick: n = 15, all long, generator greedy pick with the overlap rule (max 0.60 vs every enabled lab setup of every
  account on sample months, and vs prior GEN setups + earlier picks on the gated panel). Sample months widened from
  the default (2025-06, 2026-03) to 2025-06, 2025-07, 2025-12, 2026-03 (12 gated sessions instead of 4) so the overlap
  check has gated days to compare on.
- KEEP = tier 1 AND overlap < 0.60 AND a stated mechanism (rule 26). Non-tier-1 picks are dropped.

## Reported per kept pick (not pass conditions; this is the Setup Generator exploration lane)
train/valid/FWD n, avg R, day t; avg R w/o best day, best-day share, avg R w/o top 2 days; excess vs random;
shrunk n/(n+150)*avg + 150/(n+150)*(-0.10); gate-OFF (non-gated days, same spec) avg R / t and gated-minus-ungated;
5-min live proxy gate (spy_fo > 0 at every 5-min close 09:50..10:30) agreement with the exact gate and proxy-gated
avg R. Each extra evaluation counted as a config.
