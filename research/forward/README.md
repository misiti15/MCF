Educational only — not financial advice.

# research/forward — journal-only forward shadows (OPS notes)

Every folder here is a **research log**: it reads the account journals / poll marks (`git show origin/mcf-data*`) and
Alpaca market-data bars after the close, and writes CSVs. **None of it places an order, changes a config, or sends
anything to the runner — nothing here can change a trade.** Each folder has a frozen RULE / PLAN with its own pass bar
and one scoring date. Shared helpers: `fwdlib.py`.

## Added 2026-12-01 (owner MCF Board 12-01)

| Folder | Board item | What | Scored |
|---|---|---|---|
| `tp1_guard/` | 1 TP1 = shadow | TP1 / TP1-T would-skip flags on gap-down-family shorts | once at ≥ 20 sessions from 12-02 (≈ 12-30) |
| `b8_netbeta/` | 2 B8 = shadow | B8 net-beta cap (shrunk 60-day beta, `betas/<date>.json`) on Testing H / G / A | once at ≥ 20 sessions from 12-02 |
| `lockin/` | 3 HOUSE-MONEY | H1 house-money lock and L3 50% give-back flatten, per account | once at ≥ 20 sessions from 12-02 |
| `tags2/` | 4 TAGS2 = go | 5 frozen would-skip tags (SIDE20 / BS30 dropped, RULES.md §3) | once after the 12-29 close |
| `paired_card/` | 5a REPORTS | LATCH-OPEN (what-if), L3-FIRST, SPREADFLOOR F6/F8 (+ RW 1.25x descriptive) | once after the 12-11 close |
| `long_survivors/` | 5b REPORTS | GEN-261020-09 and CWT14-orl-p10-long-WB5 forward record | once after the 12-28 close |
| `stage1/` | 5c REPORTS / 6 GOAL-STAGES | daily Stage-1 verdict line; weekly card on Fridays | daily; weekly from Fri 12-04 |

Fixed the same day (COMPASS-HALF = skip): `compass_gate/` excludes half days from its score and caps bars at the
exchange close; `late_turn/` caps bars at the close and checks a full session against the day's own close.

## Added 2026-12-17 (owner MCF Board TOD-1216 = A)

| Folder | Board item | What | Scored |
|---|---|---|---|
| `tod_ride/` | TOD-1216 A (shadow only) | "let it ride" to 15:55 with the stop kept vs the actual exits, for MF3-open-flowsell-rsi5hi and NM-MF3-qqqdn-gapdn-FD (+ Workbench copies), every account; Session replay (Backtester exit engine), paired deltas only | once at 20 sessions from 12-17 (≈ 2027-01-15) |

Owner note: "purely for shadow only" — it never toggles a setup or changes an exit (RULE.md).

## Nightly commands (add to the daily forward-log routine; run after 16:15 ET, after store-bars)

`D=$(TZ=America/New_York date +%F)`; every command is idempotent per date (re-running replaces that date's rows), so a
missed night is caught up by running it with that date. Run from the repo root; Alpaca keys come from the environment.

    python research/forward/tp1_guard/shadow.py --date $D
    python research/forward/b8_netbeta/shadow.py --date $D
    python research/forward/lockin/shadow.py --date $D
    python research/forward/tags2/tags2.py --date $D
    python research/forward/paired_card/card.py --date $D          # through 2026-12-11 only
    python research/forward/long_survivors/tracker.py --date $D    # through 2026-12-28 only
    python research/forward/stage1/scorecard.py --date $D
    python research/forward/tod_ride/shadow.py --date $D           # from 2026-12-17

Fridays (first 2026-12-04), after the nightly block:

    python research/forward/stage1/scorecard.py --week $D          # -> research/forward/stage1/weekly/<date>.md

Then commit only the outputs: `tp1_guard/{forward,days}.csv`, `b8_netbeta/{forward,days}.csv` and `b8_netbeta/betas/`,
`lockin/days.csv` and `lockin/lots/`, `tags2/tags/`, `paired_card/days.csv` and `paired_card/lots/`,
`long_survivors/forward.csv` and `long_survivors/longs/`, `stage1/daily.csv` and `stage1/weekly/`,
`tod_ride/{forward,days}.csv`.

**Status reads** (allowed any night; they print "not scored (n/20 sessions)" until the bar is met):

    python research/forward/tp1_guard/shadow.py --score
    python research/forward/b8_netbeta/shadow.py --score
    python research/forward/lockin/shadow.py --score
    python research/forward/tod_ride/shadow.py --score             # verdict only at session 20 (≈ 2027-01-15)

**One-time scores** (each refuses before its date — no peeking verdicts):

    2026-12-11 after the close:  python research/forward/paired_card/card.py --report
    2026-12-28 after the close:  python research/forward/long_survivors/tracker.py --score
    2026-12-29 after the close:  python research/forward/tags2/score.py

Optional: `python research/forward/b8_netbeta/shadow.py --betas-latest` refreshes `b8_netbeta/betas/latest.json`
(the runtime `betas_path` format) for a later B8 decision; no config points at it.

## Notes

- R of a live lot = journal pnl_adj ÷ $ risk (live fills + LR8 fees); a counterfactual exit leg (L3 flatten) is priced
  with LIVE-L cells (`research/primshorts_1126/cells_live.json`). The locked block 2024-11-01..2025-02-28 is never read.
- Every score reports the rule / config changes inside its window (`fwdlib.rule_changes`, from research/ledger.jsonl).
  From 12-02: the −2R closed per-setup stop and −20R halt in every account.
- Graveyard numbers never go into owner-facing text. The 12-24 half day is reported separately where it is counted.
- Configurations: TP1 shadow 2 (lineage 9), B8 1 (lineage 5), lock-in 2 (lineage 17), TAGS2 5 (7 drafted),
  PAIRED-CARD / LONG-SURVIVORS / Stage-1 0 (scoring of existing cards and setups), TOD-RIDE 1 (lineage: TOD-1216 part 3, 3).

Educational only — not financial advice.
