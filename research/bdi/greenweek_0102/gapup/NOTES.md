Educational only — not financial advice.

# GW9 gapup — C3-MECH 1: Move Hunt on SPY gap-up sessions (queue `mech-gapup-movehunt`) — verdict FAIL (2 of 2 candidates), descriptive part complete

BDI green-week wave, 2027-01-02. Research only; nothing changed. Pre-registration PREREG.md pushed in ac2fdc8552 before
any VALID / LATE scoring. Configurations: **2 scored** (GUF1, GUP1) + **288 TRAIN cells scanned** to form them; lineage of
gap-up day-type setups now 16 (GUD1 1, IGR1 8, reddit-1105 4, GUX-1202 1, these 2), bar t 2.36 (3.38 with the scan).
Sources are labelled per number. SPY gap-up = SPY open ≥ +0.30% above the prior close.
Rule changes inside the Live window (10-29..12-31): LR8 cost booking from 11-12; Epoch 1 from 11-19; ARENA one rulebook
(1R = 0.125%, −2R per-setup stop everywhere) from 12-02 — the Live capture R mixes those eras (split shown below).

## Plain-language summary
1. **Gap-up days are not "big-move" days and not "up" days.** 2-year history bars (466 open sessions, 131 gap-up, ~880
   liquid names a day): the top-25 movers after 09:50 travel 1.12 ATR (long) / 1.19 ATR (short) on gap-up sessions — the
   same as flat (1.13 / 1.21) and gap-down sessions (1.16 / 1.15). After a gap-up SPY drifts +0.04% from 09:50 to 15:00
   (60% up) vs −0.00% (52%) on other sessions.
2. **What was known at the decision bar:** 69% of the long movers on gap-up sessions had gapped UP with the index, but
   only 40% were above their own open and 31% above VWAP when the move started — they dipped first. The short movers
   mirror it: 68% had also gapped up, 57% were still above their open. So on a gap-up day both lists come mostly from
   the same pool (names that gapped with the index); the first 20 minutes do not tell the side (same 40–44% / 31–35%
   on every day type — consistent with movehunt_1127: "who moves is visible, which way is a coin flip"). Half the moves
   start by 10:00, 13% after 12:00.
3. **A random entry at 09:50 on a gap-up day (2-year screen, t1s1, costs in):** long −0.072R (day t −2.5), short −0.115R
   (day t −4.0); flat sessions long −0.116R, short −0.082R. The gap-up open shifts the tide by only ~+0.04R toward longs /
   −0.03R against shorts: real (it is why a short-heavy book earns less there) but smaller than costs.
4. **Live book on Live gap-up sessions** (Move Hunt catalogue 10-29..12-31, 14 gap-up / 14 gap-down / 14 flat): it catches
   the same share of movers as on other days — **5.3% of all movers (37 of 700), 8.8% of tradable ones (60 of 682)** vs
   5.6–6.1% / 8.4–9.7% — but **earns less per catch and pays more on the wrong side**: +18.3R captured in 14 sessions
   (+1.3R a session; flat +2.4R, gap-down +3.3R), wrong-side lots on catalogue movers −78R (all) / −137R (tradable).
   By mover side: names that FELL — 5.4% caught, shorts captured +6.2R, while the book's LONG lots on those names lost
   −51R; names that ROSE — 5.1% caught, +12.1R, short lots on them −27R. Before ARENA (9 sessions) 4.7% / +7.6R; from 12-02 (5 sessions)
   6.4% / +10.7R. Catchers before 12-03 (setup names stored only then): GEN shorts 9 moves +2.2R, CWT14 6 moves +1.1R,
   GEN longs 2 (+1.4R), LD / NS1 / LIQ longs 5 (+1.6R); the most frequent was
   `GEN-261023-03-RSI5le13-VWAPatrlem0p34-OPEN-BRvwgt0p6-holdtr-short` (4 moves on 3 sessions, +2.0R). Misses: no setup
   signalled 242, earnings blackout 172, traded outside the move 122, wrong side only 88, skipped 39.
