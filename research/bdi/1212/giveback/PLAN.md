Educational only — not financial advice.

# BD&I Saturday 2026-12-12: give-back remedy test, pre-registration

Written 2026-12-12 ~16:20 UTC, after the descriptive week table (../out/week_out.txt) and **before any remedy number
below was computed**. Research only: no config change, nothing merges.

## Failure mode targeted (this week, descriptive)
The biggest give-back bucket this week was **open winners stopped while a whole one-sided book turned**: Setup Generator
12-11 (peak +29.4R at 12:10 -> close −82.1R; 186 of 194 lots long; open winners −69.5R), Testing E 12-11 (+5.6 ->
−29.3; open winners −26.9R), Testing D 12-10 / 12-11 (open winners −21.2 / −16.4R), Testing A / C / F 12-09 (−15.1 /
−10.2 / −12.4R from late peaks). Entries after the peak were second (B 12-09/12-11, D 12-09, Gen 12-09..12-11).
The after-peak entry side is already covered by the −2R per-setup stop (closed + open R since 12-03) and the
PILE-SHADOW card waiting on the Decision Desk, so it is not re-tested here.

Already tested and failed (not repeated): SCP stop-cluster pause and SCB stop-cluster breakeven (11-28, per-setup
trigger), TRAIL-LATCH P1a/P1b (12-05), unconditional breakeven / trail overlays (parked: t6-exit-overlay,
sw-w4-book-exits). Guardrail items (daily trade caps, cross-setup entry caps, earlier exits on gap-down short fades,
day-type switches) are not proposed.

## Remedy BTB = book-turn breakeven (one family, 2 configs)
Per account, day and side (long / short), at each runner poll t (causal):
side-day curve(t) = closed R of that side's lots exited <= t + open marks of that side's lots at t (runner mtm, after costs).
Trigger (first time only, per account-day-side): running peak of the curve >= +P R AND curve(t) <= 50% of that peak.
Action at the trigger: open lots of THAT side marked >= +0.25R get their stop moved to the entry price. Every other lot
is untouched; no entry is blocked (trade count unchanged); winners that never come back to entry are not shortened.
- **BTB-5:** P = +5R. **BTB-3:** P = +3R.
Mechanism: a one-sided book that has given back half its gain is the account's own read that the intraday move it was
riding has turned (correlated reversal, e.g. a midday index turn); the breakeven stop keeps the open winners of that
book from turning into full-stop losers. It is not a day-type switch (no market / SPY input, no entry filter).

## Engine (existing; no new simulator)
The SCB engine of research/bdi/1128/giveback/scb.py (live journals + the runner's per-poll marks, polls/<date>/*.jsonl.gz
on each state branch), only the trigger changed. Label: **Live paper journals + per-poll marks (SCB engine), descriptive.**
Data: run 1, 9 accounts (Testing A-H, Setup Generator; Graveyard excluded), sessions 2026-11-12..2026-12-11, R after
LR8 costs. A touched lot is booked at −0.13R if a later poll marks it <= 0 before its booked exit, else its booked R
stands. Polls are ~13 min apart, so touches between polls are missed (optimistic on saves and on winner cuts alike).

## Report
Lots touched, ΔR, ΔR w/o best day and best-day share, each half (11-12..12-01 pre-ARENA / 12-02..12-11 ARENA),
winners cut (lots that ended > 0 but are booked at −0.13R, and R lost), per setup better / worse and by how much
(Remedies rule), per account. Control: the same rule fired at a random poll time (10:00-15:30) on the same
account-day-side, 200 draws; report the percentile.

## Pass bar (set before results)
ΔR > 0 in BOTH halves and w/o the best day; >= 90th percentile vs the random-time control; winners cut <= 5% of the
lots touched; more setups better than worse and the largest single-setup worsening <= 3R. A pass means "propose as a
journal-only shadow first", never a live change from this run.

Configurations: 2 (BTB-5, BTB-3).
