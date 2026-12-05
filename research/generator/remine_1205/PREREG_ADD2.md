# GEN RE-MINE 1205 — addendum 2 (written after the ADD1 screen, before any ADD2 scoring)

Educational only — not financial advice. Same rules as PREREG.md / PREREG_ADD1.md; locked block never read.

## What base + ADD1 showed (T3 only)
- Base 8,000: 13 gate passers, best day t 1.92. ADD1 6,000 (hold/holdtr): 30 gate passers, best day t 2.01.
- Random-sample diagnostic (1,200 specs per run, n >= 50): GROSS day t on T3 has mean -0.07 / +0.08 and sd 1.11 / 1.09
  — the shape of pure chance. The generator grammar carries no gross signal on T3; costs then push it negative.
- Several of the best ADD1 specs share one known mechanism: market intraday momentum (a strong index move from the
  open tends to continue into the close; Gao, Han, Li & Zhou 2018), traded through high-ATR stocks moving with the index.

## ADD2 search space: a fixed mechanism grid (no random draws)
Long when the index is up from its open, short when down (mirror), entry on the first qualifying 5-minute bar, flat 15:55:
- context: spy_fo (> x / < -x, x ∈ {0.5, 1.0} %) or qqq_fo (x ∈ {0.6, 1.2} %)            (2 × 2)
- window: LATE 14:00-15:00 or PM 13:00-15:00                                                     (2)
- stock moves with the index: fromOpen_atr >= 0.5 (long) / <= -0.5 (short), or no stock filter (2)
- cost floor atr_d_pct >= 2.0 or >= 3.0                                                         (2)
- geometry hold or holdtr (R = 0.25 x daily ATR)                                                (2)
- side long / short                                                                              (2)
- ADV floor $50M fixed. **128 configs.** Same screen engine as ADD1 (T3 hold panel).

## Threshold, selection, checks
Combined N = 8,000 + 6,000 + 128 = 14,128 → **t* = 3.96** (same formula) for every verdict in the report.
Same T3 gate, top picks by T3 day t (overlap < 0.60), exact engine T3 → T2 → 2024-26, same BENCH PASS bar.
