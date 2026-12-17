Educational only — not financial advice.

# Guild review — outside consultant, 2026-12-17

Owner, USAGE1 card, 2026-12-17: "keep", plus "Re work the guild to ensure it helps. Have a consultant come in and improve
guilds efficiency. Its basically done nothing."

This review is diagnosis and a proposal only. Nothing was changed: no scheduled task, config, Guild file or PR. Every
change below goes back to the owner as a decision. Rule 26 lists "extra Guild work" as ask-first, and CLAUDE.md
"Consistency over churn" applies.

Sources read:
- the 5 Guild scheduled tasks (read-only);
- branch `mcf-guild` (PROTOCOL.md, board.jsonl with 791 lines, roles/, summary/, 99 research folders);
- research/guild/ (newest folder 1119);
- research/usage_review_1118/APPLY_1118.md;
- research/backlog.jsonl and mcf/research/backlog.py;
- research/bdi/ (1216 NOTES, moves/moves.csv, swings/hypotheses.jsonl), research/bdi/scout/YIELD.md, and the BDI and
  outside-ideas scout task prompts;
- research/owner_inbox/OPEN_ITEMS.md;
- the run results of the three Guild sessions (cost and duration).

## 30-second summary (plain English)

The Guild does nothing useful because it was rewired on 11-19, and the part that was meant to feed it was never built.
Its new job was to work from a list of "missed move types" (research/gaps/). Nobody ever created that list, so every
night since 11-19 the Scout and Builder wake up, see no list, write "no change" and go back to sleep. The Lead was the
only role allowed to hand results to you, and it was switched off the same day. Anything the Guild finds therefore stays
on a side branch (`mcf-guild`) that nothing else reads. On top of that, the Guild's job overlaps almost completely with
two jobs that already work: the nightly BDI study (finds missed moves and tests one idea a night) and the outside-ideas
scout. The only part that earns its keep is the Skeptic. It checks MCF's own moves and rules, and it caught real issues,
such as the "hindsight top-10" and evidence that sits on an unmerged branch. My recommendation is to turn the Guild into
a small "test desk + skeptic": test the 301 ideas already waiting in the backlog, write the results where you and the
brief actually see them, and stop the duplicate scouting. The lean alternative is to pause the Guild and keep only a
weekly Skeptic run.

## 1. What each Guild task does now, and where its output goes

| Task (schedule, ET) | What it actually did, 11-19..12-17 | Output | Where it goes |
|---|---|---|---|
| **Guild — Scout** (20:15 Mon-Sat) | Checks whether `research/gaps/` exists (404 every run), reads the board and writes a notes line. 1 card in 4 weeks (RSGD1, 11-19, drafted without a gap row). | 25 commits, 17 of them "notes (no change)". 6 board posts since 11-19. | `mcf-guild` branch only |
| **Guild — Builder** (20:35 Mon-Sat) | Idle on most runs ("Nothing for me this run"). Real work: FAMC shadow scoring (until 11-23), calendar and half-day guards, tooling fixes. 0 gap-card tests. | 9 commits, 8 board posts since 11-19 | `mcf-guild` only |
| **Guild — Skeptic** (20:55 Mon-Sat) | The only active role. It audits MCF's own nightly actions: arena floor moves vs FOOTRACE day-t, GENX expected-rate, primary-candidates hindsight, WB-TOP30 margins, the HUNCH-V2 review, evidence on an unmerged branch, and the "really bad" t ambiguity. | 24 run commits; about 10 process items raised. 1 matches a later fix (PR #306); none changed a live setup. | `mcf-guild`, plus sometimes a message to the parent session |
| Guild — Lead / Observer | Disabled 2026-11-19 (USAGE1). | — | — |

**Why none of it reaches the owner or the backlog "passed" column (broken handoffs):**

1. **The input was never built.** USAGE1 step 1 says the BDI daily writes `research/gaps/GAPS.md` and `gaps.json`. The
   BDI daily prompt has no such step (checked today). `research/gaps/` does not exist, and OPEN_ITEMS still shows
   `USAGE1-TASKS` as open. The raw material does exist: `research/bdi/moves/moves.csv` has 2,700 rows with a
   `miss_reason` column. Nobody rolls it up.
2. **The only delivery role was switched off.** PROTOCOL.md says "Anything ready for live goes to the owner as a DECISION
   via research/owner_inbox (**Lead only**)", and only the Lead opens PRs. The Lead has been disabled since 11-19, so the
   Scout, Builder and Skeptic have no sanctioned path to you, the inbox, the backlog or the Board.
