Educational only — not financial advice

# B16 proposals (nothing here changes a setup, filter, cap, exit or seat)

- **Owner decisions:** none.
- **Testing-admission candidates:** none. The one candidate (buy 0.75 ATR below VWAP, 60 / 120 minutes) failed the 2025-26 check; per trade after costs it made −5.0 / −0.6 bp there and −1.3 / +0.5 bp over both periods.
- **Research method, for information:** a new trigger can be run through this event table before any setup is built (code/panel.py + score.py). If its average move before costs is under about 7 bp, note beside the idea where the rest is expected to come from. Information only; admission rules are unchanged (rule 26).
- **Housekeeping check:** this study's own panel booked exits inside a trading halt at the last price before it. Worth checking whether the project simulators do the same. Example: LQDA 2026-09-30, market-adjusted −1,878 bp booked, −4,646 bp at the first real trade.
- **Backlog line, record only:**
  `{"id": "b16-edge-before-costs", "title": "14 plain entry events, 15-120 minutes, before stops and targets", "kind": "setup", "status": "parked", "evidence": "research/explorer/2026-12-27-B-edge-before-costs/NOTES.md: 0 of 112 pass; 74 ruled out (move smaller than one round trip, 2021-24), 36 undecided, 2 did not repeat in 2025-26; average pull-back about 2 bp against a 7 bp cost"}`
