# Session replay vs Live: how close is it, and can it judge a brand-new setup? (factory study, 2026-12-18/19)

*Educational only — not financial advice. Research only: no setup, config or live-path change was made. Engine: **Session
replay** (mcf/replay, calibrated livecal params_v2, LR8 costs on the replay's own fills via research/replay_cal/score.lots).
Live = closed live lots (run 1, LR8 `cost_r_lr8`, identical signals once) from the 10 account journals as of 2026-12-18.
Locked block never read. No new simulator: the never-live runs call `harness.add_setup` + `harness.run_session`.*

## Answer first

1. **Replay reproduces live well on the sessions a setup actually traded** (weekly as-traded refresh, docs/live/replay.json,
   11-17..12-17, 187 setups with ≥ 10 live trades): trade-weighted match **94.4%**, extra trades **10.7%**, per-setup
   median match 97%, R bias +0.017 (median) / +0.022 (mean), optimistic. Per-setup replay avg R vs live avg R on the
   same sessions: **Spearman 0.94**, sign agreement 90%. 83 / 187 setups already ≥ 98% match; 53 meet both ≥ 98% and ≤ 2%
   extra. This is *fidelity*, not prediction: same days, same setup.
2. **But a never-live replay does NOT predict a new setup's first live trades — and neither do the first live trades
   themselves.** 43 setups first live 11-17..12-09 were replayed alone on the 6 sessions *before* their first live day
   (25 sessions run, 0 errors). Over 30 setups with ≥ 10 replay trades:
   | earlier number | later truth | setups | Spearman [95% CI] | bias (src − live) | sign hit / naive |
   |---|---|---|---|---|---|
   | never-live replay | live first 30 trades | 30 | −0.26 [−0.63, +0.19] | **+0.25R** | 43% / 63% |
   | never-live replay | all live to date | 30 | −0.27 [−0.62, +0.16] | +0.19R | 33% / 87% |
   | — GEN brand-new (screen data ends 10-07 → clean) | live first 30 | 9 | +0.02 [−0.72, +0.80] | +0.11R | 67% / 67% |
   | — GEN brand-new | all live | 9 | +0.20 [−0.58, +0.98] | −0.04R | 56% / 78% |
   | — tuned copies (WB / RQa / ULT) | all live | 21 | **−0.55 [−0.78, −0.13]** | **+0.29R** | 24% / 90% |
   | live first 30 trades | live after them (same 25 setups) | 25 | −0.10 [−0.50, +0.35] | — | 48% / 64% |
   | live first 30 trades | later live, ALL setups since 10-06 | 156 | −0.07 [−0.23, +0.08] | — | 61% / 75% |
   | live first 100 / 200 trades | later live | 93 / 61 | +0.06 / +0.16 (CIs span 0) | — | 69% / 79% |
   | live first 8 / 15 sessions | later live | 121 / 73 | +0.03 / −0.18 (CIs span 0) | — | 68% / 70% |
   Mean absolute error vs live-all: raw replay 0.34R, replay shrunk n/(n+150) toward −0.10: 0.18R, flat prior −0.10: **0.16R**.
3. **The big lesson for the factory:** live R per setup has almost no short-run persistence (first 30 live trades span a
   median of only 4 sessions). "Almost equal value to live testing" is a low bar for 30 trades — and replay can already
   meet it on *level* for clean new setups (GEN bias −0.04R vs all live) — but nothing measured here (replay, 30 live
   trades, 8 live sessions) ranks setups yet. Persistence only starts to show around 200 live trades (ρ +0.16, CI spans 0).
4. **What replay DOES predict well: activity.** Replay trades/session vs live trades/session: Spearman **0.62** (43
   setups). Day-gated setups that replay 0 trades on 6 sessions (4 setups) also start slowly live. Useful for rep planning
   (how long until 15 active days / 30 trades) and for spotting starved / dead setups before they take a seat.
5. **Tuned copies are the danger zone.** Workbench/RQa/ULT copies replayed on the sessions they were tuned/selected on
   look +0.29R rosier than their live record, and the ranking is *inverted* (ρ −0.55): the tune fitted those sessions
   (regression to the mean). A copy's replay counts only on sessions AFTER its tune date.

## Where replay and live still differ (as-traded, 11-17..12-17)

- Pooled missed live trades 5.5%, extras 10.6% (≈ PR #325 recheck 94.2% / 10.6% / +0.023R; the held-out 11-02..16 run
  was 87.1% / 26.2%). Recorded quotes (from 11-18) removed the spread gap: the extras no longer track the live
  spread-skip share (ρ 0.05; quartiles of spread-skip share have extras 12.9 / 10.7 / 10.4 / 9.2%).
- **Biggest remaining driver = shortability.** Live skipped 6,210 signals "not shortable/ETB" in the window (14.7% of all
  live skips). Per setup, the share of live "not shortable/ETB" skips correlates with replay extras ρ **+0.44** and with
  match ρ −0.35. The replay uses the session's universe.csv flags (its borrow-list load fails → per-symbol can_short),
  not the intraday ETB state live saw. Other skip classes barely relate: latch ρ +0.16, caps +0.12, cost filter −0.14,
  burst 0.0, spread +0.05.
- Concentrated in the opening-window gap families: L3 gap-slope (8 setups: 90.3% match, 17.7% extra, bias +0.07R),
  RW gap-down shorts (RW3 +0.11R, RW7 15% extra), ULT-05, CWT14 pdl (extras 20-28%). Top 15 setups = 50% of missed
  trades and 55% of extras. Dropping the worst 31 setups only lifts the rest to 96.5% / 5.6%: the gap is broad, not a
  few broken setups. By account: Explore 1 best (97.2% / 6.8%), Primary/Testing H worst on extras (17.9%).
- Short side worse than long (94.4% / 12.2% vs 95.6% / 7.2%); rare setups (< 1 trade/session) have the most extras (15.9%).
- Sessions 12-02 and 12-15 are still out (partial packs) — re-fetch those packs after the close to put them back.

## What it would take to reach ≥ 98% match / ≤ 2% extra (the 0.35 tier)

1. **Record shortability per signal** (like quotes from 11-18): log ETB / can_short live saw at each short decision, and
   let livecal read it (biggest single lever, ~+0.44 rank link to extras).
2. **Replay the cascade from live state:** per-setup −2R latch / account halt / burst brake depend on earlier fills; seed
   the replay with live's realised R path (or score match only up to the first live/replay latch divergence).
3. **Re-fetch partial packs** (12-02, 12-15) and keep the 16:05 ET fetch guard.
4. Opening-window names (L3, RW gap-downs): record the open-auction/first-minute quote; these carry most of the rest.
   Honest estimate: 1+3 should reach ~96-97% / ~6%; 98% needs 2 and 4 as well. Not shippable from research (live-code
   changes → backlog / owner).

## Replay for brand-new setups (the factory question)

- **It works mechanically today**: `harness.add_setup(cfg, name, block=...)` + `run_session` on any session pack (packs
  exist from 2026-10-06, ~14 MB each). Cost ~7-14 CPU-minutes and ~1.4-3 GB RAM per session for the full live universe,
  almost independent of how many setups ride along — so batch dozens of new setups per session (I used 5-20). With the
  account halt and SHOCK-V turned off (one setup's losses must not cut another's session); per-setup −2R latch, burst
  brake, cost filter, caps and fills kept. 40 sessions ≈ 6-8 CPU-hours for any number of new setups.
- **What to use it for (recommended factory stage, all comparison-only, weight 0 per SRCV1):**
  (a) activity forecast → expected days to 15 active days / 30 trades; (b) "is it alive / does it fire as designed"
  gate (0 replay trades in 6+ sessions = rare lane / shadow lane, not a full seat); (c) a level check with a fixed
  haircut — clean GEN: replay ≈ live level (−0.04R); tuned copies: subtract ~0.3R or use only post-tune sessions;
  (d) shrink: n/(n+150)·replay + 150/(n+150)·(−0.10) — never rank on raw replay R.
- **Not for**: ranking new setups, admission verdicts, or counting toward On Deck / promotion minimums.
- The real route to "near-live value" is **Shadow** (live-time decisions, conservative fills B) in parallel for every new
  setup the day it is generated; replay is the cheap back-fill of the last ~20-40 sessions.

## Caveats (read before using any number)

- Never-live replay ran in today's Setup Generator config (limits, poll log of `gen`, recorded quotes of Gen), not each
  setup's later live account; setups batched per session; account halt off. Live then traded under ARENA rules from
  12-02 (Epoch 4: 1R = 0.125%, −2R per-setup latch everywhere) and earlier latch/caps changes (research/ledger.jsonl),
  so replay and live windows straddle rule changes.
- Small samples: 6 pre-admission sessions per setup (median 42 replay trades); 9 clean GEN setups only. First-30 live
  trades cover a median of 4 sessions (day-clustered noise). CIs are bootstrap over setups (1,000 resamples).
- Configurations tried: 1 never-live design (K = 6 sessions, halt off), scored once; one validation day (12-09, then
  rerun with halt off) used only to check the pipeline. As-traded numbers are the existing weekly refresh (not rerun).
- The 1217 per-setup recheck files (research/replay_cal/1217) are not on any branch; per-setup numbers here come from
  docs/live/replay.json `meta.live_same_sessions`.

## Files

- `per_setup_1217.csv` — every setup: replay vs live same sessions (match, extra, avg R), family, account, live skip shares
- `neverlive_vs_live.csv` — 43 setups: pre-admission replay (sessions, trades, avg R, w/o best day) vs live first 30 / all / later
- `neverlive_summary.json` — the comparison table above; `live_earlier_vs_later.csv`, `live_first30_vs_later.csv` — live persistence
- `live_skip_reasons_1117_1217.csv`; `runs_A/`, `runs_B/` — replay outputs per session (signals, trades, summary, stats)
- `scripts/` — live.py (journal loader), newsetup_replay.py (driver on the existing engine), analyze.py, loop*.sh

Educational only — not financial advice.
