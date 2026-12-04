Educational only — not financial advice

# WB-TOP30-1204 addendum — Graveyard comebacks pre-registration (owner GY-REVIEW 2026-12-04; written before any CHECK or 2-year scoring of these parents)

Owner: "tear off the negative aspects and make new copies; consider new conditions or rules to make them more efficient." Six Graveyard setups
join the round as parents (after the live positive parents, before the round's six Graveyard parents). Method, engine, legs and pass rule are those
of PREREG.md, with these fixed differences:

- **Split.** D = the setup's live traded sessions in ALL accounts it ran in (journals run_id 1, identical signals once, to 2026-12-03); FIT = first ceil(D/2).
- **Menu.** The non-proven menu of PREREG.md plus three market-state gates read off the teardown (best day vs losing days, DIAGNOSIS_1204.md):
  `G-spy-strong` (SPY from open on the trade's side by >= 0.3%), `G-spy-noadverse` (skip SPY >= 0.3% against the trade), `G-breadth-with`
  (breadth on the trade's side of 0.5). All are module-mask clauses (deployable).
- **Pick rule.** Same qualification; owner "prefer gate copies": qualifying G parts are picked before any E part.
- **Verdict.** Same pass rule; one-day evidence is not a pass. A passing copy goes to a Testing A-H account, never the Graveyard.
- **Module parity.** Every copy's module + stub reproduces the scored spec's qualifying bars on 2026-09 (15 of 15 OK).

**Configurations tried in the comeback fit screen: 213. Copies pre-registered: 15** on 6 parents.

| Parent | live D / fit to | parent FIT n / avg / w/o best | copy | parts | FIT n / avg / w/o best |
|---|---|---|---|---|---|
| `GEN-261029-01-ORBfailUp-RSI14le41-ADX7le29-LAM-QQQgt0p3-hold-long` | 10 / 2026-11-11 | 174 / -0.0654 / -0.2375 | `WB1` | tighten qqq_fo > 0.3 -> 0.5 (0.20) | 85 / 0.2021 / -0.1251 |
| 〃 | |  | `WB2` | gap on the trade's side (short: gap down; long: gap up) | 77 / 0.0592 / -0.0108 |
| `GEN-261022-08-EMAdChglem0p094-Flow3ge1-RVolDayle0p59-AM-SPYgt0p25-holdtr-short` | 11 / 2026-11-10 | 75 / -0.3169 / -0.4208 | `WB1` | tighten rvol_day <= 0.59 -> 0.472 (20%) | 84 / -0.1986 / -0.2736 |
| 〃 | |  | `WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 53 / -0.149 / -0.3553 |
| 〃 | |  | `WB3` | tighten rvol_day <= 0.59 -> 0.472 (20%) + stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 30 / 0.0437 / -0.2294 |
| `GEN-261022-01-ORBfailUp-ATRdge7p9-Eff6ge0p55-AM-SPYdn-hold-long` | 20 / 2026-11-16 | 150 / -0.3903 / -0.4421 | `WB1` | tighten spy_fo < 0 -> -0.1 (0.10) | 133 / -0.1987 / -0.2474 |
| 〃 | |  | `WB2` | skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 120 / -0.3555 / -0.4189 |
| 〃 | |  | `WB3` | tighten spy_fo < 0 -> -0.1 (0.10) + skip strongly adverse tape: SPY from open not >= 0.3% against the trade | 103 / -0.1022 / -0.1026 |
| `GEN-261027-03-NewLOD-DayPosle0p19-SMA20dlem0p59-LAM-SPYgt0p5-hold-long` | 7 / 2026-11-09 | 26 / -0.482 / -0.8773 | `WB1` | window starts 30 min later (1100) | 18 / 0.3585 / -0.333 |
| 〃 | |  | `WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 12 / 0.1476 / -0.6469 |
| `NS2-sma50break-overbought-short` | 19 / 2026-11-18 | 221 / 0.1456 / 0.0378 | `WB1` | no Monday entries | 207 / 0.1867 / 0.0833 |
| 〃 | |  | `WB2` | liquidity floor (min_adv) -> 190M | 155 / 0.1869 / 0.0703 |
| 〃 | |  | `WB3` | no Monday entries + liquidity floor (min_adv) -> 190M | 145 / 0.2297 / 0.1211 |
| `ST4-emadn-long-am-t1s05-FD` | 26 / 2026-11-11 | 41 / -0.1463 / -0.2713 | `WB1` | SPY from open against the trade (short: SPY >= 0; long: SPY <= 0) | 20 / 0.2505 / 0.083 |
| 〃 | |  | `WB2` | stretched from the open into the entry (short: up >= 0.5 ATR from open; long: down >= 0.5 ATR) | 38 / 0.1582 / -0.0591 |

Files: prereg_gy.json, screen_gy.json, code/ (parts.py comeback block, screen.py gate-first pick).

Educational only — not financial advice
