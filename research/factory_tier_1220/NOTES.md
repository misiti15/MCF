# FACTORY-TIER-1220: can we call a setup's future at session 15 or 20? (report only)

*Educational only - not financial advice.* Research only: no config, rule or setup change, no orders, no PR.
Costs in (LR8). Live = run 1. A setup's record follows it across all accounts, Graveyard included. Session = active day.
The locked block (2024-11-01..2025-02-28) was never read.

## The question (owner, 2026-12-20)
For any new setup, good or bad, take its backtests, any Session replay and its first 15 or 20 live sessions. Then call
what its next sessions (up to session 33, with 35 as a check) will look like: **REMOVE / CONTINUE / LEVERAGE**.
- How often is the call right?
- How close is the predicted avg R?
- Is 96% reachable?

## Plain answer
1. **How often the call is right (6 TEST setups, checked on sessions 16-33):**
   - Called at session 15: the best methods were right on **5 of 6** (83%). Going by the record so far was right on **2 of 6** (33%).
   - Called at session 20: the best methods were right on **6 of 6**. The record so far was right on **3 of 6**.
2. **The catch:** most setups turn out REMOVE-tier over sessions 16-33. So "call every setup REMOVE" scores exactly the
   same: 5/6 and 6/6. No method beat that. Every method except b6 effectively called every TEST setup REMOVE, and none
   of them reliably spotted the few setups that kept earning.
3. **How close the predicted avg R was:** off by about **0.18R per trade** at session 15 and **0.22-0.24R** at
   session 20. The record so far is off by 0.31R and 0.37R, and "typical setup" by 0.20R and 0.28R. So the methods
   are better than the record so far, but only slightly better than assuming every setup is typical.
4. **96%:** not shown and not provable yet. With 6 TEST setups, even 6 of 6 has a 95% range of 54-100%.
   - What is real today: at sessions 15-20, roughly 4 in 5 setups go on to a REMOVE-tier stretch.
   - The early live record ranks the future slightly *backwards*, which is noise.
5. **What would move it:** more setups that reach 33-35 sessions, especially ones that turn out good. Today there are
   16 such setups, and none earned LEVERAGE over sessions 16-33. Setups whose first 15 sessions are covered by Session
   replay (started on or after 11-17) reach session 33 from about **early-to-mid January 2027**. A re-run in **late
   January or February 2027** (around 40 or more setups with 33+ sessions) is the first point where a real gain over
   "call everything REMOVE" could show.
6. **Replay:** for these setups, Session replay up to day k covered only days the setup had already traded live
   (0 extra days). It re-fills the same days rather than adding new ones, and on those days it was 0.03-0.04R more
   optimistic than live. It adds reps only once it covers days the setup did NOT trade live (benched or pre-admission
   days).

## TEST results (scored once; 6 setups with 33+ sessions; W = 33)

| approach | configs | hit at session 15 | hit at session 20 | record so far (15 / 20) | avg R error at 15 / 20 (record so far) | verdict |
|---|---|---|---|---|---|---|
| b1 backtest prior + shrink | 304 | 5/6 | 6/6 | 2/6 / 3/6 | 0.202 / 0.276 (0.311 / 0.365) | = call-all-REMOVE |
| b2 replay-anchored | 182 | 5/6 | 6/6 | 2/6 / 3/6 | 0.177 / 0.255 | = call-all-REMOVE |
| b3 early trend (shape) | 128 | 5/6 | 6/6 | 2/6 / 3/6 | 0.194 / 0.220 | = call-all-REMOVE; trend shape has no signal |
| b4 machine learning | 63 | 5/6 | 6/6 | 2/6 / 3/6 | 0.198 / 0.230 | = call-all-REMOVE |
| b5 nearest peers | 768 | 5/6 | 6/6 | 2/6 / 3/6 | 0.196 / 0.248 | = call-all-REMOVE |
| b6 simple bands | 10,560 | 4/6 | 3/6 | 2/6 / 3/6 | 0.209 / 0.370 | worse than call-all-REMOVE; do not use |
| **E1 ensemble (majority of b1/b3/b5)** | 1 | 5/6 | 6/6 | 2/6 / 3/6 | **0.175 / 0.238** | = call-all-REMOVE; closest avg R at session 15 |
| **E2 ensemble (keep if b1 or b5 dissents)** | 1 | 5/6 | 6/6 | 2/6 / 3/6 | 0.175 / 0.238 | = call-all-REMOVE on the 33 panel |
| bar: call everything REMOVE | 0 | 5/6 | 6/6 | | 0.201 / 0.275 | |
| bar: today's C3-BAR2 shrunk score | 0 | 2/6 | 3/6 | | 0.221 / 0.305 | same as record so far |

