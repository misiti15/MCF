# RSHOD-WEAKTAPE-LONG — pre-registration (BDI 2026-12-11, written before any scoring)

Educational only — not financial advice.

**Idea (COVERAGE, C3-MECH stock-own-tape).** Mirror of the live Primary candidate GEN-261026-03 (Lunch New-Low Short on a
broad-up tape; whole Live record 58 tr / 11 days, avg R w/o best day +0.262). Mechanism: a stock breaking to a new high of
day at lunch while most of the market sits below its open, on buying flow, is showing its own demand (news, rotation in),
not the index's. Direction source = the stock against the tape, not the index or its group (the lesson of IDXLOW / PMTURN /
SECGAP, 12-08..12-10). Coverage target: the candidate group is short-heavy (12-11: 10 of 11 lots short) and its parent
screen loses on SPY up-close sessions (−0.089R); a long that pays on up-close sessions covers that.

**Rule (frozen).** Long on the first 5-minute bar closing 11:30–14:00 ET (generator window LUNCH) per symbol-day where
breadth_open < 0.5 (share of stocks above their open, lab context), flow3 >= +0.37, fromOpen_atr >= +0.78, new_hod == 1;
20-day ADV >= $150M; geometry holdtr (stop 1R = 0.25 × daily ATR, no target, 1R trailing stop once +1R, flat 15:55);
generator Spec('long','LUNCH','holdtr',150e6, conds above) = key e608e6266c84ebf5 (not in research/generator/registry.jsonl,
family not tried). Exact sign mirror of the parent; no threshold changed.

**Harness.** Setup Generator panel (mcf.research.generator.data.load; open 2-year lab frames, locked block 2024-11..2025-02
never read, live earnings blackout ±4 days removed, production + time-of-day costs, ×3 extended tier), evaluate() as the
generator screen (first qualifying bar per symbol-day; TRAIN = open months <= 2025-12, VALID = 2026-01 on; control = the
panel's random same-side entries). Engine label: 2-year screen (Setup Generator panel). Parent scored on the same harness
for comparison only.

**Configs 1** (new family, lineage N 1 → BAR90 day t >= 1.35).

**PASS (testing-arena suggestion; all must hold):** n >= 100 on >= 30 sessions; avg R > 0 after costs; day-clustered t >=
1.35; TRAIN avg > 0 and VALID avg > 0; avg R on SPY up AND down sessions > 0 (panel regimes); excess over random > 0 in
TRAIN and VALID; positive months >= 54%; avg R w/o best day > 0 and best-day share < 50%. Reported: w/o top-2 days, day t,
daily-R correlation with the parent, R on the parent's losing days.
**Near-miss:** avg R > 0, VALID > 0, coverage (up sessions > 0) but one other gate short → arena suggestion only (admission
rule "debatable, derived from GEN-261026-03"). Otherwise FAIL → backlog parked. No ledger entry, no live change, no owner
decision unless PASS.
