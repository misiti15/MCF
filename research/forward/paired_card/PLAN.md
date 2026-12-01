Educational only — not financial advice.

# PAIRED-CARD scoreboard — plan, FROZEN 2026-12-01 (research-only, no runtime change)

Owner, MCF Board 2026-12-01: **"REPORTS = go"** (5a) — journal-only paired reads on the live journals: RW 1.25x target
(existing wide_target log), L3 first-lot-only, SPREADFLOOR, LATCH-OPEN (the open-loss stop the owner did NOT choose,
kept as a what-if comparison). One report on 12-11. Source: exploration `sandbox/decisions/PAIRED-CARD/PLAN.md` and
`findings/dev_tactics.md` Proposal 1 (branch explore/2026-11-27). Nothing here acts on a trade.

## What (`card.py`, nightly after the close)

Every live lot of the 10 accounts (run kind paper/live; journal R = pnl_adj ÷ $ risk: live fills + LR8 fees) is
tagged with what each card would have done. `lots/<date>.csv.gz` per lot, `days.csv` per session.

| Card | What it would skip | Notes |
|---|---|---|
| **LATCH-OPEN** (what-if; not chosen) | a setup's later lots of the day once its closed + open R reaches −2R at a poll (the runner's per-lot after-cost marks, `polls/`) | the live rule from 12-02 is the −2R CLOSED latch; LATCH-OPEN's lots are those the open-mark version would add |
| **L3-FIRST** | repeat lots of the same L3-gap-slope\* setup and symbol in the session, among the lots LATCH-OPEN keeps | "L3 first-lot-only under LATCH-OPEN" (PRIOR_RESEARCH: L3 repeats worse than first lots, untested with LATCH-OPEN) |
| **SPREADFLOOR F6 / F8** | lots whose stop is < 6 / < 8 spreads (the lot's `spreadfloor_shadow` tag) | the spread is already in the live fill, so net R carries the spread term |
| RW 1.25x target | — | read from research/forward/wide_target/forward.csv (WT1), **descriptive only**: it failed the cycle-2 LIVE-L re-check and keeps its own frozen bar |

**Common base (the 12-02 rulebook):** lots that a −2R CLOSED per-setup latch would have skipped (accounts without one
before 12-02) are left out of every card's base, so 11-30 / 12-01 read like the sessions after.

## Window and report

Sessions **2026-11-30 .. 2026-12-11** (10), reported **once** after the 12-11 close (`card.py --report` refuses
earlier; no decisions from peeks). The 11-30 rows were computed once on 12-01 as the build's smoke test.

## Pass per card (pre-registered, from the plan)

(a) paired day-clustered t ≥ 2 in the bench direction (skip → ΔR > 0); (b) the sign holds without the best day;
(c) ≥ 60% of the affected setups improve, losers listed with size (remedy rule); (d) the effect within 2 SE of the
bench estimate (LATCH-OPEN: neveragain_1125 / latchopen_monday; SPREADFLOOR: spreadfloor_1127; L3-FIRST: none — the
L3REFIRE salvage is untested, so (d) is "n/a"). A card with t ≤ 0 is dropped. Skip cards are also compared with a
same-day, same-side random skip of the same count (2,000 draws), on net R.

Always reported: Testing H (was Primary) alone; the rule / config changes inside the window (12-02 rulebook: −2R closed
per-setup stop and −20R halt in every account; the ARENA moves; any 12-04 epoch change). Configurations: 0 new (each
card belongs to its own lineage). Graveyard lots are in the base but never quoted in owner-facing text.

    python research/forward/paired_card/card.py --date YYYY-MM-DD    # nightly after the close (idempotent)
    python research/forward/paired_card/card.py --report             # once, after the 12-11 close

Educational only — not financial advice.
