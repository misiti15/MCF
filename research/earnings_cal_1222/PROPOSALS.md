Educational only — not financial advice

# earnings_cal_1222 — proposals (suggestions for the lead / owner; nothing here is applied)

**P1 — keep the calendar growing (housekeeping, research data).** The Alpaca news feed only reaches back to 2026-04-29,
so every month we don't save it is history we can't get back. Suggest a nightly incremental run of `crawl_news.py` +
`build_calendar.py` (that day's news only, ~150 GET requests after 16:05 ET) that appends to a research data file. This
is a workflow change, so it is the lead's / owner's call. I did not create it.

**P2 — add the earnings flag and news count to the live-diagnosis scripts.** Round 1 (upshort_1222) could not measure
"earnings day" live; `earnings_calendar.csv` / `news_daily.csv.gz` now make that a join on (symbol, reaction_date /
session). Useful for the next up-day short diagnosis and any gap study. Research only, no live change.

**P3 — ask the owner whether research sessions may reach api.nasdaq.com (and sec.gov).** The Nasdaq calendar has the
exchange's own before/after-market time and history before 2026-04; SEC 8-K item 2.02 gives filing-time truth back to
2001. Both are blocked by this environment's network policy today. This would replace the volume-spike pick and lift
recall from ~82% toward ~100%. It is an environment change, so the owner's call.

**P4 — do NOT open a new "earnings-drop drift short" line.** The pre-registered split says no difference. Earnings
drops were slightly worse as next-day shorts (−0.03..−0.13R vs other drops, all intervals span 0, 244 earnings
trades). The "−7% non-earnings drop" rows are slightly positive but negative without their best day. Nothing to
backlog. If the lead still wants the news-drift family (round 1 idea a), the calendar now lets a pre-registered test
EXCLUDE earnings reactions or require "news but not earnings". That would be a new pre-registration with its own
config count.
