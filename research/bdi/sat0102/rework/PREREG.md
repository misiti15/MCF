Educational only — not financial advice

# BD&I Saturday 2027-01-02: rule-18 rework round — PRE-REGISTRATION

Research only: no config, setup, exit, seat, ledger or account change. Written and pushed BEFORE any trade of these
rules is scored. Source label for every number this produces: **2-year screen** (open lab frames; the locked block
2024-11-01..2025-02-28 is never read, asserted in the script).

## Picks (why these two; both are "near" fails with a named missing ingredient, ONE change each)
1. **QLAG2** (parent `bdi-1230-qlag-quiet-name-downtape-short`, FAIL / mechanism UNCLEAR on 12-30: avg −0.002R, day t
   −0.03, excess over the same-minute random short +0.018, t 1.66; parent layers +0.077, t 1.20). The 12-30 rule never
   asked that the quiet name had actually LAGGED the tape: it shorted every low-volume name once SPY was below −0.5%.
   The mechanism (slow diffusion into low-attention names) only predicts a catch-up for names that have not moved yet.
   **One change: add the lag condition** — the name's own move from its open is >= 0 at the decision bar while SPY is
   below −0.50% from its open.
   - Prior result flagged (seen before this was written): STRESSCONT1 S2-long (12-30, research/bdi/scout_1230): longs of
     large caps with a 15-minute idiosyncratic up-move on SPY <= −0.75% bars made −0.158R, day t −3.28. That is a hint in
     the same direction from an overlapping sample, so it is not independent evidence; it is why this is the rework.
   - Admission context: the live relative GEN-261205-04 (Testing E) is positive live, so the 11-19 "debatable / derived
     from a promising parent" route would be open to a debatable result. Not a rule-26 item: a new setup idea with an
     index condition known at entry (C3-MECH day-type-conditioned), not a switch, gate or cap on a live setup.
2. **PEAD-D2S** (parent `mh-1209-earn-s4` lineage; PEAD-D2 X8 A was the 12-26 near-miss: n 375, avg +0.061, w/o best day
   +0.050, day t +0.76, VALID +0.002). The 12-26 note asked for a new ingredient, "for example surprise size", not
   another timing grid. **One change: require a positive EPS surprise** on the report that caused the reaction day
   (research/bdi/earnings/data/earnings_yf.parquet `surprise_pct` > 0). Mechanism: post-earnings drift is a
   surprise effect; a +8% reaction day on a miss / in-line print is guidance or noise and should drift less.
   - C3-WB: the parent is not live, so there is no losing-parent block; no -FD copy.

Rule-26 guardrail items are not run in this round (none of the candidate reworks below the line were scored):
flagged and skipped — any rework of EARN-ODD (closed by GW19: −0.039R, day t −1.91), any afternoon-short sizing /
crowding cap (GW2 (c): 6 better / 14 worse, −8.8R), day-type on/off switches, earlier exits on gap-down short fades.

## Data and engine (unchanged engines, no new simulator: ENG1-A)
- QLAG2: research/bdi/1230/qlag_bt.py functions unchanged (lab frames + context `spy_fo`, 5-min decision bars 10:30..12:00,
  first qualifying bar per symbol-day, months 2024-10 + 2025-03..2026-12; `prod_r` t1s1 with time-of-day entry cost +
  1.2 bp borrow; universe adv20 >= $150M, close >= $5, common stocks, easy-to-borrow; same-minute random short in the
  same universe as the baseline, which has no look-ahead).
- PEAD-D2S: research/bdi/sat_1226/rework/rework_bt.py unchanged (gates.lab_trades, t1s1 long, production + TOD costs;
  top-1000 by prior adv20, prior close >= $5; day 2 = the session after an earnings reaction day that closed >= +X%),
  entry = window A only (first 12:00..13:25 bar with close above VWAP and above the open).
  **Baseline fix promised on 12-26:** the random control draws one bar in the SAME window (12:00..13:25) on EVERY
  flagged symbol-day (whether or not the rule fired), so it no longer conditions on the rule firing later.
- Splits: QLAG2 P1 < 2025-11-01 <= P2 < 2026-06-01 <= P3 (as on 12-30). PEAD-D2S TRAIN <= 2025-12-31 < VALID <=
  2026-10-05 < LATE (as on 12-26).

## Configs (6 in total; nothing else is scored)
| # | Config | Rule | Role |
|---|---|---|---|
| 1 | **QLAG2-S** | SPY from open < −0.50, rvol_day <= 0.47, name fromOpen >= 0 | the rule |
| 2 | QLAG2-F | same gate + rvol_day <= 0.47, name fromOpen < 0 (already fell) | mirror (descriptive) |
| 3 | QLAG2-L | same gate + name fromOpen >= 0, any rvol_day | lag without "quiet" (descriptive) |
| 4 | **PEAD-D2S X8** | day 2 after a >= +8% reaction, surprise_pct > 0, window A | the rule |
| 5 | PEAD-D2S X4 | day 2 after a >= +4% reaction, surprise_pct > 0, window A | wider sample (scored, may pass) |
| 6 | PEAD-D2S X8-miss | day 2 after a >= +8% reaction, surprise_pct <= 0, window A | mirror (descriptive) |

Lineage counts for the bar: QLAG 3,004 + 4 (12-30) + 3 = 3,011 → full bar `t_required(3011)`, BAR90 = 0.9 × that.
PEAD-D2 14 + 3 = 17 → bar max(1.35, 0.9 × `t_required(17)`).

## Pass / debatable / really bad (set now, the 12-30 and 12-26 bars unchanged)
- **QLAG2-S PASS:** n >= 300, sessions >= 30, avg > 0, P1 / P2 / P3 each > 0, day t >= BAR90, excess over the same-minute
  random short > 0 with t >= 2, avg above the mirror QLAG2-F, w/o best day > 0, w/o top 2 > 0, best-day share < 50%.
- **PEAD-D2S PASS (configs 4, 5):** n >= 60, day t >= the bar, TRAIN > 0 and VALID > 0, w/o best day > 0, w/o top 2 > 0,
  best-day share < 50%, avg above the X8-miss mirror (config 4) / above the 12-26 no-surprise parent value (config 5:
  −0.025), random pct >= 90% on the fixed baseline.
- **DEBATABLE (11-19 admission rule wording):** not a pass, avg > 0, at least 2 of 3 periods > 0 and excess > 0 with
  t >= 1.0 (QLAG2) / avg > 0, TRAIN and VALID not both negative (PEAD-D2S).
- **REALLY BAD:** avg <= −0.05 with day t <= −2, or every period < −0.03.
- A pass or a debatable result is a PROPOSAL only (backlog status + a card draft); nothing is seated by this run.
  Every config is reported, with the count (6). The mirrors are reported whatever they show.
