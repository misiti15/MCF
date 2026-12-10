# Move Hunt LATE-DAY family (14:00-15:55): results

*Educational only - not financial advice.* 2026-12-10. Research only: no setup, config, account, ledger or PR change.
Pre-registration: PREREG.md (66 configs, written before scoring; Addendum 1 adds LD5, 2 configs, written before LD5 was scored).
**Configurations tried: 70** (66 grid + 2 LD2 EOD-s2 extras + 2 LD5). Try-count t bar sqrt(2 ln 70) = 2.92.
Plus 3 pack-harness cross-checks of finalists (not fitted).

**Source / engine.** 2-year screen data: E2 lab frames (5-min, to 15:00) + the CWT test_b headtail 5-min bars 15:05-15:55
(the EODREV1 / L15 tail source), so the decisions run to 15:30 and the exits to 15:55. Exit EOD-s1 / EOD-s2 = 1R / 2R stop
(R = 0.25 x daily ATR) on 5-min lows/highs, else the 15:55 close. Costs use the gates production constants (1c + 1 bp per side,
time-of-day entry multiplier, +2c on stops). Cross-checks use the pack harness `score_rule.py` (E2, t1s1, LR8 basis).
Locked block never read. Shorts are short_ok only (ETB, not point-in-time).
Build: build_late.py (the late table, 6.5M tradable decision bars; deleted after use for disk, about 30 min to rebuild).
Scoring: score_ld.py -> results.json / grid.csv. Live check: live_check.py -> live_check.json. LD5: ld5.json.
Rule changes in the window: none affect a 2-year screen number (no live setup is scored here).

## Headline
1. **Late moves are mostly not the day's biggest moves.**
   - The median late top-25 move (decision 14:00-15:30, to 15:55) is 0.59 ATR long and 0.60 ATR short. The whole-day top 25 is about 1.0-1.1 ATR.
   - Only 10-11% of late top-25 moves would make the whole-day top 25.
   - In Live (10-29..12-09, primary set), 58 of 1,350 top-25 moves were decided at or after 14:00, and 5 were caught. Catching every one of them would raise capture by at most 4.3 pp.
2. **Who moves late can be predicted; which way it goes cannot.**
   - All four setups pick late top-25 movers at 3-12x the base rate (2.6-3.3%).
   - All four still lose against RANDOM bars in the same names on VALIDATE. The precision comes from volatility, not from direction. This is the same pattern the pack found for 09:50.
3. **The 12-09 late cluster was the FOMC day, not a laggard turn.**
   - 9 of the 18 late long movers were gold names (GLD, IAU, SGOL, GLDM, PHYS, IAUM, GDXJ, GDXU, AGI), all decided at 14:25. The rest were rate-sensitive names: DHI, AEP, CNP, SBAC.
   - Most of them were only 0.4-0.7 ATR down on the day. So none meets LD1's "loser" condition.
   - On the 14 FOMC sessions in the 2-year data, about 19 long and 27 short late moves per session beat the session's 25th whole-day move. On other sessions it is about 2.5.
   - So the late big-move days can be known from the calendar. Direction is still unsolved: LD5, the exploratory test on 14 sessions, gives no verdict.
4. **No setup passes.**
   - Research pass: 0 of 4.
   - Admission: LD1 is REALLY BAD. LD2, LD3 and LD4 are "DEBATABLE" by the letter of the rule only. Their FIT is carried by the April 2025 tariff-crash days, and VALIDATE is clearly negative. None is derived from a promising parent, so none is admissible under the 11-19 admission rule.
   - Tier A cannot be scored: the T2 data (cache_fresh) is not in this container.

## Per setup (pre-registered finalist = best FIT avg R with FIT n >= 100)
Columns: n / avg R / w/o best day / best-day share / w/o top-2 / day t. RANDOM = same symbol-days, a random bar in the window, same side and exit.

