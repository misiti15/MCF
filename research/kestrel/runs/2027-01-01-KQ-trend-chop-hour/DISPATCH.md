Educational only — not financial advice

# KQ-18 DISPATCH — trend-or-chop hour (direction-free). Run 2027-01-01-16 KQ. Research only.

## Verdict first

1. **NOT_DUP. PROCEED.** About 15-20% of the question is covered by prior work, well under half.
2. Nobody has scored a forecast of the next hour's efficiency (|close − open| ÷ (high − low)) for single stocks.
   Every prior use of efficiency ratio / Choppiness / Hurst / variance ratio was a current-bar entry condition
   scored in trade R, or an index day-type call scored on direction.
3. **Not a rule-26 guardrail as registered.** It is a per stock-hour shape forecast and proposes nothing. The line
   is stated in Part 3. Any USE of the forecast as an on/off switch, gate or sizing dial is rule 26 ask-first.
4. Honest prior from the neighbours: the clock, the stock's own usual shape for that hour and the bar-count /
   tick-size artefact will take most of any lift. A clean "no lift beyond clock and base rate" is a valid result.

## Part 1 — What was searched (2027-01-01, read-only)

| place | words | hits on the mechanism |
|---|---|---|
| `research/kestrel/REGISTRY.md` (344 lines) | efficiency ratio, choppiness, trend day, chop, Hurst, variance ratio, fractal, net move, range share, Rogers-Satchell, Parkinson, path shape, autocorrelation, intraday momentum, persistence, Kaufman | P40 (rule stacks incl. Hurst, done), KQ-01 (range forecast, done), KQ-18 itself, neighbours KQ-15 / KQ-17 / KQ-24 (range size, not shape). 0 rows with next-hour efficiency as a target |
| `research/kestrel/KNOWLEDGE.md` (696 lines) | same | KQ-01 estimator lines; steady round 7 line; KQ-05 last-half-hour line; KH-06 "day type known only at the close is selection" |
| `research/explorer/TOPICS.md` (192 rows) | same | 0 direct. Neighbours B79 (afternoon pull-back stretches, open), A15 (day-type coverage, done) |
| `research/explorer/INDICATORS.md` | same | I18 "trend quality: ADX / DI, efficiency ratio (`eff6`)" = **open**, target = next 3-min bar up / down on Hunch's 200 names; I9 slope (claimed) |
| `research/backlog.jsonl` (1,320 rows) | same | 11 related rows, all setups / filters / day gates (listed in Part 2); none is a shape forecast |
| `research/` folder names (213) + NOTES / REPORT / PREREG text, `docs/` | same, plus `eff6`, `eff_ratio` | 46 folders with a word hit; read: steady_1201/round7, bdi/pod1022, bdi/1104, bdi/rdt1030, movehunt_1127, outsider_1222, daytype_1127, breadth_1125, upday_1218, regime_switch, wildcard (via backlog), tod_1216, explorer/ind-slope, kestrel runs KQ-01 / KQ-05 / KH-05 / KH-06 / KH-08 |
| code | `eff6` | `mcf/research/arena/indicators.py` line 346: |C − C[6 bars back]| ÷ path, 5-min bars; used as a Setup Generator layer (`Eff6ge0p55`, `Eff6le0p034` setups) |

## Part 2 — Nearest prior items

| # | item (folder) | one-line result | share of KQ-18 covered |
|---|---|---|---|
| 1 | KQ-01 `research/kestrel/runs/2026-12-27-KQ-vol-forecast` | HOW FAR a stock travels in the next 60 min is forecastable: HAR blend 22.25% lower QLIKE than time-scaled ATR14 (115 holdout sessions, 2-year history bars + Live session bars, t 9.3). Clock alone = 54% of the gain. Parkinson >= Garman-Klass > Rogers-Satchell; 27% of 1-min bars have high = low; builder self-test: under a 2-sd-per-minute drift Parkinson reads 2.43x (1-min) / 8.24x (5-min), Rogers-Satchell 0.92x | ~10%: same panel, clock, population and the denominator (range); the shape target never scored. Supplies the Parkinson-vs-Rogers-Satchell premise |
| 2 | QR1 / QR2 `research/bdi/1104` (backlog `qr1-1104-opening-range-trend-day-flag`, parked) | SPY only, one call at 10:00: a WIDE opening half hour flags a trend day (quiet-close share 40 / 40 / 41 / 24 / 20% by opening-range fifth), a narrow one does not flag a quiet day; 0 of 3 flags passed (+17.6 points train, +5.5 valid); trade form −0.059R, t 0.40 | ~5%: index, whole day, one decision time; but the closest sign that "big range so far" carries shape information |
| 3 | Move Hunt `research/movehunt_1127/REPORT.md` | K6 logit for who is a top mover at 09:50: first-20-min net move coefficient −0.22 next to range +0.44 ("a big range that closes back near the open is the best tell") | ~5%: past efficiency used as a feature, at 09:50 only, target = move size not shape |
| 4 | Efficiency / Choppiness / Hurst as entry conditions: `research/steady_1201/round7` (+ `steady_1201/rules`, P40), `research/bdi/pod1022`, GEN `eff6` setups | Round 7 "everything stack" (64 indicators incl. Choppiness, Hurst, autocorrelation): 0 of 5, −0.025 to −0.058R after costs. pod1022 variance-ratio chop fades: −0.30 to −0.37R, fail | ~0-5%: current-bar condition, scored in trade R, never the shape as a target |
| 5 | Explorer I18 (open) and I9 `research/explorer/ind-slope` (claimed) | I18 not run. I9 prereg warns every slope contains the last bar (last bar alone +0.0624%, t 9.2) | 0%: target is next 3-min bar direction, 200 names. Boundary: KQ-18 must not score direction, so I18 stays free |
| 6 | Index day-type / direction calls: `research/daytype_1127`, `breadth_1125`, `upday_1218`, `compass2_1216`, `regime_switch`, backlog `bdi1016-dayclass-direction-gate` | All fail as gates or trades: daytype 0 of 24 (gross tilt +0.03R, below cost); breadth 0 of 12; up-morning mostly head start; switches 0 of 74; day-class gate 0 of the pooled book (84 configs) | 0% of the mechanism (direction, index, gate). Defines the guardrail edge |
| 7 | Intraday momentum (first half hour → last): `research/wildcard_1127` (backlog `intraday-momentum-paper`), `beginner_1120` BEG-05, KQ-05 `research/kestrel/runs/2026-12-30-KQ-dealer-gamma` | 0 of 24 (−0.145 / −0.183R); BEG-05 −0.13R; SPY's last half hour leans AGAINST the day's move by 2.7-3.3 bp (day t −2.3 to −2.6) | 0%: signed, index, fixed late window. Hint: no persistence of sign at the index level |
| 8 | Trend-vs-revert persistence: `research/outsider_1222/REPORT.md` (market map) and `research/bdi/scout_1230` (STRESSCONT1) | By-symbol variance ratio correlated −0.17 between periods (159 names, descriptive): "a trending name" does not persist across years. Large-cap 15-min continuation under stress: 0 of 4, best-day share 98% | ~3%: says a per-symbol shape constant is weak; not a within-day forecast |

