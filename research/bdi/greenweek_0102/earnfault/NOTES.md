Educational only — not financial advice.

# GW18 EARNFAULT — why the live earnings blackout fell back to Alpaca news from 2026-12-18

**Verdict: INFRA — root cause found (network-side, not a code change); impact small over the holidays; a fix is
drafted (diff below) that could ship as a housekeeping PR after hours before the 01-11 bank-earnings week.**
Research only: no workflow dispatched, no code changed on a trading branch, no PR. 0 configurations.

## 1. Root cause (confidence: HIGH that it is Nasdaq not answering GitHub-hosted runners; MEDIUM on why)
Source: GitHub Actions job logs (REST, read-only), workflow `trade.yml`, job `session (primary)` and spot checks of
`session (graveyard)`; the line is printed by `mcf/data/earnings.py` `blackout()` (called from `mcf/cli.py:202`).

- Every session from **2026-12-18 to 2026-12-31** (9 of 9 primary jobs; graveyard 12-18 too) logs
  `earnings: Nasdaq calendar unavailable (HTTPSConnectionPool(host='api.nasdaq.com', port=443): Read timed out. (read timeout=15))`.
  No HTTP status, no 403, no JSON error: the TCP/TLS connection opens and the server never answers.
- The failure happens on the **first** request each day: the gap between the previous log line and the warning is
  15.5–15.7 s every day (= one 15 s read timeout). So it is not one bad calendar date (e.g. a holiday) in the window.
- Warning signs before it broke (same measure, Nasdaq step duration for 11 date requests): 11-10..12-10 13–22 s every
  day; **12-11 83 s, 12-14 79 s, 12-15 22 s, 12-16 15 s, 12-17 83 s**, then 12-18 onward hard timeouts. A server that
  slows a client down for a week and then stops answering it is the usual pattern of bot management (Akamai fronts
  `api.nasdaq.com`) throttling / tarpitting the GitHub/Azure runner IP ranges.
- **No code change**: `mcf/data/earnings.py` last changed 2026-10-20 (`7643eb1`); `trade.yml` earnings step untouched.
  The window/date logic is fine (Thanksgiving 11-26 was inside the 11-20..12-02 windows and Nasdaq answered).
- Contributing factor (likely): each of the 10 account jobs starts at the same minute and fetches the same 11 dates
  on its own (the cache `state/earnings/<d>.json` is per account branch) = ~110 near-simultaneous requests from
  runner IPs every morning, with a stale `Chrome/128` User-Agent.
- Could not reproduce here: `api.nasdaq.com` is blocked by this container's proxy (403 host not allowed).

Two more faults found in the same path:
- **The news fallback is truncated**: `_alpaca_news` asks for `limit=50` per 50-symbol batch and never pages, so it
  sees only the newest 50 headlines for 50 names over ~5 days; its regex also misses "Reports Fiscal 2027 Second
  Quarter Results" (DRI, 12-18 before the open, was not excluded and Primary traded it).
- **options-watch never applies the blackout**: every run 12-16..12-30 logs `No module named 'requests'` then
  `No module named 'alpaca'` → "no blackout applied". `.github/workflows/options_watch.yml:77` installs `pip install -q -e .`
  without the `[alpaca]` extra. (Research watch only, no orders — still a fault.)

## 2. Impact (Live, closed lots, all accounts, R after LR8 costs)
Coverage: the Nasdaq calendar available here (union of the good live files) covers report dates only through
12-23, so sessions 12-18..12-24 are fully checked on the reaction side and ±4 side up to 12-23; **12-28..12-31
forward side is not covered** (holiday weeks, very few reporters; the news cross-check found no reaction-day hit
after 12-23). Sanity check passed: CONTROL 12-02..12-17 had **0** lots on Nasdaq-blackout names (the blackout worked).

| FAULT 12-18..12-31 (4,014 lots, −520.8R total) | lots | sym-days | net R | avg R | avg R w/o best day | best-day share | day t | w/o top 2 days | Primary |
|---|---|---|---|---|---|---|---|---|---|
| Within ±4 of a Nasdaq report date (`nas_b4`) | 28 | 18 | **+7.76** | +0.277 | +0.15 | 77% | 0.09 | −0.285 | 1 lot, +1.40 |
| Reaction day (report that day or prior session, `nas_e0`) | 16 | 8 | **+9.09** | +0.568 | +0.48 | 74% | 0 (2 days) | n/a | 1 lot (DRI), +1.40 |
| News cross-check reaction day (`news_e0`, noisy) | 12 | 5 | +8.09 | +0.675 | −0.60 | 115% | 0 | n/a | same DRI lot |

- 3 of the 28 `nas_b4` lots are BHP, which the Nasdaq feed lists weekly (probable calendar noise): without BHP
  25 lots / 16 sym-days, **+4.74R**; reaction day 14 lots, +6.07R. Graveyard: 6–8 of the lots.
- One name carries it: MU on 12-18 (reported 12-17 after close) 7 lots +6.50R across Testing B/D/E and GEN.
  Losers: CCL −1.16, FDS −1.19, KBH −1.15 / −1.20, LEN −1.32 over 4 lots.
