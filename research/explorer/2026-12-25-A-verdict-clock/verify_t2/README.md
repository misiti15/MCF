Educational only — not financial advice

# Check of T2 (verdict-clock forecast): the FAIL stands

Live outcomes, FORECAST methods. Own code (`verify.py`, a different way of drawing F3) written before opening the track's code. The track's
script, re-run in a temporary copy, gave byte-identical files. 10 configurations: the 7 registered ones plus 3 exploratory after the freeze.

| Hold-out, F3 k=5 | Track | Own code | Own, without 12-24 |
|---|---|---|---|
| 80% range covers | 91.5% | 91.5% | 91.5% (track 90.4%) |
| Forecast / actual trades | 1.71 | 1.72 | 1.67 (track 1.66) |
| Brier F3 / F1 | .0873 / .0878 | .0875 / .0878 | .0925 / .0930 |
| Worst upper limit vs F1 | +.029 | +.031 | +.024 |

- **Differences:** same 94 setups, outcomes, pools and F0-F2. F3 differs only by random draws (largest chance gap 0.032).
- **k:** k=5 in all 5 seeds. It rests on the 12-01 window; k=10 was slightly better on 11-13. The setup-bootstrap range of the loss gap includes 0.
- **Bar 1 is a near miss:** without 12-24 it is 85 of 94, one setup over the limit. Without the five movers and 12-24 it passes or
  fails on the seed (89.9% or 91.0%). The verdict does not depend on it.
- **Bar 2 is a clear miss:** ratio range 1.33-2.31 (setups), 1.43-4.32 (families), 1.13-2.69 (days and setups resampled together);
  1.2 or less in 4.5% of the last. Dropping any one day leaves 1.61-1.99.
- **Bar 3:** with days resampled too, the F3 - F1 Brier range is -.041 to +.020 (families -.037 to +.026). Still not below 0.
- **"0 of 55 under 20% crossed":** true, but F3 expected about 5 there, and without 12-24 it is 0 or 1 by seed. Ordering skill is not
  special to F3: AUC F3 .947, F1 .944, current trade count alone .900.
- **"No better than F1" holds on Brier only.** F1's Poisson 80% range covers just 57%, and F3 has the lower log loss (.293 vs .410,
  exploratory). Fair wording: "not shown to be better than F1 on the registered score".
- **Pool cause:** F3 / actual is 3.1x for the 26 "all setups" pool setups and 1.5x for the 68 family-pool setups, in line with the track's
  explanation. A pool of setups under 30 trades gave 0.76, too LOW. That hold-out look is now used up; only fresh sessions can test it.
- **Leakage:** none found in the code. Dates after the cut-off are used only for eligibility, h and outcomes (declared look-ahead).
  The files were rewritten seconds apart and are not committed, so "k frozen first" rests on the code and the track's word.

Rules changed 12-02, 12-07, 12-09, 12-15 and 12-21; nothing re-weighted. 11-27 and 12-24 were half days. One 9-session window.
