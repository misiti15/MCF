# a3_replay_extended: Session replay as synthetic live

Educational only - not financial advice.

## The short answer

- **Replay copies live very well on the same sessions.** It agrees with live about 96% of the time once the house haircut is applied.
- **Replay does not predict live on other sessions.** A replay run over sessions the setup did not trade live is no better than "always BAD", and neither is live itself.
- **So replay is not where the 96% goal is lost.** The real problem is that a setup's results over the next N sessions are mostly noise around a mean that is close to zero or below. Replay faithfully reproduces that noise. It cannot remove it.

All numbers are Session replay (mcf.replay harness, params_v2 calibration, "costs" fills, live universe), with R after costs on the LR8 basis. Identical signals are counted once. Only TRAIN labels were used. Nothing under LOCKED/ was opened, and the locked 2024-11..2025-02 block was never read. No live sessions are used by the predictor (uses_live_sessions = 0).

## What was run

1. **Replay data, read-only.** The existing aslive replay cache (`rruns/aslive`, 9 accounts, 23 sessions from 11-17 to 12-18) was turned into one row per lot.
2. **New heavy run: the Graveyard set replay.** The 26 setups with 25 or more sessions that had left the replayed accounts before 11-17 (`work/gy_targets.txt`) were replayed. Their blocks were frozen at 11-17, all 26 ran together, and the Graveyard account config was used for each session.
   - 10 sessions finished: 11-17, 11-18, 11-20, 11-24, 11-25, 12-01, 12-02, 12-04, 12-08, 12-10. That is 7,217 lots.
   - Each session took about 11 to 15 minutes with 2 workers, so I stopped after 10. The 12-14 and 12-16 runs were killed and their partial folders deleted.
   - For these setups, the 25- and 30-session label windows had mostly ended by 11-13 to 11-16. That makes this the clean, disjoint test of "replay over sessions it did not trade live".
3. **Analyses** (scripts are in `work/`, outputs are the CSVs):
   - A / A2 / F: replay against live on the same sessions (fidelity).
   - G2: the same check on the Graveyard account.
   - B / E / fit / cv: replay used in place of live, scored against the TRAIN 25/30/40-session labels.
   - C: replay of the first N sessions against live over later, different sessions.
   - D: the pre-admission replay (factory_1218, about 6 sessions before live start) against the first 5/10/15 live sessions.
   - G: the disjoint Graveyard test.

## Results

### 1. Fidelity: replay against live on the same sessions (TRAIN, non-Graveyard accounts, 11-17..12-18)

A2 counts all of each setup's live-active sessions inside the window. "Agree" means both replay and live say avg R without the best day is above 0, or both say it is not.

| sessions | setups | agree, raw | agree, haircut 0.04R | sign of avg | Spearman rho of avg | replay bias (trade-weighted) | trade ratio |
|---|---|---|---|---|---|---|---|
| 3-9 | 121 | 93.4% | 95.0% | 93% | 0.92-0.96 | ~0 to +0.016R | 1.02-1.03 |
| 10-23 | 55 | 92.7% (CI 85-98%) | **98.2%** (0 false GOOD, 1 missed GOOD) | 86-87% | 0.94 | +0.042R | 1.05 |
| all | 176 | 93.2% | **96.0%** (5 false GOOD, 2 missed GOOD out of 27 live GOOD) | 92% | - | - | - |

- The always-BAD rate on this sample is about 85%. So the agreement is real, not just base rate: replay catches 25 of the 27 live GOOD flags.
- On the Graveyard account (G2, 18 setups, 10 sessions), the sign of avg R agrees 94.4%. The trade ratio is 1.05 and the bias is +0.004R.
- **Replay's optimism grows with the number of sessions:** +0.02R at 5 sessions, +0.04R at 10, +0.06-0.08R at 15-20 (from A). The house rule of "measured optimism + 0.02R" fits this.
- **This answers the brief's second question.** Replay of a setup over N sessions approximates its N-session live record at about 93% good-flag agreement raw and 96% with a 0.04R haircut. The haircut was picked from 4 values in-sample on TRAIN, so treat it as an in-sample figure.

### 2. Prediction: replay on different sessions

**C, inside 11-17..12-18 (TRAIN).** Predictor: the first N sessions, scored on all later sessions.

| N | setups | later-live GOOD | always-BAD | replay first N (wob > 0) | live first N (wob > 0) | rho, replay | rho, live |
|---|---|---|---|---|---|---|---|
| 5 | 114 | 19 | 83.3% | 76.3% | 78.1% | 0.03 | 0.09 |
| 10 | 53 | 13 | 75.5% | 71.7% | 75.5% | 0.18 | 0.34 |

Neither replay nor live beats always-BAD. Replay is about as good or as bad as live, which fits the fidelity result: the noise is in the sessions themselves, not in the replay.

