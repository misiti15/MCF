Educational only — not financial advice

# KH-10 NOTES — news before 09:50 as a "who is in play" tag

**Verdict: INFRA (no result). Run 2026-12-31-20 KH. Configurations scored: 0 of 69 registered. HOLDOUT not opened.**

**In plain words (what went wrong first).**
1. The question was not answered. Nothing was scored, so there is no lift, no "no lift" and no number about headlines and movers in this folder.
2. What stopped it: one of the pre-registered data floors fails as it is written. The floor says "any scored session with fewer than 40 target names" is INFRA. DEV session 2026-10-30 has 39.
3. The data itself is complete. On 2026-10-30 both lists are full (25 up + 25 down); 11 names are on both lists and a name counts once, which gives 39. The floor was meant to catch a short list and was written on the wrong count. That is a mistake in our own pre-registration, not a data gap.
4. The builder rightly did not re-read a registered floor after seeing the data, and this run does not either: changing a floor after the counts are known, in the same run, is the kind of quiet edit the rules forbid. It needs a dated amendment before any score.
5. A second pre-registration fault would have needed the same amendment: the target is described two ways (KH-04's list, which stops at 15:00, and "decision points to 15:30", which is KH-06's form). They differ on 9 of 50,658 name-sessions (2 DEV, 2 purge, 5 HOLDOUT).

## What was built (counts only, no outcome read)

Sources: **Live session bars** (2026-10-20..2026-12-23) and **Alpaca news, live-ingested stamps only**; **2-year history bars** for warm-up and the pre-live fit of the baseline only. A bar study: no Live trades, no Session replay, no 2-year backtest, no trade form, so no R and no LR8 cost line appears. No signal is cited, so there is no n / day t / w/o best day table to show.

| item | value |
|---|---|
| sessions (all live-ingested) | 43: DEV 16 (2026-10-20..11-10), purge 3, HOLDOUT 24 (2026-11-16..12-23) |
| name-sessions | 50,658: DEV 18,607, purge 3,615, HOLDOUT 28,436 |
| rows with a headline before 09:50 | DEV 5,500 (29.6%), HOLDOUT 6,906 (24.3%) |
| news pull | 40,696 items, 828 Alpaca GET (21:01-21:07 ET, 0 rate-limit answers); MarcoFlow 0 |
| attached stamps at / after 09:50, or back-filled | 0 / 0 of 21,677 |
| reproduction | KH-06's six list files byte for byte; headline count 13,570 = KH-06's 13,570 |
| seam test (12 sessions) | 0 of 1,187,928 feature cells change when bars from 09:50 on are removed |
| INFRA floors | 11 of 12 pass; "fewer than 40 target names" fails on DEV 2026-10-30 (39) |
| locked block 2024-11-01..2025-02-28; sessions after 2026-12-23 | not read (asserted in code) |

Rule / config context inside the window: the ARENA rulebook took effect from session 2026-12-02 (ledger 2026-12-02-arena-*). It changes live trading rules, not bars or news, and no trade number is reported here.

## What blocked it

- **B1 (the INFRA trigger).** PREREG section 8 floor on distinct target names: 39 on 2026-10-30 against a floor of 40. Every HOLDOUT session has 41-50; the other 15 DEV sessions 40-50.
- **B2 (would block the freeze).** PREREG section 4 names two targets. The builder stored both: `y` (KH-04's label, to 15:00, the one the frozen baseline weights were fitted on) and `y1530` (KH-06's lists).
- **B3 (smaller, known before any score).** Results headlines are a DEV thing: 749 DEV name-sessions against 154 in the HOLDOUT (13.6% vs 2.2% of headline rows), because DEV sits in results season and the HOLDOUT does not. Three headline kinds have under 200 HOLDOUT units (FDA 174, OFFER 145, LEGAL 109). The spread-gate row has no quote sample and is "not done".
- **B4 (a design point for the leak skeptic, not a block).** Every one of the 4,019 attached items stamped 09:30-09:49 sits at 09:30-09:35 (the half-hourly sweep). 977 DEV and 1,245 HOLDOUT rows have a headline ONLY in that batch. Whether such an item was visible by 09:50 is not proven.

## What would unblock it

1. A dated PREREG amendment, committed before any score and written without looking at any outcome, that does two things and nothing else:
   - replaces the floor by "both lists complete (25 up + 25 down) on every scored session" (true on all 43), or drops 2026-10-30 from DEV (15 sessions, floor 14). The first keeps the split as registered and is the cleaner of the two;
   - names `y` (KH-04's label, to 15:00) as the one target, with `y1530` as a disclosed side check.
2. A rebuild. The scratch folder is deleted at the end of this run (house rule), so the next run re-runs `code/build_kh10.py` and `code/check_build10.py`: about 20 minutes and about 830 Alpaca GET, outside market hours. The file hashes in BUILD.md section 1 tell the next run whether it got the same data (a changed news hash means the vendor changed items between pulls, which is worth knowing by itself).
3. Then the 69 registered configurations can be scored as planned, HOLDOUT once.

Honest expectation for that run, from the pre-registration's own power line: the smallest lift this sample can show is about 1.3-2.7 points of recall@50, above the +1.0 floor, so a small true lift reads PROMISING at best. More live-ingested sessions help more than any re-cut.

## Decisions taken in this unattended run

- Verdict INFRA rather than a re-reading of the floor: the floor is wrong, but it was registered, and the fix belongs in a dated amendment by a run that has not seen these counts change its mind. Noted, not asked.
- KH-10 is left re-openable (status "blocked infra"), not failed: the idea has not been tested.
- One durable data fact went to KNOWLEDGE.md (distinct names on the day's two lists; the 09:30 news batch).
- Three new open lane-H rows were added (KH-32..KH-34).

## Files

In this folder: `DISPATCH.md`, `PREREG.md`, `BUILD.md`, `NOTES.md`, `PROPOSALS.md`, `code/build_kh10.py`, `code/check_build10.py`, `build/sessions.csv`, `build/build_counts.json`, `build/check_build.json`, `build/match_pool_counts.json`. Scratch `/home/user/kh10-scratch` deleted.
