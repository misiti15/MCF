Educational only — not financial advice

# BDI green-week push: synthesis and plan (2027-01-02)

Owner, 01-01: "Next week starts 4/5 green days every week from here on out. Make it happen." BDI led 18 studies
overnight (GW1–GW19, no GW13). All are research only. Every R figure below is after LR8 costs and carries its source
label. Visual board: `board.html`.

## 1. Honest headline

**4 green days out of 5 is not reachable next week with any book MCF has.** No study found a lever that gets there.
- **What it would take (GW1, Live, 21 ARENA sessions).** 80% green days needs about **+0.15 to +0.45R per lot**.
  - CAND10 needs +0.45R per lot. The pooled A–H book needs +0.15R at its size.
  - The best honest edge we have is the top-10 candidates book, shrunk to **+0.069R per lot**. That is 3–6× short.
- **Realistic expectation.** About **1.5 green days a week** for the candidates book, with P(≥ 4 of 5) about 3–6%.
  About **1.2 a week** for A–H, with P(≥ 4 of 5) about 1–3%.
- **Why:**
  1. **The book leans short, so the tape after 09:50 decides the day.** CAND10 is 80% short by lots, and SPY after
     09:50 explains 43–62% of its daily swings. It loses about 20R for every +1% SPY moves from 13:00 to the close.
     The afternoon short book tracks SPY 13:00→close at −0.59 (GW2). Short setups move together (correlation 0.375),
     so adding more of them does not raise the green-day odds (GW1).
  2. **Quiet days lose on the short side.** On quiet ARENA sessions, shorts made −0.134R per lot (−179.5R on 1,344 lots).
     Quiet longs were flat (GW16). On this fit, the A–H book turns green mainly on big-range days, roughly 1 session in 5
     (GW10).
  3. **Costs take more than the edge.** Friction is about **0.10R per lot**: spread about 0.07 plus LR8 cost 0.032. The
     edge before friction is about **+0.06R** (GW4, estimate). Widening stops at the same dollar risk does not fix this.
     What improves is only the "smaller position" effect (GW12).
- **One thing is already fixed.** PR #354 (earnings blackout reliability, GW18) was merged 03:15 UTC after a three-round
  rule-27 skeptic review. Limit: its saved calendar only helps once Nasdaq answers again. Nasdaq has not answered the
  runners since 12-18.

## 2. Scoreboard (18 studies)

