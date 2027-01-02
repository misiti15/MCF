# Compass Gate: control addendum. FROZEN 2027-01-02 (before the 40-session score)

*Educational only. Not financial advice. Research only: no orders, no config change, nothing sent to the runner.*

Task WK-09 item 1 (research/week_review_1231/WEEKEND_TASKS.md). This file adds a **control** to the one score of the
Compass gate at 40 complete forward sessions. It changes nothing in RULE.md sections 1-5: the gate, the data, the R
definition, the half-day exclusion and the seven pass checks stay exactly as frozen on 2026-11-19 / 2026-12-01.
Control specifications tried: **1** (this one). No variant was scored or selected.

## 0. What was and was not seen when this was written (disclosure)

- **Not opened:** `forward.csv`, `days.csv`, `.cache/` or any other outcome file of this folder, and no `--score` run.
  This file was written from RULE.md, the code of `shadow.py` (column names and the `score()` function only) and the
  notes listed next. It was committed and hashed before anything else in this folder was touched.
- **Already tallied and seen (25 of the 40 sessions):** the running tally was printed nightly and is quoted in
  research/owner_inbox/2026-12-30.md and research/week_review_1231/REVIEW.md: since 11-20, 25 full sessions, 6,761
  blocked lots, avg -0.183R, sum -1,237R, session t -2.35, best day 32% of the saved R, Testing H -101.2R ungated vs
  -32.2R gated, "all 7 checks print true". The author of this control knew those figures. So the control is
  pre-registered for the 15 sessions still to come, and is **not** blind for the first 25. Both parts are reported
  separately at the score (section 5).
- **No control number of any kind had been computed** when this was frozen (no blocked-minus-kept, no mirror, no
  random draw, no per-setup table beyond the `setups_better / setups_worse` counts the nightly line already prints).
- **Exploratory, never part of any pass:** the entry-window split (entries before / after 13:00 ET, long / short
  exposure), including the "afternoon shorts" reading in the week review. It is reported at the score as a
  description only. It cannot rescue a fail, cannot narrow the gate, and any rule built from it is a new rule with a
  new freeze date and a new forward count.
- **No early score.** Nothing here is computed before the first nightly run with 40 complete regular sessions
  (half days excluded) from 2026-11-20. The nightly log keeps adding rows as before.

## 1. Why a control

Since the 12-02 rulebook most sessions were net losers in most accounts, and the gate blocks a large share of all
lots on a confirmed day. A large block of lots on losing days has a negative sum whether or not the Compass side
carries information. The seven checks ask "did the blocked lots lose?". The control asks the question that matters
for a gate: "did the blocked lots lose **more than the lots the gate kept, on the same days**, and more than an
equal number of lots picked without the Compass?"

## 2. Sample (identical to the score)

Rows of `forward.csv` for complete regular sessions (`days.csv` status starting `done`, half days excluded) from
2026-11-20, `blocked` in {0, 1}, `R` present. R as logged (LR8 costs in). Sessions = the first 40 such sessions.
A "lot" is one row.

- **Blocked** = `blocked == 1`.
- **Kept (same-window)** = `blocked == 0` AND `exposure != 0` AND a gate side was set at entry (`gate_side` not
  blank / 0). These are the with-Compass lots taken while the gate was on.
- **Eligible pool** = Blocked + Kept (same-window). Neutral instruments and entries before the gate was set are
  outside the pool (the gate never touches them).
- A session with no blocked lot or no kept lot is skipped in C1 / C2 and counted as "no reading".

## 3. The four control readings

**C1. Blocked minus kept, same days.** For each session d: `diff_d = mean R(blocked, d) - mean R(kept, d)`.
Report the mean of `diff_d`, its session t (t of the per-session values, `shadow.tstat`), the count of sessions with
`diff_d < 0`, and the same without the single most favourable session and without the top 2.
Control reading **C1 holds** if mean `diff_d` < 0 AND session t <= -1.5 AND it is still < 0 without the most
favourable session.

