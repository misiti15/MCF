Educational only — not financial advice.

# GW19 R201AUDIT — where is the "restricted short fills at the minute HIGH" rule, and what relied on it?

**Verdict: CONTAINED.** The flawed fill exists in exactly two research scripts, both written this night (GW7 and its
child GW15). It is NOT in the ULT-28 chassis itself, not in any `mcf/` engine, and not on any live or admission path.
No ledger entry, admission, config or backlog row relied on it. Three GW7 short results re-scored at the open fill:
all three get worse, no verdict turns positive, one label changes (A-short no longer meets the top-10 standard).

Source of every re-scored number: **2-year backtest**, 1-minute SIP bars, 2024-09-16..2026-12-03; engine = GW7
`earngo2.py` walk + ULT-28 round-4 `cost_R` (ENG1-A: no new simulator, `rescore.py` re-executes GW7's file with one
line switched). Locked block 2024-11-01..2025-02-28 never read (GW7's asserts kept). Costs in. Pre-registered in
PREREG.md (commit 6938c4f827, pushed before scoring). **Configs counted: 6** (3 configs x OPEN and LOW fills);
earnings lineage 318 -> 324, sqrt(2 ln 324) = 3.40. Step 0 passed: the unchanged HIGH fill reproduces GW7's
scores.json exactly (all 6 configs identical).

## 1. Inventory (both branches searched: ssr / rule 201 / uptick / restrict / ULT-28 imports / short entries at a bar high)

### A. Uses the flawed rule (short entry = decision minute's HIGH when restricted)
| file | line | what | path |
|---|---|---|---|
| research/bdi/greenweek_0102/earngo/earngo2.py (GW7) | 148 | `e = H[j] if ssr else O[j]` — every signal and the 09:51 population control | research only |
| same | 198 | same line for the random twin | research only |
| research/bdi/greenweek_0102/bigdn/bigdn.py (GW15) | 101-102 | inherited; S-SSRX "harsh" = max high of 3 minutes (even more favourable) | research only; GW15 found it and added open / low fills itself |

The task brief called this the "GW7 / ULT-28 chassis" rule. Correction: **ULT-28 does not contain it.**
`research/ultimate_1119/round4/ULT-28/bt.py` has no restriction logic at all; GW7 imports only its `cost_R` and
added the fill line itself. The 9 other importers of ULT-28 (ULT-30/32/33/35 bt.py, round5 hunt_volume / frozen
book_bt, crunch/wave2/earn/rt_earn.py, ULT-28 test_module) are clean.

### B. Handles restricted shorts another way — not this flaw
| where | treatment | direction |
|---|---|---|
| mcf/strategies/research_setups.py:117-118 (both branches) | short signal dropped when close <= 0.90 x prior close | conservative; the only restriction line in `mcf/` |
| research/guild/1109/sc1/sc1.py:293 | restricted shorts reported, excluded from scoring | conservative |
| research/explorer/2026-12-24-B-earnings-gap/code/score.py:47 (+ sk1/sk2) | full spread instead of half on a restricted short entry | a cost surcharge, conservative |
| research/kestrel/runs/* (KH-04/05/06/16, crypto lead) | restricted rows dropped or scored apart (`etb & ~ssr`), quote fills | conservative |
| research/movehunt_1209/verify/ssr.py | flag only (split of results), no fill change | neutral |
| research/bdi/pod1022/modules/pod-rule201-ssr-* | LONG setups keyed on the restriction state | not a short fill |

### C. Live / admission paths — no restriction model at all (so no HIGH fill; a different, already-known gap)
`mcf/backtest/engine.py`, `mcf/replay/*` (Session replay), `mcf/execution/shadow.py` (Shadow), `mcf/research/gates.py`
(`prod_r`, 2-year screen), Workbench validation, seat-fill backtests, the live runner: grep finds no restriction
term on the code branch. All fill a restricted short like any other short (bar open / quote + slip), i.e. the
"open fill" this audit re-scores to, so none of their numbers carries the HIGH-fill inflation.
The known gap is the opposite one — they (and the paper broker) fill shorts a real book might not:
paper filled 200 of 1,779 short trades (11.2%, one account, Live 2026-10-06..12-23) in proxy-restricted names,
157 at or under the bid (research/kestrel/KNOWLEDGE.md, KH-16, 2027-01-01). Already open with the owner / queue:
MB-PROP "SSR flag on every short in backtests" (research/owner_inbox/OPEN_ITEMS.md line 47, owner undecided),
Explorer B28 (audit of Live restricted shorts, open) and B73. **No new Board card from this audit**: nothing on a
live or admission path uses the flawed rule; B28 is the right home for the live-record question and is not repeated.

## 2. What relied on the HIGH fill
| study | headline as published | status |
|---|---|---|
| GW7 post-hoc lead EG-BIGDN | n 125, +0.536R, w/o best +0.460, day t 2.99 | already re-filled by GW15: open **+0.097** (n 141, w/o best +0.045, share 55%, w/o top 2 +0.006, day t 1.31, CHECK -0.006); low -0.098. KILLED. |
| GW7 PROPOSALS item 2 (EG-BIGDN forward shadow + backlog-ready row `gw7-eg-bigdn-short`) | quoted +0.536R | **withdraw.** The row was never added to research/backlog.jsonl (checked: 0 hits). |
| GW7 A-short = EARN-ODD retest (Board card EARN-ODD, OPEN_ITEMS line 114) | -0.007R; restricted leg +0.102 vs rest -0.110 | re-scored below; answer "no edge" stands, stronger |
| GW7 B-short, C-short | -0.012 "debatable"; -0.046 "really bad" | re-scored below |
| GW7 09:51 population control, short with the gap | +0.019 | by-product below: -0.097 at open |
| GW14 EARNCAL (earncal/NOTES.md, `exp_bigdn_trades_1p9pct`) | expected EG-BIGDN trades per week at a 1.9% rate | calendar unaffected; the EG-BIGDN count column is moot |
| Move Hunt OD-D (2-year screen, +0.092R VALIDATE; restricted leg +0.109 vs +0.008) | research/movehunt_1209/VERIFY.md | NOT affected: lab frames fill at the bar close for every short, no HIGH fill |
| Ledger entries / admissions / config / docs/live | — | none (grep of research/ledger.jsonl, backlog.jsonl, config/: 0 hits) |

GW7 long configs (A/B/C-long) never touch the line and are unchanged.

## 3. Re-scores (2-year backtest; engine GW7 earngo2.py + ULT-28 cost_R; avg R after costs)
| config | fill | n (days) | avg R | w/o best day | best-day share | w/o top 2 | day t | FIT / CHECK | gross | label |
|---|---|---|---|---|---|---|---|---|---|---|
| A-short EG-CONT | HIGH (GW7) | 557 (199) | -0.007 | -0.025 | n/a | -0.040 | -1.25 | +0.051 / -0.036 | +0.057 | meets top-10 std (T1) |
| | **OPEN** | 555 (199) | **-0.039** | -0.057 | n/a | -0.072 | -1.91 | +0.020 / -0.068 | +0.023 | **no longer meets it**; no edge |
| | LOW | 549 (198) | -0.082 | -0.100 | n/a | -0.115 | -2.72 | -0.025 / -0.110 | -0.021 | really bad |
| B-short EG-FAILFADE | HIGH (GW7) | 352 (159) | -0.012 | -0.033 | n/a | -0.052 | -1.12 | +0.124 / -0.065 | +0.054 | debatable |
| | **OPEN** | 351 (159) | **-0.046** | -0.067 | n/a | -0.086 | -1.71 | +0.074 / -0.092 | +0.018 | debatable, weaker (not "really bad": FIT > 0) |
| | LOW | 351 (159) | -0.077 | -0.098 | n/a | -0.115 | -2.26 | +0.044 / -0.125 | -0.015 | really bad |
| C-short EG-GAPFAIL | HIGH (GW7) | 567 (189) | -0.046 | -0.062 | n/a | -0.073 | -0.74 | -0.032 / -0.053 | +0.012 | really bad |
| | **OPEN** | 567 (189) | **-0.050** | -0.066 | n/a | -0.076 | -0.76 | -0.032 / -0.059 | +0.008 | really bad (only 10 restricted trades) |
| | LOW | 567 (189) | -0.052 | -0.068 | n/a | -0.079 | -0.78 | -0.032 / -0.062 | +0.006 | really bad |
(best-day share is n/a where total R is negative.)

Restricted leg vs the rest (same run):
| config | fill | restricted: n | avg R | w/o best | share | w/o top 2 | day t | not restricted: n | avg R | day t |
|---|---|---|---|---|---|---|---|---|---|---|
| A-short | HIGH | 270 | +0.102 | +0.086 | 17% | +0.071 | 1.13 | 287 | -0.110 | -3.04 |
| A-short | OPEN | 268 | **+0.037** | +0.021 | 45% | +0.006 | 0.44 | 287 | -0.110 | -3.04 |
| A-short | LOW | 262 | -0.051 | -0.065 | n/a | -0.081 | -0.74 | 287 | -0.110 | -3.04 |
| B-short | HIGH | 128 | +0.146 | +0.106 | 30% | +0.068 | 1.60 | 224 | -0.102 | -1.86 |
| B-short | OPEN | 127 | +0.054 | +0.012 | 80% | -0.027 | 0.83 | 224 | -0.102 | -1.86 |

By-product, 09:51 population control, short with the gap: HIGH +0.019 (n 602) -> OPEN -0.097 (n 624, w/o best
-0.113, w/o top 2 -0.129, day t -0.76) -> LOW -0.194 (day t -2.13). Random twins (still flattered by hindsight):
A-short +0.122 -> +0.076, B-short +0.169 -> +0.123.

### Reading (per PREREG)
- **A-short / EARN-ODD: "no edge" stands and is firmer.** The label changes: it no longer meets the top-10 standard
  (pooled -0.039 vs the -0.0383 floor; CHECK -0.068 vs -0.0464). About 0.03R per trade of the published number was
  the fill. The restricted leg's +0.102 shrinks to +0.037 with day t 0.44 and 45% of its R on one day, and turns
  negative at the adverse bound: "the gain lives in names already down 10%" is two-thirds fill artefact and the rest
  is not distinguishable from zero. Direction of the split is unchanged (restricted names still lose less than the
  rest, -0.110), which fits a gap-size effect — but there is nothing tradable in it.
- **B-short:** same pattern, stays "debatable" on the letter of the rule (FIT positive), CHECK -0.092; no parent, not admissible.
- **C-short:** unchanged (fades of UP gaps are almost never restricted).
- **GW7's "the trigger adds nothing vs the 09:51 population" needs a correction on the short side:** at the open fill
  the A-short trigger (-0.039) is better than the population (-0.097), because the population is 2/3 restricted names
  whose HIGH fill had flattered it. Both are negative after costs; no proposal follows.
- Optimistic note: the long-side GW7 findings, every ULT-28 result, and all engine-based evidence (replay, shadow,
  2-year screen, Workbench) are untouched by this flaw — the clean-up is two files.

## 4. Proposed fix (research tool = housekeeping; shown here only, nothing applied)
```diff
--- a/research/bdi/greenweek_0102/earngo/earngo2.py
+++ b/research/bdi/greenweek_0102/earngo/earngo2.py
@@ -145,7 +145,10 @@ def entry(j, side, stop, rule, kind, trig_i):
             ssr = bool(side < 0 and (ev.ssr_prev or ssr_cum[max(trig_i, 0)]))
-            e = H[j] if ssr else O[j]
+            # A restricted short rests above the bid and is filled when buyers lift it. The minute HIGH is the BEST
+            # price for a short (and shrinks risk to the stop), never a conservative one. Base = the open (what an
+            # unrestricted order gets); SSR_FILL=low gives the adverse bound. Report the restricted leg separately.
+            e = (L[j] if SSR_FILL == "low" else O[j]) if ssr else O[j]
@@ -197,3 +200,3 @@
             ssr = bool(sd < 0 and (ev.ssr_prev or ssr_cum[j - 1]))
-            e = H[j] if ssr else O[j]
+            e = (L[j] if SSR_FILL == "low" else O[j]) if ssr else O[j]
--- a/research/bdi/greenweek_0102/bigdn/bigdn.py
+++ b/research/bdi/greenweek_0102/bigdn/bigdn.py
@@ -101,2 +101,2 @@
             elif ssr:
-                e = H[j:j + 3].max() if fmode == "ssrx" else H[j]
+                e = L[j:j + 3].min() if fmode == "ssrx" else O[j]     # harsh = worst price for a short, base = open
```
(`SSR_FILL = os.environ.get("SSR_FILL", "open")` at module top.) Since both studies are closed (no admission, lead
killed), the cheaper housekeeping is a one-line banner at the top of GW7's NOTES.md / PROPOSALS.md pointing here and
to GW15, and leaving the scripts as the record of what was run. Either is a research-tool change: no owner decision.

House rule worth adding to research/kestrel/KNOWLEDGE.md section on short rows (coordinator's call, housekeeping):
"Never price a restricted short at the bar high. Either drop restricted rows (as mcf/strategies/research_setups.py
does), or fill at the open and show the restricted leg apart with a bar-low adverse bound."

## 5. For the coordinator (no owner decision needed)
- Board card EARN-ODD: answer text should read "retested at 1-minute with open fills: -0.039R (555 trades, day t
  -1.91, CHECK -0.068); restricted leg +0.037, day t 0.44 — no edge", and must not point to EG-BIGDN as a live lead.
- GW7 PROPOSALS item 2 (EG-BIGDN shadow) is withdrawn by GW15 + this audit; do not add `gw7-eg-bigdn-short` to the backlog.
- Minor label note (not re-scored): ULT-28 `cost_R` charges a flat +2c on stops, not LR8's max(2c, 4 bp); GW7 / GW15
  call it "LR8 basis". Effect is small and the same sign as this audit (results slightly optimistic).

## Rule-change context
Backtest on one fixed chassis, no live rule inside it. Live: 4-day earnings blackout (owner 2026-10-07) in force
throughout; EARN-CLOSE (owner 2026-11-19) withdrew the earnings exception; ARENA rulebook from 2026-12-02. None of
the re-scored configs can be admitted under those rules, and none is proposed.

## Files
PREREG.md, rescore.py (one-line switch around GW7's file; `python rescore.py OUT {high|open|low} build|score`),
rescore.json (all numbers above).
