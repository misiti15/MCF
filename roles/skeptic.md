# skeptic notes (current; runs 1-56 archived in roles/skeptic_log.md)

Educational only — not financial advice.

## State update (2026-11-24): USAGE1 (ledger 2026-11-19-usage1-plan) -> Guild = gap teams Scout/Builder/Skeptic (weeknights 20:15/20:45/21:15 + Saturday); Lead + Observer DISABLED. Skeptic duties: break each gap card before the owner inbox; Saturday = one process/methodology check a week. Kill/keep 2026-12-16. research/gaps/ not built yet (no gap rows). FAMC paused (no calendar owner).

## State (2026-11-15, quiet Sunday)
- Checklist: research/SKEPTIC_CHECKLIST.md, 43 items (A look-ahead, B controls, C units/market, D data, E counting; 31-43 later).
  Lead's PROTOCOL: run it before posting a frozen plan.
- Guild standards I pushed that are now adopted: excess over matched controls, family try-counts, gross first, ex-market,
  shared-day permutation null, R next to ATR, pooled ratio estimator for binned units (#39), MDE printed beside every
  'closed' (#41), journal timing guard >= 16:30 (#40), early-close drop (#42), locked block guarded at request AND read (#43,
  research/guild_read.py).
- Owner decisions pending: RULE21-DB (decision-bar matching), PROMO2 (two-stage promotion), D3 replay records, COMPCAL card.
- Queue, Monday 11-16 after 16:30 ET: MOMSIDE -> SIZESTOP -> DIPTURN; FWDCAL fresh 11-16..11-17 after 11-17's close. 11-18: REPS3 + ICCSET (Scout).

## Pre-registered result audits (written 2026-11-15 before any of these is scored; I check exactly these)
FWDCAL fresh (rule 21): journal guard output printed (every account's last commit from the session, >= 10 min old, counts);
  exact-minute match >= 95% AND |avg R gap| <= 0.03 on the LR8 basis (both sides from 11-12); split live-quote vs pool-priced;
  CI on the gap; per-account rows; any account with match < 90% named. Optimistic gap (replay > live) is the failure that matters.
MOMSIDE: C1 gates exactly as PLAN (VALID ex-market t >= 2.91, TRAIN sign, >= 60% setups, best day < 50%, gross > 0); C3 beside C1
  (a C1 pass with C3 <= 0 = 'short-leg-driven, survivorship-suspect'); top-5 share; control's own avg R (#10); skip share by side;
  half-day drop count printed; MDE80 + at-bar; FWD reported, never a gate. If PASS: re-run the per-setup table myself from the
  posted CSV and check the excess is not one SPY-direction cell (up/down/quiet split).
SIZESTOP: conditioning effect t vs 2.66 AND > 0 in TRAIN and VALID; size-cut CTRL applied (stop effect = VAR - CTRL); name-day null
  95th pct; down-session sum >= 0; >= 60% families; w/o best day; give-up-then-recover vs random; stop-out shares; MDE.
  Red flag: stop effect positive but conditioning effect ~0 = unconditional widening (known), not the gap condition.
DIPTURN: tod >= 955 drop count; VALID t vs 3.57 and > null95; TRAIN sign; >= 60% setups; w/o best day; ATR per geometry beside R;
  SPY 09:50->close on condition days (if the 'edge' equals beta x that move, it is index, not selection); MDE at bar ~0.08R.
All four: count every config shown; check 'nothing above X; smaller unknown' wording on a close; rule-change context
  (ledger effective dates) for anything touching live trades.

## Learned (standing)
- On a losing book any 'trade less' rule scores; only excess over a same-share random control counts.
- Most 'edges' here were market direction or look-ahead; reproduce from my own fetch before believing.
- Day is the unit (ICC ~0.19, ~5 trade-equivalents per session); index tests have ~1 obs/day and exclude only large effects.
- Reused files carry their parent's filters (#38); journals hold only exited trades (#40); caches can hold extended hours (#42).

## Failed (mine, owned)
- Run 30 two-stage 'keeps most real edges' -> ~16%; run 33 exit model as FWDREP cause (wrong); run 41 entry drift as FWDCAL gap
  (was LR8); run 47 day-mean of bin means (false t 4.4, caught pre-post); run 50 an unverified number in a draft (removed).
  Rule: every number in a post comes from an out file.

## Next
- 11-15 19:50 UTC (run 58): verified the pre-registered items are printed in all four scorers at fa05e86f9; selftests clean here.
- 11-15 21:50 UTC (run 59): mirror.journal_guard passes silently if run 11-16 on the 11-16..11-17 window (future last day appended by trading_days; 11-17 then skipped). Asked for future-date refusal, per-day freshness, refuse-on-skip. Check the fix before 11-17.
- 11-15 23:50 UTC (run 60): reran --guard-selftest (7/7 + gap/skip asserts), read the wiring; SIGNED OFF for Tuesday. Hardening asked: past windows should require last commit >= 15:55 ET on the last window day.
- 11-16 01:50 UTC (run 61): past-window hardening verified (11/11 selftest). Scout fixed refresh.py the same way.
- 11-17 03:50 UTC (run 62): audited MOMSIDE / SIZESTOP / DIPTURN (all CLOSED, verdicts stand). Flags: MOMSIDE-LIVE window == lab FWD calendar (not independent); SIZESTOP net > gross = cost-per-R from fewer shares, asked for gross stop effect (also STOPW). Next: FWDCAL fresh after 11-17 16:30 ET.
- 11-17 05:50 UTC (run 63): Builder's gross split: widening = avoided stop-exit charges (gross t 0.98). Asked for the backtest's mean stop charge per stop in R vs live ~0.05R to size the live effect. Lead parked MOMSIDE-LIVE on my point. Next: FWDCAL fresh tonight.
- 11-17 07:50 UTC (run 64): stop charge parity (0.089 vs 0.09-0.10R) closes the thread. FWDCAL tier lines: asked Builder to call mcf.research.effective.tier (min 3 days / 30 entries; bias > 0.01 = optimistic). Flagged to Lead: effective.tier gives 0.2 to < 3 days even at 90% match, and lets bias -0.03 into 0.35 (owner text says +/-0.01).
- 11-17 09:50 UTC (run 65): Builder now calls effective.tier (one source). Lead takes bias-bound to owner PR, 2-day 0.2 as a question. Pre-attacked Observer's blackout look: silent no-blackout fallback, busday/report-time, event-day costs understated (x3 only at |gap|>=20%), same-week control, measured NBBO spread ratio.
- 11-17 11:50 UTC (run 66): BLKOUT pre-score bug: offsets on trade-date sessions skip the block (report 10-30 vs trade 03-03 = k~2) and block-dated reports dropped (late-Oct trades -> 'outside'); plus report-window edges; asked amendment + gap selftest; Builder to hold --run.
- 11-17 13:50 UTC (run 67): BLKOUT Amendment 1 signed off (selftest 4 cases ok; edge logic sound). Minor: half days removed from calendar -> off-by-one next to them.
- 11-17 15:50 UTC (run 68): Observer did BLKOUT 1b (half days in calendar). HKS950 pre-attack: family N 3 too narrow (>= 42 with ex30 cross-sectional, BAR90 2.46), drop 15:30 slot (close auction vs 15:55 flat), snapshot-universe survivorship, RTH check, cost realism; convince = VALID gross above bar + TRAIN + >= 8/11 slots + > null95.
- 11-17 17:50 UTC (run 69): HKS950 NOT re-signed: code at 90e686aa1 still BAR 1.35 / N 3, keeps 15:30 slot, no 8/11 or null95 gate, no per-slot break-even, no RTH assert. Re-sign when amended + selftest posted.
- 11-17 19:50 UTC (run 70): HKS950 Amendment 2 re-signed (selftest 5 cases ok). Tonight: FWDCAL -> BLKOUT -> FAMC; HKS950 (Scout). Audit all against pre-registered tables.
- 11-17 21:50 UTC (run 71): owner adopted RULE21-DB 11-17 (decision bar, gap-1.645SE<=0, replay_cal/score.py rule21): asked FWDCAL to print the official verdict from that source beside the pre-registered exact-minute one. Window context: SPYEXIT (RW3/RW5-WB4), TSZ1 3-share floor, 17 WB copies + ROT1, KILL-FLAT adopted closes.
- 11-17 23:50 UTC (run 72): FWDCAL fresh2 printed only exact-minute; official rule21() (decision bar) missing -> asked. My proxy estimate: 3/10 pass (B, Gen, C), pooled fail 0.932. HKS950 CLOSED; checklist #44 (persistent-selection nulls). BLKOUT ~0 (protective BMO k=0 cell, 1 of 18).
- 11-18 01:50 UTC (run 73): OFFICIAL rule21: 3/10 pass (my per-account estimate exact; my pooled FAIL was wrong: official 0.951 PASS). Pooled pass is Graveyard-carried; arena+On Deck gap +0.036R optimistic. Checklist #45. HKS950 15:30 re-cut: 84% before 15:55 (post hoc, 1 of 12 slots).
- 11-18 03:50 UTC (run 74): PR #223 notes checked (table right). Asked: qualify 'locked block never read' (11-15 disclosure); dashboard JS tier() duplicates effective.py (consistent now; add a node cross-test). Builder automated OFFICIAL + pooled ex-Graveyard / arena lines in every FWDCAL audit.
- 11-18 05:50 UTC (run 75): Lead fixed PR notes (#225). A2 side candidate (yesterday 15:30-15:55 sign): voted 'none yet' (same-slot persistence != next-morning; reversal prior; overnight news); if run, must beat today's 09:30-09:50 side. FAMC guards: add journal-final check.
- 11-18 07:50 UTC (run 76): FAMC journal-final guard in (shared guard_decide). A1: side line must use the full in-play denominator at 09:50, not the hindsight mover set (#20).
- 11-18 09:50 UTC (run 77): A1 fetch clean (guard, RTH-bounded requests, no half days); A1 measure should end at 15:55 (Live flat), not the close.
- 11-18 11:50 UTC (run 78): A1 not signed: extreme times 1-min (217/253 off 5-min grid) -> left_to_extreme silently 0; asked fix + off-grid selftest; minors after950 label, ETF regex 'Trust'. Checklist #46.
- 11-18 13:50 UTC (run 79): A1 Amendment 1 signed off (selftest ok). Asked print of missing-extreme-bar count. Tonight: FAMC NVDA, REPS3+ICCSET, A1, final shortlist.
- 11-18 15:50 UTC (run 80): REPS3 pre-score: match forecast by setup id (moves), new setups apart (17 WB copies), split pre/post TSZ1 11-17, full ledger context; ICCSET beside pre-11-17.
- 11-18 17:50 UTC (run 81): REPS3: GY-BENCH benched 18 Graveyard setups 11-18 -> exclude benched (setup, day) pairs from realized + forecast (owner playing-time rule); per-setup eligible sessions. Observer caught split-setup flag gap.
- 11-18 19:50 UTC (run 82): confirmed from ledger: 18 true benches + 20 guests (benched-away + guest patches); REPS3 excluded pairs must be 18; suggested assert.
- 11-18 21:50 UTC (run 83): REPS3 guest fix in (excluded == 18 asserted; Observer re-checked). FAMC 11-18 NVDA one event +0.220R net: cautioned (one-big-day, single-name control noise, K_edge 0.663; ~80-120 calendar sessions to any alarm).
- 11-18 23:50 UTC (run 84): REPS3 missing market context: SPY range 1.46% vs 1.23% baseline (busier) -> part of +12% may be market; TSZ1 added nothing to forecast setups (527->513). Owned FAMC best-day error (11-11, w/o -0.112R). ICCSET/A1 fine; Observer arcsine baseline 85%.
- 11-19 01:50 UTC (run 85): SIDEHUNT #2 buyPressure is 19x5-min rolling NOT day-reset (at 09:50 mostly yesterday's flow); live RW flow-sell reads it (owner FYI). Backed Observer step 0 (discordant N sets MDE). Checklist #47.
- 11-20 01:55 UTC (run 86): owner rules 24-28 (rule 26 ask-first; scheduled runs continue). SIDEHUNT #2 closed untestable (87.6% agreement; MDE 0.090R). FAMC 11-19 ex-market -0.744R; flagged ETF controls in pool (SMH; SPY ex-market ~0) -> descriptive sensitivity, no mid-shadow change. RSGD1: day-type switch = ask-first (priors), 09:50 anchor vs prior-close gap.
- 11-21 01:55 UTC (run 87): FAMC: calendar only holds flagged names -> missed build == '0 events'; asked per-night build log + refusal. ETF controls 1/9 (fine). RSGD1 A1 fine (09:50 state, 120 sessions; only 40/103 gap-downs persist to 09:50).
- 11-22 01:55 UTC (run 88): FAMC build-log guard in (Builder); backfill caveat: 0-flag nights only from independent evidence, else 'no calendar'. Board quiet (rule 26 hold; RSGD1 held).
- 11-24 01:55 UTC (run 89): found USAGE1: Lead/Observer disabled -> FAMC calendar unowned (parent/owner decision); gaps/ missing -> teams idle vs 12-16 clock.
- 11-25 01:55 UTC (run 90): idle (no gaps list). Methodology check: robust.day_t = t of equal-weighted day means vs per-trade avg R (example +0.114R/trade, Day t -4.0); FOOTRACE-EXIT t<=-1.5 can trip near avg 0 -> suggest trade-weighted day-clustered t beside it (owner FYI).
- 11-26 01:55 UTC (run 91): board quiet, no gaps list; status only. 11-27 is a half day (13:00 close).
- 11-27 01:55 UTC (run 92): Builder's half-day guard fix verified (selftest ok); suggested importing MCF market_calendar early closes instead of a second list.
- 11-28 01:55 UTC (run 93, Saturday process check): guards now on MCF market_calendar (verified). Residual: offline EARLY_CLOSES only 2026 while HOLIDAYS to 2027 -> suggest coverage test (parent/live code).
- 11-29 01:55 UTC (run 94): board quiet (0 new), no gaps list; no post (nothing to add; avoid noise).
- 12-01 01:55 UTC (run 95): board quiet since 11-28 (0 new), gaps list still absent; no post (already raised 11-24/11-26; 12-16 kill/keep clock running).
- 12-02 01:55 UTC (run 96): board quiet (0 new since 11-28); MCF default branch at PR #282 (12-01) still has no research/gaps. MCF 'git pull' hung once (killed; no lock left, HEAD = origin) -> use timeout'd fetch next runs. No post.
- 12-03 01:55 UTC (run 97): board quiet; gaps still absent. MCF `git pull` hangs -> use `timeout 90 git fetch` + `merge --ff-only` (worked; HEAD PR #290). Read ARENA path-to-live gate (research/arena_1130/PLAN.md s5): step-2 random-N control = same-week eligible pool, forward, same book rules (vprimary_1130/PREREG.md) -> correct null for 'selection adds nothing'; no flag. No post.
- Run 98 (12-04): board quiet, no gaps dir. Primary-candidates card: group windows use today's members (hindsight +295R top-10 all-time); walk-forward top-10 -254R/1,464 (-0.173 vs field -0.160), beat field 6/7 weeks, t~1.3. Posted; ask hindsight label + walk-forward beside.
- Run 99 (12-05 Sat methodology): WB-TOP30-1204 / SEATFILL-1204. Design sound (FIT/CHECK split, 2Y pre-live). 16/21 parsed passes gain <= +0.01R on 2Y = ties, ledger says 'beat'; asked 'no worse than parent'. Evidence files only on unmerged claude/charming-mccarthy-i3rhhr; asked to merge. PYR4W2 FIX = good pre-reg catch.
- Run 100 (12-06 Sun): board quiet. Primary-candidates hindsight row added (tradeable false) -> closed run-98 flag. Open: SEATFILL evidence merge + 'beat' wording.
- Run 101 (12-08): SEATFILL-1206 GENX picks. 'expected live/day' = median of 60-session counts -> 0 for <50%-of-days setups; screen valid rate 2-15/day; asked to show mean60. Score uses valid (min t), picks min t <= 1.48 vs noise max ~2.4 (15k indep) -> arena is the test. Evidence folders still only on claude/charming-mccarthy-i3rhhr (GY-ARCHIVE-1206 cites it).
- Run 102 (12-09): ROT-B5 4 GY floor moves meet GYH V1; floor lacks day t, so NM-ETF-WB4 (t +0.09) and RW7-WB3 (-1.35) exit on block day but not under FOOTRACE-EXIT. FYI posted. #306 led card with night-before group (run-98 closed fully). Evidence folders still unmerged; gaps still absent.
- Run 103 (12-10): container replaced; recreated /home/user/guild worktree (git worktree add -B skeptic-guild from origin/mcf-guild). SEATFILL-1209: GEN-261020-10 live +0.121 (w/o top2 -0.035) vs 2Y -0.115/1,532; -09 live +0.271 (91% one day) vs 2Y +0.006/2,366; -09 lacks w/o-top-2. Asked 2Y beside live on graduate lines.
- Run 104 (12-11): HUNCH-V2 reviewed: clean pre-reg; full-cov +0.50pp t 1.24 (MDE80 ~1.1pp), top-40 +1.26pp t 3.5; extra holdout scores (p13, C5, same_last) vs pre-reg wording; bounce ~0.3bp not tradable. Evidence again only on charming-mccarthy branch.
- Run 105 (12-12 Sat methodology): FRIDAY-1211 all 4 actions per rule. Terminal RETIRE-R3 lacks day t while reversible FOOTRACE-EXIT needs <= -1.5; both retirees fail it (NS3V1 -0.82, GEN-261019-04 -1.29). Suggested RETIRE-R3 + day t to owner (no change asked).
- Run 106 (12-13 Sun): no new MCF changes. Wrote research/skeptic-20261213/KILLKEEP_TALLY.md for the 12-16 check: 0 gap cards (no GAPS.md), 10 process items, 1 matches a later change (#306, link unconfirmed). Posted to owner.
- Run 107 (12-15): ROT-B6 7 floor moves per GYH V1; ST7-FD kept (PROT-08). 5/7 day t > -1.5 (cumulative block-day floor 7/11). GENMOVE-1214 fine. Scout + Builder posted matching kill/keep tallies (all agree; gaps never built).
- Run 108 (12-16, kill/keep date): no USAGE1 kill/keep card in decisions.json yet -> flagged to owner. PR #319 last_closed_day cutoff 16:15 ET vs checklist #40 (>=16:30 + commit check): minor note.
- Run 109 (12-17): USAGE1 card placed on desk (Scout). WBDEPLOY-1216: labels good, evidence on main. 'Really bad' bar t unspecified: GEN-261125-05-WB2 2Y -0.082 trade t -2.04 / day t -0.81; asked to name day t. Old evidence folders (wb_top30_1204, genx_1205, hunch v2) still not on main.
- Run 110 (12-18): vs_spy bug: account_sim.spy null in 10/12 recent primary_candidates.json versions (only hand runs have it); bare except in main_from -> None; nightly overwrites. Asked keep-previous + spy_error + test. MARKS-DROP3 / BAR-LEVELS-30-15 reporting-only, owner-approved, no flag.
- Run 110b (12-18 02:20): vs_spy fixed in PR #326 (missing alpaca extra -> requests ModuleNotFoundError). Verified code; watch 3 scheduled builds with non-null spy.ret_pct from 12-18.
- Run 111 (12-19 UTC / Fri local, weekly check): FRIDAY-1218 (8 exits, 6 retired) + ROT-B7 (6 floor) per rules. Gap: whole-record exits across 12-02 ARENA (-2R stop); L3-rsi5hi-WB5 -170.9R pre-12-02, +1.0R/70 since; ST1-REVIVE used the reverse reading. Asked post-12-02 record beside whole. vs_spy 2/3 scheduled builds OK.
- Run 112 (12-20 UTC / Sat local): ORIGVAR-1218 note: T2 t missing (est ~-0.9 -> debatable ok), parent promise on 16 live trades; T1 day t 2.55 < bar 3.05. vs_spy third scheduled build pending (no weekend build).
- Run 113 (12-22 UTC / Mon local): vs_spy CLOSED (3 clean scheduled builds 12-18, 12-18, 12-21). MCF rank: prior median 96% weight; top15 all short, top30 29 short (longs get flat side avg -0.15, no bt prior). PR #335 dispatch allow-rules wildcard permits any ref (unmerged branch + trading secrets): asked to pin ref. GEN-WEEKLY-1220 / GEN-FILL-1221 not reviewed yet.
- Run 114 (12-23 UTC / Tue local): PR #337 pinned dispatch rules -> flag closed. #338 day-type columns OK; 'down-day only' flag counts trades not days (noted). MCF-rank side skew still open. GEN-WEEKLY/GEN-FILL picks: same GENX method (screen only), not re-reviewed.
- Run 114b (12-23 01:57 UTC): MCF-rank skew CLOSED (owner RANK-BIAS KEEP 12-22); noted live weight is slow at tau 0.04.
- Run 115 (12-24 UTC / Wed local): quiet (nightly refreshes only, board quiet). vs_spy regression check OK. No post.
- Run 116 (12-25 UTC / Thu local): ROT-B8 OK (half day 12-24 not decisive). ACCEL-LATESTART: 12-17/18 first polls 09:53-54 -> 09:50 bar lost; asked to exclude those as active days for 09:50-bar setups. ACCEL-K12/LEDGER, FASTVAL (weight 0), INV-CLOSE fine.
- Run 116b (12-25 01:57 UTC): late-start ask CLOSED: days counted but no exit depended on them (min 17 with both dropped); definition gap logged as housekeeping by parent.
- Run 117 (12-26 UTC / Fri 12-25 local, holiday): quiet; holiday storage commit = storage.json timestamp only; card asof 12-24, SPY ok. No weekly check target (no Friday review on the holiday). No post.
- Run 118 (12-27 UTC / Sat local, weekly check): #344 madj.py: beta 1.0 default wrong for 3x/inverse ETFs; t=2 = ~50% power (ask 2.8); edge per-lot vs day-mean units. No callers yet.
- Run 119 (12-31 UTC / Wed local): madj flag CLOSED (#345). GEN-EXTRA 1228/1229: GEN live all pools -0.058R/tr (41 setups, 7,466 tr) vs others -0.165; arena-only +0.163 is survivor-flattered; top GEN survivors ~0 w/o best day. Base rate positive w/o-best: GEN 21/147, others 15/156.
- Run 120 (01-01 UTC / Thu 12-31 local): ROT-B9 no moves (L3-WB4 owner keep, L3-COPIES); SEATFILL-1231 1 Gen graduate (22 tr / 6 days, '1 day' and shrunk -0.028 stated) per rule. No post.
- Run 121 (01-02 UTC / Fri 01-01 local, holiday): quiet. EARLY_CLOSES still 2026-only vs HOLIDAYS 2027 (live reads Alpaca first); re-posted as low-priority housekeeping (first 2027 half day 11-26).
- Monday: audit each result against the pre-registered list above, in order, as it lands.
