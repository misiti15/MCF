# FASTVAL round 2 / VERDICT — pre-registration (written 2026-12-22, before any hold-out score)

*Educational only — not financial advice. Research only: no orders, config, setup or exit changes, no PRs. The locked
block 2024-11-01..2025-02-28 is never read. Nothing is written in /home/user/MCF.*

Idea: judge a fast method by whether it reaches the SAME DECISIONS as live (and is never optimistic), and by how many
live sessions one replay session is worth — not by trade identity.

## Data (all already on disk; no new replay runs)
- Prediction source: the calibrated as-traded Session replay, `r1/livepath/replay_all_lots.parquet` (16,117 lots,
  244 setups, 9 accounts, 23 sessions 11-17..12-17; R on the LR8 basis, identical to baseline/tools/replay_aslive_pred
  for the 24). Cover = baseline/tools/replay_aslive_cover.csv (account, date).
- Live reference: run-1 lots of `baseline/_all_live.parquet` (LR8, via with_cost_r) inside the same cover.
- Scorer: baseline/score_method.py (`score`, `_match`, `_clustered`), with `split()` patched to add the new populations
  and `bound_setup_days()` extended with the live journal signals of non-baseline setups (r1/pairlearn/data/journal_ctx)
  for the clean scope.

## Populations (fixed now)
- **CAL16** = the 16 calibration setups of split.json. Every fit / selection below uses CAL16 only.
- **WIDE** (hold-out) = every setup with >= 15 live sessions anywhere in 10-06..12-21 (all accounts incl. Graveyard)
  that is NOT in CAL16 and that the replay ran inside the cover (expected 82; the other 32 of the 114 were not enabled
  in any replayed account in 11-17..12-17 and cannot be scored). Per-setup metrics use setups with >= 10 live and >= 10
  predicted lots in cover (scorer MIN_N; expected ~75).
- **OLD8** = the 8 hold-out setups of split.json (a subset row of WIDE).
- **EXT** (secondary, robustness only) = every other replayed non-CAL16 setup with >= 10 live and >= 10 replay lots in
  cover (fewer than 15 lifetime live sessions: closest to new generator setups).

## Frozen corrections (round 1; NOTHING refit on hold-out data)
- **V0** raw replay (reference only).
- **VA** = V0 − 0.036R per trade (pairlearn A1: 0.031 constant + 0.005 margin).
- **VQ** = vendors Q2_fit: entry re-priced at the SIP NBBO touch at replay entry + 30 s (k_e = 0), flatten exits at the
  touch at 15:55:57 with k_x = 0.5 bps adverse; quotes fetched with the same GET (Alpaca SIP, last quote at or before t).
- VA and VQ are alternatives (both remove the same pricing optimism); they are NOT stacked.
- **Primary variant**: on CAL16, the one of VA / VQ with the smaller |setup-level all-trade bias| (scope all); a tie
  within 0.005R goes to VA (needs no quotes).
- **Margin (step 1)**: if the primary variant's CAL16 setup-level all-trade bias has a 95% upper CI > 0, the smallest
  margin m (0.005R steps) that makes it <= 0 on CAL16 is fitted there and then applied unchanged to WIDE (variant +m).

## Step 1 — all-trade level bias (pass bar for B2)
Per setup: pred avg R (all predicted lots) − live avg R (all live lots), cover only. Reported: setup-level mean with a
95% CI (setup bootstrap, 2,000 draws, seed 7) and trade-weighted with the session-clustered CI of the scorer; share of
setups optimistic; breakdown by family, side, shortability-heavy (>= 10% of the setup's live signals skipped as
ETB/split-tape — CAL/OLD8 from live_signals, others from journal_ctx) vs not, GEN vs not. Matched-pair bias shown
beside it. Scopes all and clean.
**B2' passes** when |setup-level bias| <= 0.01R AND its 95% CI lower bound <= 0 AND the trade-weighted bias is
<= +0.01R.

