Educational only — not financial advice

# FASTVAL-1222: can we test setups much faster with near-100% accuracy to live?

Research only. No orders, config, setup or exit changes, no PRs. The locked block (2024-11-01..2025-02-28) was never read. LR8 costs are in every number. Engines are named with the glossary terms (Live, Shadow, Session replay, 2-year backtest), plus FASTSIG / FASTSIG-KA (the new lone-setup engine built in this project). Rules in the window: ARENA from 12-02 (one rulebook, −2R per-setup stop, 400 slots, burst brake), HALT-SCALE-1202 from 12-03. Live trades before and after 12-02 were shaped by different book rules, so every method is scored on the same sessions as the live trades it is compared with.

## 1. Verdict

**No method reached "near 100% to live" on all four bars. We can now score one new setup about 100x faster than before, and on the same sessions it agrees closely with live, but it does not forecast a setup's later live results — and nothing can over this window, because live does not predict itself.**

- **Faster:** FASTSIG-KA (round 4) scores ONE setup alone in about 10-24 s per session (13 s median), so 60 sessions take about 15-25 min, against about 11 h for today's Session replay run alone. Low-liquidity setups (1M ADV floor) need a bigger shared frame store and take about 48 s per session.
- **How accurate (leak-free, 73 hold-out setups, same 23 sessions as live):** per-setup avg R correlation with live 0.96, sign right on 95%, setup bias −0.006R (95% upper bound +0.011R, so it misses "never optimistic" by 0.001R). Same-setup/same-symbol/same-5-min signal match 98.2% with 1.2% extra. Real trade match is only about 89.6% with 11.6% extra, mostly because live fetches its spread-check quote about 51 s after the decision.
- **Forecasting:** 0. A setup's live record before a date predicts its live record after it with Pearson 0.14 (split-half 0.05); replay and FASTSIG add nothing measurable (dAUC +0.010, CI −0.027..+0.087). About 90% of new generator setups end up losers, so every kill screen we built only ties "kill everything".
- **Cost:** $0 extra vendor spend. Running it nightly on GitHub Actions is free for about 20 setups/night; about 100 setups/night over 60 sessions would be roughly $400-600/month of runner time (estimate).
- **The real blocker is data, not compute:** only 23 sessions (11-18..12-21) have every input live used. 60 faithful sessions arrive around mid-February 2027, and only if each session's inputs are archived nightly (CAPSULE spec, needs your yes).

## 2. Baseline: setups, split and today's tools

**24 baseline setups**, picked from the 130 setups with ≥ 15 live sessions by percentile(sessions) + percentile(live trades), good and bad alike, with family caps (RW 4, CWT14 4, MF 3, GEN 3, L3 2, ST 2, NS 2, others 1) and no parent with its own -FD/-WB twin. 9 long / 15 short, 9 with live avg R > 0, 18-49 sessions, 42-1,356 lots each (7,875 live lots, 10-06..12-21). Graveyard-only setups (CWT14-failbrk-orl-p05-long, heat_fade_*, CWT12-coil-k4-long, LIQ-*) were left out because replay and shadow could not be measured on them.

**Split** (seed 20261222): 16 calibration setups (5,737 lots) and 8 hold-out setups (2,138 lots; nobody tuned on them): RW5-heat30-flowsell-rsi5pop-gapdn-short-FD, RW1-gapdn-bounce-flowsell-short-FD, ST4-emadn-long-am-t1s05-FD, NS4-pm-vwap-reclaim-oversold-short, L3-gap-slope-lowdist-FD, CWT14-failbrk-orl-p10-long-WB5, GEN-261020-09-…-holdtr-long, MF2-open-rsimidhi-flowsell-FD-WB3. Later rounds widened the hold-out to 75 (WIDE), 102 low-rep (EXT), 100 GEN, and 742 never-run "known-answer" children of 72 hold-out parents.

**Viability bar** (anchored to the effective-sessions rule):
- **B1** trade match ≥ 95% (same setup + symbol + entry within 2 min) with ≤ 2% extra trades.
- **B2** per-trade R bias within ±0.01R and never optimistic (later rounds: measured on ALL trades, not only matched ones).
- **B3** per-setup avg R Pearson ≥ 0.9 with live and correct sign on ≥ 90% of setups.
- **B4** a new setup scored over ≥ 60 past sessions in ≤ 1 hour.

