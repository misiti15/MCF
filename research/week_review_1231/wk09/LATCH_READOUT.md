Educational only — not financial advice.

# WK-09 item 4 — the −2R per-setup stop, 20-session readout (HALT-SCALE-1202, 12-03..12-31)

Report only. No stop, cap or tail-guard code changes (PROT-21; rule 26 caps; LATCH-CLOSE refused 11-21). Attached to
the open PILE-SHADOW card (`research/week_review_1231/cards/WK-09-pile-shadow.json`). Script: `latch_readout.py`.

Rules inside the window: ARENA / U2 from 12-02 (−2R per-setup stop in every account), HALT-SCALE-1202 from 12-03 (the
stop also counts open R: reason "(open)"), ROT-B8 / ACCEL-K12 / GY-MOVE-1228 from 12-28, seat fills 12-28..12-30.
Scope: every account except the Graveyard (Graveyard on one line below). 20 sessions (12-24 half day).

## A. What the stop blocked — What-if (journal run 2, engine R; NOT Live)

"Effect" = minus the what-if R of the signals the stop skipped: **plus = the stop saved R**, minus = it cost R.
Corrected what-if (first signal per account-name-day, 0.05R haircut per blocked lot; `mcf.report.c3score`).

| | blocked | effect R | w/o best day | w/o top 2 days | day t | days saved / cost | one-day caveat |
|---|---|---|---|---|---|---|---|
| All non-Graveyard | 3,909 | **+128.5** | **−58.3** | −166.7 | +0.44 | 13 / 7 | 1 day: best day 12-09 = +186.8R of +128.5R |
| closed-R rule only | 831 | +37.1 | −5.8 | −36.0 | +0.36 | | 1 day: best day 12-31 = +42.9R of +37.1R |
| "(open)" rule (HALT-SCALE) | 3,078 | +91.4 | −91.7 | −157.1 | +0.35 | | 1 day: best day 12-09 = +183.1R of +91.4R |
| longs | 1,299 | +238.1 | +44.6 | −30.3 | +1.03 | | 1 day: best day 12-09 = +193.4R of +238.1R |
| shorts | 2,610 | −109.6 | −208.9 | −280.2 | -0.45 | | 1 day: best day 12-31 = +99.3R of -109.6R |
| Graveyard (separate) | 900 | +78.1 | −17.8 | −53.3 | +0.66 | | 1 day: best day 12-17 = +95.9R of +78.1R |

- **Read: a coin flip, carried by one day.** +128.5R over 20 sessions is all 12-09 (+186.8R, one
  setup: GEN-261029-01-…-WB1 in Testing B, +200.7R); without it the effect is −58.3R (the stop cost R). Day t +0.44.
- **The sign depends on the haircut.** Raw what-if of every blocked signal (4,870): +48.8R
  (the blocked signals made money, so raw the stop cost 48.8R). The 0.05R haircut on 3,909 lots
  is worth about 195R and turns it to +128.5R. Either way it is inside the noise.
- The week review quoted −96.7R blocked / +83.8R w/o the most-saved day / day t −0.34 (same sign convention reversed:
  blocked what-if R). This run: −128.5R / +58.3R / 0.44; 12-31 agrees exactly (−108.4R blocked). Same conclusion.
- Not modelled: slots freed, later signals, the stop's effect on the −20R halt. No Live lot is changed by any of this.

### Per setup (Remedies format) — 77 setups had signals blocked

**34 better (+563.7R) / 29 worse (−433.8R) / 14 flat (within ±0.5R).**
Of the 34 better, only 14 are still better without their own best day.
No setup reaches day t ≥ 2 or ≤ −2 (best +1.67, worst −1.56). Families: 6 better (+250.3R) /
5 worse (−121.6R) of 15.

Ten most helped:

