# FASTVAL round 1 — "vendors": outside tools + data

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Locked
block never read. Nothing written in /home/user/MCF. Pre-registration: PREREG.md (written before any hold-out score).*

## Headline
**Live paper fills ARE the NBBO touch.** On 3,103 calibration matched pairs, the Alpaca SIP touch (ask for buys, bid
for sells) at live's own fill time equals live's fill price: median error 0.0 bps, mean −0.0001R; at live's flatten
time, +0.0003R (916 pairs). So the +0.03R Session-replay optimism is a *pricing* problem that the quotes API we already
pay for fixes, not a data-vendor problem.

Re-pricing the existing Session replay with Alpaca NBBO quotes (variant Q2_fit: entry = touch at replay time + 30 s,
flatten = touch at 15:55:57 + 0.5 bps; both fitted on calibration only) on the 8 HOLD-OUT setups, scored once:

| variant (hold-out) | scope | match | extra | R bias [95% CI] | setup Pearson | sign | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|---|---|---|---|---|
| Session replay (baseline) | all | 93.2% | 10.7% | +0.036 [+0.021, +0.050] | 0.99 | 88% | ✗ | ✗ | ✗ | path |
| Session replay (baseline) | clean | 94.1% | 6.2% | +0.036 [+0.012, +0.059] | 0.93 | 88% | ✗ | ✗ | ✗ | path |
| **Q2_fit (pre-registered)** | all | 93.2% | 10.7% | **+0.008 [−0.005, +0.021]** | 0.99 | 88% | ✗ | **✓** | ✗ (sign) | path |
| **Q2_fit (pre-registered)** | clean | 94.1% | 6.2% | **+0.003 [−0.012, +0.018]** | 0.95 | **100%** | ✗ | **✓** | **✓** | path |
| Q2_k0 (no fit: touch at replay time, flatten 15:55:02) | all / clean | same | same | −0.004 / −0.000 | 0.96 / 0.98 | 88% | ✗ | ✓ | ✗ | path |
| Q1_k0 (entry only) | all / clean | same | same | −0.007 / +0.004 | 0.97 / 0.96 | 88% | ✗ | ✓ | ✗ | path |
| Q1_fit (entry only, +30 s) | all / clean | same | same | +0.015 / +0.009 | 1.00 / 0.95 | 88% | ✗ | ✗ / ✓ | ✗ | path |

Calibration (build set) for honesty: Q2_fit all +0.010 [+0.002, +0.018] (B2 fails by the CI rule), clean +0.013
[−0.003, +0.029] (fails by 0.003R); Q2_k0 all +0.0055 [−0.005, +0.016] passes. Remaining optimism ≈ +0.01R sits in
stop exits (+0.017R per stop pair: replay fills stops at stop + fixed slip, live paper fills at the touch after the
trigger) and a cost/size residual on target exits (+0.031R per target pair). Both are fixable next with the same API
(stop: first quote through the stop; target: re-cost with live share sizes).

Configurations tried: 4 variants × 2 scopes × 2 splits + base, plus fitting grids (6 entry delays, 8 flatten delays,
k in 0.5 bps steps) on calibration only. All reported (scores_calibration.json, scores_holdout.json, fit_calibration.json).

**B1 does not move** (quotes change prices, not which trades): timing/which-bar (15% of lots), the ARENA book (8%) and
ETB (4%) are untouched. Live enters a median 46 s (10-92 s) after the replay clock: the live poll / bar-arrival
cycle, which no vendor fixes; MCF's own poll log (live.log_poll_inputs, since 10-22) is the free path.

**Speed:** 47,293 quotes in 462 s wall (24 threads, 10,000 req/min plan) = 0.01 s per quote; ~14 trades per
setup-session → ~0.3 s per setup-session added. B4 is the replay engine's cost: ~59 s per setup-session only when
~20 setups are batched per pass (≈ 59 min for 60 sessions, a borderline "path", not a measured standalone pass; one
setup alone ≈ 11 h). Also only 39 local one-minute session packs exist; 60 sessions needs ~21 more packs fetched.

## Vendors and engines (desk research; prices approximate, re-verify before buying; nothing bought or signed up)

| option | ~cost / month | granularity | short borrow / locate | effort to wire | expected gain on our top mismatches |
|---|---|---|---|---|---|
| **Alpaca historical quotes/trades (have it)** | $0 extra (plan already 10,000 req/min, SIP) | tick NBBO + trades | ETB now only (no history) | done here (1 script) | **fixes B2 (−0.028R bias on hold-out)**; nothing for timing/ETB/book |
| Massive (Polygon) flat files | $29 Starter … $199 Advanced (quotes flat files need the top individual tier); Business $2,499 | tick trades + NBBO, with participant / SIP / TRF timestamps | none | medium (S3 download, big files ~GB/day quotes — disk here is 2.9 GB) | could build "as-of" bars (late TRF prints) for the timing source; same pricing gain as Alpaca |
| Databento (Standard) | ~$199 (12 mo L1 history; usage credits) | MBP-1 / TBBO / trades with ts_recv + ts_event | none | medium (good Python client) | as-of bar reconstruction (timing); L1 pricing gain = Alpaca's |
| Tick Data LLC | per-symbol-year purchase, typically thousands $ | tick, cleaned | none | high | none beyond the above for a paper-fill target |
| QuantConnect LEAN (local) | free (cloud $20-60+) | its own data or yours | fixed shortable lists / IB-like models | high (C#, Docker; `lean` CLI needs Docker+login) | 0 on its own: would re-implement MCF rules a second time |
| Nautilus Trader | free | tick/bar, event-driven, L1 fill models | none | high (189 MB wheel, re-write setups) | 0 on its own; possible speed later |
| vectorbt (PRO ~sponsorship) | free / ~$20-30 | bars, vectorized | none | high | speed of screens, but it ignores the ARENA book; does not fix B1 |
| Backtrader / Zipline-reloaded | free | bars (Zipline daily-first) | none | high | none; Backtrader unmaintained since 2023 |
| TradeStation sim / IBKR paper | free with account | live forward | IBKR shortable shares real | high + needs accounts | forward-only, no speed — same limit as Shadow |
| Borrow history (iBorrowDesk free; Ortex / S3 paid) | 0 / ~$50-150 / enterprise | daily | other brokers' borrow, not Alpaca ETB | low-medium | weak proxy for the 4% ETB gap; free better fix = log Alpaca ETB daily |

## Recommendations (max 2)
1. **Adopt Alpaca NBBO re-pricing of Session replay now (cost $0).** Hold-out bias +0.036R → +0.003..+0.008R, B2
   pass on both scopes, B3 pass on clean; adds ~0.3 s per setup-session. Next steps: quote-based stop fills and
   live-size re-costing to remove the last +0.01R on calibration.
2. **Do not buy a tick vendor yet.** The only extra a vendor (Databento ~$199 or Massive Advanced ~$199) offers is
   receive-time stamps to rebuild "as-of" bars for the timing source (15% of lots). Test first with MCF's own poll log
   (free); buy Databento Standard for one month only if the poll-log replay shows bar revisions (not poll cadence)
   drive the which-bar misses.

Files: PREREG.md, quotes.parquet (NBBO cache, 1.3 MB), q0_diag_calibration.json, fit_calibration.json,
pred_Q*.parquet, scores_calibration.json, scores_holdout.json, fetch_stats.json, scripts/.

Educational only — not financial advice.
