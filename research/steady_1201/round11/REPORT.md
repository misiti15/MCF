# STEADY_1201 round 11: LIVE-L cost audit (not a setup search)

Educational only — not financial advice.

**Verdict: LIVE-L overstates the non-spread cost of the round-9/10 in-play market orders.** Its b × w term charges
22-47 bps per round trip (0.027-0.029R) on R9D / R9F / R10B / R10F. about 30,000 paper market fills show about 0.3 bps
beyond the quoted spread. A conservative real-market upper bound is about 16 bps. **No row passes after the
correction:** strict 0/8 (row × split) and SOLID 0/8 under every cost model, including zero extra cost. The best result
is R10B on CHECK at +0.009R (t 0.39) with spread + LR8 only; it is −0.021R on T2. Full tables: `out/tables.md`.

## 1. Where LIVE-L comes from
- Fitted in `research/primshorts_1126/calib_live.py` (data from `load_live.py`, cells in `cells_live.json`). It uses
  run-1 closed trades from all 10 paper journals (Primary, Testing 1/2, D/E/F, Gen, Graveyard, Explore 1, Live Lab),
  2026-10-06..2026-11-25. These are Alpaca **paper** fills. 32,131 trades were left after cleaning: 9,104 market,
  11,471 stop and 11,556 target exits. Fitted on even days, validated on odd days (n 16,165), then refit on all days.
- Model: cost_R = a / w + b, fitted by OLS on winsorised per-trade cost in R.
  - Cost is measured against the decision-bar close for entries and the exit-minute 1-min open for market exits. It is
    not measured against the NBBO at submission.
  - The model is split only by price bucket (5 buckets) × exit kind (market / stop / target).
  - It is **pooled** over volatility, spread, time of day, liquidity, account and setup.
  - Every entry is a market order, so order type enters only through the exit kind.
  - A side split was tried and not adopted.
  - The calibration median stop width is 108 bps. In rounds 9-10 the median R unit is 670-1,500 bps.
- **Mechanism (section 2 of the tables):**
  - Quoted spread in bps rises with stop width, because wide-stop names are wide-quoted. Fitting a / w + b to the
    half-spread alone puts almost all of it in b: b = 0.040R on entries and 0.026R on exits, with a ≈ 0.3 bps.
  - Rounds 6-10 dropped a as "the spread part", paid the spread at real quotes, and kept b × w.
  - So b × w **double-counts the spread**, then scales it linearly to stop widths 6-14× outside the calibration range.

## 2. Measured slippage (paper fills vs SIP NBBO; day-clustered bootstrap 95 % CI)
Primary fills come from Alpaca orders and FILL activities (GET only): 3,240 filled orders over 40 days, with
broker-confirmed submitted_at / filled_at. The other 9 accounts come from their journals: on Primary, journal times
and prices equal the broker values exactly.

| Order (bps; exc = s × (fill − touch at submission)) | n | days | half-spread | exc mean [95 % CI] |
|---|---|---|---|---|
| Primary market entry, all | 1,604 | 40 | 4.91 | +0.02 [−0.15, +0.19] |
| Primary market entry 10:00-11:30 | 740 | 40 | 5.25 | +0.07 [−0.19, +0.28] |
| Primary market orders, in-play-like ($5+, pace RVOL ≥ 2 or \|gap\| ≥ 3 %) | 718 | 41 | 6.03 | +0.12 [−0.29, +0.40] |
| Primary 15:55 market exit (flatten) | 332 | 35 | 3.50 | +0.13 [−0.39, +0.67] |
| 9 accounts, market entry 10:00-11:30 | 17,877 | 37 | 5.11 | +0.06 [−0.00, +0.12] |
| 9 accounts, same, in-play-like | 5,473 | 37 | 5.58 | +0.13 [−0.08, +0.31] |
| 9 accounts, 15:55 market exit: fill vs touch at fill | 9,165 | 36 | 3.40 | −0.03 [−0.10, +0.05] |
| Primary stop exit: fill vs stop price | 544 | 40 | 5.81 | +5.64 [+4.16, +7.39] |
| Primary stop exit: fill vs touch at estimated trigger | 533 | 40 | 6.02 | +4.29 [+3.12, +5.65] |
| 9 accounts, stop exit: fill vs stop price | 12,252 | 37 | 5.19 | −0.37 [−3.03, +1.50] |

