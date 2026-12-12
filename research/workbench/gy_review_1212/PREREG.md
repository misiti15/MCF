Educational only — not financial advice

# GY-REVIEW 1212 — Workbench pre-registration (written 2026-12-12 before any CHECK, 2-year, T3 or T2 scoring)

Owner GY-REVIEW 2026-12-04 (research/workbench/GY_REVIEW.md), weekly review of Sat 2026-12-12 (Graveyard record through Fri 12-11).
Engine, menu and pick rule = GY-REVIEW 1205 / WB-TOP30-1204 (E1 lab-frame engine), with these fixed differences:

- **Engine disk extended to 2026-12-11.** Lab frames for 12-04..12-11 built with the same pipeline (research/workbench/wb_top30_1204/code/build_new.py,
  copy code/build_new_gy1212.py) from the published live-session bar packs (GitHub Release bars-2026-12, RTH 1-minute SIP, 1,219 of 1,226 lab
  symbols) on the 1-minute cache to 12-03; parity of the build on 12-01..12-03 vs the frames on disk: exact on close / rsi / atr_d / gap / fromOpen /
  vwapDistPct / heat / buyPressure for 8 symbols (adv20 float rounding only; code/parity_frames.py). Exit walk reads the cache to 12-03 and the packs after.
- **Split (C3-WB rule 3).** D = live traded sessions in ALL accounts (journals run kind paper, identical signals once) to 2026-12-11; FIT = first
  ceil(D/2) sessions (choice only); CHECK = replay of the later sessions through 12-11; 2Y = 2024-10-01..2026-10-08; locked block 2024-11-01..
  2025-02-28 never read.
- **C3-WB respected (CLAUDE.md; RULES.md C3-WB rule 1).** Losing parents with 100+ live trades get NO copies: new Promise setups in that state get the
  teardown only; archive candidates in that state get the diagnosis pass + the parent's 2-year backtest only (the 1205 round ran copies on such parents
  under GY-REVIEW; this round does not). Small losing parents (< 100 live trades): ONE threshold or gate step per copy -> menu = gate family (G) only,
  no 2-part combinations.
- **Workbench hold (WB2, owner 2026-11-18).** WB2 / WB2-OVERLAY are not applied. GY_REVIEW.md (later owner rule) asks Promise setups to go to the
  Workbench; that is followed (single gate steps), and the hold is noted here.
- **intraday_momentum** (new Promise, 84 live trades): a built-in strategy, not a lab module; the E1 engine scores lab modules only and no new
  one-off simulator is written (ENG1-A), so it gets the teardown only this round.
- **Pass rule.** RULES.md / C3-WB: copy meets or beats the parent on CHECK and 2Y (within 0.01R or >= 95%), not worse on avg R w/o best day or
  worst day by more than 0.02R / 10%, >= 10 CHECK trades. **Deploy bar (round 5, as 1205):** positive after LIVE-L costs on T3 (2021-01-04..2022-12-30)
  AND T2 (2023-01-03..2024-09-13) with avg R w/o best day > 0 on each. 'Meets parent' alone is never a pass (rule 26). One day is never a pass.

**Configurations tried in the fit screen: 88 (+ 3 parent-only 2-year runs). Copies pre-registered: 6** on 3 parents.

| Parent | role | live D / fit to | parent FIT n / avg / w/o best (E1 lab replay) | copy | part | FIT n / avg / w/o best |
|---|---|---|---|---|---|---|
| `GEN-261019-03-Ret15mATRlem0p12-FromOpenATRlem0p34-SMA20slopege0p29-PM-BRoplt0p5-t05s1-long` | promise | 20 / 2026-11-17 | 61 / 0.0546 / -0.027 | `WB1` | tighten breadth_open < 0.5 -> 0.4 (0.10) | 48 / 0.1675 / 0.1911 |
| 〃 |  |  |  | `WB2` | tighten ret3_atr <= -0.12 -> -0.144 (20%) | 46 / 0.1712 / 0.097 |
| `NM-ETF-late-dip-di-long-WB4` | promise | 14 / 2026-11-30 | 43 / -0.2966 / -0.483 | `WB1` | entry on the trade side of VWAP (short below VWAP; long above) | 19 / 0.1932 / 0.0926 |
| 〃 |  |  |  | `WB2` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 23 / 0.1962 / 0.0601 |
| `GEN-261027-02-NewLOD-RSI14le35-Gapge2-PM-SPYup-holdtr-long` | archive | 14 / 2026-11-25 | 31 / -0.3444 / -0.3544 | `WB1` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 13 / -0.2013 / -0.3094 |
| 〃 |  |  |  | `WB2` | window starts 30 min later (1330) | 27 / -0.2524 / -0.3043 |
| `L3-gap-slope-fromopen-FD-WB4` | archive-parent-only | 17 / 2026-12-01 | – | – | parent 2-year only (C3-WB: 247 live trades, -168.1R) | – |
| `MF4-h40-open-flowsell` | archive-parent-only | 25 / 2026-11-20 | – | – | parent 2-year only (C3-WB: 149 live trades, -9.5R) | – |
| `GEN-261029-03-MACDhlem0p12-Ret5mlem0p062-Gapge2-PM-QQQup-hold-long` | archive-parent-only | 15 / 2026-11-25 | – | – | parent 2-year only (C3-WB: 284 live trades, -94.6R) | – |

Files: prereg.json, screen.json (every FIT configuration), split.json, code/. Educational only — not financial advice
