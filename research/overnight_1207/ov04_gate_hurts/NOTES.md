Educational only — not financial advice

# OV-04 "Who does the gate hurt?" — FAIL (remedy); descriptive findings below (research only, guardrail category)

**Source:** Live, research/forward/compass_gate/forward.csv (the frozen rule's own per-trade log, RULE.md R basis),
FWD 2026-11-20..12-07, 10 sessions, 4,033 blocked trades avg −0.261R. Pre-registered: ../ov03_picker_gate/PREREG.md
(part A, descriptive) and PREREG_B.md (the one remedy, declared after part A, before scoring). **Configs: 1 remedy.**

## Who is hurt
- **By family: almost no one.** 31 families save 1,069.4R, 11 lose 15.9R in total:
  CWT09 −5.8 (17 blocked, all shorts on UP days), NM1 −2.0 (2), RW6 −1.6 (43, shorts/UP), MF5 −1.5 (5), NS4 −1.2 (26,
  shorts/UP), NS2 −0.9 (31, shorts/UP), NS1 −0.9 (2 longs/DOWN), exhaustion_short −0.8 (2), CWT12 −0.6 (1), ETFDISP −0.3 (6),
  BEG −0.2 (1). 127 of their 136 blocked trades are shorts on UP-gate days: fade / gap-down-bounce / overbought shorts
  whose edge is counter-market by design. Tiny samples (1-5 sessions each).
- **By setup: more, and one day.** 136 setups better (+1,304R), 64 worse (−250.7R). Of the worse setups' loss, **203.1R
  (81%) is 11-25**, the V-day (DOWN confirmed 11:02, flipped UP 13:02, SPY closed +1.9%). Mechanism: dip-buying longs
  blocked during the morning DOWN phase (worse setups: DOWN-gate longs 521 trades +0.36R avg, +186R; entries around
  12:00 ET +145R), led by GEN-261023-07 (RSIslope / LUNCH long, Testing A) −88.3R and GEN-261027-10 (Testing D) −31.9R.
  Worse setups in the other 9 sessions net −47.6R.
- **Picked books (OV-03):** the gate did not hurt Testing H (−74.2 → −37.6R) but in the Monday top 5 the kept trades
  averaged −0.758R vs −0.335R blocked.

## Remedy R1 "walk-forward family exemption" (one rule, all families; FAIL)
A family is exempt on day D when its own blocked trades before D (from 11-06) are >= 20, avg R > 0 and > 0 w/o best day.
Exempted at some point: CWT05, RW6, RW6G1, RW7. Result vs the frozen gate: **−34.7R** (day t −1.58), 111 trades let back
in at −0.313R avg; families 1 improve (+1.6R, RW6) / 3 worsen (−36.3R: RW7 −22.3, RW6G1 −7.2, CWT05 −6.8); setups 1 / 7.
Pooled −868.5 → −903.2R; Testing H unchanged (−37.6R); top 10 / top 5 $100k books unchanged ($80,971 / $87,781).
The families that were counter-Compass winners in the seen window (RW7, CWT05) lost when let back in — the
counter-market edge does not carry from one stretch to the next.

## 2-year check: NOT RUN
No 2-year trade library tagged with W60 marks per entry minute exists in the repo or scratch (COMPASS-RD-1126's
bench_tagged.parquet, 8 setups, is gone); rebuilding bench10 paths for every family is hours of compute and disk we
don't have tonight. Prior 2-year evidence: COMPASS-LEARN — W60 reads which side of the open the day closes on, not the
next 30-120 min (51-52%); ECG1 (W60 UP blocks momentum shorts) failed VALID t 0.67; REGSW CMP-U-OFF cost L3-fromopen −35R;
COMPASS-RD-1126 — every bench setup flips sign by the hindsight close side, but the point-in-time state captures little.

## Plain English
The gate mostly hurts no one by family; where it hurts, it is the day the market turned around at lunch and the gate
kept looking at the morning. A simple "let proven counter-trend families through" fix made it worse. One reversal day in
ten is not enough to design a fix.

## Next step
Nothing to build. Record the V-day finding for the frozen shadow's 15-session score (check 3, one-big-day; check 4,
families). Any change = a new rule, a new freeze, and the owner's yes (day-type switches are a guardrail, rule 26).

Rule changes in the window: 11-23 BRAKE-BURST / ST7 out of Primary; 12-02 ARENA; 12-03 HALT-SCALE-1202.
Files: ov04.py, ov04_raw.json (per-family, per-setup, cuts, R1 per session), results.json, PREREG_B.md.
