# predledger — forward prediction ledger: build + backfill pilot (2026-12-22)

Educational only — not financial advice. Every number is **Live** (run 1), LR8 R after costs, from accel/truth
(54 sessions 10-06..12-21). Rule change inside the window: 12-02 ARENA rulebook (1R = 0.125% equity, -2R per-setup
stop everywhere, 400 slots). The "arena" era rows below are all after it; "pre_arena" rows are all before it; no block
crosses 12-02. PREREG.md was written before any scoring. Items marked [added] came after the first scoring run.

## What was built
| file | what |
|---|---|
| writer.py | `python3 writer.py --asof D [D2 ...]` -> ledger/D.jsonl (one frozen row per setup seated on D in a non-Graveyard account; sha256 per row `h`) + D.manifest.json (row-hash digest, file hash, code hash, input hashes). ~0.3 s per date. |
| score.py | joins ledger rows to the next 7 sessions' Live outcome; Spearman, AUC for forward-BAD, worst-tercile wrong-flag rate on forward-not-BAD (Wilson CI) and catch rate, P_rate calibration by quintile; setup bootstrap + vectorised day bootstrap per block; pooled per era (weights n-3) with setup-cluster AND day bootstrap CIs. ~5 min for 7 blocks at 1,000 draws. |
| leaktest.py / leaktest.json | for every as-of date, all rows dated after D were shuffled, x3-1 rescaled, half dropped, seats flipped: ledger hashes identical in 7/7 dates; stored files re-verify 7/7. |
| ledger/2026-12-21.jsonl | **the first truly prospective ledger** (182 setups), frozen before any 12-22+ data exists: sha256 d36f5a71...6519 (ledger/SHA256SUMS). It is the as-of row for the 3rd post-ARENA block (12-22..12-31, 7 sessions with the 12-25 holiday), the earliest date the firm bar could be met. |
| rate_baseline.py / .json | [added] P_rate placeholder vs a family x side mean baseline. |
| results.json, block_rows.csv, score.log | backfill outputs. |
| ACTIONS_PROPOSAL.md | nightly step design (proposal only). |
| OWNER_QUESTION_DRAFT.md | draft owner question (rule 26), not a rule. |

Design effect: rho is estimated each as-of date (pooled one-way ANOVA ICC within setup-days, clipped 0..0.5):
0.11 (as of 10-21), 0.18 (11-19), 0.23 (12-01, 12-21) (the seqtest verifier found ~0.17 on fit setups); per-setup design
effect 1 + (mbar - 1) rho: median 1.4-1.6, quartiles ~1.2-2.7, NOT a flat 8.

## Backfill pilot (7 non-overlapping 7-session blocks)
Forward-BAD share among scored setups (>= 3 forward active, >= 5 forward trades): pre_arena 0.62-0.75, arena 0.55 / 0.58.

Spearman(predictor, forward avg R) per block (record predictors need >= 3 active to date; n 8 / 42 / 43 / 71 / 72 | 74 / 62):

| predictor | 10-12 | 10-21 | 10-30 | 11-10 | 11-19 | pooled pre (setup-cl CI; day CI) | 12-01 | 12-10 | pooled arena (setup-cl CI; day CI) |
|---|---|---|---|---|---|---|---|---|---|
| P_avg | -0.45 | +0.24 | -0.12 | -0.23 | +0.05 | -0.05 (-0.18..+0.09; -0.10..+0.13) | +0.12 | +0.28 | **+0.19** (+0.03..+0.35; -0.01..+0.29) |
| P_wo1 | -0.69 | +0.13 | -0.16 | -0.18 | -0.08 | -0.10 (-0.22..+0.02; -0.14..+0.09) | +0.01 | +0.33 | +0.15 (+0.01..+0.31; -0.07..+0.27) |
| P_dayt | -0.02 | +0.19 | -0.10 | -0.30 | +0.07 | -0.06 | +0.11 | +0.25 | +0.17 (-0.00..+0.32; -0.03..+0.29) |
| P_crt (cluster-robust t) | -0.26 | +0.28 | -0.02 | -0.19 | +0.00 | -0.02 | +0.10 | +0.35 | +0.21 (+0.06..+0.35; -0.01..+0.29) |
| P_shrunk (C3-BAR2) | -0.45 | +0.32 | -0.08 | -0.16 | +0.01 | -0.02 | +0.12 | +0.30 | +0.20 (+0.05..+0.34; -0.01..+0.29) |
| P_flag (sign flipped: + = flagged did worse) | -0.50 | +0.33 | -0.18 | -0.13 | +0.10 | +0.01 | +0.25 | +0.26 | **+0.26** (+0.09..+0.40; **+0.02..+0.34**) |
| P_short (all scored setups, n 52-89) | +0.09 | -0.11 | -0.06 | +0.44 | -0.16 | +0.06 (-0.04..+0.16) | +0.32 | +0.16 | +0.24 (+0.08..+0.39; -0.13..+0.45) |
| P_deflated | hook, null (deflatedscreen has not shipped a per-setup file) | | | | | | | | |