**C2. Mirror gate.** The mirror blocks the opposite lots: exposure == gate side (the Kept (same-window) set) and
keeps the counter-Compass lots. Report the mirror's blocked count, avg R, sum, session t and gated total, next to
the real gate's. Per session: `edge_d = sum R(kept, d) - sum R(blocked, d)` (R the real gate saves minus R the
mirror would save). **C2 holds** if total gated R (real) > total gated R (mirror) AND the session t of `edge_d`
>= +1.5.

**C3. Random same-count blocks.** Seed `numpy.random.default_rng(20270102)`. For each session, 1,000 draws; each
draw picks, without replacement and uniformly from that session's Eligible pool, as many lots as the real gate
blocked that session. Draw i across sessions (i = 1..1,000) gives one random "gate": its blocked sum and blocked avg
R over the 40 sessions. Report the real blocked sum's percentile among the 1,000, the random mean / 5th / 95th
percentile, and per session the real sum's percentile. **C3 holds** if the real blocked sum is <= the 5th
percentile of the 1,000 random sums (one-sided p <= 0.05). Secondary, reported only: the same with the pool = every
scored lot of the session (incl. neutral and pre-gate entries).

**C4. Per setup and per family, improved / worse.** Unit "setup" = (account, setup), as in `score()`; family as
logged. For every setup and family with >= 1 blocked lot: blocked count, blocked sum R (negative = the gate helps
it), blocked avg minus its own kept (same-window) avg. Counts: improved (blocked sum < 0) / worse (> 0), for all
and for those with >= 10 blocked lots; the R saved by the improved and lost by the worse; the 10 most helped and
10 most hurt by name. The same improved-share is computed for each of the 1,000 C3 draws, and the real share's
percentile is reported. **C4 holds** if setups improved > setups worse among those with >= 10 blocked lots AND the
real improved-share is >= the 90th percentile of the random draws.

## 4. How the control is read (fixed now)

The RULE.md section 5 verdict is computed first and stands on its own: a miss on any of its checks retires the
rule whatever the control says. The control never rescues a fail and never adds a pass.

If section 5 passes, the write-up to the owner carries one of these lines, decided only by the counts below:

| control readings that hold (C1-C4) | line in the decision write-up |
|---|---|
| 4 of 4, or 3 of 4 incl. C1 and C3 | "specific to the Compass side": the gate is put to the owner as a decision |
| 2 of 4, or 3 without C1 or C3 | "partly a losing-days effect": put to the owner as log-only / field-test in the testing areas, not as an account gate |
| 0 or 1 of 4 | "not specific": the blocked lots lost about as much as any same-size block on those days; recommendation = do not enable, keep as a log |

In every case it stays an owner decision (PROT-28, rule 26: whole-side / day-type gates), never enabled
automatically, never during market hours.

## 5. Reporting at the score

One table, three columns: **all 40 sessions**, **the 25 sessions tallied before this freeze** (first 25 complete
regular sessions from 11-20), **the 15 sessions after it**. Rows: the section 5 tallies, C1-C4. The line in
section 4 is decided on the all-40 column (that is the one score); the 15-session column is the only part that is
out of sample for this control and is shown next to it, with its session count, so the owner can see whether the
control reading depends on the sessions already seen. Exploratory block below the table: before / after 13:00 ET x
long / short exposure (count, avg R, session t), labelled exploratory.

Rule-change context inside the window (research/ledger.jsonl): ARENA / U2 rulebook from 12-02 (1R = 0.125% equity,
-2R per-setup stop everywhere), HALT-SCALE-1202 from 12-03, ROT-B8 / ACCEL-K12 / GY-MOVE-1228 from 12-28, new seat
fills 12-28..12-30. R stays comparable across them; account mixes do not.

The control is computed by a separate script (`control.py`, to be written against this file; it reads
`forward.csv` / `days.csv` only, and refuses to run before 40 complete regular sessions).