- Across price, spread, σ30, RVOL, qty/touch size and stop-width buckets, exc stays within about ±0.5 bps. It does not
  grow with stop width or volatility: OLS slope +0.15 bps per 100 bps of width and −0.05 per 10 bps of σ30.
- **What paper fills cannot show:**
  - Alpaca paper fills a market order at the touch prevailing at fill time (76 % exactly at the touch, mean −0.0 bps).
  - The fill comes after a synthetic delay: about 2 s for entries and about 6 s for 15:55 exits. The delay drift has
    mean ≈ 0.
  - Paper splits 63 % of orders into partial fills, even though 96 % of them fit inside the displayed touch size.
  - So paper fills measure "spread paid", not market impact, queue position or price improvement. Paper is
    **optimistic on impact** (none is modelled) and **pessimistic on price improvement** (none is given).
  - The ≈ 0 exc is therefore a property of the paper engine. It does not show that real fills cost nothing.
- Stop exits on paper slip about 4-6 bps past the stop on Primary, after an 18 s trigger-to-fill lag. The 9-account
  mean is noisy, with gap-throughs in both directions. This matters only for stop configs; R9D / R9F / R10B / R10F
  have none.

## 3. Independent estimate (real-market bound)
- Population: in-play-like names with ADV ≥ $10M (n 12,614 fills).
- Quoted half-spread: median 4.75 bps, mean 5.58 bps.
- Square-root impact per side (Y = 1, daily ATR %, √(Q / ADV)):
  - mean 2.6 bps at $3k, 3.4 bps at $5k, 7.6 bps at $25k;
  - this is an extrapolation and an upper bound at these participation rates (about 1e-5 to 1e-4 of ADV).
- Displayed size: 92 % of $3k orders and 38 % of $25k orders fit inside the displayed touch size.
- Live orders are about $3k (median $3,201).
- Proposed allowance P11-hi = upper exc CIs (0.31 + 0.67) + 2 × mean impact at $25k (7.56) = **16.1 bps per round
  trip**. This is still below LIVE-L's 22-47 bps.

## 4. Calibration verdict
| Row | Split | LIVE-L b×w | overstatement vs paper fills, R [95 % CI] | vs P11-hi (real-market bound), R |
|---|---|---|---|---|
| R9D | CHECK | 33.2 bps / 0.0267R | +0.0264 [+0.0256, +0.0272] | +0.010 |
| R9F | CHECK | 46.9 / 0.0267R | +0.0265 [+0.0259, +0.0271] | +0.013 |
| R10B / R10F | CHECK | 44.3 / 0.0271R | +0.0269 [+0.0262, +0.0275] | +0.013 |
| R9D | T2 | 22.5 / 0.0286R | +0.0282 [+0.0270, +0.0294] | +0.001 |
| R9F | T2 | 31.3 / 0.0287R | +0.0283 [+0.0273, +0.0293] | +0.006 |
| R10B / R10F | T2 | 29.0 / 0.0280R | +0.0277 [+0.0267, +0.0287] | +0.006 |

- The CIs in the paper-fill column cover only sampling error. The real uncertainty is the paper-to-real gap, which
  is bracketed by P11-pt (≈ 0.3 bps) and P11-hi (16 bps).
- Overall: LIVE-L **overstates** for these orders, by about 0.027R against fills and by about 0.001-0.013R against the
  conservative real-market bound. It is roughly fair at the live widths it was fitted on (about 100 bps), where it
  mostly prices the spread. The error comes from adding b × w on top of a separately paid spread at 1,000+ bps widths.

