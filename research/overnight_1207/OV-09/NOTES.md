Educational only — not financial advice

# OV-09 "Borrow signals" — results (2026-12-08 overnight, research only)

**Verdict: INCONCLUSIVE overall** — Q1 (flip → squeeze) FAIL · Q2 (our shorts in flipping names) PROMISING, early ·
Q3 (ETB block stable) PASS, with a big caveat · Q1b INCONCLUSIVE. **10 configs** pre-registered (PREREG.md, committed
before scoring); every one reported below. Data window 2026-10-06..12-07 (44 sessions); locked block not touched.

**How much borrow history exists:** the PRE1 recorder branch `mcf-data-borrow` has only **7 days** (dead 11-06..11-25,
OPS-PRE1). The flip history used here is the `universe.csv` git history on `mcf-data`: **40 morning snapshots
(10-07..12-07), 39 pairs, ~5,000 flips each way** (Alpaca's ETB list churns ~130 names/day each way; 42% of the names
that lose ETB do it 3+ times). shortable == easy_to_borrow on almost every row, so "lost shortable" = "lost ETB".
No borrow-fee data exists (Alpaca gives flags only). Early evidence — 2 months.

## Failures first
- **Q1 FAIL — no squeeze.** ETB→HTB names vs matched names that stayed ETB (same day × ATR quintile × prior-day-return
  quintile), Alpaca SIP daily bars:
  | horizon | events | flip − control | day t | w/o top 2 days |
  |---|---|---|---|---|
  | day of flip, open→close | 5,019 | **−0.11%** | −2.04 | −0.07% |
  | next day close→close | 4,874 | 0.00% | 0.18 | +0.06% |
  | 2 days | 4,714 | −0.15% | −1.56 | −0.07% |
  HTB→ETB (regained): +0.06% / +0.01% / +0.09% (t −0.14 / 0.78 / 1.93). None reaches the pre-declared ±0.30% bar.
  Intraday +10% spikes: 0.92% of flip days vs 0.92% for stayed-ETB — identical. **But names that STAY hard-to-borrow
  spike +10% on 4.2% of days (4.5x).** Daily bars only: open→close, not 09:50→close (MF never enters before 09:50).
- **Q1b INCONCLUSIVE.** Inside the same setup and day, ETB-blocked shorts (what-if engine, gross −0.159R) vs the shorts
  that were taken (live paper fills, gross −0.133R, LR8 −0.179R): daily difference +0.08R, t 1.36, 44 days. Different
  engines — not a clean comparison.

## Results
- **Q3 — the ETB block is a stable saver (as audited).** "not shortable/ETB" what-if net R in each blocked audit:
  10-26 +92.5 · 10-29 +40.6 · 11-02 −282.0 · 11-05 −61.9 · 11-09 −78.3 · 11-12 −105.2 · 11-19 −226.0 · 11-23 −238.6 ·
  11-26 −770.9 · 11-30 −7.7 · 12-03 −32.1 · 12-07 −113.7 (11-16 lean, unpriced) → **saved in 10 of 12 windows, −1,783R
  net**; biggest window (11-24/25) = 40% of the savings. The 12-07 audit's −113.7R is in line with the run since
  early November; it was a cost only in the first two October windows.
  Rebuilt per session from the what-if run, **first signal per setup/symbol/day** (U9-ETB, from 11-19, writes one row
  per setup/symbol/day; before that refires repeat): 9,930 blocked shorts, gross −1,509R, **net −2,398R (−0.24R
  each, audit cost model)**, saved in **70.5% of 44 sessions**, day t 2.7, best day 32% of savings, **still −1,639R
  without the best day and −1,379R without the top 2**. Every account saved (Testing D least: −5.8R). Before 11-19
  −0.17R each, from 11-19 −0.34R each.
  **Caveats (important):** 94% of blocked names are leveraged/inverse ETFs (HIMZ, MSTZ, NVD, TSLG, PLTD, KORU…) that
  could not be borrowed in real money anyway; the shorts of the SAME setups that were taken lost too (LR8 −0.18R), so
  most of the "saving" is that these short setups lose in general, not that HTB names are special (Q1b). Audit cost
  model (fixed $0.01+1bp/side, +$0.02 stops), not LR8.
- **Q2 — PROMISING (early): our live shorts in names whose borrow flag flipped recently do worse.** Live run 1, LR8 R,
  within-setup (each lot vs its setup's mean):
  | flag | lots | flagged avg | others avg | within-setup effect | day t | w/o best day | w/o top 2 days |
  |---|---|---|---|---|---|---|---|
  | flipped in last 5 snapshots | 534 | −0.350 | −0.151 | **−0.137R** | −1.89 | −0.120 | −0.153 |
  | flipped in last 10 snapshots | 852 | −0.301 | −0.150 | **−0.105R** | −2.03 | −0.107 | −0.082 |
  Mostly ETF-like names (N10: ETF-like −0.113R on 620 lots, stocks −0.065R on 232); 100 setups; mixed by setup
  (L3-gap-slope-fromopen-FD −0.53R on 50, RW7-gapdn-bounce-early-short-FD +0.26R on 37). Longs in the same names did
  +0.07R better (sanity row) — consistent with these names leaning up against shorts. With 10 configs a t ≈ 2 is
  borderline; only 73 flagged lots since ARENA (12-02).

## Plain words
Losing borrow does not start a squeeze; the names drift a hair lower. Names that stay hard to borrow are the jumpy ones,
which is one reason the block keeps paying. The block itself is reliably saving R, but mostly because those short setups
lose either way and the names are leveraged ETFs we could not short for real. Our shorts in names whose borrow status
keeps flipping look worse — worth a forward watch, not a rule yet.

## Next step
Recorder keeps running. Backlog idea (cross-setup short filter — owner must approve, not built): skip shorts in names
whose ETB flag flipped in the last 10 sessions; re-check Q2 after ~20 more sessions on forward data only.
Rule changes in the window: U9-ETB 11-19, LR8 11-12 (re-costed), ARENA-U2 12-02, HALT-SCALE-1202 12-03.

Scripts: `fetch_daily.py`, `q1_flips.py`, `q23.py` (+ `../OV-10/extract.py` for journals); full output `detail.json`.
