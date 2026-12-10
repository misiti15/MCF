# MH sector / index family: results (2026-12-10)

*Educational only - not financial advice.* Source: **2-year screen** (E2 lab frames, 5-min bars, `mcf.research.gates.lab_trades`,
LR8-basis production costs with the time-of-day entry multiplier, one trade per symbol-day, cap 10 entries per config per day).
LIVE_OOS = the same engine on the frames' 11-02..12-03 sessions (not live fills). "Live catalogue" = research/bdi/moves/moves.csv
via the pack's live_capture.csv (Live, primary_set, 11-02..12-03: 1,050 moves, 58 caught = 5.5%). Locked block never read. T2 (2023-24) is not
in this container, so Tier A can only be "MET on T1, T2 not scorable". Nothing committed; no config touched.
Pre-registration: PREREG.md (written before scoring). Configurations tried: **60** (SX1 16, SX2 16, SX3 12, SX4 16), all reported below.
Try-count bar t_required(60) = 2.86. Rule-change context: none relevant (screen engine; no live setup involved).

## Headline
- **No setup passes the pre-registered EDGE bar** (VALIDATE avg R > 0, w/o best day > 0, day t >= 2.86, FIT > 0, beats random). The highest VALIDATE day t in all 60 configs is 0.03.
- **The "who will move" part works. The money part does not.** Sector-surge leaders (SX1), leveraged-fund trend rides (SX3) and lone movers in a quiet sector (SX4) pick symbol-days that go on to be top-25 movers on the rule's side AFTER entry at **7-20x the base rate** (forward lift, VALIDATE). But in the lab exits (target / stop only 0.25 ATR) these high-volatility names hit the stop about as often as the target, so avg R ends up close to a random later bar in the same names (RANDOM-post).
- **Sector-flow direction does not supply the missing direction edge.** SX1 longs are REALLY BAD in 6 of 8 configs (the other 2 DEBATABLE, VALIDATE <= +0.003). SX2 catch-up laggards have no selection at all (forward lift 0.8-1.1x on VALIDATE): they are not a move-hunt setup.
- **Capture:** the four finalists together are in 3.1% (FIT) / 3.3% (VALIDATE) / 3.8% (LIVE_OOS) of the day's top-25 rest-of-day moves, on the right side and before the extreme. On the live catalogue they add at most **+18 of 1,050 moves (+1.7 pp)** over the 5.5% the live system caught (SX4 +16, SX1 +2, SX2 0, SX3 0). The highest-capture config (SX3-M0.5-A: +30 moves, +2.9 pp live) is REALLY BAD (T1 comb -0.060R, t -3.40).
- **Harness warning for the whole swarm:** the pack's RANDOM baseline (a random in-window bar on the same symbol-days) is **look-ahead biased** for any rule whose trigger needs an intraday move. It picks bars BEFORE the trigger, which ride the very move that made the symbol-day qualify (SX1 RANDOM +0.20..+0.38R vs the rule -0.13..+0.10). I added a fair control, **RANDOM-post** (a random in-window bar AT or AFTER the trigger, run_ctrl.py). Rules should be judged against it. Selection is also measured forward (`fwd lift` = the share of trades whose top-25 same-side move has its extreme AFTER entry, divided by the base rate). The pack's same-day precision counts moves that already happened (it is reported as well, in results.json).

## Deviations from PREREG (disclosed)
- Added after the first scoring pass, before any finalist was judged: the RANDOM-post control and forward lift. The pack RANDOM and the same-day precision named in PREREG are both look-ahead biased for trigger-on-move rules. Both versions are kept in results.json. The EDGE verdict is the same under either control (no finalist is > 0 on VALIDATE).
- No config was added, dropped or changed. The finalist rule was applied as written, so SX3's finalist is decided by 0.0005R.

## Per setup (finalist = best FIT avg R with FIT n >= 100, chosen on FIT only)

