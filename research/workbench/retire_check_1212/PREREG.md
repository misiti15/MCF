Educational only — not financial advice

# RETIRE-CHECK 1212 — Workbench pre-registration (written 2026-12-12 before any CHECK, 2-year, T3 or T2 scoring)

Owner question (Sat 2026-12-12): "EMA Cross-Down Dip Buy (all day), 20-Minute Opening Range Breakout, Early Sellers, Strong Heat, Stretched
Below VWAP Bounce (far) all seem to be retire worthy. Run them through the workbench and tell me if I am wrong to retire them or try upgraded
copies." Four setups (the owner's list has four names; "Early Sellers, Strong Heat" is one). All four are Graveyard residents from session 12-14
(config/account_graveyard.yaml on claude/intraday-trading-system-witis4: ST4 and CWT13 since 11-27, MF4 since 12-07, orb20_a from 12-14 after
the 12-11 Friday review). Live record = journals run 1, every account, LR8 R after costs, identical signals once, sessions to 2026-12-11.

Engine, menu and pick rule = GY-REVIEW 1212 (research/workbench/gy_review_1212/, E1 lab-frame engine of WB-TOP30-1204), unchanged except:

| Setup | Live trades / R | C3-WB (no copies of a losing parent with 100+ live trades) | What runs |
|---|---|---|---|
| `MF4-h40-open-flowsell` (Early Sellers, Strong Heat) | 149 / -9.5R | **blocked** | diagnosis + parent 2-year (reused from gy_review_1212: E1 2Y, T3, T2, scored 12-12) |
| `ST4-emadn-long-am-t1s05-FD` (EMA Cross-Down Dip Buy, all day) | 91 / -22.7R | allowed (< 100) | diagnosis + E1 screen on FIT + 1 copy + parent/copy CHECK, 2Y, T3, T2 |
| `CWT13-vwapstretch-z075-long` (Stretched Below VWAP Bounce, far) | 98 / -39.9R | allowed (< 100; 2 trades short of the bar) | diagnosis + E1 screen on FIT + 2 copies + parent/copy CHECK, 2Y, T3, T2 |
| `orb20_a` (20-Minute Opening Range Breakout) | 59 / -10.0R | allowed (< 100) | diagnosis + parent 2-year reused (production-engine replay, research/workbench/orb20_a/RESULTS.md, 11-16). **No new copy**: built-in strategy (E1 scores lab modules only, no new one-off simulator, ENG1-A), and its upgraded copy `orb20_a-WB3` already runs live in Testing C since 11-17 (Workbench hold WB2: current tunes get time to breathe) |

- **Engine disk to 2026-12-11.** Lab frames 12-04..12-11 rebuilt with code/engine/build_new.py from the session packs (GitHub Release bars-2026-12,
  1,219 of 1,226 lab symbols, code/engine/packs_to_m1new.py) on the read-only 1-minute cache to 12-03; raw hits for the two engine parents rebuilt
  over 2024-10..2026-12 (code/engine/sigraw.py, sigraw_new.py). Locked block 2024-11-01..2025-02-28 never read.
- **Split (C3-WB rule 3).** D = live traded sessions (all accounts) to 12-11; FIT = first ceil(D/2) sessions (choice only), CHECK = replay of the
  later sessions through 12-11, 2Y = 2024-10-01..2026-10-08. ST4: D 30, FIT to 11-13. CWT13: D 21, FIT to 11-18 (split.json).
- **Menu = gate family (G) only, ONE gate step per copy, no 2-part combinations** (small losing parents, GY-REVIEW 1212). Pick rule unchanged
  (screen.py: >= 40% of the parent's FIT trades and >= 8, avg R >= parent + 0.02, avg R w/o best day >= parent; best score; one per key).
- **Already-tested parts are not re-picked (fixed before the screen read):** ST4 had G-spy-against (WB1) and G-ext-fo (WB2) scored in WB-TOP30-1204
  (both FAIL CHECK) and window end 14:30 (= G-win-early, wb_night_1204 `-WB3`, FAIL 2Y avg R). The first ST4 screen pass picked G-win-early before this
  exclusion was extended to wb_night_1204; it was re-run with the exclusion (configs counted once, 22). So ST4 gets ONE copy (only one other part qualified).
- **Pass rule (RULES.md / C3-WB, as 1212):** copy meets or beats the parent on CHECK and 2Y (within 0.01R or >= 95%), not worse on avg R w/o best day
  or worst day by more than 0.02R / 10%, >= 10 CHECK trades. **Deploy bar (round 5):** positive after LIVE-L costs on T3 (2021-01-04..2022-12-30) AND
  T2 (2023-01-03..2024-09-13) with avg R w/o best day > 0 on each. 'Meets parent' alone is never a pass (rule 26). Nothing is deployed either way
  (owner asked for a recommendation; Workbench hold WB2 in effect; promotion hold unchanged).
- **Retire verdict inputs (fixed now):** RETIRE-R3 (rule 39), FOOTRACE-EXIT, GY-LIFE archive conditions 1-5 with the Compass exemption, each listed
  pass / fail on the live record; parent backtests by engine; copies' results. Verdict per setup: RETIRE (agree) / KEEP / TRY COPY.

**Configurations tried in the fit screen: 46** (ST4 22, CWT13 24; every FIT configuration in screen.json) + parent legs.
**Copies pre-registered: 3** on 2 parents.

| Parent | live D / fit to | parent FIT n / avg / w/o best day (E1 lab replay) | copy | part (one gate step) | FIT n / avg / w/o best day |
|---|---|---|---|---|---|
| `ST4-emadn-long-am-t1s05-FD` | 30 / 2026-11-13 | 48 / -0.013 / -0.121 | `ST4-emadn-long-am-t1s05-FD-WB4` | no Monday entries | 40 / +0.112 / -0.005 |
| `CWT13-vwapstretch-z075-long` | 21 / 2026-11-18 | 104 / -0.019 / -0.087 | `CWT13-vwapstretch-z075-long-WB1` | window ends 90 min earlier (13:30) | 75 / +0.107 / +0.068 |
| 〃 |  |  | `CWT13-vwapstretch-z075-long-WB2` | skip strongly adverse tape: SPY from open not <= -0.3% (long) | 58 / +0.109 / +0.028 |

Caveat fixed in advance: a no-Monday gate is a calendar filter with no clear mechanism (GEN-without-mechanism guardrail, rule 26); if it passes it is
reported as such, not recommended on its own.

Files: prereg.json, screen.json, split.json, code/ (lots / stats / diag on the live record; code/engine = the E1 scripts used). Educational only — not financial advice
