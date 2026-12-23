# ROUND 4 / KNOWNANSWER: leak-free engine, known-answer children, intent + gate + book-tax yardstick

*Educational only, not financial advice. Research only: no orders, config, setup or exit changes, no PRs. Nothing was
written in /home/user/MCF. The code ran from a `git archive` copy at decafa46d4 (in `wt/`, now deleted). The locked
block was never read. Costs are LR8 throughout. Engine labels: **FASTSIG-KA** is this round's quote-blind engine,
**FASTSIG-LEAK** is the same engine fed every recorded quote (the round-3 setting), and **Live** is journal run 1.*

PREREG.md was written before any scoring. Addenda A and B were written before any output was read, and Addendum C after
the calibration score but before the hold-out. The hold-out was scored once.

## Setup
- **Window:** 23 sessions, 11-17..12-18. Tasks are non-Graveyard parent-account-sessions where the setup was enabled
  in that day's frozen setups (1,481 tasks; 96 lab parents; orb20_a and intraday_momentum cannot run in FASTSIG).
  Graveyard is out of the cover: no leak-free symbol source existed for it, so it was cut for time (Addendum B).
- **Engine:** the frozen r3 stack (FASTSIG v1.1, capsule universe and flags, as-traded config, poll log, O2 frozen
  book), then T2g, E3r and VA (-0.036R). Three things are new:
  - **Recorded quotes only from OTHER setup families.** The setup's own quotes, and those of its -FD / -WB / -RQ
    twins, are dropped (15,842 dropped, 472 used).
  - **Otherwise the Alpaca SIP NBBO as of the decision second** (17,123 lookups).
  - **The E3r dated-ETB list is rebuilt leaving the setup's own family out.**
- **Speed path:** each task ran only on symbols where a leak-free engine source (the as-traded Session replay, or
  earlier FASTSIG runs) had signalled that setup. Checked on 5 tasks: 0 signal differences and identical R compared
  with the full prefilter.
- **Children (grammar G-KA1):** each parent gets 18 single gates plus 6 seeded two-gate pairs. The gates cover
  decision time window, prior-close price, ADV, ATR%, gap, SPY return since the open, and ETF vs stock. Exits are
  unchanged. Admission is blind, using engine counts only: at least 10 trades, keeping 10-90% of the parent's trades.
  - Result: 212 calibration children (of CAL16) and **742 hold-out children (of 72 hold-out parents)**, 218 of them
    GEN-like.
  - Live truth is the parent's own live signals and lots that pass the gate, with real fills, latch and book.

## Hold-out results (scored once, FASTSIG-KA, scope all, 23 sessions)

| population | signal identity (match / extra) | gate identity | lot match / extra (old B1) | setup bias, all trades [95% CI, parent cluster] | trade-wtd | matched | Pearson | sign | near-zero sign |
|---|---|---|---|---|---|---|---|---|---|
| **children of hold-out parents (732 scored)** | **98.2% / 1.24%** | 91.3% | 89.6% / 11.6% | **-0.0059 [-0.022, +0.011]** | -0.0075 | -0.0185 | **0.955** | **92.5%** | 80% (237) |
| GEN-like children (215) | 99.2% / 1.54% | 90.8% | 89.9% / 9.7% | -0.0033 [-0.037, +0.039] | -0.021 | -0.033 | 0.959 | 94.4% | 81% |
| hold-out parents (73 scored) | 97.8% / 1.39% | 91.4% | 89.0% / 12.0% | -0.0051 [-0.025, +0.015] | -0.012 | -0.021 | 0.963 | 94.5% | 83% |
| calibration children (209) | 97.2% / 1.87% | 92.1% | 87.4% / 17.4% | +0.0108 [-0.022, +0.048] | +0.010 | -0.009 | 0.900 | 88.5% | 84% |

**Pre-registered pass test on the child hold-out: 3 of 5 parts pass.**
- Signal identity (>= 95% with <= 2% extra): PASS.
- Gate identity (>= 95%): FAIL at 91.3%.
- Setup bias (within ±0.01 and never optimistic at the 95% upper CI): FAIL. The point estimate is inside the band, but
  the upper CI is +0.011.
- Pearson (>= 0.9): PASS.
- Sign (>= 90%): PASS.

GEN-like children score the same way.