### SX1 SECTOR-SURGE LEADER (both sides, 09:50-11:30) - 16 configs
- **Spec:** universe = tradable, peer ETF residual corr >= 0.4. Long: peer ETF >= E ATR from the open AND >= 0.25 ATR beyond SPY, name >= ETF + L ATR, above VWAP, volumeRatio >= 1.2. Short = mirror, short_ok. Stop / target = lab t1s1 or t1s05 (1R = 0.25 ATR). Time stop 15:55. Max 10 entries/day.
- **Mechanism:** sector flow (ETF creations, sector funds, news) is worked over hours; the members leading the ETF carry the biggest moves.
- **Finalist SX1-E0.5-L0.5-t1s1-short:**
  - FIT: n 170, 64 sessions, avg **+0.105**, w/o best day +0.053, best-day share 53%, w/o top-2 +0.006, day t 0.92.
  - VALIDATE: n 435, 155 sessions, avg **-0.075**, w/o best day -0.090, w/o top-2 -0.106, day t -1.38.
  - LIVE_OOS: n 15, 5 sessions, avg -0.118, w/o best day -0.197, day t -0.59.
  - Versus random: RANDOM-post FIT -0.120 / VALIDATE -0.164 (the rule beats it by +0.09..+0.23). Pack RANDOM (biased) +0.165 / +0.257.
  - Forward lift 14x / 13x. VALIDATE capture 2.0% of top-25 short moves. Live catalogue: in 4, +2 not already caught (+0.19 pp).
  - **Tier: DEBATABLE** (T1 comb -0.024 / t -0.63; VALIDATE -0.075 misses the check bar of -0.046).
- **All 16:** 9 REALLY BAD (6 of 8 longs, 3 of 8 shorts), 7 DEBATABLE. The shorts beat RANDOM-post in 7 of 8 configs on VALIDATE, but none is positive on VALIDATE.

### SX2 SECTOR CATCH-UP LAGGARD (both sides, 10:00-12:00) - 16 configs
- **Spec:** tradable, peer corr >= 0.5, peer beta >= 0.8. Peer ETF >= E ATR and >= 0.25 beyond SPY. Name lags the ETF by >= G ATR, is not against it by more than 0.25 ATR, and rsi5 >= 50 (shorts mirror). Exits / time stop / cap as SX1.
- **Mechanism:** basket arbitrage and pairs desks pull lagging high-beta members toward the moving industry.
- **Finalist SX2-E0.5-G0.75-t1s1-short:**
  - FIT: n 332, 79 sessions, avg -0.014, w/o best day -0.044, day t -1.27.
  - VALIDATE: n 1,210, 222 sessions, avg -0.017, w/o best day -0.025, w/o top-2 -0.032, day t -0.87.
  - LIVE_OOS: n 22, 6 sessions, avg -0.247, day t -2.56.
  - Versus random: RANDOM-post FIT +0.005 / VALIDATE -0.053.
  - Forward lift 1.4x / **0.88x**: no selection. Capture 0.4%. Live: +0.
  - **Tier: MET on T1 (T2 not scorable)**, but it fails its purpose (it does not find big movers).
- **All 16:** 14 REALLY BAD, 2 MET on T1 (both short, G 0.75), 0 positive on VALIDATE. This repeats ex30-PR1 and MH4: laggard catch-up is not a big-move hunt.