## Step 2 — verdict agreement (B1 restated)
On the cover window, for live and for prediction separately (active days = sessions the setup traded, same for both):
- BAR2-shrunk: n/(n+150)·avg + 150/(n+150)·(−0.10) > 0 ; BAR2-full: + n >= 30, >= 8 traded sessions, avg w/o best
  day > 0, green days >= 50%, >= 15 active days, best-day share < 50% (non-overlap record not modelled: stated).
- FOOTRACE-EXIT: >= 15 active days, >= 30 trades, avg <= 0, w/o best day <= 0, day t <= −1.5 (good = not exited).
- RETIRE-R3: >= 20 active sessions, >= 150 trades, w/o best day <= −0.10, last-10-session R <= 0 (good = not retired).
- SIGN-WO: sign of avg R w/o best day (good = > 0).
Confusion matrix per rule; **false PASS = prediction good, live bad** (costly). **B1' passes** when, on WIDE, agreement
>= 90% AND false-PASS share of live-bad setups <= 10% for each of BAR2-shrunk, FOOTRACE-EXIT and SIGN-WO (RETIRE-R3 and
BAR2-full reported; few setups can reach their thresholds in 23 sessions).

## Step 3 — random-effects session worth
d_s = pred − live setup avg R (per-session means, paired by session). Shared bias b = mean d_s; tau² by DerSimonian-
Laird (method of moments) using each d_s's day-clustered SE; per family where >= 4 setups, else pooled. sigma_l² and
sigma_r² = per-session variance of the setup's daily mean R (live / replay, median across setups). Worth of N replay
sessions in live sessions: M(N) = sigma_l² / (tau² + sigma_r²/N); replay sessions needed to equal 20 live:
N20 = sigma_r² / (sigma_l²/20 − tau²) (infinite if tau² >= sigma_l²/20). Fitted on WIDE and on CAL16 separately (no
selection depends on it).

## Step 4 — timing ensemble
Entry offset from the replay clock drawn from the CAL16 matched-pair offsets (live − replay entry; median ~46 s),
quantised to the grid {0, 30, 60, 90} s (values > 90 -> 90); plus a one-bar shift (−60 / +60 s) with probability 0.04
each (CAL16: 274 of 3,439 live lots were "signalled on another bar" mismatches ≈ 8%). Entry re-priced at the touch,
flatten as VQ, then the primary variant's margin (if any). B = 200 draws, seed 11. Per setup: 80% / 95% intervals of avg
R; coverage of live avg R; verdict from the interval alone (BAR2-shrunk at the interval's lower end, SIGN-WO at the
median); share of setups whose avg R moves > 0.01R and whose sign flips across draws. Quote fetch capped ~30 min.

## Step 5 — across time (frozen, no refit)
(a) research/replay_cal/heldout/SCORECARD.md per-setup table (livecal params_v2 replay, 11-02..11-16, 42 setups, LR8):
corr / sign / level bias raw and with −0.036. (b) research/preval_1107/replays/asis_* (10-23..11-06, Primary book as
of 11-06, older engine) vs live Primary lots of the same setups and dates. Older engines and cost bases: stated.

## Step 6 — one-sided screen (guardrail item: needs owner yes before any use; rule 26)
Predicted loser = predicted avg R over the setup's first N traded replay sessions <= thr; thr in {−0.05, −0.10,
−0.15}, N in {10, 15, 23}; live loser = live avg R over the full cover < 0 (and, second line, live w/o best day <= 0).
Precision and recall on WIDE (+ CAL16 shown). 9 configs.

## Selection / scoring discipline
Hold-out (WIDE, OLD8) scored once with the primary variant (+margin); VA / VQ / V0 also shown on WIDE for information,
not selection. Configurations counted and reported in RESULTS.json.
B4: this method's own compute is measured; its inputs come from the replay, whose cost is the batched replay path.
