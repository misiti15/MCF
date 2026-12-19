# The setup processing factory: blueprint (FAC1218)

*Educational only, not financial advice. This is a design proposal. No rule, setup, exit, config or account was changed.
Every number comes from the five measurement studies of 2026-12-18/19 (files listed in section 9). R means LR8 R after
costs, with identical signals counted once. Source names follow docs/GLOSSARY.md: Live, Shadow, Session replay,
2-year backtest, 2-year screen, 2-year replay. Any proposed weight or rule change is the owner's decision. Until the
owner decides, SRCV1 stays in force and every non-live source keeps weight 0.*

> **[CHALLENGE-REVISED 2026-12-19]** A skeptic review (`CHALLENGE.md`, 19 issues) was applied to this blueprint.
> Changed sections carry the tag `[CHALLENGE-REVISED Cn]`. Biggest changes: FAST-TRACK restated (6 of 9, CI 35-88%,
> mostly one family); τ given as a range (0.04-0.11) with thresholds for each; the short-side prior made conservative
> (slope 0.52, capped at +0.05R); no backtest uplift for tuned/mined setups; shadow-only days scored under the −2R latch;
> Stage 2 KILL put back to the owner's 11-19 wording; D4 exemptions; no new leaderboard column; new decision D6.

---

## Page 1: plain English for the owner

**What you asked for.** A brand-new setup should go through one process and come out labelled amazing, high, viable,
low or needs-to-go, and the label should be nearly as trustworthy as live testing.

**What we found.** These are honest numbers, and some of the news is good.

1. **Live trading is noisier than it looks.** A setup's first 30 live trades usually come from only about 4 trading
   days. They tell us almost nothing about its next 30 trades (correlation about 0). Even 8 live sessions don't
   predict the next ones. The unit that counts is *independent trading days*, not trades. Getting a setup's
   sign right 80% of the time takes about 60 active days.
2. **So "equal to live" is a lower bar than it sounds.** `[CHALLENGE-REVISED C16, C2, C3]` For the *average* busy setup,
   a plain guess ("about −0.13R") has about the same error as 30 or more active days of live trading (30-230 days,
   depending on how much setups truly differ, which we have not pinned down). But a plain guess cannot find the one
   good setup, and that is the whole point, so it is no substitute. Among busy setups (30+ live trades) only about
   1 in 5 is positive live and 1 in 10 without its best day. Rare setups were left out of these numbers (92 of 294).
3. **The 2-year backtest does carry real information for SHORT setups.** For shorts, its ranking agrees with live
   at ρ +0.47, and that survives the skeptic checks (+0.37 with costs taken out, +0.29 against live without the best
   day). `[CHALLENGE-REVISED C1]` Shorts passing the fast-track gate went **6 of 9** positive live (95% range 35-88%),
   against a base of about 1 in 4 for shorts. But 6 of the 9 are one family (NM), they have a median of only 7 live days,
   and counted per trade they are still negative (−0.16R). Treat it as "first in line", not "good". For
   LONG setups the backtest tells us nothing. Longs that looked best in backtest went 1 of 15 positive live (one quarter
   of data only; this may be the market, not the method).
4. **Shadow is a faithful copy of live, just slightly cautious.** On the same days, shadow and live per-setup
   results agree at 0.97, and shadow runs 0.047R per trade worse. Its big advantage is that it needs no seats. A setup in
   shadow earns trading days on every session without taking a slot.
5. **Session replay copies live well on days it can check** (94% match), and it predicts *how often* a new setup
   will fire (ρ 0.62). It cannot yet say whether a new setup will be good. Tuned copies replayed on the days they were
   tuned on look about 0.3R too good.
6. **The Generator's 2-year screen has no skill.** It picks the best ~10 of thousands of tries, and those regress
   hard. This is fixable by counting the tries and re-testing each pick on unseen data.
7. **Killing early can be done well; crowning early cannot.** After 8-10 active days, "day t ≤ −1.5" is right 87-91%
   of the time and wrongly kills only about 1 in 10 later winners. Rules based on average R kill 40-87% of later winners.

**The factory in one line.** Generate many ideas. Throw out the cheap failures with mechanism checks and red flags.
Give each survivor a calibrated starting estimate from the 2-year backtest (shorts) and its family. Use replay to
check that it fires. Put **every new setup into Shadow on day one**, so it collects trading days without a seat. Give
live seats to the candidates we can learn the most from. Label each setup from one combined score that counts
*days*, not trades.

**What it can realistically do this quarter.** `[CHALLENGE-REVISED C1, C6]` Say "needs to go" with about 90% accuracy
by 10 active *live* days (21 of 23 right, base 75%). Put promising hand-designed shorts first in line before any live
trade, with a hit rate somewhere between 1 in 2 and 2 in 3 (base 1 in 4). That does **not** carry over to
machine-mined setups picked from thousands of tries: those need their backtest deflated first. Make every candidate's days arrive
faster through Shadow. What it **cannot** do cheaply is confirm "amazing". That still takes a long record. The
factory makes that record come sooner and gives the seats to the right setups.

**Decisions this needs from you (none are made in this blueprint):**
- (D1) Shadow every new setup from day one in the testing accounts.
- (D2) A fairer source-value test that asks whether Shadow predicts as well as live does. This is PROT-16 / SRCV1.
- (D3) A side-aware, family-based starting estimate in place of the flat −0.10 (rule 23, PROT-14).
- (D4) Move a setup to shadow-only at 10 days with day t ≤ −1.5, instead of killing it. This touches the rule-26 early-kill guardrail.
- (D5) The live-code recording fixes for replay: shortability and the opening quote.
- (D6) `[CHALLENGE-REVISED C12, C18]` A weekly seat budget for factory admissions and a cap on fast-track (short-only)
  seats per account, so new setups never crowd out existing ones (11-19 admission rule) or stack the arena on one side.

---

## 1. The pipeline, stage by stage

Each stage's measured predictive value for live is shown with its uncertainty (95% CI unless noted).
"Base rate" means 18-21% of setups are positive on avg R live and about 10% on avg R without the best day
(202 setups, 10-06..12-18).

