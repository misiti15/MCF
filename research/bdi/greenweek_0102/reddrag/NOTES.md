Educational only — not financial advice

# GW8 reddrag — who makes the red days, and what the rules already say

BDI green-week wave, built 2027-01-02 (overnight). Pre-registration: `PREREG.md` (committed before scoring). Scripts:
`load.py` (journals → lots), `drag.py` (everything below). Outputs: `out/result.json`, `out/drag_pooled.csv` (184 setups),
`out/rule_check.csv` (19 setups).

**Source.** Every R figure is **Live** (journal run 1, closed lots, LR8 R after costs, identical signals once), sessions
2026-12-02..12-31 (21 ARENA sessions), unless marked **SIMULATED**. Whole-record rule checks use every account incl. the
Graveyard (Graveyard journal head 12-31 16:00 ET). Locked block not read. Parity: pooled A–H −266.1R / 6,670 lots,
week 12-28 −208.7R (= REVIEW.md); forward candidates book +43.3R / 538 lots (= the card's arena picked_before; 17 nights
recorded, 4 rebuilt).

**Rules in effect inside the window:** ARENA-U2 (12-02: −2R per-setup stop, −20R halt, 0.15R cost filter, 1R = 0.125%),
HALT-SCALE (12-03), Friday reviews 12-04 / 12-11 / 12-18 (FOOTRACE-EXIT / RETIRE-R3 moves from 12-07 / 12-14 / 12-21),
GEN-FILL-1221 seat fills, ROT-B8 / ACCEL-K12 / GY-MOVE-1228 (12-28), GEN-EXTRA (12-29 / 12-30), EXT-SL-1229 (12-30).
No review since 12-18 (FRIDAY-DATE card open).

## 1. The red days

- Pooled A–H: **5 green / 16 red** of 21. Red days sum −552.4R, green days +286.2R.
- Concentrated: the 5 setups losing most on red days carry 44% of the red-day loss, top 10 60%, top 20 83%
  (184 setups traded; 58 of them made money on red days, +220R).
- **RW7-gapdn-bounce-early-short-FD (Testing F)** alone: −126.5R on red days vs +55.5R on green days (23% of all red-day
  loss); a top-3 loser on **8 of 16** red days (12-02, 12-03, 12-17, 12-21, 12-22, 12-28, 12-29, 12-31).
- Forward Primary-candidates book (N = 10, picked the night before): 8 green / 11 red / 2 flat. Its red days are small
  (worst −11.1R); red-day R by setup: GEN-261020-10 ORBfailDn AM short −15.9 (but +56.5 on green days),
  **CWT14-failbrk-orl-p10-long-WB5 −14.0** (+6.0 green), GEN-261026-07 PM short −8.4 (0 green), GEN-261026-03 −7.5 (+22.0).

Per red day, top 5 losers (pooled A–H): `out/result.json` → `red_days_pooled` (account tag + R).

## 2. Drag score and the rule check

DRAG = share of red-day R lost − share of green-day R made. HEAVY = DRAG ≥ 0.02 and red-day R ≤ −5R: **14 setups,
−324.7R of red-day loss.** Whole live record (all accounts) shown; best-day share n/a when total ≤ 0.

