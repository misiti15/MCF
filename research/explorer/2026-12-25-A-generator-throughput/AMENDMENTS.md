Educational only — not financial advice

# A10 amendments (outcome-blind critic, 2026-12-25). These override PREREG.md. No forward result was computed.

## A. Leakage (the PREREG premise is wrong)
1. **"Every run screened to 10-07 only" is false.** The run-file `note` is hard-coded text. `recent_window` and n / per_day give the real panel end:
   9 October runs 10-07 (426 sessions; the first 6 have no recent_window, so by session count); 11-25, 12-02, 12-04: **11-04** (446); 12-20, genx x5, genfill x4: **12-03** (466). Ledger 2026-11-25-gen-seed confirms it.
2. **Track A (the only track with a verdict): re-apply the gate as of 10-07.** Take every redrawn random spec of all 22 runs, recompute train/valid/tier 1/score on panel rows <= 2026-10-07 only
   (n_days = sessions <= 10-07; up/down-day cut points also frozen there), then score 10-08..12-23. Why: the random draw does not depend on results and its thresholds use only data <= 2025-12, so this is clean for all runs.
3. **Track B (as logged; description only, no p, no verdict):** use logged status, and score a run only after its own panel end: from 10-08 (49 days), from 11-05 (29 days), from 12-04 (12 days). Never score a run on a day its screen saw.
4. **Drop Setup-lab seed specs from T2** (504 screened, 7 tier 1, 4 picked). They are mined on a rolling ~60 sessions, including days after 10-07. Count them in T1 only.
5. State two leaks that cannot be removed: the grammar and score were fixed 10-19 (after 8 forward sessions), and overlap partners were setups still enabled at run time, partly because of Live results. The second is one more reason G2 is not tested.
6. Use `seen` keys from earlier runs only when redrawing; de-duplicate keys across runs (keep the first; the registry has 66,498 rows, 66,493 distinct keys).
## B. Rebuild check (before any forward number)
7. For the 9 October runs, recompute the logged top 50 on rows <= 10-07: train and valid n within 2% and avg R within 0.01R for >= 90% of the 450. Do the same for the other 13 runs at their own panel end. If October fails: verdict INFRA.
   Why: key matches alone do not show the R engine is the same, and the earnings-blackout file changed in November.
8. **The PREREG's 95% key match fails for all 22 runs:** the last rebuild (accel_1222/r2/deflatedscreen) matched 74-86% of 3,000 per run. Track A uses only registry-confirmed specs; a run counts as rebuilt at >= 2,000. Print the rate.
   Likely cause (not proven): the panel rows changed, which shifts the drawn thresholds. That does not depend on results. **Never add logged tier-1 or picked specs that the redraw missed**: the 13 later runs chose those partly on forward days, so adding them brings the leak back.
## C. Gates
| gate | kept | rejected (as logged) | decision |
|---|---|---|---|
| G1 | 298 tier 1 | about 43,400 rankable | **tested, Track A, as G1a (rule 9)** |
| G2 | 142 picked tier 1 | 67 skipped (15 / 13 / 39 by panel-end group) | described only |
| G3 | 142 picked | 89 never examined (5 / 19 / 65) | described only |
| G4 | 143 picked and seated | **17** never seated, all with 12 clean days | count only, no score |
| G5 | best fifth on H1 | the rest | **tested, Track A (rule 13)** |
9. **G1a (primary):** both sides must have 1-40 trades a day as of 10-07 and be rankable; kept = train and valid avg R both > 0, rejected = at least one <= 0. Why: tier 1 mixes an R test with an activity test.
   **G1b (described):** both > 0 but outside 1-40 a day, against tier 1. Also list rejects by reason: train fails / valid fails / both / too rare / too busy.
