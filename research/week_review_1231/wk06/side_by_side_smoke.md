> **SMOKE TEST ONLY — not a pick list.** Panel = 10 of 23 open months (2025-09..2026-06), 1,500 specs, no seeds, dry run (nothing applied or seated); the full panel did not fit in the shared machine's memory this morning. It shows the note FORMAT and that the flag runs end to end. Source: 2-year screen (reduced panel).

Educational only — not financial advice

## Setup Generator 2027-01-02: pick lists side by side (WK-06)

Source: 2-year screen, open history, costs in; 1500 configurations scored. Not a tested edge. Seating uses the CURRENT basis only.

### Current basis (seated)

| # | pick | tags | train / valid avg R | signals/day | avg R w/o best day | best-day share | day t | w/o top 2 days | blocked by TRAD1 | TRAD1 train / valid (LR8) | tier 1 under TRAD1 | also on masked list |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | GEN-270102-01-BullDiv-MACDhlem0p077-VWAPatrlem0p16-PM-BRvwlt0p4-hold-long | long · pre-live Session replay signal-days (weight 0, record only): no record yet | +0.025 / +0.022 | 18.5 | -0.002 | 108% | 2.24 | -0.025 | 20% | +0.008 / +0.024 | yes | no |
| 2 | GEN-270102-02-VWAPxDn-EMAdiffge0p15-LUNCH-QQQgt0p3-holdtr-long | long · pre-live Session replay signal-days (weight 0, record only): no record yet | +0.006 / +0.025 | 17.0 | -0.113 | 587% | -1.19 | -0.124 | 20% | +0.041 / +0.031 | yes | yes |
| 3 | GEN-270102-03-Ret15mATRlem0p069-UpWickge0p44-SMA50dlem0p3-LATE-SPYgt0p5-hold-long | long · pre-live Session replay signal-days (weight 0, record only): no record yet | -0.015 / -0.008 | 18.4 | -0.020 | n/a | -0.99 | -0.027 | 40% | +0.026 / +0.031 | yes | yes |
| 4 | GEN-270102-04-VolRatioge2-ADX7ge64-ORLdistlem0p27-LATE-BRopgt0p5-holdtr-long | long · pre-live Session replay signal-days (weight 0, record only): no record yet | -0.022 / -0.029 | 6.9 | -0.041 | n/a | -0.65 | -0.054 | 47% | +0.035 / -0.024 | no | no |
| 5 | GEN-270102-05-Ret15mge0p1-ORLdistlem0p47-SMA50dlem0p55-LATE-QQQltm0p6-t05s1-long | long · pre-live Session replay signal-days (weight 0, record only): no record yet | -0.072 / +0.009 | 13.7 | -0.053 | n/a | 0.62 | -0.076 | 19% | -0.064 / +0.016 | no | no |

### Masked basis TRAD1 (report only, NOT seated; stats on kept trades, LR8 basis)

| # | pick | tags | train / valid avg R | signals/day | avg R w/o best day | best-day share | day t | w/o top 2 days | blocked by TRAD1 | also on current list |
|---|---|---|---|---|---|---|---|---|---|---|
| 1 | Generated: Ret15mATRlem0p069, UpWickge0p44 LATE long (SPYgt0p5, hold) | long | +0.026 / +0.031 | 11.0 | +0.019 | 37% | -0.55 | +0.011 | 40% | yes |
| 2 | Generated: RSI2le0, ORBfailDn LAM long (BRvwlt0p4, t05s05) | long · PROT-17 family (ORB-fail trigger) | +0.004 / +0.096 | 1.0 | +0.041 | 48% | -0.06 | +0.025 | 72% | no |
| 3 | Generated: VolRatioge2 PM long (BRoplt0p35, t1s05) | long | +0.049 / +0.025 | 1.9 | +0.009 | 75% | 1.49 | -0.015 | 84% | no |
| 4 | Generated: NewLOD LATE long (SPYgt0p5, t1s1) | long | +0.079 / +0.008 | 3.2 | +0.015 | 40% | -0.72 | +0.006 | 54% | no |
| 5 | Generated: VWAPxDn LUNCH long (QQQgt0p3, holdtr) | long | +0.041 / +0.031 | 13.6 | -0.094 | 368% | -0.83 | -0.108 | 20% | yes |

- Tier 1: current 9, masked 21; 5 of the current tier 1 stay tier 1 under TRAD1.
- Picks on both lists: 2 of 5; sides current 5L / 0S, masked 5L / 0S; PROT-17 family picks current 0, masked 1.
- Mask TRAD1 (one configuration, research/week_review_1231/wk06/PREREG.md (research branch)): price >= $5; exact cost filter 0.15R; spread proxy 30 bp / 25% of stop (GW17 model, over-blocks); shorts easy-to-borrow proxy (weak); LR8-basis R. universe.csv built 2026-10-05: 3803 of 4947 symbols shortable + easy to borrow
- Caveat: Masking removes losers, so the masked tier 1 looks better on the 2-year screen by construction: a reps / tradability view, not evidence of edge. Seating keeps the current basis.
- Forward bar (owner decision, scored once after both batches reach 10 sessions, Live): blocked share of signals at least 15 points lower AND >= 50% of picks signal within their first 3 sessions.