Sum of overlap: about 15-20%. Same population (all ~3,000 stocks) AND same horizon (next 60 min) AND same mechanism
(shape as the target) occur together in no prior item. KQ-01 has the first two, not the third.

## Part 3 — Rule 26 (guardrails): where the line is

- Rule 26 lists "day-type on/off switches", "gates on proven setups", "live per-setup filters from short samples",
  "sizing tilts". Prior results: regime switches 0 of 74 (`research/regime_switch`), day-class gate 0 of 12 pooled
  (bdi1016), 0 of 31 day-type rules on Graveyard setups (Explorer B10, skipped under rule 26).
- **Inside the line (this study):** a forecast of a number per stock-hour, scored on bars against the base rate and
  the clock. No trade, no R, no setup named, no day label, nothing switched.
- **Outside the line (not to be done or proposed here):** labelling sessions "trend day" / "chop day"; scoring any
  setup's R by the forecast; suggesting breakout setups run on forecast-trend hours and fades on forecast-chop hours;
  a sizing or stop dial from the forecast. If the result is positive, the write-up may say the forecast exists and
  how big it is. Any use goes to the owner as a question first (rule 26), with the 0 of 74 / 0 of 84 / 0 of 31 record.
- PROT-27 (stop sizing) is not touched: no stop, ATR or sizing read-out in this study.

## Part 4 — What the prereg must respect or build on

1. **Holdout status.** KQ-01's holdout 2026-07-09..12-23 (115 sessions) was SPENT on range forecasts, and KQ-17 /
   KQ-24 / KH runs have read the same sessions for other targets. It was not scored on efficiency. Say so; a
   holdout there is "unused for this target, bars seen by the builder". Sessions from 2026-12-28 are reserved for
   the frozen re-scores KQ-15 / KQ-17: do not spend them.
2. **Clock first.** In KQ-01 the clock was 54% of the gain and the own-hour profile 12%. The baseline here must be
   base rate + decision time + the stock's own usual efficiency for that hour, not the raw base rate.
3. **Bar and tick artefacts.** 27% of 1-min bars have high = low. Efficiency of a thin or low-priced name is
   mechanically lumpy (range of a few ticks gives 0, 0.5 or 1). Put liquidity / price / bar count in the baseline,
   report by liquidity third, and fix a minimum range in ticks and a minimum bar count before scoring.
4. **Use 5-min bars for the estimators.** 5-min beat every 1-min version in KQ-01; every 1-min Rogers-Satchell
   lost to ATR14. The Parkinson − Rogers-Satchell gap is the drift read (self-test 2.43x vs 0.92x under drift),
   but the self-test missed its band by a hair (0.9399 vs 0.94): re-run it.
5. **Range size is forecastable, so control for it.** Efficiency = net ÷ range. A feature that only forecasts the
   range (HAR, ATR, opening range) can move the ratio. Score lift beyond the KQ-01 range forecast too, or show the
   numerator and denominator separately.
6. **Market-wide share.** A third to half of Parkinson's gain in KQ-01 was the whole market's level that day.
   Report how much of any lift is one market-wide number per session (one number per session = ~300 observations).
7. **No direction, no last-bar leak.** Features end strictly before the decision minute; target starts at it.
   Unsigned only (I9: the last bar alone predicts the next; I18 owns direction on Hunch's bars).
8. **No close-known day types.** KH-06: splitting by a day type known only at the close is selection. Any session
   split uses 09:50-known facts.
9. **Inference.** Day-clustered t on one number per session; best-day share, w/o best day, w/o top 2 days; per-session
   rates are serially correlated (lag-1 0.37 in KH-04), so carry or block the sessions; count every holdout row
   printed; one scoring script; a positive on a weak baseline needs a stronger learner to agree (KH-04).
10. **Priors to state.** QR1: wide open → trend day on SPY (descriptive only, failed its bar). Move Hunt: big range +
    small net move at 09:50 → big mover later. Outsider map: per-symbol trend-vs-revert does not persist (−0.17).
    KQ-05: the index's late move leans against the day. Expect small effects.
11. Locked block 2024-11-01..2025-02-28 never read (drop and assert). Data = KQ-01's bar packs (GET only).
    Label every number "2-year history bars" or "Live session bars". Count every configuration.

Files read are listed in Part 1. Nothing outside this run folder was written.
