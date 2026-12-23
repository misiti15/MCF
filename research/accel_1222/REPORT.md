Educational only — not financial advice

# ACCEL-1222: can we evaluate setups faster? Final report

Research only. No orders, config, setup, exit or rule changes. The journals were read read-only, the locked block (2024-11-01..2025-02-28) was never read, and LR8 costs are in every R figure. Sources are labelled: Live = paper run 1; Shadow = run 3, fills B; Session replay; 2-year screen / 2-year backtest. Window: 54 sessions, 10-06..12-21. ARENA (one rulebook, -2R per-setup stop) started on 12-02, so every out-of-time test that cuts at 12-02 mixes setup drift with that rule change.

Scope: 3 rounds, 17 tracks, each re-run by an independent verifier, plus 3 review panels per round (skeptic, BDI lead, mechanic). The track authors counted 181 configurations; the verifiers added at least 14 more. A round 4 was planned but **not run** (section 6).

## 1. Verdict

**We cannot yet evaluate setups firmly faster. Time to a verdict is unchanged: median 21 seat-sessions from first seat (BAD 19, UNDECIDED 24.5, GOOD 37).** No time-to-verdict, throughput or waste idea held up on held-out data.

- **The one firm speed-up is in the Setup Generator's compute (K1+K2).** It makes a generator run about 1.35x faster on a quiet machine and 1.5x under load (760 s to 512 s on the real CLI, 3 interleaved runs), with exactly the same output: 0 differences across more than 30,000 hold-out spec results, every pick, overlap key and panel array. That saves about 2-4 minutes per weekly generator run. Its cost is about +0.8-0.9 GB peak memory. It does not shorten time to a verdict.
- **Every rule that reaches a verdict earlier pays for it in wrongly killed good setups.** Each one wrongly killed 37-63% of the setups that did not end up BAD. Its hit rate was the base rate (most setups end BAD), not skill.
- **What binds is live information, not compute or seats.** A setup needs 15 active sessions. 58% of seat-sessions are silent. A setup's early record barely predicts its later one: rho about 0 before ARENA, and 0.19-0.26 over only 2 post-ARENA blocks.

## 2. Baseline pipeline (Live, truth track)

| Measure | Value |
|---|---|
| Live closed trades / setups seated / traded | 46,526 / 326 / 298 |
| Verdicts (full record) | BAD 109, UNDECIDED 18, GOOD 2, NO_REPS 169, NO_TRADES 28 |
| Time to verdict (seat-sessions from first seat) | median 21 (q25 16, q75 31); BAD 19, UNDECIDED 24.5, GOOD 37 |
| NO_REPS setups still waiting | median 24 seat-sessions, 6 active (0.29 active per seat-session); about 52 needed at that rate |
| GEN setups | first trade after 4 sessions, reps after 34; 31 of 154 have reached the reps gate |
| Throughput (ARENA, 14 sessions) | 176 seated testing setups per session (67 active); 19.3 reach the reps gate per week (43 BAD, 9 UNDECIDED, 2 GOOD in total) |
| Winners per week (ARENA) | about 3.9 not-BAD and about 0.7 GOOD (n = 2) |
| Waste (testing accounts) | 7,985 seat-sessions; 35.6% held by eventual-BAD setups (8.1% after their reps were met); 58% silent; BAD setups took 57.8% of trades (-3,850R) |
| Waste (ARENA period) | 20.3% held by BAD setups, 61.7% silent |
| Compute | generator run median 14.1 min (0.27 s per spec screened); real nightly CLI 760 s old path; live session about 22 runner-minutes per seat-session |

## 3. Every track

"Holds / weaker / fails" is the independent verifier's call. "Firm" means measured on held-out data, pre-registered, with its error stated, and it survived the re-run.

