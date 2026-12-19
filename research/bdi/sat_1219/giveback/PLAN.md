Educational only — not financial advice.

# BD&I Saturday 2026-12-19: give-back remedies, pre-registration (written before any remedy number below was computed)

Research only: no setup / exit / risk / config change, nothing merges, nothing live.

## What the week showed (descriptive, computed first: ../out/week_out.txt)
Sessions 2026-12-14..12-18, live paper journals run 1, R after LR8 costs. Give-back = intraday mark-to-market peak − close
(runner per-poll marks). Biggest bucket: **entries after the peak** (H −14.7R, A −27.4, C −26.9, F −28.3, Gen −36.8;
mostly days that peaked at +0.2..+3R before 11:00 and then just lost). Second: **open winners stopped** on late-peak
days (G 12-16 +43.1 -> +30.2; B 12-17 +22.0 -> +11.9; C 12-17 +26.5 -> +16.2; Gen −51.2R for the week). The twin cap
("twin held") did not bind in any account; the −2R per-setup stop bound in 8 accounts; the burst brake in A and E.

## Why no new remedy family tonight
Everything obvious has been tested and failed: giveback_1119 (3,836 configs: time cuts, breakeven, trails, partials,
closer targets, clock exits, SPY-turn exits, day locks: 0 passed; owner GB-NOEXIT / GB-NOLOCK yes), GB-GENTRAIL
(owner1120/gentrail, parked), SCP / SCB stop-cluster (11-28), TRAIL-LATCH P1a/P1b (12-05), BTB-5 / BTB-3 (12-12).
Rule-26 stop list items (daily trade caps, cross-setup entry caps, earlier exits on gap-down short fades, day-type
switches; burst / lot caps beyond BRAKE-BURST = PROT-23) are not proposed. Inventing a third family on one week of data
would be curve-fitting. Instead the two closest prior candidates are re-scored **forward, out of sample, unchanged**:

## Proposal 1 — TRAIL-LATCH P1a, forward check (unchanged from research/bdi/1205/giveback/PLAN.md)
A setup takes no NEW entries for the rest of the session once its CLOSED R that day has peaked at >= +3R and fallen 2R
from that peak. Open trades keep their exits (no winner shortened). In 12-05 it was the closest miss: +4.7R, both halves
> 0, w/o best day +1.2R, but no better than a random same-count removal (random mean +5.0R, median pct 0.63 < 0.70).
Forward window: sessions 2026-12-07..2026-12-18 (10 sessions, none seen by the 12-05 test). Halves: 12-07..12-11 / 12-14..12-18.
Same engine (research/bdi/1205/giveback/props.py logic: live journals, removed = the setup's entries after the trigger
exit, knock-on slot effects ignored), same 500-draw random control (seed 20261219).

## Proposal 2 — BTB-3 book-turn breakeven, forward check (unchanged from research/bdi/1212/giveback/PLAN.md)
Per account-day-side: once the side curve (closed + open marks) has peaked >= +3R and is <= 50% of the peak, that side's
open lots marked >= +0.25R get a breakeven stop (booked −0.13R if a later poll marks them <= 0 before their booked exit).
12-12 result: +1.2R (half 1 +1.1 / half 2 +0.1), w/o best day −13.2R, random pct 80, winners cut 17%: FAIL.
Forward window: sessions 2026-12-14..2026-12-18 only (not seen by the 12-12 test). Same engine (btb.py), 200-draw
random-time control.

## Pass bars (unchanged from the originals, set now)
- P1a: effect > 0 in BOTH halves and w/o its best day; >= 70th percentile vs random (median setup-day pct and pooled
  actual > pooled random mean); better setups outnumber worse; no single setup worse by > 3R.
- BTB-3: ΔR > 0 and w/o best day > 0; >= 90th percentile vs random time; winners cut <= 5% of lots touched; better
  setups > worse and the largest single-setup worsening <= 3R.
A forward pass means "journal-only shadow, scored once after 15 sessions" as a proposal to the owner, never a live change.

## Also reported (not configs): did the existing rules help this week?
Corrected what-if (mcf.report.c3score.whatif_corrected) of the signals blocked by the −2R stop (closed / open), the
burst brake and the lot cap, 12-14..12-18, per account. Never raw what-if sums alone.

Configurations: 2 (P1a forward, BTB-3 forward; no new tuning). Lineage counts: TRAIL-LATCH 2 -> 3, BTB 2 -> 3.
