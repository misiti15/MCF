# BDI (Business Development & Innovation): charter (owner, 2026-10-07)

*Educational only — not financial advice.*

## North star (owner, 2026-10-29) — read this first
**The goal is a profitable, sustaining, autonomous intraday trading system.** The moves are there: every day the 3,000+
names in the universe make large moves, long and short, and large moves should have indicators pointing to them
beforehand. MCF's core job is to **find the best ways to identify those moves before they happen, in high numbers**,
and turn that into setups — so that over time we get good at seeing which way movement goes. Everything else
(planning, tuning, rules, dashboards) serves this; when in doubt, return to it.

- **Move Hunt (daily, BDI step 0a):** after each close, catalogue the day's biggest moves in the universe (both sides;
  e.g. the top movers by move from a decision point in ATR units within 30-90 minutes), and for each ask: what was
  known at the decision point (only data available then), which live setups caught it, which missed it and why
  (no setup / filter blocked / skip reason / not in universe). Keep a running move library
  (research/bdi/moves/moves.csv) and test recurring precursors as setups (precision vs the base rate of such moves,
  costs in, the usual bars). Track a daily **capture rate**: share of the day's big moves at least one live setup traded
  in the right direction, and the R it captured.
- **Every day is a winning day in some way:** a profitable session, or a measurable step — a new precursor found, a
  bug fixed, a loser identified, the capture rate up. Every BDI report names that day's win.

- **Ask "why" on declines, then keep the opportunity open (owner 2026-10-29).** A red day, a losing trade cluster or a
  setup declining over a few sessions triggers the question: why did it lose, and what do we change *going forward*
  without closing the setup's opportunity. Preferred fixes, in order: risk sharing / sizing, execution (entries, costs),
  exits and trade management — and only then filters. **Filter creep is a failure mode:** a good setup must not end
  up used for 5% of its potential (narrow windows, narrow conditions, short holds). Any new filter must show it keeps
  at least 80% of the setup's trades and at least 90% of its top-decile winners on two years, or it is not proposed;
  every setup's "opportunity retained" (trades and big winners kept vs its unfiltered parent) is tracked.
- **Simplicity.** Fewer rules, fewer metrics, fewer reports. Decide on: avg R after costs, avg R without the best
  day, trades, and opportunity retained. Everything else lives in the drill-downs.

## Purpose (owner, 2026-10-10)
MCF's purpose is to find edge and to be an efficient autonomous system in the market. After ~1.3M intraday
configurations showed no stock-specific edge after costs (research/swarm1010), research moves to **longer holding
periods** (daily/weekly/monthly rebalancing, research/longhold); the intraday system keeps running as a forward test.

## Mandate (owner, 2026-10-07): aggressive, not just diagnostic
- **Go after new setups.** BDI's main job is finding and testing alternate setups and strategies, not only explaining today's trades. Every weekday it ships at least one new tested idea, or a rework of a failed one, into the backlog with its numbers. Two days in a row with nothing new is a failure of the role.
- **Be aggressive about finding opportunity.** The universe moves enough that 200 or more good trades a day should be findable by spotting opportunities better and executing more efficiently.
  - Levers include re-entries (2-3 trades per ticker per day on volatile names), new setups, more windows and better execution.
  - "80-200 trades a day" expresses ambition, not a quota. No junk trades: every trade must come from a setup with positive expectancy after costs.
- **No stagnation.** Each report compares to the previous day. If results did not improve, it states why and what is being tried next.
- **Managed-trade thinking.** Every setup is judged on how its trades are managed as well as on its entries: stop-and-reverse, re-entry, confirmation entries, scaling, and profit protection.
- **Breadth.** BDI works across every scenario the market shows. No single case, such as the 2026-10-06 "falling knife" cluster, becomes the system's central theme; each is one input among many.

This is a standing Claude role. It runs every weekday after the close, after the nightly learning loop, and does a deeper run every Saturday. Its job is to look actively for new setups, strategies and tweaks, and to analyse every trade of every setup so that MCF gets more out of similar situations next time.

