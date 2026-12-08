Educational only — not financial advice

# OV-04 part B — the ONE remedy, declared after the descriptive cuts (part A, ../ov03_picker_gate/PREREG.md) and BEFORE scoring it

What the descriptive cuts showed (FWD 2026-11-20..12-07, 10 sessions, forward.csv basis): the 11 worse families lose only
16.0 R in total against ~1,085 R saved by the 31 better ones; 127 of their 136 blocked trades are shorts in long-beta stocks
blocked on UP-gate days (fade / exhaustion / gap-down-bounce shorts: CWT09, RW6, NS2, NS4, MF5, exhaustion_short ...).
So the failure mode is "families whose edge is counter-market by construction get blocked". Side-wide or time-wide
cuts (e.g. never block shorts on UP days) would undo most of the saving (UP-gate blocked shorts of the other families
lose heavily), so they are not targeted.

## Remedy R1 "walk-forward family exemption" (one rule for every family; not fitted to any named setup)
- Before each forward session D, a family is EXEMPT from the gate on D when its blocked (counter-Compass) trades in all
  earlier sessions from 2026-11-06 (SEEN backfill + earlier FWD sessions, complete regular sessions only) number >= 20,
  have avg R > 0 AND avg R without their best session > 0. Exempt families' trades are kept (not blocked); every other
  rule element is unchanged. Uses only data before D.
- Scored on FWD (10 sessions) vs the frozen gate: total dR (R0 gated - R1 gated, all accounts pooled and Primary/Testing H),
  per-session paired day t, best-day share, and per family / per setup: how many improve, how many worsen, by how much.
  Also scored on the $100k books of OV-03 (every / top 10 / top 5, 1% risk).
- Configs: 1 (thresholds above, fixed). Seen-data caveat: chosen after looking at FWD cuts -> lead only.
- 2-year check: only if a 2-year trade library tagged with W60 marks per entry minute exists within budget (none found
  in the repo or scratch: COMPASS-RD-1126's bench_tagged.parquet (8 setups) is gone; rebuilding bench10 paths for all
  families is hours of compute) — otherwise reported as NOT RUN, with the nearest prior 2-year evidence cited.
