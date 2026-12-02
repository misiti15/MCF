# STEADY_1201 round 9: in-play universe from the full Alpaca list

Educational only — not financial advice.

**Verdict: strict 0/6, SOLID 0/6.** All six frozen configs (PREREG ef97d76956, scored once per split in 782676baa2) lose after LIVE-L costs on CHECK and T2: R/trade −0.021 to −0.118, t −0.8 to −3.8, deflated Sharpe 0.00. Full tables: `out/tables.md`; corrected sign-control p95 in `out/diag_post.json` (the `sign_ctrl_p95` field in `results_*.json` omits the spread; no verdict changes).

## What the lever did
- In-play selection at 09:45 (|gap|, |gap|/ATR, opening and premarket RVOL, range expansion) roughly halves cost+spread per R (about 0.12R → 0.07R). Random entries: −0.124R on random liquid names vs −0.070 (CHECK) / −0.082 (T2) on top-10 in-play names.
- Momentum inputs (strength vs sector, opening-range break, VWAP side, return since open) beat random entry on the same names by +0.020 to +0.037R on both splits. Fade configs are not stable.
- Best rows remain −0.03 to −0.05R short of break-even; green days 39-44 %.

## Near-misses
- R9A T2 −0.029R (LR8+spread −0.001R), green days 39 %.
- R9D −0.036 / −0.042R, beats random p95 on both splits, green days 41-42 %.
- R9F T2 −0.033R, green days 44 %.

## Process notes
- Universe 13,210 symbols incl. delisted; liquid filter ≥ $5 and ≥ $10M ADV, point in time. Fills on real NBBO (grid time + 2 s).
- News and borrow not used (no history on FIT/T2). T2 is partly survivor-biased (delisted names 1.2-2.1 % of pools), which would flatter T2.
- Locked block 2024-11-01..2025-02-28 never requested. 2025-03-03 dropped (prior session in the locked block).
- Configs tried: 7,170. Cumulative about 3,081,699.
- Rule-change context: LR8 fee rates live 2026-11-12 (inside CHECK), applied uniformly in this bench simulation.

Report written by the main session from the round-9 agent's hand-back (the agent's tool blocked report files).
