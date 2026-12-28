Educational only — not financial advice

# KH-03 Crypto → crypto-linked equities lead — PROPOSALS (nothing here is applied)

Run 2026-12-28 KH. Every item is a proposal. No setup, exit, config, rule, workflow, account, ledger or backlog entry was changed by this run. Evidence: `NOTES.md` in this folder (verdict FAIL: sharp bitcoin / ether minutes after 09:50 do not lead the crypto stocks beyond their beta in a tradable way).

All numbers below are from a bar study (DEV on 2-year history bars, 2025-03-31..2026-05-21, 285 sessions; HOLDOUT 2026-06-01..2026-12-23, 141 sessions = 88 on 2-year history bars + 53 on Live session bars), not Live trades. Costed numbers: engine "KH-03 bar-return event study with costs"; LR8-strict = 2 × (1 cent + 1 bp) + 1.4 bp; "at the quote" = fills at the quoted bid / offer + plain LR8 (bar study + Alpaca SIP quotes sample, 160 holdout events); 1R = 0.25 × ATR14. Rule-change context: none applies to a bar study; the bar tier changes at 2026-10-06.

**In plain words (5 lines).**
1. **No setup proposal.** Nothing survived: no cell, side, group, horizon or entry delay leaves a move that pays a round trip, and the primary test failed in both blocks.
2. One cost-measurement proposal: the cost lines Kestrel bar studies use ("after LR8" on bar prints) leave out the spread. A measured-spread table would fix that for every future bar study.
3. Three research follow-ups are proposed as new registry rows (KH-14, KH-15, KH-16), each a small pre-registered test on NEW sessions. None is a trade yet.
4. Measurement lessons are proposed for the shared memory (added to `KNOWLEDGE.md` as dated lines).
5. Three flags for the owners of other files (the earlier guild test missing from the memory, the cost basis of KH-02, a process habit for the next run).

---

## A. Setup proposals

### A0. No setup proposal
- **Evidence:** primary test (IBIT 1-minute 3-sigma shock, 18 crypto stocks, 15 minutes, hedged against bitcoin and SPY, bp before costs): DEV +1.82 (n 753 events, 254 sessions, per event +1.73, w/o best day +1.39, w/o top 2 days +1.11, best-day share 20%, day t +0.91; bar 2.52); HOLDOUT +2.02 (n 431, 128 sessions, per event −0.55, w/o best day −1.23, w/o top 2 −1.61, best-day share n/a, day t +0.68; bar 1.5). Traded on the holdout after LR8-strict: long −0.089R (n 3,765 trades / 106 sessions, w/o best −0.096, w/o top 2 −0.102, day t −2.96), short on easy-to-borrow names −0.061R (3,035 / 92, −0.069 / −0.075, t −1.23), hedged pair −0.100R (6,849 / 128, −0.103 / −0.105, t −4.57); at the quote −0.109R / −0.081R / −0.114R. Best-day share n/a (totals negative).
- **The one cell that repeated is not a candidate:** cell 7 (4-sigma shock, 5 minutes) is +4.75 bp on DEV (n 325 / 161 sessions, w/o best +3.81, w/o top 2 +3.48, share 12%, day t +2.69) and +6.31 bp on the holdout (n 223 / 103, +3.93 / +3.43, 13%, t +2.27), but after bitcoin-only shocks it is +1.44 bp (n 131 / 98, w/o best +1.63, w/o top 2 +1.08, share 29%, t +0.52) and +0.98 bp (n 111 / 64, +0.98 / +0.29, 41%, t +0.27). Its stock trades make +0.007R / +0.009R before any cost and −0.080R / −0.078R at the quote.
- **What would have to be true to revisit:**
  1. A new mechanism that is not "bitcoin moved, the stocks have not yet" (that one is now tested at 1-minute, 5-minute, 15-minute and daily speeds: this run, guild SC2, mh-1121).
  2. A before-cost move of at least one measured round trip (about 9 bp for the two cheapest names, 18-19 bp on average) at the pre-registered bar, positive without the top 2 days, on sessions from 2026-12-28.
  3. A short side counted only where a short can be filled (no short-sale restriction, easy to borrow).
