# SRC-VALUE weekly re-run 2026-12-19 (live to 2026-12-18)

*Educational only — not financial advice. Research only; no config change. Same method and the same 18 pre-registered
configurations as research/src_value/1217 (PREREG there); only change: later live now runs to 2026-12-18 and the
calibrated Session replay runs now include 12-02, 12-15 and 12-18 (full packs). Command:
`research/src_value/score.py --split 2026-12-01 --live-until 2026-12-18 --replay-runs <weekly as-live runs> --out research/src_value/1219`.
Source names per docs/GLOSSARY.md. Configurations tried: 18, all reported.*

**Rule-change context:** the 12-01 split coincides with ARENA (12-02: one rulebook, −2R per-setup stop everywhere,
SHOCK-V; HALT-SCALE 12-03), so the forward rows' level biases mostly measure that change; read the rank and sign columns.

## Results (all 18 configurations)

| Source (variant) | min later-live n | setups | later live trades | src avg R | later live avg R | sign hit [CI] | naive bar | bias, shrunk [CI] | Spearman [CI] | weight |
|---|---|---|---|---|---|---|---|---|---|---|
| 2-year screen (avg R) | 10 | 85 | 11864 | +0.065 | -0.126 | 27% [0.176..0.365] | 71% | +0.145 [0.1..0.189] | -0.043 [-0.273..0.176] | 0.0 |
| 2-year screen (avg R) | 20 | 80 | 11791 | +0.064 | -0.114 | 26% [0.175..0.35] | 71% | +0.143 [0.099..0.192] | -0.058 [-0.289..0.158] | 0.0 |
| 2-year screen (valid R) | 10 | 85 | 11864 | +0.046 | -0.126 | 28% [0.188..0.376] | 71% | +0.129 [0.083..0.173] | +0.007 [-0.236..0.24] | 0.0 |
| 2-year screen (valid R) | 20 | 80 | 11791 | +0.044 | -0.114 | 28% [0.175..0.375] | 71% | +0.127 [0.079..0.177] | -0.043 [-0.273..0.194] | 0.0 |
| 2-year backtest (exp R) | 10 | 15 | 2218 | -0.028 | -0.141 | 67% [0.4..0.867] | 87% | +0.093 [0.046..0.14] | +0.246 [-0.337..0.707] | 0.0 |
| 2-year backtest (exp R) | 20 | 15 | 2218 | -0.028 | -0.141 | 67% [0.4..0.867] | 87% | +0.093 [0.045..0.138] | +0.246 [-0.333..0.702] | 0.0 |
| 2-year backtest (unseen exp R) | 10 | 15 | 2218 | -0.064 | -0.141 | 73% [0.533..0.933] | 87% | +0.063 [0.013..0.115] | +0.168 [-0.395..0.671] | 0.0 |
| 2-year backtest (unseen exp R) | 20 | 15 | 2218 | -0.064 | -0.141 | 73% [0.533..0.933] | 87% | +0.063 [0.009..0.113] | +0.168 [-0.373..0.678] | 0.0 |
| Session replay (snapshot) | 10 | 81 | 19588 | -0.104 | -0.123 | 65% [0.556..0.753] | 83% | +0.011 [-0.05..0.067] | -0.020 [-0.259..0.224] | 0.0 |
| Session replay (snapshot) | 20 | 76 | 19522 | -0.126 | -0.126 | 67% [0.553..0.776] | 84% | +0.004 [-0.058..0.064] | -0.006 [-0.259..0.257] | 0.0 |
| Shadow (to 2026-12-01) | 10 | 128 | 7580 | -0.235 | -0.025 | 56% [0.469..0.641] | 53% | -0.118 [-0.17..-0.065] | +0.016 [-0.163..0.191] | 0.0 |
| Shadow (to 2026-12-01) | 20 | 98 | 7161 | -0.182 | -0.049 | 55% [0.449..0.653] | 55% | -0.096 [-0.162..-0.033] | +0.012 [-0.199..0.221] | 0.0 |
| Live earlier (to 2026-12-01), benchmark | 10 | 128 | 7580 | -0.218 | -0.025 | 55% [0.461..0.633] | 53% | -0.106 [-0.162..-0.05] | +0.071 [-0.109..0.244] | 0.0 |
| Live earlier (to 2026-12-01), benchmark | 20 | 98 | 7161 | -0.159 | -0.049 | 56% [0.459..0.663] | 55% | -0.080 [-0.151..-0.016] | +0.063 [-0.148..0.259] | 0.0 |
| Session replay calibrated (to 2026-12-01) | 10 | 120 | 6861 | -0.212 | -0.022 | 55% [0.458..0.642] | 52% | -0.116 [-0.175..-0.058] | +0.069 [-0.117..0.251] | 0.0 |
| Session replay calibrated (to 2026-12-01) | 20 | 90 | 6442 | -0.180 | -0.047 | 57% [0.467..0.667] | 54% | -0.104 [-0.174..-0.032] | +0.078 [-0.129..0.292] | 0.0 |
| Session replay calibrated, extra only (to 2026-12-01) | 10 | 63 | 4130 | +0.138 | -0.022 | 41% [0.286..0.54] | 54% | +0.109 [-0.003..0.226] | -0.037 [-0.316..0.229] | 0.0 |
| Session replay calibrated, extra only (to 2026-12-01) | 20 | 49 | 3928 | +0.138 | -0.030 | 41% [0.265..0.551] | 53% | +0.119 [-0.012..0.254] | +0.015 [-0.305..0.307] | 0.0 |

## Reading

- **No source earns weight** (every Spearman CI spans 0). Unchanged from 12-17 and 11-17.
- Live earlier ranks later live at Spearman +0.06–0.07; calibrated Session replay +0.07–0.08: on par with live, both ~0
  over two weeks. Replay "extra only" trades stay rosy (+0.14R vs later live −0.02/−0.03R, sign hit ~41%).
- 2-year screen still overstates (+0.13–0.15R shrunk bias, sign hit 26–28% vs naive 71%).

## Weekly replay recheck (same run, shipped in the PR with docs/live/replay.json)

Pooled replay vs live, 11-17..12-18, 23 sessions × 9 accounts: match 94.7% (12-17: 94.5% weekly / 94.2% held-out;
11-17: 87.1%), extra 10.4%, R bias +0.021R [+0.016, +0.027] (rosier than live), daily corr 0.99. Below the 95% tier:
weight 0, config/effective_sessions.json not changed; no account newly crossed a tier.

Educational only — not financial advice.
