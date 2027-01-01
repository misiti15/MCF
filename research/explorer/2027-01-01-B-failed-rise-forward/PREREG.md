Educational only — not financial advice

# PREREG (FINAL) — B24: failed-rise shorts, forward read (Explorer-B, frozen 2027-01-01)

Frozen by its git commit, before any Live or Shadow trade dated after 2026-12-23 was read by anyone in this run. Later notes go in ADDENDUM.md, dated; this file is not edited.

**Question.** On days when SPY rises after 09:50 and then falls back through its 09:50 price, do Live shorts opened after that point do worse than Live shorts opened after the same clock time on nearby ordinary days?

**Rule 26.** Evidence only. No gate, block, day-type switch or live filter on shorts is proposed here or implied by any outcome below. No owner decision is requested.

## 1. Seen so far (everything that had been looked at when this was frozen)
- Live trades 2026-10-06..12-23 only (parent study research/explorer/2026-12-24-B-failed-morning/, and the two critics on the same pickle). Nothing after 12-23: no Live, Shadow or replay outcome.
- SPY bars after 12-23 were read for event detection only: 12-28..12-31 hold no event of either direction.
- The seen cut (Live, LR8 R; rule changes inside the window: LR8 costs 11-12, half-size lots 11-17, burst brake 11-23, ARENA and the −2R per-setup stop 12-02):

| cut | trades | days | avg R | avg R w/o best day | best-day share | day t | avg R w/o top 2 days |
|---|---|---|---|---|---|---|---|
| shorts after a failed rise | 771 | 7 | −0.291 | −0.306 | n/a, total negative | −5.05 | −0.306 |

- Against the same clock on the 41 other days: D = −0.289R (without its most negative day −0.255R; avg R without 11-10, which is 47% of the loss, −0.209).
- How strong it really is: it was the strongest of 9 overlapping cuts. Day t −5.05 uses the small spread among the 7 event days; against the spread of ordinary days it is about z −2.0 (permutation p 0.019, times 9 cuts 0.17). Adjusted for SPY's move after the trigger (SPY rose on 5 of 7 days), D is −0.206R and 3 of 7 days turn positive. The 2-year history bars did not show it. Counter-example: on 11-02 SPY fell 102 bp after the trigger and shorts still lost −0.392R.
- Baseline has moved: ordinary-day shorts after 11:45 averaged −0.015R on all 43 days but +0.12R on the 13 ARENA days.
- Honest forward expectation after shrinking: D about −0.10 to −0.15R, less after the −2R stop. A lead, not a finding.

## 2. Event: failed rise (frozen; the parent's `code/lib.py` `trigger`)
- Bars: SPY 5-minute bars from Alpaca `/v2/stocks/bars` (5Min, raw prices, feed from env `ALPACA_DATA_FEED`), **regular session only, 09:30-16:00 New York, bar stamped by its start**; pre-market and after-hours bars are thrown away first. Bar j starts 09:30 + 5j min (09:50 = bar 4).
- P0 = open of bar 4. A = plain mean of SPY's daily true range over the 14 sessions before the day (Alpaca 1Day bars). m_j = (close of bar j − P0) / A.
- For k = 16..53 in order (bars ending 10:55..14:00): x = the signed m_j with the largest |m_j| on bars 4..min(17, k−1), d = its sign. Bar k is the trigger if |x| >= 0.20 AND m_k × d <= −0.05 AND m_(k−1) × d > −0.05. The first such k is the day's event; one per day.
- **Failed rise = event with d > 0.** Clock T = end of bar k = 09:35 + 5k min. Days with a d < 0 event are neither event days nor comparison days.
- **Reproduction check before any trade is loaded:** the forward code must return all 101 parent events 2025-04-01..2026-12-23 (same day, same k, same sign, x within ±0.001, no extra day). If not, stop and fix in ADDENDUM. No fallback to the stored packs (they were the faulty source; Alpaca decides).
- Events near the line (|x| within 0.02 of 0.20, or m_k × d within 0.01 of −0.05) are flagged and count. Events on back-to-back sessions are flagged and count.
- **Sessions that are out (decided before trades are loaded, never because of a result):** (a) half days: the exchange calendar decides; none is expected between 01-04 and 06-30 (from memory, not checked against an API; `count` mode re-checks); backstop: SPY volume 13:05..15:55 under 15% of that day's 09:30-16:00 volume; (b) SPY missing any bar 4..53 or any of the 15 daily bars, judged on Alpaca bars only; (c) no trading: zero Live entries of either side before 10:30 across all accounts, read from entry-time columns only. Sessions with halts, latches or brakes stay in.

