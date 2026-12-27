# SRC-VALUE weekly re-run 2026-12-26 (live to 2026-12-24)

*Educational only — not financial advice. Research only; no config change. Same method and the same 18 pre-registered
configurations as research/src_value/1217 (PREREG there); only change: later live now runs to 2026-12-24 and the
calibrated Session replay runs are this week's fresh as-live runs (11-17..12-24, half days on the calendar close, 12-02 /
12-15 full packs). Command:
`research/src_value/score.py --split 2026-12-01 --live-until 2026-12-24 --replay-runs <weekly as-live runs> --out research/src_value/1226`.
Source names per docs/GLOSSARY.md. Configurations tried: 18, all reported.*

**Rule-change context:** the 12-01 split coincides with ARENA (12-02: one rulebook, −2R per-setup stop everywhere,
SHOCK-V; HALT-SCALE 12-03), so the forward rows' level biases mostly measure that change; read the rank and sign columns.

## Results (all 18 configurations)

| Source (variant) | min later-live n | setups | later live trades | src avg R | later live avg R | sign hit [CI] | naive bar | bias, shrunk [CI] | Spearman [CI] | weight |
|---|---|---|---|---|---|---|---|---|---|---|
| 2-year screen (avg R) | 10 | 86 | 12443 | +0.068 | -0.131 | 23% [0.14..0.326] | 74% | +0.147 [0.105..0.191] | -0.095 [-0.317..0.122] | 0.0 |
| 2-year screen (avg R) | 20 | 81 | 12372 | +0.064 | -0.105 | 25% [0.16..0.346] | 73% | +0.139 [0.092..0.184] | -0.040 [-0.273..0.184] | 0.0 |
| 2-year screen (valid R) | 10 | 86 | 12443 | +0.046 | -0.131 | 24% [0.163..0.337] | 74% | +0.131 [0.084..0.175] | -0.028 [-0.254..0.212] | 0.0 |
| 2-year screen (valid R) | 20 | 81 | 12372 | +0.045 | -0.105 | 26% [0.173..0.37] | 73% | +0.123 [0.076..0.17] | +0.009 [-0.234..0.259] | 0.0 |
| 2-year backtest (exp R) | 10 | 15 | 2262 | -0.028 | -0.152 | 67% [0.4..0.867] | 87% | +0.103 [0.047..0.159] | +0.239 [-0.327..0.685] | 0.0 |
| 2-year backtest (exp R) | 20 | 15 | 2262 | -0.028 | -0.152 | 67% [0.4..0.867] | 87% | +0.103 [0.05..0.158] | +0.239 [-0.356..0.673] | 0.0 |
| 2-year backtest (unseen exp R) | 10 | 15 | 2262 | -0.064 | -0.152 | 73% [0.533..0.933] | 87% | +0.073 [0.016..0.13] | +0.139 [-0.428..0.629] | 0.0 |
| 2-year backtest (unseen exp R) | 20 | 15 | 2262 | -0.064 | -0.152 | 73% [0.467..0.933] | 87% | +0.073 [0.015..0.131] | +0.139 [-0.412..0.679] | 0.0 |
| Session replay (snapshot) | 10 | 81 | 19816 | -0.104 | -0.126 | 67% [0.568..0.765] | 84% | +0.015 [-0.045..0.074] | -0.012 [-0.264..0.237] | 0.0 |
| Session replay (snapshot) | 20 | 76 | 19747 | -0.126 | -0.130 | 68% [0.579..0.776] | 86% | +0.008 [-0.058..0.07] | -0.022 [-0.291..0.235] | 0.0 |
| Shadow (to 2026-12-01) | 10 | 137 | 8872 | -0.226 | -0.051 | 60% [0.518..0.679] | 59% | -0.103 [-0.151..-0.051] | +0.023 [-0.148..0.19] | 0.0 |
| Shadow (to 2026-12-01) | 20 | 102 | 8373 | -0.197 | -0.069 | 62% [0.52..0.706] | 62% | -0.091 [-0.15..-0.029] | +0.060 [-0.149..0.256] | 0.0 |
| Live earlier (to 2026-12-01), benchmark | 10 | 137 | 8872 | -0.207 | -0.051 | 57% [0.489..0.65] | 59% | -0.090 [-0.143..-0.037] | +0.052 [-0.125..0.22] | 0.0 |
| Live earlier (to 2026-12-01), benchmark | 20 | 102 | 8373 | -0.174 | -0.069 | 60% [0.5..0.696] | 62% | -0.074 [-0.14..-0.007] | +0.087 [-0.114..0.297] | 0.0 |
| Session replay calibrated (to 2026-12-01) | 10 | 129 | 8123 | -0.199 | -0.051 | 58% [0.496..0.667] | 59% | -0.094 [-0.151..-0.041] | +0.052 [-0.116..0.221] | 0.0 |
| Session replay calibrated (to 2026-12-01) | 20 | 94 | 7624 | -0.193 | -0.070 | 60% [0.489..0.691] | 62% | -0.094 [-0.168..-0.025] | +0.061 [-0.151..0.273] | 0.0 |
| Session replay calibrated, extra only (to 2026-12-01) | 10 | 67 | 4892 | +0.173 | -0.049 | 43% [0.313..0.567] | 63% | +0.146 [0.025..0.261] | -0.032 [-0.292..0.236] | 0.0 |
| Session replay calibrated, extra only (to 2026-12-01) | 20 | 51 | 4652 | +0.135 | -0.056 | 39% [0.255..0.529] | 65% | +0.142 [0.009..0.278] | -0.107 [-0.399..0.198] | 0.0 |

## Reading

- **No source earns weight** (every Spearman CI spans 0). Unchanged from 12-19, 12-17 and 11-17.
- Live earlier ranks later live at Spearman +0.05 / +0.09; calibrated Session replay +0.05 / +0.06: on par with live,
  both ~0. Replay "extra only" trades stay rosy (+0.14 / +0.17R vs later live −0.05R, sign hit 39–43%).
- 2-year screen still overstates (+0.12–0.15R shrunk bias, sign hit 23–26% vs naive 73–74%).

## Weekly replay recheck (PR #346, docs/live/replay.json + research/replay_cal/weekly/2026-12-24)

Pooled replay vs live, 11-17..12-24, 27 sessions × 9 accounts: **match 97.3%** (12-18: 94.7%; same 11-17..12-18 window
re-scored this run: 97.1%), extra 9.2%, R bias +0.024R [+0.019, +0.028] (rosier than live), daily corr 0.99. The gain
comes from the half-day fix (11-27: 412 → 496 replay trades vs 490 live) and 12-03 (471 → 622 vs 545 live; last week's
12-03 replay stopped short, cause not pinned). Pooled match crossed the 95% "partial" tier (0.2) by the match bar of
config/effective_sessions.json; it fails the 0.35 tier (extra > 2%, optimistic) and rule 21. Config not changed: owner
proposal (owner inbox 2026-12-26). Per account all 9 now ≥ 95% (newly: Testing H, G, A, C, F, Generator).

Educational only — not financial advice.
