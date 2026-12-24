Educational only - not financial advice

# A7 amendments (critic, 2026-12-24)
Written before any test was scored. Only structure, row counts, enabled counts, published audit numbers and rule texts were
inspected. No arrival rate, active-day comparison, before/after comparison or December poll time was computed. Every item is
stricter or clarifying; where two readings are possible, the one less favourable to a PASS decides. PREREG bars otherwise stand.

## Seats and audit
1. **Empty seats** = 25 minus enabled setups in the frozen setups/<date>.json, A-H, sessions 12-07..12-24. The snapshot wins over
   a note's count; list every mismatch. Totals that must reproduce for the hold-out: 46, 46, 45, 45, 45, 45 = 272 seat-days (227 without 12-24).
2. **Audit in force** for session D = the last note written before D's open, after that night's fills. Two notes on one signal window
   (12-04/12-06, 12-11/12-13, 12-18/12-20) are ONE audit: use the later. There is no note for 12-24's evening; it is not needed.
3. **Audit-free seats after fills** (fixed now, from the notes and ledger): 12-07..12-09: 0; 12-10 A9 D8; 12-11 A9 D8; 12-14 A10 C7;
   12-15 A8 G12 F6 C3 (12-14 audit less GEN-BATCH-10); 12-16 G12 A8 F6 D4 C3; 12-17 A7 D6 F5 C2; 12-18 G11 D6 F5 C2;
   12-21 G7 D3 B1 C0 (12-20 audit less GEN-FILL-1221); 12-22 B1 C1; 12-23 A11 B1 C1; 12-24 H12 A11 E3 B1.
   Hold-out total 20+24+11+2+13+27 = **97 seat-days (70 without 12-24)**. T4 case (i) uses exactly these.
4. **Rule version.** SEAT-MIN (>= 10 signals) first acts in the 12-22 evening audit, so for session 12-23, not 12-22. Never apply it
   backwards in a headline; a "what if SEAT-MIN always" cut is exploratory and counted.
5. **Not audited is not free.** The 12-16 audit skipped G and H: their 12-17 seats are "not audited", never "free" or "fail".
   Seats a note halved as borderline (D on 12-16, C on 12-21..12-23) are "held borderline". G's "keep changes minimal" seats
   (12-15, 12-16) stay audit-free, but are tagged "reserved" in the T1 split.
6. **Skip share** = resource skips / ALL signal rows (this reproduces the published shares; the 12-17..12-23 counts match exactly).
   `halted` (a symbol trading halt) and `liquidity_cap` are NOT resource skips. An account halt appears as reason "daily loss limit"
   inside bucket `other` (A-H: one row, E 12-02) and IS one. "missed: triggered" is never in the numerator.
7. Latch and burst rows inflate the denominator and hide skips. Next to every share also print skips / (skips + submitted); no bar.

## T1, T3: one cause per empty seat-day
8. **Gate order, first match wins:** (a) not audited; (b) audit fail, split b1 account share > 1%, b2 only a setup with >= 10 signals
   > 5%, b3 only a setup with < 10 signals > 5%; (c) held borderline / reserved; (d) cadence or hold: an audit-free seat with
   an eligible, already existing candidate withheld by batch timing or an owner hold; (e) candidate existed but was rejected for that
   account (crowding, overlap, opposite side, twin); (f) supply: no eligible candidate. The causes must sum to all empty seat-days.
9. **Gate order is not the bottleneck.** An audit-blocked seat was only BINDING if an eligible unplaced candidate remained after the free
   seats were served. Publish a second column: for each session, binding-audit seats <= eligible unplaced candidates left; the rest go
   to supply. Any sentence about "the bottleneck" uses this column. If the two columns name different winners, say so.
10. **Eligible candidate** = named in that night's note or ledger as passing the rule in force then. Not eligible: rejected copies, setups
    on owner hold (count as hold), graduates failing avg R w/o best day, ideas, and anything known only later. A generator batch
    that was not run counts as at most 5 candidates per calendar week; unplaced picks that existed count once each, not once per
    account. Do not count unscored pool rows as supply. Where the notes are silent, mark "unknown", and report its share.
11. Seat-days are not independent: one unfilled seat repeats nightly. Report also the number of distinct account spells. T1 room: a lot =
    one trade open from entry to final exit; peak is per account (400 is per account). The peak is from closed Live trades.

