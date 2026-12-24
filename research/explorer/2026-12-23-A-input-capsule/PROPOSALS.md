# PROPOSALS — A2 session-input capsule (2026-12-23)

Educational only — not financial advice. Nothing here has been applied. For the coordinating session to file.

**P1. Repair the half-day bar files and stop it recurring (housekeeping; recommended first).**
store-bars should refuse a session that has not closed, and replace a stored file whose last bar is before the close. Re-publish 12-02 and
12-15 with that morning's universe and as-traded prices (a plain re-fetch today gets 6 and 1 symbols wrong by 3-10x and drops 288 and 154 names).

**P2. Make replays read the Testing H account file (housekeeping; recommended).**
`mcf/replay/harness.py` `config_at` skips `account_primary.yaml`. Replays of Testing H from 12-02 on ran with the wrong limits and should be
marked or re-run. Live trading is not affected.

**P3. Nightly input capsule, small version (owner decision; recommended after P1 and P2).**
- Holds: universe with borrow flags, setups, merged config, code commit, earnings, polls, quotes, that day's journal rows, job logs, plus the
  priors live actually used (copied that morning). Bars by checksum only.
- Cost: 4.6 MB per session (1.2 GB/year), or 17.6 MB (4.4 GB/year) with priors. Release files, no vendor cost.
- Buys: nothing gets lost, one checked file per day. **Does not buy:** a better match, or any effective-session weight.
- Options: A) with priors (recommended) · B) without priors · C) no.

**P4. Close a loophole in the effective-session table (owner decision).**
The 0.2 tier needs 95-98% match but has no limit on extra trades. Suggest adding "extra <= 2%", as the 0.35 tier has. Replay weight stays 0 either way.

**P5. Log the runner's place in its A-to-Z walk (ask first: near the rule 26 latency item).**
About 20 timestamps per poll. For replay accuracy only, not faster entries. It touches the live runner, so it needs a skeptic review. Prior result:
with live's own quotes the replay reaches 98.6% match but still 4.1% extra (this folder, t4_replay/test_scores.json).

Not proposed: any setup, exit, seat or weight change; storing rebuilt priors; relying on the separate borrow snapshot.

Backlog lines: none (no setup ideas came out of this study).
