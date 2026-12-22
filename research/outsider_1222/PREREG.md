# PREREG — Outsider intraday study, round 1 (written 2026-12-22, BEFORE any setup was scored)

Educational only — not financial advice.

This file fixes the rules before a single return number is looked at. Code at the commit that adds this file
(`code/setups.py`, `code/engine.py`, `code/run.py`) is the frozen round-1 definition. A smoke test before this
commit looked only at trade COUNTS and exit-type counts (to catch crashes), never at returns.

## Data
- Alpaca SIP 1-minute bars, split/dividend adjusted (`adjustment=all`), regular hours only (09:30–15:59 ET bars).
- Universe: 159 fixed symbols (52 ETFs incl. sector SPDRs, index, leveraged/inverse, VXX/UVXY, bonds, commodities;
  107 large/liquid or popular stocks), list in `code/download.py`. **Survivorship bias:** the list is chosen as of
  2026 (today's liquid names); names that died or got delisted 2021–2026 are absent. This flatters long setups
  on stocks somewhat. Symbols with no bars on a day simply do not trade that day.
- Calendar: days where SPY has >= 300 RTH minutes (half days dropped).
- **FIT period:** 2021-01-04 → 2024-10-31. **CHECK period (untouched):** 2025-03-03 → 2026-12-21.
- **Locked block 2024-11-01 → 2025-02-28: never downloaded, never used.**

## Trade mechanics (all setups)
- A setup decides from bars that closed before minute `m`, then enters at the OPEN of bar `m`. No intrabar
  stop-entry fills (breakouts enter on the next bar's open after a 1-min CLOSE beyond the level).
- Exits: stop checked first (intrabar low/high touch fills at the stop; a gap through the stop fills at the bar open),
  then target, then time exit at the CLOSE of the exit bar (15:55 bar unless the setup says otherwise; 15:59 bar for
  last-half-hour setups). Always flat by the close. One trade per symbol per day per setup (first trigger).
- R = |entry − stop| / entry (floored at 5 bp). Every setup has a stop.
- Equal weight per trade (returns are per-trade %, not portfolio P&L). No position-size or capacity limits modelled.

## Costs (always in)
- Per side: 1 bp slippage + half-spread, half-spread = max($0.005 / price, 0.5 bp), doubled for a high-volatility
  list (meme/crypto/EV/leveraged names, `HIVOL` in `engine.py`).
- +1 bp extra on stop exits. +0.25 bp sell-side regulatory fee.
- Short borrow: 2 bp per short trade (5 bp for leveraged/inverse ETFs, VXX/UVXY and the high-volatility list).
- Typical round trip: ~3.5 bp for SPY-class ETFs, ~4–6 bp for large caps, 8–15 bp for volatile names.

## Configurations and selection
- Each setup has 1–3 configs in `GRID` (`setups.py`); config 0 is the source's default. Total configs: 96 for 51 setups.
- Selection uses the FIT period only: the config with the highest fit day-clustered t (min 30 fit trades).
- The CHECK period is scored ONCE, for the selected config only. No rule changes after seeing check numbers.

## Reported per setup
trades, days, avg net return per trade (bp), median, win %, avg R, avg bp without the best day, best day's share of
total, day-clustered t (t of the per-day mean), cost per trade, gross, and the SPY up/flat/down split
(SPY open→close > +0.25% / < −0.25% / else; descriptive only, it uses the day's full outcome).

## Verdicts (check period, selected config)
- **PASS:** fit avg > 0, check avg > 0 after costs, check day-t >= 2, best-day share < 50%, >= 30 check trades.
- **PROMISING:** fit avg > 0, check avg > 0, check day-t >= 1.
- **FAIL:** anything else; **TOO FEW:** < 30 check trades.
- Multiple testing: 96 configs tried in round 1. A check-period t >= 3.0 (Harvey-Liu-Zhu style) is called "robust";
  a PASS with t between 2 and 3 is flagged "could be luck across 51 setups".

## Round 2+ (if run)
New setups are appended to this file (as an addendum with its own date/time and config count) and committed
BEFORE scoring, in a separate module (`setups2.py`). The same fit/check split, costs and verdict rules apply.

## Addendum: round 2 (written 2026-12-22, BEFORE round 1 or round 2 was scored)
- 21 more setups in `code/setups2.py` (r01–r20 + r10b), 34 configs, built from the outside-source scout results
  (end-of-day reversal, rest-of-day momentum with a gamma proxy, vol-ETP close, lunch clock, next-morning LETF fade,
  single-stock LETF momentum, VWAP flip, Chan buy/sell-on-gap, IBS, session-extreme reversal, flash-drop rebound,
  gap-down velocity, attention gap fade, sector turn-of-month, IWM/SPY spread, real relative strength, post-FOMC,
  lead-lag laggards). Same data, split, costs, selection and verdict rules as round 1.
- r09 (VWAP flip) is the only multi-trade-per-day setup: its 0.5 ATR catastrophe stop defines R.
- Grand total across rounds: 72 setups, 130 configs. Multiple-testing note: with 72 independent setups, ~3–4 false
  "PASS at t >= 2" results are expected by chance even if nothing works; t >= 3 is the robust bar.
- Smoke tests looked at trade and exit-type counts only.

## Addendum: round 3 (written 2026-12-22, AFTER rounds 1–2 were scored, BEFORE round 3 was scored)
- Why a round 3: rounds 1–2 gave 1 PASS and 1 PROMISING out of 72 setups. Costs of 4–10 bp per trade erased the small
  time-of-day / lead-lag / mean-reversion edges. New angle: **large-move events** (event gaps, in-play stocks, breakouts,
  big market gaps), where the typical move is many times the cost.
- 12 setups in `code/setups3.py` (t01–t12), 24 configs. Same data, split, costs, selection and verdict rules.
- **Contamination flag:** t07, t10 and t12 were designed after seeing that s51 (earnings-type gap drift) passed the check
  period. t12 is a near-variant of s51 (long side only, different trigger). Their check-period results are therefore NOT
  independent confirmation of s51 and are labelled "derived after check" in the report.
- New informational column (does not change any verdict): `day_sum_t` = t-stat of the per-day SUM of trade returns
  (the P&L view when a setup takes several trades a day), next to the pre-registered `day_t` (t of the per-day mean).
- Grand total across rounds: 84 setups, 154 configs.

## Addendum: round 4 — systematic condition screen (written 2026-12-22, BEFORE the screen was run)
- `code/screen.py`. At 10:00, 11:00, 13:00 and 14:30 every liquid symbol-day falls in one cell of a 5×3×5×2×3 grid:
  gap (≤−3%, −3..−1%, −1..+1%, +1..+3%, ≥+3%) × relative volume (<1, 1–2, ≥2) × move since the open in ATR units
  (≤−1, −1..−0.3, −0.3..+0.3, +0.3..+1, ≥+1) × above/below VWAP × SPY move since the open (≤−0.3%, between, ≥+0.3%).
  Trade = decision bar OPEN → 15:55 bar CLOSE, costs per PREREG; the direction of each cell is the sign of its FIT mean.
- Up to 1,800 cells × 2 directions = **3,600 configs** counted. Selection on FIT only: ≥ 150 trades, ≥ 100 days,
  fit day-t ≥ 4.0 (≈ Bonferroni 5% across 3,600), top 10 by fit t. CHECK scored once for those cells, both as a pure
  time exit and in the full engine with a 1-ATR stop (R defined). Verdict rules as above.
- Grand total across rounds: 84 hand-built setups (154 configs) + the screen (3,600 configs).

## Addendum: v2 bug-fix rerun (2026-12-22; the fixes below were chosen from the skeptic audit and coded before the v2 rerun, but this text was written just after it)
The independent audit found engine/data bugs (not rule changes). All 84 setups, the screen and the map were re-run
with the same rules, configs, selection and verdict criteria; v1 numbers are kept in `results/v1_before_bugfix/`.
1. Entry-bar gap-through: when the entry bar's open is already beyond the stop (or target), exit at that open (v1
   booked a fill at the stop price = a free profit).
2. First session after the locked block (2025-03-03): no prior close / gap / prior-day return (v1 used 2024-10-31).
3. Half days: v1 kept them (Alpaca bars in the 13:00–16:00 clock window are after-hours prints). Dropped when SPY's
   13:05–15:59 mean minute volume is < 40% of its 09:30–12:59 mean (the 9 known half days score 0.05–0.38; lowest regular
   day 0.45). PREREG's "half days dropped" intent is now actually met.
4. No entry on a bar with no trades (halts / missing minutes are forward-filled in the panel); a session counts as
   traded for a symbol only if it has a real 09:30 bar.
5. 20-day averages (volume, relative volume) need 20 real prior sessions (no zero-filled pre-listing days).
The pre-registered verdict metric (t of the per-day mean) is unchanged; the report also shows the t of daily P&L
(day-sum t), which the audit showed is the right metric for multi-trade-per-day setups (r09).
