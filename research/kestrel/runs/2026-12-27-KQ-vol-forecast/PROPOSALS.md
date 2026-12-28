Educational only — not financial advice

# KQ-01 Volatility forecast accuracy — PROPOSALS (nothing here is applied)

Run 2026-12-27-22 KQ. Every item is a proposal. No setup, exit, stop, size, config, rule, workflow, account, ledger
or backlog entry was changed by this run. Evidence: NOTES.md in this folder (verdict PASS for the forecast: the
HAR blend beats time-of-day-scaled ATR14 by 22.25% on the error score on 115 locked sessions, gate t 9.3; fair size
after the skeptics 19-21%; 11.1% over "ATR14 + the stock's own hour profile + opening range").

**In plain words (5 lines).**
1. The result is about forecasting how far a stock travels in the next hour. It is not a trading result.
2. Five proposals: one forward re-score (no new configuration), one report-only tool, three study inputs for rows
   already in the Kestrel registry. None needs an owner decision to start; none touches the trading path.
3. One item is deliberately NOT proposed: any change to stops or to 1R. PROT-27's change guard is not met.
4. No setup idea came out of this run, so nothing goes to `research/backlog.jsonl` (no mechanism for a trade).
5. Three housekeeping notes and two stale-wording conflicts are flagged at the end for whoever owns those files.

---

## A. Proposed (research only)

### P1. Frozen forward re-score of the forecasts (registry row KQ-15)
- **What:** score the frozen forecasts ONCE on new sessions from 2026-12-28, after at least 40 sessions: HAR (C24),
  Parkinson 5-minute / 60 minutes (C05), time-scaled ATR14 (B0T) and the harder baseline "ATR14 + own hour profile
  + opening range" (SKC), with the coefficients already in `results/b_coefs_P.json` / `a_coefs_P.json`. Both a
  frozen level and a level from the previous 20 sessions are reported. Also re-run, unchanged, the registered Live
  read-out (fifths of forecast / stop distance, R after LR8 costs, cut inside setups) once ARENA has about 40
  sessions.
- **Why:** the Jul-Dec 2026 holdout is spent. Three things rest on post-hoc reads: the fair size (19-21%), HAR's
  11.1% over the harder baseline, and "Parkinson is as good as HAR on traded names" (+8.3%, t 1.7, not settled).
  The Live read-out had only 14 sessions after 2026-12-02 (+0.007R, t 0.1).
- **Pass bar to pre-register:** the same six conditions as KQ-01, with SKC as the gate baseline. No new
  configuration, no refit.
- **Cost:** about 10 minutes of compute with `code/build_panel.py` and the frozen scripts. Earliest: late February
  2027.

### P2. Report-only helper: "expected next-hour range" (tool, not runtime)
- **What:** one small research function that returns, for a stock and a decision time, the expected next-60-minute
  range three ways: ATR14 x the time-of-day factor, + own hour profile + opening range (SKC), and HAR. For use in
  research tables only (for example "this setup's 1R is 0.6 of the hour it trades in"). Nothing reads it at run
  time; it never sets a stop or a size.
- **Why:** three open registry rows need the same number (KQ-04, KM-08, KH-05), and this run already has a tested,
  frozen version (0 mismatches against raw packs on 720 rows x 28 columns).
- **Where it would live:** next to the other shared research helpers, by a normal PR opened by a run that is
  allowed to open PRs (this run is not). It adds no setting and changes no existing code.
- **Caveat to carry in its docstring:** the level goes stale; re-centre on the previous 20 sessions. Covers names
  that trade in most minutes (a forecast exists for 72% of Live-tier rows).

### P3. Input for KQ-04 (time-of-day volatility normalisation, already open)
- The clock table from the holdout: typical next-hour range = 0.40 / 0.30 / 0.23 / 0.18 / 0.19 x ATR14 at 09:50 /
  10:30 / 11:30 / 13:00 / 14:30 (both bar tiers; Live lots show the same shape: 1.26 x 1R at 09:50-10:29, 0.77 x
  1R at 13:00-14:29).
- One scale per time is worth 22.3% of the forecast error (gate t 18.1) and is 54% of everything this run found.
- Suggested baseline for KQ-04: SKC, so that any trigger normalisation has to beat what is nearly free.
- KQ-04 is about TRIGGERS (does a 10:00 signal mean the same move as a 14:00 one). It is not about stops.

### P4. Input for KM-08 (who-moves ranker) and KH-05 (afternoon movers), already open
- HAR sorts stocks by next-hour range better than ATR14 at every time of day (rank correlation 0.826 vs 0.790,
  better on 115 of 115 days; it carries to the next 120 minutes and to the close: 0.830 / 0.831 vs 0.795 / 0.796).
- "Today so far" is the input with the information (about a fifth of the weight at 09:50, more than half from
  13:00). At 09:50 the opening range already says most of it (HAR only 2.4% better than SKC there, t 1.7), which
  agrees with research/movehunt_1127.
- Suggestion: those rows take SKC and HAR as ready-made baselines rather than rebuild a size score. This serves the
  north star directly (find who moves, beforehand, in numbers). Size only: direction stays unsolved.

### P5. Method note for pooled Live cuts (registry row KQ-16)
- A pooled Live gap of -0.059R (day t -1.9) between "active" and "quiet" pre-entry hours was -0.013R (t -0.5) inside
  setups and 0.000R inside setup x time: tight-stop setups fill the "active" bucket by construction.
