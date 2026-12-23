# PREREG — A2 session-input capsule pilot (Explorer-A, written 2026-12-23 ~17:30 ET)

Educational only — not financial advice. Research only: no orders, config, setup, exit, seat or workflow changes.
Engines are named: **Live** (paper, run 1), **FASTSIG-KA** (fastval_1222 lone-setup engine, quote-blind to the setup's own
family), **FASTSIG-LEAK** (same engine fed live's own quotes; ceiling only, never a result). LR8 costs in every R.

**Question.** If every input live used is archived each night, (1) what does that cost, (2) does a replay run only from the
archive work, and (3) does its trade match with live rise above 95% (extra <= 2%) for a setup that live did NOT record quotes for?

## Seen before writing
- fastval_1222 (report, KNOWNANSWER, TIMEMACHINE, CAPSULE_SPEC): KA lots 89.6% match / 11.6% extra; ~60% of the gap is the spread
  check; SIP at the decision second agrees with live's gate 90.4%, at live's own fetch second 97.7%; median lag 51 s.
- Structure only: row counts per day of quotes / polls / trades / signals, branch sizes, pack sizes and first / last bar. The release
  packs 1min-2026-12-02 and 1min-2026-12-15 stop at 12:02 and 10:43 ET (known since factory_1218, still not repaired); full ones
  were re-fetched to scratch, plus 12-23. No match, gate or R figure has been computed.
- Every quote row has the quote's own time (`qts`) and its age (`age_s`), so live's fetch second = qts + age_s is observable.

## Why recorded quotes alone cannot be the answer
Live records quotes only for signals that seated setups produced. A new setup has no rows. Feeding a setup its own recorded quotes is
the leak fastval found. The honest use of the capsule is the **clock**: which second live reached each place in the poll's order queue.

## Data split
- Sessions with recorded quotes: 11-18..12-23 (25). **CAL (20)** = all except the five below.
- **TEST (5) = 12-02, 12-15, 12-21, 12-22, 12-23**: no replay study has scored these (packs were partial or not yet published).
  Scored once, after the clock is frozen on CAL. 12-02 is the first ARENA day; show TEST with and without it.
- Graveyard is outside the match cover (as in fastval) but inside the size census.

## Tracks
- **T1 capsule build (INFRA).** Build one capsule per session for at least the 5 TEST sessions + 3 CAL sessions: bars, daily bars, priors,
  universe, setups, merged config, code sha, earnings, polls, quotes, borrow, journal slice, manifest with sha256. Report MB per item,
  build seconds, projected GB / year, and a completeness table for all 25 sessions (item x session, missing / partial flagged).
  Compare plain with de-duplicated (polls across accounts) storage.
- **T2 input audit (INFRA).** Read the live runner / prep / broker paths and list every external input a decision can depend on;
  mark each recorded / rebuildable / lost, with code line, and what it could change.
- **T3 clock (primary statistic = gate agreement).** Fetch second = decision + lag. Lag models, fitted on CAL, own family always hidden:
  K0 lag 0 (fastval KA) · K1 constant = CAL median lag · K2 capsule clock: interpolate from OTHER families' recorded fetch
  seconds in the same account + poll, by queue position; fallback K1. Queue position may use only what a replay knows
  (the runner's own processing order). Gate = runner spread rules (30 bps, 25% of stop distance). Quote = Alpaca SIP NBBO at that second.
  Reference (diagnostic): K* = live's true fetch second. Sample: all TEST rows with a recorded quote, up to 120 per account-session on CAL.
  Selection on CAL: higher gate agreement, ties (0.3 pt) to the simpler.
- **T4 end to end.** FASTSIG-KA on TEST, driven **only from the capsules**: arms KA-K0 (fastval's engine as is), KA-K1, KA-K2, and LEAK
  (ceiling). Population: every non-Graveyard parent enabled in the frozen setups that FASTSIG can run; if time is short, whole sessions are cut, never
  setups by result. First prove the port: reproduce at least 100 fastval CAL setup-sessions' lot match within 1 point, or explain.
  Also run >= 20 setup-sessions twice, from the capsule and from the live branches: outputs must be identical.
- **T5 what is left.** On TEST, split missing and extra lots by cause (spread gate, book, no signal, timing, borrow, cost filter), for the
  chosen arm and for LEAK. This gives the most any archive could fix.

## Pass bar
- **PASS**: chosen arm (frozen on CAL gate agreement) on TEST has lot match >= 95% AND extra <= 2%, the same scorer as fastval
  (setup + symbol + entry within 2 min), all scope, independently reproduced.
- **PROMISING**: chosen arm beats KA-K0 by >= 2 points of (match − extra), better on at least 4 of 5 sessions, but misses PASS.
- **FAIL** otherwise for the match claim. The capsule itself gets a separate INFRA verdict (size, cost, completeness, determinism).
- Session-clustered intervals with 5 clusters are weak: always print the five daily values and leave-one-out.
- R bias (all trades, matched) and setup-level sign are reported, not used for selection.
- LEAK >= 95% does not count as success. No conclusion about any setup's quality comes from this study.

Planned configurations: T3 4 (K0, K1, K2, K*), T4 4 arms, T1 2 layouts = 10. Every extra is labelled [added] and counted.

## AMENDMENTS (critic, 2026-12-23 ~17:35 ET, before any match / gate / R figure was computed)
Structure only was read (code, columns, counts, pack metadata, published fastval files). Where these differ from the text above, these bind.

**A1. TEST is not all fresh (correction).** fastval r4 DID score 12-02 and 12-15 (they are in `r4/knownanswer/out/sig_by_day_*`; its
T2g lag of 54.92 s was also fitted on 11-17..12-17 live lags). Only **12-21, 12-22, 12-23 (TEST-FRESH)** are unscored.
- TEST stays 5 sessions, but PASS must hold on TEST **and** on TEST-FRESH alone. PROMISING also needs the gain in (match − extra) to be
  > 0 on TEST-FRESH pooled. Always print TEST, TEST-FRESH, and TEST without 12-02.

**A2. Inputs for the refetched packs.** The refetched 12-02 and 12-15 1min packs used the **12-23** universe (look-ahead and survivorship):
288 / 154 symbols that have bars in the original partial packs are absent from them.
- Never take the universe from pack metadata, and never let a missing universe fall back to it silently. Universe + shortable / ETB flags =
  the account's universe.csv **built on the morning of D** (`built_at` date = D, before 09:30 ET), found through the commit history on GitHub
  (GET), checked against `n` in that day's poll log. If absent, use the last one committed before D's open and flag it. fastval used the
  latter, so this may move K0 away from fastval; all arms share it.
- Refetch the missing symbols' 1-minute bars before building the 12-02 / 12-15 capsules. Report symbols still missing.
- Priors: only daily bars dated < D. For 12-02 / 12-15 use the original 1day packs (refetched prior-day closes differ for 6 / 1 symbols).
- The local clone is shallow: history lookups (`live_universe`, `shortable_on`, `config_at`) return None or raise. The capsule must hold
  the resolved file and its commit; every engine input is asserted present, and a missing one stops the task.
- The frozen book, halt times, ETB skip list and live signals must be rebuilt to include 12-21..12-23. fastval's tables end 12-18 and an
  absent day is read as "empty book, no halt" without an error. Assert > 0 rows per TEST account-session, or explain.
- Borrow snapshots are missing for 12-02 and 12-15 (previous: 11-30, 12-14) and several are taken after the open (12-16 16:40 ET).
  Use the last snapshot taken before D's close, record its time, mark these sessions "borrow stale". Same for all arms.

**A3. Fetch second (checked in runner.py `_quote` / `_realism` / `_crosscheck` / `_record_quote`).** Each live decision makes its own
quote request; nothing is reused between live rows of a poll (only Shadow reuses quotes). age_s is computed right after the reply,
rounded to 0.1 s and **clipped at 0**, so qts + age_s = reply time to ~0.1 s, and is only a lower bound when age_s = 0 (8.7% of quoted
rows, 5.6% on non-Graveyard TEST). Those rows stay in; K* agreement is also shown without them. Rows without a bid never fetched: they are not anchors.
- Lag = (qts + age_s) − t. K1 = median over all CAL non-Graveyard quoted rows, one number. Never use the published 51 s or 54.92 s for K1.
- All arms look up the SIP quote as of the fetch time floored to the second (as fastval). K* uses the same floor.

**A4. K2, exactly.** Inputs allowed: the recorded poll clock; for OTHER families in the same account and same poll `t`, their quoted rows
(symbol, side, setup, t, qts, age_s); as-traded config order. Family = fastval `root()` (strips -FD / -WB / -RQ).
- Position = (symbol A-Z; then longs before shorts where `longs_first_on_ties` is on that day; then as-traded setup order). Not allowed:
  the target's row number in the quote log, its order / fill time, its status, the number of own-family rows, or any other own-family row.
- Between two anchors: evenly spaced by the number of the replay's OWN predicted signals between them (T3 treats each row alone: midpoint).
  Only an earlier anchor: anchor + s. Only a later anchor: anchor − s, not below t. s = CAL median gap between consecutive quoted rows of a
  poll. No anchor: K1. No other tuning.
- Coverage limits K2: only 40% of non-Graveyard TEST quoted rows (25-48% by day; CAL 56%) share a poll with another family. Report gate agreement and lots
  separately for "anchored" and "fallback" rows, with their shares.
- **Never-seated caveat:** these setups WERE live, so their own orders (~4.7 s each) already sit inside the neighbours' recorded times.
  K2 is therefore an optimistic proxy for a setup that was not live. Report the share of K2 rows with a live own-family quoted row between
  or beside the anchors, and agreement without them (diagnostic only). The claim for "a new setup" must carry this caveat.

**A5. T3 scoring.** Non-Graveyard only. Same rows for every model. Both sides use the same formula (30 bps; 25% of |ref − stop|, that day's
config) on the recorded ref / stop. Pure SIP: no other-family recorded quote is substituted. A row with no SIP quote counts as a disagreement
for that model. CAL sample = up to 120 rows per account-session, seed 20261223, drawn before fetching.
- Always print "always pass" agreement, the recorded skip rate, both error directions, and the session-equal mean. Not comparable with
  fastval's 90.4%, whose sample included Graveyard.
- Selection = pooled CAL agreement among K0 / K1 / K2 (K* never eligible). Simplicity order K0 < K1 < K2: take the simplest within 0.3 pt of
  the best. Write the choice, K1, s and script hashes to `frozen.json`, and have it committed, before any TEST gate or lot figure.

**A6. T4 arms differ only in the quote time.** Same capsule, code (decafa46d4), symbols, book, borrow, VA −0.036R and T2g entry time
(decision + 54.92 s) in every arm. Using the clock for entry times is [added], counted, never the verdict.
- Other-family recorded quotes for the same symbol and decision second keep fastval's precedence in every KA arm; count their use.
- Symbols: full prefilter for all TEST tasks (no keep-lists: none exist for 12-21..12-23), and never symbols taken from live journals.
- params_v2 was fitted to 10-30 only: no TEST leak. It is still a silent fallback for a missing SIP quote, so count its use per arm.
- fastval's book hides only the exact setup, not its -FD / -WB twins, and halt times include the setup's own effect. Count own-family lots in
  the book; if > 0, also report without them. The book is live's: results are for a setup added beside that book, not a full account replay.
- LEAK as fastval: own quotes, then the params_v2 model (not SIP), so it is **not a true ceiling**. T5's "most any archive could fix"
  must use LEAK with SIP at the chosen clock as fallback ([added], 1 configuration).
- Tasks (non-Graveyard, enabled): 169 / 176 / 182 / 182 / 182 = 891. Setups FASTSIG cannot run are listed with their live lots; show match with
  them out of the cover and with their lots counted as missed. An errored task is never dropped silently.

**A7. Port check.** fastval's per-setup-session lots are not in the repo, so "lot match within 1 point" cannot be tested as written.
Instead: 12-16 and 12-18, all fastval parents, per-day signal match and extra within 1 pt of the r4 `out/sig_by_day_KA_{CAL,HOLD}_parents.csv`
(>= 100 setup-sessions). This uses fastval's own input rules (prior-commit universe, 54.92 s, K0), not A2's. If it misses, T4 is labelled
"port not proven" and cannot PASS. Lot match on those days is printed without a claim.

**A8. Scorer.** Live truth for TEST = run_id 1 only, LR8, deduped as `r4 live_prep.py`, from the 12-23 journals; pin the branch commits.
`score_method` defaults to its 24-setup list: use `score_named` with the full task list, scope all, and a cover of (account, date) pairs.
Setups with no live lots stay in, so their engine lots count as extra. Pairing ignores the account; no non-Graveyard setup-day sits in two
accounts, so this does no harm (assert it).
- PASS uses unrounded pooled match and extra. "Independently reproduced" = a second agent re-scores from the saved lots with its own matching code.
- If the frozen choice is K0, there is no clock gain and the match verdict can only be PASS or FAIL.
- **Credit to the archive:** K1 needs no nightly quotes. If K1 is chosen, or K2 does not beat K1 on TEST (match − extra), the report must say
  recorded quotes added nothing to the match. LEAK, K* and T5 never change the verdict.
- Two identical runs prove determinism, not correctness. The capsule run must be done with git and network access to the live branches
  blocked (SIP cache excepted), and SIP quotes it needs must be counted as a capsule input and sized.

Planned configurations now: T3 4, T4 4 + 1 [added] LEAK-SIP, T1 2 = 11.
