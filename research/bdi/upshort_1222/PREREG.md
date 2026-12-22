# upshort_1222 — pre-registration (written BEFORE any hypothesis was scored)

*Educational only — not financial advice. Research only (Tuesday 2026-12-22, market hours): no config, setup, exit,
ledger or account change. Anything that comes out of it is an after-hours Testing suggestion for the owner.*

## Goal (owner 2026-12-22, own words)
"short-heavy setups do not need to be successful in up markets specifically. Shorts often occur on tickers during mini
corrections or just bad days for that ticker during up markets so this is still possible. I am completely fine with
having 100% shorts if it means that they can still be efficient and profitable during up market days so lets not
confuse what our goal is."

Target = SHORT setups that stay profitable on days when SPY is UP, by catching stock-specific weakness. Not more
longs, not a market-direction switch, no rule that needs SPY or QQQ down.

## What the live diagnosis showed before this was written (live_diag.py, live_by_daytype.csv, live_features.txt)
Live arena, 10-06..12-21, LR8 R, deduped, Graveyard out. Day type = SPY 09:50 -> close (owner anchor rule 11-14).
- All arena shorts on 15 SPY-up sessions: 4,647 trades, **−0.47R** avg (day t −3.5); flat −0.12R; down +0.15R.
- Of 81 short setups with >= 10 up-day trades, 10 are positive on up days, **1** is positive with and without its
  best up day (MF2-open-rsimidhi-flowsell-FD, 10 trades / 3 sessions — too small to lean on).
- Gap-DOWN shorts are hit hardest on up days (gap <= −1.5%: −0.62R, 2,398 trades): gapped-down names get bought back
  in an up tape. Gap-up > 4%: 0.0R.
- Relative weakness at entry (symbol from-open minus SPY from-open) helps but is not enough by itself: <= −3% −0.14R,
  around 0 −0.54..−0.63R.
- The target exists: names that END the up day >= 3% weaker than SPY (ex-post) paid shorts +0.30R (347 trades). The
  job is to find them before the move, without SPY going down.
- Late entries (14:30+) are close to flat on up days (−0.04R, 161 trades).

## Engine (same for every config; label: **2-year screen**, GLOSSARY)
- Data: the open lab frames `research/history2y/data/frames` (5-minute bars, 09:50-15:00 decision bars) via
  `research.history2y.lib.load_month` — the locked block 2024-11-01..2025-02-28 is never loaded (lib refuses it; the
  script also asserts no date inside it).
- Universe: adv20 (point in time) >= $95M, price >= $5, easy-to-borrow = True in `data/universe.csv`, common stocks
  only (names matching ETF / Trust / Fund / ProShares / Direxion / iShares / SPDR / 2X / 3X / Daily out — the
  mechanism is stock-specific weakness).
