# REPLAY-FILTER-1227 / A-design — PROPOSAL: shadow test of a replay "rule-out" gate on the next Setup Generator batch

*Educational only — not financial advice. PROPOSAL ONLY: nothing here runs until the owner approves it (and any condition
the owner attaches is recorded and followed exactly). No config / setup / weight change, no orders. Source names per
docs/GLOSSARY.md. Costs: LR8 (`mcf.costs`) on every R. The locked block 2024-11-01..2025-02-28 is never read.
Replay weight in rankings stays 0 (SRCV1); this is an exclusion gate only.*

## 1. Why this test (and why in Shadow)

The 12-27 pre-registration (research/replay_filter_1227/PREREG.md) can only use replay records made on the old,
pre-calibration engine (split B) or a 5-session later window (split A). Its own "Limits" section names the clean test:
replay the next Generator batch on PAST sessions before any of it trades, then score it forward. This file designs that.

Shadow (mcf/execution/shadow.py, run kind "shadow") is used for BOTH arms so that:
- no live seat, slot, latch or buying power is spent on setups the gate would discard (the owner's goal: don't waste time);
- flagged and kept setups are measured under the SAME fill model ("fills B", deliberately conservative) on the SAME
  sessions — the comparison is like-for-like, and shadow's absolute level (~-0.02 to -0.03R/trade vs live) cancels in the
  flagged-minus-kept difference.

## 2. Design (pre-registered at approval, not edited after)

1. **Batch.** The next GEN batch (target ~100 setups). Rule 26 guardrail ("GEN output without a mechanism"): every setup
   — flagged or kept — must carry a plain-English mechanism line (who is forced to trade, why the move should follow)
   BEFORE replay; setups without one are dropped from the batch and counted, never tested. Usual backlog / admission
   gates apply (RESEARCH_RULES 15-17).
2. **Replay all.** Session replay (current calibrated engine, as-live settings) on the last 20 sessions before the test
   starts (sessions strictly BEFORE the shadow window; no overlap ever). Record per setup: replay trades, avg R (LR8),
   trades per replayed session. Freeze the file (sha in the ledger) before the first shadow session.
3. **Flag.** The three PREREG flags, unchanged: F1 bottom quartile of replay avg R; F2 replay avg R <= -0.05 with >= 20
   replay trades; F3 > 15 replay trades/session AND replay avg R <= 0. "Flagged" = any flag (primary); each flag also
   reported alone (secondary, 4 configurations total). Setups with < 10 replay trades = "unrated", run with kept, reported apart.
4. **Randomise.** Run ALL kept setups in shadow, plus a RANDOM sample of the flagged group (seeded draw, seed committed
   before the window; target 20 flagged, or all if fewer). Random sampling keeps the flagged arm representative; the
   rest of the flagged group is not run (that is the time saving being tested).
5. **Where.** Shadow-only in the testing arena (the Testing A `shadow_setups_from` lane mechanism, rule 34; ONE dashboard
   tag "shadow lane", no new leaderboard column). Never Primary / Testing G / H shadow (W3-PSHADOW reserves Primary shadow
   for post-On-Deck candidates).
6. **Outcome (judged pooled + market-adjusted).** Per lot: R after LR8 (shadow fills B) and market-adjusted R
   (`mcf.analytics.madj.adjusted_r`, beta 1.0 fixed in advance). Primary statistic: per session, mean adjusted R of all
   flagged-arm lots minus mean adjusted R of all kept-arm lots, POOLED across setups (sessions where both arms traded);
   day-clustered t of those daily differences. Also shown: equal-weight per-setup means, raw (unadjusted) difference,
   each arm's total R, avg R w/o best day, best-day share, avg R w/o top 2 days, day t (WW-CLUSTER, rule 38).

## 3. Sizing (mcf/analytics/madj.py, power 0.8)

Power 0.8 at two-sided 5% means a target t of 2.0 + 0.84 = **2.84** in `sessions_needed(sd, edge, t=2.84)`.
The SD of the daily flagged-minus-kept difference is not yet measured for shadow GEN arms; the madj docstring implies
~0.27 (raw, one side, 120 sessions for +0.05R at t 2) and ~0.10-0.11 (market-adjusted, 15-20 sessions). A paired
difference of two ~20-setup arms is expected between those. Sessions needed (active rate 1.0 / 0.8):

