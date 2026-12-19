# C3-GAPCONT pre-registration (F1218 swarm, written 2026-12-19 ~01:00 ET BEFORE any variant was scored)

*Educational only - not financial advice. Research only: nothing here changes a setup, exit, config or account.*

Cluster: gap continuation / overnight-to-intraday. Sources re-read: docs/RESEARCH.md #6 (Lou, Polk & Skouras JFE 2019:
overnight returns reverse intraday, cross-sectionally; exclude news gaps), #7 (gap-and-go, vendor stats; "ORB on stocks
in play in disguise"), #9 (small SPY gap fill 0.1-0.5%, high fill rate is not expectancy); research/SETUP_SCREEN.md
(gap_and_go +0.22R on 27 trades after 09:50, gap_sma20 -0.129, index_gap_fill -0.152, gap_continuation -0.298, all fail);
research/bdi/fullday (L3-gap-slope-*-FD, make_fd.py); research/workbench/L3-gap-slope-fromopen-FD (DIAGNOSIS, RESULTS:
13 one-part tweaks; window / gap / target / stop / refire already explored); research/l3leash + l3leash2 (12 SPY/compass
leashes on the parent, 0 pass: NOT redone here); research/ultimate_1119 ULT-05 (with-gap pullback, FAIL; live long
n 649 -0.031, short n 244 -0.119 = losing parents, nothing derived from them) and round3 ULT-26 (trend-tape gate, FAIL).

Key evidence that shapes the grid (not re-fitted): the parent `L3-gap-slope-fromopen-FD` (short the sharp intraday
recovery of a gap-down name: gap <= -2.66%, 5-min SMA20 slope > 0.37% / 25 min, up > 3.46% from the open) loses in the
top-10 engine mainly on SPY-up days (T1 check up -0.189 / flat -0.017 / down +0.053; fit up -0.250). Lou-Polk-Skouras
says the intraday leg tends to REVERSE the overnight gap. Both point at a LONG side: a gap-down name that is recovering on
a rising tape is more often a real reversal than an exhaustion pop. This is the up-day coverage the book lacks.

## Engine (fixed, unchanged)
2-year backtest (top-10 benchmark engine, LR8 + 1.2 bp borrow, testing book) via the shared driver
f1218/data/engine/run_bench.py: sig1 (T1 default months 2024-10, 2025-03..2026-10), walk1, t2 (2023-01-03..2024-09-13,
472 names), score. Locked block 2024-11-01..2025-02-28 never read. No new simulator. Live era 2026-11/12 not run.

## Common
- Entries at bar close >= 09:50 (>= 10:00 for the fresh angles), <= 15:00; flat 15:55 (engine). "Since 09:50" = owner
  anchor (2026-11-14), from the 09:50 bar of the same symbol-session; no 09:50 bar -> no signal (fail safe).
- Shorts: ETB >= 90% enforced by the testing book. Long ideas preferred.
- House intake (where stated) = price >= $10, |gap| < 20%, daily ATR known, LR8 stop-out cost_r <= 0.10 (u = 0.25 ATR).
- "hold" geometry = engine hold: catastrophic stop 0.5 x daily ATR, no target, flat 15:55 (spec hold 400 = no time stop).

