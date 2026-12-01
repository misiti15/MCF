Educational only — not financial advice.

# HOUSE-MONEY lock-in log: FROZEN 2026-12-01 (journal-only forward shadow)

*Research only. Journal-only: computed after the close from the journals and the runner's own poll marks. Nothing is
skipped or flattened, no config, slot, latch or halt change. No trade can change because of this file.*

Owner, MCF Board 2026-12-01: **"HOUSE-MONEY = shadow (lock-in log)"** — a journal-only log of the house-money lock
(once day R ≥ +3R, only take new lots that the day's banked profit covers) and of the 50% give-back flatten, per
account, following research/lockin_1130 (REPORT.md "LOCK-SHADOW"); scored after 20 sessions against an equal-size cut,
a first-N lot cap and the same-time placebo. Frozen before 2026-12-02; `RULE.sha256` holds this file's sha256.

## 1. Rules (frozen; lockin_1130 H1 and L3, X fixed at +3R)

- **Day R (MTM)** = realised + open R after costs, from the runner's ~1-minute poll marks (`polls/<date>/*.jsonl.gz`,
  `mtm.rr + mtm.ur`). **X = +3R** in every account (the owner's figure; = 0.25 × Primary's FIT daily sd in lockin_1130).
- **H1 house money:** after MTM first reaches +X (poll minute t), a lot entered after t + 1 min is taken only while
  (open post-trigger lots + 1) ≤ the day's banked closed R at its entry (closed R of the lots taken so far; a would-skip
  lot is out of the book afterwards). Others are logged as would-skip.
- **L3 50% give-back flatten:** armed once MTM ≥ +X; at the first poll where MTM ≤ 50% of the day's running peak
  (minute t), every lot open at t is logged as flattened at its first poll mark at or after t + 1 min, priced with the
  LIVE-L market-exit cost (research/primshorts_1126 cells_live.json: R = side × (mark − entry) / |entry − stop| −
  cost); lots entered from t + 1 min on are logged as would-skip. A lot with no poll mark keeps its R.
- Accounts: Testing H (was Primary), Testing G (was On Deck), Testing A-F. Gen and the Graveyard are not logged.
  Account-days with < 30 poll marks are logged "no poll marks" and not scored.

## 2. Logged (`shadow.py`, nightly after the close)

`days.csv`: per account-day — lots, day R, peak MTM, polls, H1 trigger time / would-skips / ΔR, L3 arm / fire time /
flattened / blocked / ΔR, day R under each rule, and the placebo grids (`grid_block`, `grid_flat`: the block and the
flatten action at every 5-minute mark 09:45..15:50, ΔR each). `lots/<date>.csv.gz`: per lot — entry / exit minute, R,
h1_skip, L3 action (keep / flat / block) and R under L3, number of marks.

## 3. Pass bar (fixed now, scored once; lockin_1130 LOCK-SHADOW)

Forward sessions from **2026-12-02** (11-30 / 12-01 rows are sanity only). Scored **once**, at the first `--score`
with **≥ 20 complete sessions** (about 12-30), on Testing H alone and on the 8 accounts pooled. Per rule, PASS needs
**all** of, in both scopes:

1. red account-days with the rule **below the 5th percentile** of the same-day random control (the same action at a
   random 5-minute mark of each fired account-day, 200 draws);
2. ΔR **not below the equal-size cut** (every lot scaled by 1 − f, f = the share of lots skipped or flattened);
3. best session < 50% of the ΔR (one-big-day);
4. H1 only: no more than **15%** of the +0.5R winners cut.

Reported beside every number, not as bars: the **first-N lot cap** removing the same lot count (one N per account) and
the **same-time placebo** (the rule's fire minutes applied to the account-days where it did not fire: excess per fired
day). lockin_1130 found that every positive ΔR was matched by one of these, so a PASS is labelled "a lock-in lever: a
size cut on good days, not an edge". Also: red → green flips, peak-day close, avg green day, the rule / config changes
inside the window (from 12-02 the −2R closed per-setup stop and −20R halt in every account; ARENA moves).
Configurations: **2** (H1, L3; lineage lockin_1130 17, unchanged — X is fixed by the owner, not fitted).

## 4. Conflict to settle before any live use

The playing-time rule (owner 11-03) forbids in-session throttling in Primary / Testing; H1 and L3 block entries
in-session. A PASS goes to the owner as a DECISION card with that conflict stated; nothing is applied from this log.

## 5. Run

    python research/forward/lockin/shadow.py --date YYYY-MM-DD    # nightly after the close, idempotent
    python research/forward/lockin/shadow.py --score               # status; verdict only at >= 20 sessions

Educational only — not financial advice.
