Educational only — not financial advice

# GW3 LONGCOVER — pre-registration (written 2027-01-02 before any scoring)

Study: long setups that make money when the tape rises (coverage for a ~79%-short book). BDI priority (b).
Prior results this must not repeat (cited, not re-run): upday_1127 (SQZ VWAP reclaim after 10:30, RSL leaders reclaiming
the open by 11:30, GUP gap-up VWAP hold: 0/16, best R1 −0.004R; SQZ corr −0.25/−0.32 with Primary but a beta bet, fails
random control); upday_1218 (up-morning gated longs 0 of 3,358 configs); explorer B4 (sector leader−laggard −1.25 bp/day),
B5 (failed-morning followers −2.8 bp), B15 (long loss since ARENA = cost, not picking). New here: AFTERNOON timing
(entries 12:30–14:30, after the morning has played out), a market-turn trigger measured on SPY after its morning low,
a stock-level flush/higher-low structure, and the morning-OR-failure → afternoon-reclaim structure. None was tested
in those studies (upday_1127 entries end 11:30/13:30 and are VWAP/open reclaims; B5 is leader−laggard spread, not a long).

## Part 1 — Live long setups by SPY direction (descriptive, no pass bar)
- Source: Live, journal run 1, A–H + Gen, closed lots 2026-12-02..12-31 (21 sessions), R after LR8 (`with_cost_r`).
- SPY day direction after 09:50: ret = SPY close of 15:59 bar / close of 09:50 bar − 1. UP > +0.20%, DOWN < −0.20%, else FLAT.
- Afternoon direction: 13:00 bar close → 15:59 bar close. PM-UP > +0.15%, PM-DOWN < −0.15%, else PM-FLAT.
- Per long setup (≥ 20 lots): lots, days, avg R, w/o best day, w/o top 2, best-day share, day t, avg R on UP / DOWN days,
  on PM-UP / PM-DOWN days, and (for lots entered ≥ 12:30) the same. "Already does the job" (label only): avg R > 0,
  w/o best day > 0, avg R on UP days > 0 AND on PM-UP days > 0, avg R on DOWN days ≥ −0.15.
- Daily correlation of each with the A–H short book daily R (same sessions).

## Part 2 — new long mechanisms (2-year backtest, own bar engine on the 1,226-symbol 1-min cache)
Data: cache 2024-09-16..2026-12-03; LOCKED 2024-11-01..2025-02-28 dropped at load (assert). Universe: names whose
data/universe.csv name contains "Common Stock", "Ordinary Share" or "Depositary" (no ETFs / funds / leveraged products);
prior-20-session median dollar volume ≥ $25M, price ≥ $10. ATR14 = daily true range from the cache's daily aggregation,
prior days only. All features use bars that are CLOSED at decision time; entry = OPEN of the next 1-min bar.
Exits: stop (filled at stop; gap through → bar open), target limit filled only if the bar high trades through target
by max($0.02, 3 bp); stop first if one bar spans both; otherwise flatten at the 15:55 bar close.
Costs: LR8 `mcf.costs.lot_costs` (entry 1 bp, stop max($0.02, 4 bp), market exit max($0.01, 1 bp), target at limit,
SEC/TAF/CAT by date), 100-share notional lot, R = (pnl − cost)/risk. Cost filter: skip when the LR8 stop-exit cost
> 0.15R (arena rule). Risk must be 0.25%–3% of price. STRICT sensitivity: + 2 bp half-spread on entry and on exit.
One trade per symbol-day per config. Per day top K = 10 names by the config's rank (ties by dollar volume).

M1 PM-TURN (relative-strength leaders when the tape turns up in the afternoon). Market trigger T = first minute in
12:30–14:30 with: SPY session low (09:30..t) set after 11:00 and ≥ 15 min before t; SPY low ≤ SPY 09:50 close − 0.30%;
SPY close(t) ≥ session low × (1 + th). Stocks at T: above session VWAP, RS = stock ret(09:50→T) − SPY ret(09:50→T) > 0;
top 10 by RS. Stop = stock low of the last 30 min before T − 0.05%.
  M1a th 0.25% target 2R; M1b th 0.25% flatten; M1c th 0.40% target 2R; M1d th 0.40% flatten.
M2 FLUSH-HL (post-flush higher low, liquid large caps = top 300 by prior-20d dollar volume among eligible). 5-min
bars from 09:30. Flush: after 10:30 the session low L1 is ≥ k × ATR14 below the session high set before L1. Higher low:
at least 3 five-min bars after L1's bar, the lowest low after L1's bar L2 ≥ L1 + 0.10 ATR. Trigger: a 5-min bar ending
10:35–14:30 closes above the highest high between L1's bar and the current bar (exclusive). Stop = L2 − $0.02. First
trigger per day. Rank = earliest trigger, then dollar volume.
  M2a k 1.0 target 2R; M2b k 1.0 flatten; M2c k 1.5 target 2R; M2d k 1.5 flatten.
M3 OR-RECLAIM (failed opening-range breakdown reclaimed in the afternoon). OR = 09:30–09:49 high/low. Stock traded
below OR low at some point 09:50–12:00; a 5-min bar ending 12:30–14:30 closes above OR high and above session VWAP.
Stop = OR midpoint. Rank = earliest trigger.
  M3a target 2R; M3b flatten; M3c + RS filter (stock ret 09:50→T > SPY) target 2R; M3d + RS filter flatten.
Configs: 12 (cumulative count stated in NOTES).

Splits (walk-forward by date, nothing tuned): DEV = 2024-09-16..2024-10-31 + 2025-03-03..2025-12-31; HOLDOUT =
2026-01-02..2026-12-03 (scored once). LIVE-WINDOW = same engine on the full-universe daily packs 2026-10-26..12-31
(rstore packs + Alpaca GET 12-30/12-31, same eligible names) — correlation only, overlaps HOLDOUT to 12-03.

Random control: each trade gets a random eligible common stock of the same day entered at the same minute with the same
% stop distance and the same exit rule; 20 draws; report the draw p95 of mean R (after LR8).

Correlation with the short book: (i) LIVE-WINDOW daily R vs Live arena (non-Graveyard) short-book daily R on common
sessions (setup_day panel 10-26..12-30 + journals 12-31); (ii) 2-year proxy: daily R vs SPY 13:00→close (the afternoon
short book correlates −0.59 with it, REVIEW §1), expected positive.

PASS (per config, all must hold): DEV avg R > 0 and HOLDOUT avg R > 0 after LR8; HOLDOUT avg R w/o best day > 0 and
w/o top 2 > 0; best-day share < 50%; HOLDOUT day t ≥ 2.64 (Bonferroni 0.05/12 one-sided); HOLDOUT mean > random p95;
HOLDOUT avg R on DOWN days ≥ −0.15R; LIVE-WINDOW daily corr with the short book < 0 (and 2-year corr with SPY
13:00→close > 0). PROMISING: HOLDOUT avg R > 0, w/o best day > 0, day t ≥ 1.5, corr < 0 (debatable route only if it
has a promising parent — none of these has a Live parent, so PROMISING ≠ admission). Otherwise FAIL.
