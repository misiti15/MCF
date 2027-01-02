Educational only — not financial advice

# KQ-20 CLAIM — error bar for avg R per lot when one session dominates (tool)

Run 2027-01-01-22 KQ, lane Q. Research only: a statistics-tool study. Nothing is scored before PREREG.md is committed
and pushed. No setup, account, gate, rule or config is judged or changed.

## Row
KQ-20 (REGISTRY.md, added 2026-12-28 by the KQ-02 run). Status set to `claimed 2027-01-01-22 KQ`.

## Question
The owner judges books by total R and avg R per trade, which are per-lot averages. KQ-02 found that every
session-level test on that average false-alarms 11-13% at a 5% target, because 3 sessions carry 76% of its session
variance (11-25 alone: 2,278 lots, −1,202R; Live, R after LR8). Which interval is calibrated on placebo worlds for a
per-lot average with a dominant session — leave-one-session-out (jackknife) bars, a ratio-estimator / BCa bootstrap,
or session-level winsorising — and what does each say the arena's avg R band really is?

Outside method turned into an MCF tool: few-cluster / influential-cluster inference for a ratio-of-sums mean
(delete-one-cluster jackknife, BCa and bootstrap-t intervals, winsorised cluster totals), calibrated on whole-session
placebo worlds of our own Live lots.

## Rows passed over first
| row | action | reason |
|---|---|---|
| KQ-15 | left open, skip noted | needs >= 40 sessions from 2026-12-28; 4 exist |
| KQ-17 | left open, skip noted | scores once on sessions from 2026-12-28; 4 exist |
| KQ-19 | marked dup of `research/kestrel/runs/2026-12-28-KQ-shared-day-t` | same tool, same arena Live lots, same 57 sessions. KQ-02's NOTES already give the estimator-fixed false-alarm rates (day-weighted 4.30 / 4.85%, setup-day 4.90 / 5.55%, four code paths), the pre-ARENA read (Day t 4.65 / 5.35%; about 6% with days kept in runs) and the no-edge band for "count of setups above t 2" (2.6, band 0-6). Re-registering on sessions whose outcome is known is a re-grade, not a test. Leftovers (under half): a made-up panel with one dominant session (see "Carried in" below), the registered regime-boundary test (KQ-21), W-POST (21 of 30+ sessions) |

## Dedup search (2027-01-01, read-only)
Words: jackknife, leave-one-session(-out), BCa, bootstrap-t / studentized, winsoris(z)e, ratio estimator, lot-weighted,
per-lot average, error bar, confidence band / interval, dominant session, one session, pile-up, 11-25.

| place | found |
|---|---|
| `research/kestrel/REGISTRY.md` | KQ-02 (done, FAIL tool), KQ-19 (now dup), KQ-21 (regime pooling, open), KQ-23 (regression slope with one heavy session, open), KQ-06 (sessions-needed calculator, day-level variance), KQ-16 (claimed, unfinished). No row puts a calibrated interval on the per-lot average |
| `research/kestrel/KNOWLEDGE.md` | lines of 2026-12-28: no session-clustered test on a lot-weighted average is shown calibrated (day bootstrap 0.35 / 12.05%, session-clustered t 13.2%, whole-day sign flip 12.0%, two-way t 3.5 / 5.9% but one-sided). States the problem; no remedy tested |
| `research/kestrel/runs/2026-12-28-KQ-shared-day-t` (NOTES, PREREG, SOURCES, code) | tried: CR1 session-clustered t with t(D − 1), percentile day bootstrap (L = 1, 3), whole-day sign flip (wild cluster, Rademacher), two-way cluster t. NOT tried: delete-one-session jackknife (CR3), BCa, bootstrap-t, winsorised session totals. "ratio estimator" appears only as the linearisation behind CR1 |
| `research/kestrel/runs/2027-01-01-KQ-setup-mix` (KQ-16, unfinished) | uses a delete-one-session jackknife t on inside-setup GAPS between two flag groups; its placebo check (flag shuffles) reads INFRA as registered (size 0.1-35.8% by cut). A different statistic (a gap, not the book average) and a different null (flag shuffle, not no-edge worlds) |
| `research/kestrel/runs/2026-12-31-KQ-partial-pooling`, `-KQ-changepoint-decay` | winsorising named only as an excluded option / an alarm guard; no interval study |
| `research/pileup_1130/REPORT.md` | how to WEIGHT pile-up days when ranking setup records (58 + 39 configurations, Live 10-23..11-27); a ranking question, no error bar, no calibration |
| `research/explorer/TOPICS.md` | A75 (open, theirs): do 46 threshold moves cross their line with one session left out — decisions, not an interval; stays free. B12 / B47 pile-ups as signals: unrelated |
| `research/explorer/INDICATORS.md` | 0 hits |
| `research/backlog.jsonl` titles | 0 hits (jackknife, winsor, error bar, confidence interval, lot-weighted) |
| `research/` folder names + NOTES / REPORT headlines | other hits (cost-refresh, ultimate_1119, steady_1201, guild checklists) use a jackknife or winsorising inside their own studies; none calibrates an interval for the arena per-lot average |

**Share already answered: about 25%** (KQ-02 measured the problem and showed four standard tests fail on it). The
remedy and the calibrated band are new. **NOT dup.**

## Rule-26 check
Not a guardrail topic: an error bar on a figure the owner already reads. It picks no book, builds no gate, changes no
weight or rank. Edges to keep: winsorising is tested only as an interval device, never as a way to make a book look
smoother (books by green % / smoothness is rule 26) and never as a ranking weight (pileup_1130's question); no setup
is named or judged; no early-kill reading.

## Scoreable now
Yes. Live lots with LR8 R exist for 61 sessions 2026-10-06..12-31 (KQ-10 panel, hash-checked against KQ-02's), and the
placebo worlds are whole-session redraws / sign flips of those lots. No locked-block data is involved (Live only).

## Deferred parts
- A band for the ARENA-era record alone (from 2026-12-02): 21 sessions exist; it can be printed as "cannot tell yet"
  but no calibration claim is made for it before 30+ sessions.
- Any change to what the leaderboard, brief or rule 38 columns show: a proposal for PROPOSALS.md only, and only on a
  PASS.
- The regime-boundary question (does a record spanning 12-02 need a stratified read) is KQ-21, not this run; here the
  12-02 ARENA change is a labelled split (pre-ARENA window, whole window), with the rule-change note on every table.

## Carried in from KQ-19 (suggestion for the PREREG stage, not a widening of the question)
KQ-02's made-up panels had no dominant session. The calibration worlds here should include a made-up panel with one
session the size of 11-25, so a method that only works on well-behaved panels cannot pass.

## Notes for the PREREG stage
- Name the estimator, the window and the pass band in every bar (KQ-02's four prereg gaps).
- Report one-sided error rates (too high / too low) separately: KQ-02's two-way t held 5.9% overall but 5.7% / 0.2%.
- Count every interval x window x world-type as a configuration.
- Source labels: Live; Live, resampled sessions. Arena as one pool; Graveyard separate, never a headline.