## T2a (weak power; expect "not shown")
12. Unit = account x distinct audit (item 2) with >= 3 later sessions, i.e. audits governing 12-07..12-22. Later windows overlap almost
    wholly: also print the result on non-overlapping windows only. Audit label = the published verdict; unaudited nights are dropped.
13. The FAIL test and the outcome share the same > 1% line and Testing H's lot cap, so persistence of one account could "prove" the
    audit. "Works" therefore also needs: the 2x ratio holds with H left out, and the range excludes equal when resampled
    by ACCOUNT as well as by day. Report b1, b2 and b3 failures separately (most blocked seats come from b2/b3).
14. If PASS has zero exceedances the ratio is undefined: use the difference, and require >= 3 FAIL exceedances from >= 2 accounts.
    Otherwise the verdict is "not shown", never "the audit does not work". PASS accounts got the fills; state that confound.

## T2b (very weak power: 3 dates)
15. **Events by snapshot net change >= 3:** 12-07 B +6, E +8; 12-15 C +4, F +4; 12-21 G +4, D +3. No others. (A 12-15 is +2 net,
    B and C 12-21 are below 3.) That is 6 events on 3 dates, so the effective sample is about 3.
16. **Incumbents** = setups enabled in the same account on every session of both windows; arrivals, moves and removals are excluded from both
    numerator and denominator. Windows: up to 5 sessions each side, never crossing another event or a >= 3 net change in that account. The 12-07
    pre window is 12-02..12-04 (old account halt and a lot-cap spike on 12-02): also show it without 12-02.
17. **Controls** = accounts with NO gross addition that date (12-07 H, G, C, A, D, F; 12-15 H, G, B, D, E; 12-21 H, A, E, F). B and C on
    12-21 are not controls. H's lot-cap swings dominate: "safe" must hold with H in and with H out of the controls.
18. Upper limit = the larger of the session bootstrap within events and a t range over the 3 event dates (2 df). "Safe" only if that is
    <= +0.5 points. Otherwise "not shown safe", which is not "harmful". Always print the incumbents' active-day change
    beside it, and never quote "safe" without it. Post-12-21 is 4 sessions with the half day, 3 without.

## Arrivals
19. **Arrival** = first enabled anywhere in the data (10-06 on, any account including Gen and Graveyard) on or after 12-07, in A-H. This gives
    24 fit arrivals in only TWO cohorts: 12-07 (14: 9 generator, 5 Workbench copies; 8 fit sessions) and 12-15 (10 generator;
    2 fit sessions) = 132 fit seat-days. The hold-out has 20: 12-17 (5 copies) and 12-21 (14 generator, C5-NMW-S-short).
20. **Not arrivals, reported apart:** Gen to testing moves (GEN-261023-06, -261020-10, -261020-09, -261022-02, -261023-02) and the
    Graveyard revival (ST1-REVIVE, 12-17). A move adds no new information; it only shifts it. PYR4W2 was never seated. A Workbench copy IS an
    arrival, but show copies and generator picks separately; a copy trading its parent's symbol + side is not fresh.
21. **No survivor bias.** Rate = pooled total / total SEATED seat-days, from each arrival's first enabled session to its last, zero-trade
    setups and zero days included. Never average only active setups, never drop slow, latched or removed ones, never use
    screen "trades per day". No fit rate may use any session after 12-16.
22. Fit arrivals do not suffice for a precise rate: two cohorts, accounts B, E, A, F, C only, few tapes, first days of life. State it.
    Resample arrivals within cohort and sessions; also print each cohort's rate and use the LOWER range limit found.

## T4 freshness and the bar
23. **"Another testing setup"** = any other setup in A-H or Gen that session (Graveyard excluded), over the full day, including fellow arrivals. Loose:
    any such entry in [t - 10 min, t], same-minute ties count as not fresh. Leveraged or inverse twins count as different symbols; say
    so (it flatters freshness).
24. **Hypothetical setups have no symbols**, so none may be invented. Learn a NET rate on fit arrivals: F(all) minus F(without them),
    where F = system fresh active days. This also subtracts freshness that an arrival takes from incumbents. Compute it leaving out
    one arrival at a time and leaving out a whole cohort at a time; the LOWER per-seat-day rate feeds the verdict.
    The gross rate may be shown, labelled gross.