### LD1 LATE-LOSER-TURN-LONG: finalist `LD1-A1.0-G60-L0.25-eods1`
- **Rule:** long, tradable, decision 14:00-15:30.
  - From open <= -1.0 ATR.
  - Low of day set >= 60 min earlier, price >= 0.25 ATR above it, 30-min return > 0.
  - Stop 1R (0.25 ATR), else exit at the 15:55 close. 1 entry per symbol-day.
- **Mechanism:** a stock-level end-of-day loser reversal through short covering, with a stock-level turn (not the PMTURN index turn).

| split | n | avg R | w/o best day | best-day share | w/o top-2 | day t | RANDOM avg R (day t) |
|---|---|---|---|---|---|---|---|
| FIT (122 sessions) | 1,172 | -0.266 | -0.294 | n/a (total < 0) | -0.314 | -0.86 | -0.197 (+0.38) |
| VALIDATE (272) | 3,657 | +0.016 | -0.012 | 176% | -0.039 | **-2.04** | +0.054 (+1.27) |
| LIVE_OOS (18) | 295 | -0.209 | -0.275 | n/a | -0.305 | -2.25 | -0.073 |
| T1 combined | 4,866 | **-0.051** | -0.073 | n/a | | **-2.25** | |

- **Harness cross-check** (t1s1, 14:00-15:00, approximate: no LOD-age or 30-min-turn columns), rule vs RANDOM:
  - FIT -0.263 vs -0.207.
  - VALIDATE -0.015 vs -0.015.
  - LIVE_OOS -0.073 vs -0.053.
- **Precision and capture:** late top-25 precision 10.7% (FIT) / 10.9% (VALIDATE), against base rates of 3.3% / 2.6%. Day-top precision is 0.3-0.5%. Capture of late top-25 moves is 2.7-4.0%.
- Grid note: the stricter configs (A1.5, L0.5) are positive on VALIDATE avg R (+0.15 to +0.24, n 418-472), but they are WORSE than their RANDOM baseline (+0.25 to +0.31) and their day t is <= 0.74. They fail FIT, and LIVE_OOS is -0.64 (4 sessions).
- **Verdict: REALLY BAD** (T1 combined -0.051 with day t -2.25). Research FAIL. Move Hunt precision passes (more than 2x base).

### LD2 POWER-HOUR-CONTINUATION (long / short): finalist `LD2-short-A1.5-V0.5-w1400-eods2`
- **Rule:** short, tradable, short_ok, decision 14:00-14:55.
  - From open <= -1.5 ATR, within 0.15 ATR of the low of day.
  - At least 0.5 ATR below VWAP, and at least 1% weaker than its sector ETF.
  - Stop 2R (0.5 ATR), else exit at the 15:55 close.
- **Mechanism:** intraday momentum from late hedging and MOC flows.

| split | n | avg R | w/o best day | best-day share | w/o top-2 | day t | RANDOM avg R (day t) |
|---|---|---|---|---|---|---|---|
| FIT (101) | 606 | +0.562 | +0.484 | 29% | +0.370 | 1.55 | +0.632 (2.04) |
| VALIDATE (210) | 1,451 | **-0.189** | -0.269 | n/a | -0.330 | **-4.56** | +0.096 (-0.13) |
| LIVE_OOS (12) | 69 | -0.143 | -0.273 | n/a | -0.354 | 0.95 | +0.120 |
| T1 fit / check / combined | 730 / 1,331 / 2,061 | +0.391 / **-0.165** / +0.032 | | | | 0.80 / -3.96 / -1.88 | |

- **Harness cross-check** (t1s1, approximate: no bar-time sector), rule vs RANDOM:
  - FIT +0.170 vs +0.276.
  - VALIDATE -0.139 vs +0.082 (day t -5.56).
  - LIVE_OOS -0.525 vs -0.099.
- **Longs:** every long config is negative on VALIDATE (-0.078 to -0.146, day t -1.7 to -5.6).
- **Precision and capture:** late precision 22.4% (FIT) / 16.5% (VALIDATE), 6-7x base. Day-top precision 1.5-1.9%. Capture 3.7% / 2.9%.
- **Verdict:** research FAIL. By the letter of the admission rule it is DEBATABLE (T1 fit is positive, but carried by the tariff crash of April 2025), and Tier A fails on T1 check. There is no promising parent, so it is **not admissible**. In substance it is bad: VALIDATE day t is -4.56, and the rule is 0.29R below RANDOM.