| Setup (now) | DRAG | red / green R | Lots / days | Avg R | W/o best | W/o top 2 | Best share | Day t | Last 10 | Status under EXISTING rules |
|---|---|---|---|---|---|---|---|---|---|---|
| RW7-gapdn-bounce-early-short-FD (F) | .035 | −126.5 / +55.5 | 1,568 / 55 | −0.078 | −0.107 | −0.132 | n/a | −2.51 | −91.3 | **DUE — FOOTRACE-EXIT, held by open RW7-REEVAL** |
| ST7-rsi50dn-long-pm-t1s1-FD-WB1 (G) | .021 | −7.0 / −2.2 | 31 / 17 | −0.545 | −0.641 | −0.702 | n/a | −1.94 | −7.9 | **DUE — FOOTRACE-EXIT** |
| CWT14-failbrk-orl-p10-long-WB5 (D) | .065* | −4.9 / −16.1 | 532 / 28 | −0.006 | −0.023 | −0.047 | n/a | −1.71 | +6.9 | **DUE — FOOTRACE-EXIT** (new 12-31; candidates-book red-day drag −14.0) |
| RW7-…-FD-WB3 (GY) | .041 | −22.9 / 0 | 334 / 24 | −0.117 | −0.160 | −0.190 | n/a | −1.32 | −8.9 | DUE — RETIRE-R3 (already in GY: no A–H effect) |
| ULT-05-withgap-cont-short (GY) | .028 | −12.1 / −1.8 | 321 / 22 | −0.094 | −0.138 | −0.141 | n/a | −2.40 | −5.4 | DUE — RETIRE-R3 (already in GY) |
| ST7-rsi50dn-long-pm-t1s1-FD (GY) | .022 | −8.2 / −2.0 | 94 / 38 | −0.165 | −0.216 | −0.275 | n/a | −1.36 | −5.4 | Graveyard floor only (already in GY) |
| NM-HL-T75-pm-long (GY) | .021 | −5.3 / −3.3 | 107 / 30 | −0.137 | −0.174 | −0.218 | n/a | −0.77 | −10.1 | Graveyard floor only (already in GY) |
| GEN-261026-07 PM short (A) | .041 | −40.7 / +9.2 | 462 / 17 | +0.146 | −0.070 | −0.100 | 140% | 0.12 | +62.9 | NOT DUE (avg R > 0, t 0.12) — keep getting reps |
| L3-gap-slope-fromopen-FD (H) | .030 | −16.6 / +0.1 | 647 / 50 | +0.018 | −0.035 | −0.098 | 264% | −1.85 | −18.0 | NOT DUE (avg R > 0 by +0.018; the other 4 EXIT tests hold) |
| GEN-261027-10 (D) | .022 | −13.5 / +0.6 | 313 / 14 | +0.041 | −0.208 | −0.250 | 447% | −0.03 | +45.3 | NOT DUE (avg R > 0) |
| GEN-261023-09 ORBfailDn LATE (E) | .030 | −8.6 / −4.3 | 175 / 8 | −0.004 | −0.059 | −0.085 | n/a | −0.24 | −0.7 | NOT DUE (t −0.24) |
| GEN-261022-05-WB2 (C) | .036 | −20.0 / 0 | 33 / 3 | −0.606 | −0.610 | −0.856 | n/a | −3.85 | −20.0 | NOT DUE (2 active days; WB < 15) |
| GEN-261227-01 OPEN long (A) | .031 | −17.1 / 0 | 21 / 3 | −0.814 | −0.785 | −0.671 | n/a | n/a | −17.1 | NOT DUE (below reps) |
| GEN-261220-02 (D) | .026 | −14.3 / 0 | 14 / 2 | −1.021 | −1.002 | n/a | n/a | n/a | −14.3 | NOT DUE (below reps) |
| GEN-261027-03-…-WB1 (E) | .021 | −11.9 / 0 | 19 / 3 | −0.625 | −0.721 | −0.680 | n/a | −4.47 | −11.9 | NOT DUE (10 active days; WB < 15) |

\* CWT14-WB5 is not "heavy" by the red-R cut (−4.9R) but has the highest DRAG (it lost on green days); listed because
it is on the exit list and is the 2nd-largest red-day drag in the candidates book.

Forward-book red-day contributors (all NOT DUE, positive records): GEN-261020-10 (+0.232 avg, w/o best +0.070, w/o top 2
+0.013, best share 73%, t 1.73; also Compass-shaped: ≥ 15 lots/session with ≥ 3 days ≥ +10R), GEN-261026-03 (+0.357,
+0.164, +0.066, 60%, t −0.20), GEN-261021-01 (+0.210, +0.151, +0.073, 41%, t −0.21), GEN-261022-02 (+0.016, −0.070,
−0.112, 451%, t 0.64).

