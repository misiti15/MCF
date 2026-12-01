Educational only — not financial advice.

# TAGS2: would-skip tags, FROZEN 2026-12-01 (journal-only)

*Research only. Journal-only: no order, slot, latch, halt, config, setup or exit change, nothing sent to the runner.
No trade can change because of this file.*

Owner, MCF Board 2026-12-01: **"TAGS2 = go"** — freeze the 7 would-skip rules now, before any 12-02 data; update them for
the new rulebook (−2R closed per-setup stop and −20R halt in every account from 12-02); drop or adjust any rule the new
rules make redundant, and say so; first rows from 12-02; score once on 12-29.

Frozen: written and committed on Tue 2026-12-01 during the session, before any 12-02 data exists. The machine-readable
rules are `rules.json`; `RULES.sha256` holds the sha256 of this file and of `rules.json`. Any change to either is a new
rule set with a new freeze date and a fresh count.

## 1. Source

The 11-28 draft `exploration/sandbox/decisions/TAGS2/rules_draft.json` on branch `explore/2026-11-27` (fetched
2026-12-01; draft first_session 11-30, score 12-29). Thresholds are copied unchanged. Sources per rule:
exploration/findings/loss_anatomy.md P1, shorts_autopsy.md P1, outside.md P1, regime_filters.md P1, long_edge.md P2.

## 2. Final rules (5)

| Rule | Would-skip / tag | Scope | Control (2,000 draws) |
|---|---|---|---|
| **BASKET5X** | a setup's 6th and later lots of the session (entry order, per account) | non-Graveyard accounts; Testing H (was Primary) also alone | exposure-matched random cut drawn by whole setup-days (day-block); judged on the EXCESS over it, not on saving vs actual |
| **GAPU_GD25** | gap-down-family short (L3\*, RW1/3/5/7\*, RW3S\*, CWT09-gapdn\*) on a day SPY opened ≥ +0.25% above the prior close (SIP daily open vs prior SIP daily close) | all | same-day random switch: the same number of lots skipped at random among that day's lots |
| **GAPU_GD50** | as GAPU_GD25 at a SPY gap ≥ +0.50% | all | as GAPU_GD25 |
| **PLOCK25** | lots entered after the account's closed day R ≥ +0.25 × its expanding daily sd (sd of the account's daily closed R over its live sessions from 2026-10-23, before the day; ≥ 5 sessions) | all | same-count random skip per account-day AND the first-N path control; also the change in average green-day size |
| **LONGF1** | long lot with prior-day close > +1% and stop ≥ 12 spreads (the lot's spreadfloor tag); would-skip = long lots that are not F1 | all | F5 (stop ≥ 12 spreads only) on the same days, a within-day random draw of long lots; single stocks vs inverse / vol ETFs split |

Point in time: account and side state use lots closed before the lot's entry; daily priors use prior sessions only.
Graveyard lots are tagged where the scope says "all" but are never quoted in owner-facing text.

## 3. Rulebook update (12-02): what changed and why

From 12-02 every account runs a **−2R closed per-setup stop** and a **−20R halt**. Lots blocked by those rules never
reach the journal, so every tag is now read on top of the live rulebook and no simulated latch is needed.

- **SIDE20 — dropped (redundant).** Draft: lots of one side after that side's closed day R ≤ −20R × (account lots/day ÷
  Primary lots/day), on top of a *simulated* −2R per-setup latch. The simulated latch is now the live rule everywhere,
  and every account's scaled threshold (1.0–4.7 × −20R; lots/day ratio 11-02..11-30) sits at or past the new −20R
  account halt. Replay of 11-02..11-30 (9 non-Graveyard accounts, new rulebook simulated on closed R, which is the
  late side of the halt): **0 lots** would be tagged.
- **BS30 — dropped (near-redundant).** Draft: lots after the account's day stop count ≥ 30 × the same ratio. Thirty or
  more stops in a day come after the −20R halt except on rare offset days. Same replay: **23 lots in one account in 20
  sessions** (0 elsewhere) — too few to ever reach the bar. Dropped, not re-thresholded: a new threshold would be a new,
  untested configuration.
- **BASKET5X, GAPU_GD25/50, PLOCK25, LONGF1 — kept unchanged.** The new stops truncate some setup-days (fewer 6th+
  lots) and some loss days, but none of these rules is implied by them. PLOCK25 is a profit-side rule (the HOUSE-MONEY
  lock-in log in research/forward/lockin is its open+closed cousin; both are logged, neither acts).
- Draft first session 11-30 → **12-02** (owner). The two dropped rules count as tried in the lineage (7 drafted).

## 4. Score (once)

- Window: sessions **2026-12-02 .. 2026-12-29** = 19 sessions (12-25 closed). The owner fixed the score date, so
  `score.py` runs **once, after the close on 2026-12-29**, with the sessions present (it refuses before then, or with
  fewer than 15 tagged sessions). The 12-24 half day is reported separately and included in totals.
- **Configurations: 5** (7 drafted, 2 dropped before any forward data). Bar: day-clustered t ≥ **2.0**
  (= max(2.0, √(2 ln 5) = 1.79)), in the skip direction, AND above the rule's control (≥ 95th percentile; BASKET5X on
  its excess over the day-block cut). Exploratory: a pass makes a candidate for a pre-registered bench test, never an
  adoption by itself.
- Always reported: R after costs (journal pnl_adj: live fills + LR8 fees) of tagged vs untagged lots; percentile vs
  the control; avg R w/o best day and the best day's share (`1 day` tag at ≥ 50%); per-setup and per-family better /
  worse counts with sizes (remedy rule); lots per day; Testing H alone; the rule / config changes inside the window
  from research/ledger.jsonl (12-02 rulebook, ARENA moves, any epoch change).

## 5. Run

    python research/forward/tags2/tags2.py --date YYYY-MM-DD     # nightly, after 16:15 ET (idempotent per date)
    python research/forward/tags2/score.py                       # ONCE, after the close on 2026-12-29

Educational only — not financial advice.
