# Today's tools against live, on the FASTVAL baseline (24 setups)

*Educational only — not financial advice. Research only. Every number below comes from `score_method.py` / `diag.py`
in this folder (scripts in `scripts/`), R after LR8 costs on each source's own fills. No new engine was built. Source
names per docs/GLOSSARY.md. Configurations scored: Session replay 1 run × 3 splits × 2 scopes, Shadow 1 × 3 × 2,
2-year backtest 3 variants × 3 splits; all reported.*

## Sources measured
| source | what was scored | sessions | speed (this machine) |
|---|---|---|---|
| **Session replay** (calibrated livecal params_v2, as-traded, full live universe ~4,800 symbols, LR8 on replay fills) | the weekly as-live run already on disk (`scratchpad/rruns/aslive`), 9 accounts (no Graveyard), 207 account-sessions | 23 (11-17..12-17, 12-02 / 12-15 partial) | median **1,047 s per account-session** (19 setups), fit ≈ 643 s + 27 s × setups; 5-setup run 377 s; ~3 GB RAM per process |
| **Shadow** (run 3, mode of_live, fills B) | journal run 3 of all 10 accounts | 24 (11-17..12-21) | forward only: 1 session per calendar session (no history) |
| **2-year backtest** (factory 12-18 rerun, `research/factory_1218/bt_vs_live/bt_per_setup.csv`, dates ≤ 10-05) | per-setup avg R only (no trades in the live window) vs whole live record | n/a (different window) | 125 setups overnight; not timed here |
| bench10 1-minute engine | **not available**: its cache `data/cache_hist/1Min` is absent here | – | – |
| never-live replay (factory 12-18) | covers only 4 baseline setups → not scored; its study result is quoted below | – | – |

## Viability-bar table
| source | split / scope | live lots | pred lots | match B1 | extra B1 | R bias B2 [95% CI] | setup Pearson B3 | Spearman | sign agree B3 | level bias | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| Session replay | calibration / all | 3,439 | 3,772 | 90.2% | 19.5% | +0.030 [+0.022, +0.038] | 0.92 | 0.74 | 69% (16) | +0.034 | ✗ | ✗ | ✗ | ✗ |
| Session replay | calibration / clean | 1,341 | 1,431 | 91.7% | 15.0% | +0.034 [+0.017, +0.051] | 0.93 | 0.90 | 93% (15) | +0.017 | ✗ | ✗ | **✓** | ✗ |
| Session replay | hold-out / all | 1,284 | 1,335 | 93.2% | 10.7% | +0.036 [+0.021, +0.050] | 0.99 | 0.98 | 88% (8) | +0.076 | ✗ | ✗ | ✗ (sign) | ✗ |
| Session replay | hold-out / clean | 596 | 598 | 94.1% | 6.2% | +0.036 [+0.012, +0.059] | 0.93 | 0.83 | 88% (8) | +0.084 | ✗ | ✗ | ✗ (sign) | ✗ |
| Session replay | all 24 / all | 4,723 | 5,107 | 91.0% | 17.1% | +0.031 [+0.024, +0.038] | 0.96 | 0.87 | 75% (24) | +0.048 | ✗ | ✗ | ✗ | ✗ |
| Session replay | all 24 / clean | 1,937 | 2,029 | 92.5% | 12.3% | +0.035 [+0.023, +0.047] | 0.93 | 0.88 | 91% (23) | +0.041 | ✗ | ✗ | **✓** | ✗ |
| Shadow | calibration / all | 3,707 | 5,080 | 93.2% | 43.8% | −0.045 [−0.071, −0.020] | 0.96 | 0.91 | 100% (16) | −0.046 | ✗ | ✗ | **✓** | ✗ (forward) |
| Shadow | calibration / clean | 1,537 | 1,536 | 92.1% | 7.9% | −0.061 [−0.077, −0.045] | 0.99 | 0.98 | 93% (15) | −0.062 | ✗ | ✗ | **✓** | ✗ |
| Shadow | hold-out / all | 1,431 | 1,667 | 93.8% | 22.7% | −0.030 [−0.070, +0.009] | 0.99 | 0.95 | 75% (8) | −0.038 | ✗ | ✗ | ✗ (sign) | ✗ |
| Shadow | hold-out / clean | 650 | 650 | 95.4% | 4.6% | −0.058 [−0.093, −0.022] | 0.92 | 0.90 | 75% (8) | −0.057 | ✗ | ✗ | ✗ (sign) | ✗ |
| Shadow | all 24 / all | 5,138 | 6,747 | 93.4% | 38.0% | −0.041 [−0.070, −0.012] | 0.97 | 0.95 | 92% (24) | −0.043 | ✗ | ✗ | **✓** | ✗ |
| 2-year backtest (avg R) | all 24 (19 covered) | whole live | – | – | – | level +0.061 | **−0.06** | 0.11 | 63% | +0.061 | – | – | ✗ | (fast) |
| 2-year backtest (2× costs) | all 24 (19 covered) | whole live | – | – | – | level −0.024 | 0.02 | 0.24 | 63% | −0.024 | – | – | ✗ | (fast) |

