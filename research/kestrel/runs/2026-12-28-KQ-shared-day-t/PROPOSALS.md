Educational only — not financial advice

# KQ-02 Shared-day correlation in our t-stats (tool) — PROPOSALS

**No proposals.**

Reason: the tool graded **FAIL** by the letter of PREREG.md section 9, and that section says that under FAIL no
t-stat reporting proposal is made.

- FAIL line tripped: the day bootstrap at L = 1 for the arena whole-window book, on the lot-weighted average, gives
  12.05% false alarms in resampled-session worlds (11.95%, 11.35% and 10.8% in three re-runs: one with a second
  tool on the same worlds, two skeptic rebuilds on their own worlds) against a
  limit of 2-10%. The day-weighted (4.85%) and setup-day (5.55%) versions do not trip it, but the prereg does not
  name the estimator and picking the favourable one after seeing the numbers would be a post hoc choice.
- PASS was out in any case: the block-length bar is missed twice (1.21 and 1.18 against 15%) and its fallback is
  missed (8.1-9.7% against 3-8%).

Source: Live, resampled sessions; R after LR8 costs; arena as one pool. Rule-change note: ARENA rulebook from 12-02,
so the whole window pools two regimes; LR8 re-costed on one basis.

Nothing was applied. No report, rule, config, ledger entry or dashboard column was changed. The measurements stand
as information only (NOTES.md); what a re-registered follow-up would need is in NOTES.md, plain-words line 5, and is
returned to the workflow as a suggested new research area, not as a proposal.
