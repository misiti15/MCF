Educational only — not financial advice

# A8 amendments (critic, 2026-12-25, before scoring)
Clarify or tighten only; they override PREREG.md. Where two readings are possible, the one less favourable to a PASS decides.
**What the critic looked at:** seat counts at all dates (incl. the hold-out), trades only up to 12-11, and today's leg counts (item 1). No forecast,
error, hold-out trade total or crossing count was computed. The 12-24 leg counts already hint at how many crossed: not fully blind.

1. **One record, one count.** Collapse to setup-date over ALL accounts, Graveyard included (as arena_reps.py), trades summed, 12-11 = last cut-off
   date included. The PREREG counts (79 / 80 / 96; 132 / 80 / 66) left the Graveyard record out, against its own definition. Correct counts that must
   reproduce: **eligible 78 / 79 / 94; on 12-24, 182 seated outside the Graveyard, 133 with >= 15 seated days, 81 with >= 30 trades, 68 with both.**
   The four seat_inferred rows (10-06: exhaustion_short, heat_fade_long, heat_fade_short, orb20_a) are known only because they traded: keep the
   trades, but do not count them as seated days or resample them. Then days match arena_reps.json (12-24). List trade-count mismatches (8 setups);
   also say if any READY changes when one symbol-day counts once across accounts (footrace.py's way).
2. **Eligible, h and leavers.** Eligible = enabled in A-H or Gen ON the cut-off date, >= 5 seated days and < 30 trades up to it, >= 5 such testing days in
   the window. h = all seated days in the window, Graveyard days included, and the outcome is all live trades on them. Nobody is dropped after the
   fact: at 12-11 all 94 have h = 9. Five of them moved to the Graveyard on 12-21 (GEN-261019-08, GEN-261020-08, GEN-261023-10, GEN-261026-04,
   MF2-open-rsimidhi-flowsell); a move can depend on trades made in the window, so print the bars without these five too. If that flips a bar, say so
   in the headline. Knowing h is look-ahead a real forecast lacks: write "if it stays seated" beside every date.
3. **No future days in F3.** In code, cut the table at `date <= cut-off` BEFORE building own days, family pool, "all setups" pool, F0 and family sizes. DEV
   windows: 11-16..11-27 and 12-02..12-11. Order: score DEV, write k and its loss table to `t2_forecast/k_frozen.json`, only then load any date > 12-11.
   T1, T3 and T4 use that k (refit the pools to 12-24, never k). Loss = mean over all setup rows of both DEV cut-offs together; within 0.5% = tie, take k = 10.
4. **F3 exactly.** Own days weight 1 each; every pool day weight k / (pool size). One Dirichlet draw over all of them per simulation, then h independent
   days from that draw. The pool excludes the setup's own days (else counted twice) and KEEPS days of setups that later left. GEN side = the
   "-long"/"-short" in the name (also for -WB copies), never from trades. The < 100 test is after own days are removed. Quantiles = inverted CDF
   (whole trades), interval inclusive. Seed 20261225. Zero-trade seated days stay in everywhere.
5. **A wide or trivial interval must not pass unnoticed.** Counts are whole numbers and many setups sit near zero. Beside bar 1 print: the coverage
   F3 itself expects, median width, misses below and above, and coverage for (a) forecast mean >= 3 trades, (b) family pool vs "all setups" pool.
   If (a) is outside 60-90%, the study is at most PROMISING.
6. **F0 is a straw man.** It averages in busy setups that passed 30 long ago, so it says "yes" for nearly everyone. Add **F0b** = mean trades per seated day of the
   ELIGIBLE setups only (1 more configuration). Bar 3 now: the F3 Brier point estimate beats F0, F0b, F1 AND F2, and the 95% upper limit is
   below 0 against **F1** (beating only F0 is not enough). PROMISING needs the point estimate to beat all four.
7. **Bootstrap.** 10,000 draws; resample setups, and again family clusters (GEN split by side). The higher upper limit decides. Setups share the same
   nine days, which neither covers: say so. Report the number of crossers, and the Brier score for setups at 15-29 trades at the cut-off (where the
   question is real). Fewer than 5 crossers, with 12-24 in or out: verdict "CANNOT BE JUDGED", not PROMISING.
8. **Without 12-24** = h minus 1, forecasts redrawn, 12-24 trades and crossings removed; k and draws rule unchanged. The lower of the two verdicts stands.
   Never scale a half day up (11-27 was one too). Bar 2 = sum of F3 means / actual sum; print the same ratio for F0b, F1, F2 and the share of
   actual trades from the top 5 setups. Rules changed inside and before the window (12-02, 12-15, 12-21): no re-weighting, but state it.
9. **What a PASS covers.** Only the 30-trade leg, at most 9 sessions ahead, for setups that stay seated. It does not test the 15-day leg, P80 dates or anything
   later than 01-08. So SOON carries T2's label; ON THE WAY, SLOW and STUCK dates are always "FORECAST, untested at this range".
10. **T1 calendar and classes.** PREREG has a wrong holiday: Good Friday 2027 is **03-26**, not 04-02 (footrace.py CLOSED agrees). First session to go = 12-28. Sessions up
    to and including: 01-08 = 9, 01-29 = 23, 03-31 = 64. P50 / P80 date = first session where >= 50% / 80% of simulations have >= 30 trades AND seated days >= 15.
    Past session 64 print "after 03-31", no date. Setups with < 5 seated days: tag "mostly family guess". READY = rule 24 count met, nothing about quality.
    Late starts: rule 24 counts 12-17 and 12-18 as active though first polls were 09:53-09:54 (open item HK-ACTIVEDAY-1224). Keep them, and also list
    every setup whose READY status flips if both days are left out of the 15.
11. **T3 blocks.** Setup-date over all accounts, Graveyard included, first match wins: traded; signal sent but no trade; all blocked; no signal. Follows the setup: cost_filter,
    spread, not_shortable, halted (a stock's trading halt), liquidity_cap, quote, passed, and `other` for price reasons. Account: lot_cap, max_positions_setup,
    opposite_side, already_in_symbol, twin, slots, buying_power, shock, and `other` = "daily loss limit" (account halt). Setup's own brakes, shown
    apart: setup_daily_loss, burst_brake. "missed: triggered" and "position mismatch" = system. Upper bound: a blocked signal counts once per setup + symbol + side + day, and
    not if that was traded that day; add them to days since 12-02 for the PACE only (30-trade count unchanged), rerun the class. Do it for all blocks and
    for account blocks only. Call it a ceiling, not a proposal. STUCK is not a reason to remove, bench or loosen anything.
12. **T4 by the code.** Rare = lifetime signals / seated days < 0.5 as of 12-24 (it can change; not "never"). FOOTRACE-EXIT exemptions = rare + the 11
    ADMITTED_1120 names; COMPASS_EXEMPT is NOT an exemption there, only in RETIRE-R3, as are Testing H's seats. RETIRE-R3 counts TRADED days in code (rule text says
    active sessions): use the code, say so. Rules act only at a Friday-type review, so give the first review after the count. Reaching a count is not failing a rule.
    Crossers since 12-02 = every setup whose BOTH legs were first met 12-02..12-24, including those since moved or removed; freeze the record at the crossing
    day and report later days separately, with n and no verdict. Run T4 only after T2 is frozen and scored. Configurations: planned 6 + F0b = **7**; anything else is
    exploratory, counted, and cannot change a verdict.
