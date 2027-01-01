Educational only — not financial advice

# PREREG — A23 "Stops that never fired" (Explorer-A, written 2027-01-01 ~09:45 ET, before any scoring)

Research only: no orders, cancels, config, setup, exit, rule or workflow changes. Alpaca: HTTP GET only.

**Question.** A5 (2026-12-24-A-cost-audit, "Found on the way" item 1) saw 20 Live testing trades whose 1-minute bars went
through the journal stop although the trade was booked as a non-stop exit: 12 in the 15:55-15:57 flatten window, 8 earlier
(about -10R if stopped, Live + 1-min counterfactual). Why did each stop not fire: bar artifact, expected behaviour, a fault
in MCF's order handling, a broker quirk, or a journal error? Same question, separately, for the Graveyard.

**Seen before writing (structure only).** A5 notes and build code; mcf/execution (runner, alpaca_broker, reconcile);
one data branch's file list and journal schema (Testing C: table names, columns, row counts, exit-reason labels, two sample
rows); one job log (line count, flatten lines); 3 cheap Alpaca GETs (which account the env keys read, how far back, what an
order row holds). **No stop-touch, R or candidate figure has been computed for this study.** A5's own 20 / 12 / 8 are known.

## 1. Population
- **Live** (Alpaca paper, journal `run_id = 1`), closed trades (`exit_time` not null), entry dates **2026-10-06 .. 2026-12-31**.
- **Testing**: the 9 testing accounts A-H + Setup Generator (branches in DATA_MAP.md). **Graveyard**: separate table, never
  added to testing figures ("Live Graveyard"). Shadow (`run_id = 3`) and what-if (`run_id = 2`) rows are not used.
- One row = one lot (one entry bracket). Duplicated rows (same account / setup / symbol / entry minute) are dropped once and counted.
- Counted but outside the headline, each as its own line: lots with `exit_parts` (multi-part; a part may itself be a stop),
  `scaled+...` exits (stop moved to breakeven after a scale-out), lots closed on a later day (DAY stop legs expire at the
  close), rows with `restored_from_broker` in meta (journal stop copied from the broker leg).
- R and costs: LR8 basis for every date (`mcf.costs.with_cost_r` / `cost_r_lr8`); journals are not rewritten.
- Locked block (2024-11-01..2025-02-28) is not touched: nothing here reads data before 2026-10-06.

## 2. What a stop is supposed to do (as coded)
- Every entry is a market bracket (target) or OTO (no target) with a resting **stop-market leg, DAY**, at the broker
  (`AlpacaBroker.submit_bracket`). Broker stop price = `stop_px(journal stop)`: from 2026-11-20 rounded to the cent away from
  price (long down, short up); before that `round(x, 2)` (could sit up to 0.5c either side). AV50 lots (one setup, Testing H,
  from 11-30) may carry a tighter broker stop than the journal stop. Breakeven / trail moves only tighten.
- **Trigger assumed:** a stop-eligible last-sale print at or through the broker stop (long: price <= stop; short: >= stop).
  A5 measured paper stop fills a median 1.9 s (p90 5.6 s, p99 45 s) after the first round-lot print at the stop. Alpaca's paper
  engine is not documented to us, so every candidate is also checked on the NBBO (long: bid <= stop; short: ask >= stop).
- Legs are cancelled on purpose before: the closing flatten (15:55, or close - 5 min on half days 11-27 and 12-24), a time
  stop / SPY exit (`-x` order), a scale-out (`-s`, then `-p` protection), a kill-switch or outage flatten, an adopted-lot close.

