# SETUP PULSE 3 (1231): pre-registration — ONE confirmation test of the STOCK-1030 lead on live trades

**Educational only — not financial advice.** Research only. Owner approval: 2026-12-30 ("Yes after Thursday") for this
one confirmation. Guardrail rule 26 (day-type switches) applies as STUDY ONLY: no config / setup / exit / assignment
change, no orders, no PR, no workflow. Written, hashed (`PREREG.sha256`) and pushed BEFORE any live trade outcome was
read. What was looked at before this file: the Setup Pulse 2 files (research/setup_pulse_1230), the journal table
layout (column names, run kinds, date range) and data availability. No R of any live GEN trade was computed or viewed.

## The lead being confirmed (Setup Pulse 2, seen data, not a pass there)
STOCK-1030 on the **2-year history** (generator quick-screen engine): on DOWN calls the GEN long book after 10:30
lost (score block −47 vs +80 R/day, rule-minus-no-rule day t 2.83, best day 14%). It was 1 of 6 variants there.

## ONE rule, ONE configuration (nothing else will be tried)
**"GEN long setups sit out entries after 10:30 on DOWN calls."** Shorts untouched. UP-call days untouched.

### The reading (exactly Setup Pulse 2's STOCK-1030; code reused from research/setup_pulse_1230/sp2_extract.py)
- Setups: the same 165 Setup Generator modules (research/generator/modules on the code branch); market-context
  conditions (spy_fo, qqq_fo, breadth, breadth_open) dropped; setups left with < 2 stock-level conditions excluded
  (163 remain: 107 long, 56 short). The list is fixed: GEN setups created later are traded (see Trades) but do not
  enter the reading.
- Universe rows as the generator panel: adv20 >= $20M, earnings blackout out, each setup's own MIN_ADV floor,
  5-minute bar closes 09:50..10:30 (cumulative). The setup's own time window is ignored for the reading.
- miss = number of stock-level conditions not met (missing value = not met); a symbol-bar counts when miss <= 1
  ("one condition short" + fired). rate_s(d) = counted / eligible symbol-bars. P_short, P_long = mean rate over
  short / long setups. D = P_short − P_long.
- **Call: DOWN if D(d) > median of D over the previous 20 sessions with a reading, else UP.** Same threshold as
  Setup Pulse 2; no re-tuning. The trailing window uses readings only (no outcomes) and runs back before 10-13.
- Known at the 10:30 bar close; nothing after 10:30 enters the call.

### Bars for the reading (source named per docs/GLOSSARY.md)
- 2026-10-13..2026-12-03 (and the trailing window before it): the stored **2-year history** 5-minute frames
  (research/history2y), unchanged — the same numbers Setup Pulse 2 used. Locked block 2024-11-01..2025-02-28 never
  read (not needed: the trailing window starts in 2026-09).
- 2026-12-04..2026-12-31: the frames stop on 12-03, so these sessions are rebuilt with the SAME pipeline
  (1-minute SIP bars, GET-only from Alpaca, split-adjusted, RTH -> 5-minute -> mcf.research.setup_lab.build ->
  arena indicators; adv20 from the prior 20 sessions; symbols = those in the stored 2026-11/12 frames; warm-up from
  2026-10-26). Parity check, reported whatever it shows: the rebuilt reading D on the overlap sessions
  (2026-12-01..12-03) next to the stored-frame D. If any overlap call differs, RESULTS says so and also shows the
  result on the stored-frames-only sub-window (10-13..12-03) as a labelled sub-result; the verdict stays on the full
  window.

### Trades scored (source: **Live** only)
- Actual closed live journal trades (journal run kind `paper` = the live paper accounts; what-if and Shadow rows
  are NOT used), strategy id starting `GEN-`, side long, dated 2026-10-13..2026-12-31.
- Accounts: Testing H (mcf-data), Testing G (-testing), A (-testing2), B (-explore1), C (-livelab), D / E / F
  (-testingd / e / f), Setup Generator (-gen) pooled = the **verdict pool**. **Graveyard** (-graveyard) is scored
  with the same code and reported separately; it never enters the verdict. An "all incl. Graveyard" line is shown
  for information only.
- R = R after costs on the ONE LR8 basis (`mcf.costs.with_cost_r`, config from the code branch). Journals are read
  only, never rewritten.
- "After 10:30" = journal `signal_time` strictly later than 10:30:00 ET (Setup Pulse 2's book: entry bar close
  > 10:30). Rows without a signal_time use entry_time.
- Day panel: every session from the first to the last date in the window with at least one live GEN long trade in
  the verdict pool (any time of day), provided the session has a call. Sessions with no after-10:30 GEN long trade
  count as 0.

### Score
Per session d: LB(d) = sum of LR8 R of the pool's GEN long trades signalled after 10:30.
v(d) = −LB(d) on DOWN-call days, 0 on UP-call days (the journal with the rule minus the journal without it).
This is a journal what-if: it removes trades and does not re-run slots, the −2R per-setup stop, halts or the burst
brake, so it is a with/without difference and is never called "R saved".

**PASS needs ALL of (verdict pool, full window):**
1. sum v(d) > 0 after costs;
2. day-clustered t of v(d) (mean / sd × sqrt(days), all panel days, zeros included) >= 1.5;
3. best-day share (largest v(d) / total) < 50%;
4. total without the top 2 days > 0.
Anything else = FAIL. No second look, no variant, no alternative clock, threshold, side or setup subset.

### Always reported next to the verdict (not part of the bar)
- Trades skipped by the rule; how many were winners and their summed R ("winners missed"), how many losers and
  their summed R; avg R per skipped trade; avg R without the best day and without the top 2 days.
- Long after-10:30 book R/day on DOWN vs UP call days; number of DOWN / UP days.
- Remedies rule: per GEN long setup, the summed R of its skipped trades — how many setups the rule helps (sum < 0),
  how many it hurts (sum > 0), and by how much (helped R, hurt R, median); the same by account.
- Context only: the same difference using a plain "SPY down 09:50->10:30" call, and the DOWN-call t after SPY
  09:50->10:30 is partialled out (OLS of LB on the DOWN flag and SPY-so-far).
- Graveyard separately; all-incl.-Graveyard for information.
- Rule / config changes with effective dates inside the window, from research/ledger.jsonl.
- Honest limits: about 50 live sessions; GEN membership, sizing and account rules changed inside the window; one
  market regime.

### What a result means
PASS = a lead strong enough to ask the owner for a live on/off field test in ONE testing account (never Primary /
Testing H; owner's yes needed, rule 26 day-type switch). FAIL = the lead is closed; no re-cut.
Going forward (journal-only, not wired to trading or workflows): `shadow_log.py` may record the reading per session.

Configurations tried: **1**. Seeds: none.
