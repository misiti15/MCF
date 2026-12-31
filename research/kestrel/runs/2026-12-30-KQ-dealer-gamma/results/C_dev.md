Educational only — not financial advice

# KQ-05 dealer gamma — Block C results, DEV block

Written by `code/analyst_C.py dev` at 2026-12-31 04:08 UTC. Every number is a **measurement** on SPY 1-minute bars (SIP, raw prices); Block C has no trade version, so no costs apply and nothing here is a trade result.

Sessions: DEV 352. Configurations run: 7 (prereg numbers 24-30).

## Forecast lift (configurations 24-28)

Target: log of the 09:50 -> 15:59 high-low range over the 09:50 open (C2: log of the absolute 09:50 -> close move + 1 bp). Baseline: constant, log 09:30-09:50 range, log trailing vol, morning move g_s, |g_s| (C3 and C4 add Friday and monthly-expiry dummies). Both models are refitted before every session on all earlier valid sessions; first forecast after 120 sessions. Lift above zero = the gamma signal made the forecast better. Pass needs Clark-West t >= 2.39 on the HOLDOUT.

| # | id | kind | block | n forecasts | lift (1 − SSE ratio) | Clark-West t (day-clustered, NW 5) | one-sided p | bootstrap 95% CI of lift | lift w/o best day | best-day share | lift w/o top 2 days | signal coefficient (one fit on the block) | its NW t |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 24 | C1 | PRIMARY | DEV | 232 | +2.72% | +2.41 | 0.008 | −0.43% .. +5.80% | +2.30% | +15% | +1.89% | −0.1071 | −2.05 |
| 25 | C2 | secondary | DEV | 232 | +1.00% | +1.68 | 0.047 | −0.85% .. +2.69% | +0.62% | +37% | +0.44% | −0.1537 | −1.89 |
| 26 | C3 | secondary | DEV | 152 | +4.45% | +2.89 | 0.002 | −0.92% .. +9.24% | +3.71% | +17% | +3.11% | −0.4276 | −4.06 |
| 27 | C4 | secondary | DEV | 232 | +3.02% | +2.53 | 0.006 | −0.19% .. +6.17% | +2.48% | +18% | +2.05% | −0.1117 | −2.11 |
| 28 | C5 | secondary | DEV | 232 | +1.56% | +1.71 | 0.044 | −1.50% .. +4.54% | +1.03% | +34% | +0.68% | −0.0554 | −1.80 |

"w/o best day" = lift after removing the one session (then two) whose removal moves the lift most toward zero; best-day share = 1 − (lift w/o best day / lift), so a share above 100% means the sign flips without that one session.

### Context for the lift rows (measurement)

| id | block | baseline RMSE (log units) | RMSE with signal | baseline lift over a running-mean forecast | share of days the signal model was closer | walk-forward signal coefficient, first -> last | share of refits with a negative coefficient | forecasts from .. to |
|---|---|---|---|---|---|---|---|---|
| C1 | DEV | 0.4432 | 0.4372 | +43.3% | 53% | −0.0202 -> −0.1071 | 100% | 2024-08-29 .. 2025-12-31 |
| C2 | DEV | 0.9556 | 0.9508 | +12.9% | 48% | −0.0647 -> −0.1564 | 100% | 2024-08-29 .. 2025-12-31 |
| C3 | DEV | 0.4373 | 0.4275 | +20.6% | 53% | −0.4017 -> −0.4288 | 100% | 2024-10-25 .. 2025-12-31 |
| C4 | DEV | 0.4439 | 0.4371 | +43.1% | 53% | −0.0215 -> −0.1116 | 100% | 2024-08-29 .. 2025-12-31 |
| C5 | DEV | 0.4432 | 0.4398 | +43.3% | 54% | −0.0273 -> −0.0554 | 100% | 2024-08-29 .. 2025-12-31 |

### Signal coefficient, one fit per block (sign check of the pass bar; regression-row figures)

Naive prediction: negative (high NGR -> smaller range). C3's signal is the unsigned gross-gamma percentile (0..1), the others are z-scores.

| id | block | n | coefficient | NW t | two-sided p | bootstrap 95% CI | w/o best day | best-day share | w/o top 2 days | sessions dropped |
|---|---|---|---|---|---|---|---|---|---|---|
| C1 | DEV | 352 | −0.1071 | −2.05 | 0.040 | −0.2004 .. −0.0230 | −0.0956 | +11% | −0.0856 | 2025-04-09, 2025-04-08 |
| C2 | DEV | 352 | −0.1537 | −1.89 | 0.059 | −0.3268 .. +0.0233 | −0.1281 | +17% | −0.1061 | 2025-08-01, 2024-03-01 |
| C3 | DEV | 272 | −0.4276 | −4.06 | 0.000 | −0.6580 .. −0.1986 | −0.3985 | +7% | −0.3683 | 2024-06-03, 2024-07-11 |
| C4 | DEV | 352 | −0.1117 | −2.11 | 0.035 | −0.2064 .. −0.0255 | −0.1001 | +10% | −0.0891 | 2025-04-09, 2025-11-21 |
| C5 | DEV | 352 | −0.0554 | −1.80 | 0.072 | −0.1112 .. −0.0055 | −0.0478 | +14% | −0.0405 | 2025-04-07, 2025-04-09 |

C8 (configuration 31, frozen DEV fit) can only be scored on the HOLDOUT; it runs in the HOLDOUT script run.

## Pinning (configurations 29-30)

K* = strike with the largest call + put OI inside one expected daily move of the 09:50 price; mirror = same distance on the other side. Sessions with K* within 5 bp of the 09:50 price are dropped. C6 cannot separate an OI pin from a round-number pull (reference only).

| # | id | block | n | dropped (K* within 5 bp) | share closing nearer K* | z vs 50% (day-level) | two-sided p | bootstrap 95% CI | median D_K − D_M (bp; negative = nearer K*) | its 95% CI | ties |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 29 | C6 | DEV | 323 | 29 | 51.7% | +0.61 | 0.541 | 46.1% .. 57.3% | −4.7 | −14.1 .. +11.1 | 0 |

Per-session "pin edge" = D_M − D_K in bp of the 09:50 price (positive = closed nearer K*):

| id | block | group | n | avg bp | avg w/o best day | best-day share | day-clustered t | avg w/o top 2 days | median bp |
|---|---|---|---|---|---|---|---|---|---|
| C6 | DEV | all | 323 | −2.4 | −3.1 | n/a | −0.60 | −3.7 | +4.7 |
| C7 | DEV | high gross gamma | 120 | −0.4 | −1.7 | n/a | −0.07 | −2.8 | +4.3 |
| C7 | DEV | low gross gamma | 67 | −4.4 | −7.9 | n/a | −0.48 | −9.9 | +14.6 |

| # | id | block | n high / low (mid unused) | share nearer K*: high gross gamma | low gross gamma | difference (high − low) | z (two-proportion) | two-sided p | bootstrap 95% CI of difference | Friday share high / low | monthly-expiry share high / low |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 30 | C7 | DEV | 120 / 67 (63) | 50.8% | 53.7% | −2.9 pts | −0.38 | 0.704 | −18.2 .. +11.9 pts | 42% / 0% | 11% / 0% |

Context (measurement, DEV): the pin strike is a $5 multiple on 63% of the tested sessions; median distance of K* from the 09:50 price 37 bp; median absolute 09:50 -> close move 32 bp.

