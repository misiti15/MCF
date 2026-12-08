Educational only — not financial advice.

# OV-08 "The new night session" — FAIL (60 cells / 10 finalists, pre-registered in PREREG.md + addendum A)

**Source / engine:** 2-year backtest-type history (GLOSSARY): Alpaca SIP and BOATS (Blue Ocean ATS) 30-minute bars + the
swarm_1207 harness X cache, trades by harness `stock_r` (09:50 entry, 1-ATR stop, LR8 costs, x3 tier at |gap| >= 20%).
Not Live / Shadow. Locked block never requested. History only, so ARENA 12-02 / HALT-SCALE-1202 12-03 do not apply.

## Is night-session data on the API now? Yes.
- **SIP** returns 21:00-04:00 ET night-session bars from Sunday 2026-12-06 evening on (NVDA 12-06 21:00 -> 12-07 04:00:
  421 one-minute bars, 6.39M shares, $874M; SPY $160M; 12-07 night arriving live, 112 bars by 22:51). Before the launch SIP had
  nothing between 20:00 and 04:00. Hour 20:00-21:00 is still empty on SIP.
- **boats** feed (Blue Ocean ATS) has 20:00-04:00 bars back to at least 2024-09 and still prints (thinner: NVDA 12-07 20:00-22:51
  $90M vs SIP $414M). It is the only history for "overnight" and was used here as the proxy (addendum A).
- feed=`overnight` is invalid (400); `iex` has none.

## Failures first — TEST (2025-10-01..2026-12-03, 296 sessions, scored once), R per trade after costs
Finalist = best TRAIN cell per feature x horizon (T1/T2/T3 = TRAIN terciles low/mid/high).

| finalist | n | avg R | day t | w/o best day | w/o top 2 | best-day share | same-side baseline |
|---|---|---|---|---|---|---|---|
| ext_share 09:50-11:00 T1 fade | 4,706 | -0.004 | -0.66 | -0.012 | -0.018 | n/a | -0.013 |
| ext_share 09:50-15:55 T1 fade | 4,706 | -0.003 | 0.25 | -0.012 | -0.020 | n/a | -0.009 |
| ah_share 09:50-11:00 T2 fade | 5,003 | -0.021 | -1.76 | -0.025 | -0.028 | n/a | -0.013 |
| ah_share 09:50-15:55 T3 fade | 4,415 | -0.002 | -1.06 | -0.025 | -0.041 | n/a | -0.008 |
| ext_vol 09:50-11:00 T3 fade | 5,693 | -0.018 | -0.81 | -0.022 | -0.027 | n/a | -0.013 |
| ext_vol 09:50-15:55 T3 fade | 5,693 | -0.017 | -0.88 | -0.025 | -0.032 | n/a | -0.008 |
| night_share 09:50-11:00 T3 fade | 3,717 | +0.007 | -0.35 | -0.009 | -0.018 | 2.28 | -0.014 |
| night_share 09:50-15:55 T3 fade | 3,717 | +0.004 | -1.07 | -0.017 | -0.030 | 5.05 | -0.010 |
| night_vol 09:50-11:00 T3 fade | 7,319 | -0.018 | -2.24 | -0.026 | -0.033 | n/a | -0.014 |
| night_vol 09:50-15:55 T2 fade | 3,862 | +0.016 | -0.62 | +0.004 | -0.006 | 0.75 | -0.010 |

None reaches the TEST bar (day t >= 2.15); the three positive means have negative day t and a best-day share >= 0.75.
All gappers, blind (TEST): continue -0.015 / -0.023R, fade -0.013 / -0.008R (11:00 / 15:55).
TRAIN (161 sessions) was weak to begin with: every finalist was a fade carried by April 2025 (best-day share up to 0.82,
negative day t). All 60 TRAIN cells are in scores.json.

**What the data does show (descriptive).** The gap is essentially all visible before the open (median ext_share 1.00); about
half of it is made overnight on Blue Ocean (median night_share 0.52) and little after hours (median 0.08). Gaps made mostly
overnight lean to fade a little in the first hour (gap-signed 09:50-11:00 move, top night_share tercile: -0.12 ATR TRAIN,
-0.02 ATR TEST) — the GAP23 direction, but about a tenth of what one trade's costs need.

**Plain words.** Reading the night session did not tell us whether a gap continues or fades after 09:50, once costs are in.

**How MCF should start logging it (housekeeping proposal, owner to approve; no setup change):**
1. Nightly prep / pre-open job: per universe name, store SIP 21:00-04:00 last price, $ volume, trade count, and boats 20:00-21:00
   (and 20:00-04:00 for continuity with history); at 09:30 compute night_share = (night last - prior close) / (open - prior close).
2. Tag gap-family live trades with night_share and night $ volume / adv20 (journal-only tag, TAGS1 style).
3. Re-test GAP23 (already in the backlog; forward only, >= 20 sessions and >= 150 gap-family trades, 1 config) on real 23-hour
   data after ~60 sessions; boats history above is the pre-launch control.

Files: PREREG.md, fetch_ext.py, fetch_boats.py, build_targets.py, ovstats.py, score.py, scores.json, results.json.
