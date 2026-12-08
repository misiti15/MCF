Educational only — not financial advice

# OV-03 "Picker + gate together" — FAIL (research only; the Compass gate is a guardrail category, analysis of the frozen owner-approved shadow only)

**Question.** Pick the top 5 / top 10 each Monday from earlier trades only (`primary_candidates._wf_proven`), stand aside
when the frozen Compass gate blocks the trade: does a $100k account make money? Pre-registered: PREREG.md (commit 0d948fb6fa).
**Configs: 3** (every / top 10 / top 5, each ungated vs gated). Risk 0.5 / 1 / 2 % is a sensitivity.
**Engine / source:** Live paper trades, non-Graveyard journals, LR8 R after costs, identical signals once, through the
unchanged `_sim_book` ($100k, 1R = risk % of start-of-day balance, 4x buying power, compounding; each window starts at $100k).
Gate tags reproduced from days.csv + `shadow.beta_sign`: 100% agreement with forward.csv on 15,157 trades.
Locked block not touched (live data only).

## FWD 2026-11-20..12-07 (10 sessions, 11-27 half day excluded) — headline, $100k at 1 %
| book | ungated $ / max DD / green | gated $ / max DD / green | R/trade ungated → gated | gated day t | gated avg R w/o best / top 2 days | gate gain R (day t, best-day share) |
|---|---|---|---|---|---|---|
| every setup | 75,448 / −24.6% / 1 of 10 | 89,963 / −19.0% / 3 | −0.188 → −0.140 | −0.63 | −0.240 / −0.315 | +787 (2.25, 43%) |
| top 10 | 70,254 / −37.4% / 3 | 80,971 / −31.3% / 5 | −0.301 → −0.297 | −0.98 | −0.342 / −0.395 | +88 (1.61, 64% `1 day`) |
| top 5 (8 / 7 sessions traded) | 84,495 / −23.1% / 3 | 87,781 / −20.5% / 2 | −0.545 → **−0.758** | −1.09 | −0.837 / −0.837 | +71 (1.25, 80% `1 day`) |
0.5 % / 2 %: top 10 gated 85,716 / 71,707; top 5 gated 88,087 / 88,739 (ungated 89,896 at 2 % — the gate is worse there).

**Baselines.** Mirror gate (block the trades ON the Compass side instead): every +551R, top 10 +136R, top 5 +146R —
the mirror saves *more* than the real gate in both picked books. Random-side null (same flip times, coin-flip side per
session, 1,000 draws): the real gain ranks at the 70th / 39th / 24th percentile (every / top 10 / top 5); p95 = 1,391 / 170 / 161R.
Per session, blocked minus kept avg R: −0.192 (day t −1.01) every, −0.074 (−0.28) top 10, +0.071 (+0.13) top 5.
So on these 10 sessions most of the "saving" is trading less of a losing book, not picking the wrong side.

## SEEN 2026-11-06..11-19 (backfill, seen before the freeze, reported only)
Top 10 at 1 %: 96,769 ungated → 86,668 gated; top 5: 105,781 → 101,180. Gate gain +18.7 / +15.9R, day t 0.34 / 0.30,
best day > 100 %. Every setup: 105,491 → 100,765.

## Plain English
Standing aside does not rescue the picked books. Over the 10 forward sessions, the Monday top 10 and top 5 lose money
both with and without the gate. In the top 5 the trades the gate let through were worse than the ones it stopped. The
whole-arena gate number (+787R, as in the shadow's own tally) is real but comes mostly from cutting trades in a losing
book: a gate pointing the other way would have saved 551R.

## Caveats / rule changes in the window
10 sessions only (the frozen shadow scores at 15; this is NOT that score). Rule changes: 11-23 BRAKE-BURST and ST7 out of
Primary; 12-02 ARENA (Primary → Testing H, −2R per-setup stop everywhere, Epoch 4); 12-03 HALT-SCALE-1202 (LATCH-OPEN).
SEEN: 11-12 LR3/LR8, 11-17 TSZ1, 11-19 Epoch 1. Compass marks on 11-16/17/19/23/24/25/30/12-01 are mostly recomputed
from day packs per RULE.md (recorded rows win). No marks exist before 11-06, so no further extension. The sim frees
buying power when trades are blocked (second-order effect the frozen R tally leaves out).

## Next step
No build, no switch. Let the frozen shadow reach its own 15-session score unchanged. The picker is the weak link: the
picked books lose before any gate, so picker research pays more than gate research.

Files: ov03.py, ov03_raw.json (per-session gains, members per week, per-setup R), results.json.
