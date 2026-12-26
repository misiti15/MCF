Educational only — not financial advice

# A12 pre-registration: the silence journal (Explorer-A, 2026-12-26)

**Question.** When a seated setup has a silent day, the journal can't say why. Can the live runner write ONE true end-of-day reason per silent
seat, without changing any decision and at almost no cost? **Design only.** The deliverable is a specification plus a prototype patch that is
run on recorded sessions in **Session replay**. Nothing is merged, no config / setup / workflow is touched.

**Known before writing (not blind).** A11 classed 1,564 silent setup-days offline (931 gate off, 395 pattern absent, 99 never together, 18 missed) and found 6.3% of trigger
moments never evaluated. Runner code read before writing: `runner._step`, `_enter`, `LabStrategy.eligible / generate`, `build_strategies`. Idea from that reading, untested:
a lab setup rebuilds the whole day's mask at every decision, so a trigger on an earlier bar that no poll decided comes back as a signal with an old `bar_index`
and is thrown away without a row. The runner may already hold the evidence of A11's leak. Three baseline replays were started to measure run time; only the time was read.

## Deliverables
1. **Catalogue** of every place a seat, a name or a signal is dropped without a journal row, from config load to the order (file:line, condition, how often it can happen).
2. **Reason list**: few, plain, mutually exclusive, in a fixed order of precedence; each fact names the code that sees it.
3. **Prototype patch** (scratch checkout only; the diff is saved in this folder) and one small end-of-day file per account.
4. Size, poll-time and code cost. Which reasons can be known while trading and which need the nightly offline split (gate off / pattern absent / never together).

## Data
Session replay of recorded sessions through the real runner (`mcf.replay`, frozen setups, recorded poll times, late bars and quotes, params_v2). LR8 / R not used: no R, P/L or what-if is scored.
- **Development days** (free to look at): explore1 12-07, testingd 12-22.
- **Test account-days, fixed now, scored once after the prototype is frozen (its hash saved first):** explore1 12-04, testingf 12-03, testinge 12-09, testing 12-10,
  testing2 12-11, gen 12-16, testingd 12-18, livelab 12-24 (half day), explore1 12-14 (19-minute polling gap). Seven were picked because A11 found a missed day, a gap or
  a half day there, so rates on them are NOT typical. Testing H is left out: the replay loads its wrong account file (A2).
- Reference: A11's classes (`t1_classes/classes.csv.gz`, `t2_trace/missed_days_final.csv`) and the Live journal rows already on this branch.

## Bars
| | Test | Needed |
|---|---|---|
| B1 | An independent second reading of the code finds drop places the catalogue lacks | 0 that are reachable and would change a reason |
| B2 | Silent seats that get exactly one reason; share "unknown" | 100%; <= 1% |
| B3 | Reason agrees with A11's class on setup-days silent in both Live and replay (mapping frozen before scoring; A11 "not tested" left out but counted) | >= 95%, and every A11 missed day on the test days named as a lost trigger or as its listed cause |
| B4 | Signals, trades and order of decisions with and without the patch, all test account-days | identical, 0 differences |
| B5 | Cost: added time per poll; file size; extra data requests | <= 1% of the live poll cycle, <= 50 kB per account-session, 0 |
| B6 | Faults injected on purpose (>= 10 kinds, list fixed before the run: module that can't load, missing context column, stale data, kill switch, late start, failed fetch batch, no eligible name, unusable stop, exception inside a setup, restart in mid-session) | each named rightly, no false reason on the untouched seats |
| B7 | Lost triggers: against a full-day recompute of the masks minus what the replay evaluated | recall >= 90% (setup + name + bar), false alarms <= 5% |

- **PASS** = all seven. **PROMISING** = B4 and B6 hold and at most one other fails. Otherwise **FAIL**. The verdict is on the design, never on a setup.
- Exact mode (no replay fast path) must be used wherever the fast path would skip the code being tested; say which runs used it.

## Not allowed
No change to a decision, gate, threshold, poll time or late entry (rule 26: no latency project). A silent seat is never a reason to bench or trim. "Lost trigger" is a count, not lost R.
Overlap: A41 (price on every refusal) covers rows without a price; this covers seats without a row. Planned configurations: 1 prototype, at most 3 development revisions.