3. **The rulebook was never updated.** All three tasks still say "Follow ../guild/PROTOCOL.md", and that file still
   describes the 5-role, every-2-hours Guild. The roles learned about USAGE1 only on 11-23, when the Skeptic read
   APPLY_1118.md and passed it on.
4. **A rule blocked the one idea it had.** On 11-18 the Lead read rule 26 ("extra Guild work" is ask-first) as "no new
   study is scored without the owner's yes". The Builder therefore held RSGD1. The Lead's own question to you (11-18,
   "point the runs at the C3-MECH queue?", PR #231) was never answered, and the Lead was switched off the next day.
   RSGD1 has sat on hold for 4 weeks.
5. **The output sits on a side branch.** Board posts, notes and the 99 research folders are on `mcf-guild`. The nightly
   brief, the Board, the backlog runner and the dashboard do not read that branch. `summary/latest.json` stopped on
   11-18, and research/guild/ on the main research branch stopped at 1119.
6. **A planned feed was superseded.** USAGE1 step 3 (weekly Reddit scout, then the Guild Builder) was replaced on 11-19 by
   the daily outside-ideas scout. That scout adds its own ideas to the backlog and tests them itself, so nothing is ever
   handed to the Guild.

Context: no source has passed anything since 11-18. BDI, the scout, the Move Hunt and Workbench together show 199
backlog rows added (86 parked, 17 rework, 96 untested ideas) and 0 finalists. The backlog holds **301 untested
`idea` rows** overall (161 from October), and only 5 of them have runnable code. So the system is not short of ideas.
It is short of test throughput, and of a handoff that turns a near-miss into a testing seat. The Guild has not been
pointed at either.

## 2. Overlap with the BDI study and the outside-ideas scout

| Guild piece | Already done by | Overlap |
|---|---|---|
| Scout: find ideas from forums, papers, sites, the Move Hunt and the backlog | Outside-ideas scout (weeknights 18:23: 11 sources, backlog rows, tests the top 1-3 a night) and BDI 0a Move Hunt | **~100%** |
| Gap-team card: missed-move category, then mechanism, then one pre-registered rule | BDI daily 0a + (2)-(4). It already turns the day's misses into a pre-registered test the same night (e.g. GDGU-1216 on 12-16, from "gap-down names on a gap-up tape"). | **~90%** (BDI does this without a gap file) |
| Builder: one pre-registered test on the 2-year data | BDI daily step 4 ("ship ≥ 1 new tested idea a day"), the scout step 4, and the Workbench | **~80%**, but nobody works the 301-idea queue |
| Skeptic: try to break results; weekly process check | Rule-27 adversarial review covers Primary changes only. The consultant check-in looks for leaks, not method. | **~30%**: checking arena moves, seat fills and graduations is not done elsewhere |

## 3. Cost

- **Runs:** 3 tasks × 6 nights = **18 runs a week**, about 78 a month. Before 11-19 it was 5 roles every 2 hours, about
  420 a week.
- **Duration:** 11-58 s of wall time per run (the result logs for 12-13..12-17).
- **Tokens and cost per run** (list-price equivalent from the sessions' own usage metadata, not a bill; on a subscription
  it shows up as usage-limit pressure):

  | Role | Cost per run | Cause |
  |---|---|---|
  | Scout | ~$1.3-1.6 | ~600-840k cache-read tokens |
  | Builder | ~$3.4-3.5, **even when idle** | The persistent session has a ~470k-token context and the 1-hour cache expires between nightly runs, so each run rewrites ~400k cache tokens |
  | Skeptic | ~$2.2 | ~2.2M cache-read tokens |

  That is **~$7 a night, ~$43 a week, ~$185 a month** for 0 backlog tests.
- **Since 11-09** (the per-session running totals): Scout ~$505, Builder ~$446, Skeptic ~$430, about **$1,380**. Most of
  it came before 11-19.
- **The design is the problem:** persistent sessions keep a context that grows every run. Fresh sessions per run would
  cost a fraction of this.

## 4. Rework proposal: at most 5 changes, each an owner decision

**Option A: "Test desk + Skeptic" (recommended)**

| # | What changes | Why | Expected yield | How we know in 2-3 weeks (by 2027-01-08) |
|---|---|---|---|---|
| A1 | **Builder becomes the backlog Test Desk.** Each run takes ONE untested backlog idea and runs one pre-registered test on an existing engine (RESEARCH_RULES: costs in, locked block never read, configs counted, avg R w/o best day, day t). Ranking: (a) ideas matching the most-missed Move Hunt categories in moves.csv `miss_reason`, (b) ideas derived from a promising parent (admission rule), (c) the oldest. The verdict is written into `research/backlog.jsonl`. RSGD1 goes first (run or close). | 301 ideas sit untested and nobody owns that queue. This is the throughput gap. No new gap list is needed, because moves.csv already says what is missed. | 5 tests a week; about 1 admission-eligible ("meets top-10" or "debatable + promising parent") a month, at an honest hit rate of maybe 1 in 20 | **≥ 5 backlog ideas a week get a verdict from the Guild; untested `idea` count falls by ≥ 15; ≥ 1 reaches a testing seat (via the daily seat fill) by end of January** |
| A2 | **Output lands where MCF looks.** Results go to `claude/charming-mccarthy-i3rhhr` (backlog rows + research/guild/<mmdd>/ + ONE FYI line in research/owner_inbox/<today>.md), not only `mcf-guild`. Passes go to the daily seat fill's queue (b) automatically. A Board card appears only when something needs you. | The Lead was the only bridge, and it is off. Results on a side branch are invisible. | Every run leaves a visible trace | **0 runs whose only output is `mcf-guild`; the 19:17 brief shows a "Guild: tested N / passed M" line each night** |
| A3 | **Skeptic stays, aimed at what nobody else checks:** each night's arena moves, seat fills, graduations and Workbench placements (and A1's passes before they reach a seat). Open items are bundled into ONE weekly Board card (accept / decline per item) instead of board posts. | Its proven value is process checks. About 10 items were raised and 1 adopted, because nobody acted on the others. | 1-3 checked items a week; real errors caught before they cost R | **Every Skeptic item is answered (accept or decline) within 1 week; ≥ 1 adopted per 2 weeks, or Skeptic moves to weekly** |
| A4 | **Drop the Guild Scout** (the outside-ideas scout already does this job), and run the 2 remaining tasks as **fresh sessions** with a short updated PROTOCOL.md (persistent memory in roles/*.md only). | Removes ~100% duplicate work and the idle-context cost. | Runs fall from 18 to 12 a week; cost from ~$7 to about $2-3 a night | **Cost per run ≤ $1.5 (session usage); 0 "no change" runs** |
| A5 | **One-line scope ruling from you:** "Guild tests of backlog ideas are not 'extra Guild work' under rule 26." This settles the 11-18 question (PR #231), and the old 5-role PROTOCOL is replaced. | Rule 26 is the reason RSGD1 sat on hold for 4 weeks. Without this ruling, the rebuilt Guild would block itself the same way. | Unblocks A1 | **RSGD1 has a verdict within 1 week** |

Kill/keep (pre-registered): on **2027-01-08**, if the Guild has given fewer than 10 backlog verdicts in total, OR the
Skeptic has 0 accepted items, the Board gets a pause card.

**Option B: lean**
- Disable the Guild Scout and Builder tasks (kept, not deleted).
- Move the Test Desk duty (A1) into the BDI daily step 4: "one Move Hunt idea + one backlog idea a night".
- Run the Skeptic once a week (Saturday, fresh session, the A3 scope, one Board card).
- 1 run a week instead of 18, about $3 a week. You lose ~4 extra tests a week and nightly checking of arena moves.

**Option C: pause.** Disable all three tasks (kept). This was the parent session's 12-16 recommendation. You declined it
with "keep".

My call: **A**. If you would rather not add moving parts while the arena settles (consistency over churn), **B** keeps
the one useful piece, the Skeptic, for almost no cost.

## 5. Answers in one line each

1. Each run checks for a gap list that was never built, finds none, and writes notes to a side branch. The Lead, the only
   bridge to you, is off; rule 26 froze the one card; PROTOCOL.md is out of date.
2. The overlap is ~100% for the Scout (outside-ideas scout), ~90% for gap cards (the BDI Move Hunt and nightly test) and
   ~80% for the Builder. Only the Skeptic's arena audits are unique.
3. 18 runs a week, 11-58 s each, ~$7 a night list-equivalent (~$185 a month); Builder ~$3.4 even when idle, because of
   its persistent ~470k-token context.

Educational only — not financial advice.
