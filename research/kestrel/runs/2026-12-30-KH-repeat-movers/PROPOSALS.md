Educational only — not financial advice

# KH-04 Repeat movers — PROPOSALS (nothing here is applied)

Run 2026-12-30 KH. Every item is a proposal. No setup, exit, config, rule, workflow, account, ledger or backlog entry was changed by this run. Evidence: `NOTES.md` in this folder (verdict FAIL: a name on the catalogue in the last 5 sessions makes today's list 6.52% of the time against 3.98%, ratio 1.64, 26,658 name-sessions on 141 holdout sessions, day t 11.6; the flags add −0.19 points of recall@50 to the 09:50 ranker, day t −0.74; direction −0.0019 ATR, day t −0.57).

All numbers below are from a bar study (DEV on 2-year history bars, 2025-04-07..2026-05-21, 280 sessions; HOLDOUT 2026-06-01..2026-12-23, 141 sessions = 88 on 2-year history bars + 53 on Live session bars), not Live trades and not a 2-year backtest. Costed numbers: engine "KH-04 bar-return event study with costs", 1R = 0.25 × ATR14; costs LR8, LR8-strict and "at the quote" (Alpaca SIP quotes sample, 4,422 name-sessions).

**In plain words (5 lines).**
1. **No setup proposed, and no ranker feature.** A repeat mover moves again, in no particular direction, and the 09:50 facts already find the ones a 50-name list can hold.
2. One display-only idea: an "on yesterday's list" tag (a who-is-in-play label). It is a base-rate fact, not a signal; whether it is worth a tag is the owner's call and it needs the usable hit rate first (KH-19).
3. Five research follow-ups are proposed as new registry rows (KH-17..KH-21), each a small pre-registered test on NEW sessions. None is a trade.
4. Two cost-measurement tools are proposed for lane Q: a measured cost table for bar studies and a spread-by-minute curve. This run measured that LR8-strict under-charges the broad universe about 3 times at 09:51.
5. Six lessons are proposed for the shared memory (added to `KNOWLEDGE.md` as dated lines), plus flags for the owners of other files.

---

## A. Setup proposals

### A0. No setup proposed
- **Evidence:** P0-WAY excess +0.0004 ATR on DEV (n 51,385, 280 sessions, w/o best day −0.0000, w/o top 2 days −0.0004, best-day share n/m, day t 0.14) and −0.0019 ATR on HOLDOUT (n 26,640, 141 sessions, w/o best −0.0029, w/o top 2 −0.0036, share n/m, day t −0.57). Trade form T-CONT on the holdout: long −0.051R before costs, −0.169R after LR8-strict, −0.287R at the quote (n 13,027, w/o best −0.294, w/o top 2 −0.300, day t −10.43); short (easy to borrow, not restricted) −0.001R, −0.112R, −0.261R (n 11,614, −0.269 / −0.276, t −8.19). The reverse trade loses too (−0.272R / −0.201R at the quote). 0 of 12 direction cells passed on DEV; the largest |day t| of the other 11 on the holdout is 1.02.
- **What would have to be true to revisit:**
  1. A direction mechanism that names its condition at decision time and is not "last time's side" (that one is zero with power to see 0.033R).
  2. An excess over matched no-history names of at least one measured round trip (about 20 bp = 0.21R at 09:51) at the pre-registered bar, positive without the top 2 days, on new sessions.
- **Not proposed, on purpose:** any long / short tilt on repeat names (tape drift; it reversed between blocks); "long prior-down repeats" (a beta effect: hedged −0.0037 ATR, t −0.74); a trade on names with 3+ appearances (DEV +0.0348 ATR at t 2.09 became −0.0078 on the holdout; 40-45% of those names cannot be shorted); any gate or sizing tilt on proven setups (rule 26).

### A1. No Kestrel-M / Move Hunt ranker feature proposed
- **Evidence:** recall@50 of the 09:50 ranker with the repeat flags minus without: −0.03 points on DEV (n 197,597, 175 sessions, w/o best −0.09, w/o top 2 −0.14, day t −0.13) and −0.19 on HOLDOUT (n 164,756, 141 sessions, −0.25 / −0.31, day t −0.74); floor +1.0 point. Post-hoc rescues (more training data, tree learner, other list sizes, continuous prior-move sizes) all stay below +1.0 on both blocks; best +0.80 on 53 Live session-bar sessions (t 2.5).
- **Why the flag is still true but useless here:** the 09:50 facts carry 52-66% of the repeat lift; the left-over lift (holdout +1.23 points, day t 5.8, 5.0 with carry) sits in names ranked 401 or lower, about 100 a session at a 3% hit rate.
- **Note for KM-14** (open; it lists "catalogue-mover membership" among facts to describe): membership in the last 5 sessions adds nothing to a top-50 "who moves" list at 09:50 in ATR units. If KM-14 tests it on Live lots, the prior is "no added recall"; the forward test is KH-17.

---

## B. Tag, research and data proposals

### B1. "On yesterday's list" as a display-only who-is-in-play tag (idea; needs KH-19 first)
- **What:** a label, known before the open, on the roughly 45 names that were on the prior session's catalogue (and a stronger one on names with 2+ appearances in 5 sessions). Display and research use only: no entry rule, no filter, no sizing, no side.
- **Mechanism:** news, repositioning and attention take several sessions to work through, and volatility clusters. Checked: it is recent, not a name type (a membership 21-25 sessions ago with none since gives 1.01 times the base rate) and not earnings (ratio 1.64 outside earnings windows).
- **Evidence line:** on yesterday's list -> on today's list 10.89% on DEV (n 12,232, 280 sessions, ratio 2.51, day t 14.4) and 11.05% on HOLDOUT (n 6,338, 141 sessions, ratio 2.78, lift +7.07 points, w/o best day +6.87, w/o top 2 days +6.72, best-day share 3.5%, day t 12.1); the 45 names hold 10.6% of the day's movers (+6.8 points over their share, t 12.3). 2 appearances: 9.0% / 8.3%; 3+: 17-19% / 15-15.5% (a median of 3-4 names a session). Against the stored Live Move Hunt catalogue (20 sessions, Live session bars, post-hoc): yesterday's rebuilt list 11.21% against 3.43%, ratio 3.27, day t 4.92.
- **Honest limits:** by 09:50 the opening range and volume say most of it (left-over ratio 1.22-1.40 for yesterday's list); 41% of its 09:51 entries fail MCF's live spread gate and 20-25% of the names cannot be shorted; the rebuilt catalogue shares 59.9% of names with the stored one. A tag that changes no decision is only worth building if something reads it; the backlog already holds `ov06-1208-0950-size-flags-watchlist` (idea), which would be its natural home. Not added to the backlog by this run.

### B2. Forward re-score of the repeat flags with a tree learner (registry row KH-17)
- **What:** freeze the tree rankers (nine 09:50 facts, with and without the flags) on data to 2026-12-23 and score recall@50 ONCE on at least 40 sessions from 2026-12-28, Live session bars; bar +1.0 point at day t 1.67.
- **Evidence line:** +0.80 points on the 53 holdout sessions of Live session bars (n 61,884, w/o best day +0.66, w/o top 2 +0.54, best-day share 19%, day t 2.5); +0.28 (t 1.0) on the 88 sessions of 2-year history bars; −0.14 (t −0.8) on DEV-score. Post-hoc, below the 3.2 bar.
- **Honest limit:** it failed on two of three blocks. The reason to run it is that the Live session tier is the one without survivor bias and shows the largest left-over lift (ratio 1.36 against 1.16).

### B3. Counter-tape members (registry row KH-18)
- **What:** a name that makes a side's top 25 with only an ordinary-size move was listed because its side was the quiet one that day (it moved against the tape). Does that side-relative rank mark tomorrow's movers better than an equal-size move that did not make the list?
- **Evidence line:** members with a 90-95th-percentile move repeat 10.5% on DEV (1,121 rows, 200 sessions) and 12.0% on HOLDOUT (425 rows, 85 sessions), against 6.5% for non-members of the same size; in the 95-98th band 9.4% / 9.8% against 6.6% / 6.4%. Post-hoc, no day t computed, members still have slightly larger moves inside a band.
- **Honest limit:** thin (about 5 names a session) and "who" only.

### B4. Usable pre-open watchlist (registry row KH-19)
- **What:** the hit rate of yesterday's list among names that pass the live spread gate at 09:50 and can be shorted, and a pre-open ranker (facts known before 09:30) with and without the flags. Measurement of a watchlist, no trade, no entry before 09:50.
- **Evidence line:** all names 11.05% (above); 39.4% of repeat-name 09:51 entries fail the gate (1,974 sampled name-sessions, 141 sessions). Pre-open ranker with minus without flags: +1.20 points recall@50 on HOLDOUT (141 sessions, 12.33% against 11.13%, w/o best +1.08, w/o top 2 +0.99, share 10.8%, day t 2.78) but −0.53 on DEV (t −1.39).
- **Honest limit:** the pre-open sign flips between blocks, and a pre-open list finds half as many movers as the 09:50 ranker (12% against 24%).

### B5. Size and direction of survivorship on Move Hunt rates (registry row KH-20)
- **What:** on Live session bars only (the true daily universe, from 2026-10-06, growing daily), re-measure the standing Move Hunt base rates and rebuild them on the 2-year packs for the same dates if possible; report how far the survivor-biased tier is off and in which direction.
- **Evidence line:** DEV names gone from the last 20 packs repeat at 9.64% against a 5.75% base (ratio 1.68; 1,431 repeat rows, 111 names) against 6.36% / 4.24% (1.50) for survivors; holdout ratio 1.54 on 2-year history bars against 1.80 on Live session bars. Post-hoc, pooled rates.
- **Why:** KNOWLEDGE calls the 2-year tier biased but gives no direction or size for any Move Hunt number. Here the bias UNDERSTATED the effect.

### B6. A stronger learner for the 09:50 who-moves ranker (registry row KH-21; a lane-M neighbour)
- **What:** boosted trees against the logistic on the same nine 09:50 facts, frozen, scored once on new sessions; then ask how many more of the day's 50 a 50-name list finds. Not a repeat-mover result.
- **Evidence line:** recall@50 +2.62 points on DEV-score (175 sessions, w/o best +2.42, w/o top 2 +2.34, best-day share 8%, day t 6.4) and +1.25 on HOLDOUT (141 sessions, +1.13 / +1.04, share 11%, t 3.4; 3.5 with carry, which clears the 3.2 bar). One fixed setting, no search.
- **Honest limit:** about half a mover more in 50 names on the holdout, and still no direction. MOVEHUNT_1127 K6 (the logistic) is the nearest prior; no stored study compared learners.

### B7. Two cost tools for lane Q (proposed rows; NOT added to the registry by this run, to keep to lane H)
1. **Measured cost table for bar studies:** quote-crossing cost by price bucket × dollar volume × time of day from a pre-registered quote sample, checked against the Live journals' spread at the signal, to replace LR8-strict in bar studies. Evidence: crossing + LR8 measures 21.4 bp against 7.5 bp LR8-strict on 1,974 holdout name-sessions; LR8-strict is 29.2 bp at $5-10 (measured 28.0) and 3.9 bp at $250+ (measured 26.2). KH-03 measured 17 crypto names; this is the first broad sample.
2. **The spread clock:** a minute-of-day spread curve for the eligible universe, and whether Live R after costs by entry time follows it. Evidence: 23.4 bp at 09:51 against 12.3 bp at 11:21 on the same names the same day. A measurement only; any use as an entry rule on proven setups is rule-26 ask-first.

### B8. Do not re-cut the spent holdout
- The sessions 2026-06-01..12-23 were scored once on A1, A5 and B1, and the skeptics read B2-B12 on them post-hoc (all zero). Every follow-up above uses sessions from 2026-12-28 on.

---

## C. Lessons proposed for the shared memory (added to `KNOWLEDGE.md` as dated lines)

1. Repeat movers: the rate, the lag and count ladder, and "who, not which way" (section 4).
2. A raw lift that fails a top-K recall test is not "absorbed" until the left-over rate is measured against a calibrated baseline (section 7).
3. Holdout-only positives on a weak baseline (the % label) are artefacts until a stronger learner agrees (section 7).
4. Broad-universe spread and cost facts at 09:51 and 11:21 (section 2).
5. The bar packs are a trailing volatility screen and the 2-year packs sit on a mixed price basis (section 8).
6. Survivorship ran against the result here (section 8).

## D. Flags for the owners of other files (no file outside this folder, REGISTRY and KNOWLEDGE was changed)

1. **`HOLDOUT.md` in this folder was left as scored.** Read it with NOTES section 1: its cost lines have no spread, "median quote" is a modelled cost, and its cost tiers are price tiers.
2. **Every earlier Kestrel bar study that quotes "after LR8-strict"** on names above about $50 at the open is under-charged by a similar factor (KH-02, KH-03 already carry the caveat). No verdict there depended on it.
3. **Backlog `ov06-1208-0950-size-flags-watchlist`** (idea, not edited): if it is ever built, "on yesterday's list" is a candidate pre-open label for it, with the limits in B1.
4. **Alpaca use to judge:** the costs skeptic's 582 paced quote GETs ran 15:46-16:13 ET (at most 19 a minute before 16:05). Under the rate limit; whether a paced sample counts as a "bulk pull" inside market hours is for the coordinator to rule.
