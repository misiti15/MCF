# COMPASS2-1216 (Compass 2.0): pre-registration

**Educational only — not financial advice.** Research only: no config, setup, exit, assignment, ledger-rule or trading
change, no orders (Alpaca market-data GETs only, keys from env, never printed). Owner 2026-12-16 ~17:00 ET: "Yes, run
Compass 2.0 tonight", given after the conflict flag (rule 26 lists day-type on/off switches as a guardrail item; STOP2(2)
bans live per-setup filters built from short samples). So nothing here is switched on; every on/off result is a candidate
for a later frozen journal-only shadow, then a testing-arena field test only with the owner's yes.

Written and pushed **before any variant was scored**. Only the current W60 was measured so far (diagnosis, below).

## Data (engine labels, docs/GLOSSARY.md)
- **2-year history bars** (Alpaca SIP GET, raw): SPY / QQQ / IWM 1-minute; the 200 Hunch names + 11 SPDR sectors
  15-minute (the close of the 15-min bar that starts at T-15 is the last 1-minute close before T, so breadth_open at a
  15-min mark equals the live value). 2024-09-03..2024-10-31 and 2025-03-03..2026-12-16; **the locked block
  2024-11-01..2025-02-28 is never requested** (asserted). Half days dropped (COMPASS-HALF). 495 sessions.
- W60 recomputed with a vectorised copy of `mcf.report.compass_live.compute`. **Parity (parity.csv): 600 / 600 recorded
  live W60 marks match (24 recorded sessions 11-06..12-16), 299 / 300 marks match `compute()` itself on 12 seeded random
  days** (the one miss: 2024-10-18 10:30).
