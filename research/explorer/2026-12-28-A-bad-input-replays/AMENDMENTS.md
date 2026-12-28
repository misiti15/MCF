Educational only — not financial advice

# A17 amendments (pre-registration critic, 2026-12-28, before any replay was run or scored)

Read for this: the engine code, the config history, published result files. No replay was computed. These points win over PREREG.md. None loosens a bar.

1. **Most of the answer is already visible; say so.** B2 is missed before we start: A2 already moved fastval's 12-16 number (70.5 / 39.3 to 92.4 / 15.3), far beyond 1.0 point. So PASS is not realistically
   reachable, and "PROMISING" must not be sold as a good surprise. B1 is not blind either. Three likely changes, to be checked first and named as known in advance:
   a) weekly recheck 12-18, "below 95%: weight 0" (match 94.72%); the same window re-scored on 12-26 gave 97.1%.
   b) composite_1219, which blames 155 of Testing H's 286 extra trades on the replay not copying the open-mark -2R latch. The engine has that latch; F2 switches it off (point 3).
   c) fastval KNOWNANSWER, "bias upper bound +0.011R", which misses its bar by 0.001R.
2. **Correction, F1 reaches much further than the next session.** `build_priors` averages the last 14 sessions of 5-minute volume (24 calendar days). A file that stops at 12:02 counts as a day with no afternoon volume.
   So 12-02 touches 12-03..12-22 and 12-15 touches 12-16..early January (small, about 1/14 weight), while the next session also loses its recent-bar warm-up (`tail5`, 60 bars; large).
   T1 uses four F1 classes: SAME DAY, NEXT DAY (12-03, 12-16), LOOK-BACK, NONE. "NOT EXPOSED" may not be given to a look-back session just because it is not the next day.
3. **What F2 really changes** (checked at each session's own config commit, 12-02..12-24):
   - `account`: risk 0.25 to 0.125%; slots and max positions 77 to 400; per-setup positions 30 to 100; buying power 3.2 to 2.0; trades per day 1000 to 1500; `min_shares` 3 and `min_shares_notional_pct` 1.0 (absent before); from 12-03 the fixed -20R halt goes off.
   - `risk`: SHOCK-V off to on from 12-02; from 12-03 also `latch_counts_open` false to true, `scaled_halt` off to on (cap 8 to 2.5), SHOCK-V fractions 0.5 / 0.75 to 0.
   - No difference: `costs`, `gates`, `strategies_exclusive`, and `live` (the frozen snapshot already carries all five overlay `live` keys with the right values).
   So F2 is not only "slots and risk", as PREREG says. The -2R stop and the halt were wrong too. 12-02 and 12-03+ are two different versions of F2: always show T3 without 12-02 as well.
4. **"Right settings" defined.** default.yaml merged with account_primary.yaml from the SAME commit `config_at` picks, all sections it returns, nothing else changed; done by an in-memory override in our own script. Before 12-02 the overlay
   does not exist, so sessions before 12-02 are not exposed to F2. The cutoff "09:30 -0400" is 08:30 ET in winter. It picks an older commit on 12-04, 12-10 and 12-17, but no trading setting differs there (reports only), so it is a
   harmless code fault here: list it in PROPOSALS, do not count it as a third fault. Assert per run the resolved commit, slots, risk % and latch flag.
5. **The local clone cannot run this as it stands.** /home/user/MCF is shallow: its oldest first-parent commit is 12-02 11:42 ET (so `config_at` fails for 12-02), and the data branches hold one commit, so `live_universe` and
   `shortable_on` return None WITHOUT an error and the replay silently uses the pack's own universe and TODAY's borrow flags. Use a separate deep clone in scratch (never deepen the live one), run from there, assert
   `mcf.__file__` is in it, and stop if universe or borrow flags for the session's date are missing. Every run's stats must say "session universe.csv".
6. **T2 arms must not share a cache.** Priors are saved per day (`priors/<day>.live.pkl.gz`) and reused even after a pack is replaced; this may be how the 12-18 recheck kept bad 12-03 inputs after repairing 12-02.
   Each arm gets its own MCF_REPLAY_STORE with empty priors and runs. The original pack must be the published release file. The full pack uses that morning's universe and as-traded prices (A2's recipe), never a plain re-fetch.
   Record a checksum of the two packs and of the priors per run. "Repaired the day's pack" alone is NOT "GUARDED": a study is GUARDED for next-day and look-back use only if it also shows the priors were rebuilt.
