# STEADY_1201 round 10: building on round-9 in-play momentum

Educational only — not financial advice.

**Verdict: strict 0/6, SOLID 0/6.** PREREG c7b99c2, scored once per split in b8bc314. Every row misses all 7 strict and all 5 SOLID criteria on both splits; deflated Sharpe 0.00. Full table: `out/tables.md`.

| Cfg | CHECK R (t) | T2 R (t) | Green days C / T2 |
|---|---|---|---|
| R10A top-5 comp, 1 name, trail 2σ√60 | −0.066 (−4.77) | −0.045 (−3.81) | 39 / 41 % |
| R10B top-10 gap, 4-way agree, mid limit + chase | −0.018 (−0.73) | −0.049 (−2.43) | 42 / 42 % |
| R10C R10F + sector hedge, 0.5R stop | −0.038 (−1.68) | −0.079 (−4.31) | 38 / 37 % |
| R10D long/short pair, 0.5R stop | −0.040 (−1.77) | −0.055 (−2.82) | 19 / 17 % |
| R10E up to 3 names, trail 3σ√60 | −0.043 (−2.43) | −0.050 (−3.47) | 42 / 39 % |
| R10F R10B with market entry | −0.021 (−0.86) | −0.053 (−2.62) | 41 / 42 % |

## Directions vs round 9's best (R9D −0.036 / −0.042R)
1. Concentration: no gain. The indicator edge over random was +0.031R on CHECK but −0.004R on T2 — round 9's edge did not hold in the concentrated form.
2. Market-neutral pairing / sector or SPY hedge: worse on both splits. Red days come from the trades, not market beta (in-play R unit ≈ 800-1,800 bps).
3. Exits and entry time: no gain; hold-to-close, 0.5R stop and 2-3σ√60 trails tie on FIT.
4. Order type: limit at mid with 60 s market chase adds +0.003 / +0.004R (about a tenth of the gap). Resting mid fills are adversely selected (−6.6 to −8.3 bps after fill vs +36-39 bps on unfilled), repeating round 8.

Cost floor: about 0.05R per round trip (spread ~0.02R + LIVE-L non-spread ~0.033R, of which ~0.027R is live market-exit slippage). No frozen config's mid move exceeds +0.032R on CHECK or +0.006R on T2.

Disclosed design flaw (not re-scored): the rank score 2·pct−1 leans long (R10A 283 long / 5 short on CHECK, 429 / 0 on T2).

Configs tried: 51,916 (51,840 FIT cells, best t 0.98). Cumulative about 3,133,615. Rule-change context: LR8 fee rates live 2026-11-12 (inside CHECK), applied uniformly here.

Report written by the main session from the round-10 agent's hand-back (the agent's tool blocked report files).