- Proposal: a shared helper that reports any pooled Live gap three ways (pooled / inside setup / inside setup x time
  bucket, day-clustered, w/o top 2 days), then one re-read of standing pooled cuts. Report only. A protected item
  would only be re-measured; any disagreement is flagged to the owner, never acted on.

---

## B. Deliberately NOT proposed: any change to stops, 1R, exits or sizing (PROT-27)

- **PROT-27** (docs/PROTECTED.md): "t1s1 default (1R = 0.25 x ATR, symmetric, no scale-out)". Its change guard, in
  full: **"Beat t1s1 on the same signals, per setup, costs in, >= 15 Testing sessions"** (plus owner approval; the
  ledger entry would carry `protected_ids`, `guard_evidence`, `owner_approval`).
- **This run does NOT meet that guard.** It scored forecasts on bars. It ran no signals, no setup, no stop, no
  Testing session, and it has no R for any alternative to t1s1. A PASS here is a PASS for a forecast only.
- **The Live evidence does not ask for a follow-up either.** Registered flag not met: top-minus-bottom fifth of
  (forecast / stop distance) is -0.179R (day t -3.9) before 2026-12-02 and +0.007R (t 0.1) after; avg R is not even
  monotone across the fifths; every bucket is negative, also with perfect foresight of the range.
- **Size of the prize, honestly:** over the harder baseline HAR moves fewer than 2 cases in 100 out of the "big
  miss" group. The visible step is the clock (20.3% -> 12.6% big misses), not the estimator.
- **Earlier results a stop study would have to face** (not contradicted by this run): stops 2-4x wider catch no
  more move (explorer 2026-12-27-B-stop-size); tight stops lose mainly to cost (stopfloor_1127); 5-minute ATR
  trails were worse (swarm1010 w4); exits: hold to the set stop / target (giveback_1119, owner1120 BE-NO,
  tod_1216); wider short stops beat tight ones (PROT-10).
- **If the owner ever wants a stop study anyway, these would have to be asked first (conflict check, owner
  2026-11-19); this file does not override any of them:**
  - PROT-27 itself (evidence gate + owner approval) and PROT-10.
  - GUARDRAILS / rule 26 (2026-11-18): sizing tilts; gates on proven setups; top-5 execution tunes; live per-setup
    filters from short samples. A time-of-day-scaled 1R changes position size at fixed risk, so it would also read
    as a sizing change.
  - ARENA one rulebook U2 (2026-12-01): 1R = 0.125% of equity and one set of rules in every account. A different 1R
    distance in some accounts would split the rulebook.
  - Workbench hold WB2 (2026-11-18: current tunes get time to breathe) and the <= 2-changes, pre-registered,
    COPY-beside-the-parent rule for any tune (ODPREP 2026-11-17).
  - Consistency over churn (2026-11-20): give rules time to build a clean sample; ARENA is 17 sessions old.
  - No setup / exit changes during market hours; ledger entry and assignments regenerated for any move.
- **Recommendation:** no stop study now. Revisit only if P1's Live read-out meets the registered flag on both sides
  of a rule change. Even then the design would be: same signals, per setup, baseline SKC (not B0T), costs in, >= 15
  Testing sessions, shock days as a named split, Live cuts inside setups.

---

## C. Owner decisions

None is needed for this run. If the owner wants to steer, the options are below; any pick can carry a comment or a
condition ("yes, with condition X"), which will be recorded and followed exactly as given.

| code | option | default if no answer |
|---|---|---|
| KQ01-A | Keep as report only; run P1 when 40 new sessions exist | this one |
| KQ01-B | Also build the report-only helper P2 now | not started |
| KQ01-C | Ask for a stop-distance study design under the PROT-27 guard (section B lists what must be asked first) | not started |

This run did not write to `research/owner_inbox/`, the backlog, the ledger or the Decision Desk (its task forbids
it). Whoever assembles the evening material can lift one line from NOTES.md.

---

## D. Housekeeping notes and wording conflicts (flagged, not edited)

1. **Bar-pack label.** The "2-year history" 1-minute packs list only 1-8 currently-inactive names per session (of
   4,300-5,200); all were fetched 2026-11-17..19. Any note that describes that tier as including delisted names
   should say so. The Live session tier is the true daily universe.
2. **Half-day test.** A SPY bar count alone does not catch a half-day: the 2026-11-27 pack has 388 SPY bars through
   15:59 ET (post-close prints). Use "symbols with a bar after 15:00" as well (1,471 that day against at least
   4,026 on any full session). Short packs: 2026-12-02 ends 12:02 ET, 2026-12-15 ends 10:43 ET.
3. **Daily packs.** Each `1day` pack contains the session's own daily bar and about 80 calendar days; packs for
   sessions before 2025-05-20 reach into the locked block and must not be opened.
4. **Stale wording, possible conflict with the owner's 2026-12-20 statement** ("Primary is gone. All testing
   accounts the same."): `research/kestrel/KESTREL.md` (Reporting: "Primary (Testing H) leads any live summary") and
   `research/kestrel/KNOWLEDGE.md` section 1 ("Testing H (ex-Primary) is the scoreboard"). This run followed the
   later statement (one pool, no account leads) and did not edit those lines. Someone with the brief for those
   files should confirm and update them.
5. **Pre-registration slips to avoid next time** (process, for the Kestrel run template): run the skeptic before the
   holdout; commit the frozen finalists rather than hashing them; hand over exactly as many finalists as the
   pre-registered rule allows; analysts working on Live dates inside a holdout print no forecast-skill numbers.
