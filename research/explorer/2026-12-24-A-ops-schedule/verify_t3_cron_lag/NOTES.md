Educational only — not financial advice.

# Independent check of T3 (cron lag)
`v.py` (own slot expansion, matcher, main numbers) was written before opening the author's cron_lag.py, but after reading the author's NOTES, results.json and hist.py, so not blind. `v3.py` came after reading that code (its in-order bound uses the author's definition). Scripts `v.py`, `v2.py`, `v3.py`; outputs `out_*.txt`; `matches.json`.
Cron-line start times were taken from the author's cron_history.json and compared with the GitHub commit list and merged-PR times (GET).

**Holds:** 6,923 slots / 938 runs (API total 938, no run-number gaps); all period shares, medians, anchors, frequency table, silences, 0 of 17, 5 of 17, 6 of 36.
cron_model.json: 798 line-session landing lists and 892 events, 0 differences from my matching.
**One-waiting-fire rule can fail and does not:** 1 unmatched run; moving landings at random by up to 1 h gives about 24, by up to 3 h about 49.

**Needs a correction or an extra line**
1. The 93% between-session share comes mostly from the difference between good and bad stretches: 57% in 11-05..30, 90% in 12-01..15, 45% in 12-16..23. The rest is mostly slot time.
2. The slot at 00:10 UTC (19:10 ET, longhold) waits about 2.1 h longer than the 18:xx slots, in 34 of 34 sessions (min 0.5 h). "Later = shorter" stops at midnight UTC.
   It does not touch a morning start. It matters if a pattern adds a slot after 19:00 ET; do not draw a straight line across 18:47-19:10.
3. "Correlation 0.94 or higher": the author uses only the first fire per line and session; with all fires the minimum is 0.91 over the window; inside 12-16..23 (6 sessions) min 0.54, median 0.89.
4. 267, not 260, runs belong to one-line workflows (discover's 7 left out).
5. On 11-04 the stall also hit trade 14:15, eod 16:25 and longhold 13:35, not only the dense lines. Workflow edits also merged 11-03 17:00 ET (#144) and 11-04 20:14 ET (#149),
   so they came before the stall that hit everything on 11-05. Cause stays unknown; our edits are not ruled out for the second step.
6. Median interval with 3-session blocks: 5.3-16.1 h (single sessions 6.2-14.8).