5. **Neither pre-registered gap-up setup makes money.** Both FAIL (table below). The gap-up day does carry a small part
   of the fade effect (GUF1 − control +0.084R on VALID, like GUX-1202's +0.055R) — three studies now agree the day type
   moves results by 5–8 hundredths of an R, never enough to clear costs.

## Candidates — E2 2-year screen (lab frames t1s1, production + time-of-day costs, one trade per symbol-day)
| Setup | Split | n | Sessions | Avg R | w/o best day | Best-day share | Day t | w/o top 2 days | Gross | at 6.5 bp | vs random same-bar (paired day t) | Control avg R |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| GUF1 big-gapper fade short | TRAIN | 1,050 | 58 | +0.231 | +0.100 | 64% `1 day` | +0.57 | +0.021 | +0.288 | +0.236 | +0.145 (1.91) | −0.163 |
| GUF1 | **VALID** | 1,520 | 58 | **−0.037** | −0.146 | n/a (total < 0) | −0.59 | −0.182 | +0.018 | −0.029 | +0.006 (0.49) | −0.121 |
| GUF1 | LATE | 444 | 13 | −0.056 | −0.188 | n/a | −1.03 | −0.230 | +0.001 | −0.041 | +0.062 (−0.39) | −0.047 |
| GUF1 easy-to-borrow (snapshot) | VALID | 1,342 | 58 | −0.029 | −0.152 | n/a | −0.24 | −0.192 | +0.026 | −0.024 | +0.007 (0.67) | — |
| GUP1 shallow-pullback long | TRAIN | 6,492 | 60 | −0.063 | −0.082 | n/a | −1.04 | −0.103 | +0.032 | −0.068 | −0.002 (0.24) | −0.105 |
| GUP1 | **VALID** | 6,638 | 58 | **−0.111** | −0.132 | n/a | −2.71 | −0.147 | −0.026 | −0.118 | −0.022 (−1.50) | −0.104 |
| GUP1 | LATE | 1,446 | 13 | +0.069 | +0.010 | 87% `1 day` | +0.44 | −0.053 | +0.149 | +0.061 | +0.094 (2.24) | −0.222 |

- **GUF1 FAIL:** VALID negative after costs, before-cost edge +0.018R; without its best session (2026-04-08, +140.8R on
  172 trades) −0.146R. Passed only: TRAIN > 0, rule − control ≥ +0.03R, ≥ 30 sessions. TRAIN's +0.231R was 64% one day —
  the warning written in the pre-registration held.
- **GUP1 FAIL:** negative on TRAIN and VALID, worse than random same-bar longs, no better than the same rule on other
  sessions (−0.007R). The 13-session LATE positive is 87% one day.
- Not near-misses: no arena suggestion, no proposal.

## Capture rate on SPY gap-up sessions (all / tradable-only)
| Book | Source | Sessions | All movers | Tradable only | R captured | Wrong side | All trades of that book |
|---|---|---|---|---|---|---|---|
| Live book (all accounts) | Live | 14 (10-29..12-31) | 5.3% (37/700) | 8.8% (60/682) | +18.3R / +19.0R | −78R / −137R | — |
| Live book, same 9 sessions as the candidates | Live | 9 (11-02..12-01) | 4.7% (21/450) | 9.8% (44/450) | +7.6R / +8.2R | −44R / −103R | — |
| GUF1 + GUP1 | E2 screen on Live-catalogue sessions | 9 | 0.9% (4/450) | 1.8% (8/450) | +1.8R / +7.6R | −32R / −34R | +147R on 1,269 (LATE, 1-day record) |
| GUF1 | E2 screen, 2-year catalogue VALID | 58 | 2.3% (67/2,900) | n/a (no blackout calendar) | +26.0R | −36.6R | −55.9R on 1,520 |
| GUP1 | E2 screen, 2-year catalogue VALID | 58 | 2.3% (67/2,900) | n/a | +38.8R | −58.0R | −736.6R on 6,638 |
| GUF1 + GUP1 | E2 screen, 2-year catalogue VALID | 58 | 4.6% (134/2,900) | n/a | +64.8R | −94.6R | −792.5R on 8,158 |

The two catalogues differ (Live: 1-min bars, decision from 09:35, full live universe; 2-year: 5-min frames, decision from
09:50, 1,226-name history universe, window capped at 15:00), so compare within a row group, not across. The candidates
would add ~2–5 points of capture at a net loss: more capture is not more R, the same lesson as movehunt_1209
(5.5% → 14% at a loss).

## What this closes and what is left
- `mech-gapup-movehunt` is now done on both sources (Live 12-02 + this update; 2-year here). Four pre-registered
  gap-up day-type setups have failed (GUD1, GUX-1202, GUF1, GUP1). **Recommendation: stop building setups whose edge is
  "it is a gap-up day"** — the day type is worth ≤ 0.08R. (A day-type switch on existing setups is a guarded category,
  rule 26; prior: P2 "0 of 67 setups positive on gap-up days in both halves", GUD1 −0.042R; not tested here.)
- Optimistic salvage (observations only, not tested, no proposal): (a) the live gap-up shortfall is mostly R per catch and
  wrong-side lots — the largest piece is LONG lots in names that then fell (−51R, against +6R captured by shorts on the
  same movers; short lots in risers −27R): a side problem on names that gapped with the index, not a coverage problem.
  Worth one descriptive follow-up (which long setups buy gap-up-day fallers), no rule change implied;
  (b) 172 of 700 gap-up movers were earnings-blackout names (C3-EARN, already queued); (c) the fade of > 4% gappers is
  positive before costs in all three splits (+0.29 / +0.02 / +0.00R) only because of single sessions — a re-test would
  need the earnings calendar and its own pre-registration, and the B6 big-event-gap FAIL (Kestrel) argues against it.
- Limits: the 2-year universe is the 1,226-name minute history, not ~3,000; lab exits are fixed ±0.25 ATR (they cut
  1-ATR moves short — movehunt_1209); no point-in-time borrow or earnings calendar; frames stop at 2026-12-03 and at the
  15:00 bar.

## Files
PREREG.md (+ .sha256), build.py (catalogue + panel; scratch only), desc.py → desc_train_out.txt (pre-registration
input) and desc_all_out.txt (full description, after scoring), live_mh.py → live_mh_out.txt, score.py → score_out.txt +
trades_gapup.csv.gz, capture.py → capture_out.txt.
