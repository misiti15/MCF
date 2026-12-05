# BD&I 1205 give-back remedies — pre-registration (written before any proposal number below was computed)

Educational only — not financial advice. Report-only: no config change.

## What the week showed (descriptive, computed first: ../out/week_out.txt)
Give-back = intraday mark-to-market peak − close. Biggest buckets this week: open winners stopped and entries after the
peak. The twin cap did not bind in any account; the per-setup −2R stop (closed, and closed + open from 12-03) bound often.

## Proposal P1 — TRAIL-LATCH (setup-level upside latch; the mirror of the −2R stop)
- A setup stops taking NEW entries for the rest of the session once its CLOSED R on the day has reached a peak of at
  least +P and then fallen back by D from that peak. Open trades keep their own exits (no winner is shortened).
- Two configs: **P1a** P = +3R, D = 2R. **P1b** P = +2R, D = half the peak.
- Not a daily trade cap (no fixed count), not a cross-setup cap (per setup, own R only), not a per-setup filter from a
  short sample (one rule for every setup). PILE-SHADOW (−4R pile-up guard on losing days) is a different case: P1 acts
  only on days the setup was up.
- Test data: live paper journals run 1, every account except the Graveyard, sessions 2026-11-12..2026-12-04 (LR8 basis
  throughout), day = ET date of entry_time. Removed trades = the setup's entries strictly after the exit time of the
  trade that fired the trigger. Effect = −(sum of removed R). Knock-on slot effects ignored (disclosed).
- Honesty checks: (1) per setup: number better / worse and by how much (remedies rule); (2) each half of the window
  (11-12..11-24 / 11-25..12-04) separately; (3) without the single best day for the rule; (4) percentile vs 500 random
  removals of the same number of that setup's lots on the same day after the setup's first trade (a rule that is no
  better than a random size cut is not a remedy); (5) share of lots removed.
- Pass (to be proposed): total effect > 0 in BOTH halves, > 0 without its best day, >= 70th percentile vs random,
  better setups outnumber worse ones and no single setup worse by > 3R.

## Proposal P2 — none pre-selected
Only one remedy family is pre-registered tonight. The second slot is the existing-rule check (did the twin cap and the
−2R stop help this week?), measured with the corrected what-if (mcf.report.c3score.whatif_corrected: unfillable
skips dropped, first signal per name-day, spread + 0.05R haircut), never raw what-if sums.
Configurations: 2 (P1a, P1b).