| Study | Verdict | Key number (source) | Configs | Best-day share / note |
|---|---|---|---|---|
| GW1 anatomy | FAIL (feasibility) | need +0.15–0.45R/lot vs +0.069 shrunk (Live) | 64 cells + 35 cmp | CAND10 skew +2.1 |
| GW2 pmshorts | FAIL | every filter flips sign between halves; removed lots beat kept ones by +0.08 to +0.19 (Live) | 10 + 6 SPY | day-type switches in disguise |
| GW3 longcover | FAIL | 0 of 12 new longs pay on 2026 data; 0 of 42 Live longs do the job | 12 | hedge = beta at a cost |
| GW4 grossedge | FAIL | friction 0.10R vs edge +0.06R; walk-forward drop of "drag" setups −72.5R (Sim) | 30 | rank corr between halves −0.45 |
| GW5 fwdselect | FAIL | no ranking beats C20 out of sample; post-ARENA C20 +0.129/lot (Live) | 64 cells | 82% one day (12-15) |
| GW6 genbatch | FAIL | 12-05 batch +114R, but w/o top 2 +0.034, day t 1.0–1.4 (Live) | 25 looks | 47%; one setup = +60R |
| GW7 earngo | FAIL (0/6) | A-long +0.024 = the 09:51 population (2-yr BT); EG-BIGDN lead later killed | 6 | — |
| GW8 reddrag | **PROMISING** | exits the rules already call for: green days 1 → 3 of 8, removed −79.9R, day t −2.19 (Sim, walk-forward) | 2 + 2 | flips are near-flat days |
| GW9 gapup | FAIL (0/2) | gap-up day type is worth ≤ 0.08R; GUF1 VALID −0.037 (2-yr screen) | 2 + 288 scan | GUF1 TRAIN 64% one day |
| GW10 targets | no fault | target hits on target lots 36% → 19%; nothing broken, the moves weren't there (Live) | 6 + 1 | — |
| GW11 whatworks | FAIL | 1 of 81 setups passes (ST3, +7.4R in 61 sessions), below the ~5 expected by luck (Live) | 1 + 4 BT | ST3 38% |
| GW12 stopscale | FAIL | ×1.25 stop: +0.007R/lot, of which only +0.003 comes from the trade itself (day t 0.56) (Rewalk) | 3 | green days 12 → 11 (Sim) |
| GW14 earncal | INFRA | 940-name stand-in calendar (86% projected; weekly counts ±12–15%) | 0 | calendar hosts blocked |
| GW15 bigdn | **KILLED** | EG-BIGDN +0.536 → +0.097 at a realistic open fill (2-yr BT) | 10 | 55% at the open fill |
| GW16 quiettape | FAIL (0/6) | 18 "quiet payers" vs 23.3 by chance; 0 robust (Live) | 6 | — |
| GW17 gates | **PROMISING** (tool) | cost filter alone +0.030R in the backtest, 139 of 163 setups up; 14 verdicts flip (9%) (2-yr BT) | 815 + 3 | needs the spread charge too |
| GW18 earnfault | INFRA → fixed | blackout on fallback 12-18..12-31; 28 lots +7.76R (Live) | 0 | 77% |
| GW19 r201audit | CONTAINED | flawed fill in 2 scripts only; EARN-ODD at open fill −0.039, day t −1.91 (2-yr BT) | 6 | — |

## 3. Ranked action list (with honest green-day impact)

