Educational only — not financial advice

# KM-05 — Kestrel-M v5 "gross vs cost split of the v0 null": pre-registration (2027-01-02, run 2027-01-02-00 KM)

Written BEFORE any outcome number of this run existed (no R, rank skill, gap, error or cost figure computed; the
v5 dataset was being built in parallel and was not opened). The author read only code (`v3_build_dataset.py`,
`v3_train.py`, `train.py`, `v5_build_dataset.py`, `mcf/costs.py`, `mcf/execution/runner.py`), already-published
results and DISPATCH.md in this folder. Nothing below may be changed after the first score; anything added later
is labelled "post-hoc, not pre-registered", counted, and decides nothing.

**Report only.** Whatever the result, no order, filter, gate, skip rule, floor, size, setup, exit, config or
workflow change follows from this run. **A trade score, a cost forecast or a slip forecast is never a gate,
filter, size or live per-setup filter** (rule 26, STOP2: 0 of 31 filters passed, −58.2R; PROT-01, PROT-04,
PROT-27). A "lift before costs" is a diagnosis, never a pass (PROT-04: costs always in). Nothing here is a
latency, streaming or limit-entry idea (rule 26); `bar_age_min` is not used at all. Prior results that sit next
to this topic and are NOT reopened: shortcost_1127 (0 of 4 cost-skip rules pass), stopfloor_1127 (0 of 18 floors
pass), the log-only spread floor. No per-setup number here is a verdict on a setup.

## 1. Question (plain English)
Kestrel-M v0-v3 tried to rank the trades our setups take and found no usable lift on R after costs (v0, Live:
per-session rank correlation +0.015, day t 0.59; top tenth minus rest +0.003R, t 0.05; 36 sessions, 34,811 lots).
Two things were never tested:
- **Part A.** Is there lift BEFORE costs that the LR8 cost charge then eats? (Train the scorer on before-cost R,
  score it across the whole book, read the same score before and after costs.)
- **Part B.** Can facts known at the decision forecast a lot's friction (its entry slip and its cost in R) any
  better than plain arithmetic on the quote and the stop distance?