**Today's tools** (all reported):

| Tool / split / scope | Match | Extra | R bias [95% CI] | Setup r | Sign | B1 | B2 | B3 | B4 |
|---|---|---|---|---|---|---|---|---|---|
| Session replay, hold-out / all | 93.2% | 10.7% | +0.036 [+0.021, +0.050] | 0.99 | 88% | fail | fail | fail | batched only |
| Session replay, hold-out / clean | 94.1% | 6.2% | +0.036 | 0.93 | 88% | fail | fail | fail | batched only |
| Session replay, calibration / all | 90.2% | 19.5% | +0.030 | 0.92 | 69% | fail | fail | fail | |
| Shadow (fills B), calibration / all | 93.2% | 43.8% | −0.045 | 0.96 | 100% | fail | fail | pass | forward only |
| Shadow, hold-out / clean | 95.4% | 4.6% | −0.058 | 0.92 | 75% | fail | fail | fail | forward only |
| 2-year backtest, 24 setups (different window) | – | – | level +0.061 | −0.06 | 63% | – | fail | fail | fast |

Key ceiling, measured first: live does not predict itself on other sessions (16 calibration setups: odd vs even sessions Pearson +0.18, sign 50%; first vs second half −0.12). A setup's live avg R has a day-clustered SE of about 0.117R against a 0.135R spread between setups. So B3 is only reachable as fidelity on the **same** sessions, and the 2-year backtest's ~0 correlation was predicting a different window.

## 3. Rounds

