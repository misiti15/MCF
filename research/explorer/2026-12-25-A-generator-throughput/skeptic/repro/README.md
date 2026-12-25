Educational only — not financial advice
# Skeptic 1: can the A10 numbers be reproduced? Yes. No number needs correcting.
gates.py and t3.py were written from the frozen documents and run before I opened the scorers' code (I had seen their summary, so not blind to their results).
explain.py came afterwards: it splits up the differences and rebuilds a sample of the input. Screen = **2-year screen** engine, LR8 costs; **Live** = run 1, LR8. Never averaged together.

**Gates (2-year screen, 49 clean sessions 2026-10-08..12-23)**
| | G1a: theirs / mine | G5: theirs / mine |
|---|---|---|
| kept / rejected scored | 282 / 28,147, same | 5,642 / 22,567, same |
| net gap | +0.0262 / +0.0262 | +0.0082 / +0.0082 |
| gross gap | +0.0097 / +0.0097 | +0.0011 / +0.0011 |
| SE used, net (history windows) | 0.0264 / 0.0264 | 0.0183 / 0.0183 |
| SE, gross | 0.0257 / 0.0256 | 0.0175 / 0.0175 |
| p, Holm p | 0.358, 0.717 / 0.359, 0.719 | 0.66, 0.72 / 0.66, 0.72 |
| smallest visible gap, net | 0.0896 / 0.0896 | 0.0622 / 0.0622 |
| net gap w/o best day, best two | +0.0192, +0.0140 / same | +0.0009, -0.0069 / same |
| net gap without a floor, per day / pooled | +0.0188, +0.0253 / +0.0188, +0.0254 | -0.0049, -0.0046 / same |
| raw R kept (w/o best day; w/o top 2 days; day t) | -0.0847 (-0.1145; -0.1348; -4.58) / same | -0.0970 (-0.1117; -0.1210; -5.31) / same |
| raw R rejected (same) | -0.1258 (-0.1363; -0.1421; -11.5) / same | -0.1082 (-0.1136; -0.1169; -14.3) / same |
G1a net gap in H1 / H2: +0.0175 / +0.0224, same. Best-day share is n/a for all these groups (totals are negative). Both gates: NOT SHOWN, UNDERPOWERED. Confirmed.

**T3 (Live v 2-year screen, same symbol-days)**: 96 setups, correlation 0.891, both. 95% range 0.819 to 0.958 (theirs), 0.817 to 0.957 (mine; other random draws). 8,625 trades,
bias -0.0272R, never taken Live 62.8%, Live trades not in the screen 30.9%: identical. Live -0.1025 (w/o best day -0.1199, w/o top 2 -0.1319, share n/a, day t -2.31);
screen -0.0753 (-0.0963, -0.1106, n/a, -1.44): identical. PASS confirmed. Added check: with each day's side average removed, the correlation is 0.885 (0.791 to 0.952), so it is not just shared market days.

**Differences above 0.002R in my first run: only in raw group records, all from weighting**
| 2-year screen | theirs | my first run | why |
|---|---|---|---|
| G1a rejected raw R | -0.1258 (day t -11.5) | -0.1146 per spec, -0.1081 per trade (day t -26.9) | they weight the four side/exit cells like the kept group; I took the plain average |
| G1a kept w/o best day / top 2 | -0.1145 / -0.1348 | -0.1463 / -0.1675 | they average specs; I averaged trades |
| G5 kept raw R; w/o best day / top 2 | -0.0970; -0.1117 / -0.1210 | -0.0810; -0.1034 / -0.1176 per trade | same |
| G5 rejected raw R; w/o best day / top 2 | -0.1082; -0.1136 / -0.1169 | -0.0997; -0.1086 / -0.1087 per trade | same |
**Which is right:** theirs. The frozen score is one average per spec, compared inside cells and weighted by kept specs. With that weighting I get their figures to 4 decimals.
**Wording point:** -0.0847 is the average *spec*. The average *trade* of the G1a kept specs lost more: -0.1016 (w/o best day -0.1463, w/o top 2 -0.1675, share n/a, day t -4.58).
**Input check:** I rebuilt forward.npz rows for 484 specs (all 284 kept, 200 random rejected; 337,260 trades) from the panel columns with my own code: 0 trade-count differences, largest daily R-sum difference 0.0001R.
**Not checked:** the panel itself, the redraw, whether SEs really were saved before the gaps, t2_lost, and the MP trade (Live +16.63R, 2026-11-18). Without MP: correlation 0.919 (0.868 to 0.960).
Run: MCF_ROOT and A10_PANEL set, `python3 -B gates.py`, `t3.py`, `explain.py`. Output: results.json.