- **Not proposed, on purpose:**
  - A faster entry or a streaming feed for crypto shocks (a latency project: rule 26, ask first; prior result = this file: even an untakeable entry at the shock bar's close leaves about 4 bp against 18 bp of cost).
  - Resting limit entries to earn the spread (rule 26 "limit-entry projects"; the before-cost move is 1-2 bp).
  - A "treasury names for 5 minutes" setup (a different group in each block; +1.94 bp, day t +0.83 after bitcoin-only shocks on the holdout; cheapest member costs 9.8 bp).
  - An "exchange group, long 30 minutes" setup (DEV-only, found among 48 cuts; −0.032R at the quote; its hedged-drift form was −0.1 bp on the holdout).
  - Any gate or filter on existing setups from this run (rule 26: no live per-setup filters from short samples; nothing here measures MCF's own lots).

---

## B. Research and data proposals

### B1. A measured-spread cost line for bar studies (data / tool; belongs with explorer topic B72, no new registry row)
- **What:** a small table of quoted half-spreads by name (or by price and dollar-volume group and time of day), sampled from historical quotes outside market hours, and a named cost line for bar studies: "at the quote" = buy at the offer, sell at the bid, then plain LR8. Use it beside LR8-strict in every Kestrel bar study that states a trade.
- **Why (evidence, `SKEPTIC_COSTS.md` F1):** LR8 was built on top of paper fills that already pay the quote; a bar study fills at prints with no spread. Measured round trip on sampled holdout trades: 18.0 bp (P0, 614 trades, 40 events, 35 sessions), 15.0 bp (cell 22, 209 / 50 / 40), 19.1 bp (cell 7, 1,081 / 70 / 51), against 14.1 / 11.6 / 14.2 charged as LR8-strict and 6.7 / 5.5 / 6.8 as LR8. LR8-strict is right within about 2 bp for penny-spread names under about $30 and 1.5-6 times too low above about $50 (COIN 4.8 charged / 15.8 measured; HUT 6.0 / 35.7).
- **Cost / risk:** a few hundred paced GETs per study (this run: 330, at most 18.8 a minute). Explorer topic B72 ("what does the clock cost": spreads every 30 minutes by price and volume group, their queue) is the same measurement on the whole universe: this proposal is to adopt its output as a standard cost line once it exists, and until then to sample quotes for the study's own names. No trading path touched; LR8 itself (the Live reporting basis, rule 31) is not questioned.

### B2. Market-jolt minutes: which stocks keep moving (registry row KH-14)
- **What:** on minutes after 09:50 when SPY moves at least 2 sigma in one minute, do the highest-beta groups (all of them, not only crypto) out-run their betas for the next 5 minutes, and does that mark who is among the session's biggest movers of the next 30-90 minutes? Group level, SPY-hedged, entry at the open two minutes later, measured spreads; one primary cell, pre-registered, scored once on sessions from 2026-12-28.
- **Evidence line:** on 4-sigma bitcoin minutes that coincide with a SPY 2-sigma minute the 18 crypto stocks beat their betas by +6.13 bp on DEV (n 194 / 111 sessions, per event +5.66, w/o best day +4.87, w/o top 2 +4.34, best-day share 15%, day t +2.70) and +10.32 bp on the holdout (n 112 / 65, +7.25, +6.23 / +5.51, 16%, t +3.01); after SPY 3-sigma shocks alone the same stocks do +0.40 / +0.49 bp at 15 minutes and +0.73 / +2.71 bp at 5 minutes (`SKEPTIC_STATS.md` F2, `HOLDOUT.md` section 2).
- **Honest limit:** a post-hoc split, best-of-many (bar 3.2-3.8), a third of its cost as a 5-minute trade, and absent October-December 2026. The test worth running is the "who", not the 5-minute trade.

### B3. A group fund's shock as a direction-free "this group is in play" tag (registry row KH-15)
- **What:** for 8-10 theme funds with liquid members (for example semiconductors, biotech, gold miners, energy, regional banks, solar, China internet, bitcoin), does a 3-sigma one-minute move in the fund after 09:50 raise the chance that its member stocks are among the 50 biggest movers of the next 90 minutes, over (a) random minutes of the same session and (b) what each member's own move so far already says? Who only, no direction, no trade; recall of the 50, precision vs base.
- **Evidence line:** bitcoin shocks flagged 94 of 255 catalogue moves in the 18 crypto stocks on DEV against 65.6 expected from random minutes of the same sessions (p < 0.001) and 51 of 97 on the holdout against 28.8 (p 0.0005); a shock in the opposite direction flagged as many (91 and 46) (`SKEPTIC_STATS.md` F7; catalogue INFRA at 57.7% overlap, so information only).
- **Honest limit:** one group covers under 2% of the day's 50 movers (0.7-0.9 moves a session); most of the flag is "a move is already under way". It only widens a watch-list for setups that bring their own direction.

### B4. How much of the day's big down-moves can a short seller take? (registry row KH-16)
- **What:** rebuild the short-sale restriction (a name 10% under its prior close, that day and the next) by minute on the down-move catalogue and on the research short screens: what share of the catalogue's 25 daily down-moves, and of their size, happens after the restriction trips; how many also fail easy-to-borrow; and how the restricted names behave afterwards (stall or continue) against equal-size falls just above the line. Measurement first; no setup.
- **Evidence line:** 20.8% of P0's and 20.6% of cell 7's "easy-to-borrow" short rows on the holdout (13-15.5% on DEV) sat under the restriction; those were the worst rows (P0 restricted rows −0.068R before costs, n 630 / 46 sessions) (`SKEPTIC_COSTS.md` F3). MCF's setup code already skips this case; research screens and capture counts do not.
- **Honest limit:** the restriction is rebuilt from regular-session bars (approximate); it may simply confirm that the biggest down-moves are the least takeable.

### B5. Do not re-cut the spent holdout
- Sessions 2026-06-01..2026-12-23 were scored once on three frozen cells; the skeptics then added about 800 robustness rows across both blocks. Every lead above was found post-hoc. Any follow-up uses sessions from 2026-12-28 onward.

---

## C. Measurement lessons proposed for the shared memory (added to `KNOWLEDGE.md` as dated lines)

1. **"After LR8" on bar prints leaves out the spread;** LR8-strict is too low above about $50. Evidence: `SKEPTIC_COSTS.md` F1.
2. **Split every cross-asset shock by whether SPY jumped in the same minute.** Half of the bitcoin shocks did, and all of the one repeating effect sat there. Evidence: `SKEPTIC_STATS.md` F2, `SKEPTIC_LEAK.md` F2.
3. **A placebo condition needs its own power figure.** Subtracting placebo minutes from neighbouring sessions left 19-46% power; quiet minutes of the same session are the sharper control. Evidence: `SKEPTIC_STATS.md` F3.
4. **Price event entries at the next bar's open, never at the event bar's close:** a 1x copy of the trigger shows a fake +0.6 to +0.75 bp "lead" at the close (day t about +4). Evidence: `SKEPTIC_LEAK.md` F4.
5. **Short rows in a bar study: drop names under the short-sale restriction.** Evidence: `SKEPTIC_COSTS.md` F3.
6. **Count statistic rows, not kinds of cut.** 190 "configurations" were 2,095 DEV and 308 holdout statistic rows. Evidence: `SKEPTIC_STATS.md` F4.
7. **Data:** Alpaca's BTC/USD venue is too thin to be a trigger; IBIT is a clean bitcoin clock. Dollar volume summed from 1-minute bars is 0.79 of the daily figure. Evidence: `DISPATCH.md` part 2 (c), `BUILD.md` section 7, `SKEPTIC_LEAK.md` section 3.

---

## D. Flags for the owners of other files (no file outside this folder was changed for these, except the two memory files named in the task)

1. **Guild SC2 (research/guild/1109, 2026-11-09) was missing from REGISTRY and KNOWLEDGE:** IBIT 15-minute shock → 9 crypto stocks, held 30 / 60 minutes, 0 of 12 configurations passed. The KH-03 registry row's why-new note ("the equity leg is untested") was wrong by about half; it is corrected in the row, and the new KNOWLEDGE line names SC2.
2. **KH-02 (research/kestrel/runs/2026-12-28-KH-midsession-news) used the same two cost lines on bar prints.** Its verdict cannot change (the excess was zero before any cost), but its "after LR8" figures are kinder than a Live record would be. Not edited.
3. **For the next Kestrel run:** write holdout outcome tables only at the holdout step (here they sat on disk 37 minutes before the freeze; no sign they were read, but it cannot be proven), and keep any pre-registration scouting off the holdout dates even for the trigger series itself.
4. **`KNOWLEDGE.md` open question 4** ("do catalysts that arrive DURING the session give direction?") now has a second no: headlines (KH-02) and crypto shocks (KH-03). KH-07 (SEC filings) is still open.