Exact 95% ranges: 5/6 = 36-99.6%; 6/6 = 54-100%; 2/6 = 4-78%; 3/6 = 12-88%.
**Total configurations tried: 12,007** (6 approaches: 12,005; 2 pre-registered ensembles).

Right calls within each true tier:
- **33 panel at session 15:** REMOVE 5/5. CONTINUE 0/1 (MF3-open-flowsell-rsi5hi, missed by every method). No setup
  was truly LEVERAGE.
- **33 panel at session 20:** every TEST setup was truly REMOVE.
- **28-session robustness panel (15 TEST setups, sessions k+1..28):**
  - At session 15: E2, b1 and b5 scored 12/15, against 11/15 for call-all-REMOVE and 8/15 for the record so far.
    Each caught one good setup.
  - At session 20: E2 fell to 9/15, below call-all-REMOVE (11/15) and the record so far (10/15).
  - So the session-15 gain does not hold up.

TRAIN out-of-group check for the ensembles (10 TRAIN setups with 33+ sessions):

| ensemble | session 15 | session 20 | comparison |
|---|---|---|---|
| E1 | 7/10 | 8/10 | equal to call-all-REMOVE |
| E2 | 8/10 | 8/10 | its one extra hit at session 15 comes from b5's selection-optimistic CV-best config |

Full table, with the 28 and 35 panels, rank correlations and bootstrap ranges, is in `RESULTS.csv`. The chart is
`tier_hit_test.png`.

## What we could do with it now (suggestions only; nothing changed)
- **Fewer reps for likely-REMOVE setups:** the honest base rate is about 4 in 5. But no method can say *which*
  setup is the 1 in 5 that keeps earning: MF3-open-flowsell looked like a REMOVE at session 15 and continued.
  - Cutting reps early for everyone would cost those setups. That clashes with the **playing-time rule** (2026-11-03)
    and the **rule 26 guardrail** against early-kill verdicts below 15 active days / 30 trades. The guardrail is met at
    session 15 with 30+ trades, but the evidence still does not single out losers better than base rate.
  - **FOOTRACE-EXIT** (15 active days, 30 trades, avg R <= 0, w/o best <= 0, Day t <= -1.5) remains the right exit
    tool. Nothing here beats it.
- **More reps or leverage for likely-LEVERAGE setups:** no method found one. Keep **C3-BAR2**, the **promotion hold**
  and the arena gates as they are. Don't size up on a good first 15-20 sessions: the early record ranks the future
  backwards.
- **Useful now:** the backtest-prior avg R (b1/E1) is a better "expected avg R at session 33" than the record so far
  (error 0.18-0.24R vs 0.31-0.37R). It could be shown as a single plain *expected* number next to a setup, never as
  a verdict.
- Re-run this study when the panel reaches about 40 setups with 33+ sessions (late January or February 2027). The
  scripts here run unchanged on a new `shared/` build.

## Caveats
- **Tiny TEST set:** 6 setups on the 33 panel. Five are -FD twins.
- **Survivor panel:** it holds only setups that lasted 33 sessions.
- **Rule change inside the windows:** ARENA-U2 (2026-12-02: one rulebook, -2R per-setup stop on closed R in every
  account) falls inside most future windows, so early and late sessions ran under different rules. TRAIN and TEST
  share the same calendar.
- **LEVERAGE:** empty on the 33/35 panels.
- **Script paths:** the approach scripts point at the run's scratch paths (`.../ft2/shared`). Shared-data schema and
  scorer are copied to `data/`. Lots are not committed (size).
- **Prior study:** factory96_1220 (pre-live vetting vs the 40-session verdict) is a separate, earlier question.

Files:
- `PREREG.md`: ensemble pre-registration.
- `data/FT2_PREREG.md`, `data/FT2_README.md`: panel and tier definitions.
- `data/score.py`, `data/build.py`
- `approaches/*/NOTES.md` and `predict.py`
- `ensemble/ens.py`, `ensemble/chart.py`, and the E1/E2 predictions.
- `RESULTS.csv`
- `tier_hit_test.png`
