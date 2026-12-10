# Hunch today: what it predicts, how, and how it is scored

*Educational only - not financial advice. Hunch is research only: it places no orders and must not start driving orders.*
Source: mcf/hunch/*.py on the research branch (identical to the code branch claude/intraday-trading-system-witis4 for
mcf/hunch), .github/workflows/hunch.yml, research/hunch/u200/M1_report.md, live scoreboard on branch mcf-data-hunch.

## 1. What is predicted (metric M1)
- Bar: 3-minute RTH bars built from 1-min SIP bars, bucket b = (minute - 09:30) // 3, b = 0..129; bar b closes at
  09:33 + 3b. Empty buckets are carried flat (`filled` = 1) and never guessed or scored. Half days end at the calendar
  close (live uses `mcf.data.bars.close_min`; the frozen replay used a fixed 16:00 grid).
- Target M1: next bar (b+1) close > this bar (b) close. TIES (next close == this close) COUNT AS 0 ("not higher").
  Ties are ~2.6% of slots overall, far more on low-priced names (NOK, AAL, T, PFE...), which is why the majority class
  in the replay is "down/not-up" (base 50.9%) and why per-ticker base rates reach 55-57%.
- Guess slots: every bar closing 09:51..15:51 (b = 6..126, 121 per ticker-session); the decision time is bar b's
  close; skipped if bar b or b+1 is a filled bar, ATR not finite, or it is the first session of a data segment (warm-up).
- Universe: research/hunch/universe200.txt (200 symbols: SPY, QQQ, IWM, the 19 most-traded live names, then the most
  liquid names by 20-day dollar ADV to 2026-11-04; SMH and IBIT are in it). Survivorship: today's liquid names.

## 2. Features (mcf/hunch/data.py; all from bars <= b, ATR = Wilder-14 of 3-min bars)
21 frozen-replay inputs (`FEATURES`): ret1/ret3/ret5 (ATR units), vwap_atr, rsi14, rsi5, vol20, pressure (close
location x vol20), gap %, fo (from open, ATR), orh/orl (vs 09:30-09:45 opening range), pdh/pdl (vs prior-day RTH
high/low), atr_pct, tod, spy_ret1, spy_fo, qqq_ret1, qqq_fo, sector_ret1 (SMH for semis, IBIT for crypto names, else
SPY). LEARN1 extras live since 2026-11-19 (`EXTRA`): breadth_open, breadth_ret1 (cross-section of the 200 at the same
close), sector_fo, vol_tod (vs same bar previous 5 sessions), roll_spread (Roll spread proxy). Winsorized at fixed
limits. Learners add 5 time-of-day dummies and (pooled) a per-ticker intercept. No order-book / quote features, no
multi-bar-horizon targets, no cross-sectional ranking features beyond breadth, no intraday seasonality per ticker.

## 3. Learners (mcf/hunch/learners.py)
- pooled:logreg (LIVE headline `p_pooled`): one online logistic regression shared by all tickers, SGD lr 0.02, L2 1e-4,
  running past-only z-scaler (clip +-5), minibatch = one 3-min step across all tickers.
- ticker:logreg (LIVE `p_own`): one online logistic per ticker, lr 0.002, one row per update.
- pooled:gbt (replay only): depth-2 histogram boosted trees on 10 quantile bins, 60 rounds, refit every 20 sessions on
  the previous 120. Replay's best (VALID 51.44% vs base 50.93%, +0.51 pp, day-z 4.34).
- Hyper-parameters fixed in advance, never tuned. Online protocol: at each step update on the previous step's answers,
  then predict (no look-ahead).

## 4. How live hit rate and base rate are computed (mcf/hunch/live.py)
- Live job (hunch.yml) every 3 min 09:51-15:54 ET; guesses written once, never revised; scored when bar b+1 closes.
  Model state carried day to day (state/model.npz on mcf-data-hunch; seeded from the replay end state + LEARN1 extras
  appended with zero weight).
- hit_pooled / hit_own = share of scored live (non-backfill) guesses where (p > 0.5) == outcome.
- base_rate column = the majority answer over ALL earlier scored guesses (pooled cumulative yes/no counts carried in the
  model), applied as one constant guess to every ticker. It is not the same-day ex-post majority. Recently it flips
  with the regime; scoreboard 11-05..12-09: pooled 50.83%, own 51.35%, base_rate 51.49%, same_last 48.78%, mom20
  50.02% (563,950 scored). 12-09: pooled 53.13% vs base_rate 52.05%.
- Replay (research/hunch/u200/M1_report.md): hit = mean over scored slots; day-clustered z of paired hit difference vs
  best baseline; multiple-testing bar sqrt(2 ln N).

## 5. Known weaknesses
1. Edge is tiny: ~+0.3 to +0.5 pp over the majority guess in replay, ~0 or negative live (pooled 50.83% vs 51.49%).
2. Ties-as-down target mixes tick-size effects with direction; per-ticker base rates of 53-57% on low-priced names are
   largely ties. Hunch has no tick-size / price-level awareness (no feature for "price in cents per ATR") so it cannot
   learn "this name ties a lot" except through the pooled per-ticker intercept.
3. Pooled logreg is linear with a shared slope across 200 very different names (ETFs, leveraged ETFs, small caps).
4. Online SGD with fixed lr, no decay / no regime adaptation; per-ticker model learns very slowly (lr 0.002, 1 row per step).
5. Probabilities are never used: guesses are always made at 100% coverage; no abstention / confidence ranking; no
   calibration check.
6. Features are mostly the trading-setup indicators (RSI, VWAP, OR) - little microstructure (bar-level reversal,
   last-1-min return inside the 3-min bar, volume imbalance, spread), no cross-sectional lead-lag (e.g. index/sector
   leading single names within the bar), no time-of-day x feature interactions beyond 5 intercepts.
7. Base-rate baseline in live is a cumulative constant; the "edge" reported day to day swings with the up/down share
   of the day (12-09 up day => always-up wins).
8. Live seed was trained on 21 inputs; 5 extras were bolted on at zero weight, so live state != any replayed config.

## 6. Baseline: current Hunch re-walked on DEV (2-year cache replay, pack/evaluate.py)
Walk-forward online from 2024-09-16 (locked block skipped) with the live inputs (ALL_FEATURES, 26), universe200,
half days at calendar close. DEV = 2025-09-02..2026-11-10, 301 sessions, 7,245,499 guesses. Majority class = DOWN
(not-up; ties count as down), base rate 51.094%; always-up 48.91%. Configurations run: 4 learners + 2 references.

| learner | hit | edge vs base (pp) | day-t | days edge>0 | logloss skill | Brier skill | ECE | edge @50% | @20% | @10% |
|---|---|---|---|---|---|---|---|---|---|---|
| pooled:logreg (live p_pooled) | 51.236% | +0.14 | 1.61 | 53% | -0.26% | -0.35% | 0.022 | +0.58 | +0.81 | +0.86 |
| ticker:logreg (live p_own) | 51.402% | +0.31 | 3.64 | 62% | -0.19% | -0.25% | 0.024 | +0.77 | +1.10 | +1.25 |
| pooled:gbt (replay only) | 51.439% | +0.34 | 3.86 | 61% | +0.07% | +0.09% | 0.002 | +0.36 | +0.10 | +0.05 |
| pooled:logreg 21 inputs | 51.299% | +0.21 | 2.30 | 55% | -0.19% | -0.25% | 0.019 | +0.62 | +0.80 | +0.91 |
| ref same_last | 49.106% | -1.99 | -17.5 | 14% | | | | | | |

Coverage edges are vs the covered subset's own majority (ex post). Accuracy at coverage 100/50/20/10%:
pooled:logreg 51.24 / 52.02 / 52.74 / 53.06; ticker:logreg 51.40 / 52.31 / 53.43 / 54.40 (its confident subset leans on
tie-heavy low-priced names: subset base 53.2% at 10%); gbt 51.44 / 52.42 / 53.32 / 53.78 (gains equal its subset base).
Reading: the logistic models are mis-calibrated (log loss WORSE than a constant), so their p_up is not a usable
confidence; edge is concentrated 12:03-15:00; same_last at 49.1% => bars mean-revert slightly (a down-majority + reversal
effect). Live (11-05..12-09): pooled 50.83% vs live base_rate 51.49%.
