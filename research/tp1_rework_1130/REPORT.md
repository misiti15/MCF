# TP1 rework: the thin opening print guard (2026-11-30)

Educational only — not financial advice.

**Verdict: FAIL. Apply nothing at the 12-04 window. Parked; one small lead (TP1-T) kept as a possible journal-only tag.**

## What TP1 is
TP1 skips gap-down shorts when the gap shows up only in the 09:30 first trade, while the first minute's VWAP does not confirm it.

Earlier live result (research/bdi/1128): it removed 4% of lots for +43.6R. The two open issues were:
- one setup got 3.96R worse, against the 3R harm bar;
- there was no 2-year check.

## Method
- **Pre-registration:** PREREG.md, commit 97c689c23c, made before any scoring.
- **Data:** the bench10 trade lists for the gap-down short family, rebuilt. The opening data is the Alpaca SIP 09:30 bar (VWAP) and the raw prior close, fetched read-only (fetch_open.py).
- **Costs:** LIVE-L.
- **Splits:** CHECK (2025-10..2026-11-04) and T2 (2023-01..2024-09). The locked block 2024-11-01..2025-02-28 was never read.
- **Controls:** a same-day random skip of the same count (at least 400 draws) and a constant cut.
- **Configs:** 4. They are TP1, TP1-D (directional), TP1-N (ATR-scaled) and TP1-T (thin first-minute volume). The lineage now has 9 configs.

## Results
| Config | CHECK | T2 | Live (10-23..11-27) |
|---|---|---|---|
| TP1 | +581.7R, t 3.47, 97th pct vs random, beats constant cut (+472.2R), 9 setups better / 0 worse | +115.4R, t 1.95, 11th pct, below constant cut (+204.5R); L3-fromopen −24.8R | +43.6R vs constant cut +51.3R |
| TP1-D | fails (38th pct) | — | — |
| TP1-N | fails (t 1.59) | — | the only config inside the 3R harm bar live (+15.7R) |
| TP1-T | passes (99.6th pct) | flat (t 0.15) | touches 0.5% of lots |

- **On T2, TP1 skipped the better trades:** the removed lots averaged −0.081R and the kept lots −0.146R.
- **Primary book, Monday roster:**
  - CHECK: +1.25R/week with L3, +0.77 without.
  - T2: about 0 with L3, +0.20 without.
  - The book stays around −15R/week.
- TP1 is mostly a size cut, not a data-quality fix.

**Rule changes in the live window:**
- 10-28: sizing
- 10-29: latch
- 11-12: LR8 costs and −20R halt
- 11-17: TSZ1
- 11-19: Epoch 1
- 11-20: stop rounding
- 11-21: cost fix
- 11-23: BRAKE-BURST and ST7 out
- 11-27: GYH and ROT-B3
- From 11-30: ETF-STOP50 / AV50.

## Limits
- No 2-year quote data was available, so spread scaling was not possible; ATR stands in for noise.
- No session has traded since 11-27, so the live window is the same 25 sessions as in research/bdi/1128.

## Status
- Backlog entry: parked (+4 configs).
- Board card TP1: recommendation "No, park it".
- No draft config or ledger line was written, because nothing passed.

This REPORT.md was written by the main session from the study agent's results, because the agent's tool harness blocked report files.

Educational only — not financial advice.