Hold-out sign misses are setups whose live avg R sits within ±0.02R of zero (one setup of 8 = 12.5 points); the
hold-out has 8 setups, so B3 sign has a coarse grain there.

**Reading.** Nothing passes B1 or B2 today. Session replay is the closest fast tool: about 91-94% of live lots found,
10-20% extra, and **optimistic by +0.03R per matched lot** (CI excludes 0); its per-setup avg R tracks live on the
same sessions (Pearson 0.92-0.99), so B3 is passed on the clean scope. Shadow is the most faithful on which trades and
on ranking (Pearson 0.96-0.99) and is pessimistic by design (−0.04..−0.06R, fills B), but it is forward-only, so it
gives no speed. The 2-year backtest has no skill on these 24 (Pearson −0.06): it predicts a different window, which
even live cannot do (see the ceiling below).

## Where the mismatches come from (Session replay, calibration setups, share of live lots; `tools/mismatch_causes_calibration.json`)

| # | source | missing (live had, replay not) | extra (replay had, live not) | size |
|---|---|---|---|---|
| **1** | **ARENA account book** (−2R setup latch incl. open marks, −20R halt, slots / caps / burst) | 48 lots (1.4%) | 229 lots (6.7%; latch/halt alone 214 = 6.2%, avg +0.046R) | **8.1% of live lots**; the extras' R is +5.5R net: the latch also cuts later winners |
| **2** | **Timing / which bar** (same setup + symbol + session, signal on another bar; live submitted but filled another lot / not filled; one side never signalled = poll timing / bar arrival / universe) | 156 other bar + 40 entered-other-lot + 46 never signalled = 242 (7.0%) | 118 other bar + 104 live submitted-no-fill + 57 live never signalled = 279 (8.1%) | **15.2% of live lots** (largest in count; R −74R, mostly losers on both sides) |
| **3** | **Shortability (ETB / split-tape gate)** | 31 (0.9%) | 121 (3.5%) | **4.4% of live lots**, R −12.5R |
| 4 | spread / quote at decision | 15 (0.4%) | 38 (1.1%) | 1.5%, R +15.6R (skipped live, winners in replay) |

**The +0.030R per-lot bias on matched lots** (`tools/matched_gap_by_exit.json`) splits into entry fill **+0.013R**
(replay enters a little better than live's real fill), exit price **+0.008R** (mostly flatten-at-close: +0.026R per
flattened lot), and **+0.009R** cost / size residual on target exits (+0.031R per target lot). Exit-reason flips are
rare (2.3% of pairs, +0.006R). Shadow's −0.045R is almost all entry fill (−0.056R, fills B by design); its 44% extra
lots are the trades live could not take (ARENA slots/caps/burst 24.7%, latch/halt 12.7% of live).

Pooled over all setups and accounts the same ordering holds (research/composite_1219/replay_causes.csv: ETB 539,
latch 453, spread 421 lots; replay_cal/1217 held-out 94.2% / 10.6% / +0.023R).

## Speed (B4)
- Session replay: one setup on 60 sessions alone ≈ 60 × (643 + 27) s ≈ **11 h** (fixed per-session cost dominates:
  bars, universe ranking, 320 polls), or ~6.3 h for a 5-setup batch (≈ 1.3 h per setup). Batched with ~20 new setups per pass the
  marginal cost is **≈ 27-56 s per setup-session → 27-56 min per setup for 60 sessions**: a clear path to B4, but only by
  batching, and the local store holds 39 one-minute session packs (10-26..12-18; full packs in the Releases).
- Shadow: unlimited setups in parallel (`only` mode), but 1 session per day → 60 sessions = 60 trading days. Fails B4.
- 2-year backtest: fast, but no fidelity measured on live sessions (bench10 cache missing).

## Ceiling (tools/live_noise_ceiling.json)
Live vs live on the 16 calibration setups: odd vs even sessions Pearson +0.18 (sign 50%), first vs second half −0.12
(57%); median day-clustered SE of a setup's avg R 0.117R vs a 0.135R spread between setups. The factory 12-18 study
found the same (never-live replay vs later live Spearman −0.26; live first 30 lots vs later live −0.07). **Fidelity on
the same sessions is the achievable target; "predicting live on new sessions" is capped by live's own noise.**

## Implications for the fastval swarms
1. Start from Session replay (already 91-94% / +0.03R). The cheapest wins are known: model the ARENA book (latch on
   closed R + open marks, halt, burst, slots) or score on `clean`; use the day's real ETB flags; fix the +0.013R entry
   and +0.026R flatten optimism (both look like fill-price rules, fittable on calibration setups only).
2. Speed is the real blocker: the fixed per-session cost must be shared across many setups (batch passes) or cut
   (pre-computed per-session contexts / masks, a 1-setup fast path).
3. Shadow is the best ruler for fill realism (same polls as live); its −0.05R is mostly the fills-B entry rule.

Educational only — not financial advice.