### LD3 LATE-SQUEEZE-LONG (crowded-short VWAP reclaim): finalist `LD3-r5d8-V0.0-M0.5-eods2`
- **Rule:** long, tradable, decision 14:00-15:30.
  - 5-day return <= -8%.
  - At or above VWAP, 30-min return >= 0.5 ATR.
  - Stop 2R, else exit at the 15:55 close.

| split | n | avg R | w/o best day | best-day share | w/o top-2 | day t | RANDOM |
|---|---|---|---|---|---|---|---|
| FIT (14) | 537 | +0.958 | **-0.868** | 108% | -0.961 | -0.33 | +0.724 |
| VALIDATE (30) | 114 | -0.080 | -0.153 | n/a | -0.375 | -0.64 | +1.334 |
| LIVE_OOS (2) | 2 | -0.658 | | | | | |
| T1 combined | 651 | +0.776 | -0.310 | 110% | | -0.71 | |

- 490 of the 537 FIT trades fall on 2025-04-09 (the tariff-pause day).
- The gap-down crowd proxy (gap <= -2%) is negative on both FIT and VALIDATE in every config.
- **Precision:** late precision 5.0% on FIT (1.6x base, so the Move Hunt bar fails) and 19.3% on VALIDATE.
- **Verdict:** a one-day record, research FAIL. DEBATABLE by the letter only; not admissible.

### LD4 MOC-IMBALANCE-PROXY (long / short): finalist `LD4-short-A1.5-w1500-eods2`
- **Rule:** short, tradable, short_ok, decision 15:00-15:30.
  - From open <= -1.5 ATR, within 0.10 ATR of the low of day.
  - Stop 2R, else exit at the 15:55 close.

| split | n | avg R | w/o best day | best-day share | w/o top-2 | day t | RANDOM avg R (day t) |
|---|---|---|---|---|---|---|---|
| FIT (91) | 857 | +0.247 | +0.159 | 54% | +0.060 | 0.58 | +0.306 (2.51) |
| VALIDATE (225) | 1,669 | **-0.079** | -0.151 | n/a | -0.183 | -1.95 | +0.010 (1.11) |
| LIVE_OOS (11) | 129 | -0.233 | -0.288 | n/a | -0.303 | -0.60 | +0.057 |
| T1 fit / check / combined | 975 / 1,555 / 2,530 | +0.186 / -0.066 / +0.032 | +0.092 / -0.142 / -0.015 | | | -0.22 / -1.56 / -1.38 | |

- **Harness cross-check** (t1s1, 15:00 bar only): FIT +0.284, VALIDATE -0.005 (day t -2.60), LIVE_OOS -0.028. RANDOM is identical, because there is only one bar in the window.
- **Longs:** every long config is negative on VALIDATE (-0.10 to -0.19).
- **Precision and capture:** late precision 22% / 23%, 7-9x base. Capture 2.8% / 2.0%.
- **Verdict:** research FAIL. DEBATABLE by the letter only (T1 check -0.066 and w/o best day -0.142 fail Tier A). Not admissible.
- This agrees with EODREV1: intraday losers mean-revert slightly into the close, so a continuation short loses.

### LD5 FOMC-AFTERNOON (exploratory, Addendum 1)
- **Rule:** FOMC sessions only, decision at 14:30, |14:00->14:30 move| >= 0.5 ATR, EOD-s1.

| config | sessions with trades | n | avg R | w/o best day | day t | RANDOM (same sessions) |
|---|---|---|---|---|---|---|
| continuation | 7 | 122 | -0.033 | -0.278 | 1.60 | -0.139 |
| fade | 8 | 123 | -0.064 | -1.047 | -0.01 | -0.093 |

- **Verdict:** NO VERDICT. There are fewer than 15 active days by design, and both legs are concentrated in one day.

