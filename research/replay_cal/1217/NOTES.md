# Replay vs live recheck, 2026-12-17 (held-out 11-17..12-16, every account)

*Educational only — not financial advice. This is a reporting job approved by the owner on 2026-12-17. No setup,
exit, risk or config change was made, and no orders were placed. Source name: **Session replay** (docs/GLOSSARY.md). Engine:
`python -m mcf.replay run --as-live --universe live --live-cal research/replay_cal/params_v2.json --fills costs`, the
same calibrated engine as the 11-17 check with the fixes listed below. No new simulator was written. R is after LR8 costs
on each side's own fills, using `research/replay_cal/score.py`, with targets unchanged from TARGETS.md. Scored once.
Full tables are in [SCORECARD.md](SCORECARD.md).*

## Window and coverage

- **Sessions:** 2026-11-17..2026-12-16. That is 21 sessions, minus **12-02 and 12-15**, whose session packs were
  published from a mid-session fetch (12:04 ET and 10:44 ET), so they hold only the morning. They were left out
  and named. That leaves **19 sessions**.
- **Accounts:** 9 (Testing H = `primary`, G = `testing`, A = `testing2`, Setup Generator, Testing B/C/D/E/F), giving
  171 account-sessions with no errors. The Graveyard was not replayed; `--graveyard` adds it.
- **Live side:** 13,386 live trades. **Replay side:** 14,034 replay trades.

## Answer first

| pooled, 9 accounts × 19 sessions | 12-17 (this check) | 11-17 check (11-02..16, 3 accounts) | target / tier |
|---|---|---|---|
| trade match (same setup + symbol + side + decision bar) | **94.2%** | 87.1% | 98% for 0.35, 95% for 0.2, else 0 |
| extra replay trades | **10.6%** | 26.2% | ≤ 2% |
| R bias, matched pairs (replay − live) | **+0.023R** [+0.017, +0.029] | +0.005R [−0.008, +0.018] | ±0.01R, never optimistic |
| total R | replay −1,806R vs live −2,063R (**+0.019R per live trade: rosier**) | +0.007R per trade | — |
| daily R correlation / sign agreement (171 account-days) | **0.991 / 87%** | 0.945 / 94% | ≥ 0.95 / ≥ 90% |
| skip-reason match (all live signals) | **90.2%** | 77.7% | ≥ 95% |

**No tier is reached.** The pooled match of 94.2% is just below the 95% line. Extra trades and optimism also fail,
so by `config/effective_sessions.json` the weight stays **0**. That file was not changed. Three accounts
individually clear 95%: Testing B 97.1%, Testing E 96.6% and Testing D 96.0%. The tier is a pooled measure.

**Per setup on the same sessions, the agreement is high.** Across the 201 setups with at least 10 live trades:

- median match 97.1%, median extra 3.2%
- 92 setups at ≥ 98% match, and 60 of them also at ≤ 2% extra
- 178 setups compared on avg R level: **Spearman 0.94** between replay and live
- the sign of avg R agrees for **88%** of them
- median gap 0.05R
- replay is rosier by +0.02R per trade on average

## Found and fixed during this run

The first pass gave pooled 66.1% match, 7.7% extra and +0.024R. That run is kept in the scratch outputs, not scored as
the result.

1. **Shallow clone, so the as-traded replay used today's account limits.**
   - The cause: `harness.config_at` found no config commit before any session up to 12-15, and it returned None
     without saying so.
   - The effect: the replay ran every older session with TODAY's account limits and risk switches. These are the
     latch on open R, the scaled halt and SHOCK-V, from 12-02/03, and they were not part of the frozen setups
     snapshot.
   - What the scorer saw: it showed "submitted → setup daily loss limit (open)" by the thousands.
   - The fix: the replay now fails loudly when the commit is missing. It also takes `risk` / `gates` /
     `strategies_exclusive` from the config as it was that session. `run.py` deepens a shallow clone past `--start`.
   - Spot check, Testing H 12-01: match went from 81% to 97%.
   - The 11-17 NOTES had already flagged this ("worth a guard"). It is now guarded.