**(A) Ships after hours under existing rules, no owner needed**
1. **Earnings fix (PR #354) is merged.** It is live from the next session.
   - Before 01-11, the calendar still needs a seed or a second source (GW18 options a–c).
   - **Dispatching `earnings-data.yml` is NOT pre-approved**, so it needs an operator or owner go. This applies to the
     GW14 refresh too.
   - Green days: ~0. It restores the 10-07 rule for the busy season that starts 01-25.
2. **Report-only columns:**
   - targets hit as a share of lots that have a target, with SPY's 09:50→15:55 range beside it (GW10);
   - GEN per-pick and per-batch robust stats: best-day share, w/o top 2, day t (GW6 P2/P3);
   - a market-adjusted R column for candidates (GW1 lever 2, `mcf/analytics/madj.py`).
   - None of these selects anything. Green days: 0.
3. **Research-tool housekeeping:**
   - banners on GW7's NOTES and PROPOSALS pointing to GW15/GW19;
   - the KNOWLEDGE house rule "never fill a restricted short at the bar high";
   - `gw7-eg-bigdn-short` is **not** added to the backlog.
   - Green days: 0.

**(B) Needs an owner answer (Decision Desk card)**
4. **FRIDAY-DATE: run the overdue Friday review.** It would apply 4 FOOTRACE-EXIT moves, 7 RETIRE-R3 moves and 1 GY-LIFE
   move, including **RW7-gapdn-bounce-early-short-FD** under the RW7-REEVAL condition of 12-11.
   - The condition was "green 3/5 → re-evaluate". RW7 went **0 of 5** green (12-16..12-22), then 0 of 6 and −63.1R since.
   - RW7 alone lost −126.5R on red days, a top-3 loser on 8 of 16 of them (GW8).
   - Green days: about **+1 near-flat day a week** (GW8: 1 → 3 of 8, Sim). GW1 puts the effect at about +1.7R a session
     and a smaller worst day (−161.8 → −121.2R). It does not fix tape days like 12-31.
5. **Gate-aware admission backtest (GW17).** This means the exact cost filter plus a spread charge, always both.
   - It flips 9% of admission verdicts.
   - **Conflict check:** the 11-19 admission rule's "really bad" thresholds were set on gate-blind backtests, so the owner
     should say whether they carry over unchanged.
   - Green days: 0 direct. It gives better seat-fill rankings over time.
6. **options_watch blackout scope.** `options_watch` never applies the earnings blackout (the `[alpaca]` extra is
   missing). Installing it would switch stock alerts on for the first time since 12-03. That was deliberately left out
   of #354. Green days: 0 (no orders).
7. **Close EARN-ODD.** Retested at 1-minute with open fills: −0.039R, 555 trades, day t −1.91, CHECK −0.068. The
   restricted leg is +0.037 with day t 0.44. No edge (GW7/GW19). Green days: 0.

**(C) GUARDRAIL (rule 26): only if the owner explicitly asks**
8. **Afternoon-short sizing or a cross-setup cap.**
   - Prior: GW2 (c) crowding cap improved 6 setups and worsened 14, −8.8R over 20 sessions
     (`pmshorts/results_live.json`).
   - STOP2(1) W7-NOCAP; REVIEW.md: "close shorts at 15:00" would have cost about 156R.
   - Green days: unknown. It would shrink red and green afternoons alike.
9. **Quiet-day or day-type switches.**
   - Prior: Compass gate forward log blocked 6,761 lots at −0.183R, session t −2.35, no control yet
     (`week_review_1231/REVIEW.md`).
   - GW9: gap-up day type is worth ≤ 0.08R; P2 found 0 of 67 setups positive on gap-up days in both halves.
   - GW16 Q3b: its quiet edge needs a range that is only known at the close (PROT-28).
10. **Hedge or long-cover promotions.**
    - Prior: GW3 longcover, 0 of 12 configs pay on 2026 data (`longcover/NOTES.md`).
    - upday_1127 SQZ: gross about 0, fails against random.
11. **Books picked by green %.**
    - Prior: C3-BAR2 P1, fit 92% green → check 31% green, −75.6R (RESEARCH_RULES rule 23).
    - GW11: a survivor book is empty walk-forward.
12. **Earlier exits on gap-down short fades (STOP2(3)).** Prior: REVIEW.md, about −156R. GW12's positive trade effects
    on RW3/RW5-RQa are 30–200-lot records.

## 4. Conflict flags (the owner's call, CLAUDE.md conflict check)
- **C3-BAR2 / rule 23:** never pick books by green %. A "4/5 green" target must not become a selection objective.
  Every green-day count above is reported only.
- **RESEARCH_RULES 41:** green days are shown but not judged while the 20-session R per lot is ≤ 0. Every A–H and GEN
  book is ≤ 0 today. CAND10 is +0.069 shrunk over 17 sessions.
- **Honest way to read the owner's goal:** grow the per-lot edge after costs first. More green days follow from that,
  not the other way round. Suggested question for the owner: "this may conflict with C3-BAR2 (11-18) and rule 41 — do
  you still want green-day count as a target, or edge per lot?"

## Inbox line
**MCF — Green-week research:** 18 overnight studies. 4/5 green needs ~3–6× today's best edge (+0.069R/lot), so it is not
realistic next week (~1.5 green days/wk). Earnings-blackout fix merged. The biggest real lever is the overdue Friday
exits (RW7 missed its 12-11 bar 0/5; ≈ +1 near-flat green day/wk). Cards: FRIDAY-DATE, gate-aware backtest,
options_watch scope, EARN-ODD close. Board: research/bdi/greenweek_0102/board.html.

Configs tried across the wave: about 1,400 scored cells and looks (most are GW17's 815 setup-variants, GW9's
288-cell train scan and GW1's 99 cells). Every finalist is reported in its study's NOTES.md.

Educational only — not financial advice
