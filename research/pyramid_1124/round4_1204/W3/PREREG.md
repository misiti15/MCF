Educational only — not financial advice

# Pyramid round 4, wave 3 (W3) — SQZ2: buy the still-trapped shorts at the squeeze trigger (pre-registered before scoring)

Written 2026-12-04 evening after waves 1-2 were scored. **CHECK- and T2-INFORMED**: wave-1 SQZFLIP (D1-D3: buy each name
at its own stop-out after the cluster) lost on every window, and its 12:00 control looked positive — but that control
picks names that were stopped LATER that day, i.e. it uses future information and is not a valid lead. W3 removes the
look-ahead: at the trigger bar it buys only names whose family short is still OPEN (entered before the trigger, not yet
stopped and not yet at target) — the shorts that still have to cover. Mechanism (C3-MECH "forced short covering, fuel
still in the tank"). Long side; fires by construction on the gap-down book's bad days (team value).

Same engine, costs, windows and family proxy as PREREG.md (L3-fromopen refire + RW3 + RW5, ETB, uncapped). Family
trade open at bar T = entry bar < T, and no 5-minute bar after entry up to and including T traded through entry + 1R
(stop) or entry - 1R (target). Entry: the close of bar T for every distinct symbol with an open family short, one lot per
symbol-day, long, t1s1 label (R = 0.25 ATR), price >= $5.

| id | trigger |
|---|---|
| S1 | wave-1 K10: first bar 10:30-14:30 with >= 10 distinct family symbols stopped in the last 10 minutes |
| S2 | universe-size-free: first bar 10:30-13:00 where >= 5 symbols AND >= 30% of the family symbols that had an open short in the last 30 minutes were stopped in those 30 minutes |
| S3 | S2 with the bar window 10:30-14:30 |

3 configs; round 4 total 16 + 6 + 3 = 25. Tier rule as PREREG.md section 2 (all three windows). Expectation stated up
front: few trigger days (wave 1 had 9 FIT / 9 CHECK / 1 T2 for K10), so TIER A is out of reach on volume; the question
is only whether the mechanism shows a positive, not one-day, sign out of sample.