25. **Added** = net rate x empty seat-days (item 3 for case i, item 1 for case ii). No persistence, no compounding, no credit for a
    seat after its account fails. On 12-24 scale the rate by that day's incumbent active-day rate over the other hold-out
    sessions' (capped at 1). A week = 5 sessions; the hold-out is 1.2 weeks with 12-24 and 1.0 without.
26. **Denominator** for the % = actual strict fresh active days of A-H PLUS Gen on the same sessions (the lower % decides). A-H only may be shown
    beside it, without a verdict.
27. **The bar is partly mechanical.** 97 free seat-days are 10.5% of A-H's seated 928 and 8.9% of A-H + Gen's 1,092, so an ordinary
    arrival rate alone lands near +9-10%. Print this line next to the result. A PASS means "seats are worth filling", not that the audit
    is wrong or that a rule should change.
28. **"Lower limit > 0" can hardly fail** for a gross count. PASS therefore needs the point >= +10% AND the lower limit >= +5%, on the net rate, with
    12-24 in AND out (the lower verdict stands). A point >= +10% with a lower limit under +5% is PROMISING. +5% to +10% is PROMISING
    only if the net lower limit is > 0. Else FAIL. No rounding: 9.96% is under 10%.
29. **Only case (i), strict, net carries the verdict.** Case (ii), loose and raw are ceilings; none may be quoted as the finding. Case (ii)
    extrapolates to 45-46 extra setups when the largest cohort seen is 14-15.
30. **Supply cap.** T4 assumes every free seat had a candidate. Beside the verdict print the same number capped at the eligible
    candidates per night from item 10. If the capped number is below +5%, the summary must lead with "supply, not seats".
31. **Check on real data, no bar, after the verdict:** the fit rate's forecast vs what the 20 hold-out arrivals made. A miss of
    more than one third is reported in the headline; the rate is not re-fitted.

## T5, readouts, half day
32. Poll `ms` is fetch time only and `t` is a start time. Use the POLLCOST method: busy D = t[k] - floor_minute(t[k-1]) - 63 s; decision poll =
    last completed minute % 5 == 4; 09:35-15:50 (to 12:50 on 12-24). Late = D > 200 s; also print > 297 s (misses the next decision).
    200 s is the shadow-scan limit in config, not a live-order deadline: say so. Count dropped pairs and run handovers (cold starts).
33. "Carry" must use the larger published slope: 4.58 s per setup, upper limit 6.38 (POLLCOST held-out), not only 1.10. Add slope x (25 - seats)
    to EVERY decision poll and recount; carry needs <= 1% in each account on the upper limit, not only pooled. B (25 through 12-18)
    and E (25 on 12-07/08) are the only direct observations at 25. Testing A's shadow lane is flagged.
34. **No arrival can have 15 active days yet:** at most 14 sessions exist from 12-07. The count is 0 by construction and is not a finding.
    Give only a labelled projection (active days per seated session), with zero-pace arrivals kept in the denominator.
35. Arrivals' R is description only: LR8, avg R, w/o best day, w/o top 2 days, best-day share, day t, by cohort. No setup verdicts (all under
    15 active days). A blocked signal's R is never estimated.
36. 12-24 is a session in every headline and every headline is repeated without it. Bootstrap draws keep it at its own weight, never
    scaled up to a full day.
37. **Verdict words:** few clusters (14 sessions, 3 fill dates, 2 fit cohorts, 8 accounts). A test that misses its bar is "not shown", not proof of the
    opposite. Rules in window to print with every figure: SEATS-25 12-07, ROT-B5 12-09, GEN-BATCH-10 and ROT-B6 12-15, WBDEPLOY 12-17,
    FRIDAY-1218 / ROT-B7 / GEN-WEEKLY / GEN-FILL 12-21, SEAT-MIN from the 12-22 evening audit.
38. **Configurations:** planned 14, plus 6 required here (T2a without H; T2b without H; T2b without 12-02; T4 leave-cohort-out; T4 supply
    cap; T5 upper slope) = **20**. Anything else is exploratory, counted, and cannot change a verdict.
