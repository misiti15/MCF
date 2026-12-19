# FAC1218 skeptic review of the setup-factory blueprint (CHALLENGE)

*Educational only, not financial advice. Adversarial review of `FACTORY.md` (rule 27 spirit: try to break it before anyone
builds on it). Research only: no rule, setup, exit, config or account was changed. R = LR8 R after costs, identical signals
once. Every new number below was computed tonight from the study CSVs already in this folder (`bt_vs_live/bt_vs_live.csv`,
`bt_vs_live/live_trades.parquet`, `shadow_seq/c_kill_rules.csv`, `shadow_seq/d_reliability.csv`, `bt_vs_live/mapping.json`);
no new engine, no locked-block data. Configurations tried in this review: 14 robustness cuts (listed in C1-C4), each
reported. Source names per docs/GLOSSARY.md.*

## Verdict in one paragraph

The blueprint is honest in most places and its central finding survives the attack better than expected: the 2-year
backtest's rank signal for **shorts** holds up after removing costs (partial ρ +0.37), against live avg R **without the
best day** (ρ +0.29 [+0.04, +0.53]), and without its two biggest families (ρ +0.32 on 51 shorts). What does NOT survive is
the precision layered on top: the FAST-TRACK "2 in 3" is 6 of 9 setups, 6 of them one family (NM), median 7 live days,
trade-weighted −0.16R; the short mapping slope (1.14) is unstable (1.20-1.61 across cuts) and was picked after seeing the
data; the key constant τ (true between-setup spread) is quoted as 0.111 while two other studies in this same folder imply
0.04 or ≈ 0 — and the whole verdict ladder (how fast AMAZING/HIGH can be reached, what the prior is "worth in days",
Thompson seat order) moves by a factor of 5-8 with it. The universe (setups with ≥ 30 live trades) drops 31% of all setups,
exactly the rare/low-rep ones the factory most needs to judge. Several gates also drift from owner rules (11-19 admission
wording, REPS2-LANE "no new leaderboard column", FOOTRACE exemptions, playing time). All fixable; fixes marked
**APPLIED** are now in FACTORY.md (sections tagged `[CHALLENGE-REVISED]`).

## Issues

| # | issue | severity | fix | status |
|---|---|---|---|---|
| C1 | FAST-TRACK hit rate overstated | **high** | restate with CI, family count, trade-weighted R; no "2 in 3" on page 1 | APPLIED |
| C2 | τ inconsistency drives every downstream number | **high** | one τ estimate with a stated range; show verdict thresholds for τ = 0.04 / 0.08 / 0.11 | APPLIED (range shown; re-estimate is build step) |
| C3 | Survivorship: universe = ≥ 30 live trades (202 of 294) | **high** | priors/base rates labelled "busy setups"; rare/low-rep get their own prior; re-measure on all setups weighted by SE | APPLIED (text) + build step |
| C4 | Short mapping slope unstable and post-hoc; extrapolates for mined setups | **high** | slope shrunk to the pooled 0.52 and m0 capped at +0.05; mined/tuned setups get no backtest uplift without a held-out retest | APPLIED |
| C5 | Leakage: backtest tuning and design timing vs the live window | **high** | uplift only for setups whose backtest was not used to tune/select them; record design date; re-measure only on setups designed before the scoring window | APPLIED |
| C6 | Multiple testing "a million setups": FAST-TRACK, labels and nightly peeking | **high** | trial-count deflation before FAST-TRACK; labels evaluated weekly (Friday), expected false-label count shown; FAST-TRACK capped per night | APPLIED |
| C7 | Shadow-only days are not scored under live's −2R latch / burst brake; −0.047 bias shifts day t | **high** | score shadow-only days with the latch and burst brake replayed on closed R, bias-corrected before day t; D4 needs ≥ half its days live | APPLIED |
| C8 | Parity test (D2) is vacuous when live itself has ~0 persistence | **medium-high** | credit rests on same-day fidelity + a "twin" test for `only` mode, not on parity alone | APPLIED |
| C9 | Stage 2 KILL wording contradicts the 11-19 admission rule | **high (rule conflict)** | use the 11-19 rule verbatim; 2× costs used for ordering only | APPLIED |
| C10 | D4 (10-day move to shadow-only) ignores FOOTRACE / GY-LIFE exemptions | **medium-high (rule conflict)** | exempt rare/day-gated, low-rep fast lane, Compass candidates, 11-20 admissions | APPLIED |
| C11 | Display surfaces: new labels/FPS columns vs REPS2-LANE "never a new leaderboard column" | **medium (rule conflict)** | factory page / Decision Desk only, no leaderboard column | APPLIED |
| C12 | Thompson seats can starve confident-low setups and tilt the arena short | **medium (rule conflict)** | playing-time floor stays binding; side-balance cap; FAST-TRACK share cap | APPLIED |
| C13 | Side prior penalises longs from one quarter's tape | **medium** | side prior display-only until it holds in 2 windows; longs keep today's seat share | APPLIED |
| C14 | "HIGH = path-to-live contender" but criteria differ (≥ 60 trades missing) | **low-medium** | add ≥ 60 trades to HIGH | APPLIED |
| C15 | Accuracy claims beyond the data (60-day sign 80%; no setup has 60 live days) | **medium** | mark as extrapolation; show observed throughput | APPLIED |
| C16 | Page-1 "a plain guess = 30 days of live" misleads | **medium** | reword: true for average error, useless for finding the outliers the owner wants | APPLIED |
| C17 | Model selection optimism in the studies (best of 8 CV models, ~160 configs) | **medium** | quote M4 as "best of 8"; require it to win again on the next window before D3 | APPLIED (text) |
| C18 | Costs per stage are partly unmeasured; seats cost real (paper) R and crowd existing setups | **low-medium** | cost table with the measured parts; seat budget for factory admissions | APPLIED |
| C19 | Regime: one live quarter; no 2023-24 data exists in the 2-year set | **medium** | monthly re-check with epoch tags; regime answer stated honestly | APPLIED (text) |

