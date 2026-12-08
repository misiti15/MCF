Educational only — not financial advice.

# OV-05 Consensus signals — notes (2026-12-08)

**Verdict: INCONCLUSIVE (no usable edge).** 36 configs (PREREG.md). Primary cell = Live, 15-min backward window,
threshold 2, coarse families. Sources: **Live** (journal run 1, LR8 R after costs, all 10 accounts incl. Graveyard,
sessions 2026-11-02..12-07, 25 sessions, 28,423 lots) and **What-if (simulated)** (runner what-if of skipped/rejected
signals, LIVE-L R, 50,330 rows, shortability skips dropped). Never blended.

| class (15 min, coarse) | Live n | Live avg R | Live w/o best day | What-if n | What-if avg R |
|---|---|---|---|---|---|
| lone | 24,532 | -0.159 | -0.167 | 43,800 | -0.128 |
| 2 families | 2,942 | -0.128 | -0.143 | 5,062 | -0.072 |
| 3+ families | 949 | -0.068 | -0.193 (w/o top 2: -0.244) | 1,468 | -0.179 |

- Raw averages favour consensus a little, but much of that is *which* setups co-fire. Compared with each setup's own
  average (within-setup lift): consensus minus rest = **+0.021R Live** (day-paired +0.005R, t 0.14) and **+0.025R
  What-if** (day-paired +0.052R, t 1.13). The bar was +0.05R with t >= 2. All 12 Live cells: lift +0.015..+0.093R, best
  paired t 0.6. 3+ families looks good only because one day carries it (Live 5-min: +0.021 avg, -0.088 w/o best day).
- Opposite-side conflict (one long, one short, different families, 15 min): 6.0% of Live lots; avg -0.132 vs -0.154
  without conflict; within-setup +0.031 (t 0.49); What-if -0.006. Conflicts do not hurt and do not help.
- Rule change inside the window (ARENA 12-02, HALT-SCALE-1202 12-03): from 12-02 the Live sign reverses (consensus
  -0.013 vs lone +0.045 within-setup, only 278 consensus lots).
- By family (Live, 15 min): NS +0.11, heat_fade +0.26, exhaustion +0.12 on small samples; RW -0.05, L3 -0.03, ULT -0.04.
  Not a basis for a gate (rule 26: no live per-setup filters from short samples).
- **Stacked same-bet exposure** (CLAUDE.md Primary compatibility): 37% of Live lots (10,562 in 3,023 symbol-side-days)
  sit in same-name, same-side, same-day piles across 2+ families: -2,032.6R, -0.192R a lot vs -0.153R overall (raw, not
  within-setup). Worst: 11-25 gold-miner shorts (INIO -19.75R, EGO -18.14R, NUGT -17.05R, GDXJ -16.10R) and PANW 11-27
  -17.89R. The 12-07 pile-ups (owner inbox: CWT14-failbrk-orl-p10-long-WB5 19 lots -10.80R, GEN-261205-04 26 lots -8.06R)
  were same-setup piles; this is the cross-family version. Any cap on it is a rule-26 guarded item (P8 daily caps cut R
  50-100%, research/consultant_p3/RESULTS.md; sat1024 open-risk limit failed on 2 years): analysis only, owner decides.
- 2-year backtest check: **not available** — no per-setup multi-family 2-year trade lists are on disk (bench10 work
  dirs / lab frames research/history2y/data absent); no new simulator built (ENG1-A).

Next step: no confidence score. Re-check once after ~15 more ARENA sessions. Files: consensus.py, results_raw.json
(every cell), results.json.