## Variants and grid (configs counted)
G1 GC-MIRROR-long - Workbench-style copy of PROMISING parent L3-gap-slope-fromopen-FD (top-10 parent; live n 619,
   +0.038, w/o best day -0.015, best-day share 1.33 - flagged: the w/o-best-day figure is now negative). TWO changes:
   (1) side short -> LONG, (2) + SPY since 09:50 >= T. Everything else unchanged (same mask, window 09:50-15:00,
   refire chain cooldown 1, t1s1, no ADV floor). Mechanism: Lou-Polk-Skouras overnight->intraday reversal; on a rising
   tape the sharp recovery of a gap-down name is the reversal continuing (the parent's short loses exactly there).
   Grid: T in {0.00, +0.20} = 2 configs.
G2 GC-LPS-long - fresh angle on RESEARCH #6 (parent null). Rule: house intake, ADV20 >= $20M, no leveraged/inverse
   funds; gap in [-8%, -G] (exclude >8% likely-news gaps); close above VWAP; up from the open; 19-bar buyPressure > 0;
   SPY since 09:50 >= -0.15%; first hit per symbol-session in 10:00..W_END; hold geometry to 15:55 (the paper exits at
   the close). Mechanism: overnight (retail/news-driven) selling reverses intraday when institutional intraday flow takes
   over; the VWAP reclaim marks that hand-off. Grid: G in {2, 3} x W_END in {11:00, 13:30} = 4 configs.
G3 GC-IGF-long - fresh angle on RESEARCH #9 (parent null), 09:50-anchored small index gap fill. Universe: unlevered
   index funds SPY QQQ IWM DIA MDY IVV VOO VTI SPLG RSP QQQM. Rule: fund gap in [-0.80%, -0.15%]; still >= 0.10% below
   the prior close at the decision bar; above VWAP and up since 09:50; first hit, 10:00-13:00. Mechanism: small no-news
   index gaps are inventory/overnight-flow dislocations that intraday liquidity closes; waiting for 09:50 + VWAP avoids
   the opening noise. Grid: exit in {S = target the prior close (gap fill), stop entry - 0.25 x ATR, no time stop;
   hold = to 15:55, stop 0.5 ATR} = 2 configs.
G4 GC-INTAKE-short - Workbench copy of the parent (same side), ONE part changed: intake. Not tried in the 13 Workbench
   tweaks or the leashes (DIAGNOSIS: thin 1R / low-price names - RRGB $0.09 R, UGP $0.05 R - make the fixed stop cost
   large; "no 1R floor was tried"). Mechanism unchanged (gap-down recovery exhaustion fade); the change only removes
   trades whose per-share costs eat the edge. Grid: {house intake (px >= $10, cost_r <= 0.10); house intake + ADV20 >=
   $20M} = 2 configs (the second is a 2-part change).
REF parent L3-gap-slope-fromopen-FD as live (short, t1s1, cooldown 1, 09:50-15:00) booked under the testing rules,
   side-by-side only = 1 config.

TOTAL = 2 + 4 + 2 + 2 + 1 = 11 configs (<= 24). No re-tuning after scoring; no extra configs.

## Random-entry controls (not configs; deterministic hash sampling, same intake / universe / window / geometry)
CTL-GD-long-t1s1 (gap <= -2.66%, 09:50-15:00, t1s1, long) for G1; CTL-GD-short-t1s1 (same, short) for G4/REF;
CTL-GD-long-hold (G2 intake, gap [-8, -2], 10:00-13:30, hold) for G2; CTL-IDX-gd-hold (G3 funds, gap [-0.8, -0.15],
10:00-13:00, hold) for G3. Variant trades are matched by entry minute to booked control trades in the same split
(fit / check / T2), 50 draws; report control avg R and variant excess (as C2-IDXMOM's ctl_score.py; bench10 functions
only, no simulation).

## Pass bar (fixed)
PLAN.md tiers as coded in run_bench.py score (TIER A all conditions incl. >= 20 trades on T1 check and T2; REALLY BAD =
T1 combined avg <= -0.05 with day t <= -2, or < -0.03 on fit, check and T2). Admission per CLAUDE.md (owner 11-19):
TIER A, or TIER B "debatable / derived from L3-gap-slope-fromopen-FD" for G1 / G4 only (G2 / G3 have no parent:
admissible only at TIER A). Extra honesty gate for recommending (not for the tier): excess over the random control > 0
on at least 2 of fit / check / T2. Reported for every config: trades, avg R, avg R w/o best day, best-day share,
day-clustered t, SPY up/flat/down avg R, T1 fit / check / combined + T2, arena view (-2R latch) beside it.
