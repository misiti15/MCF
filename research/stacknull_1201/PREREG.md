Educational only — not financial advice.

# STACK-NULL pre-registration (written 2026-12-01 ~22:45 UTC by the BDI daily run, before any 12-02..12-15 session exists)

Source: consultant check-in 2026-12-01 (research/owner_inbox/2026-12-01.md, "## Consultant", one action). BDI writes the
pre-registration only, to coordinate with the consultant; the consultant (or the run it names) scores it. Research only:
no config, setup, exit, assignment, decisions.json, backlog or ledger change. Nothing here is scored tonight.

**Question.** When a setup adds a lot in a name where it already holds an open same-side lot (a "stack lot"), do those
lots lose more than their **size share**? Last week L3REFIRE-1127 showed that "first lot only" for L3 acts as a size
cut (a constant cut of the same size did better, research/l3refire_1127/REPORT.md), so a matched random null is needed
to separate an edge (stack lots are worse trades) from size (fewer lots of a losing setup).

## Prior results flagged first (RESEARCH_RULES 26, STOP2 item 1)
- Cross-setup structural caps are on the STOP2 list: W7-NOCAP STACK1 (one open Primary lot per symbol, all setups)
  cost L3 −15.0R; sat1024 G1 (one lot per symbol, Primary-wide, 2-year) failed; L3REFIRE-1127 (7 configs) found no
  pass, its best rule FIRST1 a LEAD that did not beat a constant cut. This study is run because the owner's consultant
  asked for it with new evidence (12-01 REF / MWH 3-lot L3 stacks −7.39R on 6 lots; OMC held by RW3 and RW5, −2.18R;
  Primary since 10-23: L3 stack lots −0.109R vs +0.034R, RW3 −0.291R vs −0.015R, RW5 +0.053R vs −0.092R). It is a
  measurement under the new ARENA rulebook, not a proposal; a pass would still go through BESPOKE_ENTRY_RULES /
  the backlog gates and the owner.

## Data (frozen)
- Sessions: **2026-12-02 .. 2026-12-15** (10 sessions, Epoch 4 / ARENA rulebook, PR #282). Only rules-clean sessions
  count (the ARENA scorecard's flag); excluded sessions are listed. Scored **once**, after the 12-15 close.
- Accounts: the 9 non-Graveyard accounts (Testing H = ex-Primary, Testing G = ex-On Deck, Testing A-F, Gen); live
  journals `journal.db`, run 1, from their mcf-data* branches (git show, read-only). Workbench / shadow rows excluded.
- R: trade R after costs, `mcf.costs.with_cost_r` (LR8 basis), i.e. per-lot R, which is size-free; account R
  (0.125% of equity) is reported next to the totals as display only.

## Definitions
- **Stack lot (config a, SN-A):** a lot whose entry time is strictly inside the open interval [entry, exit) of an
  earlier lot of the **same setup, same symbol, same side, same account**. The first lot of each run is not a stack lot.
- **Twin-stack lot (config b, SN-B):** SN-A, plus a lot entered while an earlier same-side lot in the same symbol and
  account is open in a **twin** setup. Twin = same `mcf.execution.risk.twin_key` after also stripping copy tags
  (`-WB<n>`, `-RQa-<n>`, `-FD`), plus the gap-down pop-fade pair `RW3-gapdn-rsi5pop-flowsell-short*` /
  `RW5-heat30-flowsell-rsi5pop-gapdn-short*` as one twin group (gb-1019, the OMC case). The earliest open lot keeps;
  the later one is the stack lot.
- **Config effect dR:** journal replay that drops the stack lots (dR = − sum of their R). No refill, and no change to
  later −2R stop / −20R halt timing (journal-only; disclosed as a limitation; run_id=2 what-ifs of signals blocked by a
  stop that would not have fired are reported descriptively, never in the score).

## Null (the test)
- **Matched random null:** for each setup-day (account × setup × session) with k stack lots, remove k lots uniformly
  at random from **all** that setup-day's lots; 2,000 draws, seed 1201. Per draw the same dR sum.
- Selection value **SV = dR_config − mean(dR_null)**, by session; percentile of dR_config in the null distribution.

## Pass (all must hold, per config; N = 2)
1. dR_config ≥ the null's **95th percentile** (pooled over the 10 sessions).
2. Day-clustered paired t of the per-session SV ≥ **2.33** = max(1.5, sqrt(2 ln N_lineage)), N_lineage = 15
   (L3REFIRE 7 + sat1024 3 + W7 STACK1 / SYM1 2 + gb-1019 1 + these 2).
3. SV without its best session > 0, and the best session < 50% of total SV (`1 day` rule).
4. Per setup with ≥ 3 stack lots: ≥ 60% of setups improve (SV > 0), and no single setup loses more than 3R of SV.
5. Keeps ≥ 70% of all lots.
Anything else = FAIL or, if 1 and 3 hold but 2 does not, LEAD (forward only, no card).

## Reported (every config, every result)
- Per setup and per family (L3, RW3/RW5, MF, CWT, GEN, NS, NM, ULT, other): stack lots n, avg R vs the setup's other
  lots, SV, improve / worse counts and the R sums of each (owner remedy rule 2026-11-05).
- **Top-30 setups separately** (the top-30 list in effect that session, `docs/live/c20.json` at the session's commit).
- By account, by side, by session; account R next to trade R; rule changes inside the window from research/ledger.jsonl.
- Configs counted: **2** (SN-A, SN-B), added to the cumulative count when scored (not tonight).

Educational only — not financial advice.