## 3. Candidate definition (fixed)
Side s = +1 long / -1 short. J = journal stop. B = broker stop (leg record where readable, else `stop_px(J)` by date).
- **C1 (bar screen, A5's rule, reproduces its 20):** `exit_reason` is not `stop`; a 1-minute SIP bar in a **full minute
  strictly after the entry minute and strictly before the exit minute** has low <= J - $0.01 (long) / high >= J + $0.01 (short).
- **C2 (print screen, also covers the entry and exit minutes):** a stop-eligible print (A5's condition filter; odd lots
  kept but flagged, not counted as a trigger) at or beyond B by >= $0.01, at least **2 s after the entry fill** and at least
  **10 s before the first exit fill** of the lot (`exit_time` for single-part lots). 10 s = above A5's p90 paper lag (5.6 s).
- **Candidate = C1 or C2.** Primary tolerance $0.01 beyond. Sensitivities (counted): tolerance $0.00 and max($0.02, 0.03%);
  lead 5 s and 60 s. The entry minute and exit minute are never judged from bars, only from time-stamped prints.
- **Confirmed trade-through:** >= 1 round-lot eligible print beyond B by >= $0.01 **and** the NBBO near side at or through B
  at some moment, both inside the window of C2. Print only = "print-only"; neither = bar artifact.
- **Flatten-window class (FW):** the first qualifying touch is at or after the account-day's flatten start (first of: the
  job log line "flatten time: closing MCF positions", the stop leg's `canceled_at`, else 15:55:00 / half-day equivalent).
  Reported separately from the rest ("intraday" candidates) everywhere.
- "If stopped" R: **labelled estimate, Live + 1-min counterfactual**: exit at the worse of B and the open of the first touch
  bar (print screen: B), LR8 stop charge, minus the booked LR8 R. Never called "what the fault cost".

## 4. Cause categories (each candidate gets exactly one; evidence required)
| Code | Cause | Evidence needed |
|---|---|---|
| A-BAR | Bar artifact: no real trade-through | No eligible round-lot print beyond B in the window (odd lot, excluded condition, late / corrected print), or prints only with the quote never at B and fewer than 3 prints |
| B-ROUND | Inside rounding / price basis | Through J but not through B (rounding, pre-11-20 `round`, AV50, restored stop) |
| C-FW | Flatten window | Touch after the flatten start; leg `canceled_at` or job log before the touch. Expected by design |
| D-INFLIGHT | The lot's own exit was in flight | Leg cancelled for a time stop / SPY exit / scale-out / kill / outage flatten, touch between cancel and the closing fill. **D-short** gap <= 60 s (expected); **D-long** gap > 60 s or the close failed and was retried / dropped (fault) |
| E-NOSTOP | No working stop, no exit in flight | Leg cancelled / rejected / expired / never created / still `held` with the position open: leg record (Testing H) or a job-log cancel or error line. Includes a sibling lot's close cancelling this lot's leg, failed `-p` protection, overnight carry |
| F-MOVED | Broker stop was not where the journal says | Leg `stop_price` or replacement chain differs from `stop_px(J)`; touch inside a `pending_replace` gap |
| G-LATE | Stop did trigger but was filled late or booked under another reason | A stop-type order of this lot filled (leg record), yet the row says flatten / timestop / spy_exit / target; or fill > 60 s after the confirmed touch |
| H-JOURNAL | Journal error | Row's stop, side, times or lot pairing contradict the broker record or the signals / orders tables (exit belongs to a sibling lot, wrong day, stop of another signal) |
| I-BROKER | Paper broker quirk | Leg shown working at the right price and quantity, confirmed trade-through lasting >= 10 s, no exit in flight, not elected |
| U | Undetermined | Confirmed trade-through but no leg history and no job-log line to separate E / F / G / I. Sub-code U-NOLEG |

Fixable MCF-side classes: D-long, E, F (gap), G, H. Expected / not a fault: A, B, C, D-short. I = not ours to fix but matters for the path to live.
**Known limit before scoring:** the env keys read order history of **Testing H only** (DATA_MAP section 4). For the other
8 testing accounts and the Graveyard the leg record is not available: evidence = journal, SIP prints / quotes, poll
snapshots and GitHub job logs (while retained). Many candidates there may end as U-NOLEG; this is stated, not hidden.

## 5. Tests
- **T1 Testing trace.** Build the candidate list (C1, C2), FW split, then one category per candidate with the evidence
  line. Table per account, per exit reason, per period (before / from 12-02). Check first that C1 on 11-12..12-23 returns A5's 20 (12 + 8).
- **T2 Graveyard repeat.** Same code, same definitions, own table. No leg history: expect a high U-NOLEG share.
- **T3 Code-path audit + measured count.** List every path where a held lot can have no working broker stop (flatten
  ordering: all legs cancelled, then symbols closed one at a time; `close_mcf_lot` returning False after the cancel;
  `close_mcf_position` failure followed by `managed.pop`; scale-out cancel-bank-protect; stop replace; DAY expiry;
  restart / hand-over; partial parent fill). Measure on Testing H order rows (legs: `canceled_at`, `filled_at`, `replaced_by`)
  **unprotected episodes** = lot held with no open stop order for > 60 s (sensitivities 20 s, 180 s), split flatten / intraday,
  and the cancel-to-close gap distribution of the closing flatten per session. Other accounts: job-log timing only, labelled as such.
- **T4 Effect on setup records (report only).** For setups with >= 1 confirmed intraday candidate: Live LR8 record as booked and
  with the labelled estimate applied: n, avg R, avg R w/o best day, best-day share, day-clustered t, avg R w/o top 2 days
  (`mcf/analytics/robust.py`). Count records that cross a rule line: C3-BAR2 (shrunk estimate n/(n+150)*avg + 150/(n+150)*(-0.10) > 0,
  avg R w/o best day > 0), FOOTRACE-EXIT (avg R <= 0, w/o best day <= 0, day t <= -1.5 at >= 15 active days and 30 trades),
  RETIRE-R3 (avg R w/o best day <= -0.10 at >= 20 sessions and 150 trades). No setup is judged or moved here.

## 6. Rule changes inside the window (noted next to every figure; from research/ledger.jsonl effective dates)
10-13 per-lot stacking + lot reconcile fix; 10-15 lot release fix; 10-16/17/20 live scale-out (cancel-bank-protect from 10-20);
10-16 outage protection; 10-23 / 10-29 per-setup daily stop; 11-12 LR1 half-day flatten, LR7 flatten retries, LR8 costs;
11-17 SPY exit; **11-20 stop rounding**; 11-23 burst brake + watchdog act mode; 11-30 AV50 tight stop (one setup);
**12-02 ARENA** (1R 0.25% -> 0.125% of equity, 400 slots, -2R per-setup stop everywhere; more open lots at the flatten);
12-03 halt scale. Every table is also split before / from 12-02. Accounts started on different dates (per-account first date listed).

## 7. Verdict bars (testing accounts; Graveyard is information only)
Expected base rate from A5: 20 candidates in 29 sessions (11-12..12-23) among roughly 12,000 non-stop single-part testing
lots (about 0.15%; exact denominator to be re-derived), 60% of them in the flatten window. Over 10-06..12-31 the same
rate gives about 30-60 bar candidates, about 12-25 of them intraday; C2 will add some in the entry / exit minutes. With 9
accounts and leg history in only one, perhaps 1-5 intraday candidates will have a full leg record. The bars are set for that scale:
- **PASS (a concrete fixable fault):** one fixable class (D-long, E, F-gap, G or H) holds **>= 5 intraday testing candidates**
  with direct evidence each (leg record or job-log line, plus a confirmed trade-through where the class needs one), **or >= 3
  in Testing H with the full leg record**, or a booking fault (G / H) on >= 10 rows; and T3 names the code path; and the
  skeptic reproduces the count within 1.
- **PROMISING:** 2-4 such candidates in one fixable class; or T3 shows >= 10 intraday unprotected episodes > 60 s on Testing H
  order rows without enough touch cases; or I-BROKER on >= 3 Testing H candidates with the working leg shown.
- **FAIL (nothing to fix):** >= 70% of intraday candidates are determined, >= 80% of those are A / B / D-short (with C for
  the flatten class), and no fixable class has >= 2.
- **INFRA (cannot be traced):** > 50% of intraday candidates end U and no fixable class has >= 2.
Order of precedence: PASS, PROMISING, INFRA, FAIL. The flatten-window class cannot produce PASS on its own (it is the designed
behaviour); its measured cancel-to-close gap and labelled estimate are reported, and if the median gap is > 60 s that is
listed as an observation for the owner, not as a verdict.

## 8. Configurations planned: 17
T1 6 (C1 + C2 primary; tolerance $0.00 and max($0.02, 0.03%); lead 5 s and 60 s); T2 the same 6 on the Graveyard; T3 3 (gap
60 s primary, 20 s, 180 s); T4 2 (estimate at the worse of B / touch-bar open = primary; at B flat). Anything further is
marked [added], counted, and carries no verdict.

## 9. What the skeptics re-derive with their own code
(1) the candidate list from raw journals and freshly pulled bars / prints (A5's 20 first); (2) the FW split from leg
`canceled_at` / job logs, not from clock time alone; (3) each PASS-relevant candidate's evidence line against the raw order JSON
or log line; (4) the T3 episode count on Testing H; (5) T4 LR8 R and the robust columns; (6) that no Graveyard row entered a
testing figure and no figure mixes sources; (7) the configuration count.

## 10. Cannot be determined, known now
Leg history outside Testing H; whether a real (non-paper) stop would have elected on the same prints; job logs older than
GitHub's retention; halts (not pulled unless a candidate needs it).
