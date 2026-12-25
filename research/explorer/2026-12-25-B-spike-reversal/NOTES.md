Educational only — not financial advice

# B11 — when SPY or QQQ spikes in the morning, does it reverse? (Explorer-B, 2026-12-25) — verdict: **FAIL**

**Short answer: on average, no, and it does not keep going either. After a sharp morning move the index is about as likely to add half the move as to give half back.**

- **Average give-back to 15:55: +2.8 bp before costs** on 598 days (100 bp = 1%; day t 0.73). The round trip costs 2.2 bp, or 5.2 if stopped.
- **0 of 24 setups pass.** The two picked on 2016-2020 lost −0.093R and −0.229R a trade-day on 2021-2024.
- **Really big shocks stay an open question.** There are too few of them.

![After a sharp morning move](charts/spike_paths.png)

Spike = a 15-minute move, started at 09:50 or later and done by 12:00, at least 3 times the usual size for that time of day. This is an ordinary sharp move: about 1 session in 4 or 5, typically 0.4%.
Source unless labelled: **10-year index bars** (SPY and QQQ, 5-minute, 2016-01..2024-10). Later sessions contain the two mornings that raised the question, so they are shown apart and decide nothing. The locked block was never read.

## 1. The four tests (none passes; all corrected p-values 1.00)
| Question | Result | days | day t |
|---|---|---|---|
| Do spikes reverse? | +2.8 bp (95% range −4.7 to +10.3), w/o best day +2.0, best day 27% | 598 | 0.73 |
| Do *up* spikes reverse, market drift removed? | +1.6 bp (−10.9 to +14.1), w/o best day 0.0, best day 97% | 251 | 0.26 |
| Do more stretched spikes reverse more? | no link (correlation 0.013; mostly spikes of 2.5x to 4x) | 912 | – |
| Do they reverse more in shaky markets? | +8.3 bp more than in calm ones (−10.9 to +27.4) | 539 | 0.85 |

- **By period:** +9.5 bp in 2016-2020 (t 1.76), −5.6 in 2021-2024 (t −1.08), −11.3 in 2025-2026 (t −1.33; −10.1 without the two mornings). The switch in sign fits luck.
- **What came first:** half given back 48.4%, half added 51.1%. On ordinary days it is 45.9% each way.
- **What this rules out:** an average fade above about 10 bp, or an average follow above about 5 bp, before costs. A smaller edge could be missed. The up-spike and shaky-market tests are weaker.

## 2. The setups
Source: Backtester on 10-year index bars, LR8 costs in, 1R = the size of the spike, one value per day. The picks were pushed (0b42ad65) before any 2021-2024 setup result was computed.

| | 2016-2020 (choose) | 2021-2024 (check) | check w/o best day | both periods | both w/o best day |
|---|---|---|---|---|---|
| A: fade after a third is given back, 1R target | +0.013R (t 0.20) | **−0.093R** (170 days, t −1.33) | −0.100R | −0.034R (t −0.72) | −0.037R |
| B: fade a 4x spike at once, hold to 15:55 | +0.009R (t 0.08) | **−0.229R** (100 days, t −2.17) | −0.267R | −0.087R (t −1.06) | −0.113R |

- Best-day share has no meaning here because the check and combined totals are negative.
- Only 3 of 24 were positive in 2016-2020. Pure luck would usually give a better best pick than t 0.20.
- **It is not a cost problem.** Before costs A made +0.044R (t 0.97) and B −0.002R. Costs were 0.08 to 0.09R.
- All 12 "follow the spike" setups lost in 2016-2020, so B's loss is no case for the opposite trade.

## 3. The two mornings that raised the question
- **2025-04-07 is a one-off.** The jump (4.0% in SPY in 15 minutes) is the largest of about 2,660 sessions. The rule fired at 10:05, before most of the jump.
  Timing was everything: a SPY short held to 15:55 lost 153 bp from 10:00 and made 219 bp from 10:20 (before costs).
- **2026-04-02 is ordinary.** Its jump ranks 59th and its reversal is mid-table.
- **For B1:** its FAIL stands, and the index offers no average reversal to lean on. One wording there is too broad: two of its shorts (166 and 128) entered from 14:00 on 2025-04-07, not in the morning spike.

## 4. Big shocks: open, not a lead
- Spikes of 6x: +45 bp given back (46 days, t 2.17). It was +73 bp on 31 days in 2016-2020 and −15 bp on 15 days after.
- Moves of 1% or more: +37 bp (80 days, t 1.75), +57 then +11.
- They are 2 of 30 wider views, and luck across the views explains them (p 0.47).

## 5. Live (description only): no signal
14 SPY spike days since 2026-10-06, all testing accounts, no Graveyard, LR8 R, trades opened within 2 hours after the spike:

| | trades | day average | day t | w/o best day | usual level | gap |
|---|---|---|---|---|---|---|
| with the spike | 1,935 | +0.084R | 0.8 | +0.028R | −0.111R | +0.195R (t 1.9) |
| against the spike | 2,278 | −0.245R | −2.2 | −0.300R | −0.113R | −0.132R (t −1.2) |

- One day (11-25) made +121.8R of a +19.9R total on the "with" side. The 15 QQQ spike days show nothing.
- The gap mostly follows what SPY itself did on those few days. It supports no filter or switch (rule 26).
- Rule changes inside the window: LR8 costs 11-12 (applied to all rows), burst brake 11-23, ARENA 12-02. Only 1 spike day falls after 12-02.

## Counting, checks and limits
- **Configs:** 81 planned (77 in PREREG plus 4 Live cuts). About 290 post hoc looks, mostly skeptics re-running the same numbers; none may be used as a finding.
- **Checks:** a separate rebuild matched 448 of 448 numbers once four definition differences were aligned. All 1,069 finalist trades were re-walked from the raw bars with no mismatch. No bad price sits on a trigger or entry bar. The referee rebuilt the Live gaps separately.
- **Bug fixed before scoring:** 21 half days had passed as full sessions; they are now removed.
- **Data pull:** the bars were pulled about 09:55 to 10:20 ET, inside the restricted window, on a market holiday: 2 symbols, about 440 requests, under 40 a minute. An earlier attempt timed out after 10 minutes and saved nothing.
- **Process:** the four tests, including 2021-2024 values, were written by another agent seconds before the setup picks. The picks follow a fixed rule that uses 2016-2020 setup results only.
- **Not tested:** entry exactly one minute late (5-minute bars only). One 5-minute bar late gives the same answer.
- B9 was marked a duplicate, and B10 was held because it is a day-type switch (rule 26).

Files: PREREG.md, PROPOSALS.md, code/ (fetch, lib, counts, t1-t4 = analysts, sk1-sk3 = skeptics, ref = referee), results/, charts/.

## Handoff to the coordinating session (the message could not be delivered from this run)
- B11 is done: FAIL. No owner decisions, no testing-admission candidates, no setup changes.
- PROPOSALS.md has one wording fix for B1, a note that B10 needs the owner's yes, and one record-only backlog line.
- New topics B39-B43 are in TOPICS.md. Commits: PREREG 169ddd51, frozen picks 0b42ad65, results 0dae0acc.
