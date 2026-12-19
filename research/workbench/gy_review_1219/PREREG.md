Educational only — not financial advice

# GY-REVIEW 1219 — Workbench pre-registration (written 2026-12-19 before any CHECK, 2-year, T3 or T2 scoring)

Owner GY-REVIEW 2026-12-04 (research/workbench/GY_REVIEW.md), weekly review of Sat 2026-12-19 (Graveyard record through Fri 12-18).
Engine, menu and pick rule = GY-REVIEW 1212 (E1 lab-frame engine of WB-TOP30-1204, code/ copies), with these fixed differences:

- **Engine disk extended to 2026-12-18.** Lab frames for 12-04..12-18 built with the same pipeline (code/build_new.py, warm-up from the 1-minute
  cache 2026-08-01..12-03) from the published live-session bar packs (GitHub Release bars-2026-12, RTH 1-minute SIP, 1,219 of 1,226 lab symbols).
  The 12-15 pack on the release covers only 09:30-10:43 ET, so 12-15 was re-read GET-only from Alpaca SIP (code/fetch_new.py of WB-TOP25-1216;
  same 1,219 symbols). No overlap-day parity this round (the build starts 12-04; the 1212 build of the same code passed parity on 12-01..12-03).
- **Split (C3-WB rule 3).** D = live traded sessions in ALL accounts (journals run kind paper, identical signals once) to 2026-12-18; FIT = first
  ceil(D/2) sessions (choice only); CHECK = replay of the later sessions through 12-18; 2Y = 2024-10-01..2026-10-08; locked block 2024-11-01..
  2025-02-28 never read.
- **C3-WB respected.** Losing parents with 100+ live trades get NO copies (archive candidates: diagnosis + parent 2-year only; new Promise: teardown
  + parent 2-year for information). Small losing parents (< 100 live trades): ONE gate / threshold step per copy (menu = G family only, no 2-part
  combinations). Workbench hold (WB2) noted: WB2 / WB2-OVERLAY not applied. GUARDRAILS (rule 26): no CWT12/CWT14 variants, no -FD copies, no stacking.
- **Menu note.** A module threshold on a feature the E1 raw hits do not carry (GEN-261027-09: slope6_atr) cannot be scored and is left out (not
  counted). NM-RWR1: no G part met the pick rule on FIT -> no copy (its 22 configurations are counted).
- **Pass rule.** RULES.md / C3-WB: copy meets or beats the parent on CHECK and 2Y (within 0.01R or >= 95%), not worse on avg R w/o best day or
  worst day by more than 0.02R / 10%, >= 10 CHECK trades. **Deploy bar (round 5, as 1205 / 1212):** positive after LIVE-L costs on T3
  (2021-01-04..2022-12-30) AND T2 (2023-01-03..2024-09-13) with avg R w/o best day > 0 on each. 'Meets parent' alone is never a pass (rule 26).

**Configurations tried in the fit screen: 148 (+ 5 parent-only 2-year runs). Copies pre-registered: 10** on 5 parents.

| Parent | role | live D / fit to | parent FIT n / avg / w/o best (E1 lab replay) | copy | part | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `NS5-sma50-flush-oversold-long` | promise | 28 / 2026-11-11 | 44 / 0.1037 / -0.0037 | `WB1` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 36 / 0.1927 / 0.0984 |
| 〃 |  |  |  | `WB2` | day range so far <= 1.2 daily ATR | 35 / 0.1727 / 0.0623 |
| `CWT13-vwapstretch-z075-short` | promise | 20 / 2026-11-20 | 111 / 0.0949 / 0.0649 | `WB1` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 46 / 0.2449 / 0.1885 |
| 〃 |  |  |  | `WB2` | daily ATR <= 4% of price (skip the wildest names) | 84 / 0.2385 / 0.1932 |
| `NM-RWR1-exh150-gapdn-spyup-pm-short` | promise | 7 / 2026-11-25 | 126 / -0.4218 / -0.4797 | – | no G part met the pick rule (22 configs) | – |
| `GEN-261027-09-ORBfailDn-Gapge2-Slope6ge0p03-LAM-BRvwlt0p5-t05s05-short` | archive | 21 / 2026-11-20 | 70 / 0.1039 / -0.1339 | `WB1` | tighten breadth < 0.5 -> 0.4 (0.10) | 56 / 0.3412 / 0.1091 |
| 〃 |  |  |  | `WB2` | tighten gap >= 2 -> 2.4 (20%) | 53 / 0.3023 / 0.1051 |
| `GEN-261023-05-NewLOD-SMA20dlem0p94-ORLdistlem0p24-PM-BRopgt0p65-hold-long` | archive | 9 / 2026-12-03 | 24 / -0.2811 / -0.3577 | `WB1` | SPY from open on the trade's side by >= 0.3% (long: >= +0.3; short: <= -0.3) | 18 / -0.136 / -0.2312 |
| 〃 |  |  |  | `WB2` | tighten breadth_open > 0.65 -> 0.7 (0.05) | 11 / -0.0996 / -0.2762 |
| `GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short` | archive | 17 / 2026-11-23 | 74 / -0.1547 / -0.2105 | `WB1` | tighten rsi5 <= 13 -> 11.7 (10%) | 69 / -0.1164 / -0.1747 |
| 〃 |  |  |  | `WB2` | no Monday entries | 48 / -0.1237 / -0.2097 |
| `GEN-261026-06-NewLOD-SMA20slopelem0p28-LATE-SPYltm0p25-t1s1-long` | archive-parent-only | 15 / 2026-11-20 | – | – | parent 2-year only (C3-WB: 151 live trades, -34.9R) | – |
| `GEN-261019-07-VolRatioge2-UpWickge0p59-DayRngVsPrevge1p5-LATE-SPYgt0p5-t05s1-long` | archive-parent-only | 10 / 2026-12-01 | – | – | parent 2-year only (C3-WB: 120 live trades, -22.0R) | – |
| `GEN-261023-04-EMAdChglem0p028-PDHdistle0p074-EMAdifflem0p46-PM-QQQltm0p6-t1s1-long` | archive-parent-only | 15 / 2026-11-20 | – | – | parent 2-year only (C3-WB: 105 live trades, -39.5R) | – |
| `GEN-261021-02-BarRngATRge0p14-PDLdistlem0p045-OPEN-SPYgt0p5-t1s1-long` | promise-parent-only | 12 / 2026-11-12 | – | – | parent 2-year only (C3-WB: 491 live trades, -71.7R) | – |
| `GEN-261019-06-VWAPxUp-EMAdiffge0p29-PM-SPYgt0p5-holdtr-long` | promise-parent-only | 10 / 2026-11-24 | – | – | parent 2-year only (C3-WB: 106 live trades, -4.6R) | – |

Files: prereg.json, screen.json (every FIT configuration), split.json, code/. Educational only — not financial advice
