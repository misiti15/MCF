Educational only — not financial advice

# OV-10 "Where do costs eat the edge?" — results (2026-12-08 overnight, analysis only)

**Verdict: FAIL on the pre-registered picker test** (re-ranking on all-in R does not beat today's LR8 ranking); the
cost map is descriptive. **13 configs** (PREREG.md, committed before scoring). Live journals run 1, all 10 accounts,
39,859 lots, 44 sessions 2026-10-06..12-07, identical signals once, LR8 R. Decision price = `orders.entry_ref`.
Latency / limit-entry projects are GUARDED (rule 26): nothing here proposes an execution change.

## Failures first
- **Picker re-rank (walk-forward Monday pick, `primary_candidates._wf_proven`, scored with `_sim_book`, non-Graveyard,
  weeks 10-19..12-07). All books scored on LR8 R:**
  | ranker | N | weekly overlap with today | trades | total R | avg R | paired day t vs today | $100k @1% |
  |---|---|---|---|---|---|---|---|
  | P0 today (LR8) | 5 | 1.00 | 1,110 | −240.0 | −0.216 | — | −21.3% |
  | P1 before-cost | 5 | 0.75 | 1,424 | −215.1 | −0.151 | 0.73 | −28.8% |
  | P2 all-in | 5 | 0.88 | 1,184 | −225.2 | −0.190 | 1.24 | −23.2% |
  | P0 today (LR8) | 10 | 1.00 | 1,616 | −273.3 | −0.169 | — | −40.3% |
  | P1 before-cost | 10 | 0.88 | 2,764 | −518.6 | −0.188 | **−2.10** | −52.2% |
  | P2 all-in | 10 | 0.92 | 1,622 | −285.7 | −0.176 | −0.75 | −45.9% |
  Random N from the same weekly eligible pool (200 draws): top 5 −151.9R (p5..p95 −284.9..−30.5), top 10 −313.8R
  (−376.4..−201.3). P2 vs P0: +0.026R/trade (top 5), −0.007R/trade (top 10) — fails the > 0.03R & t ≥ 1.5 bar.
  **Ranking on before-cost R makes the top 10 clearly worse.** All books are negative, so best-day share is undefined
  (w/o best day / top 2 in detail.json). Side finding: over these 7 weeks the walk-forward picks did no better than
  random picks from the same pool (P0 top 5 −240R vs random mean −152R; top 10 −273R vs −314R) — 7 weeks only.

## Results — where the edge goes (average live lot, R on decision risk)
gross at the decision price **−0.067** → entry slip **−0.038** → stop slip **−0.001** → LR8 modelled costs **−0.047** →
all-in **−0.153** (house LR8 R −0.157, paper fill R −0.108). **Friction ≈ 0.087R per trade**, same for shorts (0.089) and
longs (0.084). Even before friction the average lot is negative: costs are not the only problem.
- 178 setups with ≥ 30 lots: 63 positive before costs, 37 positive on LR8, 39 positive all-in.
- **31 setups (6,448 lots) are positive before costs but ≤ 0 on LR8.** Their friction is 0.109R vs 0.084R for the rest,
  driven by **entry slip (0.047 vs 0.036) and stop slip (0.015 vs 0.001)** — not by price, size or stop distance (median
  $74, 10 shares, stop 124 bps vs $77, 11 shares, 112 bps). Only **3** keep a before-cost edge without their best day
  with day t ≥ 1: **MF3-open-flowsell-rsi5hi** (gross +0.101, LR8 −0.053, 134 lots), **NS4-pm-vwap-reclaim-oversold-
  short-FD** (+0.151 → −0.034, 69), **GEN-261028-02-VWAPxDn-NewLOD-AM-QQQgt0p6-t1s1-long** (+0.158 → −0.083, 131, 6
  sessions). Five more are positive w/o best day but t < 1 (MF5, MF1-945-FD — stop only 29 bps, modelled cost 0.17R —
  NS4, NS1, CWT12-flag). The big ones (RW7-gapdn-bounce-early-short-FD 1,173 lots, CWT14-failbrk-orl-p10-lowvol-long 816)
  had a before-cost edge that disappears without their best day.
- **Features (friction per lot, all lots):** stop distance quartiles tight→wide 0.126 / 0.105 / 0.073 / 0.042R (the
  biggest driver); quoted spread quartiles 0.064 / 0.085 / 0.096 / 0.103R (entry slip 0.008 → 0.063R); price <$10
  0.115R, $10-30 0.086, $30-100 0.082, ≥$100 0.088; shares <10 0.082, 10-49 0.087, 50-199 0.102, ≥200 0.110; entry hour
  10:00-10:59 ET highest 0.102R, 14:00 lowest 0.071R; shorts vs longs 0.089 / 0.084.

## Plain words
Each trade gives up roughly a tenth of an R between the signal price and the final result — about half from the fill
being worse than the signal price, half from real-world costs. Tight stops and wide spreads make it worse. A few setups
are only negative because of that friction, but most "positive before costs" setups were thin to begin with. Ranking
the weekly picks on after-cost R (what we do now) is right; ignoring costs would pick worse.

## Next step
No picker change. Use the friction map when judging setups (tight-stop / wide-spread setups need a bigger before-cost
edge). The 3 robust cost-eaten setups could get a cost-side Workbench look (wider stop, fewer wide-spread names) — owner
must approve; entry-latency / limit-entry work stays guarded.
Rule changes in the window: Testing cost filter 10-30, LR8 11-12 (all lots re-costed), TSZ1 11-17, ARENA-U2 12-02,
HALT-SCALE-1202 12-03 — the mix of setups and sizes differs across the window.

Scripts: `extract.py` (journals), `score.py` (decomposition + picker, reuses mcf.report.primary_candidates / c20 from the
default branch); full output `detail.json`.
