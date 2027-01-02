Educational only — not financial advice

Scripts behind WK-08 items 1–2 (read-only; Live = journal run 1).

    export WK08_JOURNALS=<dir with journal.db, journal-testing.db, ... from `git show origin/mcf-data<-acct>:journal.db`>
    export WK08_CODE=<checkout of claude/intraday-trading-system-witis4>      # for mcf.costs (LR8)
    export MCF_REPLAY_STORE=<replay store with the 12-28..12-31 packs and runs/prelive/WK08-DEFECT>
    python overlap.py 2026-12-28 2026-12-31 overlap_pairs.csv     # item 2
    python live_checks.py                                          # item 1, Live-side checks
    python cmp_replay.py; python agg.py                            # item 1, Live vs same-days Session replay (per day; per setup)

The same-days Session replay was made with the existing recorder engine (no new simulator), into a scratch records
file, never into research/replay_prelive/records.jsonl:

    python research/replay_prelive/run.py --batch WK08-DEFECT --live-start 2027-01-04 --sessions 4 --per-account \
        --records <scratch>.jsonl --setups "<id>@testing2,<id>@testingd,<id>@testinge,<id>@livelab"