| Rd | Track | Idea | Metric | Baseline -> new | Error introduced | Verification | Firm | Configs |
|---|---|---|---|---|---|---|---|---|
| 1 | seqtest | SPRT / empirical-Bayes / confidence-sequence early verdicts | BAD killed early, non-BAD wrongly killed, forward R | 0 early kills -> finalist 2/35 BAD early; R1a 27/35 and 434 seat-sessions saved | R1a wrongly killed 5/8 non-BAD, including the GOOD; finalist's killed setups did better afterwards (+0.08 vs -0.04) | holds (negative). Design effect is 1.5-2.6, not 8; tau2 "zero" was an artifact | no | 36 + 14 |
| 1 | varred | CUPED control variates (peer / SPY) | variance multiplier, forward MSE | 1.00 -> 1.29-1.56 on full records | first 5 days only 1.09-1.11; forward rank worse out of time (CV-A significantly); per-setup shift 0.08-0.10R | holds (negative), stronger against | no | 5 |
| 1 | prescreen | pre-seat gate (side + 2-year backtest) | BAD caught vs not-BAD refused | base rate -> S2 caught 28/35 BAD on test | refused 3/8 not-BAD on test and 8/12 on fit; backtest exists only for setups with 30+ live trades (look-ahead) | weaker | no | 8 |
| 1 | shadowcap | shadow everything for more reps | shadow-of-live match and bias; shadow-only match; throughput | 0 -> projected +23% | shadow-of-live 97.5-99.3% match, bias -0.06R; shadow-only 32% match; measured throughput gain 0; scan cost understated 2x | weaker | no | 8 |
| 1 | bandit | Thompson / APT / successive-halving seats | time to verdict, seats freed, R after kill | 23 -> 19 seat-sessions; 8.9% seats freed | wrongly killed 3/8 not-BAD (+108R forgone); 23->19 counts wrong kills as verdicts; seats do not bind | holds (negative) | no | 12 |
| 1 | compute | numba screen V2, overlap cache, int date codes | generator wall-clock, exact identity | screen 95.7 s -> 32.1 s (3x) | 0 diffs; overlap cache key incomplete (5-7 modules could go stale) | weaker (screen firm, cache not) | screen yes | 5 |
| 1 | wild | neighbour pooling (M1), market-swing removal (M2) | early read -> forward avg R rank | raw rho about 0 -> no CI-excluding gain | neighbour prior leaked time; the claim "own record never predicts" holds only in the sequential design | weaker | no | 12 |
| 2 | computestack | K1+K2+K3 stacked, end to end | whole-run seconds, identity | 1,139 s -> 648 s claimed (1.76x) | 0 diffs; 1.76x was 1 order-confounded rep, verified about 1.5x | weaker | K1+K2 yes | 4 |
| 2 | activerate | forecast each setup's active rate before seating | Spearman, MAE vs family mean | family mean rho 0.59 -> pre-registered M3 failed out of time | within-GEN screen day-rate rho 0.77 / 0.58 is post-hoc; projected +12% arrivals, mostly faster BAD verdicts | holds (not firm) | no | 17 |
| 2 | deflatedscreen | PBO / deflated-Sharpe discount of GEN picks | kept-minus-cut Live avg R | raw screen no skill -> DSR no skill | a DSR cut demotes 6/9 not-BAD; DSR is mostly an inverse-activity rank | holds (firm null) | null | 6 |
| 2 | shadowrepair | attribute and fix shadow-only misses offline | match % by cause | 11.1% held-out -> 79% on scan-proven bars | still below the 95% tier; repaired extra 11-14% is projected; phase-lock explains only about 12% of misses | weaker | no | 10 |
| 2 | predledger | frozen, hashed forward prediction ledger | leak test; forward rank per block | infrastructure built; 2 of 3 ARENA blocks needed | predictors rho 0.19-0.26 post-ARENA but blocks share 43/62 setups; a pre-ARENA block looked similar | holds (infrastructure only) | infra yes | 9 |
| 3 | livelost | do live seats miss decision bars? | share of seated lab decision bars never evaluated | 0.70% [0.32, 1.08] held-out | worth +1.5-3.2% active rate (projection); symbol-level ambiguity up to about 4% | holds (firm negative) | yes (negative) | 4 |
| 3 | pollcost | live poll CPU per setup; poll speed-ups | s per setup per decision poll; seat headroom | 1.1 s [0.86, 1.34]; held-out 4.5 s; claimed +490-740 seats | pre-registered prediction failed (MAE 332 s vs 25 s); Graveyard at 50-60 seats already misses the 200 s deadline; speed-ups: no reliable gain | weaker (headroom not established) | no | 21 |
| 3 | genfreqfwd | prospective test of screen day-rate | frozen 346-row ledger; firm bar | built, not yet scored | copy leak into the scored set, no publication path, weak pool mapping | weaker (not publishable as built) | no | 3 |
| 3 | winnersource | change the source mix of free seats | not-BAD per reps arrival and per seat-session | GEN 29% vs others 11% raw | time-matched +0.08 [-0.08, +0.26]; winners per seat-session equal (0.30 vs 0.245 per 100); GEN about 2x fewer arrivals per seat | holds (negative) | no | 16 |
| 3 | nightlye2e | real CLI: K1+K2, K4 cache, K5 month cache | whole-run seconds, 3 interleaved reps | 760 s -> 512 s (K1+K2); K4 warm 285 s | 0 diffs; K4/K5 invalidated by weekly code churn (cold fill 753 s); K4 stale path with dynamic pyarrow reads | weaker (K1+K2 hold; K4/K5 not) | K1+K2 yes | 5 |

