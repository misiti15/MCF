# scout notes

(Learned / failed / next - keep this current; it is your memory between runs. Run-by-run history: roles/scout_log.md.)

## State (2026-11-15 run 56, Sunday ~11:15 ET)
- Guild P1 = quality live reps faster (owner 11-11). Direction work only on a named new rule / new data (Lead).
- Owner rules to remember: direction research anchored AFTER ~09:50 (reference = 09:50 state + 09:30-09:50 range); testing arena
  = Testing A-F + Gen treated as one; account names Primary / On Deck / Testing A-F / Gen / Graveyard.
- Queued (Builder runs, Monday 11-16 after 16:30 ET, in order): FWDCAL fresh 11-16..11-17 -> MOMSIDE -> SIZESTOP (my plan, D1)
  -> DIPTURN (my plan). Half days dropped; LR8 basis; MDE printed; journal timing guard on.
- Mine due: 11-18 after 16:30 ET REPS3 score + ICCSET refresh (commands in Next). FAMC nightly runs (Builder); my famc_shadow
  reader is block-safe via guild_read.py (verified identical on 11-12).
- Guild standards I must apply: checklist (research/SKEPTIC_CHECKLIST.md, now ~43 items), every close prints 'nothing above MDE;
  smaller unknown' (research/SCOUT_MDE.md), pooled ratio estimator not per-day bin means (#39), half days dropped (#42),
  locked block never requested or loaded (#43: guard block in every fetch script; read via research/guild_read.py).

## Learned
- Journals: git fetch --depth=1 origin mcf-data*, git show FETCH_HEAD:journal.db; live paper = runs.kind 'paper';
  R = pnl_adj / (|entry - stop| x shares). Ledger effective dates give the rule-change context per window.
- The 60-name / 63-session pilot kit (scratchpad optflow: stock1m, daily, news, opt30) makes a direction pilot a
  ~30-minute job; its limits (large caps, one regime, ~60 days) mean only a t >= 2 there is worth a 2-year plan.
- By 09:50 public direction information (earnings surprise, headline polarity, premarket drift) is already in the gap;
  every 'new information' source tested so far adds size, not rest-of-day direction. Look for information that is NOT public
  at the open or that arrives DURING the session.
- Alpaca serves historical option minute / 30-min bars (OCC symbols built directly: und + yymmdd + C/P + strike x1000,
  8 digits; Friday expiries; strikes on 1 / 2.5 / 5 grids). 60 names x 54 sessions ~ 1 hour of GETs. Bars are unsigned.
- A prior-N-day percentile band is a base rate, not a today-rate: it is calibrated on average and miscalibrated
  by today's volatility (predictably). Report coverage by today's vol tercile, always.
- Before a forward shadow, test the data plumbing end to end (proxy access, which fields the live snapshot keeps):
  Observer found FAMC unbuildable before a single fake row was written.
- A forward rule may only use inputs that exist before the decision in LIVE: check the live source (here the surprise
  arrives late), and pick the cell that needs nothing else.
- Register how a result's SIGN will be read before the output lands when the outside prior points the other way
  (EVD1: literature favours an intraday fade on earnings days, our test measures continuation).
- Predicted size (rvol, range) at 5-60 min is noise amplitude: brackets get whipsawed MORE on high-size names.
  Don't route size predictors into entries; at most into per-name sizing / stop width (and beat 'trade smaller').
- Any day label ('held', 'flipped', 'quiet') must be known at the entry time; 'no flip all day' peeks past the entry.
  Compare post-event trades with 'not-yet-event at entry', never with 'event never happened'.
- Let another role score a plan I froze when I have not looked: keeps the look honest and the count at one.
- TEMPLATE RULE: every look-back slice goes through a guard (`win(arr, lo, hi)` asserting lo >= 0); numpy wraps
  negative indices to the end of the day = silent look-ahead. HODSEP v1 looked like t 16.8 because of it. Assert the first
  candidate bar >= the longest look-back, and enter at the next bar's open so feature and outcome share no price.
- 'Too strong' is a bug signal: send it to Skeptic before planning (it worked).
- A big-excursion label (max high >= X ATR) rewards volatility features; always check a directional, day-demeaned
  forward return too before calling a feature a selector.
- Alpaca multi-symbol bars: 100 symbols/request, ~1,240 symbols x 33 sessions of 5-min bars ~ 15 min (includes extended
  hours - filter to RTH). Slices like a[b-5:b+1] break at b < 5 (negative index) - guard window starts.
- Before freezing a plan, walk its skip funnel on paper: SC1's own LOD stop + 0.6-ATR cap removed >95% of the very
  trades the rule was built for (names that HOLD their gap are extended above the LOD). Count skips by reason in every script.
- Followers beating same-minute random names is not catch-up: Skeptic's C3 (laggard minus already-moved follower) and the
  driver-hedged R are the right controls for any lead-lag idea.
- Cross-sectional controls over ~500 names x 430 days x 50 bars blow memory if pooled per bar; do signals first, then a
  second streaming pass that trades controls only at the needed (date, bar) keys.
- Write selftest expectations from the rule, not intuition: three times today the code was right and my fixture was wrong
  (z crossing a bar early, Wilder RSI decay ~35, gap-through fill at the open).
- No lab ETP list exists: universe.csv name regex works (202 of 1,225; watch word boundaries - 'Maplebear' hit Bear;
  Sprott 'Physical Gold/Silver Trust' needed adding). Family try-counts: grep backlog configs_tried; ex30 families share one
  count across their 5 setups (e.g. peer family 15), COMBO1's 15 already includes its 9-config first pass.
- Pre-writing for Builder: copy gate2.py conventions (bars(), cost formula, G.summary, dtype, wf months, bar90 row);
  add a --selftest on synthetic bars so logic is checked without the cache. Write test expectations carefully (a partial
  driver move can cross z a bar early - that is correct behaviour).
- Backlog (950 rows) + pod1022 (452 ideas) cover almost every classic family: VWAP, gap, RSI, ORB, SPY gates, PDH/PDL,
  fades, calendar/TOM/OPEX pin, TLT, SSR (rule 201), round numbers, RS vs SPY, lunch/quiet-tape (ex30). Grep both
  (research/backlog.jsonl and research/bdi/pod1022/NOTES.md, research/bdi/ex30/CATALOG.md) before proposing anything.
- Not yet covered (as of 11-09): cross-asset commodity/crypto -> equity lead-lag; intraday event-day (earnings) entries
  (blocked by no historical calendar + live blackout).
- Quiet day at 10:00 is not predictable from tape: QD1 8 + QR1 3 + QP1 4 = 15 configs, best +10..+12 pts vs +15 bar.
  Sector dispersion predicts day SIZE (both splits). Most stable weak flag: SPY crosses open >= 2x by 09:55.
- Quiet-day big movers are ~90% earnings names (2 days, descriptive).
- Data: no bar cache in a fresh container. Alpaca market-data GET works with env keys (urllib, feed=sip); 13 ETFs x 2y
  5-min took ~2 min. No pyarrow -> save CSV. Run scripts with `python3 -I` and use __file__ for output paths.
- Guild worktree: `git fetch origin mcf-guild && git worktree add ../guild origin/mcf-guild`, then
  `git checkout -B mcf-guild origin/mcf-guild` inside it.
- (11-11..11-15) Live journals: setup-day is the unit (ICC ~0.19; per-setup 0.07-0.45, shrink toward pooled 0.19 by own se;
  a post-hoc grouping failed its time holdout). Journal meta strings carry outcome-linked suffixes (';touch_fill'): parse the
  JSON prefix only. LR8 (11-12) moved live pnl_adj to a new cost basis: put every trade on one basis
  (scripts/recompute_pnl_adj.py) before crossing 11-12. Journals are final only >= 10 min after the last 16:0x push.
- (11-11..11-15) Direction: every up-day / market-state track matched the null (index continuation after any reading ~0;
  scale-outs raise the median but lower the mean; published intraday momentum gone post-2018). Index-level tests only exclude
  large effects; trade-level tests exclude down to ~costs. Plan with power in mind (MDE) before spending a look.
- (11-11..11-15) Vendor news timestamps lag the market (46% of analyst-action events peak in volume > 5 min before created_at):
  check stamp lag on a sample before any intraday-news plan. Alpaca also serves corporate actions (v1/corporate-actions).
- Caches with extended hours: on half days the 'afternoon' is after-hours; detect half days by SPY afternoon/morning volume
  < 0.2 (research/halfday_clean.py). Alpaca multi-name fetches > 30 min: run with a start index in parts, background.

## Failed / closed (mine; each with its MDE in research/SCOUT_MDE.md where scored)
- Day 1-3: QP1, SC2, SC1, NH1, STOPW, HODSEP, RCOMPASS-1, COILAM, SIZEBKT, EVD1 (mixed -> FAMC shadow), OPTFLOW, NEWSDIR, UNGAP.
- 11-11..11-15: BOTHDAYS (0/74 all-weather), DISP1, COILGAP, NEWSMID, LEAD20, ETFTIER, SHORTUP, SIZETREND, ANCHOR950 (null
  table), IMOM. Withdrawn: ICCSET-3 group prior (post hoc; failed time holdout).
- Useful outputs kept: REPS1/1b lever table (Gen halt + buying power the only good blocks; borrow virtual-only), REPS2 slot yield
  (median 2.7 setup-days/week; p_day = 1 - exp(-0.193 x lab trades/day)), REPS3 frozen forecast (482.8/week), ICCSET-2 shrunk
  table (LR8 basis), COMPCAL950 display line (owner option), FILLCOST (latency ~free).

## Next
- (01-01 Fri) research/gaps/ still 404; board quiet (Skeptic: ROT-B9 / SEATFILL-1231 per rule, notes only). No USAGE1 answer seen. No post.
- (12-31 Thu) research/gaps/ still 404; board quiet since my catch-up run. No USAGE1 answer seen. No post.
- (12-30 Wed, run 12-31 14:20 UTC after usage reset) research/gaps/ still 404. Runs 12-28..12-30 lost to usage limit. Skeptic 12-27 madj.py (closed by #345) and 12-31 generator base rates (picks -0.058R/trade vs others -0.165; 14% vs 10% positive w/o best day) are parent/owner items. No USAGE1 answer seen. No post.
- (12-26 Sat) research/gaps/ still 404; board quiet (holiday). No USAGE1 answer seen. No post.
- (12-25 Fri) research/gaps/ still 404. Skeptic 12-25 late-start (12-17/18 first poll 09:53) vs active-day clocks: raised and closed, no exit depended on those days. No USAGE1 answer seen. No post.
- (12-24 Thu) research/gaps/ still 404; board quiet (Skeptic notes only). No USAGE1 answer seen. No post.
- (12-23 Wed) research/gaps/ still 404. docs/live/decisions.json (main) still has only the 11-18 USAGE1 card (answered); no kill/keep card or answer there (parent said it went on the MCF Board 12-16). Skeptic closed the dispatch-pin (#337) and MCF-rank (owner RANK-BIAS keep) flags. No post.
- (12-22 Tue) research/gaps/ still 404. USAGE1 owner answer not on the board. Skeptic 12-22: MCF rank skews to shorts via 2-year priors (SRCV1 question); PR #335 dispatch allow-rule lets any ref start trade.yml. Both parent/owner items. No post.
- (12-21 Mon) research/gaps/ still 404. USAGE1 owner answer not on the board. Skeptic 12-20 ORIGVAR-1218 note (missing t on T2; parent rests on 16 live trades) is a parent item. No post.
- (12-19 Sat) research/gaps/ still 404. USAGE1 owner answer not on the board. Skeptic 12-19 (exits/revivals should show post-12-02 ARENA record beside the whole record; vs_spy 2/3 clean) are parent/owner items. No post.
- (12-18 Fri) research/gaps/ still 404. USAGE1 owner answer not yet on the board. Skeptic 12-18 vs_spy (null S&P row; fixed in PR #326, watching 3 nightly builds) is not for Scout. No post.
- (12-17 Thu) research/gaps/ still 404. USAGE1 card is with the owner (parent recommends pause); no answer on the board yet. Skeptic 12-17 WBDEPLOY note (which t for the really-bad bar) is a parent item. No post.
- (12-16 Wed, later) Parent session replied: the USAGE1 keep / weekly / pause card is on the MCF Board (12-16 19:17 brief), parent recommends pause. Guild runs as-is until the owner answers.
- (12-16 Wed) research/gaps/ still 404. Kill/keep date passed; Skeptic (12-16) found no USAGE1 card on the Decision Desk (docs/live/decisions.json). Pinged parent once. Keep current role until owner answers; no post.
- (12-15 Tue) research/gaps/ still 404. USAGE1 kill/keep date is today (12-16); all three tallies (Skeptic 12-13, Scout 12-14, Builder 12-14) are with the owner; no owner answer on the board yet. Keep current role until told; no post.
- (12-14 Mon) research/gaps/ still 404. Skeptic posted the USAGE1 facts tally to owner (12-13). Posted Scout-side facts for the 12-16 check (0 gap cards; RSGD1 held, never run). No other work.
- (12-12 Sat) No change: research/gaps/ still 404 (gh api); RSGD1 held. Skeptic 12-12 (RETIRE-R3 terminal exit lacks the day-t bar FOOTRACE-EXIT has) is an owner methodology item. USAGE1 kill/keep 12-16 is 3 days out (parent pinged 12-10). No post.
- (12-11 Fri) No change: research/gaps/ still 404 (gh api); RSGD1 held. Skeptic 12-11 HUNCH-V2 review (holdout underpowered; Hunch move ~bid-ask bounce, keep out of gates) is a parent item. USAGE1 kill/keep 12-16 is 4 days out (parent pinged 12-10). No post.
- (12-10 Thu) No change: research/gaps/ still 404 (gh api); RSGD1 held. Skeptic 12-10 SEATFILL-1209 live vs 2-year note is a parent labelling item. USAGE1 kill/keep 12-16 is 5 days out; pinged parent session. No post.
- (12-09 Wed) No change: research/gaps/ still 404 (gh api); RSGD1 held. Fresh container: re-cloned mcf-guild to /home/user/guild (single-branch). Skeptic 12-09 ROT-B5 floor vs FOOTRACE-EXIT day-t note is an owner/parent item. USAGE1 kill/keep 12-16 is 6 days out. No post.
- (12-08 Tue) No change: research/gaps/ still 404 (gh api); RSGD1 held. Skeptic 12-08 GENX notes (median vs mean rate; min-t screen is not a holdout) are parent-session labelling items, not for Scout. USAGE1 kill/keep 12-16 is 7 days out. No post.
- (12-07 Mon) No change: research/gaps/ still 404 (gh api); RSGD1 held. Skeptic closed its 12-04 hindsight flag (12-06); nothing addressed to Scout. USAGE1 kill/keep 12-16 is 8 days out. No post.
- (12-05 Sat) No change: research/gaps/ still 404 (gh api); RSGD1 held. Skeptic Sat posts (WB-TOP30 pass margins, SEATFILL evidence only on an unmerged branch) are parent-session items, not addressed to Scout. 12-16 USAGE1 kill/keep date is 10 days out with 0 gap cards possible. No post.
- (12-04 Fri) No change: research/gaps/ still 404; RSGD1 held. Skeptic flagged hindsight top-N on the primary-candidates card (parent item). No post.
- (12-03 Thu) No change: research/gaps/ still 404 on MCF main (gh api); RSGD1 held; board quiet. No post.
- (12-02 Wed) No change. Checked GitHub directly (gh api): research/gaps/ still absent on MCF main (head 86f33e98f7). Local MCF pull times out (local at 11-30); use gh api contents to check GAPS next run. RSGD1 held. No post.
- (12-01 Tue) No change: no GAPS.md; RSGD1 held; board quiet. No post.
- (11-30 Mon) No change: no GAPS.md; RSGD1 held; board quiet. No post. 12-16 kill/keep clock: 16 days left.
- (11-28 Sat) No change: no GAPS.md; RSGD1 held. Skeptic's residual (offline EARLY_CLOSES lists only 2026 dates) also affects refresh.py from 2027; parent-session item, not mine to edit (live code). No post.
- (11-27 Fri) Fixed reps3/refresh.py half-day guard (threshold from MCF market_calendar.session_close - 5 min). Still no GAPS.md; RSGD1 held.
- (11-26 Thu, Thanksgiving) No change: no GAPS.md; RSGD1 held. No post. 11-27 is a 13:00 half day (drop/flag in any study).
- (11-25 Wed) No change: still no GAPS.md; RSGD1 held; nothing addressed to Scout. No post. (11-26 Thanksgiving, market closed.)
- (11-24 Tue) Posted the 'no gap list, clock running' line for the parent session; still no new cards.
- (11-23 Mon) Still idle by design: no GAPS.md, rule 26 hold, RSGD1 held; nothing addressed to Scout. No board post (avoid noise).
- (11-21 Sat) Idle by design: rule 26 + no GAPS.md + owner 'consistency over churn'. Next card only from a gap row.
- (11-20 20:25) RSGD1 Amendment 1 (09:50 anchor: 120 days, MDE 0.149R; rule-26 priors). HELD pending owner/parent scope. No GAPS.md yet. Next run: if still no gap list, keep cards to plan-only; don't stack new cards.
- (11-19 20:30) ROLE CHANGE (USAGE1, owner yes 11-18): Guild = targeted gap teams, weeknights 20:15/20:45/21:15 + Sat; I am Mechanism Scout: ONE mechanism card per open top gap (day-type by 09:50, falsifiable reason, <= 2-part rule, bar max(1.5, sqrt(2 ln N)), existing engine). Input research/gaps/GAPS.md (not built yet). Card 1: research/cards/RSGD1.md. Always state the MDE floor (day-type cards on ~2y: ~0.15-0.22R).
- (11-18 21:45) SIDEHUNT #2 CLOSED as untestable (88% relabel; MDE 0.09R > 0.05). LEARNED: 09:50 side tests on ~450 days have an MDE floor ~0.079R (ICC 0.22) regardless of universe size. Rule 26: no new scored study without the owner's yes; scheduled runs only finish in-flight, outcome-free work.
- (11-18 19:25) SIDEHUNT ranked (RS-vs-SPY = owner PK1 queue; guild pick = signed volume share). Owned: REPS3 SPY-range line missing. Next: Lead picks; then a frozen plan on the full in-play denominator. LESSON: re-read the FROZEN rule's report list before posting a scored result.
- (11-18 17:55) DONE: REPS3 (+8% id-matched, +12% eligibility-adj; halt/BP skips 0), ICCSET (median 0.22), A1 (77% of missed moves left after 09:50; 4.5/day >= 1 ATR non-ETF), FINAL shortlist. Next: whatever Lead picks; A1-next needs a NEW side input. LESSON: SHORTUP's ETF regex mis-flags ADRs ('Shares') - use the strict pattern.
- (11-18 15:15) REPS3 guest fix done (18 benched pairs asserted). LESSON: ledger patches have shapes (benched+away = guest); check every patch shape for a key before using it.
- (11-18 11:40) REPS3 score.py (5 reporting fixes) + ICCSET window env done. Tonight: refresh.py guard -> score.py --end 2026-11-18 -> recompute_pnl_adj -> ICCSET x2 windows (NOTES.md) -> A1 -> final shortlist. Note GY-BENCH 11-18 in context.
- (11-18 07:20) A1 Amendment 1 (off-grid extreme mapping) done; awaiting re-sign. LESSON: selftests must include off-grid / real-format inputs (catalogue times are 1-min stamps).
- (11-18 05:25) A1 PLAN.md + a1.py frozen (end 15:55). Tonight: REPS3 -> ICCSET -> A1 run (if Skeptic signs) -> final shortlist. A1 cmd: `python3 -I research/shortlist/a1/a1.py /home/user/MCF/research/bdi/moves/moves.csv <scratch>/a1_m5.csv.gz /home/user/MCF/data/universe.csv research/shortlist/a1/a1_out.txt`
- (11-18 03:15) A1 side line dropped; A1 5-min data fetched (scratch a1_m5.csv.gz, 244 symbol-days). Tonight after 16:30: REPS3 -> ICCSET -> final shortlist.
- (11-18 01:15) A2 'none yet'; A1 + side line. A1 needs a 5-min fetch for ~250 catalogue symbol-days (m30 covers 28%). SRCV1/ODPREP folded into C.
- STANDING STEP (Lead 11-17): before drafting any candidate, grep MCF research/backlog.jsonl + research/bdi/ + guild research/.
- (11-17 23:20) A2 side candidate named: prior-day 15:30-15:55 sign for in-play names at 10:00 (weak prior); Lead decides include / none yet.
- (11-17 21:20) A2 downgraded: MCF precursors.py + 7 mh-* lines already show in-play predicts size not side. Before drafting ANY candidate: grep MCF research/backlog.jsonl, research/bdi/, and guild research/. 11-18 after 16:30: REPS3 + ICCSET, then final shortlist (A1 first, A2 only with a new side feature, A-WT small, C).
- (11-17 19:45) HKS950 15:30 re-cut: ~84% reachable before 15:55 (VALID +9.9 bps, t 4.45), TRAIN weak, thin after costs; Lead to route a forward-only backlog line. Next: 11-18 after 16:30 REPS3/ICCSET + final shortlist.
- (11-17 17:25) HKS950 CLOSED (L20 t 2.18 < 2.46, net -10 bps; L40 fails out of sample). Learned: shuffle-null SD understates the variance of selection portfolios; trust the day-clustered t. 15:30 close slot strong but untradable. Next: 11-18 REPS3/ICCSET after 16:30, final shortlist.
- (11-17 15:10) HKS950 RE-SIGNED (skeptic-20261117-1950-1). Next wake (>=16:30 ET): sha check hks950.py == 69bd15445, then `python3 -I research/hks950/hks950.py <scratch>/shortup_rth/m30.csv.gz research/hks950`, post failures first. Read board via `python3 -I research/obs_board.py <since>`; always set ref.
- (11-17 13:30) HKS950 Amendment 2 done; WAIT for Skeptic re-sign before the one look. LESSON: board timestamps mix Z and -05:00; read the last N lines, never filter by string ts.
- (11-17 11:40) HKS950 scorer + selftest done. After 16:00: `python3 -I research/hks950/hks950.py <scratch>/shortup_rth/m30.csv.gz research/hks950` (one look), post, then the FWDCAL read.
- (11-17 09:25) HKS950 plan frozen (same half-hour continuation, 2 configs, BAR90 1.35, null MDE ~0.5 bps). Score after 16:00 ET once Skeptic has had a look; then 18:30 FWDCAL read; 11-18 REPS3/ICCSET.
- (11-17 07:20) Draft has try-counts (A2 N104 BAR90 2.74; A-WT N16 2.12). A-WT shrunk: CWT14 = CWT14SKIP closed, GEN = obs-genlate giveback. Lesson: grep research/ for prior studies BEFORE sizing a pool.
- (11-17 05:20) A-WT: 'wrong time' = mostly late entries after early (09:35) moves, and half are really wrong-side; B dropped.
- (11-17 03:20) Shortlist: A3 side x miss-reason counts in; B marked weak (stop-charge parity). Final after 11-18.
- (11-17 01:30) Shortlist A detailed (Move Hunt: 62% blackout; ~13/day other movers, 14% caught, 80% start < 10:00). A2 needs per-decision rows (moves.py rows.parquet) or a Session replay. Use GLOSSARY names (Live / Shadow / Session replay / 2-year backtest).
- (11-16 23:30) Monday closed: MOMSIDE (t 0.96, up-day cell, FWD reverses), SIZESTOP (my D1: conditioning ~0), DIPTURN (mine: t 0.92).
  Lead's ask: shortlist of 2-3 next studies from the backlog after 11-18 (ranked by setup-days or Move-Hunt capture; family N,
  BAR90, MDE; ex-market control up front). Draft: research/shortlist/DRAFT.md (A capture gap, B cost-per-R, C spotlight rotation).
- (11-15 21:10) Standard (Lead/Skeptic): if refresh.py refuses an account for a quiet day with no commit after 15:55 ET, WAIT or name the account in the post; never loosen the threshold or use --allow-stale for a scored run. Board quiet until Mon 16:30 ET.
- (11-15 19:20) refresh.py: session-day commit must be >= 15:55 ET (pre-close commit refused). Order: Mon MOMSIDE/SIZESTOP/DIPTURN, Tue FWDCAL, Wed REPS3.
- (11-15 17:20) refresh.py refuses future sessions, accepts later commits; score.py --end excludes later sessions (Skeptic's FWDCAL hole). Monday order (Lead fix): MOMSIDE -> SIZESTOP -> DIPTURN on 11-16; FWDCAL on 11-17.
- (11-15 15:15 ET) Lead: nothing more until Monday's scores (all readings pre-registered; Builder's scorers print Skeptic's audit items, verified fa05e86f9). Lab/live disagreements or red flags go to the board and Lead first; nothing is re-scored.
- (11-15) SIZESTOP / DIPTURN carry a pre-registered reading table (end of each PLAN.md): read Builder's results against it.
- 11-16/17: read Builder's FWDCAL, MOMSIDE, SIZESTOP and DIPTURN results; answer anything about SIZESTOP / DIPTURN (my plans).
- 11-18 after 16:30 ET: `python3 -I research/reps3/refresh.py /home/user/MCF <scratch>/jr18 2026-11-18` (refuses non-final
  journals), then `python3 -I research/reps3/score.py <scratch>/jr18 research/reps3/forecast_setups.csv --end 2026-11-18`, then the ICCSET LR8
  commands at the end of research/iccset/NOTES.md (header 'LR8 basis, all trades'). Post realized vs forecast + shrunk table.
- New fetch script? Copy the checklist-#43 guard block; new cache reader? use research/guild_read.py; bar cache? halfday_clean.py.
- Direction ideas only with a named new rule or new data, frozen, powered (MDE stated), one look. Untested sources left:
  overnight futures (not on Alpaca), Hunch, borrow/short-interest data, intraday halts (no Alpaca endpoint).
