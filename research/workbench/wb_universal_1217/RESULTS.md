Educational only — not financial advice

# WB-U-1217 — "universal" copies of GEN-261023-07 and GEN-261020-09 — results

**In plain English:** we tried to make both longs work on both kinds of market days by loosening (or removing) their
market switch. The copies did trade more on the "other" kind of day, but those extra trades lost money, in the recent
sessions and over two years. So none of the 3 copies passed. Both market switches turn out to be doing real work:
261023-07 only makes money when the market is broadly up, and the switch is what keeps it out of the losing days. One
copy came close: the GEN-261020-09 copy with no QQQ switch beat its parent clearly on the recent check sessions (avg R
+0.46 vs +0.23, and much steadier), but lost over the 2-year history (-0.046 vs +0.007), so it fails the rule. Nothing
changed in any account. Both parents stay exactly as they are (owner 2026-12-17: no adjustments to either parent; copies only).

- **Owner override recorded:** the GEN-261020-09 copy changed its market gate under the owner's one-time C3-WB rule 1
  exception (2026-12-17, "Yes, override once"). The exception covered only that copy's gate; its second part was an exit /
  frequency part, as rule 1 requires for a proven parent.
- **Configurations tried:** 162 on FIT (121 for 261023-07, 41 for 261020-09); 3 copies pre-registered and scored. The
  pre-registration (PREREG.md, sha256 in PREREG.sha256) was pushed (7f62f3704d) before any CHECK or 2-year number was computed.
- Engines: CHECK = "Session replay (lab frames)" of every session after the FIT half (11-24..12-16); 2Y = "2-year backtest"
  2024-10-01..2026-10-08, locked block 2024-11-01..2025-02-28 never read. Costs in on every number (LR8 basis), testing book
  as live since 12-02 (ARENA U2: 100 lots, <= 3 per symbol, stop-cost filter 0.15R, -2R per-setup daily latch).
- Day type = SPY open -> close of the session: up > +0.3%, down < -0.3%, flat otherwise.

## Verdicts (C3-WB rule 4 on both legs)

| Copy | parts | CHECK n / avg / w/o best / worst | CHECK verdict | 2Y n / avg / w/o best / worst | 2Y verdict | Final |
|---|---|---|---|---|---|---|
| 261023-07 parent | — | 250 / +0.630 / +0.127 / -6.53 | | 3,145 / +0.207 / +0.019 / -61.66 | | |
| 261023-07 `-WB-U1` | breadth > 0.7 -> > 0.5 + vwap_cross_n >= 8 -> >= 9.6 | 152 / +0.300 / +0.070 / -11.97 | FAIL (avg R, w/o best, worst day) | 3,654 / +0.048 / -0.066 / -33.34 | FAIL (avg R, w/o best) | **FAIL** |
| 261023-07 `-WB-U2` | breadth > 0.7 -> > 0.6 + gap-up names only | 103 / +0.153 / +0.062 / -5.22 | FAIL (avg R, w/o best) | 3,012 / +0.099 / +0.014 / -28.83 | FAIL (avg R) | **FAIL** |
| 261020-09 parent | — | 164 / +0.233 / +0.022 / -19.72 | | 2,361 / +0.007 / -0.040 / -55.60 | | |
| 261020-09 `-WB-U1` | QQQ gate removed + R unit 0.25 -> 0.20 x ATR | 181 / +0.464 / +0.341 / -13.36 | **PASS** | 3,454 / -0.046 / -0.067 / -43.05 | FAIL (avg R, w/o best) | **FAIL** |

## Robustness (one-big-day check, WW-CLUSTER)

| Setup | leg | total R | best-day share | avg R w/o best day | avg R w/o top 2 days | day t | paired vs parent (R/day, t) |
|---|---|---|---|---|---|---|---|
| 261023-07 parent | CHECK | +157.5 | 87% (11-25) | +0.127 | -0.165 | 1.13 | |
| `-WB-U1` | CHECK | +45.6 | 80% (11-25) | +0.070 | -0.068 | 1.08 | -9.33, t -1.09 |
| `-WB-U2` | CHECK | +15.8 | 65% (11-25) | +0.062 | -0.045 | 0.89 | -14.17, t -1.10 |
| 261023-07 parent | 2Y | +651.3 | 91% (2025-04-09) | +0.019 | -0.031 | 1.00 | |
| `-WB-U1` | 2Y | +175.3 | 235% | -0.066 | -0.078 | 0.41 | -1.42, t -1.56 |
| `-WB-U2` | 2Y | +299.3 | 86% | +0.014 | -0.036 | 0.88 | -1.45, t -0.96 |
| 261020-09 parent | CHECK | +38.2 | 94% (11-24) | +0.022 | -0.203 | 0.80 | |
| `-WB-U1` | CHECK | +83.9 | 51% (11-24) | +0.341 | +0.193 | 1.65 | +3.26, t 3.10 |
| 261020-09 parent | 2Y | +17.4 | 632% (2025-03-04) | -0.040 | -0.089 | 0.09 | |
| `-WB-U1` | 2Y | -157.0 | — (total < 0) | -0.067 | -0.080 | -0.96 | -0.43, t -1.43 |

