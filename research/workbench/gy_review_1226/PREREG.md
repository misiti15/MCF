Educational only — not financial advice

# GY-REVIEW 1226 — Workbench pre-registration (written 2026-12-26 before any CHECK, 2-year, T3 or T2 scoring)

Owner GY-REVIEW 2026-12-04 (research/workbench/GY_REVIEW.md), weekly review of Sat 2026-12-26 (Graveyard record through Thu 12-24; Fri 12-25
market holiday). Engine, menu and pick rule = GY-REVIEW 1219 / 1212 (E1 lab-frame engine of WB-TOP30-1204, code/ copies), with these fixed differences:

- **Engine disk extended to 2026-12-24.** 1-minute bars 12-04..12-24 re-read GET-only from Alpaca SIP (code/fetch_new.py of WB-TOP25-1216,
  split-adjusted, RTH; 1,219 of 1,226 lab symbols, the same 7 empty names as 1219), lab frames for 12-04..12-24 built with the same pipeline
  (code/build_new.py, warm-up from the 1-minute cache 2026-08-01..12-03), raw hits by code/sigraw_new.py. The 2-year / live-era raw hits to 12-03
  are rebuilt from the history2y frames for this round's 7 parents (code/sigraw.py). 12-24 was a half day (13:00 ET close).
- **Who is on the Workbench this round.** Only setups NEW to the Workbench: the 1 new Promise setup and the 6 new archive candidates. Every other
  Promise / archive setup was already screened in an earlier round (1204 / 1205 / 1212 / 1219) and keeps that result (GY_REVIEW.md).
- **Split (C3-WB rule 3).** D = live traded sessions in ALL accounts (journals run kind paper, identical signals once) to 2026-12-24; FIT = first
  ceil(D/2) sessions (choice only); CHECK = replay of the later sessions through 12-24; 2Y = 2024-10-01..2026-10-08; locked block 2024-11-01..
  2025-02-28 never read.
- **C3-WB respected.** Losing parents with 100+ live trades get NO copies (ULT-05, L3-lowdist-WB4, GEN-261027-08, GEN-261029-04: diagnosis + parent
  2-year only). Small losing parents (< 100 live trades: GEN-261019-08 41, ULT-13 99, GEN-261022-04 74): ONE gate / threshold step per copy (menu =
  G family only, no 2-part combinations). Workbench hold (WB2) noted: WB2 / WB2-OVERLAY not applied. GUARDRAILS (rule 26): no CWT12/CWT14
  variants, no -FD copies, no stacking.
- **Menu note.** Module thresholds on a feature the E1 raw hits do not carry (slope6_atr for GEN-261019-08, rsi2 for GEN-261022-04) cannot be
  scored and are left out (not counted). GEN-261019-08: its two picks have identical FIT trades (12) — the breadth <= 0.5 gate and the SPY < -0.1%
  tightening select the same FIT bars; both are kept as pre-registered by the fixed pick rule and scored separately.
- **Pass rule.** RULES.md / C3-WB: copy meets or beats the parent on CHECK and 2Y (within 0.01R or >= 95%), not worse on avg R w/o best day or
  worst day by more than 0.02R / 10%, >= 10 CHECK trades. **Deploy bar (as 1205 / 1212 / 1219):** positive after LIVE-L costs on T3
  (2021-01-04..2022-12-30) AND T2 (2023-01-03..2024-09-13) with avg R w/o best day > 0 on each. 'Meets parent' alone is never a pass (rule 26).
- **Archive condition (GY_REVIEW step 3).** An archive candidate is archive-ready only if no copy passes AND the parent's 2-year backtest (E1, 2Y leg)
  is negative after costs. Nothing is archived by this review; the owner decides one setup at a time.

**Configurations tried in the fit screen: 76 (+ 4 parent-only 2-year runs). Copies pre-registered: 6** on 3 parents.

| Parent | role | live D / fit to | parent FIT n / avg / w/o best (E1 lab replay) | copy | part | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `GEN-261019-08-NewHOD-Slope6ge0p03-DayRngVsPrevge1p5-AM-SPYdn-hold-short` | promise | 14 / 2026-11-18 | 19 / 0.0233 / -0.3922 | `WB1` | breadth on the trade's side (long: >= 0.5; short: <= 0.5) | 12 / 0.5209 / -0.0859 |
| 〃 |  |  |  | `WB2` | tighten spy_fo < 0 -> -0.1 (0.10) | 12 / 0.5209 / -0.0859 |
| `ULT-13-st7-sharp-long` | archive | 23 / 2026-12-09 | 61 / -0.039 / -0.0698 | `WB1` | breadth on the trade's side (long: >= 0.5; short: <= 0.5) | 34 / 0.0415 / 0.0097 |
| 〃 |  |  |  | `WB2` | SPY from open on the trade's side (short: SPY <= 0; long: SPY >= 0) | 27 / 0.0204 / 0.0012 |
| `GEN-261022-04-RSI2le0-Eff6ge0p83-SMA20dge0p59-OPEN-BRvwlt0p5-t1s1-short` | archive | 24 / 2026-11-30 | 43 / -0.1835 / -0.27 | `WB1` | no Monday entries | 31 / -0.0299 / -0.1371 |
| 〃 |  |  |  | `WB2` | tighten sma20_dist_pct >= 0.59 -> 0.649 (10%) | 38 / -0.1547 / -0.2512 |
| `ULT-05-withgap-cont-short` | archive-parent-only | 20 / 2026-12-08 | – | – | parent 2-year only (C3-WB: 315 live trades, -30.4R) | – |
| `L3-gap-slope-lowdist-FD-WB4` | archive-parent-only | 19 / 2026-12-07 | – | – | parent 2-year only (C3-WB: 230 live trades, -132.5R) | – |
| `GEN-261027-08-ORBfailDn-FromPCATRlem0p96-LUNCH-QQQltm0p6-hold-short` | archive-parent-only | 18 / 2026-11-23 | – | – | parent 2-year only (C3-WB: 187 live trades, -33.4R) | – |
| `GEN-261029-04-Ret15mge0p54-RVolDayle0p59-VWAPcrossesle1-LUNCH-SPYgt0p25-hold-long` | archive-parent-only | 15 / 2026-11-27 | – | – | parent 2-year only (C3-WB: 102 live trades, -41.1R) | – |

Files: prereg.json, screen.json (every FIT configuration), split.json, blocks_live.json, diag/ (live-trade teardown), gy_teardown.json, code/. Educational only — not financial advice