**Book-as-tax score:** the engine's book-free average R plus the live-fitted tax for the setup's cells (cell3,
selected on calibration). On the hold-out children:
- bias -0.0018 [-0.019, +0.018]
- Pearson 0.946, sign 92.5%
- live average R falls inside the 80% interval for 91.8% of children and inside the 95% interval for 97.1%

**Verdicts on the hold-out children**, engine vs live:

| rule | agreement | false PASS | note |
|---|---|---|---|
| C3-BAR2 shrunk | 99.3% | 0 of 714 live-bad | |
| Sign of avg R w/o best day | 95.2% | 19 of 655 | |
| FOOTRACE exit | 98.6% | | 7 of 17 live exits missed |

**Filter effect** (how much a child's average R differs from its parent's, engine vs live): Pearson 0.90. On the 374
children where the live difference is larger than its standard error, the engine gets the direction right 97.6% of the
time.

## What the leak was worth (24 baseline parents, same sessions, same engine)

| | gate identity | lot match / extra | setup bias |
|---|---|---|---|
| CAL16, LEAK | 98.4% | 94.4% / 10.6% | -0.002 |
| CAL16, KA | 92.2% | 86.7% / 17.1% | +0.014 |
| OLD8, LEAK | 98.1% | 97.1% / 6.9% | +0.027 |
| OLD8, KA | 91.5% | 92.0% / 11.8% | -0.004 |

Signal identity is the same in both runs, because quotes do not change intents. Round 3's near-B1 numbers were
inflated by about 5-8 points of match because live's own quotes were fed back in.

## Where the old-B1 gap sits (hold-out children, share of live lots)

| cause | missing | extra |
|---|---|---|
| Spread gate (live passed and engine skipped, or the reverse) | 7.2% | 7.1% |
| Book | 1.0% | 3.4% |
| No signal in that bucket | 1.1% | 0.6% |
| Timing / fill | 0.8% | under 0.1% |
| ETB | 0.4% | 0.1% |
| Cost filter | | 0.3% |

So the engine's **intent is near-exact**, and most of what is left is **which quote the spread gate sees**:
- SIP as of the decision second agrees with live's recorded gate 90.4% of the time (19,326 sampled quotes).
- SIP as of the moment live actually fetched its quote agrees 97.7% (diagnostic, 4,000 rows).
- Live fetches its quote a median **51 s** after the decision, because orders in a poll go out one after another.
- Modelling that queue delay is the obvious next fix.

The book binds on 21% of setup-days and carries 39% of the absolute R error.

## Speed (B4), measured on a shared box (load 12-20 on 4 cores)
- Symbol-superset path: mean 17.4 s wall (median 9.7) and mean 3.8 CPU-s (median 2.3) per setup-session, so about
  17 min wall for 60 sessions.
- Full-prefilter path, as a brand-new setup would run: 12-55 s per setup-session on 5 timed tasks, so
  about 12-55 min for 60 sessions.
  - It also needs a shared per-session frame store: about 130 s per session, built once for every setup.
- A child costs milliseconds once its parent has run: 954 children scored in about 1.5 min in total.
- Only 23 faithful sessions exist today.

## Configurations
- Engine: KA (all parents) and LEAK (the 24 baseline parents).
- Post-process: VA only.
- Tax: cell3 and cell2, selected on calibration (cell3).
- One development run on 1-3 calibration days, for debugging only.
- SIP validation: one pre-registered row plus 2 diagnostic rows.

## Files
- PREREG.md
- out/score_KA_CAL.json, out/score_KA_HOLD.json, out/score_KA_OLD8.json, out/score_LEAK_CAL_OLD8.json
- out/final_table.json
- out/per_setup_*.csv
- out/taxscore_*.csv
- out/filter_effect_*.csv
- out/sig_by_day_*.csv (the nightly drift-check band)
- out/sip_validation*.json
- out/children_*.json
- runs_lfo/, runs_leak/ (engine outputs)
- scripts/: ka_lib.py (engine), drive_ka.py, keep_sets.py, features.py, live_prep.py, ka_score.py, ka_main.py,
  sip_validate*.py, final_table.py

**Nightly form:** each night, run the quote-blind engine on the session for the baseline parents, rebuild the
children, and compare signal and gate identity per parent with that day's live. Flag the night if the day's signal
match falls below the 23-session p5 (children: 85.8%) or extra rises above the p95 (12.8%); `sig_by_day_*.csv` holds
the band. This is a drift check that the fast engine still matches live code.
