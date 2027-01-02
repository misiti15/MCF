Educational only — not financial advice

# GW2 / pmshorts — the afternoon short book as one bet: can entry-time information shrink red afternoons?

**Verdict: FAIL** (all 4 families; 10 configurations; pre-registered in PREREG.md before scoring).
Sources: **Live** (A–H journals run 1, heads of 2027-01-01, LR8 costs via `with_cost_r`) and a **2-year SPY bar
study** (SIP 1-min, 2023-01-03..2024-10-31 and 2025-03-03..2026-11-30; locked block not read; this is NOT a 2-year
backtest of the setups — none is stored locally and disk is 5 GB, so that source was not run). Rules in effect in
the window: ARENA from 12-02 (1R = 0.125% equity, −2R per-setup stop), HALT-SCALE-1202 (12-03), ROT-B8 / ACCEL-K12 /
GY-MOVE-1228 (12-28), GEN seat fills 12-28..12-30, EXT-SL-1229 (12-30). Removals are SIMULATED (a removed lot's R is
dropped; no knock-on slot / latch effects).

## The book (Live, A–H shorts entered >= 13:00 ET, 12-02..12-31)
1,770 lots / 20 sessions, −46.8R, avg −0.026, w/o best day −0.068, w/o top 2 days −0.119, day t 0.05 (best-day
share n/a, total < 0). Per-session avg R vs SPY 13:00→close: corr **−0.59** (reproduces REVIEW.md). Train half
(12-02..12-15) +173.8R (w/o best day +12.3R per session); test half (12-16..12-31) −220.6R (w/o best day −25.3R per session).

## Results (Live; full tables results_live.json)
| Family (train winner) | Test-half ΔR | Train-half ΔR | All 20 sessions ΔR | Same-day removed − kept avg R (day t) |
|---|---|---|---|---|
| (a) washed-out tape (k 0.75, f 0.40) | 0 (never fires) | 0 | 0 | n/a |
| (a) best-looking cfg k 0.5 f 0.25 (not winner) | +76.9 (all on 12-31) | −78.8 | −1.9 | +0.140 (2.68) |
| (b) name stretched below VWAP (k 0.5) | +0.4 (2 lots) | +0.5 | +1.0 | −0.365 (−0.77, 5 days) |
| (c) crowded account short side (n 10) | +50.1 | −58.9 | −8.8 | +0.080 (1.18) |
| (d) SPY up >= 0.20% last 30 min | +19.7 | −89.9 | −70.1 | +0.158 (1.14) |

- Every family's "saving" flips sign between halves: it removes WINNERS on the good afternoons (12-04..12-15) and
  losers on the bad ones (mostly 12-31). Without 12-31 the (a) configs remove nothing in the test half.
- The key diagnostic: on the same day, the lots each filter would remove did **better** than the lots it keeps
  (+0.08 to +0.19R, day t up to 2.7 for a/c/d). The features carry no information about which afternoon shorts are
  bad; they only pick which DAYS to be out — i.e. they are day-type switches in disguise.
- Winners on the test half met pass items 1–5 for (c) n10 and (d) x0.20, but over all 20 sessions per-setup effect
  is negative: (c) n10 improves 6 setups (+32.6R) and worsens 14 (−41.3R); (d) x0.20 improves 6 (+13.8R) and worsens
  23 (−83.6R; e.g. GEN-261019-10 −18.0R, GEN-261022-05 −16.1R). Kept book avg R w/o best day falls from −0.068 to
  −0.077 (c) and −0.104 (d). Book green days: 5 → 4 (c), 5 → 5 (d) over 20 sessions.
- (b) k 1.0 never fires: no afternoon short was entered > 1 daily ATR below VWAP (max 0.66). Too rare to matter.

## 2-year SPY bar study (pass item 6 for (a), (d); results_spy2y.json)
At 13:00–14:55 minutes (every 5 min) where the state holds, SPY's return to the close vs the same clock minute on
all days: minute-weighted excess −2.2..+2.4 bp, clustered |t| <= 0.74 on the full sample (<= 1.06 in either period);
day-weighted it is NEGATIVE (−5.6..−10.0 bp, t −1.8..−4.6: a brief pop usually fades, which is *good* for shorts).
No tape state tested forecasts the rest-of-afternoon SPY move. FAIL.

## Prior results this agrees with
Explorer B12 (signal pile-ups pointed the RIGHT way for the next hour, 2021-24 — crowding is not a contrarian
signal), B16 (stretched-below-VWAP bounce did not repeat 2025-26), B5/B79 (afternoon reversals unstable), STOP2(1)
W7-NOCAP, STOP2(2) W4-NOFILTER, PROT-28, and REVIEW.md ("close shorts at 15:00" ~ −156R).

## Guardrails
(a), (d) = market-state gate on one side / window (rule 26 day-type switch, PROT-28, gates on proven setups).
(b) = live condition filter from a short sample (STOP2(2)). (c) = cross-setup entry cap (STOP2(1), PROT-23).
None is proposed. No earlier exits were tested (STOP2(3)).

## What this means (plain words)
The afternoon short book is one bet on where the market goes after lunch, and nothing we know at the entry minute
(tape washed out, tape turning up, name already stretched, lots of shorts already on) tells us that direction. The
only levers that would shrink red afternoons are size-of-the-bet levers — how much of the book is short after 13:00
— which are sizing tilts / cross-setup caps (guardrails; owner must ask). Green-day impact: none shown.

Configs tried: 10 (4 + 2 + 2 + 2) Live; 6 on the 2-year SPY bar study. Scripts: load_live.py, fetch.py,
features.py, score.py, paired.py, persetup.py, spy2y.py.