## 3. Forward window and scoring trigger
- **Start: 2027-01-04.** Sessions 12-24..12-31 are not used anywhere (they hold no event, so this costs nothing).
- **Target: 12 qualifying failed rises. End = the close of the session holding the 12th.** Nothing later is used.
- **Latest date: the close of 2027-06-30.** Then it is scored once with what exists: 8 or more qualifying events = verdict allowed; 5-7 = description only, labelled UNDERPOWERED; under 5 = list only.
- Expected wait (2-year history bars, SPY only): about one failed rise per 8-9 sessions, but lumpy. Only 52% of 65-session stretches held 8 or more (lowest 2); every 120-session stretch held at least 8 (lowest exactly 8). So 12 by 06-30 (about 122 sessions) is likely but not sure, and 8 is only just safe before the 15-short minimum removes any day.
- No extension, no early look. A further read needs a new PREREG.

## 4. Trade sample (the parent's T6)
- Source: **Live** only. Journals of the arena accounts in this written order: primary, testing, testing2, gen, livelab, explore1, testingd, testinge, testingf (any account added later goes last, by first trade date). No Graveyard. `run_id = 1`, kind `paper`, closed trades. Shadow and Session replay are never used.
- R = `mcf.costs.cost_r_lr8(T, load_config())`. Rows without R are dropped and counted. Date and minute from `entry_time`, New York time.
- Same signal in several accounts counts once: `drop_duplicates(["strategy", "symbol", "date", "hm", "side"])`, first kept.
- Shorts: `side < 0`. After the clock: entry minute >= T.
- **Minimum: 15 deduped shorts at or after the clock.** It applies the same way to event days, comparison days and placebo days. A failed-rise day under 15 is listed by date and count and is neither an event day nor a comparison day.
- Comparison pool: in-window sessions with no event of either direction.

## 5. Primary statistic: ONE number
Y(day, T) = mean R of that day's deduped shorts entered at or after T (**trade-weighted**, LR8).
- For each qualifying event day e with clock T_e: C_e = pool days within **15 sessions either side** of e that have 15 or more shorts after T_e. If C_e has fewer than 10 days, widen one session each side at a time until it has 10 or the window is used up (under 5 even then: the event is listed and dropped, decided on counts alone).
- **D_e = Y(e, T_e) − mean over n in C_e of Y(n, T_e)**
- **D = mean of D_e over qualifying event days** (each day weighs the same; R units). Negative = shorts after a failed rise did worse.

**Deciding test: block permutation, one-sided for D < 0.** Sessions are cut into blocks of 20 from 2027-01-04 (a last block under 10 joins the one before). Inside each block, as many placebo days as the block has real events are drawn without replacement from its event days + pool days, and given that block's real clocks in random order. D* is computed exactly like D (real events not drawn act as ordinary days). A draw is valid only if every placebo day has 15 or more shorts after its clock and 5 or more comparison days; invalid draws are counted and reported, never silently redrawn. 20,000 valid draws (at most 400,000 tries), seed 24. p = (1 + valid draws with D* <= D) / (1 + valid draws). The chance of the sign count is read from the same draws, not from a coin-flip table.

