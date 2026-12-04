# Workbench rules (owner 2026-11-15)
Educational only — not financial advice.
1. A setup on the Workbench is observed only; the parent stays in its account and on the leaderboard, unchanged.
2. Any tweak (one part at a time) creates a copy with a new id `<parent>-WB<n>` and a distinct display name ("<parent name> — WB<n>: <what changed>"), with lineage in `research/workbench/<parent>/variants.jsonl`.
3. The variant is tested independently, with the parent re-scored on the identical tests: replay sessions + 2-year backtest, costs in, locked block 2024-11-01..2025-02-28 untouched, configs counted.
4. Pass = matches, comes close to, or beats the parent. Close (default, owner may tune): avg R after costs ≥ 90% of the parent's or within 0.02R per trade, AND avg R without best day no more than 0.02R below the parent's. Report both side by side, per test.
5. A pass goes to a testing account at once (no owner approval; ledger entry + assignments regenerated + tests; after hours only) and is placed FIRST in that account's priority order — ahead of newly rotated / spotlight setups — for immediate exposure. Twins rule: not in the same account as its parent.
6. On Deck / Primary promotion still needs the owner. Because parents are already vetted, passing variants are prime Primary candidates; flag them in reviews.

## Update 2026-11-16 (owner): improvements only
"Setups coming in are like crudely made cars that need optimization, enhancement and refinement. A setup's copy should not leave the workbench without tested and vetted improvements." Rule 4 tightened: a copy leaves ONLY if it beats the parent on avg R after costs in BOTH the live-session replay and the 2-year backtest (improvement vs parent, paired by day, clears the configs-counted bar max(1.5, sqrt(2 ln N))), and is not worse on avg R without best day or on worst day by more than 0.02R / 10%. "About equal" no longer leaves. The Mechanic reviews EVERY component (P1..Pn), not only the ones tied to the worst trades.

## Clarification 2026-11-16 (owner) — supersedes the "Update" above
"Any new setup that comes out of the workbench meets or exceeds the parent setup's backtesting ... I don't want to be too quick to kick out a newly formed setup if it's close to or barely exceeds the parent's numbers. The parent and the modified setup should be tested in the exact same way, without considering the live stats of the parent."
- Parent and copy are scored with the IDENTICAL backtest pipeline: the replay of the live sessions (same days, same engine, same costs) and the 2-year backtest. The parent's live journal record is NOT part of the pass decision (live trades are still used to diagnose components).
- PASS = the copy meets or exceeds the parent's avg R after costs in both tests. "Meets" includes close: within ~0.01R per trade or ≥ 95% of the parent's avg R. And not worse than the parent on avg R w/o best day / worst day by more than 0.02R / 10%.
- No significance hurdle on the difference for passing; configs counted and the paired difference are still reported.

## Tune in testing before On Deck (owner ODPREP 2026-11-17, standing rule)
Owner: "while I don't want to lengthen our entire process too much, I do want to do everything correctly. Lets do setups in testing that look promising in raw form, do a workbench tune and stay in testing. I don't know if this means it should still produce a copy or modify the existing piece though. We could have both options too."
1. A testing-arena setup (Testing A-F) that looks promising in raw form gets **ONE Workbench tune** (at most 2 changes, pre-registered, validated by the pass rule above) while it stays in the testing arena, **before** any On Deck move.
2. **Default = COPY**: the tuned version `<parent>-WB<n>` runs beside the parent in a *different* testing account (twins apart). That gives a clean side-by-side comparison, and the parent's record is kept.
3. **Option = MODIFY IN PLACE**: only when a copy would collide (twins / same symbols) or the setup has too few reps to split. The version change is logged in `research/ledger.jsonl`; stats restart for the new version and the old record is kept separately.
4. The tuned version must build its **own live record** in testing; its pre-tune record does not count toward On Deck / Primary.
5. Primary tuning goes back through testing copies (never edited in Primary).
6. The promotion hold (no On Deck → Primary, owner 2026-11-17) is still in effect.

## C3-WB reform (owner yes 2026-11-18; research/consultant_p3/RESULTS.md #6) — supersedes the pass rule above where they differ
1. **Tune type by parent record.** Proven parent (live avg R > 0 AND avg R w/o best day > 0): exit / frequency changes only (target, time stop, refire). Small losing parent (< 100 live trades): at most ONE threshold or gate step. **Losing parent with 100+ live trades: no tunes and no copies** — it goes to the EXIT100 review (docs/RESEARCH_RULES.md rule 24), not the Workbench.
2. **At most 2 changed parts per copy** (pre-registered before any scoring; configs counted).
3. **Split validation:** diagnose / choose on the EARLIER sessions of the live record (fit = first ceil(D/2) traded sessions); score ONLY on the LATER sessions (check) plus the 2-year backtest. A tune chosen and scored on the same sessions is not a pass (P4: 60/60 in-sample passes).
4. **Pass on check:** the copy meets or exceeds the parent's avg R after costs on the check sessions (meets = within 0.01R or >= 95%), and is not worse on avg R w/o best day or worst day by more than 0.02R / 10%. Then a testing copy (twins apart). **Final pass = paired shadow A/B**: 40+ paired shadow trades over 5+ sessions, copy vs parent on the same polls.
5. **No automatic -FD copies** (-294R over 14 pairs). **Refire only on setups with avg R > 0.**
6. CWT12 / CWT14 are closed to new variants. Gates on proven setups are on the guardrail list (rule 26).

## Graveyard review (owner GY-REVIEW 2026-12-04)
Graveyard setups with promise go to the Workbench and copies go to testing; archiving needs the full check in GY_REVIEW.md and the owner's yes.
