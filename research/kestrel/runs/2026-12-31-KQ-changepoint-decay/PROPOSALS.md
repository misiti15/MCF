Educational only — not financial advice

# KQ-07 Change-point detection for setup decay — PROPOSALS (nothing here is applied)

Run 2026-12-31-KQ. Kestrel proposes; it never applies. No setup, exit, config, rule, workflow, account, ledger or
backlog entry was changed by this run. Evidence: `NOTES.md` and `INTEGRATION.md` in this folder (verdict FAIL; 27
configurations = 20 registered + 7 post hoc). Every number is **Live**, R after **LR8** costs, arena setup x active
session; redraws use the 40 sessions before ARENA (2026-12-02: 1R halved, −2R per-setup stop), real alarms the
dates 12-07..12-23 after it.

**In plain words (3 lines).**
1. **No rule, alarm, monitor, dashboard column or setup change is proposed.** Change-point alarms were not
   meaningfully faster than a rolling average, and the real record had too few alarms to test.
2. Four measurement / tool follow-ups are added as open registry rows (KQ-28..KQ-31). None is a trade or a gate.
3. Three reading habits are offered for Kestrel studies (section C); one thing is deliberately not proposed (D).

## A. Rule, setup and model proposals

### A0. None
- **Evidence:** registered pair, planted −0.40R drop: change-point rule 0.44 active sessions slower than the
  rolling-10 mean (−0.68 to −0.22; 42 series). Like for like (post hoc): 0.5 to 1.2 sessions faster on a 12-14
  session wait; bar was 2.0. BOCPD 1 to 3 sessions slower. Real alarms (HOLDOUT): 0 and 1 against 8 needed; the
  one alarm G −0.142R, placebo p 0.126.
- **What it would need from the owner:** nothing. FOOTRACE-EXIT, RETIRE-R3, EXIT100, "−10R since admission" and
  PRIME-RULES probation are untouched.
- **What would have to be true to revisit:** real alarms followed by a worse record than look-alike setups (KQ-28),
  or a lead of at least 1.0 session in a design registered up front as change rule vs change rule with false
  alarms matched inside the timed window (today's post hoc reading: +0.45 to +0.66).

## B. Research follow-ups (added to REGISTRY.md as open lane-Q rows; measurement or tool only)

| row | one line | evidence line | needs from the owner |
|---|---|---|---|
| KQ-28 | Do real change alarms mean anything? One frozen re-read of the two primaries on new sessions, thresholds re-set on ARENA-era noise | 0 and 1 alarms on 267 monitored setup-sessions; 8 alarms need about 2,300 (about 110 more sessions) | nothing; a wait |
| KQ-29 | Change detection on family / mechanism averages instead of single setups | a single setup needs 302 sessions to show −0.10R; all 20 configurations caught −0.10R in 4-18% of worlds | nothing; scoped against explorer B59 and KQ-10 / KQ-21 first |
| KQ-30 | How much does "setups with a long record" bend a panel result? (tool) | setups cut before session 16 averaged −0.247R over their first 10 sessions vs −0.069R for those kept | nothing |
| KQ-31 | Day-to-day dependence of a setup's session R, by family and era | lag-1 −0.05 on Live; a synthetic +0.3 doubles every sequential rule's false-alarm rate (20-27% vs 10%) | nothing |

## C. Reading habits offered for Kestrel studies (wording for KESTREL.md is the charter keeper's / owner's call)

1. When two sequential rules are compared "at the same false-alarm rate", report the rate realised inside the timed
   window as well as the nominal one (here 5.3% to 8.8% for a nominal 10%; the lead halved).
2. Before a level rule is used as a baseline, state what it is told (the true level?) and re-check its false-alarm
   rate on the real levels (here 57% instead of 10%).
3. Count alarms that fire on a series' first monitored session separately (14 of 34 here); they carry no date.

## D. Not proposed, on purpose

- **A per-setup change alarm that acts** (early exit, bench, filter, sizing, or a message to the owner).
  **Rule 26 guardrail: ask the owner first.** Prior results against it: accel_1222 seqtest, reps2 SPRT and fastdec
  (a single record cannot call a level early; about 155 active sessions to split 0 from −0.10R), KQ-11 (the gates
  are sound but slow for small edges), and this run (FAIL; 0 and 1 real alarms; all seven setups behind the example
  alarms were already negative w/o best day, on 36-108 lots for all but one). An alarm before FOOTRACE-EXIT's
  floors (15 active days, 30 trades) would be an early-kill verdict.
- **A CUSUM-shaped version of "−10R since admission" or FOOTRACE-EXIT.** In redraws CUSUM reached those rules'
  own false-alarm rates 2-3 sessions sooner (9.4 vs 11.5; 15.3 vs 18.5), but neither skeptic checked the figures and
  the rates were nominal. Measurement only; a gate change is the owner's and nothing here asks for one.
- **A dashboard "change date" column.** The leaderboard already has many columns (owner, REPS2-LANE) and no real
  alarm has been shown to mean anything yet.