### C1. FAST-TRACK hit rate is overstated (high)
- Page 1 says shorts with a backtest above +0.05 "went 8 of 12 positive" and "pick promising shorts ... at about a 2-in-3 hit
  rate". The gate as written in Stage 2 (1× > +0.05 **and** 2× > 0) selects only **9** setups: **6 of 9 positive live**,
  Wilson 95% CI **[35%, 88%]**. The 8-of-12 bucket's CI is [39%, 86%].
- **6 of the 9 are one family (NM)**, 2 GEN, 1 L3. Effective independent evidence is ~3 families, not 9 setups.
- Median **7 live active days**; 4 of 9 positive **without their best day**; trade-weighted live avg **−0.16R** (L3-gap-slope-
  rsi5hi-FD-WB4, 281 lots at −0.44, is in the bucket and is itself a tuned copy, see C5).
- "Model called 8 of 13 positive" is largely the same setups, not a second confirmation.
- Fix: page 1 and section 3 now say "about 1 in 2 to 2 in 3 [CI 35-88%], mostly one family, one quarter; trade-weighted
  still negative". FAST-TRACK is a seat-order tag only, never a verdict.

### C2. The constant τ is not pinned down, and everything hangs on it (high)
- FACTORY uses τ = 0.111 (shadow_seq EB). The random-effects mapping in `bt_vs_live/mapping.json` estimates residual τ =
  **0.040**; RESULTS.md says "the true setup-to-setup spread left after the backtest is only ≈ 0.04R". Split-half reliability
  of live avg R (`d_reliability.csv`) is **−0.04 to −0.23** with 3-15 days per half; with τ = 0.111 it should be ≈ +0.2-0.33.
  That points to persistent τ well below 0.111 (and some of the measured spread being epoch/account noise, e.g. the 12-02 ARENA
  change).
- But the shorts' backtest ρ +0.47 (holding at +0.29 vs w/o best day) says some persistent spread exists. Honest range:
  **τ ≈ 0.04-0.11**.
- Consequence (recomputed with the FPS-1 formula, base prior −0.127, day noise 0.61): live avg needed for HIGH at 30 days is
  **+0.26 with τ 0.111, +0.41 with τ 0.08, +1.26 with τ 0.04** (i.e. unreachable). "Prior worth ~30 days" becomes
  **30-230 days**. The Thompson order and the label ladder are therefore not robust.
- Fix: FACTORY section 2 now states the range and shows thresholds for three τ values; build step: one τ estimate
  (method of moments on day-clustered SEs + split-half check, by epoch) before any label is displayed. Labels must not be
  shown with a single τ until then.