AUC for forward-BAD, pooled arena: P_avg 0.61, P_wo1 0.59, P_dayt 0.63, P_crt 0.62, P_shrunk 0.60, P_flag 0.59,
P_short 0.58; pre_arena 0.42-0.53 (no skill; P_wo1 0.42 = slightly the wrong way).

Wrong-flag rate on forward-not-BAD (worst tercile; P_flag = flagged), arena blocks:
- P_flag: 19/32 (59%, Wilson 42-75%) and 15/28 (54%, 36-71%), catching 32/42 and 25/34 forward-BAD (74-76%).
- P_crt: 10/32 (31%) and 5/28 (18%), catching 15/42 and 16/34 (36-47%).
- P_avg: 11/32 (34%) and 7/28 (25%), catching 14/42 and 14/34.

P_rate placeholder (own active rate shrunk to family x side, k = 5), forward 7-session active rate:
Spearman 0.59-0.79 per block, MAE 0.13-0.19 vs 0.22-0.32 for a global mean (computed with the FORWARD mean, so the
baseline is generous) and 0.16-0.20 for the family x side mean [added]; bias -0.01 to -0.10 (predicts slightly too
few active sessions). Calibration is good from the 2nd quintile up; the lowest quintile is under-predicted in
pre-ARENA blocks (e.g. 10-12: 0.13 predicted vs 0.47 realised). Family x side alone already gives Spearman
0.51-0.70: activity is largely a family property (input for the activerate track).

## Reading (plain)
1. The infrastructure works: frozen, hashed, provably no look-ahead (leak test 7/7), re-scorable.
2. The backfill reproduces the era split the wild verifier found, now on non-overlapping blocks: before ARENA a
   setup's own record carried no forward information (pooled Spearman -0.10..+0.01, signs flip block to block);
   in both ARENA blocks every record predictor is positive (pooled +0.15..+0.26).
3. **Nothing is firm.** Only 2 post-ARENA blocks exist; the pre-registered bar needs >= 3 same-sign blocks and a
   pooled CI excluding 0 on the wider of the two bootstraps. Day-bootstrap CIs include 0 for every predictor except
   P_flag (+0.02..+0.34). The 2 arena blocks also share setups (not independent), and the pre-ARENA record shows
   2-block same-sign runs happen by chance (10-30 / 11-10 both negative).
4. Even if the signal holds, it is weak: the descriptive early-read flag catches ~75% of forward-BAD setups but also
   flags 54-59% of forward-not-BAD setups against a 55-58% forward-BAD base rate.

## Limits
- One block length (7), one scored-set rule; the 10-12 block has only 8 scored record rows.
- The forward outcome is a 7-session window, not the eventual verdict; forward-BAD here is a noisy block label.
- Universe = seated on the as-of date; setups first seated in the forward window are not in that block.
- Pre-ARENA universe includes Primary setups (they were live then); post-ARENA all non-Graveyard accounts.
- Backfill ledgers 10-12..12-10 were written after the outcomes existed; only the leak test guarantees they use
  data <= D. The 12-21 ledger is the first prospective one.

## Configurations
7 R predictors with data x 7 blocks + P_rate x 7 blocks (pre-registered) + 1 added P_rate baseline (family x side).
P_deflated: hook only. No thresholds were fitted; nothing was tuned.