### SX3 LEVERAGED-FUND TREND RIDE (long only, no borrow) - 12 configs
- **Spec:** liquid leveraged long / inverse funds (pclass lev_long, inv_broad / sector / single). Fund >= M of its own daily ATR from the open, above VWAP, within 0.25 ATR of the day's high. Window A 10:30-13:55 or B 14:00-14:55. Exits / time stop / cap as above.
- **Mechanism:** leveraged-fund end-of-day rebalancing in the day's direction extends trend days into the close. Inverse funds express a down move with no borrow.
- **Finalist SX3-M1.0-B-t1s1-long** (it beat M1.0-A on FIT by 0.0005R, so the choice is a coin flip):
  - FIT: n 177, 59 sessions, avg +0.048, w/o best day +0.005, best-day share 90%, day t 0.22.
  - VALIDATE: n 479, 151 sessions, avg **-0.085**, w/o best day -0.107, day t -1.21.
  - LIVE_OOS: n 49, 12 sessions, avg +0.102, w/o best day -0.116, best-day share 191%, day t 0.65.
  - Versus random: RANDOM-post +0.026 / -0.101.
  - Forward lift 10.8x / 10.7x (rest-of-day). Capture 1.8%. Live catalogue: +0 (its entries come after the catalogue's 90-minute windows).
  - **Tier: DEBATABLE.**
- **Runner-up SX3-M1.0-A-t1s1-long** (10:30-13:55):
  - FIT: n 231, avg +0.047, w/o best day +0.005, day t -1.86.
  - VALIDATE: n 598, avg **+0.050**, w/o best day +0.035, best-day share 32%, w/o top-2 +0.019, **day t -0.19**.
  - LIVE_OOS: n 51, avg +0.236, w/o best day +0.126, best-day share 57%.
  - RANDOM-post -0.026 / -0.023. Live catalogue +9 (+0.86 pp). Tier: **MET on T1** (T1 comb +0.049, w/o best day +0.038).
  - The pooled avg is positive but the day-clustered t (mean of per-day means) is negative. The R comes from days when many funds trigger together (index / sector trend days). Days with 4+ funds: +0.171 R/trade on FIT and +0.089 on VALIDATE. Single-fund days: -0.475 and -0.103 (post-hoc split, exploratory, NOT a result).
  - These are stacked same-underlying bets (QID / SQQQ / PSQ / SPXS / SDS all on the same down day). This needs the bdi-1102 underlying-exposure-cap idea before any use.
- **All 12:** 8 REALLY BAD (all 4 M0.5, both M0.75-B, and t1s05 at M0.75-A and M1.0-A), 2 MET on T1, 2 DEBATABLE.

### SX4 LONE MOVER IN A QUIET SECTOR (both sides, 09:50-11:00) - 16 configs
- **Spec:** tradable, peer corr >= 0.3, peer ETF within ±0.3 ATR of its open. The name's residual (move - beta x ETF move) >= K ATR, volumeRatio >= V, on the right side of VWAP, within 0.25 ATR of the HOD (LOD for shorts, short_ok). Exits / time stop / cap as above.
- **Mechanism:** a stock-specific repricing (news, guidance) while the sector is flat. Institutions work it over hours.
- **Finalist SX4-K1.0-V1.5-t1s1-short:**
  - FIT: n 202, 90 sessions, avg +0.025, w/o best day -0.001, best-day share 102%, day t -1.12.
  - VALIDATE: n 566, 215 sessions, avg **-0.050**, w/o best day -0.063, w/o top-2 -0.075, day t -1.39.
  - LIVE_OOS: n 36, 11 sessions, avg +0.122, w/o best day -0.198.
  - Versus random: RANDOM-post -0.004 / -0.069.
  - Forward lift 12.6x / 11.6x. Capture 2.4%. Live catalogue: in 17, **+16 not caught (+1.52 pp)**: the biggest live capture lift of the four finalists.
  - **Tier: DEBATABLE.**
- **Small-n variant SX4-K1.0-V2.5-t1s1-short** (excluded from finalist choice by the FIT n >= 100 rule):
  - FIT: n 66, avg +0.142, w/o best day +0.109.
  - VALIDATE: n 142, avg +0.069, w/o best day +0.050, best-day share 30%, w/o top-2 +0.030, day t -0.15.
  - LIVE_OOS: n 9, avg +0.052.
  - RANDOM-post -0.041 / -0.196.
  - MET on T1. Only ~0.5 trades/session. Live +4 (+0.38 pp).
- **All 16:** longs are REALLY BAD in 7 of 8 configs. Shorts: 5 MET on T1, 2 DEBATABLE, 1 REALLY BAD.

## Reading
1. In this family the edge, if any, is on the SHORT side and in the leveraged-fund trend-day cluster, never in sector-led longs or catch-up laggards.
2. The family finds future big movers 7-20x better than chance. Turning that into R needs exits sized to the move (median top-25 move 1.0-1.3 ATR versus a 0.25 ATR lab target / stop). Those exits need the 1-minute bench engines (data/cache_hist/1Min is absent here, gap 6). This is the main reason the R numbers stay near random-post. It is a gap, not a verdict on a wide-exit version.
3. Admission: no finalist is derived from a promising parent (top-10 setup, or live avg R > 0 and > 0 w/o best day), so "DEBATABLE" does not open the debatable-admission lane. SX2 meets T1 but does not select movers.

Candidates for a pre-registered follow-up (not run here):
- (i) SX4 shorts with 1-minute wide exits.
- (ii) SX3-M1.0-A with an underlying-exposure cap and a ">= k funds triggered" day condition, pre-registered on FIT.
- (iii) SX1 shorts, the same exit test.

## Files
PREREG.md, build_peermap.py (peermap.csv), run_sx.py (trades.csv.gz, random.csv.gz), run_ctrl.py (random_post.csv.gz), analyze.py (results.json, analyze.out), configs.json, finalist_SX*.json.

## All 60 configurations
(fwd lift = forward top-25 rest-of-day precision / base rate; RANDOM-post = random bar at/after the trigger; tier per PLAN.md with T1 comb = FIT+VALIDATE, T1 check = VALIDATE)

| config | FIT n / avg / w/o best / t | VAL n / avg / w/o best / best-day sh / t | LIVE_OOS n / avg | RANDOM-post FIT / VAL | fwd lift FIT / VAL | VAL capture (rod) | tier |
|---|---|---|---|---|---|---|---|
| SX1-E0.5-L0.25-t1s1-long | 425 / -0.005 / -0.028 / -0.57 | 1313 / -0.126 / -0.134 / - / -3.25 | 54 / -0.205 | -0.076 / -0.108 | 7.18x / 7.67x | 3.62% | REALLY BAD |
| SX1-E0.5-L0.25-t1s1-short | 386 / -0.054 / -0.074 / -1.39 | 1054 / -0.064 / -0.074 / - / -2.04 | 29 / +0.101 | -0.031 / -0.077 | 10.1x / 8.66x | 3.28% | REALLY BAD |
| SX1-E0.5-L0.25-t1s05-long | 425 / -0.068 / -0.077 / -2.49 | 1313 / -0.104 / -0.110 / - / -3.77 | 54 / -0.274 | -0.105 / -0.100 | 7.18x / 7.67x | 3.62% | REALLY BAD |
| SX1-E0.5-L0.25-t1s05-short | 386 / -0.094 / -0.107 / -2.5 | 1054 / -0.089 / -0.098 / - / -3.39 | 29 / +0.092 | -0.124 / -0.103 | 10.1x / 8.66x | 3.28% | REALLY BAD |
| SX1-E0.5-L0.5-t1s1-long | 202 / -0.124 / -0.180 / -0.98 | 634 / -0.110 / -0.120 / - / -2.3 | 19 / -0.176 | -0.093 / -0.042 | 10.27x / 10.87x | 2.48% | REALLY BAD |
| SX1-E0.5-L0.5-t1s1-short | 170 / +0.105 / +0.053 / 0.92 | 435 / -0.075 / -0.090 / - / -1.38 | 15 / -0.118 | -0.120 / -0.164 | 14.06x / 12.97x | 2.03% | DEBATABLE |
| SX1-E0.5-L0.5-t1s05-long | 202 / -0.137 / -0.170 / -2.14 | 634 / -0.102 / -0.111 / - / -2.31 | 19 / -0.174 | -0.102 / -0.092 | 10.27x / 10.87x | 2.48% | REALLY BAD |
| SX1-E0.5-L0.5-t1s05-short | 170 / -0.043 / -0.065 / -0.41 | 435 / -0.046 / -0.063 / - / -1.97 | 15 / +0.148 | -0.046 / -0.076 | 14.06x / 12.97x | 2.03% | REALLY BAD |
| SX1-E0.75-L0.25-t1s1-long | 209 / -0.128 / -0.174 / -2.09 | 524 / -0.119 / -0.136 / - / -2.96 | 29 / -0.217 | -0.114 / -0.071 | 10.53x / 9.61x | 1.81% | REALLY BAD |
| SX1-E0.75-L0.25-t1s1-short | 173 / -0.005 / -0.046 / -0.64 | 413 / -0.103 / -0.124 / - / -1.08 | 9 / -0.199 | -0.163 / -0.117 | 11.82x / 11.1x | 1.65% | DEBATABLE |
| SX1-E0.75-L0.25-t1s05-long | 209 / -0.148 / -0.170 / -4.47 | 524 / -0.093 / -0.105 / - / -2.72 | 29 / -0.199 | -0.116 / -0.060 | 10.53x / 9.61x | 1.81% | REALLY BAD |
| SX1-E0.75-L0.25-t1s05-short | 173 / +0.038 / +0.015 / 0.06 | 413 / -0.101 / -0.117 / - / -1.79 | 9 / -0.272 | -0.072 / -0.045 | 11.82x / 11.1x | 1.65% | DEBATABLE |
| SX1-E0.75-L0.5-t1s1-long | 108 / -0.158 / -0.271 / -1.39 | 228 / +0.003 / -0.022 / 8.182 / -0.84 | 8 / -0.349 | -0.017 / +0.041 | 12.23x / 14.45x | 1.18% | DEBATABLE |
| SX1-E0.75-L0.5-t1s1-short | 74 / +0.027 / -0.016 / 0.24 | 172 / -0.101 / -0.133 / - / -1.74 | 3 / -0.410 | -0.141 / -0.132 | 15.3x / 15.2x | 0.94% | DEBATABLE |
| SX1-E0.75-L0.5-t1s05-long | 108 / -0.124 / -0.203 / -1.27 | 228 / -0.030 / -0.048 / - / -0.86 | 8 / -0.572 | -0.120 / -0.065 | 12.23x / 14.45x | 1.18% | DEBATABLE |
| SX1-E0.75-L0.5-t1s05-short | 74 / +0.015 / -0.012 / 1.08 | 172 / -0.061 / -0.080 / - / -1.86 | 3 / -0.076 | -0.142 / -0.125 | 15.3x / 15.2x | 0.94% | DEBATABLE |
| SX2-E0.5-G0.5-t1s1-long | 811 / -0.125 / -0.139 / -3.35 | 2139 / -0.067 / -0.072 / - / -3.4 | 110 / -0.110 | -0.090 / -0.090 | 1.09x / 0.99x | 0.76% | REALLY BAD |
| SX2-E0.5-G0.5-t1s1-short | 741 / -0.106 / -0.121 / -3.29 | 2116 / -0.058 / -0.063 / - / -2.53 | 61 / -0.294 | -0.074 / -0.022 | 1.1x / 0.88x | 0.67% | REALLY BAD |
| SX2-E0.5-G0.5-t1s05-long | 811 / -0.087 / -0.098 / -3.36 | 2139 / -0.081 / -0.085 / - / -4.86 | 110 / -0.076 | -0.097 / -0.092 | 1.09x / 0.99x | 0.76% | REALLY BAD |
| SX2-E0.5-G0.5-t1s05-short | 741 / -0.093 / -0.107 / -3.57 | 2116 / -0.078 / -0.083 / - / -3.77 | 61 / -0.273 | -0.045 / -0.059 | 1.1x / 0.88x | 0.67% | REALLY BAD |
| SX2-E0.5-G0.75-t1s1-long | 415 / -0.118 / -0.136 / -1.48 | 1396 / -0.113 / -0.121 / - / -3.3 | 61 / -0.103 | -0.102 / -0.097 | 0.61x / 0.98x | 0.49% | REALLY BAD |
| SX2-E0.5-G0.75-t1s1-short | 332 / -0.014 / -0.043 / -1.27 | 1210 / -0.017 / -0.025 / - / -0.87 | 22 / -0.247 | +0.005 / -0.052 | 1.42x / 0.88x | 0.38% | MET on T1 (T2 not scorable) |
| SX2-E0.5-G0.75-t1s05-long | 415 / -0.093 / -0.110 / -2.19 | 1396 / -0.074 / -0.082 / - / -2.71 | 61 / -0.016 | -0.070 / -0.072 | 0.61x / 0.98x | 0.49% | REALLY BAD |
| SX2-E0.5-G0.75-t1s05-short | 332 / -0.045 / -0.076 / -1.96 | 1210 / -0.044 / -0.050 / - / -2.15 | 22 / -0.159 | -0.061 / -0.054 | 1.42x / 0.88x | 0.38% | REALLY BAD |
| SX2-E0.75-G0.5-t1s1-long | 532 / -0.056 / -0.076 / -1.66 | 1589 / -0.049 / -0.056 / - / -2.61 | 56 / -0.062 | -0.024 / -0.044 | 1.48x / 1.1x | 0.63% | REALLY BAD |
| SX2-E0.75-G0.5-t1s1-short | 509 / -0.099 / -0.121 / -2.51 | 1414 / -0.042 / -0.049 / - / -2.2 | 35 / -0.068 | -0.028 / -0.022 | 1.36x / 0.94x | 0.48% | REALLY BAD |
| SX2-E0.75-G0.5-t1s05-long | 532 / -0.042 / -0.058 / -1.61 | 1589 / -0.064 / -0.069 / - / -3.36 | 56 / +0.059 | -0.084 / -0.059 | 1.48x / 1.1x | 0.63% | REALLY BAD |
| SX2-E0.75-G0.5-t1s05-short | 509 / -0.088 / -0.109 / -2.14 | 1414 / -0.069 / -0.076 / - / -3.52 | 35 / -0.172 | -0.058 / -0.061 | 1.36x / 0.94x | 0.48% | REALLY BAD |
| SX2-E0.75-G0.75-t1s1-long | 335 / -0.146 / -0.167 / -1.99 | 1129 / -0.100 / -0.109 / - / -2.96 | 50 / -0.061 | -0.133 / -0.105 | 0.66x / 0.84x | 0.34% | REALLY BAD |
| SX2-E0.75-G0.75-t1s1-short | 274 / -0.017 / -0.053 / -1.29 | 907 / -0.044 / -0.056 / - / -1.11 | 16 / -0.067 | +0.010 / -0.030 | 1.84x / 0.92x | 0.30% | MET on T1 (T2 not scorable) |
| SX2-E0.75-G0.75-t1s05-long | 335 / -0.109 / -0.131 / -3.18 | 1129 / -0.062 / -0.071 / - / -2.35 | 50 / -0.007 | -0.090 / -0.081 | 0.66x / 0.84x | 0.34% | REALLY BAD |
| SX2-E0.75-G0.75-t1s05-short | 274 / -0.040 / -0.077 / -1.64 | 907 / -0.047 / -0.057 / - / -1.07 | 16 / -0.103 | -0.066 / -0.034 | 1.84x / 0.92x | 0.30% | REALLY BAD |
| SX3-M0.5-A-t1s1-long | 876 / -0.047 / -0.059 / -1.88 | 2055 / -0.066 / -0.071 / - / -2.83 | 152 / -0.029 | -0.084 / -0.077 | 4.31x / 4.77x | 3.52% | REALLY BAD |
| SX3-M0.5-A-t1s05-long | 876 / -0.098 / -0.111 / -4.06 | 2055 / -0.083 / -0.088 / - / -3.87 | 152 / +0.013 | -0.104 / -0.079 | 4.31x / 4.77x | 3.52% | REALLY BAD |
| SX3-M0.5-B-t1s1-long | 675 / -0.005 / -0.019 / -0.99 | 1579 / -0.073 / -0.080 / - / -2.91 | 110 / +0.087 | +0.005 / -0.083 | 4.47x / 4.39x | 2.49% | REALLY BAD |
| SX3-M0.5-B-t1s05-long | 675 / -0.065 / -0.077 / -1.97 | 1579 / -0.068 / -0.075 / - / -3.6 | 110 / -0.042 | -0.057 / -0.066 | 4.47x / 4.39x | 2.49% | REALLY BAD |
| SX3-M0.75-A-t1s1-long | 435 / -0.116 / -0.141 / -1.74 | 1136 / -0.006 / -0.015 / - / -1.98 | 106 / -0.227 | +0.010 / -0.067 | 7.52x / 7.8x | 3.18% | MET on T1 (T2 not scorable) |
| SX3-M0.75-A-t1s05-long | 435 / -0.138 / -0.152 / -2.45 | 1136 / -0.041 / -0.050 / - / -2.13 | 106 / -0.246 | -0.049 / -0.063 | 7.52x / 7.8x | 3.18% | REALLY BAD |
| SX3-M0.75-B-t1s1-long | 346 / -0.061 / -0.091 / -1.3 | 869 / -0.043 / -0.055 / - / -1.7 | 74 / +0.117 | -0.011 / -0.058 | 6.54x / 6.84x | 2.14% | REALLY BAD |
| SX3-M0.75-B-t1s05-long | 346 / -0.117 / -0.141 / -1.36 | 869 / -0.047 / -0.059 / - / -2.13 | 74 / +0.011 | -0.072 / -0.059 | 6.54x / 6.84x | 2.14% | REALLY BAD |
| SX3-M1.0-A-t1s1-long | 231 / +0.047 / +0.005 / -1.86 | 598 / +0.050 / +0.035 / 0.315 / -0.19 | 51 / +0.236 | -0.026 / -0.023 | 11.98x / 12.29x | 2.64% | MET on T1 (T2 not scorable) |
| SX3-M1.0-A-t1s05-long | 231 / -0.147 / -0.184 / -3.17 | 598 / -0.069 / -0.086 / - / -1.61 | 51 / -0.144 | +0.006 / -0.065 | 11.98x / 12.29x | 2.64% | REALLY BAD |
| SX3-M1.0-B-t1s1-long | 177 / +0.048 / +0.005 / 0.22 | 479 / -0.085 / -0.107 / - / -1.21 | 49 / +0.102 | +0.025 / -0.101 | 10.84x / 10.68x | 1.84% | DEBATABLE |
| SX3-M1.0-B-t1s05-long | 177 / -0.021 / -0.067 / 0.39 | 479 / -0.057 / -0.078 / - / -1.09 | 49 / -0.033 | -0.050 / -0.100 | 10.84x / 10.68x | 1.84% | DEBATABLE |
| SX4-K1.0-V1.5-t1s1-long | 234 / -0.082 / -0.099 / -1.44 | 758 / -0.124 / -0.131 / - / -2.54 | 39 / -0.317 | -0.128 / -0.017 | 12.63x / 9.04x | 2.46% | REALLY BAD |
| SX4-K1.0-V1.5-t1s1-short | 202 / +0.025 / -0.001 / -1.12 | 566 / -0.050 / -0.062 / - / -1.39 | 36 / +0.122 | -0.004 / -0.069 | 12.61x / 11.64x | 2.37% | DEBATABLE |
| SX4-K1.0-V1.5-t1s05-long | 234 / -0.118 / -0.132 / -3.17 | 758 / -0.130 / -0.137 / - / -3.2 | 39 / -0.427 | -0.096 / -0.068 | 12.63x / 9.04x | 2.46% | REALLY BAD |
| SX4-K1.0-V1.5-t1s05-short | 202 / -0.059 / -0.080 / -2.12 | 566 / -0.053 / -0.066 / - / -1.79 | 36 / -0.094 | -0.108 / -0.060 | 12.61x / 11.64x | 2.37% | REALLY BAD |
| SX4-K1.0-V2.5-t1s1-long | 76 / -0.117 / -0.147 / -1.34 | 206 / -0.096 / -0.126 / - / -1.27 | 13 / -0.240 | -0.007 / -0.191 | 13.24x / 11.03x | 0.82% | REALLY BAD |
| SX4-K1.0-V2.5-t1s1-short | 66 / +0.142 / +0.109 / 1.1 | 142 / +0.069 / +0.050 / 0.295 / -0.15 | 9 / +0.052 | -0.041 / -0.196 | 16.2x / 14.4x | 0.73% | MET on T1 (T2 not scorable) |
| SX4-K1.0-V2.5-t1s05-long | 76 / -0.119 / -0.142 / -1.73 | 206 / -0.179 / -0.194 / - / -3.53 | 13 / -0.301 | -0.061 / -0.106 | 13.24x / 11.03x | 0.82% | REALLY BAD |
| SX4-K1.0-V2.5-t1s05-short | 66 / +0.035 / +0.011 / 0.37 | 142 / +0.013 / -0.008 / 1.599 / -0.55 | 9 / -0.243 | +0.104 / -0.179 | 16.2x / 14.4x | 0.73% | MET on T1 (T2 not scorable) |
| SX4-K1.5-V1.5-t1s1-long | 48 / -0.017 / -0.082 / 0.37 | 156 / -0.215 / -0.246 / - / -2.75 | 8 / -0.051 | +0.068 / -0.095 | 17.03x / 15.3x | 0.86% | REALLY BAD |
| SX4-K1.5-V1.5-t1s1-short | 48 / +0.006 / -0.035 / -0.27 | 117 / -0.002 / -0.027 / - / 0.03 | 9 / +0.061 | -0.127 / -0.201 | 15.72x / 20.07x | 0.84% | MET on T1 (T2 not scorable) |
| SX4-K1.5-V1.5-t1s05-long | 48 / -0.014 / -0.044 / 0.65 | 156 / -0.174 / -0.195 / - / -2.75 | 8 / -0.009 | -0.109 / -0.089 | 17.03x / 15.3x | 0.86% | DEBATABLE |
| SX4-K1.5-V1.5-t1s05-short | 48 / -0.065 / -0.123 / -0.33 | 117 / -0.011 / -0.028 / - / -0.14 | 9 / +0.112 | -0.160 / -0.060 | 15.72x / 20.07x | 0.84% | MET on T1 (T2 not scorable) |
| SX4-K1.5-V2.5-t1s1-long | 23 / -0.159 / -0.266 / -0.68 | 45 / -0.241 / -0.297 / - / -2.35 | 2 / +0.979 | -0.238 / -0.341 | 16.41x / 17.68x | 0.29% | REALLY BAD |
| SX4-K1.5-V2.5-t1s1-short | 15 / -0.009 / -0.158 / -0.27 | 42 / +0.020 / -0.027 / 2.306 / -0.15 | 1 / -1.101 | +0.133 / -0.319 | 16.77x / 18.94x | 0.29% | MET on T1 (T2 not scorable) |
| SX4-K1.5-V2.5-t1s05-long | 23 / -0.170 / -0.222 / -0.79 | 45 / -0.230 / -0.283 / - / -2.98 | 2 / +0.216 | -0.087 / -0.173 | 16.41x / 17.68x | 0.29% | REALLY BAD |
| SX4-K1.5-V2.5-t1s05-short | 15 / -0.084 / -0.160 / -0.65 | 42 / -0.013 / -0.061 / - / -0.39 | 1 / -0.601 | -0.081 / -0.013 | 16.77x / 18.94x | 0.29% | DEBATABLE |