### C3. Survivorship: the universe is not "brand-new setups" (high)
- Live journals 10-06..12-18 hold **294** setups; the studies use the **202 with ≥ 30 trades** (69%). The 92 dropped setups
  hold 1,047 lots; 48 of them were admitted by 11-20 and still have < 30 trades (median 6 active days, mean avg +0.08R,
  54% positive — noisy, but clearly not the −0.13 / "1 in 5" population).
- Who reaches 30 trades is not random: the GY foot race seats leaders every session and rotates the rest by their shrunk
  live score; RETIRE/FOOTRACE removals; day-gated setups trade rarely. The base rate (18-21% positive), the prior mean
  (−0.127), τ and the mapping all describe **busy, surviving** setups.
- Fix: every prior/base rate in FACTORY now carries the label "busy setups (≥ 30 trades)"; rare/low-rep setups get a
  separate prior (rare-lane mean, re-estimated) and are never judged by the busy-setup ladder. Build step: re-measure all
  mappings on **all** setups with any live trade, weighted 1/(SE² + τ²), so dropped setups count with low weight instead of
  zero.

### C4. The short mapping (slope 1.14) is fragile and extrapolates (high)
- Robustness cuts tonight (72 shorts): OLS slope **1.20**; dropping the 3 most extreme backtests **1.35**; without NM
  **1.61**; ρ stays 0.42-0.47 in those cuts and **0.32** without NM+GEN. Rank signal: fairly robust. Slope: not.
