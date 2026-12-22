# upshort_1222r2 — pre-registration, round 2 (written and pushed BEFORE any Part A config was scored)

*Educational only — not financial advice. Research only (Tuesday 2026-12-22): no config, setup, exit, ledger or account
change. Anything that passes becomes an after-hours Testing suggestion for the owner.*

## Goal (owner 2026-12-22, docs/BDI_CHARTER.md)
Short setups that stay profitable on SPY-up days by catching stock-specific weakness; shorts can be 100% of the book.
No rule may need SPY (or QQQ) to be down; day-type on/off gates are guardrail rule 26 and are not used. The owner said
"both!" to round 1's two leads: (A) rework the prior-day-drop idea (H3), (B) build a sector map first.

## Part B — sector map (built before this file; it reads no outcome)
`sector_map.py` -> `sector_map.csv`, `sector_map_check.txt`. Each lab-universe name gets the ETF among XLK XLF XLE XLV
XLI XLY XLP XLU XLB XLRE XLC SMH XBI KRE XHB XRT IGV (all 17 have lab bars) with the highest correlation of DAILY
returns over **2023-10-02..2024-09-30** (Alpaca daily bars, GET only) — the fit window ends before the first scored
month (2024-10) and never touches the locked block. Best corr < 0.30 or < 120 fit days -> "unmapped" (84 of 1,156
names: 74 low corr, 10 no history). Sanity: 40 of 42 well-known names land in a sensible sector (misses: COST -> XLK,
NFLX -> XLK). Raw correlation is the assignment (as asked); the SPY-residual pick agrees for 78% of names (info only).
Unmapped names are left out of A2 / A2P / A3 only.

## Engine (round 1's, unchanged; label **2-year screen**, GLOSSARY)
Lab frames `research/history2y/data/frames` via `research.history2y.lib.load_month` (locked block 2024-11-01..
2025-02-28 never loaded; the script asserts it). Universe: adv20 >= $95M, price >= $5, easy-to-borrow common stocks
(round-1 ETF-name filter). Entry at the decision-bar close, first qualifying bar per symbol-day. Costs: `prod_r`
(1c + 1 bp per side, time-of-day entry multiplier, free target exits, +2c on stops) **+ 1.2 bp borrow** on entry
notional. No caps / latch / slot book (the bench10 1-minute engine is not in this container: top-10 Tier A not
scorable). FIT = 2024-10 + 2025-03..2025-09; CHECK = 2025-10..2026-12. Day type = SPY 09:50 -> close: UP > +0.3%,
DOWN < −0.3%, else FLAT (anchor rule 11-14) — used for REPORTING only, never inside a rule.
Same-minute random baseline: mean cost-R of the same exit on every universe name at the same (date, bar).

New pieces (engine only, no free parameters):
- `rs_sec` = symbol fromOpen − its sector ETF's fromOpen at the same bar (%). `sec_pret` = the ETF's prior-session
  close-to-close %.
- `ORL` = opening-range low 09:30-09:50 = close − dist_lod_atr × atr_d on the 09:50 bar.
- Exit **CLOSE** = short held to the 15:55 bar close with a 1R stop (entry + 0.25 × daily ATR), stop checked on every
  later 5-minute high (frame bars to 15:00, then 15:00-15:55 bars fetched from Alpaca by `fetch_post.py`, split-
  adjusted SIP like the frames); a stop fills at the stop (+2c stop cost); costs via `prod_r` as a non-target exit.
  Engine check before scoring: the same path code with a 1R target must reproduce the frame's `r_short_t1s1` (reported).
- Reference: round-1 H3 prior<=−4% t05s1 is re-run inside score.py (must give n 2,134, avg −0.039); not counted.

## Ideas (each <= 2 changes from a round-1 rule; no rule reads SPY/QQQ direction or the day type)
Round-1 H3 = prior session close-to-close <= Z and prior volume >= 2 x 20-day average; bar 10:00-13:00; rs <= 0
(rs = fromOpen − SPY fromOpen, a relative-strength filter, not a direction gate); vwapDistPct < 0; rsi5 >= 60.

