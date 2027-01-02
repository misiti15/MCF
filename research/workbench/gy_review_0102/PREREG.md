Educational only — not financial advice

# GY-REVIEW 0102 — Workbench pre-registration (written 2027-01-02 before any CHECK, 2-year, T3 or T2 scoring)

Owner GY-REVIEW 2026-12-04 (research/workbench/GY_REVIEW.md), weekly review of Sat 2027-01-02 (Graveyard record through Thu 12-31; Fri 01-01
market holiday). Engine, menu and pick rule = GY-REVIEW 1226 / 1219 / 1212 (E1 lab-frame engine of WB-TOP30-1204, code/ copies), with these fixed differences:

- **Engine disk extended to 2026-12-31.** 1-minute bars 12-04..12-31 re-read GET-only from Alpaca SIP (code/fetch_new.py, split-adjusted, RTH;
  1,219 of 1,226 lab symbols, the same 7 empty names as 1219 / 1226), lab frames for 12-04..12-31 built with the same pipeline (code/build_new.py,
  warm-up from the 1-minute cache 2026-08-01..12-03), raw hits by code/sigraw_new.py. The 2-year / live-era raw hits to 12-03 are rebuilt from the
  history2y frames for this round's 6 parents (code/sigraw.py). 12-24 was a half day.
- **Who is on the Workbench this round.** Only setups NEW to the Workbench: the 1 new Promise setup (RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230)
  and the 5 new archive candidates. Every other Promise / archive setup was already screened in an earlier round (1204 / 1205 / 1212 / 1219 / 1226)
  and keeps that result (GY_REVIEW.md). GEN-261027-09 and GEN-261020-07 moved from archive candidate to Promise (last 5 sessions > +3R); both were
  already on the Workbench (1219 / 1205).
- **Split (C3-WB rule 3).** D = live traded sessions in ALL accounts (journals run kind paper, identical signals once) to 2026-12-31; FIT = first
  ceil(D/2) sessions (choice only); CHECK = replay of the later sessions through 12-31; 2Y = 2024-10-01..2026-10-08; locked block 2024-11-01..
  2025-02-28 never read.
- **C3-WB respected.** Losing parents with 100+ live trades get NO copies: the new Promise setup RW5-...-RQa-1230 (103 live trades, -14.5R) and the
  archive candidates CWT13-vwapstretch-z075-long (102, -43.3R), RW3-...-FD-RQa-1230 (139, -30.9R), RW3-...-FD-WB4 (211, -33.3R), GEN-261020-08
  (109, -81.7R): diagnosis + parent 2-year only. Small losing parent (< 100 live trades: ULT-07-pm-volatile-dip-long, 77 trades, -17.3R): ONE gate /
  threshold step per copy (menu = G family only, no 2-part combinations). Workbench hold (WB2) noted: WB2 / WB2-OVERLAY not applied. GUARDRAILS
  (rule 26): no CWT12/CWT14 variants, no -FD copies, no stacking; 'meets parent' on replay / 2-year alone is never a pass.
- **Pass rule.** RULES.md / C3-WB: copy meets or beats the parent on CHECK and 2Y (within 0.01R or >= 95%), not worse on avg R w/o best day or
  worst day by more than 0.02R / 10%, >= 10 CHECK trades. **Deploy bar (as 1205 / 1212 / 1219 / 1226):** positive after LIVE-L costs on T3
  (2021-01-04..2022-12-30) AND T2 (2023-01-03..2024-09-13) with avg R w/o best day > 0 on each.
- **Archive condition (GY_REVIEW step 3).** An archive candidate is archive-ready only if no copy passes AND the parent's 2-year backtest (E1, 2Y leg)
  is negative after costs. Nothing is archived by this review; the owner decides one setup at a time.

**Configurations tried in the fit screen: 22 (+ 5 parent-only 2-year runs). Copies pre-registered: 2** on 1 parent.

| Parent | role | live D / fit to | parent FIT n / avg / w/o best (E1 lab replay) | copy | part | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `ULT-07-pm-volatile-dip-long` | archive | 20 / 2026-12-07 | 27 / -0.056 / -0.0769 | `WB1` | window starts 30 min later (1430) | 10 / 0.1151 / 0.0489 |
| 〃 |  |  |  | `WB2` | daily ATR <= 4% of price (skip the wildest names) | 10 / 0.0943 / 0.023 |
| `CWT13-vwapstretch-z075-long` | archive-parent-only | 25 / 2026-11-20 | – | – | parent 2-year only (C3-WB: 102 live trades, -43.3R) | – |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-RQa-1230` | archive-parent-only | 25 / 2026-12-11 | – | – | parent 2-year only (C3-WB: 139 live trades, -30.9R) | – |
| `RW3-gapdn-rsi5pop-flowsell-short-FD-WB4` | archive-parent-only | 31 / 2026-12-09 | – | – | parent 2-year only (C3-WB: 211 live trades, -33.3R) | – |
| `GEN-261020-08-FlowShiftlem0p41-Compress6le0p077-OPEN-QQQup-t05s05-long` | archive-parent-only | 20 / 2026-12-07 | – | – | parent 2-year only (C3-WB: 109 live trades, -81.7R) | – |
| `RW5-heat30-flowsell-rsi5pop-gapdn-short-FD-RQa-1230` | promise-parent-only | 27 / 2026-12-11 | – | – | parent 2-year only (C3-WB: 103 live trades, -14.5R) | – |

Files: prereg.json, screen.json (every FIT configuration), split.json, blocks_live.json, diag/ (live-trade teardown), gy_teardown.json, code/. Educational only — not financial advice
