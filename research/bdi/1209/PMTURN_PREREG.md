# PMTURN-1209 — pre-registration (BDI 2026-12-09, written before any 2-year number was looked at)

Educational only — not financial advice.

One pre-registered test, one configuration (no threshold / geometry search): **PMTURN-LAGGARD-LONG** (new tested idea,
CAPTURE, long side). It is also tonight's swing-autopsy backtest (the candidates' give-back legs were the same afternoon turn).

**Source:** session 2026-12-09 (SPY +0.56% at 09:50 vs its open, high +0.71% 10:09, low −0.94% at 15:21, +0.15% at 15:55;
1-min SIP). Move Hunt (research/bdi/1209/mh_top.csv): 14 of the 25 biggest long moves decided 14:25–14:55 and peaked
15:47–15:54, in names already down 0.7–3.8% from their open (gold complex GLD / IAU / GLDM / SGOL / IAUM / PHYS / GDXJ / GDXU /
AGI, utilities AEP / CNP, DHI, QXO, SBAC, COMP); live caught 4 (Testing H CWT05-flush on GLD / IAU / GLDM +1.22R, GDXJ −0.70R).
Swing autopsy: the short-only candidates group fell from +6.14R (14:17) to +1.42R in two legs that were mostly market (SPY's
14:35 bounce and the 15:21 low → close rip). One day, hindsight: it only nominates the rule.

**Prior results in the lineage (flagged, not repeated):** wi-eod-reversal (backlog, parked: end-of-day reversal of intraday
losers); swing1118-L15 (15:30 cover of short losers <= −2%: backtest FAIL 11-18); swing1130-L20 (losing-sector 15:00 short cover:
FAIL 11-30, sector-specific, GDX −106.6R); bdi-1208-idxlow-dip-long (long at SPY's late-morning flush low: FAIL 12-08, pure
beta). Lineage N = 5 (these 4 + this) -> BAR90 t bar = 0.9 x max(1.5, sqrt(2 ln 5)) = **1.61**. The difference here: the index
low must already be IN and TURNED (SPY >= 0.20% off a fresh afternoon low), and the entry is a long in the day's laggards, not a
short exit and not an entry at the low. Not a day-type switch on any live setup: a per-bar index state for a NEW setup, research
only (mechanism tag per C3-MECH).

**Mechanism:** after an afternoon index flush to a fresh low well below the 09:50 level, the turn off that low triggers short
covering and end-of-day rebalancing that lifts the day's laggards most (they carry the most intraday short interest).
Falsified if the long is only a beta bet (negative on down-close sessions) or is no better than the same laggard long when the
index is not in a turn.

**Frozen rule:**
- 2-year lab frames (research/history2y/data/frames, 5-min bars, `context=True` for spy_fo), open months via `lib.months()`;
  the locked block 2024-11-01..2025-02-28 is never read (asserted); sessions >= 2026-12-09 excluded (discovery day).
- Universe: adv20 >= $95M, atr_d > 0, not SPY/QQQ/IWM.
- SPY state per (date, tod): a950 = spy_fo at tod 950; runmin = running min of spy_fo over tod 950..tod; lowtod = tod at which
  runmin was last set. **T (afternoon turn)** = tod in [1430, 1515] AND lowtod >= 1400 AND runmin <= a950 − 0.40 AND
  runmin + 0.20 <= spy_fo <= runmin + 0.50. **N (no turn)** = tod in [1430, 1515] AND NOT T.
- Stock trigger: tod in [1430, 1515], fromOpen <= −1.50, fromOpen − spy_fo <= −1.00 (laggard vs SPY), dist_lod_atr <= 0.50.
- Class A = trigger AND T, long; control = trigger AND N, long. One trade per symbol-day per class (first qualifying bar),
  `mcf.research.gates.lab_trades`, t1s1, production + TOD costs.
- Splits: TRAIN <= 2025-12-31, VALID 2026-01-01..2026-10-05, LATE > 2026-10-05.

**Pass bar (BAR90, RESEARCH_RULES 22, lineage N 5):** n >= 100 and avg R after costs > 0; day-clustered t >= 1.61; positive
months >= 54%; avg R w/o best day > 0; best-day share < 50%; avg R > 0 on SPY up-close AND down-close sessions; TRAIN and VALID
avg R > 0; A minus control avg R > 0 in TRAIN and in VALID. Avg R w/o top-2 days and day t reported. A pass = an arena
suggestion (new setup; testing-admission rule applies); a near-miss = arena suggestion only; nothing changes live. Configs 1.