Charts: `charts/1_holdout_avgR_vs_live.png` (each approach's per-setup avg R vs live) and `charts/2_bars_by_approach.png` (pass / part / fail grid).

### Round 1 — post-process the existing Session replay

| Approach | Hold-out | Match | Extra | R bias (matched) | Setup r | Sign | Min / setup / 60 sessions | Bars |
|---|---|---|---|---|---|---|---|---|
| LP1: calibrated fill model + dated shortability | 8 | 93.2% | 9.4% | +0.0086 | 0.987 | 100% | 56 (batched ~20) | B2 matched, B3 all-scope |
| Pairlearn: learned −0.036R haircut + ETB lookup + latch | 8 | 89.2% | 8.3% | +0.0007 | 0.99 | 87.5% | 59 (batched) | B2 matched |
| Vendors: re-price with Alpaca SIP NBBO quotes | 8 | 93.2% | 10.7% | +0.008 | 0.99 | 87.5% | 59 (batched) | B2 matched, B3 clean |

- Finding: Alpaca paper fills sit exactly at the NBBO touch (median 0.0 bps on 3,103 pairs), so the replay's +0.03R optimism is a pricing error that the quotes API we already pay for removes at $0.
- Panel: skeptic — B2 counted only matched trades; across all trades the setup-level bias was still +0.033 to +0.047R; the three are one replay run on one window. BDI — reproduced the big losers almost exactly (L3-lowdist −0.697 live vs −0.648); a kill-only pre-filter at most. Mechanic — the replay clock (hh:mm:03, no latency) is not the live clock; the unused poll log and quote snapshots could close it.
- Next: replay on the inputs live saw (POLLTAPE), a lone-setup engine (FASTSIG), and a decision-level yardstick on a wide hold-out (VERDICT).

### Round 2 — live inputs, a fast engine, a new yardstick

| Approach | Hold-out | Match | Extra | R bias | Setup r | Sign | Min / setup / 60 s | Bars |
|---|---|---|---|---|---|---|---|---|
| POLLTAPE: re-time to the logged live poll + borrow snapshots + latch rebuild | 8 | 94.2% (clean 94.6%) | 4.1% (clean 2.01%) | +0.036 matched, +0.046 all | 0.985 | 87.5% (4/4 beyond 1 SE) | 56 (batched) | none fully; closest B1 yet |
| FASTSIG: real live-path code on only the symbols a setup can act on | 8 | 90.3% | 14.3% | −0.0016 matched, +0.024 all | 0.990 | 87.5% | **5-20 lone** | B4 pass (lone); B2 matched |
| VERDICT: judge decisions, not trades; replay −0.036R | **75** | 90.1% | 14.4% | +0.002 setup-level (all trades) | 0.976 | 96% | 57 (batched) | B3 pass, B2 pass for frozen VA (pre-registered variant −0.033, too gloomy) |

- Findings: the poll log picks live's deciding poll for 100% of 3,579 lots; live's decision-bar close equals the final stored bar on 99.8% of signals (so bar revisions are not a problem and a ~$199/mo receive-time data trial is **not** justified); re-timing removed 69% of "wrong bar" misses. FASTSIG reproduces 99.7% of replay signals with 0 matched R difference, about 100x faster for a lone setup. VERDICT: C3-BAR2 verdict agreement 100% (mostly base rate), FOOTRACE 97% (1 of 4 live exits missed); one replay session worth ~0.9-1.0 live (GEN ~0.6).
- Panel: skeptic — no pre-registered choice passes all four; Pearson inflated by the wide spread (|live| < 0.1R: sign 64%); one window. BDI — FASTSIG + VERDICT make a usable conservative loser-killer, not a winner-picker. Mechanic — inputs, not engine: priors live only in the evicting Actions cache, so only ~23 faithful sessions exist.
- Next: test forward decision value (WALKFWD), predict each setup's own replay error (ANCHOR), recover older sessions from git history (TIMEMACHINE).

### Round 3 — forward value, per-setup bias, faithful history

| Approach | Hold-out | Match | Extra | R bias | Setup r | Sign | Min / setup / 60 s | Bars |
|---|---|---|---|---|---|---|---|---|
| WALKFWD: does fast evaluation predict LATER live? | 209 rows (84-setup GEN stream) | 89.6% | 12.8% | −0.024 (pessimistic) | 0.99 same-session | 95% | 43 (loaded box) | forward test FAIL; B3 same-session |
| ANCHOR: predict each setup's own replay error (3 arms, leave-family-out) | 75 WIDE / 100 GEN | 89.5% | 14.4% | +0.009 WIDE (upper CI > 0), +0.057 OLD8 | 0.974 | 97.3% | ~9 | B3 + coverage pass; B2 fail somewhere |
| TIMEMACHINE: rebuild each session's live inputs from git, frozen stack, earlier window | 20 setups, 18 sessions 10-22..11-16 | 84.1% | 45% | −0.035 setup-level | 0.928 | 90% | 24 | 3 of 4 cross-time tests; B1 fail |

- Findings: forward — live before vs after a date Pearson 0.14, replay 0.00; pooled live+replay dAUC +0.010 [−0.027, +0.087]; pre-live FASTSIG AUC 0.47-0.51; ~90% of new generator setups later lose, so a kill rule's 91% precision equals the base rate (screen frees +118R, kill-everything +121R); fast tracks 83-100% later losers. ANCHOR — a setup's replay error correlates |r| < 0.13 with everything known before it trades, so it cannot be learned. TIMEMACHINE — recorded decision quotes are the biggest single input (off: match 99% → 88%, extra 2% → 23%); code before 10-27 cannot be reproduced; wrote CAPSULE_SPEC.md (~80 MB/session nightly archive).
- Panel: skeptic — TIMEMACHINE's 98.9% / 1.07% leaked live's own decision quotes (keyed to live's own decisions); WALKFWD is the most important result. BDI — the bottleneck is how few winners exist and how noisy live is, not evaluation speed. Mechanic — fills and timing solved; remaining gaps are the decision-quote clock, code era, decision-time shortability and the account book.
- Next: a leak-free test bed on never-run setups (KNOWNANSWER), noise reduction (CTRLVAR), evidence pooled beyond the setup (MECHPLATEAU).

### Round 4 — leak-free never-run test bed, noise, pooling

| Approach | Hold-out | Match | Extra | R bias | Setup r | Sign | Min / setup / 60 s | Bars |
|---|---|---|---|---|---|---|---|---|
| **KNOWNANSWER (FASTSIG-KA)**: quote-blind engine; 742 children that tighten 1-2 entry gates of a live parent, so their live truth is known exactly | 732 children / 73 parents | signal 98.2% (lots 89.6%) | signal 1.24% (lots 11.6%) | −0.0059 [upper +0.011] | 0.955 | 92.5% | 17 (keep_from path; full prefilter slower) | 3 of 5 pre-registered: signal, r, sign pass; gate identity 91.3% and bias upper CI fail |
| CTRLVAR: remove market-day and panel noise | 143 | – | – | adjustment shifts avg R 0.11R | 0.01 forward | 53% | seconds | fail all: SE cut 16% (needs 30%), false PASS 34% vs 20% |
| MECHPLATEAU: mechanism posterior + 20 one-step neighbours | 33 setups / 45 rows | – | – | – | 0.31 (plateau) | – | 62 CPU-s per candidate-session | fail: dAUC CI −0.33..+0.42 |

- Findings: removing the quote leak cost 5-8 points of lot match (round 3 was inflated). The spread gate is ~60% of the remaining trade gap: SIP at the decision second agrees with live's gate 90.4%, at live's actual fetch second (median 51 s later, orders go out one by one) 97.7%. The book binds on ~21% of setup-days and is priced as a tax interval (covers live 97% at 95%). Children verdicts: C3-BAR2 99.3% agreement, 0 false PASS of 714. CTRLVAR: setups fire on chosen day types, so centring on an average day destroys the edge (sign flips on 25%). MECHPLATEAU: 143 GEN setups sit in 133 mechanisms, so there is nothing to pool.
- Panel: skeptic — 98.2% is intent identity (same code on the same bars); children are subsets of ~80 parents; near-zero sign only 80%; the 17 min speed used a prefilter a never-run setup does not have. BDI — fidelity is solved enough, foresight is not; use FASTSIG-KA for throughput and structural checks. Mechanic — next fix is a per-poll queue-time model for the quote fetch; price the book as a tax; archive capsules.
- Round 5 was planned (QUEUECLOCK queue-time quotes; DEEPLADDER certifying the cheap 2-year engine and measuring whether any per-setup edge persists across months; NULLEXCESS R above matched null entries on the setup's own symbol-days) but **not run** in this project. The briefs are in section 7.

**Totals:** 4 rounds, 12 new approaches plus 3 of today's tools scored, 12 panel reviews (skeptic, BDI, mechanic each round). About 1,400 configurations scored on calibration or selection data (LP1 12, pairlearn 71, vendors ~17, polltape 504, FASTSIG 18, VERDICT 108, WALKFWD ~105, ANCHOR 114, TIMEMACHINE ~176, KNOWNANSWER ~9, CTRLVAR ~200, MECHPLATEAU ~59 plus ~650 neighbour definitions). Each hold-out was scored once with the pre-registered choice; every post-hoc number is labelled in its folder.

## 4. Best method and how it would plug into MCF

**Best partial: FASTSIG-KA** = the real live-path runner code (strategies, gates, exits, latch) run for one setup on a shared per-session "frame store", with the logged live poll clock (+55 s fill lag), dated borrow snapshots and the day's shortable flags, Alpaca SIP NBBO pricing for quotes it did not record itself, and the frozen −0.036R replay haircut. Code: `r2/fastsig/`, `r4/knownanswer/` and `r3/timemachine/` folders.

Flow (all research-side; nothing here changes trading):
1. Generator writes candidates (any number per day).
2. Nightly, once per session: build priors (2-7 min) and the frame store (40-233 s, ~33-53 MB), shared by every candidate.
3. Score each candidate alone on every faithful session: ~13 s median per session (CPU 2-13 s). 60 sessions ≈ 15-25 min; 20 candidates/night fits free GitHub runner time.
4. Output per candidate: avg R after costs with a book-tax interval, trades per session, share of trades that land on existing setups' tape (duplicate check: e.g. RW1 sits 83% on RW7/RW5 tape), how often it binds the book.
5. Testing seats: candidates still enter through the existing admission rule. Safe uses: drop **dead** setups (never trade) and **near-duplicates** of setups already seated (both are structural, not a forecast). A loser kill (replay avg R ≤ −0.10 over ≥ 10 sessions: 96% precision, 85% recall in VERDICT) is a rule-26 early-kill item and adds nothing over the ~90% loser base rate, so it is **not** recommended.

**Effective-sessions rule (config/effective_sessions.json):** a calibrated replay session earns 0.35 at ≥ 98% held-out match with ≤ 2% extra and R bias within ±0.01R never optimistic, 0.2 at 95-98%, 0 below 95%. FASTSIG-KA measures 89.6% lot match (98.2% only at signal level) with a bias upper bound of +0.011R, so **under today's rule it earns 0**, the same as now. Statistically one replay session is worth about 0.9 live sessions (GEN about 0.6; 60 replay ≈ 36-48 live), but WALKFWD shows that more same-window sessions do not improve forward verdicts. Recommendation: keep the weight at 0; any change needs your yes.

## 5. Vendor and paid options

| Option | Approx. monthly cost | Expected gain here |
|---|---|---|
| Alpaca SIP quotes (already paid) | $0 extra | Large: removes the replay's +0.03R pricing optimism; ~0.3 s per setup-session. Adopt. |
| Databento Standard (receive-time stamps) | ~$199 | ~None: bar revisions affect only 0.2% of decisions; timing misses are poll/queue, already in our own logs. |
| Massive / Polygon flat files | $29-199 (Business ~$2,499) | Same as Databento; no shortability or account-book data. |
| Tick Data LLC | thousands | None for paper fills (paper fills are exactly the NBBO touch). |
| LEAN, Nautilus, vectorbt, Backtrader, Zipline | free (LEAN cloud tiers paid) | Negative: a second implementation of every MCF rule; fixes none of the gaps. |
| IBKR / TradeStation paper | $0-low | Forward-only, so no speed. |
| GitHub Actions runner time for a nightly FASTSIG job | $0 for ~20 setups/night; ~$400-600 for ~100/night | Throughput only. |
| CAPSULE nightly archive (release assets) | ~$0 (6-7 GB/yr) | The only way to reach 60 faithful sessions (~mid-Feb 2027). |

Prices are approximate public list prices; nothing was signed up for or paid.

## 6. Honest limits

- Every fidelity number comes from one window: 23 sessions, 11-17..12-18. The only earlier-window test (10-22..11-16) dropped to 84% match / 45% extra, because the decision quotes were not recorded then and code before 10-27 differs.
- The "clean" scope uses live's own skip records, which a new setup never has; only "all" scope is a fair headline.
- Never-run setups were tested only as known-answer children of live parents (effective sample ~80 parents, not 742).
- Near zero avg R (|live| < 0.15R), where promotion and exit verdicts actually turn, sign agreement is 80-92%.
- B2 is never cleanly passed on every population: one constant haircut is right on one set and wrong on another (+0.040R on the old 8, too gloomy on low-rep).
- No method predicts a setup's later live results; neither does live over a few weeks. "Near 100% to live" is reachable only as same-session fidelity.
- Survivorship: populations needed ≥ 15 live sessions; Graveyard-only setups and orb20_a / intraday_momentum (not runnable in FASTSIG) are not covered.
- Incident (round 4): one agent's `pkill -f build_cache.py` likely killed another agent's job; disclosed; later briefs require per-agent PID files.

## 7. Next directions (not run)

1. **QUEUECLOCK**: model each order's queue position in the poll to predict the live quote-fetch second (aims at gate identity ≥ 95%, trade match ≥ 95% on hold-out parents).
2. **DEEPLADDER**: certify the cheap 2-year engine against FASTSIG-KA on the same 23 sessions, then measure on ~450 historical sessions whether any per-setup edge persists across months; give a ceiling table (best possible verdict accuracy vs sessions).
3. **NULLEXCESS**: score each setup by R above 50 matched random entries on its own symbol-days, to remove the symbol-day move that daily factors cannot.

Folders: `r1/` `r2/` `r3/` `r4/` (each approach's PREREG.md, code and small results) and `baseline/` (scorer, split, setup list).
