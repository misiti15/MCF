Educational only — not financial advice

# A10 pre-registration: where do generator specs die, and are the ones we drop any good? (Explorer-A, 2026-12-25)

**Question.** From random draw to judged setup: how many specs, how much time and how many seats does each stage use, and does any
stage throw away specs that do better afterwards than the ones it keeps?

**Known before writing (not blind).**
- 2-year screen score, PBO and deflated Sharpe do not rank seated setups Live (accel_1222 deflatedscreen, about 35 setups per test).
- Of 36,000 other random specs, 2026 averaged +0.002R before and about -0.12R after costs; past rank carried over mostly through cost (B3).
- 200-pool picks: median overlap 0.42; seats are short of approved candidates, not of room (A7). 30 trades take months for rare ones (A8).
- Live R of many seated GEN setups is known (rookie_1219, DECAY-1222). **Nobody has scored the specs a stage rejected on sessions the screen had not seen.**

**Rule 26 check.** No new GEN output is proposed, no early kill, no pass from a replay or screen. It audits the pipeline. Report only.

## Population
All 22 logged generator runs: runs/ 10-19..10-29 (9), 11-25, 12-02, 12-04, 12-20; genx_1205 batches 1-5; genfill_1221 batches 1-4. About 67,000 specs scored.
GEN-POOL-1222 is excluded: its screen used data to 12-21, so it has no clean later window. Workbench copies are not generator output.
Every run screened on data to 2026-10-07 only (from the run files), so **FORWARD = 2026-10-08..12-23** was unseen by all 22 when they picked.
Forward excludes 12-02 and 12-15 (partial bars), 12-03 and 12-16 (wrong prior day), 11-27 and 12-24 (half days).
H1 = 10-08..11-13, H2 = 11-16..12-23. Locked block never read.

## Data
**2-year screen** engine (generator panel rebuilt from the release packs; first qualifying 5-minute bar per symbol-day; production-cost R plus the LR8 top-up of B3).
Each run's specs are redrawn from its seed with the generator's own code and checked against registry.jsonl and the run file's top-50 list.
**Usable** if >= 95% of the redrawn keys are in the registry and every tier-1 spec of the run file is found; runs that miss it are scored on registry-confirmed keys only and named.
Stage status is taken from the run files where logged (tier 1, overlap skip, pick), else recomputed on data to 10-07.
**Live** = run 1, LR8 costs, identical signals once, 10-06..12-24, only for T1 and T3. The two sources are never averaged together.

## T1 Census (counts, no test)
draw -> legal -> not seen before -> screened -> rankable -> tier 1 -> passes overlap -> picked -> seated -> first signal -> first trade -> 15 active days and 30 trades
-> still in testing / Graveyard / retired today. Per stage: number in, number out, share lost, reason, elapsed time (runtime_s; sessions between dates), per batch and pooled.
Setups too young to have had 15 sessions are shown as "too early", never as deaths.

## T2 Does each gate keep the better ones? (the verdict)
Spec score = forward excess R: R after costs minus the average stock at the same date, minute, side and exit (same costs). Raw R beside it.
Eligible for scoring: >= 15 forward trades on >= 5 days; the share dropped is shown for both sides of every gate.
Gap = mean score of kept minus mean of rejected, compared inside side x exit type (capped / open) cells, weighted by kept specs.
| gate | kept | rejected |
|---|---|---|
| G1 tier 1 (primary) | tier 1 | rankable, not tier 1 |
| G2 overlap | tier-1 specs that passed the 0.60 rule | tier-1 specs skipped for overlap |
| G3 batch size | picked | tier 1, not skipped, not picked |
| G4 seating | picked and seated | picked, never seated |
| G5 shelf test (a possible new stage) | rankable specs in the best fifth on H1 excess | the other rankable specs; both scored on H2 only |
Ranges and p: resample forward **days** jointly for all specs, 5-day blocks, 4,000 draws. Holm across the 5 gates. Smallest visible gap (2.8 x SE) is printed first.
- **LEAK** (the gate drops better specs): gap < 0, Holm p < 0.05, same sign in H1 and H2 (G5: both halves of H2), and still < 0 without its best and best two days.
- **WORKS**: the same with gap > 0. For G5 it also needs the kept group's raw R after costs > 0 to be worth proposing.
- otherwise **NOT SHOWN**, worded UNDERPOWERED if the smallest visible gap is above 0.05R.

**Lost good specs.** "Good on H1" = H1 raw R > 0, w/o best day > 0, day t >= 1.5. Count them by the stage where they died, then show their H2 result next to the
rest of the same stage. If the good ones do not repeat in H2, they were luck and there was nothing to lose. Count expected by luck: the same rule after giving each
spec-day a random sign flip common to all specs that day (500 draws).

## T3 Is the yardstick fair to Live?
Seated GEN setups (no copies) with >= 15 Live trades: forward screen R against Live R on the same setup-days. Report bias, correlation and the number of setups.
If the correlation across setups is below 0.5 the T2 result is labelled "2-year screen only, link to Live not shown".

## T4 What limits throughput?
From T1: the stage with the longest elapsed time per judged setup and the stage with the largest seat use per judged setup. Then two what-ifs, arithmetic only:
twice the specs per run, and twice the seats per week. No test, no recommendation from it alone.

## Verdict
PASS: at least one gate is LEAK or WORKS under every condition above, and T3 >= 0.5. PROMISING: a gate has a 95% range that excludes 0 before Holm, same sign in both
halves, and T3 >= 0.5. INFRA: fewer than 11 of 22 runs can be rebuilt. FAIL: none of these. One-big-day figures and day t are shown with every setup or group record.
**Configs counted:** 5 gates; every sensitivity (without 12-24 is built in; raw R; gross R; 30-trade floor) is listed but cannot change the verdict.
