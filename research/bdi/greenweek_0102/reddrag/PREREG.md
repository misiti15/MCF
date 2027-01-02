Educational only — not financial advice

# GW8 reddrag — who makes the red days, and what the existing rules already say (PREREG, written before any per-setup number)

BDI green-week wave 2027-01-02. Research only: no config / setup / rule / seat change; no new rule proposed. Evidence for
the owner's pending FRIDAY-DATE card (docs/live/decisions.json). Not a duplicate of WK-01 (that task re-runs footrace /
KQ-12 market-adjusted rows for the 12 listed names); this study starts from the RED DAYS and asks which setups make them,
then checks those setups against the rules as written. Cites, does not repeat: GW4 grossedge PREREG (C2 gross-negative
list), REVIEW.md 1 (week's losers table).

## Data (Live only)
- Journal run 1, closed lots, LR8 R after costs (mcf.costs.cost_r_lr8), identical signals once
  (strategy|symbol|date|entry minute, as mcf.report.c20.read_journals). Journals: the 9 non-Graveyard DBs fetched
  01-02 ~01:22 UTC (same copies as GW4/GW5) + the Graveyard journal (origin/mcf-data-graveyard head 12-31 21:00 UTC),
  used only for whole-record rule checks.
- Window: ARENA sessions 2026-12-02 .. 2026-12-31 (21 sessions). Locked block never read.
- Parity gate: pooled A–H (all non-Graveyard accounts except Gen) window net R must match REVIEW.md (−266R since ARENA,
  −208.7R week 12-28) within ±2R, else INFRA.

## Books
- POOLED A–H: every lot of Testing A–H (keys primary, testing, testing2, explore1, livelab, testingd, testinge, testingf).
- FORWARD PRIMARY-CANDIDATES (N = 10): each session scored with the group picked the night before
  (mcf.report.primary_candidates.pit_members, the card's own membership_log; "rebuilt" where the log has no night), lots of
  every non-Graveyard account incl. Gen. Parity: the card's arena picked_before (+43.3R, 538 lots) within ±2R.
- Red day = book's session net R < 0; green = > 0.

## Per-setup drag (POOLED A–H; setup pooled across A–H accounts)
- red_R = setup R on pooled-red days; green_R = on pooled-green days.
- red share = red_R / (pooled red-day R total)  (positive = it lost money on red days).
- green share = green_R / (pooled green-day R total).
- DRAG = red share − green share (positive = more of the red-day loss than of the green-day gain).
- Columns: lots, days, total R, avg R, w/o best day, w/o top 2 days, best-day share, day t (robust.py conventions as
  mcf.report.footrace.setup_stats), red_R, green_R, DRAG, # red days on which it was a top-3 loser.
- HEAVY DRAG (fixed): DRAG ≥ 0.02 AND red_R ≤ −5R. Reported in full, plus the top-5 losers of each red day.
- Same per-day top-5 table for the forward candidates book's red days.

## Rule check (existing owner rules only; no new thresholds) for every HEAVY-DRAG setup
Whole live record (all accounts incl. Graveyard, identical signals once, as footrace.setup_stats); active days and signals
from docs/live/arena_reps.json (code branch head).
1. FOOTRACE-EXIT: ≥ 15 active days, ≥ 30 trades, avg R ≤ 0, w/o best day ≤ 0, day t ≤ −1.5; exemptions: rare /
   day-gated (< 0.5 signals per active day), ADMITTED_1120, Workbench copy < 15 active days (mcf/report/footrace.py).
2. RETIRE-R3: ≥ 20 sessions, ≥ 150 trades, w/o best day ≤ −0.10, last-10 R ≤ 0; never Compass-exempt.
3. Graveyard floor (rotation design / block-2): ≥ 15 active days and ≥ 30 trades, then 40+ trades, shrunk avg·n/(n+20)
   ≤ −0.10, w/o best day < 0, last-5 R < 0. (Proposal floor; owner decides; GEN setups leave only with owner consent.)
4. Compass exemption: ≥ 15 trades/session AND ≥ 3 days ≥ +10R together ≥ +40R.
5. RW7-REEVAL (owner 12-11 condition as relayed: keep 3 sessions; green 2/3 → keep 5 more; green 3/5 → re-evaluate):
   RW7's own daily R on 12-11/12-14/12-15 and 12-16..12-22, counted as written.
Status per setup: DUE (a rule lists it now; Friday review / FRIDAY-DATE would act), DUE-BLOCKED (due but held by an open
card), FLOOR-ONLY (proposal floor only; owner), NOT DUE (keep getting reps; say why: reps short / exempt / t too weak).
Cross-check: must agree with docs/live/footrace.json exit_review / retire_review; any disagreement is reported, not fixed.

## SIMULATED green-day count (never "the rule cost us R"; hindsight flagged)
- S1 (hindsight, in-sample): pooled A–H daily R over 21 sessions with the lots of every setup DUE now removed; green days
  before / after, total R, per removed setup: days where removing it flips red→green / green→red.
- S2 (walk-forward, the headline): only setups that were ALREADY on footrace.json exit_review at the last Friday review
  that ran (12-18, code-branch history of docs/live/footrace.json), removed from sessions 12-21..12-31 (the sessions the
  review would have governed). Green days before / after, R change, removed lots' R with day t.
- No pass bar for a tradable result (this is evidence prep). Verdict PROMISING if S2 adds ≥ 1 green day with removed-lot
  R < 0; FAIL if S2 adds none; report either way.

## Guardrails
"Books by green %" / smoothness: this is a measurement of existing exit rules, not a book choice. No new rule,
no threshold, no filter. Losing-day rule (owner 11-23): nothing here asks the owner to act on a loss; it reports which
automatic rules are already due.

## Configurations
1 drag definition, 1 heavy-drag cut, 5 rule checks, 2 simulations (S1, S2). All reported.
