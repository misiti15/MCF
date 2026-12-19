Educational only - not financial advice.

# ORIGVAR-1218: new variants from the original research (owner request 2026-12-18)

**What the owner asked:** fill HALF of the remaining free seats with new variants built from the original research topics
(the other half goes to the Setup Generator, handled separately).

**What was done:** 7 research clusters re-read the original research and built new variants of it. Each cluster wrote a
pre-registration first (copies in `prereg/`), then scored a small grid on the **2-year backtest** (top-10 benchmark engine,
LR8 costs + 1.2 bp borrow, testing book). The locked block (2024-11..2025-02) was never read. Every config was compared with
random entries at the same intake and minutes. A skeptic then tried to break every finalist.

| Cluster | Topic | Configs | Result |
|---|---|---|---|
| C1-ORB | opening-range breakouts in in-play names | 18 | none admitted (longs worse than random; the short finalist loses on every split) |
| C2-IDXMOM | index momentum / late-day ETF ideas | 15 | none (no edge over random; gates on proven setups need the owner) |
| C3-GAPCONT | gap continuation / gap-down reclaims | 11 | none (fit-half decay; the parent itself scores poorly here) |
| C4-FLOWSELL | flow-sell shorts | 10 | none (negative after costs, loses on SPY-up days) |
| C5-VWAP | VWAP-loss shorts | 16 | **1 admitted: C5-NMW-S-short** |
| C6-OBFADE | overbought fades | 16 | none (in-sample selection, one-crash-day records) |
| C7-DIPLONG | dip-buy longs | 20 | none (dip longs track the market; triggers don't beat random) |
| C8-FAILBRK | failed breakouts | 0 | not run (CWT14-style variants are a guardrail item) |
| **Total** | | **106** | **1 deployed** |

All 106 configs (plus their random controls, listed but not counted) are in `results.csv`.

## The one new setup

**C5-NMW-S-short -> Testing C (livelab), from session 2026-12-21.** Label: **debatable / derived from NM1-cwt09-g10-vwaploss-short.**

- *Idea in plain words:* a stock that gapped down 10%+ and is still below its open loses VWAP again after 10:30, which says
  sellers are back in control. Short it, stop above the first-hour high, no profit target, out by 15:55.
- *What changed vs the parent (NM1, in Testing B):* one thing, the exit (1R stop / 1R target -> the chart stop CWT09 uses).
  This is the ONE NM1 tune allowed under ODPREP. NM1 keeps running unchanged.
- *2-year backtest, 2024-10 + 2025-03..2026-10:* 230 trades, avg **+0.168R** after costs, **+0.127R** without its best day,
  best day = 26% of the total, day t **2.55**. First half +0.234, second half +0.121. Beat random entries in all 3 tests.
- *Caveats, said plainly:* the older 2023-24 test was **negative** (69 trades, -0.105R; -0.205R without its best day). The
  whole gap-down short group lost in that period. It still loses on SPY-up days. The family has been tuned many times, so
  t 2.55 is not strong after that many tries. Treat it as a lab test; its live record starts from zero.
- *Twins apart:* NM1 (Testing B), CWT09-gapdn-vwaploss-g10-short (Testing G) and its WB4 copy (Testing F) all fire on the
  same names, so this one runs in Testing C where none of them run.

## Seats

Free seats before (cap 25): G 13, D 6, B 4, C 5 (12-18 audit said C 3; the 2-seat gap is unresolved). Half = 13 for the
variants. Only 1 variant qualified, so **12 of those 13 stay open** (we never pad). After: Testing C 21 setups.

Ledger: `research/ledger.jsonl` entry `2026-12-21-origvar-1218`. `python -m mcf.research.ledger check` crashes in this
container (no local bar cache), so `ledger list` was used instead.
