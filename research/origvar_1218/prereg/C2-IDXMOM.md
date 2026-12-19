# C2-IDXMOM pre-registration (F1218 swarm, written 2026-12-18 BEFORE any variant was scored)

*Educational only - not financial advice. Research only: nothing here changes a setup, exit, config or account.*

Cluster: index-ETF intraday momentum (docs/RESEARCH.md #3 noise band (Zarattini, Aziz & Barbon, SSRN 4824172),
#4 last-half-hour momentum (Gao et al. JFE 2018; Baltussen et al. JFE 2021), #5 VWAP trend (Zarattini & Aziz,
SSRN 4631351), section 5 "heat-strength ETF longs"; research/SETUP_SCREEN.md (intraday_momentum +0.013R, close_momentum
-0.048R, noise_band_momentum -0.49R, all fail); research/swarm1017/arena-index-etf (AR-ETF-late-dip-di-long the single
fragile pass; the adx7 near-miss the more robust family; random ETF entries lose about -0.09..-0.11R after costs;
whatever works is 14:00-15:00 with a small target); research/ultimate_1119 (ETFDISP, H5V leg X = ULT-HV1).

## Engine (fixed, unchanged)
2-year backtest (top-10 benchmark engine, LR8 + 1.2 bp borrow, testing book) via the shared driver
f1218/data/engine/run_bench.py: stages sig1 (T1 default months 2024-10, 2025-03..2026-10), walk1, t2 (2023-01-03..
2024-09-13, 472 names), score. Locked block 2024-11-01..2025-02-28 never read. No new simulator.
Engine limit noted up front: no trailing exits (holdtr is not in bench10.GEOMS), so LD7 (holdtr) copies are NOT run.

## Common to every variant
- Entries at bar close >= 10:00 (>= 09:50 required), <= 15:00; flat 15:55 (engine). Long-only except V4.
- Intake (ULT house intake): price >= $10, |gap| < 20%, daily ATR known, LR8 cost_r <= 0.10, ADV20 >= $95M.
- Anchor = the 09:50 bar (owner direction rule 2026-11-14): "since 09:50" = close / close at the 09:50 bar - 1
  (SPY/QQQ from spy_fo / qqq_fo at the 09:50 bar). No 09:50 bar in the frame -> no signal (fail safe).
- First hit per symbol-session (THIN; live YAML refire false) unless stated.
- IDX = bull index funds: SPY QQQ IWM DIA MDY IVV VOO VTI SPLG RSP QQQM TQQQ QLD UPRO SPXL SSO TNA UWM URTY UDOW DDM
  (13 present in T1 frames).
- "hold" geometry = engine hold: catastrophic stop 0.5 x daily ATR (YAML r_atr_frac 0.5, geom hold), no target,
  flat 15:55 (spec hold 400 = no time stop).

## Variants and grid (configs counted)
V1 IDXM-LHM-long - late-session index momentum, 09:50-anchored (Gao/Baltussen adapted: the engine cannot enter at
   15:30, so the decision bar is 14:30 or 15:00 and the trade is held to 15:55). Mechanism: the move since the early
   swings settle continues into the close (dealer gamma hedging / rebalancing / late informed flow, stronger on trend
   days). Rule: at decision bar T only, SPY since 09:50 >= X%, the fund above its VWAP and up since 09:50. Hold geom.
   Grid: X in {0.30, 0.60} x T in {1430, 1500} = 4 configs. parent: null (fresh angle on RESEARCH #4).
V2 IDXM-NB-long - noise-band breakout (Zarattini noise band, 09:50-anchored, ATR-scaled band because the lab frames
   carry no 14-day minute history). Mechanism: a move out of the normal-noise region signals a market-wide demand
   imbalance that persists intraday. Rule: 10:00-14:30, fund move since 09:50 > k x daily ATR% x sqrt(minutes since
   09:50 / 365), first crossing (previous bar inside the band), fund above VWAP. Grid: k in {0.5, 0.8} x exit in
   {hold, S = structural stop at max(VWAP, 09:50 close) capped at entry - 0.15 x ATR, no target, to 15:55}
   = 4 configs. parent: null (noise_band_momentum is an excluded loser; this is a fresh angle, not a derivative).
V6 IDXM-VWT-long - QQQ VWAP-trend turn (Zarattini VWAP trend + the owner's "dip in the first 20 min then a turn up").
   Mechanism: index below VWAP at 09:50 then reclaiming it = early sellers exhausted, trend flips to up for the
   session. Rule: 10:00-14:30, QQQ below VWAP at the 09:50 bar, QQQ crosses back above VWAP on this bar (prev < 0,
   now >= 0), QQQ up since 09:50; long the IDX funds. Hold geom. Grid: breadth gate in {none, breadth >= 0.50}
   = 2 configs. parent: null.
V3 WB1 Workbench copies (parent NM-ETF-late-dip-di-long-WB1, PROMISING live n 17 avg +0.151 w/o best +0.102 t 2.19).
   One change each (<= 2 allowed), first hit (= live refire false), t05s1, no time stop:
   V3a +spy_fo >= 0 (buy the ETF dip only while SPY is up on the day: dip inside an up-trend, up-day coverage);
   V3b +qqq_vwap >= 0 (dip while QQQ holds above its VWAP: VWAP-trend still up). = 2 configs.
V4 HV1 Workbench copy (parent ULT-HV1-etf-late-pop-fade-short-X, PROMISING live n 23 avg +0.188 t 3.18), one change:
   +qqq_vwap < 0 (fade ETF pops only while QQQ is below its VWAP: the pop is against the index trend). SHORT
   (ETB >= 90% enforced by the book). Same H5V leg X otherwise (refire max 2, 45-min time exit). = 1 config.
Reference rows (scored for side-by-side only, counted): WB1 parent as live (first hit), HV1-X parent. = 2 configs.

TOTAL = 4 + 4 + 2 + 2 + 1 + 2 = 15 configs (<= 24). No re-tuning after scoring; no extra configs.

## Random-entry controls (not configs; same intake, universe, window, geometry, random minutes)
CTL-IDX-hold (IDX, 10:00-15:00, hold), CTL-W-long (WB4 W list, 14:00-15:00, t05s1, no time stop),
CTL-W-short (W list, 14:00-15:00, t05s1, 45-min). Deterministic hash sampling. Each variant's booked trades are
matched by entry minute (tod) and split (fit / check / T2) to control trades (booked under the same testing rules),
50 draws; report control avg R and variant excess. V2-S is compared with the hold control (noted).

## Pass bar (fixed)
PLAN.md tiers as coded in run_bench.py score (TIER A all conditions incl. >= 20 trades on T1 check and T2; REALLY BAD =
T1 combined avg <= -0.05 with day t <= -2, or < -0.03 on fit, check and T2). Admission per CLAUDE.md (owner 11-19):
TIER A, or TIER B "debatable / derived from <parent>" only where the parent is PROMISING (V3a/b, V4). V1/V2/V6
(parent null) are admissible only at TIER A. Extra honesty column (not a gate): excess over the random control.
Reported for every config: trades, avg R, avg R w/o best day, best-day share, day-clustered t, SPY up/flat/down avg R,
T1 fit / check / combined + T2, arena view (-2R latch) beside it.
