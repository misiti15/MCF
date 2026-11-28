Educational only — not financial advice.

# BD&I Saturday 2026-11-28: rule-18 rework round, pre-registration

Written 2026-11-28 ~16:00 UTC, **before any rework config was scored**. Research only: no config, setup, exit,
assignment or ledger change.

## Which failed idea, and why this one
Excluded (settled, do not re-run): the final1121 do-not-re-run list; the 11-19 give-back exit classes; tonight's
exploration (explore/2026-11-27: gap-up short switch, RW 1.25x target, edgehunt wide-stop / hold-to-close, LATCH-OPEN
replays); last Saturday's BEG-04 / BEG-06 reworks (parked, 3 CHECK looks used); the week's failed tests with no
salvage named (VRL-1125, DIPV-1127, ASYMREV1, IDXHEDGE, MH4 crypto / peer cluster).

Chosen: **backlog `nightly-1124-thin-open-print-guard`** (parked, 0 configs of its own). It was folded into GAPDEF-1124,
which tested *gap size* thresholds (A ≤ −1%, B ≤ −0.5 ATR) and failed; its NOTES name the open next step:
"thin-print guard alone, 1 config, per-setup". Its failure mode in GAPDEF: config A removed every small-gap entry, so it
cut L3 / RW7 winners together with the thin-print losers (8 setups worse). The rework aims only at the data fault —
a gap that exists in the first print but not in the first-minute VWAP (11-24 PTLO: print −3.41%, VWAP −0.11%).

| config | rule (applies to the GAPDEF gap-down short family, every account copy) |
|---|---|
| **TP1** | skip the entry when the first print and the first-minute VWAP disagree in sign, or differ by more than 1.0 pp |
| **TP2** | skip the entry when the setup's own gap rule (L3 ≤ −2.66%, L3-fromopen-WB4 ≤ −3.2%, RW7-WB3 ≤ −0.5%, NM-MF3 ≤ 0, others < 0) fails on the first-minute VWAP gap (no extra size threshold) |

2 configs. Lineage count: GAPDEF-1124 (3) + 2 = 5.

## Engine and data
Live journals, 10 accounts (Primary, On Deck, Testing A-F, Gen, Graveyard — the Graveyard is used as data only, no
Graveyard stats are reported), run 1, 2026-10-23..11-27 (25 sessions), R = pnl_adj / $ risk (LR8 live basis), identical
signals counted once — the GAPDEF-1124 live engine (`gapdef_live.py`), unchanged except the two configs. Gaps: the
GAPDEF `live_gaps.csv.gz` (to 11-24) plus the same Alpaca SIP GET for 11-25..11-27 symbol-days. Label: **live paper
journals (descriptive, 25 sessions)**. The 2-year lab half (gapdef_lab.py) needs the bench10 WORK lists, which are not
on this machine; it is **not run tonight**, so no config can reach Testing from this round.

## Pass bar (same as GAPDEF-1124, set before results)
Live ΔR > 0 without the best day and best-day share < 50%; most setups better and the largest single-setup worsening
≤ 3R; reported per setup (how many better / worse, by how much). A live pass = "lab next" (needs the bench10 lab half
with removed trades worse than kept trades in both FIT and CHECK), never a live change.
