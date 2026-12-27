Educational only — not financial advice

# A16 amendments (critic, 2026-12-27, before any changed list was built). Stricter reading wins over PREREG.
Looked at: code, schemas, counts, the unshifted replica (labels only), Live standard errors. NOT looked at: any shifted list, stop range or shifted record.
**Seen:** the replica of rules 1-5 repeats Live's label on 7,671 of 7,673 entries and stop refusals (299 days; 11,313 of 11,315 on all days) and the first refusal on 176 of 177 stop days, so the 95% bar is easy (most labels sit far from the edge).

**The stop, exactly**
1. Poll index i = position in `polls` for (account, date), sorted by t. A signal belongs to the poll with t = its ts cut to the second (100% match). A setup absent from `paths` at a poll has V = 0. Marks and closed R do not change inside a poll, so order within a poll never matters.
2. **Reaching check** = a run-1 signal whose reason does NOT start with: burst brake, not shortable, split-tape, position mismatch, missed, same setup, shorts disabled, halted, price below minimum, daily loss limit, scaled loss limit, shock-v, before. (`build/sanity.py` leaves out min price and the account limits.) Any setup of the account counts. The set of checks is Live's own in every version.
3. Latch poll e(d) = first poll i with [V_i + d <= -2 and a reaching check at i] or [closed_i + d <= -2]. The second leg is the reconcile latch: closed R recorded at i was booked, and latched, before i. V = closed + open for Testing A-H from 12-03; V = closed on 12-02 and in the Generator. The setup's signals at polls >= e are refused; those before e are not. Never undone.
4. A "latent" stop (e exists, no later own signal) is a stop, but a knife day only if a list changes. Hand-overs can drop a latent open latch in Live; the replica shows no such case (0 entries taken after its latch), so restarts are ignored.
5. Unrounded comparison with -2; no tolerance. Known miss: Generator 12-11 GEN-261020-04 (running low inside one reconcile batch). Do not patch it. Report label match AND first-refusal match.

**Versions**
6. S1 earlier: e(0)-1 (first poll stays first). S1 later: e(0)+1, whatever V reads there. No e(0): S1 = R0. S2 / S3 / S4: d = -/+0.10, 0.25, 0.50, on both legs. For closed-R days this overstates a mark error; keep it in the bars, show the Generator apart.
7. Earlier side: drop Live trades whose signal (joined by account + broker_order_id) is at a poll >= e. Nothing else changes.
8. Later side: walk polls forward, latch first, then admit. Candidates = signals Live refused with a reason starting "setup daily loss limit". Signals refused for any other reason stay refused.
9. Yardstick has one row per setup-symbol-side-day. It is used only if opp gate = DAILY-STOP and opp signal_id = that signal's id (3,275 of 3,421 first refusals). At most one added trade per key per day; later refusals of the same key are ignored and counted. First refusals of a key that was already taken (91) or first blocked by another rule (55) are **uncovered**.
10. Mask: admit only if `masked_plus_state` = 0 (kind = blocked). `unknown` rows (56% of all, no usable quote) are admitted: the wide reading. Repeat without them [added]; if B1-B3 change, say "hangs on the mask". A masked signal is no change of list.
11. Status ok: r_yard. target_passed / stop_passed / bad_stop: no trade, not a change. no_bar_120s, no row, and all of 12-02 and 12-15: **uncovered** (admitted for the list, no R).
12. An added trade feeds V only when closed: + r_yard on both legs from the first poll at or after exit_time_y + 60 s. Its open R counts 0 (no path exists), which usually delays the later stop and widens the range (the stricter side). Say so.
13. Not modelled, state it: lot cap, burst count, account halt and other setups reacting to added or removed trades.

