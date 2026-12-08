Educational only — not financial advice.

# OV-01 "Better picker" — FAIL (keep C20)

Pre-registered in PREREG.md (commit 2547a07cfd) before scoring. 14 configs (7 ranking keys x top 5 / top 10) + a
random-pick baseline (200 draws). Engine reused: mcf.report.primary_candidates (witis4 49221f4d) `_wf_proven` gate +
`_sim_book`; reproduction matched the card exactly (C20 top10 $59,663, top5 $78,716, every setup $39,355).
Scripts: common.py (loader), picker.py. Full table: results.json `table`; weekly series: raw_scores.json.

**Live** (8 Monday picks 10-19..12-07; ARENA 12-02 and HALT-SCALE-1202 12-03 inside the window): no challenger is
distinguishable from C20 (all paired weekly |t| < 1.3). Eligible pool was only 3-15 setups a week, so most weeks every
rule picks the same book. Best-looking: min(whole, last-20) top 5 = $91,415 / -51.7R vs C20 $78,716 / -240R — it
differs from C20 in 2 of 8 weeks (t 0.98) and loses on the 2-year backtest. Random 5 of the eligible list: mean -156R,
C20 top 5 at the 18th percentile; random 10: -323R, C20 top 10 at the 84th. **So the live improvement over "run
everything" comes from the eligibility gate and running fewer setups, not from the C20 order.**

**2-year backtest** (WB-TOP30-1204 parent run, bench10 engine, 58 setups, 80 weeks from 2025-03-31): C20 beats every
challenger at both sizes (paired weekly t from -0.5 to -1.9 against them; shrunk k50/k150 at top 10: t about -3 with
the largest week dropped). C20 beats random (85th-96th percentile even without its best week), but 85-88% of its R is
the April 2025 crash week: without it C20 top 5 = +83R over 79 weeks, avg R w/o top 2 days +0.005. Day-clustered t
2.11 (top 5), -0.55 (top 10).

How little live data this is: 8 weeks, 1 of them a single session; a real difference of 20R/week would need ~30+ weeks
to show at t = 2 given the weekly spread seen here.

Next: keep C20; look at the eligibility gate instead; re-run picker.py at >= 20 live weekly picks.