- A slope > 1 means "live amplifies the backtest". With m0 = −0.042 + 1.14·bt, a mined short with bt +0.30 would get a prior of
  **+0.30R**, far beyond anything seen live (best short bucket +0.05 simple mean). The side split itself was chosen after
  seeing the data (M4 is the best of 8 CV models; 28% is the winner's LOO, not an unbiased error).
- Fix (APPLIED): m0 for covered shorts = −0.096 + 0.52·bt (the pooled random-effects slope, CI 0.13-0.97) — conservative —
  **capped at +0.05R**; side-specific slope only after it wins again on the next live window. Rank (who sits first) may use
  the short backtest; the level may not exceed the cap.

### C5. Leakage between backtest tuning/selection and live (high)
- Workbench / RQa / ULT / -FD copies are tuned on the same 2-year backtest that later "predicts" them; GEN picks are the best
  of thousands on it. Their backtest is in-sample by construction. Example inside the FAST-TRACK bucket:
  L3-gap-slope-rsi5hi-FD-WB4 (bt +0.054, live −0.44 on 281 lots). Replay already shows the same effect (+0.29R rosier,
  ρ −0.55 for tuned copies on their tune sessions).
- Design timing: setups designed after 10-06 could carry ideas from the live window itself (swarms read live leaderboards).
  Shorts first live after 11-01 show ρ **+0.67 (n 19)** vs **+0.46 (n 53)** for earlier ones — consistent with leakage or
  with noise; it cannot be ruled out.
- Fix (APPLIED): backtest uplift (FAST-TRACK, m0 above the side mean) only for setups whose 2-year backtest was **not used to
  tune or select** them; tuned/mined setups need a held-out retest on a period their search never saw (there is no spare
  2-year period: in practice this means Session replay of sessions after the tune/search date, or zero uplift). Record a
  `design_date` and `trials` per setup; future re-measurement scores only setups designed before the scoring window.

### C6. Multiple testing at "a million setups" (high)
- All measured hit rates come from ~125-202 hand/swarm-designed setups chosen from a modest number of tries. A factory that
  runs 10^5-10^6 candidates through Stage 2 will fill the "bt > +0.05 short" bucket with winner's-curse picks: the GEN screen
  already shows it (screen +0.064 → live −0.119, ρ −0.10). The 6-of-9 rate does not transfer to mined candidates.
- Nightly label recomputation on hundreds of setups is optional stopping: a calibrated P(μ>0) ≥ 0.8 label is wrong ~20% of
  the time by construction, more with daily peeking.
- Fix (APPLIED): (a) Stage 2 deflates every candidate's backtest by the expected maximum of its search's trials before
  FAST-TRACK (DSR-style, F5 moved forward to Stage 2); (b) FAST-TRACK capped at a fixed number of new seats per week;
  (c) VIABLE+ labels evaluated only at the Friday review, with the expected number of wrong labels (Σ(1 − P)) printed
  beside them; (d) the SPRT (always-valid) stays the only "amazing" call that may be checked daily.

### C7. Shadow-only days are scored under different rules than live (high)
- Shadow has no −2R per-setup latch, no burst brake, no account halt. Live (ARENA U2) cuts a setup's day at −2R closed. A
  shadow-only day therefore keeps post-latch losers and has a fatter left tail; day t computed on such days is more
  negative than the live day t the c_kill study measured. The −0.047R/trade fill bias shifts day t by about
  −0.047 / (0.61/√10) ≈ **−0.24** at 10 days — material against a −1.5 threshold.
- The c_kill result (91% right at 10 days) was measured on **live days only** (84 setups, 23 fired, Wilson CI ~[73%, 98%]).
- Fix (APPLIED): shadow-only days are scored with the −2R latch and burst brake re-applied on closed R in entry order, and
  +0.047 added per trade, before any day-t or posterior use; D4 requires ≥ half of its 10 days to be live until the
  shadow-day version of c_kill is measured.

### C8. The parity test (D2) is vacuous on its own (medium-high)
- Live predicts the next two weeks at ρ −0.02. A pure-noise source also "matches live" on that test (difference CI includes
  0). Parity therefore cannot by itself justify credit.
- The real case for shadow credit is **same-day fidelity** (ρ 0.966, bias −0.047, corrected) — but that was measured for
  `of_live` mode (setups also trading live in that account). `only` mode (no slots/latch interactions) is untested for
  fidelity; the 36 shadow-only setups (−0.38R) are too few and later live results "mixed".
- Fix (APPLIED): credit requires (i) same-day fidelity, (ii) a **twin test** — run setups in `only` mode in one testing
  account while they trade live in another; same-day ρ ≥ 0.9 and corrected bias within ±0.01 on ≥ 30 setups — and (iii) the
  parity test as a sanity check, not the qualifier.

### C9. Stage 2 KILL contradicts the 11-19 testing-admission rule (high, rule conflict)
- FACTORY's Stage 2 KILL said "backtest at 2× costs ≤ −0.05 **and** w/o best day ≤ −0.05", then "keep that rule's wording
  exactly: T1 avg R ≤ −0.05 with t ≤ −2, or < −0.03 on every test". These are different tests. The mean 2×-cost backtest is
  −0.084, so the first version would kill most setups the owner's rule admits (owner 11-19: "backtests are not the final word").
- Fix (APPLIED): KILL = the 11-19 "really bad" test verbatim at 1× costs; 2× costs only orders the queue. Admission stays
  "slots permitting, no crowding", labelled "debatable / derived from <parent>" where applicable; C3-WB exception kept.

### C10. D4 ignores the exemptions the owner wrote into FOOTRACE-EXIT and GY-LIFE (medium-high, rule conflict)
- FOOTRACE-EXIT (11-19): below the reps, rare/day-gated setups and the 11-20 admissions are untouched. GY-LIFE: Compass
  candidates (high-volume + big-day cluster) are kept. REPS2-LANE: rare setups run the shadow lane.
- Fix (APPLIED): D4 never applies to rare/day-gated setups, low-rep fast-lane setups, Compass-exempt setups, or 11-20
  admissions; it is still a guardrail item (rule 26 "early-kill verdicts"), flagged and asked first.

### C11. Display surfaces (medium, rule conflict)
- REPS2-LANE (owner 11-18): ONE dashboard tag "shadow lane", **never a new leaderboard column** ("the leaderboard already has
  many columns"). FPS-1 and the six labels would be exactly that.
- Fix (APPLIED): factory numbers live on their own page (docs/live/factory.json + a factory board) and on Decision Desk cards;
  at most one leaderboard tag, only if the owner asks.

### C12. Thompson seats vs playing time and same-bet exposure (medium, rule conflict)
- Thompson gives few seats to "confident low" setups. Owner 11-03: "a system that starves [low-activity setups] fails";
  foot race: ≤ ~85% of slots rotated, never benched > 2 sessions in a row (≥ 1 in 3).
- FAST-TRACK is short-only, so seat priority tilts the arena short: stacked same-direction exposure across accounts (owner
  compatibility concern; one up-trend day hits every FAST-TRACK seat together).
- Fix (APPLIED): the foot-race floor binds before Thompson; FAST-TRACK seats ≤ a set share per account and side balance
  reported nightly; dry run reports the side mix.

### C13. The long-side verdict is one quarter's tape (medium)
- Longs −0.04 ρ, prior −0.15 "whatever the backtest says" — from one 10-week window that also had shorts doing better
  (−0.12 vs −0.18 live). The owner's north star is moves "long and short". Hard-coding a long penalty would starve longs of
  seats and become self-fulfilling.
- Fix (APPLIED): side-aware prior is display-only until it holds in two separate windows; longs keep today's seat share.

### C14. HIGH vs path-to-live (low-medium)
- Section 3 called HIGH "= path-to-live contender" but omitted the contender bar's ≥ 60 trades. Fix (APPLIED): added.

### C15. Accuracy beyond the data (medium)
- In 53 sessions **no setup has 60 live active days** (max 48); 26 reached 30; 129 reached 15. "Sign ≈ 80% at 60 days" and
  the 60-day thresholds are extrapolations from τ (itself uncertain, C2). Fix (APPLIED): marked as extrapolation; observed
  throughput added.

### C16. "A plain guess is as accurate as ~30 days of live" (medium)
- True only for average squared error over busy setups: a constant cannot identify a single good setup, which is the owner's
  goal ("is it amazing?"). Fix (APPLIED): reworded on page 1.

### C17. Study-level model selection (medium)
- bt_vs_live tried ~160 configurations and 8 CV models; prelive 64. The headline numbers are the winners. Fix (APPLIED): M4
  quoted as "best of 8"; D3 requires the side model to win again on the next window (out-of-time), not only LOO.

### C18. Costs per stage (low-medium)
- Measured: Session replay 7-14 CPU-min and 1.4-3 GB RAM per session (batch of ≤ 20 setups). Not measured: 2-year backtest
  batch time, shadow job capacity, batch > 20 in replay. Live seats: at the busy-setup mean of −0.13R/trade a 30-trade
  seat run costs ≈ −4R of paper R per setup, and every factory seat displaces an existing setup (11-19: "no crowding").
- Fix (APPLIED): cost table added; factory admissions get a weekly seat budget.

### C19. Regime (medium)
- The owner asked about 2023-24 vs 2025-26: the 2-year set starts 2024-10 (locked block excluded), so that split cannot be
  made. Older vs recent half predicts +0.19 vs +0.26, and the last 3 months alone +0.04 — the link is not "the most recent
  backtest is most like live", so it is more likely structural (costs, side, timing) than regime-proximal. Still one live
  quarter. Fix: monthly re-check with epoch tags (F9, unchanged); regime caveat moved to page 1.

## What stays solid after the attack

- Short-side backtest **ranking** (ρ +0.47; +0.37 net of costs; +0.29 vs w/o best day; +0.32 without NM+GEN).
- Cost per trade in R as a red flag (ρ −0.32 within shorts [−0.54, −0.07]).
- Shadow same-day fidelity (ρ 0.966) as the main lever for more *days* — once C7/C8 are done.
- Day-clustered-t early kill at 10 live days (21 of 23 right, base 75%), using the owner's existing −1.5 threshold (not
  data-snooped).
- Replay as an activity forecaster (ρ 0.62) and alive check.

## Build steps (after this review)

1. **One τ, one population**: re-estimate τ (by epoch) and all priors/mappings on all 294 setups SE-weighted; publish the range (C2, C3).
2. **Trial + design-date log** for every setup (GEN, Workbench, swarm), and the deflated backtest in Stage 2 (C5, C6).
3. **Latch-consistent shadow scoring** + the `only`-mode twin test (C7, C8).
4. **FPS-1 display page** (not a leaderboard column) with conservative m0 (slope 0.52, cap +0.05), three-τ thresholds, weekly labels with expected false-label count (C4, C6, C11).
5. **Thompson dry run** with the playing-time floor and side-balance report (C12).

Owner decisions (Decision Desk, each naming its conflict): D1 (shadow from day one; REPS2-LANE / W3-PSHADOW scope),
D2 (shadow credit; SRCV1 / PROT-16), D3 (FPS prior in C3-BAR2; rule 23 / PROT-14), D4 (10-day move to shadow-only; rule 26
guardrail, FOOTRACE exemptions), D5 (live recording fixes; rule 27 review, outside market hours), plus new **D6**: seat budget
and side-balance cap for factory admissions (playing time, 11-19 "no crowding").

Educational only, not financial advice.