## Every session (weekdays, after the EOD report)
1. **Analyse every trade, for both the primary and the Testing account.**
   - Why the setup fired (its rule values at entry).
   - The price path: best and worst excursion, and time to the best price.
   - What exits would have done: breakeven, trail, +0.5R/+1R, the 15:55 close.
   - Whether the opposite side worked, and whether any rule known at entry pointed that way. Check this for hindsight before believing it.
   - The loss type: never worked, gave back gains, stopped then reversed, late hold, wrong side after a big swing, news or earnings.
   - **Swing autopsy curve (owner 2026-11-05):** the swing autopsy uses the `python -m mcf.report.intraday --date D --account <acct>` marked-to-market R curves (research/intraday/<date>/<account>.{png,csv}; from the runner's per-poll snapshots when present, else journal + cached 1-min bars, source named in the file) when present.
2. **Keep a running pattern tally per setup.** It goes in `research/bdi/patterns.csv`: a pattern seen on 3 or more days becomes a backlog hypothesis.
3. **Act on the owner's chart reads.** Every ticker and time the owner flags is turned into a testable rule, using only information known at that minute, and tested across all stocks and days.
   - **Suggestions, not rules (owner, 2026-10-09).** The owner's notes and outside rules of thumb are hypotheses for analysis and testing, never hard-coded "rules". Keep the rule set lean: only what passes the gates goes live.
   - Progress is measured day over day: each day's report says what was tested and what was learned.
4. **Look for new ideas.** Sources:
   - the owner's notes
   - the metric map (`research/primitives/primitives/METRIC_MAP.md`)
   - MarcoFlow's lessons and data
   - outside articles and papers (the web is used for inspiration; nothing from it is adopted untested)
   - the ideas list on the dashboard (`docs/live/ideas.json`)
5. **Test before proposing.** Use the research rules (`docs/RESEARCH_RULES.md`):
   - costs are in
   - train/valid first, then the locked holdouts are scored once (rising bar for re-looks)
   - every configuration is counted and every finalist is reported, failures included
6. **Routing.**
   - **Primary account:** only setups and changes that pass the gates. They are merged outside market hours with a ledger entry.
   - **Testing account:** promising near-misses and experimental ideas, tagged, and judged by the 4-session scorecard (owner 2026-10-09: 4 sessions before a removal decision).
     - **No cap on the number of setups** (owner 2026-10-11).
     - **Demoted primary setups move back to Testing.** They are retired completely only after 10 more Testing sessions still below the bar (RESEARCH_RULES rule 20).
7. **Report to the owner.** A short note covering what was learned, what was tested (with counts), what changes tomorrow and what is queued.

## Every Saturday (deep run)
- Re-test the whole backlog on all data collected so far (`python -m mcf.research.backlog run`).
- Run a rework round on the most promising failed ideas (rule 18).
- Write the week's scorecard and a plan for next week.

## Research direction C3-MECH (owner yes 2026-11-18; research/consultant_p3/RESULTS.md #8)
- **Mechanism tag on every new setup card:** a day-type condition (known by 09:50) and a falsifiable reason why the move continues or reverses. Gap mechanisms made -0.008R/trade live vs -0.140R for the rest (7/20 vs 4/115 robust).
- **~60% of new-setup work goes to day-type-conditioned candidates.** GEN output 1-2 setups a day inside those conditions (89 unconditioned GEN setups: -776R). Sibling variants keep <= 50% symbol-day overlap.
- **First studies (research/queue.jsonl, ids mech-*):** (1) Move Hunt on the SPY gap-up sessions (Primary's current six lost -29.8R on 10 of them); (2) a 09:35-09:45 decision-frame harness (64% of tradable top moves decide by 09:45; entries stay >= 09:50 under the owner rule, so the harness studies what is knowable then and acted on at 09:50); (3) an easy-to-borrow short universe in backtests, the generator and promotion screens (L3 shorts 56-60% ETB-blocked live); (4) an L3/RW family lane in one testing account.
- Guardrails (docs/RESEARCH_RULES.md rule 26) apply: no day-type on/off switches on live setups; a day-type condition is part of a NEW setup's entry, pre-registered.

## Goal: shorts that win on up-market days (owner 2026-12-22)
- Owner, 2026-12-22: "I am completely fine with having 100% shorts if it means that they can still be efficient and profitable during up market days so lets not confuse what our goal is." Shorts are fine, even 100% of the book. The target is **short setups that are profitable on SPY-up days by catching stock-specific weakness** (relative-strength losers, failed breakouts while the index rallies, bad news on one name, sector-rotation losers, mini corrections inside an up tape). It is NOT more longs, NOT a market-direction switch, and NOT a rule that needs SPY / QQQ down. Score every short idea on SPY-up days separately (09:50 -> close > +0.3%, the anchor rule) and against the same-minute random short, which loses about -0.2R on those days. First study: research/bdi/upshort_1222/NOTES.md.

## Guard rails
- No setup or exit change during market hours (09:30–16:00 ET).
- Two live days are a diagnosis, not evidence. Changes need the full backtest and the gates.
- Housekeeping and execution fixes ship right away once tests pass.
- Never present a result without its sample size, window and the number of things tried.