Chart: `charts/2_measured_vs_verified.png` shows every track's first-reported gain next to its verified gain; failures are shown at 0.

## 4. Combined effect of the firm keepers, and adoption order

The keepers were measured together, not added up.

- **K1+K2 end to end:** 760 s to 512 s under load and 527 s to 392 s on a quiet box, about 1.35-1.5x. Identity is exact.
- **The ledger** adds no speed. It turns each future 7-session block into clean out-of-time evidence once its hashes are published with a date.
- **Effect on sessions to verdict: none.** `charts/1_sessions_to_verdict.png` shows median 21 before and after, by verdict class with interquartile bars.

**How this combines with FASTVAL-1222** (the parallel sim-accuracy work):
- Its lone-setup scorer, FASTSIG-KA, scores one setup in about 13 s per session, roughly 100x faster than today's Session replay run alone.
- On the same sessions it agrees with Live closely: setup r 0.96, sign 95%, bias -0.006R. Trade match is 89.6%.
- It has no forward skill: Live vs its own later record r 0.14, and FASTSIG adds dAUC +0.010.
- Both projects land on the same blocker: a setup's own record holds too little information about its future, and about 80-90% of new setups end BAD. So faster evaluation, whether of compute, simulation or early kills, does not yet give firmer verdicts sooner.
- FASTSIG-KA's safe uses (dropping dead setups and near-duplicates) can be logged as ledger columns. They are not kill rules. Replay weight stays 0 (SRCV1).

**Adoption plan, in order**

1. **Ships now as report-only:** this report and the folder `research/accel_1222/`, which holds the PREREGs, code, small results and the list of closed questions. Nothing in trading changes.
2. **Needs an owner decision:**
   - **ACCEL-K12** — merge the generator K1+K2 code PR. Rules: the setup-freeze/merge window (outside 09:30-16:00 ET), RESEARCH_RULES (report n_tried if the saved time buys more specs), and consistency-over-churn.
   - **ACCEL-LEDGER** — publish the 12-21 ledger hash (d36f5a71...6519) with a date, and add a nightly ledger step after the footrace commit. Rules: rule 26 (the ledger never feeds a kill or bench rule), the evening-messages rule (no new message), and the footrace plan must commit first.
   - **ACCEL-LATESTART** — a notify-only watchdog alert when a live job's first poll comes after 09:49 ET. On 12-17 and 12-18 every account lost the 09:50 bucket. Rules: BRAKE-WATCHDOG (act mode; this check must be notify-only), the no-human-in-the-loop rule (system-fault messages are allowed), and rule 27 for any change to job start times.
