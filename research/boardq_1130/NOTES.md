# BOARDQ-1130: three questions for the owner's decision board

*Educational only — not financial advice.* Research only. No trading, config, setup, account, assignment or ledger change.
Data: live journals (run 1, closed lots, LR8 R after costs) and live poll marks (`polls/<day>/*.jsonl.gz`) of every
non-Graveyard account (Primary, Testing A = testing2, On Deck = testing, Explore 1, Live Lab, Testing D/E/F, Gen), read with
`git show origin/mcf-data*` after a fetch on Mon 2026-11-30 ~21:50 ET. Window 10-23..11-30 (26 sessions, 18,363 lots,
no signal shared by two accounts).

**Configurations tried in this run: 9** — A: 2 new (C15, C20; post-hoc addendum to `pileup_1130/PREREG.md`, plus a
reporting rerun of the 5 methods with 11-30 added); B: 5 (i, ii, iii, iii-closed, iv); C: 2 (fixed 16/24R, scaled X = 8N).

## Rule changes inside the window (`research/ledger.jsonl`)
| Effective | Change |
|---|---|
| 10-23 | ST-A: per-setup stop off in the arena; LL-LATCH: a per-setup stop latches for the day |
| 10-28/29 | Primary ~$4k lots, 77 slots, per-setup 30; ST-P: Primary −2R latch |
| 10-30 | CF: 0.15R cost filter in Testing |
| 11-04 / 11-12 | UNI1 top-500 pool in Testing A, removed 11-12 |
| 11-05 | ROLL1: Explore 1 / Live Lab start (low-rep homes) |
| 11-12 | LR3 (Primary stops count costs-in R, halt counts open marks), LR8 cost model, LR1 flatten, halt 120 → 300R in the arena, per-setup cap 10 → 30 (Testing B-F), Gen sizing, Testing D/E/F start |
| 11-17 | TSZ1: half-size lots, 2x slots in Testing A-F |
| 11-19 / 11-20 | DQ-P4 open-mark entry basis, U9-TGT / U9-ETB entry skips; FOOTRACE-EXIT (Friday) |
| 11-25 | the pile-up day (−997R of the arena's pile-up R in PILEUP-1130); 11-27 half day |

## A. Pile-up cap 15 / 20 (walk-forward of `pileup_1130/wf.py`, unchanged; `pileup_cap.py`)
Score = R of the first K lots per setup-day / (lots + 20). Mean over the walk-forward cells (origins 10-26..11-16, h = 1, 2;
7 cells). "Top-10 R/lot" = next-period avg R per lot of each method's top 10 (h = 1 shown too).
A, C10 and B2 reproduce the PILEUP-1130 report exactly.

| Method | rho (all lots) | rho (first 10) | top-10 R/lot, h1+2 | top-10 R/lot, next week |
|---|---|---|---|---|
| A (today) | −0.027 | −0.077 | −0.190 | −0.185 |
| C10 | +0.023 | −0.030 | −0.137 | −0.123 |
| **C15** | +0.023 | −0.037 | −0.161 | −0.152 |
| **C20** | −0.004 | −0.066 | −0.143 | −0.125 |
| B2 | −0.104 | −0.152 | −0.202 | −0.210 |

- With 11-30 added (9 cells): A −0.033, C10 +0.026, C15 +0.016, C20 −0.001, B2 −0.064 (rho, all lots).
- C15 and C20 sit between A and C10. None is a real signal (|rho| ≤ 0.03, rho_min ≈ −0.25), and every top 10 lost money in the next
  period. A larger cap does not hurt high-volume setups much: C20 ranks about as well as C10 on next-week R per lot.
- **Board (live to 11-30, 179 setups with ≥ 20 lots):** of today's top 25 under A, **20 stay top 25 under C10, 20 under C15,
  21 under C20**. Lots past the cap (all setups): C10 12,990 / C15 10,368 / C20 8,384 of 24,455. These lots are still shown on
  the board but are not scored.
- High-volume example: GEN-261023-07 (165 lots) is ranked #13 under C10, #9 under C15 and #2 under C20. GEN-261022-05 (223 lots)
  is #2 under A and about #50 under all three caps, because its record rests on its pile-up days.
- Bench: not rerun. The T2 bench lots (SOLO-1130 engine) are not on disk, and rebuilding them is not quick.

## B. Primary rules in every non-Graveyard account (`replay.py`; drop lots only)
- i = −2R per-setup latch on closed R (costs in), starting 2 min after the crossing exit (latch_review_1117 calibration).
- ii = LATCH-OPEN (closed + open ≤ −2R, checked at every live poll, about 1 a minute, using the poll's per-lot marks before
  exit costs; 99.7% of poll positions matched to a journal lot).
- iii = i + Primary's −20R halt (closed + open marks, as LR3). iii-c = i + the halt on closed R only. iv = ii + the halt.
- **Poll marks exist only from 11-06.** On 10-23..11-05 (42 account-days, Primary / On Deck / Testing A / Gen), ii, iii and iv
  fall back to closed R. Actual total: −3,218.8R.

| Variant | R after | dR | dR w/o 11-25 | lots removed | setups better / worse (sum R) | top-30: lots kept, median cut, > 20% cut, dR |
|---|---|---|---|---|---|---|
| i | −2,001.6 | +1,217.1 | +255.5 | 20.0% | 59 / 32 (+1,351 / −134) | 2,864 of 2,987, 0%, 3, −0.9 |
| ii | −1,859.9 | +1,358.9 | +275.3 | 32.8% | 89 / 34 (+1,754 / −395) | 2,182, 10%, 12, −320.6 |
| iii | −1,555.8 | +1,663.0 | +662.3 | 33.5% | 112 / 48 (+1,923 / −260) | 2,221, 18%, 14, −68.3 |
| iii-c | −1,687.2 | +1,531.5 | +547.6 | 30.2% | 105 / 49 (+1,805 / −273) | 2,329, 17%, 14, −78.1 |
| iv | −1,572.8 | +1,646.0 | +584.4 | 41.7% | 116 / 49 (+2,110 / −464) | 1,720, 26%, 17, −363.6 |

The best setup under every variant is L3-gap-slope-rsi5hi-FD (about +200R). The worst are GEN-261022-05 (−122.5R under ii) and
GEN-261023-07 (−64.9R under iii).

**Halt days (−20R, closed + open) and lots removed, by account:**

| Account | iii halt days | iii removed | iv halt days | iv removed |
|---|---|---|---|---|
| Primary | 5 | 4.1% | 2 | 21.2% |
| On Deck (testing) | 8 | 35.5% | 6 | 40.2% |
| Testing A (testing2) | 12 | 32.9% | 11 | 40.3% |
| Explore 1 | 2 | 30.8% | 3 | 48.3% |
| Live Lab | 2 | 36.9% | 2 | 40.5% |
| Testing D / E / F | 2 / 5 / 4 | 17 / 45 / 45% | 0 / 3 / 3 | 39 / 46 / 56% |
| Gen | 14 | 36.4% | 12 | 41.9% |

Halt days with closed R only (iii-c): Primary 5, On Deck 7, Testing A 11, Explore 1 3, Live Lab 2, D/E/F 3/5/3, Gen 17.

- Every variant adds R, but 60-80% of the gain comes from 11-25 (i 79%, ii 80%, iii 60%, iii-c 64%, iv 64%).
- The open-R latch (ii / iv) costs the most reps: 33-42% of all lots and 12-17 of the top-30 setups lose more than a fifth
  of their lots. The top 30 lose R under ii (−321R) and iv (−364R). Under i, the top 30 are untouched (−0.9R, 3 setups lose more than 20%).
- The halt helps more than the open-R latch, both without 11-25 and for the top 30. Files: `out/B_per_setup_dR.csv`, `out/B_halt_days.csv`.

## C. SHOCK-V sudden-drop guard (`replay.py`; `config/default.yaml risk.shock_v`, hsscale_1125 Layer 1)
- Rule: account closed + open R (poll rr + ur) falls ≥ 16R in 2 min or ≥ 24R in 10 min (max(8, .5X) / max(12, .75X) at
  Primary's X = 32), on 2 consecutive polls. It blocks new entries for the rest of the session and never flattens.
- Applied to the actual books, 11-06..11-30 (132 account-days with marks).

| Thresholds | Fires | By account | Lots blocked | R of blocked lots | Good / harmful / no lots | w/o 11-25 |
|---|---|---|---|---|---|---|
| 16 / 24R (owner's) | 17 | Gen 6, Explore 1 2, Live Lab 2, On Deck 2, Testing A 2, Primary 1, E 1, F 1 | 1,496 | **−731.1R** | 9 (−741.7R) / 5 (+10.6R) / 3 | −95.4R |
| scaled X = 8 × setups | 4 | Gen 3, On Deck 1 | 325 | −120.5R | 3 / 0 / 1 | −8.5R |

- **By the owner's test ("more good than harm per the data"), the guard passes at 16/24R.**
  - The blocked entries would have lost 731R, against 10.6R of winners lost on 5 harmful fires.
  - Even without 11-25 it blocked −95R.
- Primary's only fire was on 11-06 at 10:48. It blocked 3 lots worth +0.16R.
- The 2 fires on 11-20 (Testing A, at +41.7R) and the Explore 1 fire (at +49.7R) came after a sharp give-back from a high. The
  guard reads a drop, not a loss.
- Caveats:
  - The marks are poll marks (about 1 a minute) and exclude exit costs.
  - The guard is replayed on the actual books, not stacked on B.
  - Each fire is listed in `out/C_shockv_fires.csv`.

## Files
- `polls.py`, `lots.py`, `replay.py`, `pileup_cap.py`
- `out/A_*`, `out/B_*`, `out/C_*`, `out/BC_results.json`, and the console logs.
- Rerun (cwd = repo checkout, WORK = scratch):
  1. `polls.py REPO acct branch WORK/polls/acct` for each account
  2. `PYTHONPATH=. python research/boardq_1130/lots.py WORK/j WORK/lots.parquet`
  3. `python research/boardq_1130/replay.py WORK/lots.parquet WORK/polls OUT`
  4. `PYTHONPATH=. python research/pileup_1130/live_load.py WORK/live_et.parquet && python research/boardq_1130/pileup_cap.py WORK/live_et.parquet OUT`

*Educational only — not financial advice.*
