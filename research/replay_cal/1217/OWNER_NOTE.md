# Owner note — replay weight after the 12-17 recheck (proposal only, nothing changed)

*Educational only — not financial advice.*

**Result.** Session replay matched live on **94.2%** of trades. The window was 11-17..12-16: 9 accounts, 19
sessions, 13,386 live trades. On 11-17 the match was 87.1%.

**Tier.** No tier is reached:

- 95% match is needed for the 0.2 tier.
- Extra trades were 10.6%. The 0.35 tier needs ≤ 2%.
- Replay reads **+0.023R per trade rosier** than live, so the "never optimistic" test fails.

The weight stays **0**. `config/effective_sessions.json` was **not** edited.

**Proposed for your yes / no.** Refresh only the *measured* numbers in that file's `replay` block. The weight stays 0.

```json
"replay": {"match": 0.942, "extra": 0.106, "optimism_r": 0.023,
           "measured": "2026-12-17 held-out 11-17..12-16 (9 accounts, 19 sessions; 12-02 / 12-15 partial packs out), research/replay_cal/1217/SCORECARD.md",
           "note": "below the 95% tier -> weight 0; haircut 0.043R if shown. Re-checked weekly (research/replay_weekly)."}
```

With that change, the replay columns would carry a haircut of 0.043R per trade (+0.023 + the standard 0.02),
instead of today's 0.027R.

**What would earn the 0.2 tier.** About 1 more point of pooled match. The gap left is mostly:

- loss-stop cascades: once one early trade differs, the −2R latch fires at a different time
- spread checks on symbols without a recorded quote

The weekly job re-scores this every Saturday. If a later pooled held-out window reaches ≥ 95%, the job raises it here
again. It never changes the config itself.

**Ops item, separate.** The store-bars workflow published the 12-02 and 12-15 session packs from mid-session fetches
(12:04 / 10:44 ET). Those two days cannot be replayed until complete packs exist. The release policy never overwrites,
so a re-publish would need a new asset name or an owner OK.
