# FASTVAL round 2 / VERDICT — does a fast replay reach the same DECISIONS as live?

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Locked block
never read. Nothing written in /home/user/MCF. Pre-registered in PREREG.md before any hold-out score.*

**Data:** the existing calibrated as-traded Session replay (23 sessions 11-17..12-17, 9 accounts) against run-1 live lots
in the same account-sessions, LR8 basis. **Hold-out WIDE:** 82 setups with >= 15 live sessions (not calibration), 75
scorable (>= 10 live and >= 10 replay lots). EXT = 102 further replayed setups with fewer lifetime sessions.
**Primary variant** (picked on the 16 calibration setups by the pre-registered rule): replay − 0.036R (round-1
pairlearn constant) − 0.035R margin (so the calibration setup-level bias has a 95% upper CI <= 0) = **replay − 0.071R**.

| row (scope all) | setups | setup-level bias [95% CI] | trade-weighted | optimistic setups | Pearson | Spearman [CI] | sign | B2' | B3 |
|---|---|---|---|---|---|---|---|---|---|
| WIDE, primary (−0.071) | 75 | −0.033 [−0.048, −0.017] | −0.043 | 28% | 0.976 | 0.975 [0.944, 0.987] | 96% | fail (too pessimistic) | **PASS** |
| WIDE, VA (−0.036, frozen r1) | 75 | **+0.002 [−0.013, +0.018]** | −0.008 | 48% | 0.976 | 0.975 | 96% | **PASS** | **PASS** |
| WIDE, raw replay | 75 | +0.038 [+0.023, +0.054] | +0.028 | 76% | 0.976 | 0.975 | 96% | fail | PASS |
| WIDE clean, VA | 71 | +0.006 [−0.011, +0.024] | −0.008 | 48% | 0.956 | 0.951 | 96% | PASS | PASS |
| OLD8, primary | 8 | +0.005 [−0.021, +0.034] | −0.012 | 38% | 0.991 | 0.976 | 88% | PASS | fail (7/8) |
| OLD8, VA | 8 | +0.040 [+0.014, +0.069] | +0.023 | 88% | 0.991 | | 88% | fail | fail |
| EXT, primary | 102 | −0.066 | −0.062 | 16% | 0.962 | 0.933 | 90% | fail (pessimistic) | PASS |
| EXT, raw | 102 | +0.005 [−0.016, +0.025] | +0.009 | 58% | 0.962 | | 93% | PASS | PASS |

Trade identity (old B1) on WIDE: 90.1% match, 14.4% extra (unchanged by any correction).
VQ (NBBO re-pricing) needed a post-hoc 3% quote-sanity guard (bad SIP quotes, e.g. SNDK 11-18, gave +180R on one lot);
it was not selected and is reported in RESULTS_q.json (RESULTS_q_preguard.json = before the guard).

**Verdicts (WIDE, primary, 75 setups; live vs replay on the same 23 sessions):**
| rule | agree | always-majority baseline | kappa | false PASS (replay good, live bad) |
|---|---|---|---|---|
| C3-BAR2 shrunk > 0 | 100% | 98.7% | 1.0 | 0 of 74 |
| C3-BAR2 full | 100% (nobody passes in 23 sessions) | 100% | – | 0 |
| FOOTRACE-EXIT (keep) | 97.3% | 94.7% | 0.74 | **1 of 4** |
| RETIRE-R3 (keep) | 98.7% | 100% | 0 | 0 (1 false retire) |
| sign of avg R w/o best day | 96.0% | 90.7% | 0.75 | 1 of 68 |
B1' (pre-registered: >= 90% agree and false-PASS <= 10% of live-bad on BAR2-shrunk, FOOTRACE, SIGN-WO): **fails only on
FOOTRACE** (1 of 4 live exits missed). Base rates are lopsided: in 23 sessions almost nothing passes BAR2.

**Session worth (random effects, primary):** shared bias −0.041R, between-setup tau 0.029R on WIDE (0.061R on
WIDE+EXT; GEN 0.075R). One replay session ≈ 0.93 live sessions; 60 ≈ 48 live; ceiling ≈ 370 live (WIDE).
Replay sessions needed to equal 20 live: **23 (WIDE)**, 25 (WIDE+EXT), GEN 34, MF 57, RW 20, L3 17.

**Timing ensemble (B=200):** timing alone moves a setup's avg R by SD 0.009R (median); sign flips 8%, w/o-best-day sign
flips 4%. So trade identity barely matters for evaluation. But timing-only intervals cover live only 13% (80%) / 21%
(95%): the gap is the setup-specific bias, not timing. Post-hoc full interval (timing + tau + SE) covers 88% / 99%.

**Across time:** (a) livecal replay 11-02..11-16, 41 setups: Pearson 0.86, sign 93% raw / 95% with −0.036, level
+0.021 raw / −0.015 corrected. (b) preval 10-23..11-06 Primary book, 8 setups: Pearson 0.62, sign 75% (book changed
inside the window; old cost basis).

**One-sided screen (guardrail, owner yes needed, rule 26):** replay (primary) avg R <= −0.10 over the first 10 replay
sessions -> live loser: WIDE precision 96% (23/24), recall 85%; precision vs live w/o-best-day loser 100%.
The one wrong flag: NM-MF3-qqqdn-gapdn-FD. Same window as live, so it is fidelity, not foresight.

**Speed:** this yardstick runs in ~1 min for ~200 setups; NBBO quotes 0.27 s per setup-session (64,632 points in 613 s).
The replay itself is still the cost: ~56-59 s per setup-session when ~20 setups share a pass (≈ 57 min for 60 sessions).

Configurations: 100 (run.py) + 4 across-time + 1 ensemble + 2 post-hoc interval diagnostics + 1 post-hoc quote guard.
Files: RESULTS_q.json, ensemble.json, crosstime.json, verdicts_WIDE.csv, paired_WIDE.csv, per_setup_*.csv, scripts/.