| setup | account | side | blocked | days fired | effect R | w/o best day | day t | read | one-day caveat |
|---|---|---|---|---|---|---|---|---|---|
| GEN-261029-01-ORBfai…-QQQgt0p3-hold-long-WB1 | explore1 | long | 230 | 2 | +208.6 | +7.8 | +1.04 | better | 1 day: best day 12-09 = +200.7R of +208.6R |
| RW7-gapdn-bounce-early-short-FD | testingf | short | 660 | 15 | +97.2 | +54.8 | +1.62 | better | best day 12-03 = 44% of the saving |
| CWT14-failbrk-pdl-p10-lowvol-long-WB3 | primary | long | 133 | 3 | +77.3 | +6.6 | +1.09 | better | 1 day: best day 12-10 = +70.7R of +77.3R |
| MF3-open-flowsell-rsi5hi | livelab | short | 48 | 3 | +32.6 | +5.1 | +1.11 | better | 1 day: best day 12-17 = +27.4R of +32.6R |
| GEN-261125-05-RSI2ge…AM-SPYgt0p5-holdtr-long | gen | long | 20 | 1 | +16.0 | +0.0 | +1.00 | better | 1 day: best day 12-11 = +16.0R of +16.0R |
| L3-gap-slope-fromopen-FD | primary | short | 116 | 8 | +14.9 | −12.4 | +0.51 | better | 1 day: best day 12-18 = +27.3R of +14.9R |
| GEN-261027-10-FlowSh…-BRopgt0p65-holdtr-long | testingd | long | 24 | 4 | +9.8 | +4.9 | +1.67 | better | best day 12-03 = 50% of the saving |
| GEN-261220-02-BBpctl…-AM-BRvwlt0p3-hold-long | testingd | long | 12 | 1 | +9.4 | +0.0 | +1.00 | better | 1 day: best day 12-31 = +9.4R of +9.4R |
| GEN-261022-05-MACDhg…lt0p35-holdtr-short-WB2 | livelab | short | 14 | 1 | +8.1 | +0.0 | +1.00 | better | 1 day: best day 12-31 = +8.1R of +8.1R |
| GEN-261125-04-Ret15m…UNCH-QQQgt0p3-hold-long | gen | long | 67 | 3 | +8.0 | −2.6 | +0.73 | better | 1 day: best day 12-03 = +10.7R of +8.0R |

Ten most hurt:

| setup | account | side | blocked | days fired | effect R | w/o best day | day t | read | one-day caveat |
|---|---|---|---|---|---|---|---|---|---|
| GEN-261026-07-Flow3g…-BRvwlt0p3-holdtr-short | testing2 | short | 493 | 7 | −109.6 | −149.9 | -0.91 | worse | 1 day: best day 12-31 = +40.3R of -109.6R |
| ULT-05-withgap-cont-long | primary | long | 157 | 2 | −76.9 | −76.9 | -1.15 | worse | no saving day |
| GEN-261205-04-VolRat…-SPYltm0p5-holdtr-short | testinge | short | 231 | 4 | −55.1 | −55.1 | -1.28 | worse | no saving day |
| GEN-261029-06-EMAdCh…TE-QQQltm0p3-t1s1-short | testing | short | 291 | 4 | −45.3 | −73.2 | -0.64 | worse | 1 day: best day 12-31 = +28.0R of -45.3R |
| L3-gap-slope-rsi5hi-FD-WB5 | livelab | short | 79 | 2 | −25.7 | −26.2 | -0.98 | worse | 1 day: best day 12-18 = +0.5R of -25.7R |
| GEN-261205-21-RSI7le…E-BRopgt0p65-t05s1-long | explore1 | long | 122 | 3 | −18.3 | −18.7 | -1.08 | worse | 1 day: best day 12-17 = +0.4R of -18.3R |
| GEN-261205-20-ORBfai…M-BRopgt0p5-holdtr-long | testinge | long | 69 | 2 | −11.8 | −16.2 | -0.70 | worse | 1 day: best day 12-11 = +4.4R of -11.8R |
| GEN-261022-05-MACDhg…BRoplt0p35-holdtr-short | explore1 | short | 107 | 5 | −11.6 | −19.7 | -0.80 | worse | 1 day: best day 12-31 = +8.1R of -11.6R |
| RW5-heat30-flowsell-rsi5pop-gapdn-short-FD | primary | short | 54 | 10 | −10.1 | −11.2 | -1.47 | worse | 1 day: best day 12-11 = +1.1R of -10.1R |
| GEN-261202-03-VWAPxD…NCH-SPYgt0p25-hold-long | gen | long | 45 | 2 | −8.0 | −10.5 | -0.74 | worse | 1 day: best day 12-18 = +2.5R of -8.0R |

Every per-setup line carries its one-day caveat; all 77 lines: `out/latch_per_setup.csv`.

Per family:

