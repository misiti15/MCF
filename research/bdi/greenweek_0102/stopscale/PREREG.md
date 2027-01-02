Educational only — not financial advice

# GW12 stopscale — cost per R from tight stops (PREREG, written 2027-01-02 before any multiplier was scored)

BDI green-week wave. Research only: no config / setup / exit / rule change; proposals only. Locked block never read.

## Question
GW4 (grossedge/NOTES.md): friction ≈ 0.10R per lot (spread ≈ 0.070R inside journal "gross" + LR8 0.032R), mostly through
tight stops; pre-friction edge ≈ +0.061R. If the same entries used a wider stop, with target and trail scaled the same way
and size cut so $ risk stays constant, does net R after costs per unit of risk improve?

## How this differs from prior work (cited, not repeated)
- B17 (research/explorer/2026-12-27-B-stop-size/NOTES.md): generic chart events + random minutes, hold to 15:55, 0.25 → 0.5 /
  1.0 ATR; FAIL: extra move −0.4 / −0.7 bp, R "improvement" is 97% the bigger 1R; in our accounts the ~$500 slot sets
  shares, so wider = more $ at risk. HERE: the arena's own Live entries, each setup's own target / trail / time stop scaled,
  size cut 1/m (risk-constant), x1.25 / x1.5 (the practical range).
- STOPX-1127 (research/stopx_1127/REPORT.md): close-confirmed stops, not width; 0/3 passed.
- T1 exit study 10-06 (489 configs, none) and giveback_1119 / 3,836 exit rules: exit shape, not stop width with risk held.
- Workbench menu part "R unit x1.25 / x0.8" (E-r-wide / E-r-tight) was screened on FIT sessions for every WB-TOP30-1204 /
  WB-TOP25-1216 parent; Leg B below tabulates it (existing numbers, no new scoring).

## Leg A (new) — exit re-walk of Live ARENA entries (label: "Live entries, exits re-walked on 1-minute SIP bars")
- Lots: journal run 1, closed, every non-Graveyard account (Testing A–H + Setup Generator), 2026-12-02..12-31 (21 sessions;
  load.py = GW4's loader keeping meta). A–H subset reported for GW4 parity.
- Bars: GET-only Alpaca SIP 1-minute, split-adjusted (research/workbench/wb_top25_1216/code/fetch_new.py), lot days only.
- Engine: the Workbench 1216 vectorised walk (research/workbench/wb_top25_1216/code/walk.py: stop first with gap-through at the
  worse of open/stop, target only when traded through by $0.01, trail, time stop, SPY exit, flat 15:55), copied as
  walk_ss.py with ONE change: a per-lot end minute (live forced-flatten minute when the Live exit was "flatten" before 15:50;
  else 15:55). Not a new simulator (ENG1-A); labelled as above.
- Entry = the Live fill price; walk starts at the fill minute. Stop / target from the journal row. Per setup block
  (live trunk config): trail (geom holdtr or trail_r: 1R behind best once +1R), time_stop_min (tstop_r = time_stop_min_r or
  99 as wbcore), spy_exit_pct. be_at_r (2 blocks) not modelled (noted).
- Configs (pre-registered, 3 per setup, 2 scored against baseline): m ∈ {1.0, 1.25, 1.5}. stop_m = entry − side·m·|entry −
  stop|; target_m = entry + side·m·|target − entry| (none stays none); trail trigger / distance and time-stop R threshold in
  R of the new risk (same R values); time stop minutes, SPY exit %, flatten minute unchanged; shares_m = shares / m (float;
  $ risk constant; cap_qty never binds because shares fall).
- R: gross = side·(exit − entry)·shares_m / ($ risk); costs = mcf.costs.lot_costs (LR8 live model, exit kind stop / target /
  market from the walk) on shares_m; net = gross − cost/$risk. Baseline is the m = 1.0 RE-WALK (paired), not the journal.
- Parity (infra gate, m = 1.0 only, checked before any m > 1 number): re-walk vs Live journal on the same lots: exit-kind
  match ≥ 80% and pooled avg gross R within 0.03R, else Leg A is reported as INFRA with the mismatch. One entry-minute
  choice is allowed in parity (fill minute vs fill minute + 1), picked on m = 1.0 match only.
- Not modelled (stated): signals the 0.15R cost filter blocked at m = 1 that a wider stop would let through; spread gates;
  −2R latch / halt path changes except as below; borrow; integer share rounding.

## Metrics (per m vs baseline; every setup with ≥ 30 lots; also pooled)
Δ avg net R, Δ avg net R w/o best day, Δ day-clustered t (and the day t of the paired Δ), avg R w/o top 2 days, best-day
share (mcf/analytics/robust.py where it fits). Remedy rule: how many setups improve / worsen and by how much.
Decomposition: "just smaller" benchmark = baseline net R / m (same exits, 1/m shares; the B17 effect); trade-change effect =
R_m − R_1/m, pooled with day t. Pooled daily R (sum of lot R per session) and green days out of 21, with the −2R per-setup
daily latch on closed net R re-applied per account in exit order for every config (m = 1.0 included) — SIMULATED.

## Pass bar (per m; all must hold)
1. Pooled paired Δ avg net R > 0 with day t ≥ 2.0.
2. ≥ 60% of eligible setups improve on Δ avg net R, and none worse than −0.05R.
3. Pooled Δ avg net R w/o best day > 0.
4. "Not just smaller": on lots of setups whose baseline net avg R > 0, pooled Δ avg net R ≥ 0 (for a winning trade set a
   smaller position alone lowers R, so only a real change in the trade can lift it), AND the pooled trade-change effect
   (R_m − R_1/m) is ≥ 0.
5. Half-split stability: criterion 1's sign holds in both halves (12-02..12-15, 12-16..12-31).
PASS = all 5 for a multiplier. PROMISING = 1–3 hold but 4 or 5 fails. FAIL otherwise. A PASS is a Workbench PROPOSAL
only (≤ 2 changes; WB2 hold + PROT exit items → owner).

## Leg B (existing numbers) — Workbench E-r-wide (x1.25) / E-r-tight (x0.8) on FIT Session replay (lab frames)
From research/workbench/wb_top30_1204/screen.json, screen_gy.json, wb_top25_1216/screen.json: per parent Δ avg R and Δ w/o
best day vs parent FIT; count improve / worsen; plus every copy scored on CHECK + 2-year backtest that contains an R-unit
part (results.json). Description only; configs already counted there.

## 2-year backtest leg
Attempted only if the lab frames exist on disk (research/history2y/data). They are not stored in any branch and a rebuild
needs several GB (disk ≈ 1–3 GB free): if absent, reported as INFRA, with Leg B's 2-year copy scores as the nearest evidence.

## Configs
Leg A: 3 multipliers (2 scored vs baseline) + 1 parity choice. Leg B: 0 new. Total new: 3.