- Reading: the fault cost nothing measurable over the holidays (+8R on 28 lots, one-day-driven, day t ≈ 0). It is
  still a broken owner rule (2026-10-07), and from **01-11 (banks) and especially 01-25** the daily reporter count is
  10–30× the holiday level (research/bdi/greenweek_0102/earncal weekly counts), so the forward side matters then.
- Files: `impact.json`, `flagged_lots.csv` (every flagged lot), scripts `load.py` (from grossedge/load.py, + Graveyard),
  `news_scan.py` (Alpaca news GET, 1,828 symbols, 11-24..01-02, 456 matches), `impact.py`.

## 3. Fix proposal (housekeeping PR, after hours; `fix_earnings.diff` in this folder)
It touches runtime code on Primary's live path (the symbol universe), so rule 27 applies: open unmerged, skeptic
review, merge after hours before 01-11. It changes no setup, exit, sizing or filter rule — it restores the owner's
existing 10-07 rule. Tested in a scratch worktree of `claude/intraday-trading-system-witis4`:
`pytest tests/test_earnings.py tests/test_options_watch.py tests/test_team.py tests/test_playing_time.py` → 46 passed
(one new test, `test_carried_calendar_covers_a_later_outage`).

`mcf/data/earnings.py`:
1. `HEADERS` (lines 19-20): current Chrome UA + `Accept-Language`.
2. `_http_get` (lines 42-47): `timeout=(5, 20)` and 2 retries with 2 s / 4 s backoff (worst case ~70 s before the
   fallback, the job starts ~09:50 ET and never enters at the open).
3. **Carried calendar** (the real fix): on a good day also fetch `HORIZON = 10` weekdays past the window and save
   `state/earnings/calendar-<day>.json` (`{"covers": <last date fetched>, "symbols": {...}}`, universe names only;
   published with the existing `earnings` path, `mcf/cli.py:228`). On a failure day `_carried()` uses the newest
   such file ≤ `CARRY_DAYS = 14` old whose `covers` reaches today's window end, restricts it to today's window,
   merges the news hits, and marks `source = "nasdaq-carried-<d>(+news)"`, `complete = true`. With this in place,
   the 12-17 calendar would have covered every session 12-18..12-31 (covers to 01-06).
4. News fallback (lines 59-63): page through `next_page_token`.
5. Warnings prefixed `::warning::` so the run page shows them.

```diff
@@ def _http_get
-    resp = requests.get(url, headers=HEADERS, timeout=15)
-    resp.raise_for_status()
-    return resp.json()
+    for k in range(tries):
+        try:
+            resp = requests.get(url, headers=HEADERS, timeout=(5, 20))
+            resp.raise_for_status()
+            return resp.json()
+        except Exception:
+            if k == tries - 1:
+                raise
+            time.sleep(2 * (k + 1))
@@ def blackout  (success branch)
+        if cache:   # keep the calendar (+HORIZON weekdays) so a later outage can carry the forward side
+            cal2, covers = {s: list(v) for s, v in cal.items() if s in want}, dates[-1]
+            try:
+                for s, v in _nasdaq(ahead, get or _http_get).items():
+                    if s in want:
+                        cal2.setdefault(s, []).extend(v)
+                covers = ahead[-1]
+            except Exception:
+                pass
+            (cache.parent / f"calendar-{day}.json").write_text(json.dumps({"covers": str(covers), "symbols": cal2}))
@@ def blackout  (failure branch)
+        carried, frm = _carried(day, n, cache.parent.parent if cache else None)
 ...
+        if carried:
+            for s, v in carried.items():
+                if s in want:
+                    res["symbols"][s] = sorted(set(res["symbols"].get(s, [])) | set(v))
+            res.update(source=f"nasdaq-carried-{frm}" + ("+news" if res["source"] == "alpaca-news" else ""), complete=True)
```
(full diff with `_carried()`, the paging loop and the test: `fix_earnings.diff`.)

**Important limit:** the carried calendar only helps once Nasdaq answers at least one day. It has not answered since
12-18, so before 01-11 one of these is also needed (owner / operator choice, not done here):
- (a) fetch the calendar ONCE per day (e.g. in the evening EOD job or one prep job) and publish it to `mcf-data`
  for all accounts to read — cuts the 10-job morning burst 10×, may be enough to get un-throttled;
- (b) a second calendar source reachable from runners (Yahoo via the existing `earnings-data.yml` yfinance code, or a
  keyed API such as Finnhub / FMP / Alpha Vantage through the repo secrets) written in the same `calendar-<d>.json`
  shape; or
- (c) a one-off seed: run `_nasdaq` over 01-04..01-29 from any machine that Nasdaq answers and commit the
  calendar file to the data branches.
Also: `.github/workflows/options_watch.yml:77` → `pip install -q -e ".[alpaca]"`; and a watchdog system-fault line
when `health.earnings_source` is not `nasdaq*` (owner rule 2026-11-23 allows system-fault messages).

Rule-change context: no setup / exit / sizing rule changed inside 12-02..12-31 that this count depends on; the
ARENA rulebook (from 12-02) and holiday sessions (12-24 half day, 12-25 / 01-01 closed) apply to the whole window.
