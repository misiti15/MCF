Educational only — not financial advice.

# Independent check of T1 (own script, own GitHub GETs; author's code read only afterwards)

- Matches: start bar 12 of 17, 09:50 bar 14 of 17, evening bar 14 of 17, 107 of 152 once-a-session jobs, and all per-job counts.
- Wrong: the 45-a-day watchdog cap was reached before 16:00 on **14** of 17 sessions, not 11 (11 = those that then had a gap over 20 min).
- Wrong: shortest trade-successor lead is **5.2** min, not 4.6 (end time cut to the whole minute).
- Added: on 12-02 the cap did not hold: 129 watchdog dispatches, the 45th at 11:43, the last at 13:07.
- 12-17 and 12-21: records show when the run was created, not when someone asked for it. A delay before creation cannot be ruled out.
- A green tags1 run on 12-15 at 19:35 changed nothing: the 12-15 file dates from 12:06. Counting green runs would give 15, the file gives 14.

Files: `verify.py` (recount), `check_details.py` (single incidents; needs the scratchpad paths), `results.json`.
