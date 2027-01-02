Educational only — not financial advice

# B27 panel notes (data only, nothing scored)

Source: **2-year history bars** (stored SIP 1-minute packs in the GitHub releases, made into 5-minute bars). No Alpaca calls. Locked block 2024-11-01..2025-02-28 never read.

- **Sessions built:** 475 (2024-09-16..2026-12-31; none in 2024-11-01..2025-03-31). Packs listed: 475; failed to build: [].
- **Full sessions usable:** 468. Half days: 5. Cut short: 2.
- **Symbols per session:** median 2222 (min 1604, max 2572).
- **Daily history:** the packs hold about 80 calendar days, so at most 57 prior daily returns, not 60 (median 54, min 20).
  Sessions with fewer than 40 daily dates: 20 (2025-04-01..2025-04-29: the pack starts 2025-03-01, right after the locked block).
  Sessions with fewer than 20 daily dates: 0.
  Median share of symbols with >= 20 daily returns: 99.9%; with >= 40: 99.6%.
- **Adjustment:** split-adjusted only (as of each pack's fetch date). Not dividend-adjusted: ex-dividend days read slightly too low.
- **5-minute bars present 09:50-15:55 on full sessions:** median 98.6%, lowest 96.7%. SPY has all 78 bars on every full session.

## Sessions cut short (stored 1-minute file stops early) — drop these
| session | last 1-minute bar (ET) | SPY 5-min bars (of 78) | last 5-min bar with prints | share of bars present 09:50-15:55 |
|---|---|---|---|---|
| 2026-12-02 | 12:02 | 31 | 30 | 35.9% |
| 2026-12-15 | 10:43 | 15 | 14 | 14.7% |

## Half days (13:00 close) — no real 15:55 bar
The stored files keep the thin late prints after 13:00 (SPY shows all 78 bars, about 15-19% of symbols print), so a half day is NOT visible from the file's last minute: use the list (`panel_lib.HALF`) or the share of bars present.
| session | last 1-minute bar (ET) | SPY 5-min bars (of 78) | last 5-min bar with prints | share of bars present 09:50-15:55 |
|---|---|---|---|---|
| 2025-07-03 | 15:59 | 78 | 46 | 60.4% |
| 2025-11-28 | 15:59 | 78 | 43 | 59.2% |
| 2025-12-24 | 15:59 | 78 | 42 | 57.4% |
| 2026-11-27 | 15:59 | 78 | 77 | 58.7% |
| 2026-12-24 | 15:59 | 78 | 42 | 57.6% |

## Full sessions with the thinnest bars (kept)
| session | last 1-minute bar (ET) | SPY 5-min bars (of 78) | last 5-min bar with prints | share of bars present 09:50-15:55 |
|---|---|---|---|---|
| 2025-12-26 | 15:59 | 78 | 77 | 96.7% |
| 2024-10-14 | 15:59 | 78 | 77 | 97.3% |
| 2025-04-25 | 15:59 | 78 | 77 | 97.5% |
| 2025-07-21 | 15:59 | 78 | 77 | 97.6% |
| 2025-07-25 | 15:59 | 78 | 77 | 97.6% |

## Daily returns above 50% in size (flagged, kept)
1085 symbol-dates on 527 symbols (list: panel_big_daily_returns.csv; per session: `d_big` in the npz and `n_flag_big_daily` in panel_coverage.csv).
The pack cannot tell a real move from a missed split. `panel_lib.daily_beta(..., drop_big=True)` leaves them out.