7. **T2 never pools same-day and next-day.** On 12-02 and 12-15 the original arm simply has no bars after 12:02 / 10:43, so a big gap there is automatic and proves nothing. The finding of T2 is 12-03 and 12-16 only. Same-day numbers go
   in a separate line. T2 may say "F1 is the cause of the 12-18 shortfall on 12-03" only if the original arm gives the Generator's 108 trades within 5% AND the full arm gives 180 within 5%. Composite_1219 had already
   pointed at the 12-03 and 12-16 packs, so this confirms an earlier suggestion; it is not a new discovery. Report R as well as counts: a matching count alone is not a match.
8. **T3 port check, tightened.** Targets: 905 replay trades over the 17 sessions (Live 744); if fewer sessions are run, check those. Also compare each day's replay R with daily.csv; any day off by more than 1.0R is named and kept out of the T3 reading.
   Same code commit in both arms, the one that holds the 12-24 half-day fix (e9398fcf or later). The arms may differ only in point 3's keys; print the config difference once per session.
9. **T3 reading, defined now.** Report for each arm: match, extra, bias on matched trades and average R gap on ALL trades, per day and pooled; the paired day-by-day difference with its range; the same without the largest day (12-17: 84 replay against
   34 Live trades is the likely one) and without 12-02. Repaired extra still above 2% must be said plainly. Better match is not evidence about any setup. Testing H is 744 of 6,966 Live trades from
   12-02 (1,054 of 16,262 in the published 27-session pool), so a pooled change under 1.0 point does not mean "nothing moved": the account and per-setup numbers are judged on their own.
10. **T1 rules.** The unit is one study folder or one published file (docs/live/replay.json, config/effective_sessions.json and each weekly recheck are units). Include second-hand users that read another study's replay output (src_value,
   replay_filter_1227, simulated leaderboard, workbench verdicts, Decision Desk items, ledger entries). The search command and its full hit list are saved, so a miss can be found. Where the two readers disagree the stricter
   class holds (UNKNOWN beats NOT EXPOSED, EXPOSED beats GUARDED) until code or rows settle it. State the denominator. With fewer than 5 EXPOSED studies no percentage is quoted for B3: every one must be handled.
11. **Freeze the conclusions first.** For each EXPOSED study one file, saved with its time before any T2 / T3 / T4 score is opened, lists: each conclusion quoted with file and line, its stated bar, the exact headline numbers that count
   for B2, which fault reaches it, and who used it for a decision. Nothing is added later; a conclusion found later is reported as [added] and can only make the verdict worse.
12. **Close the "not robust" and "cannot be re-scored" exits.** If leaving rows out flips a conclusion, the study counts as NOT re-scored in B3, and if a decision used it the verdict cannot be PASS or PROMISING. "Bounded" means both a worst and a
   best case were computed and the conclusion is the same in both; otherwise it is "cannot be re-scored". Leaving rows out for F2 means all Testing H rows from 12-02. For F1 it means 12-02, 12-03, 12-15 and 12-16; the
   look-back sessions stay in, and the study is marked "look-back not repaired".
13. **One cause at a time.** The 12-18 recheck also had the 11-27 half-day clock fault (+84 trades), next to 12-03 (+151), so a) in point 1 may cross 95% for either reason. Say "changed by F1 / F2" only if it changes with that repair
   alone; otherwise "changed, cause shared". Borrow flags, missing 11-17 quotes and the half-day clock are not F1 or F2. A conclusion already corrected in a later published file still counts as changed for B1, labelled "already corrected".
14. **Verdict order and edges.** B1 missed = FAIL, whatever B3 says. B1 not missed but B3 missed = "could not tell". Compare unrounded values with every bar; exactly 1.0 point or 0.010R counts as moved. If the headline is "conclusions stand", also say how
   many of those conclusions were already negative (a "not shown" or "fails its bar" result is hard to flip, so its survival is weak evidence), and give the count for conclusions that were within 1 point or 0.010R of their bar.
15. **Order and limits.** T2 plus T3 is about 54 account-session runs at 10-35 CPU-minutes each, roughly 3-10 hours with 3 processes, so it may not finish. Order: port check, T2 on 12-03 and 12-16, T3 in its fixed order to 8, T4, the rest of T3,
   T2 same-day last. All packs (back to about 11-08) are pulled before 09:25 ET. Each replay starts at $100,000, not the account's real equity, so share-size skips are not exactly Live's; both arms share this. Every
   account x pack x settings version scored counts as a configuration, including re-runs after an error.
