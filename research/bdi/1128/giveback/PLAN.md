Educational only — not financial advice.

# BD&I Saturday 2026-11-28: give-back remedy test, pre-registration

Written 2026-11-28 ~16:00 UTC, **before scoring**. Research only.

## Failure mode targeted
This week's give-back (REPORT §5): 11-25 was the whole story. After the late-morning peak, setups kept **adding new
same-side lots while their own earlier lots were being stopped** (On Deck −352.5R from 502 entries after the peak;
Testing A/B/C/F −99 to −196R each; Primary's L3 opened its basket before the stops). Exploration (loss_anatomy) found
the same on the worst 5 Primary days.

The remedy has to be targeted: it acts only *while* a setup's own stops are clustering, it never touches open lots
(so winners are not shortened), and it resumes on its own, so trade count on normal days is not cut. It is not the
−2R day latch (LATCH-OPEN, pending with the owner), not the profit lock (PLOCK25, TAGS2 shadow), not BRAKE-BURST
(counts entries, not stops) and not a lot cap (GC1/GC2, BURST1/2 failed).

Backlog: `nightly-1104-midday-index-turn-short-cluster` ("pause new entries for 30 min after 3 family stops inside
10 minutes"; never run: lab lists missing). Related and failed: REGSW FSTOP-U (BRAKE-1 generalised, a day-level brake
at random level). BRAKE-1 shadow (halve after 3 family stops) is running, +4.31R since 11-02.

## Configs (4)
SCP = stop-cluster pause. A "stop" is a closed lot with exit_reason stop. At each entry time t (causal: only stops with
exit_time ≤ t count):
| config | scope of the stop count and of the pause | trigger | pause |
|---|---|---|---|
| SCP-S30 | the same setup in the same account | ≥ 3 stops within 10 min | 30 min from the 3rd stop |
| SCP-S60 | same | same | 60 min |
| SCP-A30 | all setups of the same side in the same account | ≥ 5 stops within 10 min | 30 min, that side only |
| SCP-A60 | same | same | 60 min |

## Engine
Live journals, run 1, 10-23..11-27 (25 sessions), 9 accounts (Primary, On Deck, Testing A-F, Gen; Graveyard excluded),
R after LR8 costs (`cost_r_lr8`). A removed lot is simply dropped (no slot re-use modelled; the brake's own slot
freeing is ignored). Label: **live paper journals, descriptive**. No 2-year bench run tonight (bench10 lists not on
this machine), so a pass here means "bench next", never a live change.

## Controls and report
- Per config: lots removed (% of all), ΔR, ΔR without the best day and best-day share, ΔR on 11-25 alone and without
  11-25, worst-5-days change, green-day change.
- **Random same-day control:** 500 draws removing the same number of lots per account-day at random; report the
  config's ΔR percentile.
- **Winners kept:** share of the top-decile lots (by R) that the rule removes (target ≤ 5%; open lots are never touched).
- **Per setup / family:** number of setups better / worse and by how much (Remedies rule 2026-11-05).
- **Primary alone** reported separately.

## Pass bar (set before results)
ΔR > 0 without the best day AND without 11-25; ≥ 90th percentile vs the random same-day cut; lots removed ≤ 10%;
top-decile winners removed ≤ 5%; more setups better than worse and the largest single-setup worsening ≤ 5R.

## Addendum (written ~16:20 UTC after the SCP result, before SCB was scored): SCB stop-cluster breakeven, 2 configs
SCP removes *new* lots; the other half of the give-back is **open winners stopped** (Primary −44.6R of 73.2R this
week). SCB acts on the open lots instead, only at the same event: when a setup takes ≥ 3 stops within 10 minutes
(causal), its open lots marked ≥ +X R at that moment get their stop moved to the entry price; lots below +X R and every
other lot are untouched, and no entries are blocked (trade count unchanged). Unconditional breakeven / trail overlays
are parked (t6-exit-overlay, sw-w4-book-exits, top5 X-variants); this one is event-triggered.
- SCB-25: X = +0.25R. SCB-50: X = +0.50R.
- Engine: live journals + the runner's per-poll marks (polls/<date>/*.jsonl.gz on each state branch), 11-12..11-27
  (11 sessions; marks are after costs from 11-12), 9 accounts. After the trigger, if a later poll marks the lot ≤ 0R
  before its booked exit, the lot is booked at −0.13R (breakeven stop, cost after LR8, about the exploration's
  per-lot cost); otherwise its booked R stands. Polls are ~2-6 minutes apart, so touches between polls are missed
  (optimistic for SCB on saves, and also on winner cuts).
- Report: lots touched, ΔR, ΔR w/o best day and w/o 11-25, winners cut (lots that ended > 0 but are booked at −0.13R,
  and their R lost), per setup better / worse, Primary separately. Control: the same breakeven rule applied at a
  random time on the same account-days to the same number of lots (500 draws).
- Pass: ΔR > 0 w/o best day and w/o 11-25; ≥ 90th percentile vs the random-time control; winners cut ≤ 5% of the
  lots touched; more setups better than worse, largest worsening ≤ 5R.
