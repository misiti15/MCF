# LIVELOST — lost-signal audit of Live seats (accel r3) — 2026-12-23

Educational only — not financial advice. Live = run 1, LR8 after costs (truth). Measure only; nothing applied.
Days with poll logs: 10-22..12-21 (explore1/livelab from 11-05, testingd/e/f from 11-12). Design < 12-08, held-out
12-08..12-21 (10 sessions). ARENA change 12-02 lies inside the design set.

## Answer
Silent seats are NOT mainly the system's fault. Lab decision bars (94% of seat-sessions) are almost always evaluated:
slow polls skip ~32% of ordinary minutes, but the runner lands on the 5-minute decision bar (HH:M4/M9) 98.5% of the time.

| | design (testing accts) | held-out (testing accts) |
|---|---|---|
| lab decision bars never evaluated (seat-weighted, day CI) | 2.67% [0.74, 5.24] | 0.70% [0.35, 1.09] |
| account-day grid (all 10 accts) | 1.97% [0.75, 3.51] | 0.76% [0.40, 1.14] |
| silent seat-sessions with >= 1 lost bar | 19.6% | 13.0% [4.6, 22.9] |
| lost Live entries, LOWER / UPPER (vs observed) | 622 / 1,443 (of 20,830) | 32 / 95 (of 4,345) = 0.7-2.2% |
| same, time-of-day rates | 2.9% / 7.2% | 0.8% [0.2, 1.8] / 3.1% [0.5, 8.1] |
| active rate obs -> projected (PROJECTION) | 0.406 -> 0.429-0.444 | 0.377 -> 0.383-0.389 (+1.5% to +3.2%) |
| reps arrivals/week (PROJECTION, base 19.3) | 20.4-21.1 | 19.6-19.9 |

Causes of held-out lost bars (testing accts, 40 account-bars): 18 = the 09:50 bucket on 12-17 and 12-18 in all 9
accounts (jobs started 09:53-09:54); 15 in Testing A (testing2, hosts the shadow-only lane; mid-day 4-10 min gaps);
7 short skips. Design losses are dominated by stalls/outages (gen 10-22 job started 12:02; restarts), not slow polls.
Per-symbol late bars (symbars.py): provably lost 0.27% [0.10, 0.46] of liquid symbol-bars held-out; 6.7% of
symbol-bars are AMBIGUOUS (illiquid minutes, the x4 bar may not exist) = unresolvable upper bound.
Non-lab setups (5.6% of seats): 28% of in-window minutes are never the latest bar; for market-entry non-lab setups
that is an exposure, not a measured loss (stop entries are unaffected; first-hit semantics unknown per strategy).
Unproven bucket (r2 shadowrepair): status history exists only from 12-21 13:37 ET; that day deferral 0 and cut 0 ->
covers 7/201 unproven trades; 194 remain unattributable.
Concentration: held-out top-2 trade days 26.7% of trades; top-2 lost days 44% of lost seat-bars.
Configs: 4 (run 1 as pre-registered; A1 early-close + lab-only; per-symbol audit; time-of-day rates).

## Owner FYI (not a decision; system-fault note, no build — rule 26 latency/streaming on STOP list, rule 27 live path)
"MCF — lost-bar audit: Live seats almost never miss their 5-minute decision bar (0.7% held-out). Two small faults:
jobs started ~09:53 on 12-17 and 12-18, so every account skipped the 09:50 bucket; Testing A had 4-10 min poll gaps on
4 days. Worth a watchdog check on job start time; no runner change proposed."