**Cross-check:** my FOOTRACE-EXIT set over every setup now in Testing A–H + Gen equals `docs/live/footrace.json`
exit_review exactly (4: the three above + GEN-261125-09, Gen, no A–H lots); RETIRE-R3 hits match its retire_review
(all 7 in the Graveyard). No disagreement. Active days here come from the code-branch `arena_reps.json` (RW7 49 vs 58 in
footrace.json; both ≥ 15, no status changes).

**RW7-REEVAL, counted as the owner's 12-11 condition was relayed ("keep 3 sessions; green 2/3 → keep 5 more; green 3/5 →
re-evaluate"):** window 1 = 12-11 −3.6, 12-14 +18.3, 12-15 +11.3 → **2/3 green → keep 5 more**. Window 2 = 12-16 −4.5,
12-17 −7.9, 12-18 −3.5, 12-21 −3.6, 12-22 −13.1 → **0/5 green**, so the "green 3/5" bar was missed at 12-22. After it:
12-23..12-31 six sessions, **0 green, −63.1R**. (Whether a miss means "move" or "re-ask" is the owner's call; the card
is still open.)

## 3. SIMULATED green days with the already-due exits removed (never "the rule cost us R")

| Run | Removed | Sessions | Green before → after | R before → after | Removed lots / R / day t |
|---|---|---|---|---|---|
| **S2 walk-forward (headline)** | RW7-FD only (the one name on exit_review after the 12-18 review, kept by the open card), from 12-21 | 8 | **1 → 3** | −235.2 → −155.4 | 218 / −79.9 / **−2.19** |
| S1 hindsight, in-sample | the 3 A–H setups due now (RW7-FD, ST7-WB1, CWT14-WB5), all 21 sessions | 21 | 5 → 8 | −266.1 → −164.8 | 803 / −101.3 / −1.77 |
| S1 forward candidates book | same 3, hindsight | 21 | 8 → 9 (red 11 → 10) | +43.3 → +51.3 | — |

- S2 flips: 12-28 −1.6 → +0.7, 12-30 −0.4 → +0.3. Both are near-flat days made barely green; 12-31 stays deep red
  (−161.8 → −122.2). Per removed setup (S1): RW7 flips 3 red → green, ST7-WB1 1, CWT14-WB5 1; none flips green → red.
- The S1 variant that also drops the two RETIRE-R3 Graveyard names shows 5 → 9, but those lots were taken when the setups
  were still in A–H; they no longer trade there, so it is not counted.

## Verdict: PROMISING (per PREREG: S2 adds ≥ 1 green day with removed R < 0; day t −2.19)

- The rules already on the books cover the biggest single red-day maker: RW7-FD is due under FOOTRACE-EXIT and has
  been since 12-04; only the open RW7-REEVAL card (and no review since 12-18) keeps it trading. The owner's own 12-11
  re-evaluation bar (3/5 green) was missed 0/5.
- Two more A–H setups are due (ST7-WB1 in G, CWT14-WB5 in D). Everything else with heavy drag is NOT due: either below
  reps (4 new generator / WB seats, 2–10 active days) or positive avg R (GEN-261026-07, L3-fromopen-FD, GEN-261027-10) —
  these simply keep getting reps under the existing rules.
- Honest size: the due exits remove about −80R over 8 sessions (S2) but turn only near-flat days green; they do not fix
  the afternoon-short / tape days (12-31). Green-day lift S2: +2 of 8 sessions (≈ +1 per week) on thin margins; S1
  hindsight +3 of 21.

## For the FRIDAY-DATE card (evidence only; the owner decides)
- No new rule. Applying the existing review (FOOTRACE-EXIT 4, RETIRE-R3 7, GY-LIFE 1) is exactly what the card asks.
- Losing-day rule (owner 11-23): this is a rule-based review item, not a losing-day ask.
- GEN names leave only with owner consent (rule 20) — none of the 3 A–H due names is a GEN setup; GEN-261125-09 (Gen) is.

Configurations: 1 drag definition, 1 heavy cut, 5 rule checks, 2 pre-registered simulations (+ 1 forward-book and 1
all-RETIRE S1 variant reported for completeness). Nothing else tried.