### Stage 0: Idea intake (generator, swarm, scout, Workbench)
- **Measures:** nothing yet. It records the idea, its *mechanism sentence* and the **trial count**: every
  configuration tried in the search that produced it.
- **Predictive value:** none on its own. The admission route, mechanism keywords and the generator's screen
  scores all show no skill (prelive study).
- **Cost / throughput:** seconds per idea. Thousands per night are possible, limited by usage.
- **Gate:** the record is complete (mechanism plus trial count) or the idea does not enter. Every trial is logged
  so later stages can deflate. `[CHALLENGE-REVISED C5]` The record also carries a `design_date`, the periods/sessions
  the search or tune looked at, and a `tuned_or_mined` flag. Later stages use these to decide whether the 2-year
  backtest is in-sample for this setup. Ideas follow the backlog (RESEARCH_RULES 15-17) and the testing-admission rule of 11-19.

### Stage 1: Mechanism and red-flag check (no data engine)
- **Measures:** whether the setup belongs to a failed family (PROT-17: CWT14, MF open flowsell, Generator ORB-fail,
  heat-fade, NS2/NS3 return only through a mechanism change). Whether it copies a losing parent with 100+ live
  trades (C3-WB). And the cheap red flags measured on 202 setups:
  | red flag | measured effect live | source |
  |---|---|---|
  | backtest cost per trade in R, highest third | −0.21 vs −0.10 for the cheapest third; ρ −0.30 [−0.48, −0.12] with w/o-best-day R | prelive, bt_vs_live |
  | entries 09:50-10:30 | backtest-to-live haircut −0.23 [−0.35, −0.13] | bt_vs_live |
  | long side with backtest > +0.05 | 1 of 15 positive live, avg −0.25 | bt_vs_live |
  | copy of a hot parent | −0.18 live, 15% positive (winner's curse; ρ −0.29 [−0.60, +0.04], 39 copies) | prelive |
  | very high frequency | haircut −0.18 | bt_vs_live |
  | hold exits / prefilter gates | ρ −0.20 each (holdtr exits were best at −0.03) | prelive |
  | late window (from 13:00) and short side | positive: +0.18 / +0.17 | prelive |
- **Predictive value:** inside a known family, a small design and red-flag model ranks at ρ +0.27. Its top
  quarter went −0.04 live with 41% positive; its bottom quarter went −0.19. P(positive) AUC is 0.69-0.71.
  For a brand-new family the AUC is 0.53-0.56, which is a coin flip.
- **Cost / throughput:** under a second per setup, unlimited.
- **Gate:**
  - KILL: a failed-family return without a mechanism change, or a copy of a losing parent with 100+ trades.
  - FLAG (lower seat priority, never kill): two or more red flags.
  - Red flags are *not* a kill on their own, because the effects are averages with wide spread.
  - `[CHALLENGE-REVISED C9]` The "copy of a hot parent" flag only orders the queue. It never blocks an admission that the
    owner's 11-19 rule allows ("debatable / derived from <parent>"). Tweaked copies are judged on their own record (owner 11-18).

### Stage 2: 2-year backtest at 2x costs (existing engine `research/bdi/1104/bt_all.py`; 2-year screen only for exits that engine does not cover)
- **Measures:** avg R at 1x and 2x costs, avg R without the best day, recent-half avg R, cost per trade.
- **Predictive value (125 setups, all live trades out of sample):**
  - All setups: Spearman with live avg R +0.23 [+0.03, +0.41]. Shorts +0.47 [+0.24, +0.66] (72 setups). Longs −0.04 (53).
  - Haircut: live ≈ backtest − 0.14 [−0.17, −0.10]. Longs −0.19, shorts −0.10. Scored at 2x costs the haircut is −0.06.
  - The best leave-one-out model (best of 8 tried, so its 28% is optimistic) is side + side × backtest: 28% lower error
    than a constant. `[CHALLENGE-REVISED C4, C17]` The short slope is unstable across checks (1.14 to 1.61 when the most
    extreme setups or the NM family are dropped), and the rank signal holds better (ρ 0.32-0.47).
    - Shorts: live = −0.042 + 1.14·bt. A backtest of +0.10 gives +0.07 [+0.01, +0.14].
    - Longs: about −0.15 whatever the backtest says.
  - Setups the model called positive: 13, of which 8 were positive live (62%).
  - The **2-year screen** shows no skill: ρ −0.10 [−0.32, +0.13], haircut −0.18, 28% positive against a 30% base.
- **Cost / throughput:** one run covered 125 setups and 1.23M trades. The run was not timed in the study, so time
  it in week 1. It is CPU-bound and suits batches of 100+ per night. Coverage gap: 77 of 202 live setups use exits this engine does not cover
  (hold 30, holdtr 25, S 11, heat 4, classic 3, symbol lists 3). For those, the only 2-year number is the screen,
  which has no skill. Use Stage 3 for them.
- **Gate:** `[CHALLENGE-REVISED C9, C1, C5, C6]`
  - KILL (do not seat): **only** the owner's 11-19 "really bad" test, word for word, at 1x costs: T1 avg R ≤ −0.05 with
    t ≤ −2, or < −0.03 on every test. The 2x-cost number is used for ordering only. (The earlier draft's "2x costs
    ≤ −0.05" kill would have rejected most setups, because the mean 2x-cost backtest is −0.084. That conflicts with
    "backtests are not the final word".) The C3-WB exception stays.
  - FAST-TRACK (first in the seat queue; a queue tag, never a verdict): **short**, backtest > +0.05 at 1x and > 0 at 2x
    costs, no red flags, **and** the backtest was not used to tune or select it (`tuned_or_mined` false). Mined or tuned
    shorts qualify only on the **deflated** backtest (minus the expected maximum of their search's trials) or on Session
    replay of sessions after their design/tune date. A weekly cap applies (D6).
    Measured hit rate: 6 of 9 positive live [CI 35-88%], but 6 of 9 are NM, the median is 7 live days, 4 of 9 are positive
    without their best day, and the trade-weighted result is −0.16R.
  - PASS: everything else. Longs pass on the mechanism check alone, because the backtest has no skill for them, but
    they get no priority from the backtest.
  - Screen-only picks (GEN) must pass a **deflated** re-test on a held-out period that the search never saw (section 5, F5).

### Stage 3: Session replay on recent recorded sessions (existing engine; `harness.add_setup` + `run_session`)
- **Measures:** whether the setup fires as designed, trades per session, and level as a check only.
- **Predictive value:**
  - Activity: replay trades per session vs live trades per session, Spearman **0.62** (43 setups).
  - Fidelity on days a setup really traded: match 94.4%, extra trades 10.7%, Spearman of avg R 0.94, sign agreement 90%.
  - Brand-new setup level and rank: Spearman −0.26 [−0.63, +0.19] vs the first 30 live trades, bias +0.25R
    (+0.19 vs all live). Clean GEN setups: bias −0.04, ρ +0.02 to +0.20 (n = 9, CIs very wide).
    Tuned copies on their tune sessions: ρ −0.55 [−0.78, −0.13], bias +0.29.
  - Mean absolute error vs live: raw replay 0.34R, replay shrunk toward −0.10 0.18R, flat −0.10 0.16R.
    So replay adds nothing to the level estimate yet.
- **Cost / throughput:** 7-14 CPU-minutes and 1.4-3 GB RAM per session for the full universe, almost independent of
  how many setups ride along. Tested with 5-20 per batch. 20-40 sessions take about 3-8 CPU-hours per batch.
  About 50-100 new setups per night is a plausible estimate if batches of 50 fit in RAM, which is untested
  above 20. Run it with the account halt and SHOCK-V off so one setup cannot cut another's session.
- **Gate:**
  - ALIVE check: 0 replay trades in 20+ sessions sends the setup to the rare / shadow lane, not to a seat. Predicted
    days-to-reps (15 active days / 30 trades) from the replay rate sets its queue slot.
  - Tuned copies are replayed on post-tune sessions only.
  - No kill or promote on replay R.

### Stage 4: Shadow from day one (`mcf/execution/shadow.py`, mode `only`; fills B)
- **Measures:** live-time decisions with no orders, no slots, no latch or halt effect. Each shadow day counts as an
  independent trading day for that setup.
- **Predictive value (11-17..12-18):**
  - Same days as live: per-setup avg R Pearson **0.966**, Spearman 0.959, same sign 94% (229 setups).
  - Matched trade correlation 0.973. Bias −0.047R per trade (median −0.027, day-clustered t −10.9), cautious as fill model B intends.
  - The trades live could not take average −0.187 against −0.183 for the trades it took, so there is no selection effect.
  - As a forecaster of the *next* two weeks it is as poor as live itself: Spearman −0.03 vs live −0.02 (88 setups).
    It is a substitute for live, not an oracle.
- **Cost / throughput:** no slots or buying power. The binding cost is job runtime per account. 36 shadow-only lane
  setups run today and the maximum is not measured, so measure it in week 1. Each setup gains 1 day per session.
- `[CHALLENGE-REVISED C7, C8]` **Scoring rule for shadow-only days:** shadow has no −2R latch, burst brake or halt, but
  live under ARENA U2 does. Before a shadow-only day is used anywhere (day t, posterior, D4), re-apply the −2R per-setup
  latch and the burst brake on closed R in entry order, and add +0.047R per trade. Without this, the −0.047 bias alone
  moves day t by about −0.24 at 10 days, and post-latch losers fatten the left tail. The fidelity numbers above are for
  `of_live` mode. `only` mode needs its own **twin test**: run setups `only` in one testing account while they trade
  live in another, and require same-day ρ ≥ 0.9 and a corrected bias within ±0.01 on ≥ 30 setups.
- **Gate (proposed, D1/D4):**
  - At ≥ 10 active days (**at least half of them live** until the shadow-day version of the kill study is measured)
    with day t ≤ −1.5, the setup stays shadow-only and gets no seat (live-only measurement: 21 of 23 right [CI ~73-98%],
    base 75%; 0 of 9 amazing wrongly hit; c_kill study). `[CHALLENGE-REVISED C10]` This never applies to rare / day-gated
    setups, low-rep fast-lane setups, Compass-exempt setups (GY-LIFE) or the 11-20 admissions, matching the
    FOOTRACE-EXIT exemptions.
  - At ≥ 15 days, FOOTRACE-EXIT applies to the pooled record as usual.
  - Shadow days earn **0 credit** toward minimums until D2 is decided.

### Stage 5: Small live (arena seats under ARENA U2 rules)
- **Measures:** the truth. 1R = 0.125% of equity, −2R per-setup stop, slots, costs.
- **Predictive value of early live for later live:**
  - First 30 trades: ρ −0.07 [−0.23, +0.08] (156 setups).
  - First 100 / 200 trades: +0.06 / +0.16. First 8 / 15 sessions: +0.03 / −0.18. Every CI spans 0.
  - Split-half reliability inside one period is about 0.
  - The standard error of avg R is about 0.61/√(active days); the true spread between setups is τ ≈ 0.11R.
- **Cost:** a seat-session. Seat allocation is in section 4.
- **Gate:**
  - The existing rules: FOOTRACE-EXIT (≥ 15 active days, ≥ 30 trades, avg ≤ 0, without-best-day ≤ 0, day t ≤ −1.5) and RETIRE-R3.
  - The path-to-live gate in research/arena_1130/PLAN.md section 5 (contender: ≥ 15 active days, ≥ 60 trades,
    w/o best day > 0, best-day share < 50%, day t ≥ 1.5, …).
  - Nothing new is proposed here except D4.

### Stage 6: Verdict
The labels come from the combined score (section 2) using the rules in section 3. Labels are recomputed nightly and
shown as display only. Every move still follows existing rules (promotion = move, assignments.json regenerated, ledger).

### Summary table
| stage | measured value for live (rank / level) | time per setup | setups per night | gate |
|---|---|---|---|---|
| 0 intake | none | seconds | thousands | complete record + trial count |
| 1 mechanism + red flags | in-family ρ +0.27, AUC 0.69-0.71; new family AUC 0.53-0.56 | < 1 s | unlimited | kill failed-family / losing-parent copies; flag ≥ 2 red flags |
| 2 2-year backtest (2x cost) | shorts ρ +0.47 [+0.24, +0.66], longs −0.04; haircut −0.14 (−0.06 at 2x) | batch (time it) | 100+ (estimate) | kill "really bad"; fast-track shorts > +0.05 |
| 2b 2-year screen | ρ −0.10 [−0.32, +0.13]: none | cheap | thousands | deflate + held-out retest before use |
| 3 Session replay | activity ρ 0.62; new-setup R ρ −0.26 [−0.63, +0.19]; GEN level bias −0.04 | 7-14 CPU-min per session, shared | ~50-100 on 20-40 sessions (estimate) | alive check; post-tune only |
| 4 Shadow | same-day ρ 0.96-0.97, bias −0.047R; future ρ −0.03 (live −0.02) | 1 day per session, no seat | capacity to measure | proposed 10-day day-t move to shadow-only |
| 5 Live | early record ρ ≈ 0 to the future; kill rules 87-92% right | seat-session | 400 slots per account | FOOTRACE-EXIT, RETIRE-R3, path-to-live |

`[CHALLENGE-REVISED C18]` **Costs per stage, measured vs not.** Session replay: measured at 7-14 CPU-min and 1.4-3 GB per
session, batches ≤ 20. 2-year backtest batch time: not measured. Shadow job capacity: not measured. Live: at the
busy-setup mean of −0.13R per trade, a 30-trade seat run costs about −4R of paper R per setup, and every factory seat
displaces an existing setup. That is why factory admissions get a weekly seat budget (D6). Throughput is bounded by
independent days: in 53 sessions, 129 setups reached 15 live active days. A "million setups" factory is limited to a
few hundred live verdicts per quarter unless shadow days earn credit (D2).

---

## 2. One pre-live score (proposal "FPS-1"): expected live avg R, P(viable), interval

**Principle: count days, weight by precision.** The studies give three numbers that settle the weights:
- **Day noise.** The variance of one active day's contribution is σ_d² ≈ 0.61² = 0.372 (SE of avg R = 0.61/√days, day-clustered).
- **True spread between setups.** τ ≈ 0.111R (empirical Bayes, day-clustered). The population mean is −0.127 for avg R and −0.24 without the best day.
  `[CHALLENGE-REVISED C2, C3]` **τ is not pinned down.** The backtest mapping's random-effects fit gives τ = 0.040,
  and live split-half reliability is −0.04 to −0.23 when τ = 0.111 predicts about +0.2-0.33. The honest range is
  **τ ≈ 0.04-0.11**, and every derived number below moves with it (table below). The −0.127 / −0.24 means and τ come
  from **busy setups only** (≥ 30 live trades: 202 of 294). The 92 dropped setups (rare, new, benched) are not
  represented. Rare / low-rep setups get their own prior (rare-lane mean, re-estimated), and the busy-setup ladder is not
  applied to them.

  | τ | prior worth (live active days) | live avg needed for HIGH (base prior) at 15 / 30 / 60 days |
  |---|---|---|
  | 0.111 | 30 | +0.49 / +0.26 / +0.15 |
  | 0.08 | 58 | +0.79 / +0.41 / +0.22 |
  | 0.04 | 232 | +2.5 / +1.26 / +0.64 (unreachable) |

  No label is displayed with a single τ until τ has been re-estimated by epoch on all setups, SE-weighted (build step 1).
- **Prior value in live days.** A prior with residual spread τ_r is worth σ_d²/τ_r² live active days. A flat prior
  (τ_r = 0.111) is worth **about 30 active days**. If the side-aware backtest mapping removes about 28% of the error
  for shorts, as in the leave-one-out test, the prior for a covered short is worth about 40 days. Treat that figure
  as approximate: the 28% is measured against noisy live, not against the true value. `[CHALLENGE-REVISED C2]` With τ in 0.04-0.11 the flat prior is worth 30-230 days; the "40 days" is superseded by the τ table below.

This is why every avg-R early rule fails, and why C3-BAR2's k = 150 trades is about the right size. 150 trades at
about 5-7.5 trades per active day (the median first 30 trades span 4 sessions) is roughly 20-30 days, so C3-BAR2
already gives the prior a weight of about 20-30 days. It just counts trades instead of days.

**FPS-1 formula (all components are existing measurements):**

1. **Prior mean m0:** `[CHALLENGE-REVISED C4, C5, C13]`
   - Short covered by the backtest, and the backtest **not** used to tune or select it: −0.096 + 0.52·bt (the pooled
     random-effects slope, CI 0.13-0.97), **capped at +0.05R**. The side-specific fit (−0.042 + 1.14·bt) is not used for
     the level until it wins again on the next live window, because its slope is unstable and extrapolates (a mined
     bt +0.30 would get +0.30). Tuned or mined shorts use the deflated backtest, or the side/family mean if none exists.
   - The side-aware prior is **display-only** until it holds in two separate live windows. Longs keep today's seat share.
   - Long, or a short not covered: the family-and-side empirical-Bayes mean from live records before the setup's first
     day, time-honest. If the family has no live history: −0.15 for longs, −0.10 for shorts.
   - Copies of a hot parent get **no** uplift from the parent (winner's curse).
2. **Prior variance v0:** τ² = 0.0123. `[CHALLENGE-REVISED C2, C4]` Use the full τ² for covered shorts too, because m0 now
   uses the conservative pooled slope. Range τ = 0.04-0.11 until F11.
3. **Evidence, in days:**
   - Live: x̄_L over d_L active days.
   - Shadow-only days, on days with no live trade for that setup: x̄_S + 0.047 over d_S days, multiplied by a
     credit c_S. c_S is 0 today and proposed at 0.5 to 1.0 under D2.
   - Session replay and the 2-year screen: c = 0 in the mean. Replay is used for activity only.
4. **Posterior:**
   - precision P = 1/v0 + (d_L + c_S·d_S)/0.372
   - mean μ̂ = (m0/v0 + (d_L·x̄_L + c_S·d_S·(x̄_S + 0.047))/0.372) / P
   - sd = 1/√P; 80% interval μ̂ ± 1.28·sd; P(viable) = Φ(μ̂/sd)
5. **Robustness companion:** run the same calculation on avg R without the best day, with prior mean −0.24 (the
   prelive study: −0.24 beats −0.10 by 30% [21%, 38%] in squared error). Report both numbers in every row
   (one-big-day rule, WW-CLUSTER day t).

**How fast labels can move (posterior sd, τ = 0.111):** 0 days 0.111 → 10 days 0.096 → 15 days 0.091 → 30 days 0.079 → 60 days 0.064.
`[CHALLENGE-REVISED C15]` Observed throughput in 53 sessions: 129 setups reached 15 live active days, 26 reached 30,
**none reached 60** (max 48). Every 60-day figure in this blueprint is an extrapolation.

**Mapping to effective-session credit.** This is a proposal. Nothing changes until the owner decides; SRCV1 weight 0 stays meanwhile.
| source | credit proposed | evidence that would justify it | met today? |
|---|---|---|---|
| Live | 1.0 per active day | — | — |
| Shadow-only days (setup not live that day) | 0.5, then up to 1.0 after a second month | (i) same-window per-setup ρ ≥ 0.9 (now 0.966, `of_live` mode); (ii) bias stable and corrected (−0.047, t −10.9); `[CHALLENGE-REVISED C7, C8]` (iii) **twin test** for `only` mode (same-day ρ ≥ 0.9, corrected bias within ±0.01, ≥ 30 setups); (iv) days scored under the −2R latch and burst brake; (v) **parity test** as a sanity check only. Parity alone qualifies nothing: a pure-noise source also "matches" live's −0.02 | (i) (ii) yes; (iii) (iv) not yet; (v) provisional |
| Shadow on days the setup also traded live | 0 (adds trades, not days) | — | — |
| Session replay, setups with live history | 0.2 / 0.35 (existing tiers) | ≥ 95% / ≥ 98% match, ≤ 2% extra, bias within ±0.01 | no (94.2%, 10.6%, +0.023) |
| Session replay, never-live setups | 0 | parity test vs early live on ≥ 30 setups | no (ρ −0.26 vs −0.10, both CIs span 0) |
| 2-year backtest | **no session credit**; it sets the prior centre (m0) for shorts | side mapping keeps LOO error ≤ −20% vs a constant at the monthly re-check, and the shorts ρ CI stays above 0 | yes once (12-18) |
| 2-year screen | 0, not in m0 | deflated pick passes a held-out retest and ρ CI > 0 on ≥ 30 picks | no (ρ −0.10) |

**Why a parity test (D2).** PROT-16's guard asks for "Spearman CI low > 0 and sign-hit CI low > naive" on
predicting later live. Live itself fails that guard over two-week windows (ρ −0.02). Any source held to it earns 0
forever, however faithful it is. A fair test asks whether the source is as good as the live days it replaces. This
changes the evidence standard for PROT-16, so it is the owner's call.

---

## 3. Verdict classes (exact criteria, display labels; moves still follow existing rules)

All thresholds use the FPS-1 posterior on avg R after costs (LR8), plus **live-side guards**, so the prior can speed a
label but never overrule what live shows ("live wins").

| class | criteria | earliest it can be reached |
|---|---|---|
| **AMAZING** | P(μ > +0.10) ≥ 0.5 and P(μ > 0) ≥ 0.9; live avg R w/o best day > +0.05; best-day share < 35%; day t ≥ 2; ≥ 15 active live days | base prior: needs live avg ≈ +0.61 at 15 days, +0.33 at 30, +0.21 at 60. Covered short with bt +0.10 (old m0, superseded by the conservative m0 `[CHALLENGE-REVISED C4]`): +0.20 / +0.14 / +0.12 |
| **HIGH** | P(μ > 0) ≥ 0.8; live w/o best day > 0; best-day share < 50%; day t ≥ 1.5; ≥ 15 active days; `[CHALLENGE-REVISED C14]` ≥ 60 live trades (= path-to-live contender bar) | base: +0.49 at 15 days, +0.26 at 30, +0.15 at 60. Short bt +0.10: +0.06 / +0.05 / +0.04 |
| **VIABLE** | P(μ > 0) ≥ 0.5 **and** live avg R > 0 **and** live w/o best day > 0 (close to C3-BAR2 shrunk > 0) | base: +0.26 at 15 days, +0.13 at 30. Covered short: limited only by the live guards |
| **LOW** | none of the above and not NEEDS-TO-GO. It keeps playing under the foot race | — |
| **NEEDS TO GO** | existing FOOTRACE-EXIT (≥ 15 days, ≥ 30 trades, avg ≤ 0, w/o best ≤ 0, day t ≤ −1.5) or RETIRE-R3. Proposed early stage (D4): ≥ 10 active days and day t ≤ −1.5 → shadow-only (no seat), not the Graveyard | 10 days (proposed) / 15 days (current) |
| **UNPROVEN** | fewer than 8 active days (live + credited shadow): label = pre-live tier only (FAST-TRACK / normal / flagged) | day 0 |

`[CHALLENGE-REVISED C2, C6, C11]` The "earliest" column assumes τ = 0.111; with τ = 0.04-0.08 those averages are 1.6-5x
higher (section 2 table). VIABLE, HIGH and AMAZING are evaluated **only at the Friday review**, not nightly. Nightly
re-checks on hundreds of setups are optional stopping. Next to the labels, show the expected number of wrong labels
(the sum of 1 − P over the labelled setups). The REPS2 SPRT is always-valid, so it stays the only call that may be checked
daily. Labels appear on a factory page and on Decision Desk cards, **never as a new leaderboard column** (owner
REPS2-LANE 11-18).

**Expected accuracy by stage (measured):**
| stage | what the label can say | measured accuracy |
|---|---|---|
| pre-live, new family | flagged / normal | AUC 0.53-0.56 (coin flip) |
| pre-live, known family | top / bottom quarter | top 41% positive (−0.04R) vs bottom −0.19R; base 21% |
| pre-live, FAST-TRACK short | "first in line" `[CHALLENGE-REVISED C1]` | gate as written: 6 of 9 positive live [CI 35-88%], 6 of 9 one family (NM), trade-weighted −0.16R; bt > +0.05 bucket 8 of 12; model-positive 8 of 13 (mostly the same setups); base for shorts 26% |
| pre-live, long with bt > +0.05 | "backtest unreliable" | 1 of 15 positive |
| replay | fires / rare; days-to-reps | activity ρ 0.62 |
| 8 active days | NEEDS TO GO | 87% right (base 75%); 3 of 25 later winners wrongly hit |
| 10 active days | NEEDS TO GO | 91% right; 2 of 21 winners, 0 of 9 amazing wrongly hit |
| 10 days, avg < −0.10 and day t ≤ −2 | NEEDS TO GO (strict) | 92% right; 1 of 21 winners |
| 15 days, any class from avg R | VIABLE / HIGH / AMAZING | 4-class accuracy from early live 0.47-0.56 vs 0.56-0.64 for "always kill"; sign about 70% at 15 days (reliability τ²/(τ²+SE²) = 0.33) |
| about 60 active days | sign | about 80% (extrapolated from τ = 0.111; no setup has 60 live days yet) |
| SPRT WORKS at δ = 0.20 (REPS2 prereg) | AMAZING-size effects only | called 1 of 207 setups through 11-18 (false-call bound ≤ 0.0625) |

**Honest summary.** NEEDS TO GO is reliable at 10 live days. FAST-TRACK shorts are about 2-3x better than the shorts'
base rate before trading, on a small, one-family-heavy sample with a wide CI. VIABLE / HIGH / AMAZING only become trustworthy with long records, unless the prior is strong. The
prior is strong only for covered shorts, and only for this quarter so far.

---

## 4. Rep allocation across many candidates (racing)

Goal: each seat-session should go to the setup whose result changes a decision the most. Days are the unit.

1. **Everyone gets free days.** Every admitted candidate runs in Shadow (`only`) from day one in a testing account
   (D1). Seats add live fidelity; shadow adds days.
2. **Seats by top-two Thompson sampling on the FPS-1 posterior** (outside methods: within 2x of optimal allocation).
   - Nightly, for each candidate, draw μ* from N(μ̂, sd). The setup with the highest draw gets the next seat.
   - The second pick comes from a fresh draw that excludes the first.
   - Repeat until room is used.
   - Effect: FAST-TRACK shorts and uncertain setups near the boundary get seats; setups with a confident low
     posterior rarely do.
3. **Existing constraints stay on top:** `[CHALLENGE-REVISED C12]` the playing-time floor binds *before* Thompson,
   so a "confident low" setup is still seated at least 1 session in 3 until an exit rule removes it (owner 11-03:
   starving setups is failure). FAST-TRACK seats are capped per account (D6), and the nightly dry run reports the
   long/short seat mix, because FAST-TRACK is short-only and would otherwise stack same-direction exposure.
   Whole-session rotation only (playing-time rule); low-rep, rare and new setups always play; never benched more than
   2 sessions in a row; TOP30 `arena_priority` first when room binds;
   family caps (2 CWT14 / 6 GEN); ROT2 only where resource skips exceed 5%. This replaces only the ordering *inside*
   the rotated group of the GY foot race / arena rotation. It is computed in research/reps2/nightly.py (step 5) and
   written to docs/live/footrace.json, the same plumbing used today.
4. **Exits are unchanged except D4.** FOOTRACE-EXIT and RETIRE-R3 at the Friday review. Proposed: 10 days and
   day t ≤ −1.5 means no seat, shadow continues. This is a move, not a kill, but it still touches the rule-26
   early-kill guardrail, so it needs the owner.
5. **Dry run first.** For 2 weeks, compute the Thompson order beside today's order and report which setups would
   have been seated. No change to trading until the owner approves.

---

## 5. What blocks "almost equal to live" today, with fixes

| # | blocker (measured) | fix | owner decision? | files |
|---|---|---|---|---|
| F1 | Days, not trades, limit learning (SE 0.61/√days; prior worth about 30 days) | Shadow every new setup from day one; credit only days with no live trade for that setup | **yes** (D1: REPS2-LANE scope, W3-PSHADOW wording; SRCV1 for any credit) | mcf/execution/shadow.py, research/reps2/fastlane/lane.json, config/account_*.yaml (`shadow_setups_from`) |
| F2 | Source-value test rejects every source because live itself fails it | Parity test in research/src_value/score.py; monthly | **yes** (D2: PROT-16, SRCV1) | research/src_value/score.py, NOTES.md, config/effective_sessions.json (later) |
| F3 | Flat −0.10 prior; side/backtest information unused | FPS-1 prior: display-only column first, rule change later | display: no. Use in C3-BAR2: **yes** (D3: rule 23, PROT-14 guard: back-test on the 12 promotions + 5 graduates) | mcf/analytics/robust.py, mcf/report/primary_candidates.py, mcf/report/footrace.py, research/reps2/nightly.py |
| F4 | Replay match 94.2% < 95% / 98%; extras 10.6%; bias +0.023 | (a) record shortability (ETB / can_short) at every short signal (link to extras ρ +0.44); (b) seed replay with live latch / halt / burst state; (c) re-fetch packs 12-02 and 12-15; (d) record the opening quote for gap families. (a)+(c) give about 96-97%; 98% needs all four | (a)(d): live-code change → backlog, **adversarial review** (rule 27, Testing H live path), outside market hours. (b) replay-side only. (c) housekeeping | mcf/execution (signal logging), journal schema, mcf/replay/livecal.py, mcf/replay/fast.py, session-pack fetch script |
| F5 | GEN screen winner's curse (ρ −0.10) | Log every trial; deflate each pick for the number of tries (Deflated Sharpe); re-test on a held-out period the search never saw before a seat | logging: no. Admission gate change: **yes** (PROT-15: a new route must show yield ≥ the swarms' on later live trades) | mcf/research/generator/screen.py, expect.py, summary.py |
| F6 | Backtest skill for longs ≈ 0; backtest misses 77/202 exit types | Longs: rely on family prior + Shadow days. Coverage: extend the *existing* engine's exit set, or use 2-year replay for those exits. No new simulator (ENG1-A) | engine extension: research only, label by engine | research/bdi/1104/bt_all.py |
| F7 | Tuned copies replay +0.29R too rosy on their tune sessions | Replay and backtest scoring use post-tune sessions only for WB / RQa / ULT copies | no (research scoring rule; workbench RULES.md note) | research/workbench/RULES.md, replay batch driver |
| F8 | Shadow fills B are 0.047R pessimistic (intended 0.02-0.03) | Keep B. Add +0.047 in FPS-1 only. Easing to A is the owner's call (standing shadow rule) | only to change fills | research/shadow/, mcf/research/shadow_calib.py |
| F9 | One live window (about 50 sessions) spanning the 12-02 ARENA change | Re-measure all mappings monthly (first Monday) with epoch tags; never hard-code the long verdict | no | research/src_value/score.py |
| F10 | 12-17 per-setup replay recheck files on no branch | Commit research/replay_cal/1217 outputs | no (housekeeping) | research/replay_cal/ |
| F11 `[CHALLENGE-REVISED]` | τ range 0.04-0.11 and a busy-only universe (202 of 294) drive every threshold | Re-estimate τ by epoch and all priors/mappings on **all** setups with any live trade, SE-weighted; a separate rare-lane prior | no (research) | research/src_value/score.py, research/factory/ |
| F12 `[CHALLENGE-REVISED]` | Backtest in-sample for tuned/mined setups (leakage); design dates unknown | Per-setup `design_date`, `trials`, `tuned_or_mined`; deflated backtest; re-measure only on setups designed before the scoring window | logging: no | mcf/research/generator/, research/workbench/, research/backlog.jsonl fields |
| F13 `[CHALLENGE-REVISED]` | Shadow-only days lack the −2R latch / burst brake; `only` mode fidelity untested | Latch-consistent scoring of shadow days; twin test (`only` in one account, live in another) | scoring: no; twin run in testing accounts: **yes** (D1 scope) | mcf/research/shadow_calib.py, research/shadow/ |

### Build order (quickest wins first)

**Week 1: measurement and display only, no trading effect**
- `[CHALLENGE-REVISED]` **First:** F11 (one τ, all 294 setups SE-weighted, by epoch), F12 (trial / design-date log) and F13
  latch-consistent shadow scoring. The FPS-1 table waits for F11, so it never shows labels built on a single
  unverified τ.
- FPS-1 nightly table: research/factory/fps.py → docs/live/factory.json. Display only, weight 0, with both avg and w/o-best-day versions, conservative m0 (slope 0.52, cap +0.05), thresholds for three τ values. Its own page, not a leaderboard column. Uses existing loaders (mcf/report/c20.py, primary_candidates.py).
- Red-flag and FAST-TRACK tags on new admissions (F3 display).
- Batch Session replay of every pending candidate on the last 20 sessions: activity and alive check (Stage 3); post-tune rule (F7).
- Re-fetch packs 12-02 and 12-15 (F4c); commit the 1217 recheck files (F10).
- GEN trial logging (F5, logging only).
- Time the 2-year backtest batch and the shadow job capacity (Stage 2 and 4 throughput).
- Put D1-D5 on the Decision Desk as cards, each with a chart from these numbers.

**Week 2: owner-gated pieces, if approved**
- D1: shadow-from-day-one for new admissions in the testing accounts.
- D2: parity test added to the monthly src_value run (first run on the 11-17..12-31 window).
- F4a / F4d recording: backlog item, adversarial review, merged outside market hours.
- Thompson order as a **dry run** beside footrace.json (section 4.5).
- Deflated + held-out GEN retest (F5) as a research filter.

**Week 3: first credits, only if the evidence holds**
- If the parity test passes a second window: propose shadow-only-day credit 0.5 (D2) to the owner.
- If the Thompson dry run gives more decisions per seat-session than the current order (decision = a NEEDS TO GO or
  VIABLE+ label reached): propose switching (Friday window).
- F4b replay cascade seeding; re-score replay tiers.
- D3 (FPS-1 prior in C3-BAR2): run the PROT-14 back-test, then propose. `[CHALLENGE-REVISED C17]` The side model must
  also win again out-of-time on the next live window (not only leave-one-out), because it was the best of 8.

---

## 6. Guardrails and approvals this plan touches

| item | where | how the plan touches it | owner approval? |
|---|---|---|---|
| SRCV1 (every non-live source weight 0) | config/effective_sessions.json, CLAUDE.md | FPS-1 is display-only until D2 / D3; credits proposed only | **yes** for any credit |
| PROT-16 (off-live 0 weight; guard = Spearman CI > 0) | docs/PROTECTED.md | D2 proposes a parity guard; ledger needs `protected_ids`, `guard_evidence`, `owner_approval` | **yes** |
| PROT-14 / rule 23 (C3-BAR2, promotion hold) | docs/PROTECTED.md, RESEARCH_RULES 23 | D3 changes the shrink target. The promotion hold is untouched | **yes** (+ PROT-14 back-test) |
| PROT-15 (strict swarm design) | docs/PROTECTED.md | the factory route must show yield ≥ the swarms' on later live trades before replacing them; until then it runs alongside | **yes** to replace |
| PROT-17 (failed families need a mechanism change) | docs/PROTECTED.md | Stage 1 enforces it | no (strengthens) |
| Rule 26 "early-kill verdicts (< 15 active days / 30 trades)" | CLAUDE.md GUARDRAILS | D4 (10-day move to shadow-only) touches it. Evidence: c_kill 91% right, 0 of 9 amazing hit, shadow_seq/c_kill_rules.csv | **yes**, flagged first |
| Rule 26 "replay/2-year 'meets parent' as a pass", "trade counts as reps", "GEN output without a mechanism" | CLAUDE.md | not used; the plan counts days and requires a mechanism | no |
| Rule 26 "live per-setup filters from short samples" | CLAUDE.md | no filters proposed | no |
| W3-PSHADOW / REPS2-LANE (shadow scope) | CLAUDE.md rule 34 | D1 widens shadow-only beyond the rare lane in **testing accounts**; never in Testing H as a Primary shadow | **yes** |
| Playing time / GY foot race / ROT2 | CLAUDE.md | Thompson only reorders within the existing rotation; never benched > 2 in a row; rare always play | dry run no; switch **yes** |
| Shadow fills B | CLAUDE.md effective sessions | unchanged; correction applied in the score only | no (yes only to change fills) |
| ENG1-A (no new simulator, label by engine) | rules 31-32 | existing engines only; F6 extends the existing backtest's exits | no; label by engine |
| Locked block 2024-11-01..2025-02-28 | RESEARCH_RULES | never read at any stage | — |
| Rule 27 adversarial review; setup-freeze | CLAUDE.md | F4a / F4d recording touches the Testing H live path → skeptic review, merged outside 09:30-16:00 ET | review required |
| ARENA (12-01) / path-to-live gate | research/arena_1130/PLAN.md §5 | HIGH = contender bar; unchanged | no |
| `[CHALLENGE-REVISED]` Testing admission (11-19) | CLAUDE.md | Stage 2 KILL = the 11-19 "really bad" test verbatim; the hot-parent flag never blocks a "derived from <parent>" admission; factory seats must not crowd existing setups (D6) | no (restores) / D6 **yes** |
| `[CHALLENGE-REVISED]` REPS2-LANE display ("never a new leaderboard column") | CLAUDE.md rule 34 | FPS-1 and labels on their own page and Decision Desk only | no |
| `[CHALLENGE-REVISED]` FOOTRACE-EXIT / GY-LIFE exemptions | CLAUDE.md rules 24, 28, 29 | D4 exempts rare / day-gated, fast-lane, Compass and 11-20 admissions | part of D4 |
| `[CHALLENGE-REVISED]` Playing time (11-03) | CLAUDE.md | the playing-time floor binds before Thompson; side-mix reported | part of the switch decision |
| Conflict check (11-19) | CLAUDE.md | D1-D4 may conflict with SRCV1 (11-17), C3-BAR2 (11-18), rule 26 (11-18), REPS2-LANE scope (11-18). Each Decision Desk card must name its conflict | ask first |
| Consistency over churn (11-20) | CLAUDE.md | every rule change is staged display → dry run → proposal, with 2+ weeks of clean sample | — |

---

## 7. Caveats

- All mappings come from **one live window** (10-06..12-18, about 50 sessions) that straddles the 11-12 LR8 cost model,
  the 11-17 SPYEXIT / TSZ1 change, the 11-20 foot-race benching and the 12-02 ARENA rulebook (−2R per-setup stop
  everywhere, 1R = 0.125%). The short/long split may partly reflect this quarter's tape.
- Live setups were pre-selected partly on backtests, which narrows the range and dampens ρ.
- `[CHALLENGE-REVISED C3, C5, C6, C19]` Survivorship: the studies use the 202 setups with ≥ 30 live trades out of 294.
  Reaching 30 trades depends on the foot race (leaders seated), on exits and on trigger rarity, so the numbers describe
  busy surviving setups, not brand-new ones. Possible leakage: shorts first live after 11-01 show ρ +0.67 (n 19) vs +0.46
  (n 53), and later designs may carry ideas from the live window. Every hit rate here comes from hand- or swarm-designed
  setups and does not transfer to candidates mined from 10^5-10^6 tries without deflation. Regime: no 2023-24 data
  exists in the 2-year set (it starts 2024-10, locked block excluded). The last 3 months of backtest predict nothing
  (+0.04), so the link looks structural (costs, side, timing) rather than "recent = like live".
- Skeptic review: `CHALLENGE.md` (19 issues; 14 robustness cuts computed from the study CSVs, all reported there).
- The τ_r reduction for covered shorts (0.72·τ²) is taken from a leave-one-out error against noisy live. Treat
  "about 40 days" as an order of magnitude.
- The required live averages in section 3 assume τ = 0.111 and day noise 0.61 from these studies.
- Small samples: 9 clean GEN setups for never-live replay, 88 setups for the shadow parity window, 12 FAST-TRACK-type shorts.
- Configurations tried across the studies: about 160 (bt_vs_live), 64 (prelive), 5×18 estimator cells + 8×15 kill
  cells (shadow_seq), 1 never-live replay design (replay), 0 fitted (outside methods). This blueprint fitted nothing
  new; the section 2 and 3 calculations are arithmetic on those measured constants.

## 8. Outside methods used

- Family empirical-Bayes shrinkage (Jensen-Kelly-Pedersen; Chen-Dim): FPS-1 prior.
- Top-two Thompson sampling / F-race: section 4.
- Deflated Sharpe and trial counting: F5.
- Expected out-of-sample decay on undeflated edges is about 25-45% (McLean-Pontiff, Quantpedia). This is consistent
  with MCF's measured −0.14R haircut.

## 9. Source files

/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/fac1218/work/
- bt_vs_live/RESULTS.md (mapping.json, bt_to_live_mapping_by_side.csv, cv_models.csv)
- replay/RESULTS.md (neverlive_summary.json, per_setup_1217.csv)
- shadow_seq/RESULTS.md (c_kill_rules.csv, b_predict_accuracy.csv)
- prelive/RESULTS.md
- outside_methods/RESULTS.md
- research/reps2/PREREG_SPRT.md and sprt/summary.json (in the shared code checkout)

Educational only, not financial advice.