- Entry at the decision-bar close, first qualifying bar per symbol-day; exits = the frame's lab outcome for the geometry
  (stop 1R = 0.25 x daily ATR; t1s1 = target 1R, t05s1 = target 0.5R; flat at the frame's end of day).
- Costs: `mcf.research.gates.prod_r` (1c + 1 bp per side, time-of-day entry multiplier, exit free on target fills, +2c
  on stops) **plus 1.2 bp borrow** on the entry notional. No per-setup cap, latch or slot book (the 1-minute cache that
  bench10 needs is not in this container, so the top-10 benchmark Tier A is NOT scorable here; said in every result).
- Periods: FIT = 2024-10 + 2025-03..2025-09; CHECK = 2025-10..2026-12 (frames to their last day).
- SPY day type per session: SPY daily close / SPY 09:50 frame close − 1 (09:50 -> close, the anchor rule).
  UP > +0.3%, DOWN < −0.3%, else FLAT.
- Same-minute random baseline: mean cost-R of a short (same geometry) on every universe name at the same (date, bar);
  excess = trade R − baseline.

## Hypotheses (no rule reads SPY or QQQ direction; rs = symbol fromOpen − SPY fromOpen at the decision bar, %)
**H1 RSLAG-VWAPFAIL** — a stock that is lagging the market after the open loses VWAP again after getting back above it
(sellers in control of that one name whatever the tape does). Derived from NM-RWN5-ns3-mon-weakrs-short (live +0.170 /
+0.390 w/o best day, weak-RS short) and the failed-VWAP-reclaim idea (ULT-09).
Rule: bar 10:30-13:00; rs <= X; gap > −1.0% (weakness formed after the open, NOT a gap-down name — live gap-down shorts
lose on up days); previous bar vwapDistPct > 0 and this bar vwapDistPct <= 0.
Grid: X in {−1.0, −1.5, −2.5} x geom {t1s1, t05s1} = **6 configs**.

**H2 PDH-FAIL** — a failed breakout: the stock traded above yesterday's high today, then fell back below it and below
VWAP. A failed breakout is stock-specific and happens inside up tapes. Derived from CWT09-gapdn-vwaploss-g10-short
(top-10 parent, VWAP-loss short) and ST5-pdbrkup-short (PDH breakout short family).
Rule: bar 10:00-14:00; min of dist_pdh_atr over today's earlier bars <= −0.10 (closed >= 0.1 ATR above PDH on some
bar); now dist_pdh_atr >= Y; vwapDistPct < 0.
Grid: Y in {0.10, 0.25} x geom {t1s1, t05s1} = **4 configs**.

**H3 NEWS-DRIFT** — post-news drift-down: yesterday the stock fell hard on heavy volume (earnings / news proxy); today
it still lags the market and a small pop below VWAP is sold. Derived from RW3-gapdn-rsi5pop-flowsell-short-FD (top-10
parent, rsi5-pop short).
Rule: prior session close-to-close <= Z and prior-session volume >= 2 x its 20-day average (daily.parquet, no
look-ahead); bar 10:00-13:00; rs <= 0; vwapDistPct < 0; rsi5 >= 60.
Grid: Z in {−4%, −7%} x geom {t1s1, t05s1} = **4 configs**.

**H4 LATE-LAGGARD** — a name that has lagged all day and is pressing its low into the afternoon (late entries were the
least-bad up-day shorts live). Derived from ST3-rsi5up-short-pm-t1s1-FD (pm short, live +0.121 / +0.073).
Rule: bar 14:00-15:00; rs <= W; dist_lod_atr <= 0.25; vwapDistPct < 0.
Grid: W in {−1.5, −3.0} x geom {t1s1, t05s1} = **4 configs**.

**Total: 18 configs** (cumulative N is counted in NOTES.md). Finalist per hypothesis = the config with the best FIT
avg R; every config is reported.

## Pass bar (fixed now; all on the 2-year screen, costs in)
PROMISING needs ALL of:
1. avg R > 0 on FIT+CHECK and > 0 on CHECK alone;
2. SPY-UP days: avg R > 0 AND avg R w/o best (up) day > 0, with >= 40 up-day trades;
3. day-clustered t >= 2.0 (FIT+CHECK);
4. excess over the same-minute random short > 0 with day-clustered t >= 2.0;
5. >= 150 trades FIT+CHECK.
With 18 configs, a Bonferroni-style t of ~2.8 is shown beside every t (information, not a gate).

NEAR-MISS = 1 and 2 hold, 3 or 4 fails -> research/backlog.jsonl only.
REALLY BAD (CLAUDE.md admission rule, applied to the screen): avg R <= −0.05 with t <= −2, or avg R < −0.03 on both
FIT and CHECK -> dropped.

## Admission route (CLAUDE.md "Testing admission", owner 2026-11-19)
Tier A (top-10 benchmark) is not scorable without the bench10 1-minute engine. A PROMISING config that is not REALLY
BAD and is derived from a promising parent (named above) qualifies as **Tier B "debatable / derived from <parent>"**:
backlog line + DECISION in research/owner_inbox/2026-12-22.md and docs/live/decisions.json (open), as an after-hours
Testing suggestion (no setup change today). Overlap with live setups is reported where the screen allows.
