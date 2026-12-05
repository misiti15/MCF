# GEN RE-MINE 1205 — interim status (2026-12-05 ~02:35 ET)

Educational only — not financial advice. Research only; locked block never read; LIVE-L costs decide.

**So far: 0 BENCH PASS.** Configs scored on T3: 14,128 (base 8,000 + ADD1 6,000 + ADD2 128); t* = 3.96.

- Base (generator grammar, t05s1/t1s1/t1s05): 13 / 8,000 met the T3 gate; best T3 day t 1.92. All 13 through the exact
  engine on T3 → T2 → 2024-26: 0 pass. On T2, 0/13 have avg R > 0 with w/o-best-day > 0 (best: GEN-RM1205-08, +0.060 on
  16 trades, best day 90%).
- ADD1 (hold / holdtr): 30 / 6,000 met the T3 gate; best T3 day t 2.01. Exact engine running (2024-26 raw hits, then T3, T2).
- ADD2 (market intraday momentum grid, 128): 2 met the gate (best t 1.05, near-duplicates → 1 candidate); dropped by the
  pre-registered roster-overlap rule (0.81 with NM-RWN4-ns2-spyup05-notfri-short).
- Diagnostic: on a random 1,200-spec sample per run, GROSS T3 day t has mean −0.07 / +0.08, sd 1.11 / 1.09 — the shape of
  chance. The grammar carries no gross signal on T3; LIVE-L (≈ 0.127R per trade) then pushes it negative.
  No T3 config came within 1.9 of t*, so a pass is not reachable from this search; final numbers by 05:15 ET.