## 5. Re-scored rows (frozen trades, signals untouched; strict 7 criteria, SOLID 5)
| Row | Split | LIVE-L R (t) | P11-pt R (t) | P11-hi R (t) | Green days LIVE-L → P11-pt | Strict / SOLID (all models) |
|---|---|---|---|---|---|---|
| R9D | CHECK | −0.036 (−2.03) | −0.010 (−0.55) | −0.027 (−1.48) | 41 → 44 % | fail / fail |
| R9F | CHECK | −0.046 (−2.84) | −0.019 (−1.19) | −0.033 (−2.03) | 37 → 42 % | fail / fail |
| R10B | CHECK | −0.018 (−0.73) | +0.009 (+0.39) | −0.004 (−0.18) | 42 → 45 % | fail / fail (1/5: R > 0) |
| R10F | CHECK | −0.021 (−0.86) | +0.006 (+0.26) | −0.008 (−0.31) | 41 → 44 % | fail / fail (1/5) |
| R9D | T2 | −0.042 (−3.65) | −0.014 (−1.23) | −0.041 (−3.55) | 42 → 46 % | fail / fail |
| R9F | T2 | −0.033 (−3.52) | −0.005 (−0.51) | −0.027 (−2.89) | 44 → 50 % | fail / fail |
| R10B | T2 | −0.049 (−2.43) | −0.021 (−1.06) | −0.043 (−2.12) | 42 → 45 % | fail / fail |
| R10F | T2 | −0.053 (−2.62) | −0.025 (−1.25) | −0.047 (−2.30) | 42 → 44 % | fail / fail |

- Even at zero extra cost (spread + LR8 explicit items only), no row reaches t ≥ 2, 55 % green days or Sharpe ≥ 1.5 on
  either split.
- Break-even per round trip on CHECK is about +11 bps for R10B and +7 bps for R10F. Both are inside the impact
  uncertainty, and both are negative on T2.
- The random-entry p95 was shifted by each row's cost change (approximate; its quote cache was deleted). Only R9D / R9F
  "beat random p95", under every model.

## 6. What a corrected model would be (PROPOSAL ONLY)
- Proposal: spread paid at the real NBBO, plus LR8 explicit items, plus a flat non-spread allowance of 0.3 bps (P11-pt)
  to 16 bps (P11-hi) per round trip, in place of b × w. Stop exits would add the measured ~5 bps stop slip.
- Per RESEARCH_RULES this needs a ledger entry and owner approval before any use. `mcf/costs.py` and LIVE-L are
  unchanged.
- A cost cut is **not** a pass here: the paper fills cannot price impact, and no row passes even at zero.
- The decision-to-submit latency (live bar_age ≈ 1.26 min vs the 2 s in the simulation) moved prices −1.1 bps
  [−2.7, +0.2] on Primary entries, which is not adverse. It is not measured for the R9/R10 signals.

## Rule-change context
- LR8 fee rates went live 2026-11-12. That date is inside CHECK and inside the fill window 2026-10-06..12-01; fees are
  charged identically in every model.
- Execution rules effective inside the fill window:
  - Primary position size: ~$5k, then ~$4k (2026-10-28)
  - Testing cost filter CF (10-30)
  - LR1 / LR7 flatten rules (11-12)
  - TSZ1 half-size testing lots (11-17)
  - Recorded live quotes (11-18)
  - U9-TGT quote check (11-19)
  - Stop-price rounding (11-20)
  - BRAKE-BURST (11-23)
- ARENA-U2 sizing (12-02) falls after the window.
- None of these changes how a market order is filled against the NBBO. CF filters Testing 1/2 entries by cost, which
  slightly biases the LIVE-L sample toward cheaper trades.

## Process
- Configs tried: 0 (audit, no signal search).
- The locked block 2024-11-01..2025-02-28 was never requested; requests are guarded in `quotes11.py`.
- Alpaca calls were GET only: orders, account activities, quotes, bars. No secrets were written.
- Scratch data was deleted after the run.
- Code: `pull11.py`, `quotes11.py`, `bars11.py`, `ana11.py`, `ext11.py`, `feat11.py`, `tab11.py`, `rescore11.py`,
  `final11.py`.
