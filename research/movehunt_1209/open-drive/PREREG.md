# Move Hunt swarm - OPENING DRIVE AND EARLY RANGE family: pre-registration

*Educational only - not financial advice.* Written 2026-12-10 BEFORE any of the rules below was scored. Engine for every
money number: **2-year screen** (E2 lab frames, 5-min bars, mcf.research.gates.lab_trades - entry at the decision-bar
close, lab exits precomputed in the frames, flat 15:55, LR8-basis production costs with the time-of-day entry multiplier,
one trade per symbol-day). No new simulator (ENG1-A). Locked block 2024-11-01..2025-02-28 never read (lib.months()).
Splits fixed by the pack: FIT (149 sessions), VALIDATE (294, never used to choose), LIVE_OOS (23, 11-02..12-03) +
Live moves catalogue 10-29..12-03 (research/bdi/moves/moves.csv via pack live_capture.csv, primary_set) as extra OOS.

## Prior work checked (no re-test without a new mechanism)
- Plain ORBs are dead in this engine: orb5 (-0.33R), R01-orb30 (128 configs, 0/64 short > 0; longs win only on up
  sessions, shorts only on down sessions = market beta), reddit-1030 ORB+FVG F1-F6 (0/141 pass), CWT06 gapper ORB
  (32 configs, regime only), live orb20_a (thin, -0.040R holdout), beg-1120 ORB15 (trigger ~ random).
  **New mechanism here:** (1) the ORB is run ONLY on names already selected as probable big movers by the
  09:30-09:50 range expansion (or_range_atr, FIT lift 3.9x, the pack's #2 precursor) - prior ORBs ran on ~450 names/day;
  (2) the direction is taken from the tape KNOWN AT THE ENTRY BAR (SPY from its open at that bar, R01's documented
  failure mode) plus the name's own sector-relative strength at 09:50.
- Failed-break reversals of the OR = the CWT14-failbrk family. GUARDRAIL (rule 26: "new CWT12/CWT14 variants" -> ask
  first; ~60 backlog entries, top5_1014..1027). **Not built here**; flagged to the caller instead.
- mh-1030-open-pdh-pop-fade (opening fades fail: "opening moves follow the day's direction") -> no fade setup here.
- Smoke test (pack config #1): earnings 09:50 fromOpen > 1 long fails (FIT -0.127 / VAL -0.099). Setup D below
  differs: gap-direction OR BREAK after 09:50 (gap held, range extending), both sides, with the tape gate.

## Common to all four setups
- Universe: pack `liquid` (adv20 >= $95M, price >= $5, ATR >= 1% of price) and `tradable` (outside earnings +-4 days,
  not leveraged/inverse) unless a setup says otherwise. Shorts: `short_ok` only (harness rule; ETB not point-in-time).
- OR = the 09:30-09:50 range: OR_high = close_0950 + dist_hod_atr_0950 * atr_d, OR_low = close_0950 - dist_lod_atr_0950 * atr_d.
- Entry: the decision-bar close (bar-close HHMM >= 09:50). One trade per symbol-day per setup-side.
- Stop/target: lab geometry in R = 0.25 x daily ATR: t1s1 (+1R / -1R), t05s1 (+0.5R / -1R), t1s05 (+1R / -0.5R);
  otherwise flat 15:55 (time stop) - the only exits this engine has. (Wider "ride the move" exits need the bench
  engines / 1-minute cache, absent in this container - gap 6 of the pack.)
- Max entries per day: 20 per setup-side (earliest bar first, ties by larger or_range_atr). Uncapped n also reported.
- Every number: n, sessions, avg R, avg R w/o best day, best-day share, avg R w/o top-2 days, day-clustered t; the
  RANDOM baseline (same symbol-days, random bar in the setup's window, same side/geometry/costs, harness method).

## Setup OD-A "WIDE-OR BREAK WITH THE TAPE" (both sides)
Mechanism: a 09:30-09:50 range of >= 0.6-0.76 daily ATR means price discovery is already abnormal (news, flows) - these
names are 3-4x more likely to be among the day's top-25 movers. Which way is the open question; the opening range is
the first agreed value area, and the first 5-min close outside it after 09:50, in the same direction as the market's
move at that moment and the name's own sector-relative strength, marks the side that is winning the discovery.
Prior ORBs failed because they bought breaks on every name in any tape; this one needs a mover AND an aligned tape.
- Day gate (09:50): or_range_atr >= G; long: rel_sector_fo > 0; short: rel_sector_fo < 0.
- Trigger (bar 09:55..E): long close > OR_high and close above VWAP (vwapDistPct > 0) and SPY up from its open at that
  bar (spy_fo > 0). Short mirror: close < OR_low, vwapDistPct < 0, spy_fo < 0.
- Grid: side {long, short} x G {0.6, 0.76} x E {10:30, 11:30} x geom {t1s1, t05s1, t1s05} = **24 configs**.

## Setup OD-B "DRIVE HELD INTO 09:50" (both sides)
Mechanism: an opening drive that is still pinned at its extreme when the system is first allowed in (09:50-10:00),
above VWAP, with the 09:45-09:50 bar still on heavy volume, has had no pullback for 20 minutes: the buyers (sellers)
driving it are not finished. Sector-relative strength says the drive is about the name (news/flows), not sector beta.
- Gate/trigger (bar 09:50..10:00): long fromOpen >= F and dist_hod_atr <= 0.15 (at the high) and vwapDistPct > 0 and
  volumeRatio >= 1.5 and or_range_atr >= 0.5; optional rel_sector_fo >= 0.5 (S). Short mirror (fromOpen <= -F,
  dist_lod_atr <= 0.15, vwapDistPct < 0, rel_sector_fo <= -0.5).
- Grid: side x F {1.0%, 2.0%} x S {on, off} x geom {t1s1, t05s1, t1s05} = **24 configs**.

## Setup OD-C "SECOND LEG" (both sides)
Mechanism: after an idiosyncratic opening drive, the first pullback toward VWAP is where late buyers who missed the
drive step in; if the pullback holds above VWAP and the next bar takes out the prior bar's high, the second leg starts.
- Day gate (09:50): long fromOpen_0950 >= 1.0% and or_range_atr >= 0.5 and rel_sector_fo > 0. Short mirror.
- Trigger (bar 10:00..E): pullback state P on the PRIOR bar - P1 "near VWAP": 0 < vwapDistPct_prev <= 0.4%;
  P2 "deep": dist_hod_atr_prev >= 0.5 - AND this bar closes above the prior bar's high and above VWAP. Short mirror
  (vwapDistPct_prev in [-0.4, 0) / dist_lod_atr_prev >= 0.5, close below prior bar's low and below VWAP).
- Grid: side x P {P1, P2} x E {11:30, 13:00} x geom {t1s1, t05s1, t1s05} = **24 configs**.

## Setup OD-D "GAP HELD, RANGE BREAK" incl. earnings (EARN-GO lane test, both sides)
Mechanism: a big gap that has NOT started filling by 09:50 (fromOpen in the gap direction, close in the gap-side half
of the OR) means the overnight information (earnings, guidance, news) is still being priced in; the break of the OR in
the gap direction after 09:50 is the continuation. Earnings event days are the strongest big-move precursor (12x);
the live system misses them (454 of 1,350 live misses are earnings blackout). This setup measures what a gap-held
continuation would add if C3-EARN / EARN-GO allowed those names.
- Gate (09:50): |gap| >= 2.5%, fromOpen_0950 >= +0.3% in the gap direction, or_pos >= 0.5 (long) / <= 0.5 (short);
  not leveraged/inverse. Trigger (bar 09:55..10:30): close beyond the OR extreme in the gap direction, VWAP aligned.
- Universe U {earn_event days only; all gappers incl. earnings (liquid, non-LETF); tradable gappers (no earnings window)}.
- Grid: side x U (3) x geom {t1s1, t05s1, t1s05} = **18 configs**.

Total configurations: 24 + 24 + 24 + 18 = **90** (counted whether reported as finalist or not).

## Selection (FIT only) and pass bar (fixed now)
- **Finalist per setup-side** = the config with the best FIT avg R among configs with FIT n >= 100 (ties: higher FIT day t).
  VALIDATE is then read once for that finalist. All 90 configs are reported in configs.csv.
- (a) **Selection precision**: share of fired symbol-days that are top-25 h90 movers on the rule's side (pack labels);
  pass = FIT precision >= 2.0x the FIT base rate (3.18%) and VALIDATE >= 1.5x its base rate (2.64%).
  **Capture**: share of each session's top-25 h90 right-side moves (big_moves, rank <= 25) whose symbol-day the setup
  enters on the right side BEFORE the move's extreme bar; reported per split, also for the pooled 4 setups.
- (b) **Money vs top-10 standard (PLAN.md)**, with FIT standing in for "T1 fit" and VALIDATE for "T1 check"; T2
  (cache_fresh) is not in this container -> Tier A can at most be "MET on T1 legs, T2 unscored":
  Tier A legs: FIT+VALIDATE combined avg R >= -0.0383, VALIDATE avg R >= -0.0464, VALIDATE w/o best day >= -0.0781,
  combined w/o best day >= -0.0674, VALIDATE n >= 20.
  REALLY BAD: combined avg R <= -0.05 with day t <= -2.0, OR avg R < -0.03 on both FIT and VALIDATE.
  DEBATABLE: neither.
- (c) **vs random**: the finalist must beat its RANDOM baseline by >= 0.03R on FIT and on VALIDATE (beg-1120 bar).
- (d) **Live**: LIVE_OOS split (screen engine on live dates) + Live-catalogue capture raise (moves.csv primary_set,
  10-29..12-03): live moves not caught live that the setup would have entered right side before the extreme.
- A setup PASSES only if (a), (b) Tier A legs and (c) all hold. Multiple-testing note: 90 configs; t_required
  sqrt(2 ln 90) = 3.0 for any significance claim.

## ADDENDUM 1 (written 2026-12-10 AFTER the 90 configs were scored, BEFORE these 6 were run; post-hoc, labelled as such)
Observation from the 90: in OD-D the RANDOM bar on the same symbol-days beats the OR-break trigger (short earn FIT
+0.087 vs +0.017), i.e. the value sits in the 09:50 day gate (earnings gap held), not in the break trigger.
OD-D2 "GAP HELD - ENTER AT 09:55, NO TRIGGER": same gate as OD-D but measured on the 09:55 bar by the pack harness
score_rule.py (gap <= -2.5 [>= 2.5 long], fromOpen at 09:55 <= -0.3 [>= 0.3], or_pos <= 0.5 [>= 0.5], not LETF, liquid),
entry at the 09:55 close, window 09:55-10:30 for the RANDOM baseline. Configs (count towards OD-D: 18 + 6 = 24):
short earn {t1s1, t1s05, t05s1}; short allgap t1s05; long earn t1s05; long allgap t1s05.
Same pass bar as the main pre-registration; because it is post-hoc it can at most be called DEBATABLE / a lead for
forward tracking, never Tier A, whatever it scores. Total configurations: 96.