**Thresholds (fixed now; n = qualifying event days, verdict only if n >= 8):**
- **CONFIRMED** = all of: permutation p <= 0.05; event days with D_e < 0 at least the number below; D still < 0 without its most negative day.
- **NOT CONFIRMED** = D > −0.05R, or fewer than half of the event days with D_e < 0.
- **UNDECIDED** = anything else.

| n | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---|---|---|---|---|---|---|---|
| days with D_e < 0 needed (75%, rounded up) | 4 | 5 | 6 | 6 | 7 | 8 | 9 | 9 |

- **NOT CONFIRMED and UNDECIDED do not clear the lead.** The write-up may say "no sign of it" only if D > 0 (any n >= 8; the report then says the sign flipped), or D > −0.05R with all 12 events.
- CONFIRMED means "the pattern held on n new days", nothing more.
- **The verdict sentence always carries three numbers:** raw D (decides), SPY-adjusted D_adj, and the market part from S2.

**D_adj (named description, not a verdict; quoted before S2).** S(day, T) = SPY close of the 15:55 bar ÷ SPY close of the bar ending at T − 1. For each event clock, fit one straight line (least squares) of Y(n, T_e) on S(n, T_e) over all pool days in the window with 15 or more shorts after T_e. D_adj_e = Y(e, T_e) − fitted value at S(e, T_e); D_adj = mean. It answers "worse than SPY's move explains?".

## 6. Power (provisional; final figure to be appended)
Day-to-day noise of the whole short book decides this, not trade count: a day's mean short R has SD 0.30-0.39R on ordinary days (Live to 12-23), so D under "no effect" has SD about 0.14R at 8 days and 0.12R at 12. Critic's simulation on seen data (draft rule, plain permutation):

| true effect | 8 days: CONFIRMED / NOT CONFIRMED | 12 days: CONFIRMED / NOT CONFIRMED |
|---|---|---|
| 0 | 3% / 70% | 3% / 71% |
| −0.15R (about what to expect) | 25% / 26% | 29% / 21% |
| −0.289R (full seen size) | 64% / 5% | 74% / 3% |

- p <= 0.05 needs D near −0.23R at 8 days, −0.20R at 12. 80% power needs a true effect near −0.30 to −0.35R at 8 days. **A real −0.15R effect will most likely come out UNDECIDED.** False alarms are rare (about 3%).
- The analysis step recomputes this table for the final rule (±15 sessions, 15-short minimum on both sides, blocks) from Live data to 12-23 only, no forward outcome, and appends it to ADDENDUM.md, dated, before scoring. It changes no threshold.

