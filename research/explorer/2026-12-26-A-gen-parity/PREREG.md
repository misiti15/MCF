Educational only — not financial advice

# A13 pre-registration: does the Setup Generator account make its setups quieter? (Explorer-A, 2026-12-26)

**Question.** Generator-made (GEN-*) setups seated in the Setup Generator account (`gen`) signal on fewer days than GEN setups seated in Testing A-H.
Is that because of WHICH setups sit there (selection), or because the account itself loses signals (operational)?

**Known before writing (not blind).**
- Live, 12-02..12-22: signal-day rate 0.348 (440 setup-days, 34 setups) in `gen` against 0.412 (934 setup-days, 92 setups) in Testing A-H, gap -6.4 points.
  The 0.305 in the topic comes from A1's halt-excluded count. My own quick count with `sig_halted` rows removed gives 0.316. Active-day rates 0.248 and 0.349.
- Halted rows in `gen` on five dates: 12-09, 12-10, 12-11, 12-14, 12-15 (3 to 10 setups each). Halted signals ARE journaled, so the halt hits trades, not signal rows.
- A11: `gen` left 4.6% of trigger moments unevaluated against 6.3% overall, so a large operational loss is unlikely.
- Frozen settings of 12-22, `gen` against Testing E: only `live.lab_refire: False` (absent = False elsewhere) and two rotation values differ in the frozen file.
  In the base config the closed + open R latch and the scaled halt cover Testing A-H and not `gen`.
- 76 GEN setups have sat in more than one account since 10-19; I saw a table with their raw rates per account (different dates, not comparable as is). Many look higher after leaving.
- Nothing has been recomputed under swapped settings, and no offline rate has been split by group.

## Population
- **Main:** the 1,374 GEN setup-days seated 12-02..12-22 (non-inferred seats, Graveyard out): 440 + 934. Second: the same to 12-24 (half day; A11's class 0 days dropped).
- **Signal-day** = at least one Live journal row (any status) or a trade that day. **Trigger-day** = the offline recompute finds an emitted trigger on a tradable name in the window.
- GEN copies tuned on the Workbench (`-WB`) count as GEN, shown separately too.
- Sources: `../2026-12-24-A-seat-use/data/`, frozen `setups/<date>.json`, universe, earnings and poll logs on each account's data branch, bar packs (12-02 and 12-15 refetched in full).
  Recompute = A11's code (`../2026-12-26-A-no-signal-day/`). Replay = A12's rig (`../2026-12-26-A-silence-journal/rig/`), real runner, cached maths.

## Tests and bars
| | Test | Source | Parity holds if |
|---|---|---|---|
| B1 | List every difference between `gen` and Testing A-H in frozen config, base config, workflow and runner code; class each: can it change whether a signal ROW exists? | code | list only; an unlisted one found by the verifier = missed |
| B2 | **Account swap.** Every main setup-day recomputed with its home account's inputs and with each of the other 8 accounts' (universe, earnings list, breadth population, exits / live defaults, setup's own block kept) | Offline | trigger-day status changes on <= 1% of `gen` setup-days (mean of 8 swaps), worst swap <= 2%, net rate shift <= 1 point |
| B3 | **Poll swap.** The same with each account's recorded poll times and late names (would the trigger have been evaluated?) | Offline on Live poll logs | `gen` polls against the mean of the others: net shift <= 1 point |
| B4 | **Capture.** P(Live signal-day given trigger-day), `gen` minus other GEN seats | Live / Offline | >= -2 points, 95% session-cluster lower limit >= -4 points |
| B5 | **Explained.** Offline trigger-day gap (own inputs, no account loss) as a share of the Live gap | Offline / Live | >= 80% |
| B6 | **Crossover replay.** `gen` lineup on 12-08, 12-10, 12-18, 12-22 and Testing E's lineup on 12-08, 12-22, each under its own settings and under the other's (halt, latch, live block, rotation; setups, universe and polls kept) | Session replay | seats whose signal-day status differs <= 1%; setup + name pairs with a row in only one arm <= 2% |

- **PASS = parity: it is selection, B2-B6 all hold.** **FAIL = the account itself costs >= 2 points of signal-days** in B2, B3, B4 or B6 (outside its uncertainty).
  Anything else **PROMISING** (say what is open). Either way the topic is answered; the verdict is on the account, never on a setup.
- Days for B6 chosen now: not after a cut bar file (12-03, 12-16), not a half day, one halt day (12-10).

## If it is selection, what kind? (described, no bar)
- S1 **Same-days panel:** all GEN setups seated anywhere in the window recomputed on ALL 17 sessions with one set of inputs. Splits the gap into setup mix and day mix.
- S2 **Who leaves?** Live rates BEFORE leaving, leavers against stayers over the same sessions, for each move wave (11-16, 12-10, 12-15 and others found). Permutation by setup. Also the written reason for each wave (ledger).
- S3 **Movers, before and after,** each setup its own control, against the change in setups that didn't move over the same dates. Offline trigger rate as a second control where packs exist.
- S4 What the seats look like: gate type, window, side, ADV floor, age, screen's expected trades per day. One regression or matched comparison, fixed as: signal-day on (gen seat) + market-condition column + window + side, session-clustered.
- S5 **From signal to active day:** the rest of the active-day gap (0.248 against 0.349) split by reason (halt, latch, cost, spread, borrow...). Counts only.

Planned configurations: B2 1, B3 1, B4 1, B6 1, S1-S5 5 = 9. Extras are labelled [added] and counted.

## Not allowed (rule 26 and others)
No R what-if of the halt, no proposal to loosen a gate, bench or trim quiet setups, move seats, or change polling. No early verdict on any setup. No locked block, no orders.
Rule changes in the window: ARENA 12-02 (halt -20R, latch -2R), HALT-SCALE-1202 from 12-03 (Testing A-H only), lineup changes 12-07, 12-09, 12-10, 12-15, 12-17, 12-21.
