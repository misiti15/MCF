# STEADY_1201 ROUND 13 — portfolio of MCF setups + in-play momentum rows (2026-12-02)

*Educational only — not financial advice.* Research only: no config/setup/account/assignment/ledger change, no orders. Alpaca market-data GET only. Locked block 2024-11-01..2025-02-28 never requested or read.

**Verdict: strict 0/6, SOLID 0/6** under LIVE-L (deciding view) on CHECK and T2. All configs lose on both splits under all three cost views (LIVE-L, P11-hi proposal, LR8+spread). Deflated Sharpe 0.000 everywhere. Diversification made the day series 4-6x steadier than its parts (diversification ratio 3.6-6.4 out of sample), but steadier around a negative mean.

Process: PREREG 11262c416b (pushed before any CHECK/T2 bench trade was built); scored once by score13.py after hash check (d6652d379f). Configs tried 618; cumulative about 3,134,233.

Data: 167 bench setups (136 active + 31 Graveyard) regenerated with the round-5 bench; 10 in-play rows from committed trades (FIT via committed summaries only). FIT = 2024-10 + 2025-03..09; CHECK = 2025-10-01..2026-11-04 (bench frames end there; 389 in-play trades 11-05..11-25 dropped); T2 = 2023-01-03..2024-09-13. Not covered: 10 structural-exit, 11 symbol allow-list, 10 classic, 1 heat, 1 daily-context setup.

FIT step: every uncapped portfolio lost in a FIT half-1 → half-2 walk-forward; a first-trade-per-setup-per-day cap (k = 1) was the only rule positive out of half, so C2-C6 use it; C1 is the uncapped reference.

| Cfg | Rule | CHECK LIVE-L (R · t · green d · green w) | T2 LIVE-L |
|---|---|---|---|
| C1 | inverse-vol, FIT mean > 0, no cap (98 units) | −0.016 · −1.60 · 37% · 34% | −0.077 · −9.73 · 26% · 10% |
| C2 | C1 + cap 1 | −0.052 · −5.01 · 38% · 28% | −0.084 · −8.82 · 32% · 17% |
| C3 | greedy max-diversification ≤ 30, cap 1 | −0.044 · −3.63 · 40% · 26% | −0.081 · −7.14 · 34% · 20% |
| C4 | risk parity, both FIT halves > 0, cap 1 | −0.048 · −4.13 · 41% · 24% | −0.076 · −7.21 · 33% · 20% |
| C5 | inverse-vol, FIT t ≥ 0.5 + both halves > 0, cap 1 | −0.048 · −3.57 · 41% · 31% | −0.079 · −6.81 · 38% · 27% |
| C6 | C5 + long/short balanced | −0.050 · −3.71 · 42% · 29% | −0.081 · −6.88 · 37% · 28% |

P11-hi (−0.15 to −0.27R) and LR8+spread (−0.06 to −0.13R) cost more than LIVE-L at the bench's 94 bps median stop.

Help vs hurt (remedies rule): most members hurt (e.g. C1 CHECK 35 help / 63 hurt; T2 16 / 82); no family helps on T2 in any config; drop-one shows 55-80% of members lower the portfolio Sharpe. In-play rows are the largest single drag, then GEN and L3-gap-slope-lowdist-FD. Median member annualised Sharpe goes from +0.6..+1.6 on FIT to −0.3..−0.9 on CHECK and −1.2..−1.6 on T2. Without the in-play rows: CHECK −0.004 to −0.059R, T2 −0.11 to −0.13R — still a fail.

Rule-change context: the bench applies today's rules uniformly. Ledger entries fall 2026-10-06..12-02: inside CHECK (Primary size 10-28, CF 10-30, LR1/LR4/LR7 + LR8 fees 11-12, TSZ1 11-17, recorded quotes 11-18, U9-TGT 11-19, stop rounding 11-20, BRAKE-BURST 11-23); none inside FIT or T2. ARENA-U2 (12-02) is after the window.

Next step: a portfolio cannot create an edge; it needs a pool of setups with positive out-of-sample net edge first. `lib13.py` is reusable once that exists. Tables: `out/tables.md`; diagnostics `out/diag13.json`; frozen weights `out/configs13.json`.

Report written by the main session from the round-13 agent's hand-back (the agent's tool blocked report files).
