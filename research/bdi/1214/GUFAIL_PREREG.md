# GUFAIL-1214 — pre-registration (BDI 2026-12-14, written before any two-year read)

Educational only — not financial advice.

**Queue item:** `mech-gapup-movehunt` (C3-MECH 1, priority 1, CAPTURE gap-up days). **Source:** 12-14 session — SPY gapped
+0.32%, topped at 09:48, then fell to −1.40% from its open; shorts +113.9R, longs −133.5R; tech / semis led down
(SMH +1.59% at 09:50 → −2.58% at 15:55). Owner anchor rule: reference = the 09:50 state, never the 09:30 open alone.

**Mechanism:** on a session the index GAPS UP, overnight buyers in names that gapped up with it are long from above. When
the index then fails below its 09:50 level and below its own open (the gap is being given back after the early swings),
those buyers are trapped; a gapped-up stock that has already lost half an ATR since its open and sits below VWAP is where
their exits keep feeding the slide into the afternoon. **Falsified if** these shorts do not beat costs, or do no better
than random same-minute shorts (excess ≤ 0).

**Differs from parked / failed tests (cited, not re-tested):** mh-1105 gap-up-vs-falling-tape (SPY ≤ −0.5% at 09:50,
9 crash mornings; −0.046R), IGRS-1207 (SPY gap-DOWN sessions; −0.151R, falsified), SE-1 GAPFAIL (stock gap ≥ 3% fully
failed below the prior close, any day; FIT −0.091), ex30-TM3 power-hour gap-up drift short (−0.17 / −0.09). None
conditions on an index gap-up that fails AFTER the 09:50 anchor.

## Rule (one config; frozen)
- Engine: 2-year screen (Setup Generator panel, `mcf.research.generator.data.load`; 5-min lab frames, production + TOD
  costs, live earnings blackout removed). Locked block 2024-11..2025-02 never loaded (loader asserts it).
- Session filter: SPY's `gap` (SPY panel row, % vs prior close) ≥ +0.25.
- Index state at the entry bar: `spy_fo` ≤ `spy_fo` at the 09:50 bar − 0.30 AND `spy_fo` < 0.
- Stock: adv20 ≥ $95M; not SPY / QQQ / IWM; `gap` ≥ +1.0 (%); `fromOpen_atr` ≤ −0.5; `vwapDistPct` < 0; easy to borrow
  (research/movehunt_1209/short-etb/etb_universe.csv `etb_ok`, not point-in-time — caveat kept).
- Window: bar close 10:30–14:00 ET; first qualifying bar per symbol-day; short, geometry `holdtr` (stop 1R, trail 1R
  behind once +1R, flat 15:55) — the panel's `r_short_holdtr`.

## Pass bar (fixed now; all must hold)
n ≥ 100 on ≥ 20 sessions; avg R > 0; day-clustered t ≥ 1.35 (BAR90, lineage N 1); TRAIN avg > 0 and VALID avg > 0;
excess vs random same-minute shorts > 0 in TRAIN and VALID; avg R w/o best day > 0 and w/o top-2 days > 0; best-day
share of positive R < 50%; positive months ≥ 54%.
Near-miss (→ arena suggestion only, never a gate): avg > 0, VALID > 0, excess > 0 in both, t ≥ 1.0.
Also reported (descriptive): per-session list, up-close / down-close split.

Configs counted: 1. Finalists 1. Lineage: new family.