## Universality: SPY up / flat / down days, trades / R / avg R

| Setup | leg | up | flat | down | share on the "other" day type |
|---|---|---|---|---|---|
| 261023-07 parent | CHECK | 223 / +164.0 / +0.736 | 27 / -6.5 / -0.242 | 0 / 0 / — | down 0% |
| `-WB-U1` | CHECK | 102 / +50.4 / +0.494 | 33 / +8.2 / +0.249 | 17 / -13.0 / -0.764 | down 11% |
| `-WB-U2` | CHECK | 64 / +13.1 / +0.205 | 39 / +2.7 / +0.069 | 0 / 0 / — | down 0% |
| 261023-07 parent | 2Y | 2,237 / +977.5 / +0.437 | 774 / -274.6 / -0.355 | 134 / -51.5 / -0.384 | down 4% |
| `-WB-U1` | 2Y | 1,855 / +643.0 / +0.347 | 1,283 / -254.4 / -0.198 | 516 / -213.3 / -0.414 | down 14% |
| `-WB-U2` | 2Y | 1,726 / +666.6 / +0.386 | 1,035 / -234.7 / -0.227 | 251 / -132.7 / -0.529 | down 8% |
| 261020-09 parent | CHECK | 80 / +61.5 / +0.768 | 4 / +3.5 / +0.876 | 80 / -26.7 / -0.334 | up 49% |
| `-WB-U1` | CHECK | 87 / +78.5 / +0.902 | 23 / +22.3 / +0.971 | 71 / -16.9 / -0.238 | up 48% |
| 261020-09 parent | 2Y | 106 / +73.0 / +0.689 | 613 / +87.4 / +0.143 | 1,642 / -143.1 / -0.087 | up 4% |
| `-WB-U1` | 2Y | 778 / +118.8 / +0.153 | 1,157 / -17.8 / -0.015 | 1,519 / -258.0 / -0.170 | up 23% |

## What we learned (the hopeful part and the honest part)
- **261023-07 (breadth > 0.7, lunch RSI-turn buy):** the edge lives on up days (2Y up days +0.44R/trade over 2,237 trades);
  flat and down days lose in every version. Loosening breadth adds exactly those losing days, so the gate is load-bearing,
  not a toggle to remove. Its record also stays one-day heavy (CHECK best day 11-25 = 87%; w/o top 2 days negative).
- **261020-09 (QQQ-down midday dip buy):** surprise from the split: its winners are mostly days that START weak (QQQ
  down at entry) and then CLOSE UP — the parent's SPY-up days earn +0.69 to +0.77R/trade, its SPY-down days lose. That is a
  reversal setup, and the market close can't be known at entry, so no entry-time gate captures it cleanly. Without the
  QQQ gate the copy trades 7x more often on up days (2Y), but those extra up-day trades average only +0.15R, and the
  extra flat / down trades give it all back. The recent check (11-24..12-16) was very good for the copy (paired +3.3R/day,
  t 3.1, best day 51% instead of 94%), but over 2 years it lost. The recent stretch looks like an unusual one for it.
- **Caveats.** FIT halves were short (8 and 10 traded sessions) and one-day dominated, so the picks were noisy; 261020-09
  needed the fallback tier (no configuration beat the parent by +0.02 on FIT). Each copy changed two parts, so the
  2-year failure of 261020-09 `-WB-U1` cannot be pinned on the gate alone vs the smaller R unit; separating them would be a
  new, separately pre-registered test (not run here). Replay vs live: the 261023-07 parent's CHECK replay (250 trades,
  +157.5R) runs above its live check record (205 trades, +104.7R), the usual replay optimism; parent and copy share it.
  Rule changes inside the windows: ARENA U2 rulebook from session 2026-12-02 (modelled for every session here);
  261023-07 moved Testing A -> Testing G 12-03, 261020-09 moved Setup Generator -> Testing D 12-10 (record merged across
  accounts, identical signals once). These two setups were already through WB-TOP30-1204 (5 copies, all FAIL).
- **Next step (if wanted, owner's call):** the cleaner route to "no market toggle" is probably not loosening these two,
  but a setup built for the reversal itself (weak morning, midday turn) — a Move Hunt / backlog idea, not a Workbench tune.

Files: results.json (every number above, per leg / setup), score.log, adj.log (36 symbol-days dropped for parent and copy
alike: SITM 25, SNXX 11, split re-adjusted), PREREG.md, copies/<parent>/variants.jsonl (verdicts recorded), code/.

Educational only — not financial advice