2. **A partial session pack was replayed as if it were the whole day.** This is now detected from the pack's
   `fetched_at`, and the session is skipped and named.
3. **Engine robustness.** These changes affect wall-clock time and failure handling only:
   - the flatten close waited for real time (one session sat over 70 minutes)
   - a mask error in the LD1 breadth module failed whole Testing B sessions; it now falls back to the real code
   - two parallel replays raced on one priors temp file
   - the multi-account pool lost whole days when the OS killed a worker; the run now uses one process per
     account-session

## Where the remaining gap is

From `scorecard.json` `top_mismatch`, matched signals, live → replay:

- **Loss-stop cascades.** Live skipped a signal for the setup's −2R stop or the account's scaled halt, and the replay
  took it, or the other way round. Once one early trade differs, the per-setup −2R latch fires at a different moment.
- **Spread checks.** Recorded quotes from 11-18 cover only the symbols each account checked. Other quotes are still
  modelled.

Optimism is concentrated in the replay's *extra* trades, the ones live did not take: +0.16R on average in
11-17..12-01 (see research/src_value/1217). Matched pairs are close: +0.023R.

## What the orange (Replay) columns can and cannot tell you, in plain English

- **They can** show you, for any setup, what the live engine would have done on the same days with the same rules.
  - When the Replay avg R and the Live avg R are close (for most setups they are: median gap 0.05R, same sign 88% of
    the time), the live record is not a fluke of fills or glitches. The setup really behaves that way.
  - When they differ a lot, something was different live: a glitch, a halt, a missed fill or a spread skip. That
    setup deserves a look.
- **They also** give extra reps for days or names live skipped. But those extra trades are the rosiest part of the
  replay (+0.16R, while live on those setups later ran about 0) and they did not predict later live results at all
  (Spearman about 0, sign right 39%, which is worse than a coin-flip-style baseline).
- **They cannot** tell you which setups will do best next. Over the same two-week split:
  - Replay's ranking matched later live about as well as live's own earlier two weeks did: Spearman 0.11–0.15 for
    both, CIs spanning 0.
  - The October replay snapshot's level was about right (bias +0.006R), but its ranking was ~0.
- **So the rule:** read the orange band as a cross-check of the live record. Big gaps point to engine or execution
  problems. It is not a forecast and not a substitute for live reps.
  - Replay reads about 0.02R per trade too rosy. Shave about 0.04R per trade, which is the measured +0.023 plus the
    standard 0.02.
  - It counts 0 toward promotions until a pooled held-out check reaches 95% match.

## Rule / config changes inside the window (research/ledger.jsonl)

| date | change |
|---|---|
| 11-17 | SPYEXIT engine / WB4 copies, TSZ1 testing sizing, kill-flat |
| 11-18 | live quotes recorded |
| 11-19 | C3 batch (BAR2, EPOCH / BASE1, EXIT100, NS5) |
| 11-20 | footrace, RETIRE-R3 |
| 11-23 | burst brake + watchdog act |
| 12-02 | **ARENA**: one rulebook, 1R = 0.125%, −2R per-setup stop everywhere, SHOCK-V, top-30 priority |
| 12-03 | HALT-SCALE-1202: latch on open R, scaled halt |
| 12-07 / 12-10 | seat fills |
| 12-15 | Gen batch / moves |

The replay uses each account's setups and limits as they were that session, so these changes sit on both sides of
every comparison.

## Configurations

- 1 held-out replay run, scored once. The first pass carried the config bug above; it was fixed and re-run, and only
  the re-run is scored.
- Params unchanged (params_v2, fit until 10-30).
- Weekly continuation: `research/replay_weekly/run.sh` (RUN.md) appends new sessions and writes
  `research/replay_cal/weekly/<last session>/`.

Educational only — not financial advice.
