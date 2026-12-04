Educational only — not financial advice

# Pyramid round 4, wave 2 (W2) — cost-structure lane on the two live seeds (pre-registered before scoring)

Written 2026-12-04 ~17:45 ET AFTER wave 1's FIT/CHECK numbers were seen and BEFORE any T2 (2023-01..2024-09) number
existed (T2 frames were still being built). **CHECK-INFORMED**: wave 1 showed the BearDiv short (B1-B3) has a gross edge
of about +0.14..+0.17R that LIVE-L costs (~0.15R at a 0.25 ATR stop) remove, and the NM1 failed-bounce short (B6/B7) is
positive on FIT, weak on CHECK. Both seeds were also built on the open 2-year history (generator / swarm1017), so FIT and
CHECK are in-sample for W2; **T2 is the only clean window and decides the tier** (same tier rule as PREREG.md section 2,
applied to T2 in place of "CHECK and T2"; CHECK reported).

Mechanisms unchanged (C3-MECH tags as in wave 1: BD = "failed new extreme in a hostile tape"; NM1 = "failed relief
bounce after a large bad-news gap"). Only the risk unit / exit changes, because the live findings (STOPFLOOR /
SHORTCOST 11-27: stops under 50 bp lose ~0.3R per trade live, mostly costs; GENSIBS: "gross edge eaten by ~0.11R cost at
R = 0.25 ATR, optional wider-R retest") say the cost floor, not the signal, is what kills these.

Engine: the existing labeler mcf.research.setup_lab._outcomes_asym (same first-touch rules, 5-minute bars) run on the
frames + the 15:05..15:55 tail rows (headtail.parquet for T1; the rebuilt 1-minute cache for T2), flat 15:55, gross
(cost 0) then LIVE-L by exit kind + borrow, LR8 alongside. Signals exactly as wave 1 (first hit, ETB shorts, price >= $5).

| id | seed | risk unit | exit |
|---|---|---|---|
| W1 | B1 (GEN-261021-01 BearDiv short) | R = 0.5 x daily ATR | +1R target / -1R stop / 15:55 |
| W2 | B1 | R = 0.5 x daily ATR | stop only, hold to 15:55 |
| W3 | B6 (NM1 seed, gap <= -10%) | R = 0.5 x daily ATR | +1R / -1R / 15:55 |
| W4 | B6 | structural: stop = first-hour high (bars closing <= 10:30; CWT a7_stop) | stop only, hold to 15:55 |
| W5 | B7 (NM1 gap <= -7%) | R = 0.5 x daily ATR | +1R / -1R / 15:55 |
| W6 | B7 | structural first-hour high | stop only, hold to 15:55 |

6 configs. Round 4 total 16 + 6 = 22. Trades with risk < 0.1% of price are dropped (MOVEHUNT minimum risk rule).