## 7. Secondary readouts (8, description only, every one reported)
- S1. Event-day mean short R against zero (costs alone make this negative: about 0.10-0.13R per trade).
- S2. Market part and stock-specific part, frozen now: per trade, market part = side × SPY's return from entry minute to exit minute × entry price ÷ |entry − stop| (beta 1); the rest is stock-specific. D recomputed on each part. Does not wait for B26.
- S3. Common stock and ETF separately (parent's `lib.groups()`).
- S4. Longs after a failed rise, same formula (is it a bad-day effect rather than a short effect?).
- S5. All-days version: D_e against every qualifying pool day in the window, plain (unblocked) permutation, plus the parent's bootstrap t for a like-for-like line beside −3.79.
- S6. Constant lineup: only setups that traded Live on or before 2026-12-23; plus the share of event-day short R from the 3 largest setups.
- S7. Setup-equal weighting: Y as the mean of per-setup means.
- S8. Old and new pooled (seen 7 days with the parent's 41 comparison days + new days). Header: **NOT EVIDENCE (contains the 7 selected days)**.

Every row: trades, days, avg R, avg R w/o best day, best-day share (or "n/a, total negative"), day-clustered t, avg R w/o top 2 days, and the value without its most negative day.
**Count: 1 primary + 1 named description (D_adj) + 8 secondary = 10 readouts.** Anything else is post hoc and labelled so.

## 8. Scored once
`code/score_once.py` (written by the analysis step; tested on data to 12-23 only):
- `count` mode: reads SPY bars and only strategy, symbol, side, date, entry_time, run id and kind. Prints events and short counts. Never loads entry, exit, pnl or R. Every run is logged in results/count_log.csv (date, run).
- `score` mode: refuses unless 12 qualifying events exist or the date is past 2027-06-30; refuses if PREREG.md differs from its first commit; refuses if results/SCORED.lock exists. Writes the lock before printing anything.
- Run by a later Explorer-B run that picks up TOPICS row B24. No scheduled task is created here.

## 9. Context printed at scoring time
- Rule and lineup changes inside the window: `research/ledger.jsonl` effective dates, plus the history of `docs/live/assignments.json` and the git log of `config/` (the ledger alone missed changes 12-03..12-21).
- Per event day: SPY's move from the trigger to the close beside the same-clock mean on comparison days; and the number of short setups already stopped by the −2R rule at T (count only, from the journal / session log; "not available" is said plainly if so).
- **The −2R per-setup stop** caps each setup's losing day and removes setups that lost in the morning. Both push D toward zero. This read tests "the effect that survives the stop". Only 2 of the 7 seen days were under it.
- The lineup keeps changing; the short book scored is not the one that made the seen 7 days (S6).
- Live here is paper trading; shorts are not checked against borrow or the uptick rule (B28, B73).

## 10. Mechanism and what would weaken it
Why shorts after a failed rise might lose: (1) late entry: most of the drop is done and stretched stocks bounce; (2) dip buyers defend the 09:50 price; (3) crowding: many short setups fire in the same names at once (one day had 263 shorts).
Weakened if D_adj and S2 put the loss in the market part (then it is a bet on SPY bouncing, as B1 found for up markets: −0.233R vs −0.096R), or if S4 shows longs doing as badly. The 2-year bars already argue against (2).

## 11. What the critics changed (results/critic_stats.md, results/critic_data.md)
1. Target raised from 8 to 12 events; 8 is the minimum for a verdict. Start moved to 2027-01-04.
2. The −0.10R line dropped (it never bound). Power table and shrunk expectation printed. NOT CONFIRMED / UNDECIDED no longer clear the lead.
3. The 15-short minimum now covers comparison and placebo days. "Redraw silently" replaced by counted invalid draws.
4. Verdict version is time-matched (±15 sessions, block permutation); the all-days version became S5.
5. SPY-adjusted D_adj frozen as a named description in the verdict sentence; S2 frozen at beta 1, no longer tied to B26.
6. Forks closed: trade-weighted for the verdict, setup-equal as S7; sign-count table; mechanical "no trading" rule; written account order; `count` runs logged; pooled readout labelled NOT EVIDENCE.
7. Latched-setup count per event day added as context.
8. Data: regular-session bars stated; half-day backstop changed to a volume test; reproduction check tightened to 101 events within ±0.001; stored-pack fallback removed; second source for rule changes; ARENA baseline (+0.12R) and the missing "w/o top 2 days" column quoted; wait estimate made honest.
- Not taken as proposed: for a thin comparison set the critic suggested moving to an earlier clock; this file widens the session window instead, so the clock never changes. The 06-30 cap was kept rather than moved to 07-30.

## 12. Constraints and overlaps
- RESEARCH_RULES 2, 3-5, 6, 14, 26, 31-32, 38 met. Direction anchored at 09:50. Locked block 2024-11-01..2025-02-28 not touched (nothing before 2025-03 is needed).
- B26, B28, B38, B73 read the same forward sessions: fine, provided none cuts Live trades by failed-rise day before B24 is scored (suggested note for TOPICS.md; not edited here).

## Configurations
Outcomes computed on forward data: 0. Planned: 10 readouts (1 + 1 + 8). On seen data so far: the parent's 46 planned configurations (this lead = 1 of 9 Live cuts), critic-statistics 11, critic-data 7 (1 reproduction, 2 robustness, 4 spread figures).
