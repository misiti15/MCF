Educational only — not financial advice.

# TP1 thin-opening-print guard: FROZEN 2026-12-01 (journal-only forward shadow)

*Research only. Journal-only: no order, no config, no setup or exit change, nothing sent to the runner. No trade can
change because of this file.*

Owner, MCF Board 2026-12-01: **"TP1 = shadow"** — "good for gap downs but shadow test it over a few or more sessions".
Source: research/tp1_rework_1130 (PREREG.md commit 97c689c23c; REPORT.md: FAIL on T2, apply nothing; TP1-T kept as a
possible journal-only tag). The rules below are the pre-registered TP1 and TP1-T exactly as scored there
(`gaps.py skip_masks`). Nothing is re-tuned. Frozen before 2026-12-02; `RULE.sha256` holds this file's sha256. Any
change is a new rule with a new freeze date and a fresh count.

## 1. Rules (frozen)

Per symbol-day: `pc` = raw SIP daily close of the prior session; `o930`, `vw930`, `v930` = open (first print), VWAP
and volume of the 09:30 SIP 1-minute bar (VWAP falls back to (H+L+C)/3 when 0, as live); `gP = (o930/pc − 1)·100`,
`gV = (vw930/pc − 1)·100`, `d = gP − gV`; `vmed20` = median v930 of the 20 prior sessions (≥ 10 needed).

| Config | Would skip a gap-down-family short when … |
|---|---|
| **TP1** | `sign(gP < 0) ≠ sign(gV < 0)` or `|d| > 1.0` pp |
| **TP1-T** | the TP1 condition **and** `v930 < 0.5 · vmed20` (TP1 unchanged when vmed20 is missing) |

A lot whose symbol-day lacks `pc`, `o930` or `vw930` is kept (as live). Family: short lots of L3-gap-slope-\*, RW1-gapdn,
RW3-gapdn, RW5-heat30-flowsell-rsi5pop-gapdn, RW7-gapdn, RW3S-gapdn, NM-MF3-qqqdn-gapdn and every account copy or
variant (name prefix), in all 10 accounts; run kind paper/live only (what-if, shadow and BASE1 rows excluded).
**One signal, one count:** a lot is logged with `dup = 1` and not scored when an account earlier in the order Testing H
(was Primary), Testing G (was On Deck), A, B, C, D, E, F, Gen, Graveyard holds the same setup, symbol and entry minute
(the tp_live.py rule).

## 2. What is logged (`shadow.py`, nightly after 16:15 ET)

`forward.csv`: one row per family lot — account, setup, symbol, entry time, R after costs (journal pnl_adj ÷ $ risk:
live fills + LR8 fees), pc, o930, vw930, v930, vmed20, gP, gV, d, TP1 and TP1-T would-skip flags, dup.
`days.csv`: one row per session — lots, skips, the would-skip ΔR of each config, missing gap data, half day.
Data: Alpaca market-data GETs (bars only), after the close; keys from the environment, never written.

## 3. Pass bar (fixed now, scored once)

Forward sessions from **2026-12-02**. 11-30 / 12-01 rows (if written) are a sanity backfill, never counted. Scored
**once**, at the first `--score` with **≥ 20 complete sessions** (about 12-30). Per config, PASS needs **all** of:

1. ΔR = −Σ R of the would-skip lots **> 0**, with a **day-clustered t ≥ 2.1** (lineage 9 configs: √(2 ln 9) = 2.10).
2. ΔR **above the 95th percentile of the same-day random cut** (the same number of lots skipped at random inside each
   account-day, 2,000 draws) **and above the same-size constant cut** (every family lot scaled by 1 − f, f = the
   removed share: ΔR = −f · ΣR).
3. ΔR without the best session > 0 and the best session's share < 50% (one-big-day).
4. Setups better ≥ setups worse, and no single setup worse by more than 3R (the 3R harm bar of BD&I 1128 / PREREG B5).

Always reported: removed vs kept avg R, Testing H (was Primary) alone, lots with a gap-down first print vs the rest, the rule / config
changes inside the window (research/ledger.jsonl: from 12-02 the −2R closed per-setup stop and −20R halt in every
account; the ARENA account moves; any Friday-epoch change). Configurations in this shadow: **2** (TP1, TP1-T); lineage
GAPDEF-1124 (3) + 1128 (2) + TP1-REWORK (4) = 9, unchanged (the forward shadow re-uses two of them).

## 4. Decision it feeds

PASS → a DECISION card for the owner (a skip rule for the gap-down family), only at a Friday-after-close epoch, with a
ledger entry, the adversarial review and the per-setup table; never during 09:30-16:00 ET. FAIL → TP1 stays parked;
no re-tune on the same forward data.

## 5. Run

    python research/forward/tp1_guard/shadow.py --date YYYY-MM-DD    # nightly after 16:15 ET, idempotent
    python research/forward/tp1_guard/shadow.py --score               # status; verdict only at >= 20 sessions

Educational only — not financial advice.