10. **Cost split for G1a and G5:** report the gap net, and gross (add each trade's own cost back; baseline gross too). Excess R does not cancel cost: a cheap stock beats the average stock with no entry skill. Net only, not gross = "COST ONLY", not a finding.
11. **G2 and G3 are not the PREREG's comparison.** Picking is greedy: longs first, stops when the batch is full. So the 89 tier-1 specs were **never examined** for overlap; they neither passed nor failed. G2 = picked v skipped; G3 = picked v never examined, inside runs that have both (12 runs). T1 gets its own "never examined" line.
12. G2 needs two caveats in T1. (a) A skipped spec trades > 60% the same as a kept one, so similar results are built in and say nothing about the rule's worth. (b) 29 of 67 skips were caused by LD index setups that buy one ETF, compared on two sample months only. Print the partner's sample symbol-days; tag "thin match" if < 30.
13. **G5** ranks inside side x exit cells on H1 net excess (27 days), scored on H2 (22 days). It is not circular, but steady cost differences repeat by themselves, so it needs the gross gap > 0 as well. Also show it inside as-of tier 1 only, where such a stage would sit.
    Drop "both halves of H2" (11 days each is noise). Replace with: gap keeps its sign without its best day and without its best two days.
14. A gate is tested only if each side has >= 30 eligible specs and at least 2 cells have >= 10 on each side. Otherwise NOT TESTABLE.
## D. Statistics
15. **Family = G1a and G5, Holm over 2.** Everything else is description, with no p-value and no "significant" wording. G1b, raw R, 30-trade floor and Track B cannot change the verdict.
16. **About 49 days is only 10 five-day blocks (H2: 4), so the block bootstrap alone is too narrow.** SE = the largest of: joint day bootstrap with 1-day blocks; with 5-day blocks; and the spread (SD) of the same gap over back-to-back windows
    of equal length in 2025-03..2026-10-07 (49 days for G1a, 22 for G5 with its 27-day pick window before it). p = two-sided t on gap / SE, df = history windows - 1. Resample all specs on the same days.
17. In those history windows G1a labels are in-sample, so use the SD around the windows' own mean only. Never quote the window means as evidence.
18. Smallest visible gap = 3.4 x SE (first Holm step at 0.025 and 80% power needs 3.1; the rest covers the low df), not 2.8. Print it before the gaps. UNDERPOWERED if > 0.05R.
19. **Eligibility** (>= 15 trades on >= 5 days) uses counts only and is fixed before R is read. Show the share dropped by side x cell x reason. Repeat without a floor: per day and cell, total excess R / total trades, kept minus rejected.
    If the no-floor sign differs, it "depends on the floor" and cannot be LEAK or WORKS. Why: many specs fire only on one market type, so the floor picks specs that suited this autumn.
20. "Best day" for a gap = drop the 1 or 2 days that add most to it in its own direction, for all specs at once.
21. **Replace the sign-flip null.** It centres R on 0, while random specs average about -0.12R after costs, so it would invent far too many lucky "good" specs. It also breaks capped-target payoffs.
    New null: shift each spec's H1 trades so its average equals its side x exit cell average, then redraw H1 days jointly in 5-day blocks (500 draws) and count "good on H1". Report the count and 95% range.
22. "Good on H1" specs are compared in H2 with the other specs of the same stage and cell. Say "died good" only if that H2 raw R after costs is > 0; else "looked good, did not last". Under 30 good specs in a stage: counts only.
## E. Yardstick (T3)
23. Use only symbol-days traded in both sources, from each setup's first Live session, for setups with >= 15 such trades. Need >= 20 setups, else "link not shown".
    Correlate setup averages after removing the side average. Pass = correlation >= 0.5 **and** 95% low end > 0 (resample setups). Print bias and the share of screen signals Live never took. Why: a long/short split alone can make a high correlation.
    This shows only that the two price the same trades alike; it does not show that rejected specs would trade the same Live.
## F. Verdict wording (replaces the PREREG's Verdict)
24. **PASS** only if a gate says something new: G1a is a LEAK (net and gross gap both < 0, Holm p < 0.05, rules 19-20 hold, H1 and H2 same sign), or G5 WORKS (net and gross gap > 0, Holm p < 0.05, rules 19-20 hold,
    kept group raw R after costs > 0, also without its best two days). Both need T3 to pass.
25. **G1a WORKS is not a PASS.** Write "the first gate does its job; no good specs shown to be lost there" with the kept group's raw R beside it. If that raw R is <= 0, add "it keeps the less bad ones, not money-makers". If gross fails, "it mostly picks cheaper stocks".
26. PROMISING = rule 24 with unadjusted p < 0.05 instead of Holm. INFRA = rule 7 fails or fewer than 11 runs rebuild. UNDERPOWERED = nothing shown and both smallest visible gaps > 0.05R. Otherwise FAIL.
27. T1 clocks: runtime_s is not comparable between runs (some include the ~5 min panel load, genfill shared one panel). Report screen runtime separately from sessions waited; read T4 off sessions and seats only.
28. **No finished duplicate found.** Nearest: accel_1222 deflatedscreen (scores against Live, seated setups only) and explorer B3 (other random specs, 2026). Cite both. B3 makes the likely G1/G5 answer (cost) known in advance; say so.
