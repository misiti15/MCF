# UP1218 Study B - pre-registration (written before any scoring, 2026-12-19)
Educational only - not financial advice.

Question: on days when SPY is up early vs the prior close (owner 12-18), do LONG entries in stocks taken AFTER the
decision time earn more, after costs, than on other days? No grid PREREG.md existed in work/grid when this was written,
so Study B declares its own 6 states (SPY 1-minute bars, prior close = prior session's last RTH close):
- S1 GAPUP_HOLD30  open > prior close AND every 1-min close 09:30-09:59 > prior close        decision 10:00
- S2 ABOVE_0950    SPY price at 09:50 > prior close                                             decision 09:50
- S3 HOLD20        every 1-min close 09:30-09:49 > prior close                                  decision 09:50
- S4 ANY_ABOVE30   any 1-min high 09:30-09:59 > prior close (simply above at any point)          decision 10:00
- S5 GAPUP_HOLD60  open > prior close AND every 1-min close 09:30-10:29 > prior close        decision 10:30
- S6 UP_BOTH_0950  SPY at 09:50 > prior close AND > 09:30 open                                 decision 09:50
Each state is compared with the days where it is false (the "other days"). QQQ is reported as a robustness column only.

Entries: every universe stock (5-min lab frames, research/history2y; adv20 >= $20M, close >= $5) bought at the close of
the 5-min bar ending 10:00, 10:30, 11:00, 13:00 (only times >= the state's decision time). = an "every-name" random long.
Geometries (existing lab outcomes): G1 = lab t1s1 (target +1R / stop -1R, R = 0.25 x daily ATR, exit 15:55), G2 = hold
to 15:55, R = 1 daily ATR (no stop). Costs: LR8 per share (entry 1 bp; stop max(2c, 4 bp); market exit max(1c, 1 bp);
target at the limit), replacing the lab's flat 1c/side.
Configs counted: 6 states x 4 times x 2 geometries = up to 48 (fewer where time < decision); t bar = sqrt(2 ln N).
Score per config: day-mean R on state days vs other days, difference, Welch t over days (day-clustered), avg R w/o best
day, best-day share; split TRAIN 2024-10 + 2025-03..12 / VALID 2026-01-01..10-05 / FWD 2026-10-06..12-03
(locked 2024-11..2025-02 never read). Base-rate check: 2,000 random day subsets of the same size.
Pass (useful for longs) = state-day mean R > 0 AND difference > 0 in TRAIN and VALID, |pooled t| >= bar.
Live check: arena long trades (journals run_id 1, LR8 basis via mcf.costs.cost_r_lr8, all accounts) entered at or after
the state's decision time, Oct-Dec 2026, state days vs other days.
