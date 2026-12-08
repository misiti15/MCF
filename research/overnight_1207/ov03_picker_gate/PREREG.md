Educational only — not financial advice

# OV-03 "Picker + gate together" and OV-04 "Who does the gate hurt?" — pre-registration (2026-12-08, before any score)

Research only. No config / setup / ledger / assignment change, no PR, no orders. The Compass gate is a GUARDRAIL
category (day-type on/off switch, CLAUDE.md rule 26): this is analysis of the already owner-approved, frozen forward
shadow (research/forward/compass_gate/RULE.md, frozen 2026-11-19). Nothing here proposes a live switch; any use needs
the owner. The frozen rule's own pass bar (>= 15 forward sessions) is untouched and NOT scored here.

## Data (labels per docs/GLOSSARY.md: all numbers are **Live** paper trades unless marked)
- Trades: every non-Graveyard account journal, run 1 closed lots, R after costs on the LR8 basis
  (`mcf.report.c20.read_journals` -> `mcf.costs.cost_r_lr8`), identical signals once — the exact input of the
  $100k account test (`mcf.report.primary_candidates.account_sim`, code from origin/claude/intraday-trading-system-witis4).
- Gate tag per trade: the frozen rule reproduced from its own outputs — gate timeline from research/forward/compass_gate/days.csv
  (built from recorded `mcf-data-compass` marks; missing marks recomputed with `compass_live.compute` per RULE.md 1 —
  "recomputed" counts shown per session), exposure = side x `shadow.beta_sign(symbol)`; blocked = gate side set and
  exposure == -side at the entry minute. Cross-checked against forward.csv `blocked`.
- Windows: **FWD** = 2026-11-20..2026-12-07 complete regular sessions (10; 11-27 half day excluded per COMPASS-HALF) =
  headline. **SEEN** = 2026-11-06..11-19 (10 sessions, seen before the freeze, reported only). No Compass marks exist before
  11-06 on mcf-data-compass, so no further extension (no reconstructed marks beyond what days.csv already holds).
- Rule changes inside the windows (research/ledger.jsonl): 11-23 BRAKE-BURST / ST7 out of Primary; 12-02 ARENA (Primary ->
  Testing H, one rulebook, -2R per-setup stop everywhere); 12-03 HALT-SCALE-1202 (LATCH-OPEN, halt removed in testing);
  SEEN window: 11-12 LR3/LR8, 11-17 TSZ1, 11-19 Epoch 1. Trade sets before/after differ.
- Locked block 2024-11-01..2025-02-28: not touched (live data only).

## OV-03 grid (configs counted: 3 book comparisons; risk levels are a sensitivity, not selection)
- Books (walk-forward, picked each Monday from lots BEFORE that week only, `primary_candidates._wf_proven`, unchanged):
  every live setup / top 10 / top 5. Each book: ungated vs gated (blocked trades removed before the sim).
- Engine: `primary_candidates._sim_book` unchanged ($100,000 start, 1R = risk% of start-of-day balance, 4x buying power,
  compounding). Headline risk 1%; 0.5% / 2% shown. Each window starts fresh at $100k. Note: the sim frees buying power
  when trades are blocked (second-order effect the frozen rule's R tally does not model); both are reported.
- Report per book x {ungated, gated} x window: final $, max DD %, green sessions / sessions, trades, total R, R/trade,
  day-clustered t (per-session R), avg R w/o best day, avg R w/o top 2 days, best-day share; and the paired per-session
  difference gated - ungated (sum, day t, best-day share of the gain, w/o best day).
- Baseline (null): 1,000 random-side gates — same per-session flip times as the real timeline, side drawn by coin flip
  per session — percentile of the real gated-ungated difference.
- Verdict for "pick beforehand + stand aside": PROMISING if the gated top-10 AND top-5 books are > $100k at 1% on FWD with
  R/trade > 0 after costs, the paired gain day t >= 2 and best-day share < 50%; PASS not available (< 15 sessions, frozen bar
  not yet due). FAIL if gated books still lose money on FWD. Else INCONCLUSIVE.

## OV-04 (part A, descriptive, pre-declared now)
- Per family (pooled accounts, forward.csv R basis = RULE.md section 4, the basis of the 31 better / 11 worse count):
  dR = -(sum of blocked R) on FWD. List every worse family with n blocked, blocked avg R, dR, side mix, gate side mix.
- Mechanism cuts (descriptive, all on FWD blocked trades, worse vs better families): long/short, exposure, instrument class,
  gate side (UP/DOWN), minutes since the gate was set, whether the latest W60 mark at entry was still confirmed on the gate
  side ("fresh") or had faded to leaning/mixed ("stale"), entry hour, and the session's close side.
- The ONE remedy is declared in part B below, after the descriptive cuts and BEFORE it is scored. Because the remedy is
  chosen after seeing FWD cuts, its FWD numbers are seen-data and can only rank as a lead; confirmation needs the
  2-year Compass history (if a tagged 2-year trade library is available within budget) and its own forward count.
