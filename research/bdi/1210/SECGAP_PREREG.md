# SECGAP-1210 — pre-registration (BDI 2026-12-10, written before any 2-year outcome was read)

Educational only — not financial advice.

One pre-registered test, one configuration (no threshold / geometry search): **SECGAP-REJECT-SHORT** (new tested idea,
CAPTURE: sector moves + gap-down days; short side in easy-to-borrow names only, C3-MECH). It is also tonight's swing-autopsy
backtest slot (the autopsy's recurring type is merged into an existing hypothesis, so no separate lead backtest is run).

**Source:** session 2026-12-10 (SPY gap −0.94% vs the prior close, high +1.06% vs the open at 09:41, then a one-way slide to
about −2% at the close; 1-min SIP). Move Hunt (research/bdi/1210/mh_top.csv): capture 1 of 50. Among the 25 biggest short moves,
a cluster of the same group decided 09:35–10:00 and bottomed 10:59–11:27 — life insurers / financials RGA, PRU, MET, MFC, EQH,
CRBG, LPLA (1.2–1.8 ATR) — and energy CHRD, PR, SU, APA (1.1–1.4 ATR): names that gapped down with peers, bounced at the
open (fromOpen +0.2..+1.6% at the decision) and then fell with their group. No live setup was short any of them inside the move
(4 were wrong side only). One day, hindsight: it only nominates the rule.

**Prior results in the lineage (flagged, not repeated):** MOVEHUNT_1209 SECTOR family — SX1 sector-surge leader short (REFUTED),
SX2 sector catch-up laggard short (REFUTED, "no selection"), SX4 lone mover in a quiet sector short (REFUTED; V2.5 tracked
forward). Gap fades at the open fail (W6 P1, mh-1104/1105, LV3, BEG-04) — this is not a fade: it trades WITH the gap after the
opening bounce has failed. Live cousin: RW7-gapdn-bounce-early-short-FD (gap-down bounce short, no sector condition) — overlap is
reported, not used. Lineage N = 4 (SX1, SX2, SX4, this) -> BAR90 t bar = 0.9 x max(1.5, sqrt(2 ln 4)) = **1.50**.

**Mechanism:** when several names of one sector gap down together relative to the market, the overnight news is sector-wide
(re-pricing of the group); the opening bounce is liquidity (short covering / dip buying), and once it fails back below the open
the group's institutional selling resumes. A lone relative gap-down is idiosyncratic and mean-reverts more often. Falsified if
the cluster short is no better than the same trigger in a lone gap-down (class B), or is only a beta bet (negative on SPY
up-close sessions).

**Frozen rule:**
- 2-year lab frames (research/history2y/data/frames, 5-min bars, tod 950..1500, `context=True`), months via `lib.months()`;
  the locked block 2024-11-01..2025-02-28 is never read (asserted); sessions >= 2026-12-10 excluded.
- Sector map (point-in-time, monthly; method of research/bdi/1130/l20_bt.py): daily closes from `lib.daily()` (locked block
  excluded); for each month, residual returns (ret − beta x SPY) over the 60 sessions before the month's first day; a symbol maps
  to the ETF in [XLK XLF XLE XLI XLV XLY XLP XLU XLB XLRE XLC XBI KRE SMH IGV GDX] whose residual best correlates with its own,
  only if corr >= 0.30; months with < 40 sessions in the window have no map.
- Relative gap rg = gap − SPY's gap (same date, from the frames, %).
- Universe (tradable): adv20 >= $95M, close >= $5, pclass == "stock_etf" (research/owner1120/inverse/shadow.py), not one of the
  map ETFs or SPY / QQQ / IWM, etb_ok in research/movehunt_1209/short-etb/etb_universe.csv (not point-in-time; caveat kept), not
  within +-4 trading days of an earnings report (research/bdi/earnings/data/earnings_yf.parquet, pack definition), mapped.
- Peers of a stock on a date = OTHER mapped symbols with the same ETF, adv20 >= $95M, pclass "stock_etf", rg <= −0.75
  (earnings names count as peers; they are not traded).
- Stock trigger: rg <= −0.75 AND fromOpen at tod 950 >= +0.30 (opening bounce still above the open at 09:50) AND the FIRST bar
  with tod in [955, 1100] and fromOpen <= −0.10 (bounce failed back below the open). Entry = that bar's close, short.
- **Class A (cluster)** = trigger AND peers >= 3. **Class B (control, lone)** = trigger AND peers == 0.
- One trade per symbol-day per class, `mcf.research.gates.lab_trades`, geometry t1s1, production + TOD costs (LR8 basis).
- Splits: TRAIN <= 2025-12-31, VALID 2026-01-01..2026-10-05, LATE > 2026-10-05.

**Pass bar (BAR90, RESEARCH_RULES 22, lineage N 4):** class A n >= 100 on >= 30 sessions and avg R after costs > 0; day-clustered
t >= 1.50; positive months >= 54%; avg R w/o best day > 0; best-day share < 50%; avg R > 0 on SPY up-close AND down-close
sessions; TRAIN and VALID avg R > 0; A minus B avg R > 0 in TRAIN and in VALID. Reported, not gates: avg R w/o top-2 days, LATE,
overlap with RW7-style triggers (= class A + B + peers 1-2), per-sector split.
A pass = an arena suggestion (new setup; testing-admission rule; ETB-only shorts); a near-miss = arena suggestion only; nothing
changes live. Configs 1. Forward: if it passes or near-misses, a journal-only forward tally from the next session.