## 2. Mechanism and falsifier
**Why there could be hidden lift.** Cost in R is roughly a fixed number of cents divided by the stop distance, so
tight-stop lots carry several times the cost of wide-stop lots (published, Live: 0.38R under 25 bp stops vs 0.05R
at 250+ bp). A model trained on R after costs may spend its capacity on that arithmetic and rank "cheap" over
"good". The stock-state inputs (gap, room in the day's range, participation, tape) may carry real information
about what the price does after the fill that a label with the friction taken out would let the model learn.

**Why there may be none (priors, all Live, paper fills, LR8).** Read inside setups, the v0-v3 scores rank gross R
no better than net R (W1 +0.0183 → +0.0143; v0 re-fit +0.0352 → +0.0231; KM-03 SKEPTIC_STATS §8). Costs are not
why the book loses (`r` −0.139 vs `r_gross` −0.091 window-wide; LR8 is 0.029R more than the tape shows). The
paper fill equals the decision quote on 69.3% of lots, so entry slip is mostly half the spread over the stop
distance.

**Falsifier.** Part A's mechanism is wrong, or too small to see in 36 sessions, if a model trained on gross R does
not rank gross R above zero out of sample, or only as far as the setup mix, the stop / target geometry or the R
unit already do, or sits inside its shuffled-label refits. Part B's is wrong if a fit does not beat the no-fit
arithmetic. **"No lift" / "arithmetic only" are valid results and the expected ones.**

## 3. Data and source labels (never blended)
- **Source: Live only** (paper fills), run 1, the ten journals incl. Graveyard (as data, not a verdict), identical
  signals once: the v3 rows, rebuilt unchanged, plus the v5 outcome / audit columns
  (`research/kestrel/model/v5_build_dataset.py`; dataset `/home/user/kestrel_scratch/live_v5.parquet`, never in
  git). No 2-year, Shadow or replay row. Not a simulator (ENG1-A): no alternative fill, stop or exit is simulated.
- **Date fence:** sessions 2026-10-06..2026-12-24 only (SQL and ET entry date, asserted in the builder). Sessions
  from 2026-12-28 are reserved (KM-09 / 11 / 17 / 19) and never read. Locked block 2024-11-01..2025-02-28 never read.
- **Costs:** `r` = `mcf.costs.cost_r_lr8` with `trades.meta` as `meta` (**costing only**). Entry-time fields only
  from `signals.info` / the `signals` row of the same broker order and bars that closed before entry — **never
  from `trades.meta`**.
- **Rule changes inside the window (printed beside every figure, and every headline split):** ARENA from session
  2026-12-02 (expected 19 OOS sessions before, 17 from; 5% two-sided day-t line at 17 sessions = 2.12); LR8 booked
  from 2026-11-12 (earlier rows re-costed by the model: 6 OOS sessions 11-04..11-11); cost filter 0.15R
  (Testing 1 / 2 from 10-29, every account from ARENA) and PROT-01 (spread ≤ 25% of stop): lots past those lines
  do not exist, so every cost / slip distribution is truncated by the rules; 11-19 target-quote check; 11-20 stop
  rounding; 11-21/23 burst brake.
- **Walk-forward (PLAN.md section 4, v0-v3 folds):** expanding window, 20 training sessions, 1-session purge,
  5-session test blocks (`days` = sorted session dates; for s = 21, 26, …: train = `days[:s−1]`, test =
  `days[s:s+5]`). Expected OOS: 36 sessions 2026-11-04..2026-12-24, 8 folds, about 34,800 lots.

## 4. Labels (exact columns of `live_v5.parquet`; side = +1 long / −1 short)
| name | column | definition | unit |
|---|---|---|---|
| net R (LR8) | `r` | `cost_r_lr8` | fill risk `stop_dist` = \|fill − stop\| |
| gross R from the fill | `r_gross` | side × (exit − fill) / `stop_dist` | fill risk |
| modelled cost | `cost_r` | `r_gross` − `r` (= `cost_lr8_r` + `gross_resid_r`) | fill risk |
| entry slip | `slip_r` | side × (fill − `ref_price`) / `stop_dist`; > 0 = fill worse than the reference | fill risk |
| R from the reference price | `r_ref` | side × (exit − `ref_price`) / `stop_dist` = `r_gross` + `slip_r` | fill risk |
| the same, decision risk | `r_ref_dec`, `slip_r_dec` | the two lines above over `stop_dist_dec` = \|`ref_price` − stop\| | decision risk |
| cost, decision risk | `cost_dec_r` (trainer) | `cost_r` × `stop_dist` / `stop_dist_dec` | decision risk |
| move in ATR | `g_atr` (trainer) | `r_gross` × `stop_atr` (a price-unit outcome; never an input) | daily ATR |

- **Four-way identity (fill-risk units):** `r` = `r_ref` − `slip_r` − `cost_r`. (DISPATCH.md writes
  "`r_gross − slip_r`" for R from the reference price; with `slip_r` signed as above the correct form is
  `r_gross + slip_r`, as the builder asserts.)
- `r_ref` is **not an attainable return** (nobody fills at a bar close about 1.3 minutes old). It separates
  friction from what happens after the fill and is never presented as a return.
- Lots without `ref_price` (expected 3) are left out of every `r_ref` / slip line and counted.
- Exit kind (outcome, descriptive only): the builder's `exit_kind` (stop / target / market / other / mixed) and
  `frac_stop`, `frac_target`, `frac_market`.

## 5. Features, model settings
| set | columns | used by |
|---|---|---|
| **GEOD** (8) geometry + cost at the decision | `stop_pct_dec`, `stop_atr_dec`, `tgt_r_dec`, `log_price_dec`, `spread_bps`, `stop_cost_r`, `mins_from_open`, `side` | control |
| **STATE** (16) stock, market, crowding: no quote, no stop, no cost column | `gap_pct`, `gap_atr`, `atr_pct_prior`, `log_adv`, `ret5d_prior`, `dist_vwap_atr_dec`, `from_open_atr`, `range_pos`, `range_so_far_atr`, `or_pos`, `rvol_so_far`, `spy_vs_open`, `spy_vs_0950`, `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before` | state-only |
| **FULL** (24) | GEOD + STATE, in that order | full |

- Exactly v3's lists (`v3_build_dataset.GEOD`, `.STATE`), decision-time versions only. Asserted in code: no
  fill-built column (`stop_pct`, `stop_atr`, `tgt_r`, `log_price`, `dist_vwap_atr`), no running record, setup id,
  family code, account, symbol, and **no v5 column** (`bid`, `ask`, `quote_*`, `half_spread_dec_r`, `lr8_*`,
  `bar_age_min`, …) is a model input. Missing values go to the tree learner as they are.
- **Feature bars are cut at the FILL, not at the decision** (`v3_build_dataset.py`: the last 5-minute bar that
  ended at or before `entry_time`; the crowding counts also order lots by `entry_time`). That is point-in-time
  for labels that start at the fill (`r_gross`, `r`, `cost_r`). For labels that start at the decision
  (`slip_r_dec`, `r_ref`, `r_ref_dec`) a bar that closed between the signal row and the fill can hold part of
  the label (the reference-price-to-fill drift). **Clean lots** = lots with `feat_bar_end` ≤ `sig_ts` (or no
  feature bar). The share of clean lots is printed before any Part B score; every Part B and `r_ref` line is
  shown on all lots and on clean lots only (same fold models, no refit), and Part B's verdict needs the clean
  read (section 8). The builder is not changed for this.
- STATE is not free of the side or of the system's own state: the VWAP / from-open / SPY columns are signed by
  side, and the three `*_before` counts and `mins_from_open` depend on which lots exist (the −2R per-setup latch,
  the −20R halt and the burst brake remove later lots after losses; from ARENA the latch is on everywhere).
  These are known before entry, so they are not look-ahead, but they are not "stock state": see the block
  checks in section 10.4 and the PASS condition in section 8.
- `stop_cost_r` is exact arithmetic of the old flat cost settings, missing on about 48.6% of OOS lots and capped
  at 0.15R; it stays in GEOD because v3's control had it. A check line recomputes it as
  (2 × ($0.01 + 1 bp × `ref_price`) + $0.02) / `stop_dist_dec` and prints coverage and the largest difference:
  "true by construction", never a result.
- **Model:** `HistGradientBoostingRegressor`, PLAN.md section 8, untuned: learning_rate 0.05, max_iter 200,
  max_leaf_nodes 15, min_samples_leaf 200, l2_regularization 1.0, early_stopping False, random_state 0; no
  categorical input. **Part A:** default squared-error loss; training target clipped to [−3, +3]. **Part B:**
  the same settings with `loss="absolute_error"` (fixed here because Part B's skill is measured in absolute
  error; one choice, no alternative tried); training target clipped to [−1, +1] before the baseline is taken off.
  All scoring uses the true, unclipped label.

## 6. Configurations (counted): 7 fits + 3 nulls (30 refits each) + 5 no-fit baselines = 15 (8 folds: 56 + 720 = 776 model fits)
| id | part | what | role |
|---|---|---|---|
| **G1** | A | FULL, target clip(`r_gross`) | **primary** |
| **G2** | A | STATE, target clip(`r_gross`) | **primary** (the mechanism's cleanest form: no quote / stop / cost column) |
| G3 | A | GEOD, target clip(`r_gross`) | required control: geometry + cost |
| N1 | A | FULL, target clip(`r`) | reference: the same model trained on net R (label effect = G1 − N1) |
| R1 | A | FULL, target clip(`r_ref`) | diagnostic: the label with the entry slip put back; decides nothing |
| **S1** | B | FULL, target clip(`slip_r_dec`) − `quote_slip_dec_r`; forecast = `quote_slip_dec_r` + prediction | **primary** |
| C1 | B | FULL, target clip(`cost_dec_r`) − BA; forecast = BA + prediction | diagnostic (skill above BA is an exit-kind forecast by construction); decides nothing |
| NG1 | A | G1 with the target permuted over the WHOLE training window, 30 refits, `default_rng(7000 + i).permutation` of the fold's target in dataset row order | null for G1 |
| NG2 | A | G2 with the same 30 permuted targets as NG1 | null for G2 |
| NS1 | B | S1 with its target permuted the same way, seeds 8000 + i | null for S1 |
| B0 | A | random scores, 20 seeds `default_rng(5000 + i).random(N)` over OOS lots sorted by `lot_id` | reference |
| BM | A, B | setup training mean: m = n/(n+20) × (setup's value over its TRAINING lots of the fold) + 20/(n+20) × (value over all training lots); value = mean of clip(`r_gross`) in Part A, median of the clipped target in Part B; unseen setup → the all-rows value | no-fit baseline (setup mix) |
| BA | A, B | LR8 arithmetic known at the decision: BA = `lr8_entry_dec_r` + fee + π_stop × `lr8_stop_if_hit_dec_r` + π_mkt × `lr8_market_if_flat_dec_r` + π_tgt × g_tgt. fee = (SEC rate × `ref_price` / 1e6 + TAF per share + 2 × CAT per share) / `stop_dist_dec`, rates from config on the lot's date (expected 20.60, 0.000195, 0.00005); π_k = training-fold share-weighted mean of `frac_k`; g_tgt = training-fold median of `lr8_target_r` × `stop_dist` / `stop_dist_dec` over lots with `frac_target` = 1 | Part B: the cost baseline. Part A: −BA read as a "cheapest first" score |
| BH | B | half the quoted spread over the stop distance: `half_spread_dec_r` | no-fit slip baseline 1 |
| BQ | B | quote cross: `quote_slip_dec_r` = side × (ask for a long, bid for a short − `ref_price`) / `stop_dist_dec` | no-fit slip baseline 2 (everything the decision quote already tells) |

No other fit, label, feature set, loss, clip, shrink weight, decile rule or bar is tried. No within-session
shuffle is used as a null. v0-v3 are cited frozen, never re-fitted as new results. If `quote_missing` = 1 on more
than 5% of OOS lots, S1 is run once against BH instead of BQ (target and forecast use `half_spread_dec_r`; lots
without it use `spread_bps` / (200 × `stop_pct_dec`)), the swap is stated first, and Part B cannot be better
than PROMISING. At or under 5%, lots without a quote are left out of every S1 / BQ line (training and scoring)
and counted. The contingent BH run replaces S1-against-BQ (it is not a 16th configuration); if it is used, the
BQ version is not run at all.

## 7. Measures (OOS only; the session is the error unit)
A session counts with ≥ 20 scored lots carrying the label. Day t = mean / (sd(ddof 1) / √n) over sessions;
p one-sided from the t distribution, n − 1 df. Every measure is also given before / from ARENA.
- **RHO(score, label):** per session, Spearman rank correlation (mid-ranks; 0 when the score is constant) over all
  of the session's lots. Mean, day t, share of sessions > 0, mean w/o the best 1 / 2 sessions.
- **GAP(score, label):** per session with n lots, top = the k = floor(n / 10 + 0.5) lots with the highest score
  (ties broken by the key `default_rng(6000).random(N)` given to OOS lots sorted by `lot_id`, never by an
  outcome); gap = mean label of top − mean label of the rest. Mean, day t, mean w/o the best session and w/o the
  top 2, the best session's share of the summed gap. The same top / rest groups are used for every label.
- **Beside every R gap:** the win-rate gap (label > 0), RHO against \|label\|, RHO and GAP against `g_atr` (price
  units: a wide stop shrinks R, so rank skill on R can be the unit, V3_RESULTS).
- **For the top tenth and the rest** (on `r_gross` and on `r`): lots, sessions, avg R, avg R w/o best day, avg R
  w/o top 2 days, best-day share, day-clustered t (`mcf/analytics/robust.py` forms).
- **"Cost eats it" test (same score, same groups):** per session D_rho = RHO(s, `r_gross`) − RHO(s, `r`) and
  D_gap = GAP(s, `r_gross`) − GAP(s, `r`) (= the top tenth's mean `cost_r` minus the rest's). Mean and paired day
  t. D_gap > 0 means the score's best tenth pays more cost than the rest. The same pair on `r_ref` vs `r_gross`
  gives the slip step. **Trap, fixed in advance:** cost varies little from session to session (published: sd
  0.045R inside a cell against 0.71R for net R), so a tiny D_gap can carry a very large paired t. The t alone
  never earns the "costs eat it" label: D_gap must also be at least **+0.03R per lot** (section 8).
- **Paired comparisons (per-session difference, paired day t):** G1 − G3, G2 − G3, G1 − BM, G2 − BM, G1 − N1 on
  RHO and GAP against `r_gross` and against `r`.
- **Nulls:** mean RHO and mean GAP of each of the 30 refits: mean, sd, range, rank of the real fit among them.
  **Minimum detectable effect, printed first:** (t(0.975, n−1) + t(0.80, n−1)) × the median over the 30 null
  refits of sd(session values) / √n, for RHO and GAP.
  **Stated now, from published v0 session-level figures (Live, 36 sessions, net R, the same across-the-book
  measures):** RHO +0.015 at day t 0.59 → standard error about 0.025 (session sd about 0.15); GAP +0.003R at
  t 0.05 → standard error about 0.06R (session sd about 0.36R). So, at 36 sessions, 5% two-sided and 80% power
  (multiplier 2.03 + 0.85 = 2.88): **rank skill under about 0.07 and a top-tenth gap under about 0.17R are not
  reliably detectable**; in one ARENA half (17 sessions, multiplier 2.98, errors × 1.46) about 0.11 and 0.26R.
  (The "about 0.035" quoted in DISPATCH.md is the INSIDE-setup measure of v3, standard error 0.013; it does not
  apply to the across-the-book RHO used here.) Consequence, accepted in advance: a true gap of exactly +0.10R
  clears "day t ≥ 2.0" well under half the time, so legs 4 and 5 are under-powered and failing them reads "R
  not shown at this sample size", never "no R". A primary that fails leg 1 with an MDE above 0.05 is reported
  as "no lift detectable at this sample size", with the 95% range of the mean beside it.
- **Part B, forecast f of target y, against baseline b:** per session AE(f) = mean \|y − f\|; skill = AE(b) − AE(f);
  mean, paired day t, relative skill = mean skill / mean AE(b) (both means over sessions). Rank: RHO(f, y) and its paired difference to
  RHO(b, y); and RHO(prediction, y − b), the rank skill on **the part the arithmetic does not give**.
  A ladder table shows AE and RHO for BM, BH, BQ, S1 (slip) and BM, BA, "BA given the realised exit kind"
  (`lr8_entry_dec_r` + fee + Σ `frac_k` × charge; uses the outcome, labelled so), C1 (cost), with the pooled
  share of squared error each rung removes. C1's prediction is also ranked against `frac_stop`.

## 8. Primaries, bars, verdicts
**Holm family = 3 one-sided p values:** P-G1 and P-G2 = mean RHO(score, `r_gross`) > 0; P-S1 = mean AE skill of
S1 over BQ > 0. A primary holds when its day t ≥ 2.0 AND its Holm-adjusted p ≤ 0.05 (36 sessions: smallest p
needs t ≥ 2.22, the second t ≥ 2.03, the third t ≥ 2.0). **R bar for a gap: +0.10R per lot** (PLAN.md section 7).

**Part A legs, for a primary M in {G1, G2}:**
1. Ranks gross R: P-M holds.
2. Not noise or setup mix: mean RHO above all 30 refits of its null, and RHO(M) − RHO(BM) on `r_gross` > 0 with
   paired t ≥ 1.5.
3. Not geometry or the R unit: RHO(M, `g_atr`) > 0 with day t ≥ 2.0, win-rate gap on gross (mean over sessions)
   > 0; and for G1 also G1 − G3 on RHO(`r_gross`) > 0 with paired t ≥ 2.0. (The two units err in opposite
   directions in a losing book: R favours wide stops, ATR units favour tight stops; both must be positive.)
   G2 has no geometry column but its inputs can stand in for stop width (ATR %, range so far, ADV): a G2 result
   without G1 − G3 > 0 (paired t ≥ 1.5) carries the label "not shown to add to geometry" and cannot be a PASS.
4. Reaches R before costs: GAP(M, `r_gross`) ≥ +0.10R, day t ≥ 2.0, still > 0 w/o the best session.
5. Survives costs: RHO(M, `r`) > 0 with day t ≥ 2.0 and GAP(M, `r`) ≥ +0.10R, day t ≥ 2.0, > 0 w/o the best session.

| Part A verdict | definition (the better of G1 / G2 by day t on leg 1; both always shown) |
|---|---|
| **PASS (report signal)** | legs 1-5, AND GAP on `r` > 0 w/o the top 2 sessions, > 0 in both ARENA halves, best-session share < 50%, AND RHO(`r`) > 0 with twins collapsed and with Graveyard-journal lots dropped, AND RHO(`r_gross`) still > 0 with the order / latch block permuted (section 10.4), AND for G2 the G1 − G3 line of leg 3. Means only: a report column, and a proposed REGISTRY row for one frozen forward re-score. |
| **PROMISING (lift before costs)** | legs 1-3 hold, PASS does not. Exactly one sub-label: **"costs eat it"** when leg 4 holds, leg 5 fails, and D_gap ≥ +0.03R per lot with paired t ≥ 2.0; **"holds after costs, not robust"** when legs 4 and 5 both hold but a PASS extra fails (the failing extra is named); otherwise "rank only, R not shown at this sample size". If RHO(`r_gross`) is ≤ 0 with the order / latch block permuted, the words "order / latch dependent" are added. |
| **FAIL (mechanical)** | leg 1 holds, leg 2 or 3 fails: gross R is rankable only as far as setup mix, geometry or the R unit. |
| **FAIL** | leg 1 holds for neither: the null is there before costs too. |

The verdict is read on the better of G1 / G2 by day t on leg 1 (a fixed rule, no choice); the other primary's
own legs and the verdict it would have had are printed beside it and cannot replace it.

**Part B legs (S1):** (1) P-S1 holds; (2) relative AE skill over BQ ≥ 10% ("well"); (3) AE skill above all 30
NS1 refits; (4) S1 also beats BH and BM (AE skill > 0, paired t ≥ 2.0); (5) RHO(prediction, y − BQ) > 0 with day
t ≥ 2.0; (6) the means of legs 1 and 5 are > 0 in both ARENA halves and with twins collapsed; (7) **no
look-ahead:** on clean lots only (section 5; sessions with ≥ 20 clean lots, at least 30 such sessions) the AE
skill over BQ is > 0 with paired day t ≥ 2.0 and leg 5's mean is > 0.

| Part B verdict | definition |
|---|---|
| **PASS** | legs 1-7: decision-time facts forecast entry slip beyond what the quote already tells. |
| **PROMISING** | legs 1, 3, 5, 7 hold but 2, 4 or 6 fails (real but small, or not stable). |
| **FAIL (look-ahead)** | leg 1 holds, leg 7 fails (also when fewer than 30 sessions have 20 clean lots): the skill cannot be told from bars that closed after the decision. |
| **FAIL (noise)** | legs 1 and 7 hold, leg 3 or 5 fails: not above the shuffled refits, or no rank skill on the part the quote does not give. |
| **FAIL (arithmetic)** | leg 1 fails: the no-fit quote arithmetic is as good as the fit. The ladder still says how much BH and BQ explain. |

Order of reading: leg 1 first, then 7, then 3 and 5, then 2, 4, 6; every S1 outcome lands in exactly one row.
**Known in advance about P-S1:** the paper fill equals the decision quote on about 69% of lots, so y − BQ is
exactly zero on most lots and its conditional median is zero almost everywhere. An absolute-error fit can then
gain only where a fill away from the quote is the likelier case; FAIL (arithmetic) is the expected result and
means "the typical slip is the quote", not "nothing in the tail". The tail is read by leg 5 and by the
squared-error line of section 10.7 (secondary). What S1 measures is the paper broker's fill against a quote
snapshot a few seconds old: it says nothing about real-money slip.

C1 earns no verdict. Cost R is reported as: how much the decision-time arithmetic (BA) explains, how much the
exit kind adds, what is left.

**INFRA (no verdict; fix and re-run, nothing re-registered)** if any holds: rows ≠ 47,822 ± 0.5% or sessions ≠ 57
or OOS sessions ≠ 36; `r_gross` mean outside −0.091 ± 0.002 or `slip_r` median outside +0.037 ± 0.003 (v3
BUILD_CHECKS parity, window-wide); the identity `r` = `r_ref` − `slip_r` − `cost_r` off by more than 1e-9 on
any lot with a reference price; `ref_price` missing on > 0.1% of lots; fewer than 34,000 OOS lots, 30 counted
OOS sessions or 15 sessions in an ARENA half; a null with fewer than 30 refits; any feature bar ending after its
entry; any banned column in a feature list; any journal row, signal or bar dated on / after 2026-12-28 or
inside 2024-11-01..2025-02-28 in the dataset or the bar cache read (the run is then VOID, rebuilt from scratch
and the breach is reported); a fit count other than 56 + 720; `feat_bar_end` or `sig_ts` missing on more than
1% of lots (the clean-lot split cannot be made). The dataset checks are run and written to BUILD_CHECKS.md
BEFORE the first fit. If an INFRA fault is found after a score was printed, the earlier scores stay in NOTES.md
marked "void (INFRA)", and the re-run changes nothing in this file.

G3, N1, R1, C1 and the baselines cannot earn a verdict; a diagnostic that looks better than a primary is
post-hoc material for a new REGISTRY row. No re-windowing or changed bar to cross a line.

**What each outcome means for v6 (report only in every case):**
- A PASS → v6 keeps the before-cost label; one frozen forward re-score is proposed (new row, sessions from 12-28).
- A PROMISING "costs eat it" → v6 = before-cost score with an explicit friction term from Part B, still a report
  column. It is NOT a case for a cost skip, floor or stop-width rule (guardrail: shortcost_1127 0 of 4,
  stopfloor_1127 0 of 18; ask the owner first).
- A FAIL (mechanical) → the before-cost differences sit between setups or in stop shape; lot-level scoring on these
  24 inputs is closed, setup-level cost work stays with Explorer A81.
- A FAIL → stop varying the label on these inputs; v6 needs new information (KM-12 post-fill label, KM-22 names
  in play, lane H), not cost accounting.
- B PASS → the slip forecast becomes the friction term / an input for v6. B FAIL (arithmetic) → use the no-fit
  quote arithmetic as the friction term; no model needed.

## 9. Descriptive decomposition (no fit, no selection from it)
For the 36 OOS sessions, and again for all 57 sessions (parity with the published −0.139 / −0.091): lots,
sessions and the lot average of `r_ref`, `slip_r`, `r_gross`, `cost_r`, `r` (identity checked), with `cost_r`
split into `lr8_entry_r`, `lr8_stop_r`, `lr8_market_r`, `lr8_target_r`, fees, `lr8_recon_r`, `gross_resid_r`.
Each of the five averages carries: day-clustered t, avg w/o best day, avg w/o top 2 days, best-day share.
Groups (fixed now, by counts only): all; side; entry hour bucket by `mins_from_open` [0, 60), [60, 120),
[120, 210), [210, 300), [300, 390]; the 12 families with the most OOS lots + "other"; account group
(Graveyard journal / Setup Generator / the rest); `exit_kind` (conditions on the outcome, labelled so); sessions
before / from ARENA; before / from the LR8 booking date 2026-11-12; and every group × ARENA half. A group's day t
uses its per-session means over sessions with ≥ 5 of its lots. No group from this table is carried into a fit,
a rule or a proposal; a pooled cut is a setup mix (KQ-01), so the within-(setup, session) difference is shown
beside the side and hour rows.

## 10. Secondary lines and skeptic checks (pre-listed; none can upgrade a verdict)
1. Every Part A score read on `r_ref`, `r_ref_dec` and `g_atr`; R1 read on `r_gross` and `r`.
2. Inside-setup line for G1, G2, G3 (v3's cells: ≥ 5 lots, P-RHO raw and order-neutral), with the KM-03
   cautions (shared tape, −2R latch); secondary only.
3. Robustness: twins collapsed (one lot per `twin_key`, smallest md5 of `lot_id`); Graveyard-journal lots
   dropped; Setup Generator lots alone; longs / shorts; multi-part exits dropped; split-repaired lots dropped;
   early-close sessions 11-27 and 12-24 dropped; the 6 re-costed OOS sessions dropped.
4. Leak: for G1, G2 and S1 separately, each of the model's own inputs permuted within session on OOS rows
   (`default_rng(0)`, one permutation per input, inputs in list order) and re-scored with the fold models; any
   input moving the primary measure (mean RHO on `r_gross`; for S1 the mean AE skill) by more than 0.01 (S1:
   by more than a quarter of the skill) is examined and named. Three blocks are permuted jointly the same way
   (one row permutation per block, `default_rng(1)`, `default_rng(2)`, `default_rng(3)`): **order / latch
   block** = `mins_from_open`, `day_lots_before`, `setup_lots_today_before`, `sym_lots_today_before`; **tape
   block** = `spy_vs_open`, `spy_vs_0950` (V3_RESULTS point 4: lots of one session share one tape);
   **geometry block** (G1, S1 only) = the 8 GEOD columns. The order / latch block feeds the PASS condition
   of section 8; the other two are descriptive. No refit is made without a column (that would be a new
   configuration). RHO of each score with `slip_r` and `cost_r`.
5. Lot-level and symbol-day t shown beside the day t, labelled as overstated.
6. Upper bound that uses the future: GAP of a score equal to the label itself.
7. Part B in squared error (no new fit): per session MSE(BQ) − MSE(S1 forecast) on the true target, mean, paired
   day t, share of pooled squared error removed; on all lots and on clean lots. Reads the tail that the
   absolute-error primary cannot; decides nothing.
8. Every `r_ref` / `r_ref_dec` / slip-step line of item 1 and R1 on clean lots only (section 5), beside the
   all-lots line; where the two differ in sign the all-lots line is labelled "post-decision bar".
9. Twins in Part B: twin lots share one quote and nearly one fill, so S1's AE skill is also shown with one lot
   per `twin_key` per fold in the SCORING rows (training unchanged); this is leg 6's twins-collapsed read.

## 11. Limits (stated in advance)
36 OOS sessions, one market stretch, ARENA mid-window. Paper fills: real-money slip and cost are unknowable here.
Lots are a selected sample, truncated by the spread rule and the cost filter. LR8 cost holds the exit kind, so
"forecasting cost" is partly forecasting stop-outs. The reference price is a stale bar close. A before-cost
result can never count as a pass for anything (PROT-04). Power: see the minimum detectable effect in section 7
(rank skill about 0.07, gap about 0.17R): this run can find a large lift and cannot rule out a small one. The
feature bars are cut at the fill, so decision-started labels have a look-ahead on the lots whose last feature
bar closed after the signal row (section 5). Later lots of a setup exist only while its closed R is above −2R
(everywhere from ARENA), so the crowding counts carry the session's earlier results.

## 12. Files
`research/kestrel/model/`: `PLAN_V5.md`, `v5_build_dataset.py`, `v5_train.py`, `v5_results.json`,
`V5_RESULTS.md`. Run folder: DISPATCH.md, this file, BUILD_CHECKS.md, analyst and skeptic files, NOTES.md.
v0-v4 files are never edited. Data stays in `/home/user/kestrel_scratch/`.

## 13. Review changes (adversarial pre-registration review, 2027-01-02, before any score; no outcome data opened)
The reviewer read this file, PLAN_V5.md, DISPATCH.md, code (`v3_build_dataset.py`, `v5_build_dataset.py`,
`v3_train.py`, `runner.py`) and published v0 / v3 results only. Changes made, all tightening or clarifying; the
configuration count stays **15** (7 fits, 3 nulls, 5 no-fit baselines; 776 model fits), the Holm family stays 3.
1. **Look-ahead in Part B and `r_ref` (new leg 7, "clean lots").** Feature bars are cut at the fill, not the
   decision, so a bar closing between the signal row and the fill can hold part of a decision-started label.
   S1 now needs its skill on lots with `feat_bar_end` ≤ `sig_ts`; new verdict row FAIL (look-ahead); `r_ref`
   lines shown on clean lots too (sections 5, 8, 10.8).
2. **Part B verdict table had a hole** (leg 1 holds, leg 3 or 5 fails): now FAIL (noise); reading order fixed.
3. **"Costs eat it" was nearly automatic**: D_gap has a tiny session sd, so paired t ≥ 2.0 alone is met by almost
   any score tied to stop width. Now also D_gap ≥ +0.03R per lot (sections 7, 8).
4. **Part A PROMISING had no label for "legs 1-5 hold, a PASS extra fails"**: added "holds after costs, not
   robust"; the better-of-two rule is stated as fixed, the other primary cannot replace it.
5. **Latch / entry order and shared tape**: order / latch, tape and geometry blocks permuted jointly (no refit);
   a PASS needs rank skill on gross R to survive the order / latch block; STATE described honestly as holding
   side-signed and system-state columns (sections 5, 8, 10.4).
6. **G2 had no geometry hurdle**: a G2 result without G1 − G3 > 0 (paired t ≥ 1.5) is labelled and cannot PASS.
7. **Power stated from published v0 session errors**: MDE about 0.07 rank skill and 0.17R gap at 36 sessions
   (0.11 / 0.26R in one ARENA half); the earlier "about 0.035" was the inside-setup measure. Legs 4-5 are
   under-powered by design and a miss reads "not shown" (section 7).
8. **P-S1 tautology / loss trap stated**: about 69% of targets are exactly zero beyond the quote, so an
   absolute-error fit is expected to FAIL (arithmetic); squared-error read added as a secondary with no new fit
   (sections 8, 10.7). S1 is a statement about paper fills only.
9. **Ambiguities closed**: lots without a quote; the contingent BH run is a replacement, not a 16th
   configuration; which model and measure the input permutations use; "win-rate gap" = mean over sessions;
   twins-collapsed rule for Part B scoring rows.
10. **INFRA widened**: date-fence breach = VOID and rebuilt; fit count 56 + 720; `feat_bar_end` / `sig_ts`
    coverage; build checks before the first fit; scores printed before an INFRA fault are kept, marked void.
Not changed: labels, feature lists, model settings, folds, primaries, the +0.10R bar, the day-t 2.0 bar.