**A1 H3-REWORK** (parent H3 <- RW3-gapdn-rsi5pop-flowsell-short-FD, top-10 #2). Change 1 = trigger, replacing
"vwapDistPct < 0 and rsi5 >= 60" with one of:
- **FB** failed VWAP bounce: some earlier bar today at 10:00 or later closed at/above VWAP (vwapDistPct >= 0) and this
  bar closes below VWAP (vwapDistPct < 0);
- **ORB** opening-range-low break: previous bar close >= ORL and this bar close < ORL.
Change 2 = exit: **t05s1** (round-1 best) or **CLOSE**. Kept: prior drop + volume, 10:00-13:00, rs <= 0.
Grid: Z {−4%, −7%} x trigger {FB, ORB} x exit {t05s1, CLOSE} = **8 configs**.

**A2 SECTOR-LAGGARD** (parent H1 <- NM-RWN5-ns3-mon-weakrs-short, live +0.170 / +0.390 w/o best day). H1 = bar
10:30-13:00, rs <= X, gap > −1.0%, previous bar vwapDistPct > 0 and this bar <= 0. Change 1: rs vs SPY -> **rs_sec**
(vs own sector ETF). Change 2: window ends **11:30** (owner's 10:30-11:30).
Grid: rs_sec <= −X, X {1.5, 3.0} x geom {t1s1, t05s1} = **4 configs**.

**A2P SECTOR-LAGGARD AFTER A NEWS DROP** (the owner's "optionally also require a prior-day drop"; parent H3). H3 with
change 1: rs <= 0 -> **rs_sec <= −X**; change 2: "vwapDistPct < 0 and rsi5 >= 60" -> **failed VWAP reclaim** (previous
bar vwapDistPct > 0, this bar <= 0). Z = −4%, window 10:00-13:00 kept.
Grid: X {1.5, 3.0} x geom {t1s1, t05s1} = **4 configs**.

**A3 SECTOR-RELATIVE H3** (parent H3). H3 (Z = −4%) unchanged plus ONE filter: prior-session drop worse than the
sector ETF's prior-session move by >= Y points (pret − sec_pret <= −Y).
Grid: Y {3, 5} x geom {t05s1, t1s1} = **4 configs**.

**Total: 20 configs this round** (cumulative with round 1: 38). Finalist per idea (A1, A2, A2P, A3) = best FIT avg R.
Every config is reported.

## What is reported for every config (overall, and on SPY-up days separately)
n, sessions, avg R, avg R w/o best day, avg R w/o top 2 days, day-clustered t, best-day share, excess vs random (and
its t), up-day excess (and its t), FIT / CHECK split, flat / down days. Bonferroni-style t for 20 configs ~2.8 shown
as information.

## Pass bar (unchanged from round 1, all on the 2-year screen, costs in)
PROMISING needs ALL of: (1) avg R > 0 on FIT+CHECK and > 0 on CHECK; (2) SPY-up days avg R > 0 AND avg R w/o best up
day > 0, >= 40 up-day trades; (3) day-clustered t >= 2.0; (4) excess over random > 0 with t >= 2.0; (5) >= 150 trades.
NEAR-MISS = (1) and (2) hold, (3) or (4) fails -> backlog only. REALLY BAD (CLAUDE.md admission rule): avg R <= −0.05
with t <= −2, or avg R < −0.03 on both FIT and CHECK -> dropped.

## Admission route
Tier A (top-10 benchmark) is not scorable here. A PROMISING, not-REALLY-BAD config derived from a promising parent
(named above per idea) qualifies as **Tier B "debatable / derived from <parent>"** -> open DECISION in
research/owner_inbox/2026-12-22.md and docs/live/decisions.json + a backlog Testing suggestion for an after-hours move.
Near-misses -> research/backlog.jsonl. Overlap with live setups reported where the screen allows.