**G, disjoint Graveyard test.** The predictor is a replay over 10 sessions after the setup left, scored against its earlier TRAIN live label (W25: 19 setups, all of them BAD).

| measure | value |
|---|---|
| accuracy | 94.7% (raw and with haircut) against always-BAD 100% |
| false GOOD | 1, NS2-sma50break-overbought-short, which had only 7 replay trades on 1 day |
| sign agreement of avg | 84-89% |
| Spearman rho of avg | **-0.29** |

Replay says "BAD" when the setup really is BAD, but it cannot rank setups.

**D, pre-admission replay (about 6 sessions before live start, 29 TRAIN setups).**
- It is optimistic by +0.29 to +0.42R against the first 5-15 live sessions.
- Spearman rho is -0.21 to -0.68 and sign agreement is 25-41%. It caught 0 of the 3 GOOD setups.
- This is selection bias (winner's curse). Setups were admitted partly because their recent replay looked good, so a replay window that was used to pick a setup cannot also be used to vet it.

### 3. Replay as a stand-in for the 25/30-session label

This variant is **not point-in-time**: the replay window 11-17..12-18 overlaps many label windows. The table below uses grouped leave-one-group-out CV inside TRAIN, with the inner choice of (k, haircut) made from 12 configs.

| panel | rule | accuracy | always-BAD | balanced accuracy | GOOD recall | reject precision | rho with label avg |
|---|---|---|---|---|---|---|---|
| W25 (44) | LOGO-CV | 88.6% | 93.2% | 0.63 | 1/3 | 0.95 | 0.17 |
| W25 (44) | frozen (k 150, prior -0.10, haircut 0.04) | 95.5% | 93.2% | 0.67 | 1/3 | 0.95 | 0.12 |
| W30 (17) | LOGO-CV | 94.1% | 88.2% | 0.75 | 1/2 | 0.94 | 0.29 |
| W30 (17) | frozen | 88.2% | 88.2% | 0.50 | 0/2 | 0.88 | 0.21 |
| W40 (4) | frozen | 100% | 100% | - | - | - | - |

With only 2-3 GOOD setups per panel, a single setup moves accuracy by 3-6 points. None of these results is distinguishable from always-BAD.

## Deliverable: predict.py

- **Score:** the C3-BAR2 house shrinkage, `n/(n+150) * (replay wo_best - 0.04) + 150/(n+150) * (-0.10)`, computed from each setup's replay record (`replay_record.csv`):
  - aslive cache 11-17..12-18 for setups replayed as traded;
  - the 10-session Graveyard set replay for the 26 Graveyard targets.
- **Labels:**
  - GOOD if score > 0 and replay day-t > 0.5;
  - BAD if score <= 0 and shrunk avg <= 0;
  - MIXED otherwise.
- **p_good:** Platt-scaled on TRAIN W25 and W30 pooled.
- **Fallbacks:** setups with fewer than 5 replay trades, or no replay at all (46 of 294), get the base rate (BAD, p = 0.068, avg = the TRAIN mean of -0.122R).
- **Frozen params:** `params.json`. The variant is labelled in every row, and the rows carry the label-overlap shares.
- **Output:** all 32 TEST setups come out BAD. Across all setups it gives 5 GOOD and 5 MIXED, all of them in TRAIN.

## Honest bottom line for the 96% goal

- **Fidelity:** replay over the same sessions reaches the 96% agreement level, about 96% overall and 98% at 10+ sessions, with the 0.04R haircut.
- **Vetting:** replay as a forward vetting tool does not. Wherever it was tested out-of-sample (C, D, G), it is at or below "always BAD" and does not rank setups.
- **Practical use now:**
  1. **Use replay to extend a live record**, but only in the conditions where fidelity holds: score sessions the setup actually ran, apply the haircut of measured optimism + 0.02R, and grow the haircut with N.
  2. **Never vet on a replay window that was used to select the setup.**
  3. **The 40-session question can't be scored yet.** It needs the live panels to grow. About 6 more weeks would give a 40-session panel, which none of the replay sources can stand in for.

## Configurations tried, and other notes

About 72 scored configurations in total:

| analysis | configs |
|---|---|
| A | 4 |
| A2 | 5 |
| B | 6 |
| C | 12 |
| D | 6 |
| E | 21 |
| F | 4 |
| fit/cv grid | 12 |
| G | 2 |

plus the 1 frozen rule.

- Replay runs: 10 new Graveyard-set sessions (26 setups). The aslive cache was read-only and was not deleted.
- An earlier, interrupted attempt ran 11-17 and 11-18 (11-17 first failed on a write bug and was then rerun). Those two sessions were reused, not rerun.
- No commits, PRs or config changes were made. The worktrees were removed.
- Rule changes inside the windows: LR8 11-12, BRAKE-BURST 11-23, ARENA-U2 (-2R per-setup daily stop everywhere) 12-02, HALT-SCALE 12-03, account moves 12-15 and 12-17. The replay harness applies the config of each session.
