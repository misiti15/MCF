Educational only — not financial advice

# A15 T1: how many kinds of day are in a setup's first 15 active days? (B1, D1, D2 coverage part, D3)

**B1: NOT MET, on both halves.** (a) The worst flagged share is **31.8%** (54 of 170 testable setups); the bar allows 20%. (b) Only **39.7%** (77 of 194) reach 50% coverage; the bar needs half.
Source: Live trade counts, 57 sessions 10-06..12-24, all accounts. Tags: SPY at 09:50. No trade results are used. Coverage = share of the 490 Calendar sessions whose tag the setup traded on 2+ days by its clock day.

| B1 version | flagged: all / testable / distinct dates | setups with coverage >= 50% | B1 |
|---|---|---|---|
| **2+ days (decides)** | 54/194 = 27.8% / 54/170 = **31.8%** / 51/164 = 31.1% | 77/194 = 39.7% | missed |
| 1+ day | 14.9% / 14.9% / 29/164 = 17.7% | 148/194 = 76.3% | would meet |
| Without half days (1 setup had no other traded day, left out) | 28.5% / 32.4% / 31.5% | 77/193 = 39.9% | missed |
| Without the 10-30 cluster | 35.8% / 42.5% / 35.7% | 35/151 = 23.2% | missed |
| [added 13] Dividend dates corrected | 27.3% / 31.2% / 30.5% | 77/194 = 39.7% | missed |
| [added 15] Days on duty (seated), not days traded | 14.9% / 14.9% / 9.3% | 165/194 = 85.1% | would meet |

- Median coverage is **29%** (middle half 13% to 66%); the median of the setups' own typical values is 53%. 24 setups have 0%: they traded no kind of day twice.
- Whole 57-session panel slid over 401 later starts [added 10]: more than 20% flagged in 6.0% of starts; as many as ours (27.8%) in 2.7%, our own start included. The starts overlap heavily, so this is context, not a p-value.

## Why it misses
- **Setups were on duty through a mix of days, but traded few of them.** Median: 15 seated days, but only 10 days with a trade. With 1-5 traded days nobody reaches 50% (0 of 34); with 11-15, 59 of 88 do.
- Setups with a market condition in their name traded on 35% of seated days (median) and have 13% coverage (n 106). The others: 87% and 66% (n 88). A rough name search, not a test.
- The weeks play a part too: 43 of the 54 flags are December clocks (43 of 56), and 29 of those 56 are flagged on seated days as well. November adds 11, October 0.

## Limits of this measure
- **It scores October as broad, and that is misleading.** 49 of 51 October setups reach 50%, yet a median 93% of their traded days had no early SPY move. The three "no early move" tags alone make up 66% of the Calendar, so seeing only those already scores 66%.
- November and December setups saw more kinds of early move, but few days of each, so they score lower. Low coverage means "few repeats of the common kinds of day", not "calm weeks only".
- The 2-day cut matters: with 1+ day, B1 would be met. The registered version decides.

## D1: the market we saw (57 Live sessions against 490 Calendar sessions)
- No early move (under 0.20% by 09:50): 29 of 57 Live (51%), 66% of the Calendar. It was 16 of 16 on 10-06..10-27, then 13 of 41 (32%).
- A 16-session window with no early move: 1 of the 403 windows that ended before our start (09-2025); 4 of 460 in all. As separate runs, only 2 are that long: 16 sessions from 2025-09-02, and 18 from 2026-10-02 (ours).
- "No early move" depends on the 0.20% cut: 10-07 moved 0.188%. At 0.18% it is 15 of 16 days, at 0.15% 14 of 16. 12 of the 57 tags sit close to a cut.
- All 9 kinds appear at least twice in the 57 sessions. Flat open with no early move is under-seen: 18% Live, 37% Calendar.

## D2: thin setups among the 68 READY today (a count, no quality claim)
- **52 of 68** had coverage under 50% on their clock day (median 19%). Counting everything through 12-24 [added 14]: **38 of 68** (median 39%). Names are in `results.json`. The stretch-share half of D2 belongs to T2.

## D3: by clock month
| Clock month | setups | median coverage (middle half) | reach 50% | on seated days | median traded days |
|---|---|---|---|---|---|
| October (43 of 51 on 10-30) | 51 | 66% (66-66%) | 49 | 66% | 14 |
| November | 87 | 13% (5-42%) | 21 | 78% | 7 |
| December | 56 | 25% (12-33%) | 7 | 43% | 12 |

## Notes
- Configurations here: 6 (2 planned, critic's 10 and 13, plus 14 and 15 added by this track after seeing B1; neither can change it). The 194 setups share one 57-session window, so they are not 194 separate facts.
- Rule changes in the window: lineups 11-16, 11-20, 12-07, 12-09, 12-10, 12-15, 12-17, 12-21; ARENA 12-02 (size, -2R stop); halt scaling 12-03. Late first entries on 10-26 and 12-03 are kept.
- All registered counts reproduce. A slow second count agrees on 12 setups. Rerun `python t1.py` (about 7 s); per-setup numbers are in `coverage.csv`. No rule, filter or column is proposed.
