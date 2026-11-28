Educational only — not financial advice.

# Move Hunt week scan 11-23..11-27 (BD&I Saturday 2026-11-28)

Source: research/bdi/moves/moves.csv (the daily Move Hunt library; top 25 long + 25 short per day, set "all").
4 sessions (11-26 closed; 11-27 half day). Live engine, descriptive only; nothing here is tested.

## Capture
| | moves | caught | R captured |
|---|---|---|---|
| long | 100 | 4 (4%) | +1.3R |
| short | 100 | 6 (6%) | +0.7R |
| **all** | 200 | **10 (5%)** | +2.0R |

By day: 11-23 5/50, 11-24 2/50, 11-25 2/50, 11-27 1/50. Last week (11-17..11-20) was 11/200 (5.5%).

Miss reasons (200): no setup signalled 67, traded the name outside the move 40, earnings blackout 34, wrong side only
21, skipped 28 (not shortable / ETB 8, spread or stop-cost filter 13, **burst brake 5**, latch 2), caught 10.
Decision time: 83 of 200 decided at 09:35 and 133 by 09:45, before the 09:50 entry rule (owner rule unchanged).

## What recurred
1. **Defensive rotation on an index gap-down (11-24).** NVDA −8% / QQQ −2.5% vs the prior close; the long list was
   almost all low-beta defensives decided at 09:35: medtech (MDT, BSX, ABT, BMRN), REITs (AHR, ADC, NNN, OHI, VICI),
   utilities (DUK, SRE), staples (SJM). 0 of 25 caught. This is new evidence for the untested backlog idea
   `mh-1121-defensive-rs-weak-open` (added to its notes), not a new idea.
2. **Crypto complex again (11-27).** GBTC, IBIT, FBTC, BITO top-25 shorts at 09:35, MSTZ short, BTCZ long. The idea
   `mh-1121-crypto-complex-follow` is parked; its only salvage needs the inverse ETPs in the bar cache. The owner's
   CRYPTO swing card is pending, so nothing is filed.
3. **11-25 squeeze.** Vol ETPs (UVXY, UVIX, VXX, VIXY) and inverse index ETPs (SPXS, SDS, SH, TZA...) were the short
   list, all decided at 11:50 when the index turned. Cap-etp family: do not re-run. The stop-cluster flip idea
   (`nightly-1125-squeeze-stopcluster-flip-long`) already covers the mechanism.
4. **Afternoon peer cluster (11-24).** BG, DAR, ADM (ag processors) decided 13:35-13:50. Same mechanism as the parked
   peer-cluster laggard idea (REALLY BAD on two years); not filed.
5. **The burst brake skipped 5 big long movers** (11-25 ZBRA; 11-27 VRTX, MO, HONA, PANW). The brake (from 11-23) keeps
   the first 30 entries per setup per 10 minutes and drops the rest in arrival order. The 09:50 K6 big-mover ranker
   (MOVEHUNT_1127; 4 of 34 big movers in its top 20 on 11-27, about 10x chance) could choose which lots the brake
   keeps. **Filed as `mh-1128-brake-queue-k6-priority`** (status idea, untested).

## Data note (housekeeping, not an idea)
Leveraged single-stock ETPs with reverse splits show as top movers with −48% to −66% "gaps" (NVDQ, NVD, SNDQ, CORD on
11-23 / 11-27). They inflate the long and short lists (6 of 200 rows) and were all ETB skips. The moves builder could
drop symbol-days whose prior close and open differ by more than 40% with no news (split check). Not changed tonight.
