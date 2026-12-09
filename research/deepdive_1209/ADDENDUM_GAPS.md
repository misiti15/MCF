Educational only — not financial advice.

# Deep dive addendum: gap follow-ups (2026-12-09, session 12-09 closed)

Companion to `REPORT.md`. A coverage review found five gaps. Each one was investigated and then re-run by a separate skeptic with separately written scripts. This file keeps only what survived. Basis everywhere: Live = journal run 1, LR8 R after costs, identical signals counted once. What-if numbers are corrected what-if (`mcf.report.c3score.whatif_corrected`) and are labelled. Counterfactual replays (THEN's Live lots replayed under the 12-08 rulebook) are labelled "counterfactual". The locked block was not touched.

## Plain-English summary (for the owner)

1. **The main verdict holds: nothing man-made caused the decline.** Runtime code, data feed, libraries, borrow lists, the symbol universe, fills, broker records and the 12-09 session were all checked. Together they add almost nothing (code-caused at most about 4R in NOW).
2. **One real correction: today's rules would have capped THEN's big days.** Replaying THEN under the 12-08 rules (mainly the 12-03 "-2R stop counts open R" plus the burst brake) gives about +83R instead of +222R. 11-20 still makes about +105R instead of +201R, so a trend day is capped, not erased. The same rules cut THEN's losing days by about 96R. This is a trade-off, not the cause of NOW losing.
3. **Man-made share of the decline: about 5-20%, not 5-15%.** Counting both directions of the comparison (THEN under NOW rules, NOW under THEN rules), rules explain about 9-19%. The "4-7%" line in the report was too low for the full 12-08 rulebook.
4. **The other 26 board setups did not decline; like-for-like they are flat.** Their THEN was dragged down by two loss events (11-20 and L3-WB4 on 11-25). No board setup has a decline that 11-20, 11-25, selection or a tiny sample cannot explain.
5. **12-09 was a strong day (card +38.5R) but one setup carried it** (RW7 +30.7R, 80%). Without the best day the card's NOW record is still negative (-0.063R per trade), so the decline has not reversed. Every safety rule worked on 12-09; one reporting gap was found (fill-level broker checks have not run since 12-04).

## Gap 1: Can the THEN upside still happen under NOW rules? (g_pileup)

**Verdict (skeptic-checked): Yes, partly.** The 12-08 rulebook would cap a THEN-style trend day by about 140R over THEN's 12 sessions, mostly via the 12-03 open-R latch. It does not explain why NOW is negative.

**Upheld numbers (counterfactual, Live lots only, LR8, no what-if; skeptic's conservative basis, investigator's range in brackets):**

| Scope | THEN actual | THEN under 12-08 rules | Notes |
|---|---|---|---|
| Card union, 12 sessions | 2,608 lots, +222.2R, avg +0.085 (w/o best day +0.009, w/o top 2 -0.025, day t +0.23) | 1,596 lots, +82.7R, avg +0.052 (w/o best day -0.016, w/o top 2 -0.058, day t -0.37) [+77.0 to +90.9R] | About 37% of THEN R allowed |
| Top-5 days (11-20, 11-16, 11-13, 11-12, 11-17) | +395.1R | +159.5R [167.6-176.4] | |
| 11-20 | +201.2R | +105.3R [103.4-106.5] | 52% kept: capped, not erased |
| Other 7 days | -172.9R | -76.8R | Same rules cut losses by about 96R |
| 11-25 | -127.9R | -44.7R [-48.1] | |
| THEN without 11-20 | | 1,428 lots, -22.6R, -0.016/trade | vs NOW -0.063: about 0.047R/trade still not explained by rules |

Cost of each rule over THEN12 (one switched off at a time; effects overlap, do not add): open-R counting 80.4R [80.1], whole latch 43.0R, burst brake 35.4R (all on 11-12/13/16/17; 0R on 11-20, where the latch fires first; the brake existed from 11-21), cost filter about 6.3R (switched off everywhere; top-5 days -31.2R, other days +25.0R) to 11.0R (H/Gen only, with what-if). Halts and SHOCK-V net +5R (protective). Per-setup cap 100 and 400 slots never bind outside the Graveyard.

The cost is concentrated in four pile-up setups (counterfactual, Live-only): GEN-261026-07 -59.6R, RW7 -33.9R, GEN-261020-09 -30.4R, GEN-261020-10 -16.7R. On the rest of the card union the rules are about neutral (11 worse, 9 better by > 0.5R). Example: GEN-261026-07 in Testing A on 11-20 hit -3.4R with 29 lots open at 13:20 ET; 49 later Live lots worth +58.0R would be blocked.

Validation: on NOW sessions 12-03/04/07/08, latch checking at signal minutes reproduced all 49 actual latch setup-days, 0 missed, never more than 5 minutes late, 0 real Live lots blocked by a false latch.

**Refuted claims:**
- The split "open-R counting cost 156.9R on the top-5 days and saved 76.8R on the other 7" depends on what-if additions. Live-only: -111.8R on the top-5 days, +31.4R on the other 7 (net about 80R either way).
- "The closed-latch-only variant reproduces the report's 4-7% exactly": coincidence. Live-only it gives +163.1R, avg +0.083 (a 0.002R/trade drop, about 1%).
- "Rules explain 47-51% of the 282R gap / 40-45% per session; the report should say so": one ordering only. NOW under THEN-style rules shows the rules protected NOW slightly (card open-latch what-ifs -28.0 / -22.7 / -6.2R at keys 1/2/3; blocking rules +9.8 to +47.9R in NOW). Averaging both orderings per session gives a man-made share of about 9-19%. Totals over 12 vs 7 sessions are not comparable as a share.
- "+-10R error on THEN": not shown by an R-total match on NOW (NOW had no pile-ups). The latch fire-time match above is the real support. Checking the latch only at Live-lot minutes moves THEN to +112.4R (11-20 +135.0R), so the timing choice matters by about 30R.

**Changes to REPORT.md:**
- Decomposition table, "Rule / config effects" row: *"Rulebook-equalised drop -0.137 to -0.142 vs -0.148 actual -> rules explain about -0.006 to -0.011R/trade (4-7%)"* is right only for a rulebook without open-R counting. **Corrected:** "Per trade, the rule share is about 1-7% without the 12-03 open-R latch and about 19-26% with the full 12-08 rulebook (THEN replayed under NOW rules). Counting both orderings (THEN under NOW rules, NOW under THEN rules), rules explain about 9-19% of the per-session decline. The 12-08 rulebook would cap a THEN-style trend day: about -140R over THEN12 (about -95R on 11-20), while cutting THEN's losing days by about 96R."
- Same row: *"rule-enabled pile-ups (cap raises REPV 11-12 / TSZ1 11-17: 390 lots +61.7R)"* stays true for THEN, but under NOW rules these lots are stopped by the open-R latch and burst brake (65 kept, -7.2R), not by the caps.
- Verdict table, first row (*"Rule/config changes overall ... -0.006 to -0.011R/trade of -0.148"*): **corrected** to "Ruled out as the cause of NOW being negative; about 5-20% of the decline depending on counterfactual ordering; caps THEN-style trend days by about 140R (THEN12, counterfactual)".
- Summary line 1 (*"about 5-15% of the drop"*): **corrected** to "about 5-20% of the drop".

## Gap 2: Board-union setups not decomposed (g_board)

**Verdict (skeptic-checked): No decline in the 26 board-only setups; on a like-for-like basis the group is flat.** This does not "strengthen" the conclusion (the investigator's word); it is consistent with it.

**Upheld numbers (Live, LR8):** counts 32 card, 55 board, 29 in both, 26 board-only, 3 card-only.

| Group | Window | Trades | Total R | Avg R | w/o best day | w/o top 2 | Day t |
|---|---|---|---|---|---|---|---|
| Board-only (26) | THEN | 2,018 | -260.7 | -0.129 | -0.178 | -0.192 | -1.35 |
| Board-only (26) | NOW | 835 | +32.2 | +0.039 | +0.009 | -0.025 | +0.97 |
| Board-only (26) | 12-09 | 112 | +37.7 | +0.337 | | | |
| Board-only, like-for-like (24 with trades in both windows; THEN without 11-20 and L3-WB4 11-25) | THEN | 1,502 | +62.1 | +0.041 | -0.078 | | +0.20 |
| Same, like-for-like | NOW | 772 | +12.4 | +0.016 | -0.014 | | +0.61 |
| Same, without Graveyard-account lots | THEN / NOW | | | +0.003 / -0.004 | | | |

- 11-20 for this group: 323 trades, -186.8R (Setup Generator -99.1R, Graveyard -63.6R, Testing D -38.3R; GEN-261019-04 alone -99.1R).
- A second THEN loss event: L3-gap-slope-rsi5hi-FD-WB4 -136.0R on 11-25 in Testing B (193 lots).
- Selection is visible here too: pool excess +0.207R/trade before board entry, -0.014 after (card +0.292 vs -0.045).
- Rules-equalised (corrected what-if key3): THEN -0.019, NOW +0.077, 12-09 +0.377. Most of the NOW burst-brake cost is on GEN-261022-01 (Graveyard, 12-02) and GEN-POD1022-01 (Gen, 12-01), two setups that did well anyway.
- Per-setup: GEN-261023-07 (one THEN day, 11-25 +90.8R = 133% of THEN R; w/o best day -0.292 THEN vs -0.285 NOW, no robust decline). MF4 (no decline outside 11-20). GEN-261019-10 (+0.116 -> -0.025, day Welch p 0.53, noise; about 8.5R of an 11.8R gap from rules + entry slip). NM-RWN4 and NM-RWN5-WB3: one session per window, no verdict.
- GEN-261026-08: the plain-average drop (+0.387 -> -0.338) is mostly the outcome of the 0.15R cost filter, a rule active in BOTH windows (one 12-02 09:55 basket of 7 blocked signals). Its THEN was already about zero on robust terms (w/o best day +0.001; 11-17 = 100% of THEN R). 13 NOW trades: no verdict.

**Refuted claims:**
- "The group improved / strengthens the conclusion": part of NOW +32.2R is composition (GEN-261202-02, -03 with no THEN record; GEN-POD1022-01 one session each window; GEN-261022-01 +33.0R in the Graveyard). Without these four, NOW is -0.050.
- "THEN was hurt by 11-20" is incomplete: L3-WB4 11-25 (-136.0R) is the second event.
- "Picked the night before, THEN -0.355": 136.0R of -235.9R is L3-WB4's single on-board day; without it -0.212.
- "20 of 26 show no decline": holds only against full THEN. Against THEN without 11-20, 9 of 24 decline; the extra ones (GEN-261019-04, GEN-261026-06, GEN-261026-02, GEN-261022-01) are explained by a one-day THEN record (GEN-261019-04's THEN without 11-20 is 114% one day) or by losing in both windows. No unexplained decline is added.
- 12-09 board-only +37.7R is mostly Graveyard lots (+33.3R; GEN-261026-02 +25.5R). Without Graveyard: 54 trades, +4.4R.
- Minor wording: CWT14-WB5's 12-09 lots were entered 10:05-10:50 ET (19 of 24 after 10:40), not 10:45-10:51.

**Changes to REPORT.md:** none to the conclusion. Add one sentence after the group table: "The 26 board-only setups show no decline; like-for-like (same setups, THEN without 11-20 and L3-WB4 11-25) they are flat, +0.041 -> +0.016 avg R (w/o best day -0.078 -> -0.014)."

Open (investigator, not skeptic-tested): with blocking rules removed in BOTH windows (corrected what-if key3) the card change is -0.041/trade instead of -0.148, because the 11-25 Testing H -20R halt removed -205.7R of THEN losers. On that basis THEN's +222R was itself partly a rule outcome. The report's "rulebook-equalised" means THEN under NOW rules; it should say so.

## Gap 3: Live-path runtime code and data-source changes (g_runtime)

**Verdict (skeptic-checked): No runtime, data-source or dependency change explains the decline.** Code-caused change on NOW lots is at most about 4-5R, against about -87R within-setup change and about -141R for the card group.

**Upheld numbers (Live, union, non-Graveyard):**
- 62 live-path commits audited. Within-setup execution (42 setups, 1,471 NOW lots): entry slip +0.0218 -> +0.0256 R/lot (about -5.6R), initial-stop slip -0.029 -> -0.047 R per stop lot (-4.5R; mostly market: the week of 11-02 was already as bad), target fill slip -1.5R. Within-setup avg R change -86.6R.
- 11-20 cent rounding of broker stops/targets (commit b38a169816): stop -0.0072R per stop lot, target -0.0054R per target lot; NOW share about -3.6R, an **upper bound** (it also removed premature stop-outs from round(): exact stop fills at round(stop) fell 16.2% -> 5.7%).
- ARENA sizing 12-02: Testing H median lot notional $3,316 -> $392; fills did not degrade (H entry slip 0.0212 -> 0.0229 R/lot, stop slip -0.0605 -> -0.0533). Config did not reload mid-session on 12-01.
- Feed: SIP in all 38 committed default.yaml versions; median bar age at decision 1.24-1.30 min in every account and window; 0 outages.
- AV50: 5 lots, -0.64R. Burst brake first fired 11-23 10:15 ET (merged mid-session 11-20, took effect next session).
- Dependencies are unpinned (pandas 3.1.2 published 11-30; pandas 3.1.1 already on 11-04, so live most likely ran pandas 3.x through THEN too). Session replay on pandas 2.3.3 matched Live 95-100% in both windows (RW7 NOW 129/129), so library versions did not change signals.
- Exit-reason shifts are setup mix (timestop exits are all ULT-05).

**Refuted / corrected claims:**
- "No workflow file changed after 11-21": true only for the five trading workflows. options_watch.yml (12-02) uses the same shared SIP data key; measured effect 0R (bar age 1.26 min, quote age 0.8 s, signal-to-fill 55.6 s inside its window, no worse than elsewhere). primary-candidates.yml FR-PLAN-SYNC (12-04) changes the Graveyard foot-race plan; Graveyard only, not audited, likely immaterial.
- "U9-TGT 0 skips": 1 THEN and 2 NOW skips; negligible.
- "Target non-fill rate 0.3-1% in every account": across accounts the proxy rate went 0.28% (16/5,744) -> 0.57% (7/1,234), Fisher p 0.16, two NOW events on the same MP print: not significant. Testing G NOW 2.8%, Testing A 1.55% on small bases.
- "Testing H cost per lot is share-count invariant": booked cost fell 0.043 -> 0.024 R/lot, most likely setup mix plus the 0.15R cost filter.

**Changes to REPORT.md:**
- Verdict table row *"Paper target not filled although price traded through it | Confirmed standing leak, both windows (1.5% THEN, 1.6% NOW of non-target lots in D/E/F)"*: **corrected** to "Confirmed standing Alpaca paper-simulator effect (a resting limit fills only when the NBBO crosses it; SIP prints through the limit do not fill it), present in every account since October, not an MCF bug. Rate about 0.3% THEN vs 0.6% NOW across accounts on the strict proxy (p 0.16), 1.5-1.6% in D/E/F on the report's looser proxy. Union cost about 5.1R THEN, 6.0R NOW." Verified at order level in Testing H (ANF 11-03, CDRE and APMD 11-16).
- Confirmed defect 1 in REPORT.md (*"Check the bracket take-profit leg status ..."*): answered for Testing H. It is the paper simulator; no code fix. Remaining: order-level check for Testing D/E/F/G needs their read-only keys.
- Add to the verdict table: stop/target rounding, ARENA sizing, dependencies, options_watch, feed (rows below).

## Gap 4: Borrow, universe and symbol availability (g_borrow)

**Verdict (skeptic-checked): Borrow, universe and capacity changes explain about 0R of the decline.**

**Upheld numbers:**
- ETB gating: same rule (shorts.require_easy_to_borrow: true) all window. On all 9 borrow-file days (11-04, 11-05, 11-27, 11-30, 12-03, 12-04, 12-07, 12-08, 12-09): 0 Live short lots on non-ETB names, 0 ETB skips of ETB names.
- ETB-blocked signals were losers in both windows (corrected what-if, block lifted, hypothetical): THEN 1,289 signals -369.4R, NOW 651 signals -63.8R.
- THEN union shorts on names that lost availability in NOW were net losers: 51 lots -17.4R to 145 lots -24.3R depending on definition. MP (+17.7R), AAOI, FIG, SLB, BLDR, NBIS, SNOW stayed ETB.
- Universe 4,791 THEN vs 5,057 NOW names; no universe, min_price, ADV-tier or shorts config change; 58/58 setup symbol filters unchanged. Mix part of the avg R change: card +0.005 (volume) / -0.001 (price) of -0.148; RW7 -0.028 / -0.012 of -0.310.
- Capacity (corrected what-if): per-setup-cap blocks THEN 417 symbol-days +114.5R, NOW 0; slots 0 / 0; buying power THEN 15 (+2.1R), NOW 0; liquidity cap THEN 78 (+22.8R), NOW 34 (+0.3R).
- No locate or short-type rejections. Delistings and splits under 4R in total (data is split-adjusted).

**Refuted / corrected claims:**
- "Blocked THEN signals were much worse (-0.287 vs -0.097 per signal)": an artefact of first-signal dedup. On all rows: about -0.109 THEN vs -0.098 NOW, essentially equal.
- "Borrow flags are morning snapshots": 11-27 (the only in-THEN file) and 11-30 were fetched after the close, 12-03 at 10:49 ET. 0-mismatch result still holds.
- "Every top THEN short winner stayed ETB": SU (+5.4R THEN) was not ETB on 12-04 only; immaterial.
- The spread part of the corrected what-if is about 0 for run-2 rows (spread_bps mostly missing), so the correction is effectively the 0.05R haircut. Labelling caveat.
- "NOW less constrained" excludes the -2R per-setup stop: its blocks rose from 81 to 630 symbol-days, but they blocked losers (corrected what-if THEN -24.2R, NOW -24.4R). It protected NOW.
- Missed by the investigator: the split-tape short gate (switched off in Testing G 11-12) blocked 83 union short signals on 11-11 only, -52.4R corrected what-if: losers, THEN only.

**Changes to REPORT.md:** none to the conclusion. Add rows to the verdict table (below).

## Gap 5: 12-09 session and broker fill coverage (g_today)

**Verdict (skeptic-checked): Nothing on 12-09 or in the broker checks points to a man-made cause.**

**Upheld numbers:**
- 816 submitted signals = 816 journal trades in all 10 accounts; 0 duplicates; 0 open at the close.
- Latch: 27 setups reached <= -2R at an account check; 0 entries after (skeptic's stricter test). The big losses after a latch came from lots already open: CWT14-WB5 (Testing D) 24 lots, -14.67R, 22 held at the 10:55 latch; GEN-261029-01-WB1 (Testing B) 22 lots, -15.25R. B WB1's latch blocked 222 signals worth -200.7R (corrected what-if): it saved R.
- Gen -20R halt: realized -15.97R + open -4.92R at 13:14 ET; first halt skip 13:14:28; last entry 13:10:18; the 23 halted signals were -10.86R (corrected what-if, halt regex bypassed): the halt saved about 10.9R.
- 14:23 hand-over to the standby run: no signal or exit lost or doubled; latches and the Gen halt carried over (shown by 0 entries after any latch).
- Card union 12-09: 181 trades, +38.5R (+0.212); RW7 58 trades +30.65R (80%); without RW7 +7.85R. Card NOW + 12-09 (8 sessions): 1,136 trades, -21.3R, avg -0.019, w/o best day -0.063, w/o top 2 -0.082, day t -0.80, 38% green. All 58 NOW + 12-09: 2,083 trades, +48.6R, avg +0.023, w/o best day -0.015, w/o top 2 -0.031, day t +0.57. Rule change in effect on 12-09: ROT-B5 (rotation).
- Broker: for 9 non-H accounts, Alpaca day P/L = journal P/L to the cent on every NOW day and 12-09, except Testing G 11-30/12-01/12-02 (the known SOXX phantom drift). Caveat: regulatory fees post the next day (under $0.50 per account-day). Testing H fill by fill through 12-09: 0 price or quantity mismatches; cash = journal every day.
- Fill prices vs SIP 1-minute bars (5,603 lots, all accounts): 0 quantity mismatches; every entry within 50 bp of its minute range. Adverse fill beyond the prints: card 0.011R/trade, non-union 0.0105R/trade: no execution penalty specific to the leading setups.
- 12-09 off-market stops: 8 long stop-outs > 20 bp beyond any SIP print, 7 at 14:00:07-14:00:58 ET (likely the FOMC decision; not verified online). Cost 7.78R (Graveyard 7.05R, B 0.41R, Gen 0.33R; the investigator's 6.85R split was a typo), 0R in union setups.

**Refuted / corrected claims:** the Graveyard split (above); "to the cent" needs the next-day-fee caveat; "14:25 check ran in 10/10 accounts" could not be fully confirmed from journals (poll logs not kept); no R effect.

**New finding (skeptic):** fill-level broker checks (source "alpaca") exist only on 11-30, 12-01 and 12-03, in every account. None ran on 12-02, 12-04, 12-07, 12-08 or 12-09. `reconcile_pl` falls back to the status snapshot when Alpaca portfolio history lacks the date at EOD, and the fill check only runs on the "alpaca" source. Cash totals still match, but per-setup fill attribution on those days is unverified outside Testing H.

**Changes to REPORT.md:**
- Windows line (*"12-09 is a partial session and is excluded (card union 12-09 partial: 30 trades, +16.1R)"*): now closed. **Corrected:** "12-09 full session: card union 181 trades, +38.5R (RW7 +30.65R = 80%). Card NOW + 12-09: avg -0.019, w/o best day -0.063, day t -0.80: no reversal of the decline."
- Uncertainty line (*"12-09 open-latch fires (B GEN-261029-01-WB1, D CWT14-WB5) could not be checked mid-session"*): **resolved**, no leak.
- Uncertainty line (*"Broker verification at fill level covers Testing H only. The other 9 accounts are verified at day level (within $5/day)"*): **corrected** to "Day P/L matches to the cent in all 9 non-H accounts for NOW and 12-09 (except Testing G's SOXX phantom drift); fill-level checks ran only on 11-30, 12-01 and 12-03 (23 account-days, 8,324 fills, 0 mismatches) and have not run since 12-04."

## Updated man-made causes verdict table (new rows)

Adds to the REPORT.md verdict table. R effects are on NOW for union/card setups unless stated; "counterfactual" = THEN Live lots replayed under the 12-08 rulebook.

| Candidate cause | Verdict | R effect | Evidence |
|---|---|---|---|
| 12-08 rulebook as a whole, applied to THEN | Confirmed rule effect; caps trend days; not the cause of NOW being negative | Counterfactual: card THEN12 +222.2 -> +82.7R (11-20 +201.2 -> +105.3R; other 7 days -172.9 -> -76.8R). Man-made share of the decline about 9-19% with both orderings | tables/gaps_pileup_summary_variants.csv, gaps_pileup_robust_group.csv |
| Open-R counting in the -2R stop (HALT-SCALE 12-03) | Confirmed; cuts both tails | Counterfactual net -80R on THEN12 (Live-only: -111.8R top-5 days, +31.4R other 7). In NOW it protected slightly | gaps_pileup_summary_variants.csv |
| Burst brake under THEN conditions | Confirmed; pile-up days only | Counterfactual -35.4R (11-12/13/16/17 only); NOW -3.3R (report) | gaps_pileup_summary_variants.csv |
| Cost filter 0.15R in H/Gen under THEN conditions | Small, two-sided | Counterfactual -6.3R (all accounts, Live-only) to -11.0R (H/Gen, with what-if) | gaps_pileup_summary_variants.csv |
| Per-setup cap 100 / 400 slots / buying power | Ruled out in NOW | 0 blocks in NOW outside the Graveyard; caps only bound in THEN (+114.5R blocked, corrected what-if) | gaps_borrow_capacity_skips.csv |
| Board-only setups (26) | Ruled out: no decline | Like-for-like +0.041 -> +0.016 (w/o best day -0.078 -> -0.014) | gaps_board_robust_3win_58.csv |
| GEN-261026-08 cost-filter basket (same rule both windows) | Rule outcome, not a rule change; no verdict (13 NOW trades) | 80-100% of its plain-average drop; one 12-02 basket | gaps_board_decomp_58.csv |
| Stop/target cent rounding (11-20, b38a169816) | Confirmed code change; negligible | <= -3.6R on NOW lots (upper bound; also removes premature stop-outs) | gaps_runtime_change_audit.csv |
| ARENA lot-size cut (12-02) | Ruled out | Testing H/G fills unchanged or better | gaps_runtime_exec_by_period_union.csv |
| Unpinned dependencies (pandas 3.x, numpy, pyyaml) | Ruled out (indirect) | Session replay matches Live 95-100% in both windows | REPORT tables/gap2_replay_match.json |
| options_watch.yml on the shared SIP key (12-02) | Ruled out | 0R; bar age and latency unchanged | g_runtime verify |
| FR-PLAN-SYNC (12-04, Graveyard plan) | Not audited; Graveyard only | Likely immaterial | g_runtime verify |
| Feed / poll cadence change | Ruled out | SIP throughout; bar age 1.24-1.30 min everywhere | gaps_runtime_exec_by_period_union.csv |
| ETB gating / U9 borrow list | Ruled out | 0 mismatches on 9 days; blocked signals were losers both windows | gaps_borrow_etb_daily.csv |
| Names losing borrow / universe status | Ruled out | Those names were THEN losers (-17.4 to -24.3R) | gaps_borrow_persetup.csv |
| Universe size and symbol mix | Ruled out | Mix part <= 0.005R/trade for the card group | gaps_borrow_mix_decomp.csv |
| Split-tape short gate removal (11-12) | Ruled out | Its blocks were losers (-52.4R corrected what-if), THEN only | g_borrow verify |
| Locate rejects, delistings, splits | Ruled out | 0 rejects; < 4R in total | gaps_borrow_persetup.csv |
| 12-09 latch / Gen halt / 14:23 hand-over | Ruled out | 0 entries after any latch or halt; 816/816 signals = trades | gaps_today_latch_1209.csv, gaps_today_latch_check_verify.csv |
| Fill prices vs SIP market | Ruled out | Adverse bound 0.011R/trade card = 0.0105 non-union | g_today fill checks |
| Paper stop fills off-market at 14:00 ET 12-09 | Confirmed paper effect; not union | 7.78R, 0R in union setups | gaps_today_offmarket_exits_1209.csv |
| Paper target non-fill | Confirmed standing paper-simulator effect, both windows | Union about 5.1R THEN, 6.0R NOW (strict proxy, p 0.16) | g_runtime RT2 |
| Journal vs broker (9 non-H accounts) | Ruled out at day level | Day P/L to the cent NOW + 12-09 (except SOXX phantom) | gaps_today_pl_reconcile_all.csv |
| Fill-level reconcile not running since 12-04 | Confirmed reporting defect | 0R on records; attribution unverified on those days | gaps_today_pl_reconcile_all.csv |
| CWT14-WB5 12-09 pile-up (24 entries in 45 min, under burst brake) | Rule-design consequence (exposure), not a decline cause; no proposal | -14.67R on one day | gaps_today_latch_1209.csv |

## Confirmed bugs and ops issues (recommendations only)

No gates or per-setup filters are proposed (guardrail rule 26; the open-R latch trade-off is a separate owner decision under the protected list and epoch rules).

1. **Fill-level broker reconcile has not run since 12-04 in any account.** `reconcile_pl` falls back to `status_snapshot` when portfolio history lacks the date at EOD, and the fill check is skipped on that source. Recommend running the fill check from the activities endpoint regardless of the day-P/L source, then back-filling 12-02 and 12-04..12-09 (GET only).
2. **Installed library versions are not recorded.** Dependencies are unpinned and installed fresh per job. Recommend logging `pip freeze` (or key versions) into status.json; pinning is a live-path change and goes through the normal review.
3. **Corrected what-if spread part is about 0 for run-2 rows** (spread_bps mostly missing), so the correction is effectively the 0.05R haircut. Fix the field or label it (adds to REPORT defect 5, halt rows dropped).
4. **Borrow recorder gaps:** no file 11-06..11-26; 11-27 and 11-30 fetched after the close, 12-03 at 10:49 ET. Recommend a morning-fetch check.
5. **exit_time on some target exits carries the 15:55 flatten time** (5 cases > 50 bp from the stamped minute; price correct). Hold-time analytics could be biased.
6. **Latch restore after the hand-over is mostly silent in logs,** and open-R marks carried by the open-R latch live in memory, so for one poll after a restart the latch counts closed R only. No entry affected on 12-09. Recommend a log line per restored latch.
7. **Two target non-fill proxies are in use** (0.3-0.6% strict, 1.5-1.6% D/E/F loose). Report one, named.

The paper target non-fill (REPORT defect 1) is now explained as the Alpaca paper simulator; it is a caveat on paper results, not an MCF bug.

## Remaining uncertainty

- **Power is unchanged:** 7 NOW sessions (8 with 12-09). A non-natural effect of about 0.2R/trade could still hide in the selection null. The main conclusion is well supported but not "beyond doubt" in the statistical sense.
- **Counterfactual ordering:** the rule share is 1-26% per trade depending on which rulebook is replayed against which window; the 9-19% two-ordering average is the fairest single number.
- **Latch timing in the counterfactual:** checking at Live-lot minutes instead of signal minutes moves THEN under NOW rules by about 30R (+82.7 vs +112.4R). Signal-minute checking is the one validated on NOW (49/49 latch fires).
- **Signal supply** in the counterfactual is assumed identical; THEN-only gates (spread, ETB) are outside the pool.
- **Broker fill-level coverage** outside Testing H: 12-02 and 12-04..12-09 (needs the pipeline fix or read-only keys per account). Order-level take-profit status for Testing D/E/F/G not checked.
- **Installed package versions per job** and the `MCF_DEF_OWN_DATA_KEYS` value could not be read (Actions API blocked); indirect evidence says neither mattered.
- **FOMC attribution** of the 12-09 14:00 ET stop fills is plausible, not verified.

Rule changes inside the windows (research/ledger.jsonl): LR8 11-12, REPV caps 11-12, TSZ1 11-17, U9 ETB list 11-19, stop rounding 11-20, burst brake 11-21/23, ARENA 12-02 (-2R stop everywhere, 0.15R cost filter in H/Gen, 1R = 0.125%), HALT-SCALE 12-03 (open-R latch in A-H), ROT-B5 12-09.

Work: 5 gap investigators + 5 skeptic re-runs + this synthesis. Scripts stayed in session scratch (not committed). Support tables: `tables/gaps_*`.

Educational only — not financial advice.