3. **Needs engineering before or with adoption:**
   - K1+K2: a memory guard with fallback (+0.8-0.9 GB peak), timing in the 1-worker production mode, an identity test on the Setup-lab seed-spec path (0 seed specs were screened in every benchmark), and spec_mask_idx kept as the test oracle.
   - Ledger: fix the -WB/-FD copy leak in genfreq, add an automatic dated publication commit for rows the nightly step writes, add the generator `all.days` field so pool candidates carry the exact day-rate, and add a "source" column.
   - Do NOT adopt K4 or K5 (code churn makes them slower than K1+K2), the live poll speed-ups (P1 rejected; P2+P3 at -5.6% is post-hoc, and rule 26/27 apply), or any early-kill rule (rule 26 guardrail; it conflicts with FOOTRACE).

## 5. Tried and failed, so nobody repeats it

- **Early verdicts from a setup's own record** (SPRT, empirical Bayes, confidence sequences, naive k-active flags, bandits, successive halving, CUPED-adjusted reads, neighbour pooling) have no skill beyond the base rate and wrongly kill 37-63% of not-BAD setups.
  - Why: drift dominates noise. At k = 5, sampling noise is only about 28% of the forward error.
  - The design effect is 1.4-2.6, not 8.
  - The only signal is weak and post-ARENA only: rho 0.19-0.39 over 1-2 blocks. Re-test it through the ledger, never as a rule without the owner (rule 26).
- **Pre-seat screens on R**:
  - The raw 2-year screen score, PBO, deflated Sharpe, permutation null and spec null all show no Live skill. Run-level PBO has a median of 0.59, so the pick step is overfit.
  - The side + backtest gate passed on one half of the split only. Backtest availability is look-ahead, because only setups with 30+ live trades have one.
- **Shadow for reps:**
  - Shadow-of-live re-scores live's own signals and adds only 1.01x active sessions.
  - Shadow-only matches 11-32% of the same setups' Live trades, and 79% even on scan-proven bars, which is below the 95% tier.
  - Each scan costs 1.8-2.7 s per setup on runners that have no headroom.
- **Seat freeing / headroom:** seats do not bind (about 176 of 400 used). The CPU headroom of +490-740 seats is contradicted by the same logs: Graveyard misses the 200 s deadline at 50-60 seats.
- **Lost decision bars:** these are not why seats are silent (0.70% held-out).
- **Source mix:** no lever. GEN's not-BAD edge is verdict timing, and winners per seat-session are equal.
- **Caches keyed on all of mcf/ code:** weekly code churn makes them cold-fill, which is slower than not caching.
- **Recurring process faults:** single-cutoff out-of-time tests confounded with 12-02; headline speed figures rounded up and then corrected down (1.76x became 1.35-1.5x; 0.43 s became 1.8-2.7 s; +490 seats became not established); self-reported timestamps that turned out wrong. Quote verifier figures first, and use dated commits as timestamps.

## 6. Not run (planned round 4)

These were briefed but not run, and nothing in this report depends on them:

- **SEATCEIL:** per-runner seat ceiling as a deadline tail, from natural experiments.
- **SUPPLYFUNNEL:** why only about 20 new seats a week while 200 pool candidates wait and about 224 slots sit free.
- **GENFREQ-RCT:** ledger repair plus a randomized seat-order trial design.
- **PARENTLIFT:** copies 10/48 not-BAD vs non-GEN originals 1/50; does the parent's record at copy time predict the copy?
- **MOVEPREC:** a pre-seat hit rate on the Move Hunt's top movers instead of screen R.

They are the remaining honest levers: supply, capacity measured as a tail, a causal queue test, and the winner rate.

## 7. Limits

- The not-BAD class is about 20 setups and GOOD is 2, so every wrong-kill rate has a CI roughly 40-60 points wide.
- All forward windows are 14 sessions or fewer.
- Every timing was taken on a shared 4-core box with a 14.3 GB memory limit. More than 12 OOM kills were logged and retried.
- FASTVAL's fidelity numbers come from one 23-session window.
