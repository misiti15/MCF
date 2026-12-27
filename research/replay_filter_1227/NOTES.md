Educational only — not financial advice

# REPLAY-FILTER-1227: reconciliation of swarm A and swarm B

Pre-registration: research/replay_filter_1227/PREREG.md (committed before scoring). Sources: **Session replay** per-setup aggregates are the predictor. **Live** trades on later sessions that never overlap the replay are the outcome. All Live R is after LR8 costs (`mcf.costs`). The split B snapshot's own avg R used that era's production costs, because only aggregates are stored. Research only: no config, setup or weight change.

## In plain words

- We asked whether replay can spot the setups that will be bad later, so they never take a live seat.
- We tested it twice: two separate teams, separate code, the same pre-registered rules.
- Both teams got the same answer. The setups replay marked "bad" did about the same as the others later on live, often a little BETTER.
- Almost every setup in the older test lost money later anyway (88%), so the filter had almost nothing to separate.
- The "brand-new Generator setup" case could not be tested: only 1 setup had a replay before it ever went live.
- Using a setup's early LIVE record as the filter failed the same way, so the problem is not replay itself. Early results simply don't predict later ones well here.
- **Verdict: NOT SHOWN.** Replay weight stays 0. Don't use replay as a reject gate yet.
- The only clean way to answer the question is a forward test (below), and it needs about 30 or more sessions, not a few.

## Verdict: NOT SHOWN (pre-registered label: NO EVIDENCE)

0 of the 15 pre-registered configurations pass in either swarm, and 0 are PROMISING. The skeptic tried 6 more (21 in total), and none of those pass either.

## Agreement table (flagged minus kept, equal-weight later Live avg R, LR8)

| Config | A (tail / mechanical) | B-replicate | B-skeptic | Agree? |
|---|---|---|---|---|
| B F1 (18/51) | +0.076, madj +0.064, t +1.21, FD 2 of 3 | +0.076, madj +0.064, t +1.21, FD 2 of 3 | +0.076, madj +0.064, t +1.21 | yes, exact |
| B F2 (36/33) | +0.004, t +0.43, prec 94% vs 88% | +0.004, t +0.43, 94% vs 88% | +0.004, t +0.43 | yes, exact |
| B F3 (18/51) | −0.013, madj −0.024, t −0.17, prec 100% vs 88% | −0.013, −0.024, t −0.17 | −0.013, −0.024, t −0.17 | yes, exact |
| B-new | 1 eligible, untestable | 1, untestable | 1, untestable | yes |
| A F1 (14/42) | +0.170, t +0.77, FD 2 of 7 | +0.170, t +0.77, FD **3 of 9** | +0.170, t +0.77, FD 2 of 7 | numbers yes; false-discard denominator differs |
| A F2 (29/27) | +0.093, t +0.63, FD 4 of 7 | +0.093, FD **5 of 9** | +0.093, FD 4 of 7 | same |
| A F3 (19/37) | +0.087, t +1.23, FD 2 of 7 | +0.087, FD **4 of 9** | +0.087, FD 2 of 7 | same |
| A Live benchmark F1/F2/F3 | 65 eligible: +0.289 / +0.069 / +0.147, t +1.03 / +1.04 / +2.43 | **61 eligible**: +0.229 / +0.079 / +0.177, t +0.85 / +1.20 / +2.97 | 65: +0.289 / +0.069 / +0.147 | sign and fail agree; levels differ |
| B F1 cuts 10/20/33% | +0.119 / +0.072 / +0.055 | same | same | yes |

Note on the columns: A-tail's summary lists diffEW / diffMadj / pooled, while B-replicate lists EW / pooled / madj. Read with that in mind, the values match.

Two discrepancies, neither of which changes any verdict:
1. In split A, B-replicate counts 9 later-good setups, while A and the skeptic count 7. That points to a different reading of "later-good" (probably whether "avg R w/o best day > 0" was applied), and it moves the false-discard counts by 1 or 2. With either count, every flag stays below the base rate on precision.
2. For the split A Live benchmark, B-replicate has 61 eligible setups against 65 for the others. The likely cause is how setups are merged across accounts or how eligibility was counted on the early Live record. The sign and the failure are the same, and every version points the wrong way.

## Group record (split B, F1, Live 10-22..12-24, LR8)

- Flagged: 4,591 trades, −407R, avg −0.089, w/o best day −0.110, w/o top 2 days −0.119, day t −2.64.
- Kept: 14,651 trades, −2,552R, avg −0.174, w/o best day −0.180, w/o top 2 days −0.183, day t −4.50.
- Best-day share is n/a because both totals are negative. The kept group did worse.

## Skeptic's strongest objection, and the other caveats

- **Leakage in split B:** 35 of the 84 snapshot setups were as-live replays of live sessions 10-08..10-21, so for them "replay" is really their early live record. Leaving them out (X4) gives the only configuration with the right sign: −0.056R, t −1.55, 9 flagged, 1 false discard. It still fails the t and precision bars, and the cut was chosen after seeing the data, so it is a hint only, not evidence.
- The split B replay is the old pre-calibration engine on the lab universe, so its fidelity is below today's 97% engine.
- The outcome window crosses ARENA (12-02) and HALT-SCALE (12-03). The sign flips by sub-window: post-ARENA −0.029 equal-weight but +0.061 market-adjusted.
- Base rates of later-bad setups are high (B 88%, A 71%), which leaves little room for any filter.
- Split A has only 5 outcome sessions (12-24 a half day). In split A, 133 replayed setups were dropped for having fewer than 10 Live trades. At a threshold of 5 trades the sign is still wrong (+0.073).
- The result is consistent with Fable 12-26: early laggards tend to revert later.
- Cost share and spread were not testable from stored aggregates (A-mechanical).

## Should we propose the shadow test? (research/replay_filter_1227/A-design/SHADOW_TEST.md)

Yes, as a proposal only, with honest sizing: replay a Generator batch on past sessions before it goes live, then run the kept setups plus a random sample of flagged ones in shadow. With a 10-session pilot to measure the SD, about 30 sessions can detect roughly a 0.08R gap; a −0.05R gap needs 36-73 or more. A "few-session preview" would be underpowered and is not recommended. The design flags two possible conflicts for the owner: the REPS2 shadow lane in Testing A, and whether the C3-ROT cap of 6 GEN setups per account applies to shadow setups. Owner approval is needed before anything runs.

Files: A-tail/, A-mechanical/, A-design/, B-replicate/, B-skeptic/ (this folder).

Educational only — not financial advice.