- **Live** trades: the 10 account journals (run kind paper; what-if / shadow out), R after costs on one LR8 basis
  (`mcf.costs.with_cost_r`, rule 32). Gate effect: `research/forward/compass_gate/forward.csv` (frozen gate's own rows).

## Split (time, fixed now)
- **CHOOSE** = earlier 60%: 297 sessions 2024-09-03..2026-03-05. **SCORE** = later 40%: 198 sessions
  2026-03-06..2026-12-16 (contains the **LIVE era** 2026-10-06..12-16, 51 sessions, also shown alone).
- Honest caveat: SCORE overlaps COMPASS-LEARN's VALID / FWD / LIVE (research/compass_learn/NOTES.md, 205 configs), and this
  study's W60 diagnosis read both halves (W60 only, no variant). SCORE is therefore "not used to choose", not "never seen".

## Diagnosis already done (W60 only; diag.json, diag_days.csv, diag_turns.csv, diag_by_mark.csv)
Truth = sign of SPY's return from the decision mark T to the 15:59 close (direction anchor, owner 2026-11-14).
- First confirmed W60 reading (median 10:00) had the right sign for the rest of the day on **52.6%** of 485 days
  (CHOOSE 54.9%, SCORE 49.0%, LIVE 43.1% of 51). The 10:00 confirmed reading: 54.7% (CHOOSE 57.9, SCORE 49.5, LIVE 46.2%).
  Always-long from 10:00: 52.1%. Mark level (10:00..15:30, confirmed marks): 49.2% right, coverage 62%; signed SPY move
  captured +1.28 bp per mark (always-long −0.57 bp).
- **Early-reversal days** (09:30-09:50 move opposite to the 09:50→close move, |09:50→close| >= 0.30%): 124 of 495 (25%).
  First reading right only **38.3%**; the 10:00 confirmed reading right **23.6%** (SCORE 8.7%, LIVE 0 of the confirmed).
- **Turns** (session low / high after 09:50 hit while the gate side pointed that way, then >= 0.40% back by the close,
  extreme before 14:30): 131; the W60 flipped on only **51 (39%)**, median **149 min** after the extreme, 1 within 60 min;
  median share of the move left at the flip **8%**.
- Miss cuts (9 looked at, first-reading hit): |gap| terciles 57.8 / 46.0 / 53.4%; |prior-day return| 56.2 / 53.1 / 48.4%;
  09:30-09:50 range 53.7 / 54.0 / 50.0%; 20-day realised vol 57.6 / 50.6 / 50.6%; |SPY from open at confirm| 50.6 / 55.3 /
  51.9%; confirm with / against the gap 55.1 / 50.4%; with / against the prior day 51.0 / 54.3%; breadth-vs-SPY divergence at
  confirm 3 days only (the 4-vote bar excludes it); confirm time 10:00 54.7%, 10:15-11:00 54.4%, 11:15-12:00 **40.9%**,
  after 12:00 50.0%. Read: misses cluster on early-reversal days, high-vol / big-prior-move days and late (11:15-12:00)
  confirmations; none of these is strong enough to be a filter on its own.

## The three variants (c2_lib.py, frozen in this commit; each computable live at its mark, no look-ahead)
All read the same 15-min marks as the live card; p950 = last 1-min SPY close before 09:50; er_hi / er_lo = 09:30-09:49
high / low (known at 09:50).
1. **V1-ANCHOR950** — W60's five votes and thresholds, but the SPY move, SPY/QQQ/IWM agreement and 60-min persistence
   are measured from each index's 09:50 price, not the 09:30 open (VWAP and breadth votes unchanged); no reading before
   10:00. *Mechanism:* every entry happens after 09:50; the from-open sign carries the 09:30-09:50 swing, which reverses on
   25% of days and is where W60 is wrong 62-76% of the time; anchoring to 09:50 reads the trend entries actually face.
2. **V2-ERFLIP** — W60, plus one fast-flip override: once the variant's gate side is s, a mark (>= 10:00) where SPY is
   outside the 09:30-09:50 range on the other side AND on that side of its VWAP reads confirmed on the other side at
   once. *Mechanism:* a break of the early range plus a VWAP cross against the reading means the morning side has failed
   (its holders are trapped and exit), so W60's 60-min persistence gives away the move (median flip 149 min late, 8% left).
3. **V3-BREADTHLED** — W60, plus a breadth-led confirm at marks >= 10:00: breadth_open >= 0.60 AND SPY above VWAP AND
   above its 09:50 price → UP-confirmed (mirror <= 0.40 → DOWN-confirmed), no persistence. *Mechanism:* a move carried by
   most of the 200 names (not a few mega-caps) is harder to reverse, so it can be confirmed without waiting 60 min.

**Configurations: 3 variants + the W60 baseline; plus 9 diagnosis cuts and 4 W60 summary measures looked at = 16 counted
for this study.** Prior lineage: COMPASS-LEARN 205, REGSW 99 (+ ECG1 / GATE1 / DAYTYPE / REGSTEER / UPDAY families).

## Scoring (fixed now)
- **Primary metric (R-free):** per day, the mean over marks 10:00..15:30 of s·ret(T→close) in bp, s = +1 / −1 when the
  reading is confirmed UP / DOWN, else 0 ("signed SPY bp captured"). Δ = variant − W60 per day; day-clustered t of Δ.
- **Choice on CHOOSE:** the variant with the largest mean Δ; it is eligible only if Δ > 0. If none is eligible, all three
  are still scored on SCORE and reported, and the answer is "no variant chosen".
- **Out-of-sample pass ("beats W60 out of sample"), SCORE, scored once:** the chosen variant has (1) mean Δ > 0 with
  day-clustered t >= 2.0; (2) confirmed-mark hit rate >= W60's; (3) best-day share of the summed Δ < 50% and mean Δ
  without the top 2 days > 0. All 3 variants are reported on SCORE either way.
- **Secondary (reported, both halves + LIVE):** mark hit rate and coverage, first-confirm hit, 10:00 hit, early-reversal-day
  hit, turn lag and share of the move left, flips per day (whipsaw), median first-confirm time.
- **Gate effect on the live forward record (SEEN data, never a pass):** forward.csv rows 2026-11-20..2026-12-16, all
  accounts, half days out, RULE.md section 3 logic (first confirmed reading sets the side, opposite confirmed reading flips
  it, effective T + 2 min, blocked = exposure against the side, neutral never blocked), each variant as the reading
  (W60 recomputed = the frozen gate). Reported: blocked R, gated vs ungated (all, Testing H = Primary key), per-session
  blocked R, session t, best-day share, avg blocked R w/o best day and w/o top 2 days, families and setups better / worse.

## Per-setup direction tags (research only, no switch)
- Setups: traded Live in a non-Graveyard account in the last 10 sessions (12-02..12-16) AND >= 15 active days
  (docs/live/arena_reps.json). Record: all their Live trades in non-Graveyard accounts 10-06..12-16, LR8 basis.
- For each trade, the W60 gate side at entry (decision-time only: marks + 2 min, RULE.md section 3): UP / DOWN / none.
  avgR and total R by side, trades and active days per side, day-clustered t, best-day share, avg w/o best day / top 2.
- **Tag:** long-market if avgR(UP) − avgR(DOWN) >= +0.05R; short-market if <= −0.05R; else neutral (both sides need
  >= 5 trades, else "too few"). Descriptor beside it: correlation of the setup's daily R with SPY's 09:50→close return
  (hindsight, labelled as such, never a switch input).
- **Usable for a live switch** only if both the UP and the DOWN half have >= 15 active days AND >= 60 trades (STOP2(2));
  every other tag is marked NOT usable.
- Time of day: share of R by entry bucket (<= 10:30, 10:30-12:00, 12:00-14:00, >= 14:00), coarse only; the per-setup
  time-of-day study scheduled tonight ("Time-of-day + let-it-ride study") owns that question.
- 2-year backtest leg: only where a per-trade 2-year backtest list exists on disk (if none, reported as not done).
- **Named on/off cases (coordinator, consultant check-in):** GEN-261023-07 (Testing G) and GEN-261020-09 (Testing D):
  "off when the decision-time gate side opposes the setup's exposure" — R kept vs R removed, better / worse days, best-day
  share, day t; W60 and each variant. Compass read available at decision time only (10:00 and later flips), never the close.
- Book balance (descriptive): Live entries' net market exposure (long-market − short-market lots) by W60 gate side and the
  R of each side, all non-Graveyard accounts.

Educational only — not financial advice.
