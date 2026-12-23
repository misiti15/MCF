# PREREG — accel r2 / shadowrepair (shadow-only fidelity repair, OFFLINE) — 2026-12-22

Educational only — not financial advice. Research only: no runner, repo, config or live writes.

Written BEFORE any attribution, match or bias number of this track was computed. Already known (from r1/shadowcap and
its verifier, not re-derived yet): shadow-only (`only` mode, Testing A = testing2) matches 32.4% of the same setups'
Live trades on the same days (36% by-setup test part, 24% after 12-02), extra 31%. Looked at so far (schemas / inputs
only, no outcomes): shadow.py and runner.py on the code branch (decafa46d4), journal schemas, the skip-reason
vocabulary of testing2 live signals, one poll-log line, one setups/<day>.json snapshot, one quotes log line.

## Feasibility statement (fixed now)
An EXACT replay of the `only` path is NOT possible from recorded inputs: the data branches keep poll metadata (time,
fetch ms, symbols without bars), per-day setups/universe snapshots, quote-check logs and the journals, but NOT the
1-minute bars / contexts the strategies saw. Re-fetching bars for ~5,000 symbols x 24 sessions is far over the disk
budget (~200 MB/agent, 2.2 GB free). So this track does an EVIDENCE ATTRIBUTION of every miss and every extra from the
recorded rows, not a replay. Where evidence cannot decide a cause, the row is "unattributed" and counted as such.

## Test bed
The fast-lane setup-sessions: (setup, day) with a testing2 run-3 `shadow_session` marker of mode `only`, that were
seated live (truth seats.csv, seated==1) in another account the same day. Live = run 1 trades from truth trades.csv
(LR8 after costs, deduped as truth). Shadow = testing2 run 3 `only` rows (fills B). Match = same setup, day, symbol,
side, decision minute within +-2 min (r1 rule), greedy nearest.

## Causes, classified per unmatched Live trade (waterfall, this order, first hit wins; also reported multi-label)
1. (a1) PARAMS: the strategy block the `only` copy was built from differs from the block live ran. Rebuilt from the
   setups/<day>.json snapshots: shadow block = extra_strategies() pool rule (host testing2 cfg strategies override the
   sorted account overlays' first occurrence); live block = host account snapshot. Behavioural keys only (keys
   enabled, from_*, former_*, note/notes/why/added/source/batch/origin/label/rotation metadata ignored; the ignore
   list is written in attrib.py and every differing key is listed in the output).
2. (a2) CONTEXT / UNIVERSE: the universe or live-gate block of testing2 differs from the host's in a way that removes
   this symbol/time (universe block keys, live.no_entry_before, shorts block), OR the symbol had no bars in testing2's
   poll at that minute (poll log `none` list), OR no testing2 row of ANY run/setup ever mentions the symbol that day
   while the host's universe differs. Evidence-based only.
3. (c) ETB: an `only` row for the same setup/symbol/side that day skipped "not shortable/ETB".
4. other shadow skip: an `only` row for the same setup/symbol/side within +-5 min skipped for any other reason
   (realism: spread / cost filter / quote / size; shadow's own setup loss latch; missed stop trigger; before 09:50).
5. (d) ALIGNMENT: an `only` entry for the same setup/symbol/side that day, but > 2 min from the live decision minute.
6. (b) POLL: no testing2 poll started inside the minute after the live decision bar closed (the market signal is
   only valid while its bar is the latest), OR the poll there was not a scanned `only` poll (throttle every 2nd poll,
   deadline deferral / in-scan cut), inferred from (i) polls carrying any `only` row = scanned, (ii) parity within a
   job run. Undecidable polls are reported as "poll unknown".
7. unattributed.

## Extras (unmatched shadow-only entries), classified
(e1) host Live signal for same setup/symbol/side within +-2 min was SKIPPED by burst brake or setup daily loss latch;
(e2) skipped by an account-resource reason (shadow.RESOURCE_REASONS); (e3) skipped by another reason (realism, ETB,
cost filter: different quote/spread at a different moment); (e4) host Live signal entered but at > 2 min;
(e5) no host Live signal at all -> params/context difference (as 1-2) or unattributed.

## Hold-out (days)
Classifier rules, ignore lists, tolerances and the waterfall order are fixed on DESIGN days (lane days before 12-08).
Scored once on HELD-OUT days 12-08..12-21. Per-setup by-setup test part (truth split.json) reported beside.

## Repair projection and target (pre-registered)
"Repaired match" for a fix set = (matched + Live trades whose cause is in the fix set) / Live trades: an UPPER BOUND
(assumes the fix recovers every such trade and introduces no new extras); labelled projection, never measured.
"Repaired extra" = (extras not explained by the fix set) / (shadow entries - removed extras).
Target for the 0.2 tier: match >= 95% and extra <= 2% on held-out days; 0.35 tier: >= 98%, extra <= 2%,
|bias| <= 0.01R and not optimistic (one-sided t < 1.645), per config/effective_sessions.json.
If even the upper bound with ALL fixable causes misses 95% on held-out days, the verdict is "a fixed only-path cannot
reach the 0.2 tier from these causes" (firm negative). If the upper bound reaches it, the verdict is "possible, not
measured" (firm=false for the repair; the attribution itself is firm if held-out shares are stable).
Bias: mean (shadow R - live R) over matched pairs, day-clustered t (per-day means), held-out days; per-setup bias
spread: share of setups (>= 3 matched pairs) with mean bias > 0.

## Scan cost (per setup per scanned poll)
From testing2 poll logs: poll-start gaps during overrun stretches (gap > 62 s, i.e. the poll itself set the gap);
scanned polls identified as in cause 6; cost = median(gap after scanned poll) - median(gap after unscanned poll) on
the same day, divided by that day's number of `only` setups. Cross-check: inversion of the EMA snapshot. Reported per
day with the spread; machine = GitHub runner (recorded), not this box.

## Configurations
Counted in results.json (each tolerance / order variant = one config). Primary config = the one above.

## AMENDMENT A1 (written after the DESIGN-day run, BEFORE any held-out scoring)
Seen on design days (< 12-08): match 41.5%; the misses are dominated by the poll cause, and "scanned" inferred from
a poll carrying ANY `only` row is circular (the setup's own row). Changes, fixed now for the held-out run:
1. Scan proven = a poll whose latest bar == the live decision bar carries an `only` row of ANOTHER setup.
   Throttle likely = no such poll, and within +-10 polls of the day's poll index >= 2 other-setup scan polls all of the
   opposite parity (every-other-poll throttle). No poll whose latest bar == the decision bar = "no poll on bar"
   (loop overrun / stall). Else "unproven" (throttle, deadline deferral or in-scan cut cannot be told apart).
2. PRIMARY REPAIR METRIC (measured, not an upper bound): Live-trade match rate on decision bars where the scan is
   PROVEN = what the current `only` code reproduces when it actually runs on the right bar. This is the estimate of a
   fixed poll path (scan every poll, poll every bar). Its residual misses are the non-poll causes.
3. Repaired extra = extras left after removing e1 (burst brake / setup latch: fix = mirror them) and e2 (account
   resources: excluded by the repo's own calibration rule), over (only entries - e1 - e2).
4. Tier verdict uses config/effective_sessions.json exactly: partial 0.2 = match >= 95%; calibrated 0.35 = match >= 98%,
   extra <= 2%, |bias| <= 0.01R, not optimistic (t < 1.645). Scored once on held-out days 12-08..12-21, with a
   setup-cluster bootstrap 95% CI on the proven-scan match (2,000 draws, seed 20261222).
Configs so far: 2 (design run with the circular scan rule; design run with A1).
