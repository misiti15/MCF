Educational only — not financial advice

# KQ-05 dealer gamma — data build (run 2026-12-30-KQ)

Data builder only. **No gamma estimate and no afternoon return is computed here**; that is fixed by the
pre-registration (written separately). Everything below is a **measurement** (descriptive count), not a trade result.
Built 2026-12-30 22:43-22:53 ET (outside market hours). All requests were GET.

## Numbers first

| item | count |
|---|---|
| NYSE sessions in the study window | **630** (170 in 2024-03-01..2024-10-31, 460 in 2025-03-03..2026-12-29) |
| Sessions with usable same-day-expiry OI | **629** (2025-03-03 blanked, see "Locked block") |
| SPY contracts expiring on their session (table rows) | **202,822** |
| ... with an OI value reported | 146,971 (72%) |
| ... with OI > 0 | 146,088 |
| Contracts per session | min 108, median 310, max 766 |
| Distinct strikes with OI > 0 per session (629 sessions) | min 54, median 136, max 383 |
| Sessions with no contracts returned | 0 |
| Sessions with thin OI (< 50 strikes with OI > 0) | 1 (2025-03-03, only because it was blanked); none otherwise |
| Contracts whose `open_interest_date` is AFTER the session | **0** |
| 1-minute bars kept (regular hours) | 245,250 |
| Full days | 624, every one with 391 bars (09:30..16:00 inclusive) |
| Half days (13:00 ET close) | 6, each with 211 bars: 2024-07-03, 2025-07-03, 2025-11-28, 2025-12-24, 2026-11-27, 2026-12-24 |
| Sessions with missing bars / fewer than 20 bars in 09:30-09:49 | 0 / 0 |
| Sessions with no prior close | 1 (2025-03-03, by rule) |
| Sessions with no trailing vol | 21 (2025-03-03..2025-03-31, restart after the locked block) |

API requests: **692 in total** = 2 calendar + 4 daily bars + 56 one-minute-bar pages + 630 option-contract calls
(one per session, no session needed a second page), plus 4 probe calls before the run (2 contract, 1 calendar, 1 bars).
Paced at one request per 0.55 s or slower (about 109 per minute at most; limit 150).

## Files

| file | what it is |
|---|---|
| `code/fetch.py` | pulls calendar, daily bars, 1-minute bars and expiring contracts into `data/raw/` (resumable) |
| `code/build.py` | turns `data/raw/` into the three tables and `build_stats.json` |
| `data/oi.csv.gz` | one row per SPY contract expiring on its session (0.9 MB) |
| `data/spy_1min.csv.gz` | SPY 1-minute bars, regular hours (3.5 MB) |
| `data/facts.csv` | one row per session, decision-time inputs only (0.1 MB) |
| `data/build_stats.json` | every count in this note, machine-readable |

`data/raw/` (77 MB of API dumps) was deleted after the build. Folder size now 4.4 MB. To rebuild: run `fetch.py`
then `build.py` (keys from the environment; never printed or written).

## Field definitions

### oi.csv.gz
- `session` — the NYSE session D; also the contract's expiration date (same-day expiry only).
- `type` — `call` / `put`. `strike` — strike price in dollars (raw, unadjusted).
- `open_interest` — the contract's LAST open interest as Alpaca stores it for the expired contract; blank when Alpaca
  reports none (55,655 rows, mostly far-from-the-money strikes; treat blank as "not reported", in practice zero).
- `open_interest_date` — Alpaca's date stamp for that OI; blank when no OI; `LOCKED` for the blanked rows of 2025-03-03.
- Only root symbol `SPY`, 100-share, American style. 4 non-standard `1SPY` contracts (2024-06-21, 2025-12-19, no OI)
  were dropped. No duplicates on (session, type, strike). The option's own `close_price` was **not** kept.

### spy_1min.csv.gz
- `session`, `minute` (bar START time, US Eastern, `HH:MM`), `o`, `h`, `l`, `c`, `v`. SIP feed, **raw** prices
  (no split or dividend adjustment), so prices compare directly with strikes on the same day.
- Kept bars: 09:30 up to and including the closing minute (16:00, or 13:00 on half days). The 16:00 / 13:00 bar holds
  the closing-auction print and a little after-close trading; a study that wants "the last regular minute" should use
  15:59 (12:59 on half days).

### facts.csv (630 rows; decision-time inputs and neutral descriptors only)
| column | meaning |
|---|---|
| `session`, `weekday` | session date, Mon..Fri |
| `close_time_et`, `is_half_day` | scheduled close from the Alpaca calendar; 1 = 13:00 close |
| `is_monthly_opex` | 1 on the third Friday of the month, or the session before it when that Friday is a holiday (2025-04-17, 2026-06-18). 30 sessions |
| `is_quarterly_opex` | monthly opex in Mar / Jun / Sep / Dec |
| `is_last_session_of_month` | 1 on the last session of a calendar month (known in advance from the exchange calendar) |
| `prior_session`, `prior_close` | previous session and its official close (daily bar, raw). Missing on 2025-03-03 |
| `open_official` | the official opening price of D (daily bar open, raw); printed seconds after 09:30 |
| `open_0930` | open of the 09:30 one-minute bar (largest gap to `open_official`: $0.10) |
| `px_0950` | **the 09:50 price = close of the 09:49 bar** (last trade before 09:50:00) |
| `open_0950_bar` | open of the 09:50 bar (first trade at or after 09:50:00); alternative, slightly later |
| `high_0930_0950`, `low_0930_0950`, `vol_0930_0950`, `n_bars_0930_0950` | high, low, volume and bar count over the 20 bars 09:30..09:49 |
| `rv20_ann` | trailing 20-session realised vol known at D's open: sample standard deviation of the 20 daily log returns of the dividend-and-split-adjusted close ending at the close of D-1, times sqrt(252). Range 0.054..0.537, median 0.121 |
| `n_bars_rth` | number of regular-hours bars in spy_1min for D (391 or 211) |
| `n_contracts` | contracts expiring D returned by Alpaca |
| `n_contracts_oi`, `n_strikes_oi` | contracts with OI > 0; distinct strikes with OI > 0 (call or put) |
| `n_call_strikes_oi`, `n_put_strikes_oi` | strikes with call OI > 0 / put OI > 0 |
| `call_oi_total`, `put_oi_total` | summed OI (contracts) across the D-expiry calls / puts |
| `oi_date_convention` | how the OI date stamp relates to D for the rows with OI > 0 (see next section) |
| `oi_locked` | 1 when the session's OI was blanked because its date stamp is in the locked block |
| `oi_thin` | 1 when `n_strikes_oi` < 50 |