## Live capture lift (Live Move Hunt catalogue, primary set, top 25 per side)
- **11-02..12-03, bars available, 1,050 moves:**

  | setup | moves caught | lift | example |
  |---|---|---|---|
  | LD1 | 1 | +0.1 pp | CASY 11-30 |
  | LD2 | 1 | +0.1 pp | BG short 11-24 |
  | LD3 | 1 | +0.1 pp | WING 11-18 |
  | LD4 | 0 | 0 | |

- **12-04..12-09, no bars:** 22 late moves, checked on the catalogue's own decision-time features. 0 meet even the partial conditions of LD1-LD4.
- **Ceiling for this family:** late moves are 4.3% of the Live catalogue (58 of 1,350).

## Full grid
VALIDATE is shown for transparency and was never used to choose. FIT picks are fragile: trade-weighted avg R on FIT is dominated by 2025-04-03..04-09.

```
                                cfg  FIT_n  FIT_avg_r  FIT_day_t  VALIDATE_n  VALIDATE_avg_r  VALIDATE_wo_best  VALIDATE_day_t  VALIDATE_rand
0          LD1-A1.0-G30-L0.25-eods1   1738    -0.3853      -0.66        4437          0.0069           -0.0232           -2.59         0.0328
1          LD1-A1.0-G30-L0.25-eods2   1738    -0.5982      -0.79        4437          0.0058           -0.0248           -2.26         0.0563
2           LD1-A1.0-G30-L0.5-eods1    676    -0.4010      -0.28        1552          0.0869            0.0404           -1.25         0.1878
3           LD1-A1.0-G30-L0.5-eods2    676    -0.6002      -0.45        1552          0.1177            0.0718           -1.17         0.2265
4          LD1-A1.0-G60-L0.25-eods1   1172    -0.2655      -0.86        3657          0.0158           -0.0124           -2.04         0.0544
5          LD1-A1.0-G60-L0.25-eods2   1172    -0.3863      -1.05        3657          0.0115           -0.0172           -1.93         0.0567
6           LD1-A1.0-G60-L0.5-eods1    540    -0.3068      -0.45        1427          0.0879            0.0371           -0.93         0.1754
7           LD1-A1.0-G60-L0.5-eods2    540    -0.4397      -0.86        1427          0.1131            0.0626           -0.86         0.2428
8          LD1-A1.5-G30-L0.25-eods1    535    -0.4654      -0.60        1129          0.0558            0.0167           -1.09         0.0452
9          LD1-A1.5-G30-L0.25-eods2    535    -0.7887      -0.92        1129          0.0448            0.0035           -0.73         0.0563
10          LD1-A1.5-G30-L0.5-eods1    268    -0.4835      -0.86         472          0.1541            0.1117           -0.54         0.1546
11          LD1-A1.5-G30-L0.5-eods2    268    -0.8173      -0.99         472          0.2188            0.1780           -0.04         0.3446
12         LD1-A1.5-G60-L0.25-eods1    296    -0.2927      -0.67         879          0.1043            0.0631           -0.05         0.0794
13         LD1-A1.5-G60-L0.25-eods2    296    -0.4639      -0.73         879          0.0841            0.0406            0.15         0.0970
14          LD1-A1.5-G60-L0.5-eods1    174    -0.3277      -0.72         418          0.1962            0.1505            0.48         0.2545
15          LD1-A1.5-G60-L0.5-eods2    174    -0.5300      -0.88         418          0.2372            0.1951            0.74         0.3143
16   LD2-long-A1.0-V0.0-w1400-eods1   2625    -0.0490      -4.21        7357         -0.0783           -0.0934           -3.19         0.0273
17   LD2-long-A1.0-V0.0-w1500-eods1   2370    -0.0447      -2.77        7059         -0.0848           -0.0958           -5.56        -0.0184
18   LD2-long-A1.0-V0.5-w1400-eods1   1325    -0.0501      -3.17        3381         -0.1005           -0.1248           -2.08         0.1361
19   LD2-long-A1.0-V0.5-w1500-eods1   1068    -0.0454      -2.56        3182         -0.1062           -0.1272           -3.24         0.0389
20   LD2-long-A1.5-V0.0-w1400-eods1    882    -0.0138      -2.94        1774         -0.1201           -0.1410           -1.77         0.0739
21   LD2-long-A1.5-V0.0-w1500-eods1    699     0.0046      -2.83        1742         -0.1240           -0.1416           -4.91        -0.0539
22   LD2-long-A1.5-V0.5-w1400-eods1    744     0.0084      -2.61        1352         -0.1326           -0.1558           -1.68         0.1301
23   LD2-long-A1.5-V0.5-w1500-eods1    560     0.0162      -2.16        1309         -0.1464           -0.1642           -3.78        -0.0562
24  LD2-short-A1.0-V0.0-w1400-eods1   2291     0.1058      -0.18        7179         -0.1497           -0.1769           -6.46         0.0047
25  LD2-short-A1.0-V0.0-w1500-eods1   2300     0.0555      -2.21        6439         -0.1149           -0.1352           -4.61        -0.0439
26  LD2-short-A1.0-V0.5-w1400-eods1   1312     0.2601       1.06        3640         -0.1529           -0.1978           -6.45         0.0802
27  LD2-short-A1.0-V0.5-w1500-eods1   1409     0.0966      -0.76        2988         -0.0889           -0.1254           -3.30        -0.0129
28  LD2-short-A1.5-V0.0-w1400-eods1    694     0.3448       0.48        1816         -0.1508           -0.2168           -4.53         0.0836
29  LD2-short-A1.5-V0.0-w1500-eods1    738     0.1316      -0.26        1673         -0.0835           -0.1273           -2.29        -0.0236
30  LD2-short-A1.5-V0.5-w1400-eods1    606     0.3958       0.61        1451         -0.1459           -0.2208           -4.41         0.1446
31  LD2-short-A1.5-V0.5-w1500-eods1    649     0.1240      -0.11        1289         -0.0441           -0.0946           -1.96         0.0365
32        LD3-gap2-V0.0-M0.25-eods1   1352    -0.6947      -3.18        1362         -0.0778           -0.1559           -1.98         0.4640
33        LD3-gap2-V0.0-M0.25-eods2   1352    -0.7900      -2.34        1362         -0.0766           -0.1546           -1.88         0.4756
34         LD3-gap2-V0.0-M0.5-eods1    130    -0.0001      -0.27         138         -0.2875           -0.4892           -2.47         1.0616
35         LD3-gap2-V0.0-M0.5-eods2    130     0.0052      -0.15         138         -0.2875           -0.3544           -1.34         0.8761
36      LD3-gap2-V-0.25-M0.25-eods1   1548    -0.6851      -3.75        1608         -0.0876           -0.1535           -1.92         0.4080
37      LD3-gap2-V-0.25-M0.25-eods2   1548    -0.7936      -2.55        1608         -0.0921           -0.1586           -1.87         0.3810
38       LD3-gap2-V-0.25-M0.5-eods1    134    -0.0346      -0.40         160         -0.3347           -0.5162           -2.14         0.6599
39       LD3-gap2-V-0.25-M0.5-eods2    134    -0.0347      -0.32         160         -0.3774           -0.4362           -0.99         0.7349
40        LD3-r5d8-V0.0-M0.25-eods1   1692    -0.2164      -3.54        1140         -0.0066           -0.1202           -3.26         0.4934
41        LD3-r5d8-V0.0-M0.25-eods2   1692    -0.0636      -2.73        1140         -0.0549           -0.1791           -3.18         0.4754
42         LD3-r5d8-V0.0-M0.5-eods1    537     0.4163      -0.28         114         -0.0856           -0.1585           -0.80         1.3721
43         LD3-r5d8-V0.0-M0.5-eods2    537     0.9579      -0.33         114         -0.0801           -0.1529           -0.64         1.3340
44      LD3-r5d8-V-0.25-M0.25-eods1   1780    -0.2318      -3.26        1276          0.0073           -0.0895           -2.89         0.5007
45      LD3-r5d8-V-0.25-M0.25-eods2   1780    -0.1002      -2.46        1276         -0.0339           -0.1387           -2.89         0.4818
46       LD3-r5d8-V-0.25-M0.5-eods1    537     0.4163      -0.28         121         -0.0456           -0.1131            0.10         1.3185
47       LD3-r5d8-V-0.25-M0.5-eods2    537     0.9579      -0.33         121         -0.0305           -0.0977            0.14         1.2243
48        LD4-long-A1.5-w1520-eods1    615     0.0399      -3.67        1242         -0.1432           -0.1558           -4.06        -0.0976
49        LD4-long-A1.5-w1520-eods2    615     0.0518      -2.99        1242         -0.1503           -0.1624           -3.71        -0.1094
50        LD4-long-A1.5-w1500-eods1    710     0.0669      -3.01        1673         -0.1453           -0.1629           -4.50        -0.0496
51        LD4-long-A1.5-w1500-eods2    710     0.0763      -2.41        1673         -0.1702           -0.1906           -4.55        -0.0683
52        LD4-long-A2.0-w1520-eods1    292     0.1731      -3.02         294         -0.1014           -0.1282           -0.33        -0.0649
53        LD4-long-A2.0-w1520-eods2    292     0.1902      -3.11         294         -0.1187           -0.1441            0.30        -0.0988
54        LD4-long-A2.0-w1500-eods1    324     0.1609      -3.34         410         -0.1353           -0.1679           -1.32         0.0027
55        LD4-long-A2.0-w1500-eods2    324     0.1787      -3.33         410         -0.1898           -0.2239           -1.09        -0.0330
56       LD4-short-A1.5-w1520-eods1    712    -0.1586      -0.39        1256         -0.1142           -0.1918           -2.59        -0.0673
57       LD4-short-A1.5-w1520-eods2    712    -0.0514       0.13        1256         -0.1221           -0.2039           -2.13        -0.0677
58       LD4-short-A1.5-w1500-eods1    857     0.1752      -0.31        1669         -0.0776           -0.1467           -2.52         0.0035
59       LD4-short-A1.5-w1500-eods2    857     0.2471       0.58        1669         -0.0785           -0.1506           -1.95         0.0104
60       LD4-short-A2.0-w1520-eods1    228    -0.2419      -0.86         328         -0.0548           -0.1926           -0.78         0.0164
61       LD4-short-A2.0-w1520-eods2    228    -0.0426      -0.28         328         -0.0855           -0.2344           -0.66        -0.0138
62       LD4-short-A2.0-w1500-eods1    280     0.0165      -0.94         435         -0.0019           -0.1205           -1.69         0.0991
63       LD4-short-A2.0-w1500-eods2    280     0.1798      -0.19         435         -0.0009           -0.1261           -1.23         0.0497
64   LD2-long-A1.5-V0.5-w1500-eods2    560     0.0174      -1.99        1309         -0.1800           -0.2003           -3.93        -0.0519
65  LD2-short-A1.5-V0.5-w1400-eods2    606     0.5622       1.55        1451         -0.1890           -0.2691           -4.56         0.0959
```

## Next steps (leads for the backlog, not built)
1. **MH-FOMC-PM.** The late big-move days can be known from the calendar (FOMC, and probably CPI or other scheduled 14:00 events). Direction needs its own mechanism, for example a rates or dollar proxy: the TLT / UUP 14:00->14:30 reaction mapped to gold / homebuilders / utilities by sign.
   - Test it on more history: T2 2023-01..2024-09 has about 14 more FOMC days (about 28 sessions in all), which would clear the 15-day minimum.
   - Pre-register it before any look.
2. **Do not reopen stock-level late loser reversal or late continuation as entries** without a new direction mechanism. Configs tried, all negative on VALIDATE against RANDOM: 16 (LD1), 18 (LD2) and 16 (LD4).
3. **Late-move capture is capped at about 4 pp of Live capture.** The bigger levers stay in the 09:35-09:50 window and earnings days (pack gaps 1-2).
