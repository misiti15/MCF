# FASTVAL round 1 — "vendors" — pre-registration

*Educational only — not financial advice. Research only (no orders / config / setups / exits / PRs). Locked block
2024-11-01..2025-02-28 never read. Written 2026-12-22 before any hold-out scoring.*

## Question
Can an outside tool or data source close the Session-replay-vs-live gap (baseline: replay hold-out/clean 94.1% match,
6.2% extra, +0.036R bias) or speed evaluation? Desk research covers Alpaca quotes/trades, Polygon (Massive) flat
files, Databento, Tick Data LLC, QuantConnect LEAN, Nautilus Trader, vectorbt PRO, Backtrader, Zipline-reloaded,
TradeStation / IBKR paper. Only the Alpaca historical quotes API is actually wired (already paid for, 10,000 req/min).

## Hands-on test Q (Alpaca SIP NBBO quotes re-pricing of Session replay fills)
Base = the existing as-traded Session replay predictions (baseline/tools/replay_aslive_pred.parquet, same cover).
Signals / which trades are unchanged (quotes cannot fix timing, ETB or the ARENA book); only prices change:

- Q0 diagnostic (calibration matched pairs only): NBBO at live's own entry time vs live fill; NBBO at replay's entry
  time vs live fill. Tells whether quotes explain live fills.
- Q1 entry re-price: replay entry := NBBO touch (ask for buys, bid for sells) at replay entry_time + `k_e` bps
  adverse; r_new = r_old − side·(entry_new − entry_old)/risk (risk = |entry_old − stop|, cost unchanged).
- Q2 = Q1 + flatten re-price: flatten exits := NBBO touch (bid to sell long, ask to buy back short) at the rule time
  15:55 (12:55 on half days) + `d` seconds, + `k_x` bps adverse.
- Parameters fitted on CALIBRATION matched pairs only: `k_e` = value making mean entry gap 0 vs live, capped at the
  CI-safe side (round up to 0.5 bps); `d` = calibration median live flatten delay; `k_x` likewise for flatten exits.
  Also the parameter-free variants (k = 0). Configurations: Q1(k=0), Q1(fit), Q2(k=0), Q2(fit) = 4; each scored
  calibration all/clean during build; hold-out all/clean scored ONCE after this file, all reported.
- Pass criteria = the viability bar via baseline/score_method.py (B1-B4). Expected: B1 unchanged (prices only), B2 is
  the target (needs |bias| <= 0.01R and CI lower <= 0), B3 may move, B4 = replay speed + quote fetch time.

## Speed
Quote fetch measured as seconds per trade; added to the baseline replay cost (27 s × setup per account-session
marginal, 643 s fixed) for the 60-session B4 estimate.

## Engine installs
LEAN needs .NET/Docker (not here) -> desk only. Nautilus / vectorbt / backtrader: wheel-size check only (disk ~2.9 GB
free); none fixes a mismatch source by itself (all top sources are data/rules: bar timing, ARENA book, ETB).
