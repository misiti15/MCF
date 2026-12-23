# POLLCOST notes (running log; educational only - not financial advice)

## Before the held-out run (written 2026-12-23 ~03:22 UTC, after dev-day profiling only)
Speedups chosen from the dev-day (2026-12-11) profile, named here before any held-out day is replayed:
- P1 parallel lab frames (fork; parent builds 1/(W+1) of the symbols, W=1 worker by default = 2 cores, like a
  2-vCPU private-repo GitHub runner). The frame block of LabStrategy.generate copied verbatim (speedup._frame).
- P2 add_context memo (fresh .copy() per setup).
- P3 SR- top-gap clock on the first 16 / last element of the minute index.
Dev identity: N=20 pool, 12-11 to 10:01: signal and trade tables sha256-identical old vs new (both P1 variants).
Held-out plan: 2026-12-17 and 2026-12-18, N=40 pool setups (pool of that day), window to 10:11 (5 decision polls),
order 12-17: old,new,new,old,old,new; 12-18: old,new. Identity = sha256 of sorted signal and trade tables.

## OOM / resource log
- none so far (max RSS ~2.5 GB per replay process; 15 GB box shared with other swarms).
- 03:30 restart after machine reboot (uptime 0 at 03:29 UTC): sweep_old_N80 had been killed mid-run (empty log, no OOM message seen; cause = reboot). Held-out runs launched 03:3x UTC.
- 03:35 OOM in shared cgroup (dmesg ~312 s uptime): killed pid 591 = another swarm's (nightlye2e) worker, not a pollcost process. My 3 replay processes (N80 sweep, ho 12-17, ho 12-18) survived; peak ~2.5 GB each.
- 03:38 more cgroup OOM kills (pids 584, 934, 941 = nightlye2e processes). To reduce pressure on the shared cgroup I stopped my own N80 sweep (pid 717); it re-runs after the held-out runs. Held-out 12-17 and 12-18 streams continue (2 processes).
- 04:12 held-out r1/r2 on both days: signal+trade streams identical old vs new (P1+P2+P3), but new was SLOWER under box load ~6 (dec wall 151-155 vs 127-130 s; total CPU incl. fork child 158-159 vs 120-126 s). POST-HOC arm added now (labelled): P2+P3 only, 12-18 r3 p23, r4 old, r5 p23. Pre-registered 12-17 sequence continues unchanged.

## Results (written after all held-out runs, 2026-12-23 ~05:30 UTC)
- Identity: every held-out run gives ONE signal+trade stream per day (12-17: 6 runs, 26 signals / 3 trades;
  12-18: 5 runs incl. post-hoc P2+P3 arm, 104 signals / 9 trades). 0 differences.
- P1+P2+P3 (pre-registered 'new'): decision-poll wall 12-17 median 110.6 s (104.5-154.8, 3 reps) vs old 122.3 (119.1-130.2);
  12-18 150.6 (1 rep) vs 126.4 (125.4-127.4). Total CPU incl. fork child +18-30% (143-159 vs 120-126 s). Not a reliable
  gain on a shared box; costs more CPU. Rejected as an accelerator.
- P2+P3 only (POST-HOC, 12-18, 2 reps): decision CPU 115.8 (113.7-117.9) vs old 122.7 (120.4-124.9), -5.6%; session CPU -6%.
- N80 sweep re-run after reboot: marginal replay cost 0.385 s/setup/decision poll (0.18-0.58), intercept ~124 s.
- Cleanup: detached worktree wt removed with git worktree remove; recorded packs deleted with it.
