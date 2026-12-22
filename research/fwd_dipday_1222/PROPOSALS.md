Educational only — not financial advice

# FWD-1221 proposals (for the owner / next nightly; nothing applied)

1. **Close the dip-day question as logged** (frozen rule: any part missing → close). Mark it closed in
   research/forward/dip_day (e.g. a SCORED line in RULE.md and a `--score` message "scored 2026-12-22: FAIL, closed")
   and stop the nightly `--date` run for it. No re-tune on this data; any new dip-day question needs a new freeze date
   and a fresh count (rule text).
2. **Fix the trade-capture gap before any other forward log reuses dipday.py's pattern**: the nightly `--date` run
   missed 72 of 217 family trades (33%), most likely rows written to the journals after the log ran (late flattens,
   Graveyard sync). Housekeeping fix: re-pull the previous 5 sessions on every nightly run (upsert is already
   idempotent), or run the logs after the EOD journal sync. Worth a quick check of the other forward logs built the same
   way (late-turn, compass gate, inverse, WT1, TOD-ride) for the same under-count.
3. **Decision Desk card FWD-1221**: answer with "scored once — FAIL (diff −0.09R, t −0.84, w/o best DIP day −0.12R
   vs +0.08R); closed". Correct the card's "+0.33R on other days" (log under-count) to +0.08R (live journals).
