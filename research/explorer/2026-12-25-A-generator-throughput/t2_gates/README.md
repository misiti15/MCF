Educational only — not financial advice
# T2: do gates G1a and G5 keep the better specs? (2-year screen, Track A, 2026-10-08..12-23, 49 clean sessions; no Live data)
**Result: both NOT SHOWN, UNDERPOWERED.** Neither gate is shown to keep, or to throw away, better specs. What each gate keeps still lost money after costs.
Every number here is from the 2-year screen engine (LR8 costs in), never Live. Excess = R minus the average stock at the same date, minute, side and exit.
| | G1a: positive in both blocks v not | G5: best fifth on H1 v the rest, scored on H2 |
|---|---|---|
| kept / rejected scored | 282 / 28,147 | 5,642 / 22,567 |
| SE: 1-day / 5-day bootstrap / history windows | 0.0172 / 0.0145 / **0.0264** (7 windows) | 0.0124 / 0.0142 / **0.0183** (16 windows) |
| **smallest visible gap, net / gross** (saved first, se.json) | **0.0896R / 0.0874R** | **0.0622R / 0.0594R** |
| net excess gap (95% range) | **+0.0262R** (-0.038 to +0.091) | **+0.0082R** (-0.031 to +0.047) |
| gross excess gap (95% range) | +0.0097R (-0.053 to +0.073) | +0.0011R (-0.036 to +0.038) |
| p / Holm over 2 | 0.36 / 0.72 | 0.66 / 0.72 |
| net gap w/o best day / best two | +0.0192 / +0.0140 | +0.0009 / **-0.0069** |
| gross gap w/o best day / best two | +0.0031 / **-0.0018** | -0.0057 / -0.0136 |
| net gap, no floor: day average / pooled | +0.0188 / +0.0253 | **-0.0049 / -0.0046** (depends on the floor) |
| net gap H1 / H2 (gross) | +0.0175 / +0.0224 (-0.0020 / +0.0093) | H2 only |
| raw R kept (w/o best day; best two; day t) | **-0.0847** (-0.1145; -0.1348; -4.6) | **-0.0970** (-0.1117; -0.1210; -5.3) |
| raw R rejected (same) | -0.1258 (-0.1363; -0.1421; -11.5) | -0.1082 (-0.1136; -0.1169; -14.3) |
| dropped by the floor, kept / rejected | 0.7% (2 of 284) / 0.1% (19 of 28,166) | 0.8% of 28,450 before ranking; after it 0.8% / 0.4% |
Best-day share is n/a for every group because every total is negative. About 63% of the G1a net gap disappears before costs, so much of it is a cost difference, not better entries.
G1a by cell, net: long capped +0.025, long open +0.050, short capped +0.045, short open -0.053.
**Sensitivities (no verdict).** G1a net gap: labels without 2025-03-03..03-21 +0.0281 (243 of 284 kept specs unchanged), plain-redraw keys +0.0341, 30-trade floor +0.0236.
G5 net: +0.0075 (activity filter only), +0.0085, +0.0086. G5 inside tier 1: +0.0018, -0.0144 w/o its best two days (47 v 182 specs, 1 cell too thin, dropped).
Other window choices: G1a counted from 2025-03-24 p 0.33; G5 with 7 separate 27+22-day windows p 0.65.
**G1b and rejects by reason (description; same side and exit mix as tier 1; raw R after costs, w/o best day, w/o top 2 days, day t).** G1b net gap -0.0009R:
272 specs positive in both blocks trade outside 1-40 a day (260 too rare, 12 too busy); 39% of them miss the floor. Raw R: these -0.1076 (-0.1188; -0.1307; t -3.9).
| group | specs (scored) | net excess | gross excess | raw R | w/o best day; best two | day t |
|---|---|---|---|---|---|---|
| tier 1 (kept) | 284 (282) | +0.0277 | +0.0145 | -0.0847 | -0.1145; -0.1348 | -4.6 |
| train block (to 2025-12) fails only | 2,019 (2,014) | +0.0139 | +0.0065 | -0.1502 | -0.1657; -0.1802 | -3.6 |
| 2026 block fails only | 2,233 (2,229) | +0.0220 | +0.0113 | **-0.0705** | -0.0906; -0.1065 | -4.2 |
| both fail | 23,914 (23,904) | -0.0019 | +0.0040 | -0.1289 | -0.1371; -0.1409 | -13.3 |
| too rare (< 1 a day) | 4,677 (3,239) | +0.0014 | +0.0109 | -0.1229 | -0.1324; -0.1374 | -12.2 |
| too busy (> 40 a day) | 10,286 (10,286) | +0.0051 | +0.0000 | -0.1236 | -0.1355; -0.1407 | -11.0 |
**Limits.** 49 sessions, one autumn. Labels are as rebuilt (addendum A1), not the logged picks. The grammar was fixed on 10-19, after 8 of these sessions.
B3 already showed that cost explains most carry-over, so a cost-shaped answer was expected. Lost good specs, T3, Track B and G2-G4 are not in this folder.
**Choices the frozen text left open, fixed before the gaps were read:** listed at the top of score.py (windows counted back from 10-07; G5 windows; no-floor averaging; picks held fixed in the bootstrap).
Both main gaps were recomputed with separate pandas code: G1a equal to 4 decimals; G5 +0.0081 / +0.0010 (one-spec rounding of "a fifth").
Files: march.py, score.py (`se`, then `gaps`), se.json, results.json, chart.py, ../charts/gates.png. Configs counted: 2.