There is no afternoon price, return or range anywhere in facts.csv. spy_1min necessarily contains the afternoon bars
(the scoring step needs them); the pre-registration must be committed before anyone computes outcomes from them.

## What the OI number is, and its date stamp

For a contract expiring on D, Alpaca's last OI is the count published for the start of D (the clearing house counts
positions after the close of D-1). It is public before the 09:30 open of D. The date stamp changes convention:

| `oi_date_convention` | sessions | where |
|---|---|---|
| `same day (D)` | 137 | 2024-03-01..2024-09-20 |
| `prior session (D-1)` | 491 | from 2024-09-23 on, plus 2024-03-08, 2024-05-06, 2024-06-07 |
| `older than D-1` | 1 | **2024-06-10** (Monday): OI stamped 2024-06-06, two sessions old |
| `none` | 1 | 2025-03-03 (blanked) |

No stamp is ever later than D (0 rows). Open points for the pre-registration to decide, not settled here:
- The "same day" era and the "D-1" era are assumed to be the same number under two labels. That is the dispatcher's
  reading and matches how the clearing house publishes OI; it cannot be proven from this data alone. A robustness
  split by `oi_date_convention` (137 vs 491 sessions) is cheap and worth pre-registering.
- 2024-06-10 carries a stale count (call 59,919 / put 125,654, about half its neighbours). Suggest excluding it.
- 168 rows on 14 sessions in March 2024 carry a stamp weeks old but OI = 0: harmless.
- Same-day-expiry OI is only one slice of all SPY open interest. OI of later expiries as of D does not exist in this
  source (only their final value), so it was not fetched.
- OI is a start-of-day count. Same-day (0DTE) trading after the open changes positions and is not visible.

## Time zones and DST

Bar timestamps arrive in UTC. Each is converted with the `America/New_York` tz database, so 09:30 ET is 13:30 UTC in
summer and 14:30 UTC in winter with no hand-coded offset. Checks that would catch a DST slip all pass: every one of
the 630 sessions has a 09:30 bar and 20 bars in 09:30..09:49, every full day has exactly 391 bars, every half day 211,
and `open_0930` is within $0.10 of the official open on every session (a one-hour shift would break all three across
the March and November clock changes: 2024-03-10, 2025-03-09, 2025-11-02, 2026-03-08, 2026-11-01).
Session and half-day times come from the Alpaca calendar, which is already in ET.

## How the locked block (2024-11-01..2025-02-28) was avoided

- Every request range is asserted against the block in `fetch.py` before it is sent. Calendar, daily bars and
  1-minute bars were requested as two separate ranges: ..2024-10-31 and 2025-03-03.. (bars with explicit ET offsets,
  04:00 on the first day to 20:00 on the last). Contracts were requested only for expiries on study sessions.
- No look-back reaches into it: `prior_close` is missing on 2025-03-03 and `rv20_ann` restarts, first available on
  2025-04-01 (21 closes from 2025-03-03).
- **One thing to report honestly:** the contracts expiring 2025-03-03 came back with OI stamped 2025-02-28 (the D-1
  label). That is a number dated inside the locked block, and it could not be known before the response arrived. The
  196 OI values were blanked in `build.py` (`open_interest` empty, date `LOCKED`, `oi_locked` = 1), never tabulated
  or scored, and the raw dump is deleted. Session 2025-03-03 therefore has bars but no OI: 629 usable sessions.
- Final check on the saved files: 0 bar rows and 0 OI rows carry a date in the block.

## Known gaps and cautions

1. 2025-03-03: no OI, no prior close. 2025-03-03..2025-03-31: no `rv20_ann` (21 sessions).
2. 2024-06-10: stale OI (see above).
3. Six half days: the "afternoon" is short or absent; the pre-registration should say how they are treated.
4. The 16:00 bar includes after-close prints; use 15:59 for a clean last regular minute.
5. No VIX (hosts blocked); `rv20_ann` is the only volatility input.
6. About 28% of listed contracts have no OI reported; coverage by strikes is never thin (minimum 54 strikes).
7. The largest-OI days are quarterly monthly expiries (2025-03-21, 2024-03-15; max call total 1.84 M, put total 4.38 M contracts vs medians
   0.20 M / 0.25 M): a gamma estimate will be dominated by those days unless it is scaled.
8. Costs: nothing here is a trade, so no cost is applied. Any trade-like score later must use LR8 (`mcf.costs`).

Configurations tried: 0 (no signal or rule was evaluated in this step).