| SD of daily diff | edge 0.05R | edge 0.08R | edge 0.10R | detectable edge after 15 / 20 / 30 sessions |
|---|---|---|---|---|
| 0.105 (adjusted, low) | 36 / 45 | 14 / 18 | 9 / 12 | 0.077 / 0.067 / 0.054 |
| 0.15 (planning value) | 73 / 91 | 29 / 36 | 19 / 23 | 0.110 / 0.095 / 0.078 |
| 0.20 | 130 / 162 | 51 / 64 | 33 / 41 | 0.147 / 0.127 / 0.104 |
| 0.274 (raw, high) | 243 / 304 | 95 / 119 | 61 / 76 | 0.201 / 0.174 / 0.142 |

Honest reading: the PREREG bar (-0.05R) needs ~36-73 sessions at power 0.8 even market-adjusted; a gate is only worth
adopting if flagged setups are clearly worse, so the test is sized for **edge 0.08R**: plan **30 sessions** (SD 0.15),
with the final N fixed after a 10-session pilot that measures the real SD: N = max(15, min(60,
sessions_needed(sd_pilot, 0.08, t=2.84, active_rate))). The pilot measures SD only; no outcome is looked at
(the pilot's difference is hidden from the analyst until the end and counted in the final record).

## 4. Pass bar (unchanged from PREREG, applied to this forward test)

Flagged minus kept adjusted avg R <= -0.05R (and raw <= -0.05R); day-clustered paired t <= -2.0 (5 configurations: "any"
+ F1/F2/F3 + unrated descriptive; a pass at |t| < 2.6 is "nominal only"); flagged arm avg R w/o best day <= 0;
precision >= base rate + 15 pp; false discards <= 25% of later-good kept-or-flagged setups (named); >= 8 setups with
>= 10 shadow lots in each arm. Every setup's own record also needs >= 15 active days AND 30 lots before it is called
later-good / later-bad (no early-kill verdicts, rule 26).

## 5. Stop rules

- **Stop for success:** none early (no peeking at the difference before N).
- **Futility (one look at N/2, pre-set):** if the adjusted difference is >= 0 (flagged arm NOT worse) with day t >= +0.5,
  stop: verdict "no evidence the gate rules out losers"; result to the backlog, replay weight stays 0.
- **Hard cap:** 60 sessions, then score whatever exists and label the power actually reached (detectable_edge).
- **Fault stop:** shadow journal gaps, replay engine change mid-window, or > 10% of lots without SPY bars -> pause and
  report as a system fault (not a result). Any setup/exit change for GEN setups during the window is logged in the ledger
  and the affected sessions are reported both ways.
- Shadow costs no money, so there is no loss stop; live seats are untouched (the kept setups follow normal admission
  into live testing in parallel only if the owner chooses; their LIVE record is separate and never mixed with shadow).

## 6. Guardrail and conflict notes (ask the owner before running)

- Rule 26 "GEN output without a mechanism": handled by step 1 (mechanism line mandatory, missing = dropped and counted).
- Rule 26 "replay ... 'meets parent' as a pass" and "early-kill verdicts": the gate is never a pass for promotion and no
  setup verdict is given before 15 active days / 30 lots.
- SRCV1 / effective sessions: shadow and replay weight stay 0; nothing here counts toward any testing / promotion minimum.
- Possible conflict (conflict-check rule 2026-11-19): REPS2-LANE re-picks the Testing A shadow lane nightly for rare
  low-rep setups; adding ~50-100 GEN shadow setups may crowd it. Ask the owner: separate shadow list for this test, or
  share the lane.
- Possible conflict: per-session GEN cap of 6 per account (C3-ROT family_caps) applies to traded setups; shadow takes no
  slots, so it should not bind — confirm with the owner.
- Rule-change context: the test window must not straddle an ARENA-level rule change; if one is approved mid-window, the
  sessions before/after are reported separately.

## 7. What a result would and would not mean

PASS -> proposal to the owner for an exclusion gate on Generator output (flagged setups skip live seats; replay weight
still 0). FAIL / futility -> replay stays a fidelity check only. Either way the false-discard list is published by name,
because throwing away a later-good setup is the cost of any gate.

Educational only — not financial advice.
