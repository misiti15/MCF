Educational only — not financial advice.

# LONG-SURVIVORS tracker: FROZEN 2026-12-01 (score-only)

*Research only: read-only scoring of two setups' own live lots. No setup, exit, size or assignment change.*

Owner, MCF Board 2026-12-01: **"REPORTS = go"** (5b) — a LONG-SURVIVORS tracker for GEN-261020-09 and
CWT14-orl-p10-long-WB5, scored 12-28. Source: exploration `findings/long_edge.md` P1 (branch explore/2026-11-27),
pre-registered there 11-28; copied here unchanged.

## Setups (exact names; the tracker follows them to any account, copies with a suffix are not them)

- `GEN-261020-09-EMAdChgge0p093-Z12lem0p82-VWAPcrossesle0-MID-QQQltm0p3-holdtr-long` (Gen today; ODB3-G102009 may move it)
- `CWT14-failbrk-orl-p10-long-WB5` (Testing D today)

## Window and score (once)

Sessions **2026-11-30 .. 2026-12-28** (20), scored **once after the 12-28 close** (`tracker.py --score` refuses
earlier). R = journal pnl_adj ÷ $ risk (live fills + LR8 fees). Baselines: (a) zero; (b) a within-day random draw of
all non-Graveyard long lots in the same per-day counts, 2,000 draws.

**PASS, per setup, all of:** avg R without the best day > +0.05; best day's share < 35%; day-clustered t ≥ 2.0; avg R
above the random control's 95th percentile; ≥ 11 of the 20 sessions traded.
**FAIL:** avg R without the best day ≤ 0 → the setup follows the normal low-rep rotation. In between: "no pass".
A pass makes a Primary card possible only at a Friday-after-close epoch (never 09:30-16:00 ET), with the owner's yes.

Always reported: the rule / config changes inside the window (12-02 rulebook: −2R closed per-setup stop and −20R halt
in every account; ARENA moves; any epoch change). Configurations: 0 new (forward scoring of two existing setups;
statistical risk: a false pass after ~9,465 tries, which is why the bar is forward-only).

    python research/forward/long_survivors/tracker.py --date YYYY-MM-DD    # nightly after the close
    python research/forward/long_survivors/tracker.py --score              # once, after the 12-28 close

Educational only — not financial advice.
