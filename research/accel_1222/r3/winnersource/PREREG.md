# PREREG — winnersource: P(not-BAD | reps arrival) by SOURCE (2026-12-23)

Educational only — not financial advice. Written BEFORE any by-source table was computed.
Source: Live paper (run 1), LR8 R after costs, 10-06..12-21 (truth folder, read-only). No Shadow / What-if / 2-year.

## Disclosure of what was seen before writing this
- The brief's hint: GEN ~9/31 not-BAD vs non-GEN ~11/98 (and r2/deflatedscreen: verdicted GEN 22 BAD / 9 not-BAD).
- Family counts of verdicts.csv (no outcomes by family), setup-id list, ledger titles for a few prefixes.
- So the primary contrast is a CONFIRMATION of a known hint, not a blind discovery; the hold-out checks below
  (by-setup test part, out-of-time forward blocks) are what can make it firm.

## Source definitions (frozen, from setup id; regex applied in order)
- COPY: id matches `-(FD|WB\d+|RQa-\d+)(-|$)` (Workbench / -FD / Remedy-Q copies of a parent). Any GEN copy -> COPY.
- GEN: family == GEN (Setup Generator picks, incl. GEN-FILL), not a copy.
- Everything else = non-GEN original; secondary breakdown:
  - LEGACY (MarcoFlow-era / owner-directed early): heat_fade*, exhaustion*, orb20*, intraday_momentum, MF1-5, NS1-5
  - SWARM (research-swarm lab setups / near-miss admissions): ST1-8, ST7Q, RW1-7, RW3S, RW6G1, L3, NM-*, NM1, LD1-8, NS3V1
  - CWT (CWT04/05/09/12/13/14 mechanism catalogue)
  - ADMIT (later research/outside admissions under the testing-admission rule: ULT-*, ETFDISP, C5, SR-*, IDX*, BEG-*, LIQ-*)
- Graveyard return (flag, not a source): setup seated in a testing account on some date AFTER a date seated in graveyard
  (seats.csv). Descriptive only.
- "Move-Hunt-derived" and "scout/backlog" cannot be separated from ids reliably; ADMIT is the closest bucket (stated).

## Unit and outcome
- Arrival = setup reached the reps gate (verdict in {BAD, UNDECIDED, GOOD}; verdicts.csv). not-BAD = UNDECIDED or GOOD.
- PRIMARY contrast: GEN vs non-GEN (non-GEN = all others including COPY), not-BAD share per arrival.
- CIs: parent-group bootstrap (resample split.json `group`), 5,000 draws, seed 20261223. Also Fisher exact (reported).
- Era of arrival = reps_met_date < 2026-12-02 (PRE) or >= (ARENA).

## Confound checks (pre-registered, all reported)
- C1 time-matched verdict: recompute the verdict on the record truncated at reps_met_date (everyone judged at the
  same gate, so slow-verdict sources get no extra time to drift); same contrast.
- C2 era: contrast within PRE and within ARENA arrivals.
- C3 side: within short and within long; Mantel-Haenszel-style stratified difference (side x era strata, weights n1*n0/n).
- C4 copies: GEN vs non-GEN ORIGINALS only (COPY dropped).
- C5 seat-time: stratify by tercile of reps_met_seat_sessions.
- C6 logistic: not-BAD ~ GEN + short + ARENA + COPY (reported, descriptive).

## Continuous outcome (more power)
- K1 per-setup Live avg R (full record), setups with >= 30 trades; GEN minus non-GEN difference of setup means,
  group bootstrap CI. Also avg R w/o best day.
- K2 FORWARD blocks: r2/predledger block_rows.csv (7 non-overlapping 7-session forward blocks; scored rows only:
  >= 3 forward active sessions and >= 5 trades). GEN minus non-GEN in mean f_avg, by era (pre_arena / arena) and pooled;
  setup-cluster bootstrap. Source is a fixed attribute; forward windows are outcome-only.

## Efficiency
- E1 winners per seat-session: not-BAD count / testing-account seat-sessions spent by all setups of the source
  (seats in testing accounts, Graveyard excluded); also arrivals per seat-session. Bootstrap by group.

## Hold-outs
- H1 by-setup: split.json test part only (the primary contrast and K1 recomputed there).
- H2 out-of-time: setups first seated >= 2026-11-15 vs earlier is NOT used for verdicts (none can arrive); instead K2
  ARENA blocks (12-01, 12-10 as-of) are the out-of-time check.

## FIRM bar (all required)
1. Primary not-BAD-share difference GEN - non-GEN: group-bootstrap 95% CI excludes 0 in BOTH eras, OR the era x side
   stratified pooled difference CI excludes 0.
2. Same sign under C1 (time-matched) and C4 (originals only).
3. Same sign in K2 forward-block avg R difference, pooled over all blocks (and reported per era).
4. Same sign on H1 (by-setup test part).
5. Error stated: not-BAD n per cell, Wilson CIs, and what share of non-GEN not-BAD arrivals a GEN-first seat mix would delay.

## Configurations (counted)
1 source scheme, 1 primary contrast, 6 confound checks, 2 continuous, 1 efficiency, 1 hold-out recompute = 12.
Anything added later is labelled [added] and counted.