| family | setups | blocked | days fired | effect R | w/o best day | day t | one-day caveat |
|---|---|---|---|---|---|---|---|
| RW7 | 2 | 685 | 15 | +99.5 | +57.1 | +1.62 | best day 12-03 = 43% of the saving |
| CWT14 | 2 | 293 | 9 | +76.8 | +6.1 | +1.07 | 1 day: best day 12-10 = +70.7R of +76.8R |
| MF3 | 1 | 48 | 3 | +32.6 | +5.1 | +1.11 | 1 day: best day 12-17 = +27.4R of +32.6R |
| GEN | 46 | 2152 | 19 | +25.3 | −174.3 | +0.09 | 1 day: best day 12-09 = +199.6R of +25.3R |
| RW3 | 3 | 69 | 7 | +13.1 | −2.8 | +0.78 | 1 day: best day 12-16 = +15.9R of +13.1R |
| RW6 | 2 | 19 | 1 | +3.0 | +0.0 | +1.00 | 1 day: best day 12-18 = +3.0R of +3.0R |
| ST7Q | 1 | 1 | 1 | +0.5 | +0.0 | +1.00 | 1 day: best day 12-07 = +0.5R of +0.5R |
| SR | 1 | 1 | 1 | −0.0 | −0.0 | -1.00 | no saving day |
| CWT09 | 1 | 1 | 1 | −0.1 | −0.1 | -1.00 | no saving day |
| ST7 | 2 | 4 | 1 | −0.5 | −0.5 | -1.00 | no saving day |
| NM | 3 | 20 | 3 | −1.7 | −2.7 | -0.66 | 1 day: best day 12-10 = +1.0R of -1.7R |
| CWT05 | 1 | 15 | 1 | −5.6 | −5.6 | -1.00 | no saving day |
| RW5 | 3 | 89 | 10 | −9.3 | −12.3 | -0.86 | 1 day: best day 12-18 = +3.0R of -9.3R |
| L3 | 6 | 258 | 8 | −23.8 | −51.1 | -0.55 | 1 day: best day 12-18 = +27.3R of -23.8R |
| ULT | 3 | 254 | 6 | −81.2 | −81.8 | -1.22 | 1 day: best day 12-07 = +0.7R of -81.2R |

The one steady line is **RW7** (Testing F): +97.2R saved, +54.8R without its best day, fired on 15 of 20 days, day t
+1.62. That is the stop doing its job on a setup that is on the exit list anyway (WK-01 card), not evidence about
the stop in general. The biggest costs are winners cut short on good days (GEN-261026-07 short −109.6R, ULT-05 long
−76.9R, GEN-261205-04 short −55.1R), each on a handful of days.

## B. What the stop did not prevent — Live (LR8 R after costs, non-Graveyard)

The stop is poll-to-poll and acts on new entries only, so a setup-day can end well past −2R (lots already open, or
several lots entered at one poll).

| | setup-days | R past the line | sessions with any | worst session |
|---|---|---|---|---|
| all setup-days | 1,179 | | | |
| closed below −2R | 228 (19%) | **−846.6R** past −2R | 20 of 20 | 12-31 −122.2R |
| closed below −4R (the PILE-SHADOW line) | 107 | **−535.9R** past −4R | 20 of 20 | 12-31 −91.7R |
| closed below −6R | 65 | −371.7R past −6R | 18 of 20 | 12-10 −74.0R |

- For scale: all non-Graveyard Live lots in the window made −304.3R. The R lost past the −2R line
  (−846.6R) is 2.8× that, it shows up on every one of the 20 sessions (no one-day caveat here: without
  the worst session it is still −724.4R), and it is spread over 115 setups (top 5 = 35%;
  RW7 alone −95.2R on 12 days). Median setup-day below the line carries 8 lots (2 on other days).
- **Caveat (no raw what-if sum as a saving):** this is the size of the tail, not what a guard would save. The same
  piling-up produces the good days (147 setup-days above +2R made +1,069.4R), and a guard that acts only after −4R
  closed + open still lets open lots run. How much of the −535.9R a guard removes, and which setups get worse, is
  exactly what the PILE-SHADOW journal-only log would measure (12-04 pre-check: 12 setups better +70.6R / 7 worse
  −27.3R since ARENA).

## What this says for the PILE-SHADOW card

1. The −2R stop as it is: keep, unchanged. Its blocking is a coin flip in R (day t +0.44) — no case to tighten or
   loosen it, and PROT-21 asks for worst-day evidence over ≥ 30 sessions anyway.
2. The loss is in the tail the stop does not reach: −535.9R past −4R in 20 sessions, every session. That is the
   PILE-SHADOW question, and it can be answered with a record-only log at no cost to any trade.
3. Recommended answer: **PILE-SHADOW yes, journal-only, with the 12-07 condition** (also tag lots opened while the
   setup already holds ≥ 8 open lots), scored once after 15 sessions, per setup better / worse. Any live guard after
   that is a new owner decision (caps: rule 26).

Files: `out/latch_readout.json`, `out/latch_per_setup.csv`, `out/latch_per_family.csv`, `out/live_overshoot_per_setup.csv`.
