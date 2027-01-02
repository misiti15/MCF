Educational only — not financial advice.

# GW19 R201AUDIT — pre-registration (written before any re-score)

**Question.** GW15 found that GW7's "Rule-201-aware" short fill (`e = H[j] if ssr else O[j]`, research/bdi/greenweek_0102/
earngo/earngo2.py lines 148 and 198) enters restricted shorts at the decision minute's HIGH = the best price of the
minute for a short, and shrinks the risk to the stop. Which results relied on it, and what do they read at the open?

**Inventory method.** grep on both branches (research branch claude/charming-mccarthy-i3rhhr, code branch
claude/intraday-trading-system-witis4) for ssr / rule 201 / uptick / restrict / ULT-28 imports and for any entry price
taken from a bar high on the short side. Each hit classed: research-only vs live / admission path.

**Re-scores (max 3, fixed now).** The three pre-registered SHORT configs of GW7, which are the only scored configs
besides EG-BIGDN (already re-filled by GW15, cited not repeated) that pass through the flawed line:
1. A-short EG-CONT (= the EARN-ODD retest behind the MCF Board card EARN-ODD), incl. its SSR / no-SSR split.
2. B-short EG-FAILFADE (labelled "debatable" in GW7).
3. C-short EG-GAPFAIL (labelled "REALLY BAD" in GW7).

**Exact rule.** GW7's code unchanged except the restricted-short entry price: `e = O[j]` (the minute OPEN, the price
an unrestricted order gets in the same engine) instead of `H[j]`. Same stop, same walk, same ULT-28 round-4 `cost_R`
(LR8 basis), same events, same FIT / CHECK split, same risk filter (0.15-1.5 ATR; the trade count may change because
the risk changes). Step 0: the unchanged HIGH fill must reproduce GW7's scores.json exactly, else stop (INFRA).
Sensitivity, reported and counted: restricted shorts at the minute LOW (adverse bound).
By-products printed by the same run (not verdicts): random twin, 09:51 population control.

**Configs counted.** 3 configs x 2 fills (OPEN, LOW) = 6. Earnings lineage 318 (GW15) -> 324; sqrt(2 ln 324) = 3.40.

**Reading rule (no pass bar: this is an audit, not a setup search).** A GW7 conclusion "stands" if sign, verdict label
(EDGE / top-10 std / really bad) and the SSR-split direction are unchanged at OPEN; otherwise "changed" and the new
number replaces it. Nothing here can admit a setup: all sit inside the 4-day earnings blackout (owner 2026-10-07,
EARN-CLOSE 2026-11-19).

**Data / labels.** Source: 2-year backtest, 1-minute SIP bars 2024-09-16..2026-12-03, engine = GW7 earngo2.py walk
(ENG1-A: no new simulator; the re-score re-executes GW7's file with one line switched). Locked block
2024-11-01..2025-02-28 never read (GW7's `no_locked` asserts kept). Costs in. Robust columns per mcf/analytics/robust.py.