**Knife day, T2, coverage**
14. Compare lists as sets of signal ids. Knife day = any core version, R0 included, differs from **Live's own** list. Baseline for all records = Live's list, not R0's. Denominator 1,082 traded setup-days (B1 allows at most 108). Beside it, no bar: knife days as a share of the 337 days with V <= -2, and Testing A-H apart from the Generator.
15. A version is uncovered on a day if it admits any uncovered signal. Range and draws use the covered versions only, equal weight; the day still counts for B1. Never fill an uncovered version with Live's R.
16. "Affected days" = days where a core later version admits at least one signal; covered = no core version uncovered. Under 50% covered: "could not tell".
17. T2 = max minus min of the day's total R. Never publish a signed mean or a sum over days (rule 26). Mark it "part offline"; show the earlier side alone as Live only.

**Bars**
18. Unit = setup name pooled over the nine accounts (67 qualify on Live's list with >= 5 traded dates and >= 20 trades; membership is fixed). avg R = total R / trades. Live R = r_lr8.
19. SE = date-clustered ratio SE on Live's list: sqrt(D/(D-1) x sum_d (S_d - m n_d)^2) / N. Seen: median 0.17R; 25% of it is about 2.1R on a setup's total, so B2 is neither automatic nor impossible.
20. Draws: independent per knife day, uniform over that day's covered core versions, 5,000, numpy default_rng(16), quantiles 0.05 / 0.95 by `inverted_cdf`.
21. **B2 is stricter:** use max(p95 - Live, Live - p5), not half the width, so a one-sided shift is not halved. Print the plain half-width too.
22. 16 of 67 setups had no stop day and pass B2 for free. B2 also needs >= 80% of the setups with at least one knife day; under 10 such setups, "could not tell".
23. **B3:** a setup changes sign if Live's figure is > 0 and p5 < 0, or < 0 and p95 > 0, for avg R or for avg R w/o best day. Best day = date with the highest pooled R, picked again in each draw. At most 3 of 67.
24. B3 is hard: 7 setups have one of the two figures within 0.10 SE of zero, 17 within 0.25 SE. The bar stays. Show flips with |figure| / SE < 0.25 apart; if B3 fails only there, word it "setups that already read zero", not "records are unreliable".
25. Also show, no bar: the same version drawn for all days of a setup (a shared error, wider than independent draws).

**A gap in the shifts: booking**
26. A closed lot leaves the open marks at once but its R is booked at the next reconcile (about every 2 minutes). In between V misses the lot. Seen: 1,430 of 2,890 lot falls between polls; 107 polls on 82 setup-days with V within 0.5R of -2 just before; typical jump 0.7R. That is far above 0.10R and 0.25R, so the core set can understate the edge.
27. **S5 [added], Testing A-H from 12-03:** V* = sum of r_lr8 of Live trades with exit_time <= t, plus the marks of lots in the raw poll `pos` whose trade is still open at t (match setup + symbol, nearest entry price). Closed leg = the first term. No d. Else rules 3-12. S5 is not in B1-B3. But if the core set gives PASS and adding S5 to the draws breaks B2 or B3, the verdict is at most PROMISING.

**T4 and T5**
28. Unmarked lots and stale polls are 0 in all 200,139 rows: report as recorded, not as evidence of clean marks. Replace by: gap between polls (median 60 s, 95th percentile 180 s, 860 gaps over 200 s) and the booking gap of rule 26.
29. T4 change of V: consecutive polls <= 90 s apart, start V in [-2.5, -1.5], A-H from 12-03; split "same lots and closed R" from the rest; median and 90th percentile of the absolute change. If the 90th percentile of the first group is above 0.25R, or its median above 0.10R, the README says the shifts are too small and that a PASS is only as good as they are.
30. T5: read the ledger at /home/user/MCF/research/ledger.jsonl (305 rows), not the study checkout (267). Data only up to each decision's own cut-off. Low / high end = every knife day at its lowest / highest covered version at once: an outer bound, not a likely value; add the rule 20 range. Moves decided on rotation or seats, without a threshold on the setup's R, are listed as "no line to cross".

**Counting:** 10 planned + S5 + the no-unknown mask + shared draw = 13 before anything new. Nothing outside PREREG and this file may raise a verdict.
