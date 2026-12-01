# Options entry — literature notes (short-dated LONG calls, 1-2 and 3-7 day holds)

*Educational only — not financial advice.* Research only; no orders. Written 2026-12-01.

Scope: what published work and reputable practitioner sources say about **entering** short-dated long
options well. No MCF data was scored for this note (0 configurations tried here); it only feeds
pre-registered tests elsewhere in `research/options_1201/`. Sources were read at abstract / summary
level (most full texts are paywalled) — figures below are as quoted in abstracts and summaries.

Evidence strength: **Strong** = several peer-reviewed papers, long samples, replicated.
**Medium** = one solid paper or consistent practitioner evidence. **Weak** = mechanics/rule of thumb.

## Failures / headwinds first

1. **Option buyers overpay on average (variance risk premium).** Implied variance exceeds later
   realized variance on average for indexes and single stocks (Carr & Wu 2009, RFS 22(3)
   https://ideas.repec.org/a/oup/rfinst/v22y2009i3p1311-1341..html). Delta-hedged index calls lose money
   on average, more so when volatility is high (Bakshi & Kapadia 2003, RFS 16(2)
   https://ideas.repec.org/a/oup/rfinst/v16y2003i2p527-566.html). ATM straddles lose ~3%/week (Coval &
   Shumway 2001, JF https://econpapers.repec.org/RePEc:bla:jfinan:v:56:y:2001:i:3:p:983-1009); single-stock
   straddles lose ~2%/week on average (Gao, Xing & Zhang 2018, as summarized at
   https://alphaarchitect.com/straddle-earnings-announcements-and-win/). **Strong.**
   Plain terms: a long call only wins if the stock's *direction* edge beats the volatility you overpay for.
2. **Retail short-dated buyers lose.** Retail favours cheap weekly options (avg quoted spread ~12.6%) and
   loses money on average; buyers of short-term options lose, writers win, before and after costs
   (Bryzgalova, Pavlova & Sikorskaya 2023, JF 78(6)
   https://lbsresearch.london.edu/id/eprint/2827). Retail options trading around earnings loses
   double digits % (de Silva, Smith & So, Review of Finance 2025
   https://www.gsb.stanford.edu/faculty-research/publications/losing-optional-retail-option-trading-expected-announcement).
   **Strong.**
3. **Cheap lottery-like (far OTM, short-dated) options have the worst average returns.** Ex-ante skewness
   is strongly negatively related to option returns; 10-50%/week gaps between low- and high-skew
   portfolios (Boyer & Vorkink 2014, JF 69(4)
   https://ideas.repec.org/a/bla/jfinan/v69y2014i4p1485-1527.html). Call demand pushes up single-stock IV
   (Bollen & Whaley 2004, JF 59(2) https://econpapers.repec.org/RePEc:wly:jfutmk:v:24:y:2004:i:12:p:1165-1194
   record; JF version DOI 10.1111/j.1540-6261.2004.00647.x). **Strong.**
4. **MCF context.** turns_1130 found a ~0.13 ATR drift over 5 days after 2-ATR stretches; an ATM option's
   price already embeds roughly a 1-sigma move (ATM straddle ~= 0.8 x S x IV x sqrt(T)). A 0.13 ATR
   drift is small versus that, so the underlying signal alone will rarely pay for premium + spread;
   the options layer can only *amplify* an underlying edge, not create one.

## What helps at entry (findings)

### A. Strike / delta: prefer ITM-to-ATM over OTM — Strong (for "avoid far OTM"), Medium (for exact delta)
- Coval & Shumway: expected *unhedged* call returns rise with strike (leverage) — but that is the
  mean; the median OTM call expires worthless and skew/lottery premium (Boyer & Vorkink) plus wide %
  spreads eat it. Theta exposure is largest ATM, small deep ITM/OTM (OIC theta page
  https://www.optionseducation.org/advancedconcepts/theta).
- Practical reading: ~0.60-0.75 delta calls give most of the stock move with less of the price being
  time value (less theta, less vega, smaller % spread). Test, don't assume.

### B. DTE vs holding period: buy 2-4x+ the intended hold — Medium (mechanics well documented)
- Time decay is nonlinear and accelerates inside ~30 days, most for ATM (OIC
  https://www.optionseducation.org/advancedconcepts/theta ;
  https://prd-web.optionseducation.org/news/april-office-hours-faqs-options-strategy-time-decay-and-market-mechanics ;
  Schwab https://www.schwab.com/learn/story/theta-decay-options-trading).
- For a 1-2 day hold: ~7-14 DTE minimum (avoid 0-3 DTE). For 3-7 day hold: ~21-45 DTE. Exit
  well before the last week.

### C. Implied vs realized volatility at entry — Strong (cross-section), Weak (IV rank rules)
- Stocks whose implied vol is low relative to their own realized vol have better option returns; long
  high (RV-IV) / short low (RV-IV) earns significant monthly returns (Goyal & Saretto 2009, JFE 94(2)
  https://econpapers.repec.org/RePEc:eee:jfinec:v:94:y:2009:i:2:p:310-326). Delta-hedged returns fall
  with idiosyncratic volatility (Cao & Han 2013, JFE 108(1)
  https://econpapers.repec.org/RePEc:eee:jfinec:v:108:y:2013:i:1:p:231-249). The VRP is larger when vol
  is high (Bakshi & Kapadia).
- IV rank / IV percentile are practitioner tools (definitions: tastytrade
  https://tastytrade.com/learn/platforms-and-tools/research/what-is-iv-rank/ ; Barchart
  https://www.barchart.com/education/iv_rank_vs_iv_percentile ; Schwab
  https://www.schwab.com/learn/story/using-implied-volatility-percentiles). "Buy when IV rank < 30" is a
  rule of thumb, not an academically tested edge. IV/RV ratio is the better-supported version.
- Option momentum: options on names whose options did well keep doing well over 6-36 months (Heston
  et al. 2023, JF 78(6) https://alphaarchitect.com/2022/11/option-momentum/). Long-horizon; weak
  relevance for 1-7 day holds.

### D. Earnings and macro events — Strong
- IV rises into earnings and collapses after (Dubinsky, Johannes, Kaeck & Seeger 2019, RFS 32(2)
  https://ideas.repec.org/a/oup/rfinst/v32y2019i2p646-687..html). A directional call held *through* the
  print pays the event premium; retail loses here (de Silva et al.).
- Nuance: ATM straddles bought ~3 days before and sold at the announcement earned +2.1% to +3.34%
  (Gao, Xing & Zhang 2018, JFQA 53(6)
  https://www.cambridge.org/core/journals/journal-of-financial-and-quantitative-analysis/article/anticipating-uncertainty-straddles-around-earnings-announcements/7B34877AD5E06304BA3C55FBA3219FDD)
  — a vol trade, not a directional long; strongest in small, illiquid names (not our blue chips).
- Macro: options spanning FOMC/CPI/payrolls carry an event premium and higher downside risk (Fed FEDS
  note 2025
  https://www.federalreserve.gov/econres/notes/feds-notes/which-days-matter-for-global-equity-markets-using-options-to-price-events-in-the-global-calendar-20251003.html ;
  Wright, NBER w28306 https://www.nber.org/system/files/working_papers/w28306/w28306.pdf). Equities
  drift up *into* FOMC (Lucca & Moench, pre-FOMC drift) — the stock side may help, the option side
  overcharges. For SPY/QQQ calls: either skip event-spanning holds or test them separately.

### E. Spread / liquidity — Strong
- Quoted option spreads are large in % (retail weeklies ~12.6%); effective spreads for traders who time
  execution are < 40% of conventional measures, but non-timers pay the full half-spread (Muravyev &
  Pearson 2020, RFS 33(11) https://ideas.repec.org/a/oup/rfinst/v33y2020i11p4973-5014..html ;
  summary https://www.cxoadvisory.com/equity-options/timing-option-trades-to-suppress-trading-frictions/).
- Plain terms: use limit orders near mid, only liquid strikes (tight spread, real open interest).
  Backtests must charge at least half the quoted spread each way (conservative: full spread).

### F. Debit call spread vs naked call — Medium (mechanics)
- Selling a higher-strike call cuts net vega and theta (less overpaying for vol, slower decay) in
  exchange for a capped gain (Schwab https://www.schwab.com/learn/story/option-strategy-spotlight-long-call-vs-bull-call-spread ;
  Macroption https://www.macroption.com/bull-call-spread/). Given the VRP and call-demand evidence
  (expensive upside IV on single stocks), a debit spread partly sells back the overpriced part.
  Cost: two spreads to cross.

### G. Day-of-week / overnight — Strong (mispricing exists), Medium (usability)
- Option returns are much lower over non-trading periods, mostly weekends (Jones & Shemesh 2018, JF
  73(2) https://ideas.repec.org/a/bla/jfinan/v73y2018i2p861-900.html).
- Delta-hedged S&P option returns are ~-1%/day overnight and positive intraday (Muravyev & Ni 2020,
  JFE 136(1) https://ideas.repec.org/a/eee/jfinec/v136y2020i1p219-238.html; a later SSE study did not
  find the positive intraday part).
- Plain terms: holding a long call over a weekend/overnight is where buyers pay most; prefer entries
  that avoid carrying over Fri->Mon for short holds, and longer DTE so each night costs less.

## Testable entry filters (to pre-register before any scoring)

1. **Delta/DTE grid:** call delta in {0.70 ITM, 0.50 ATM, 0.30 OTM} x DTE = {1x, 3x, 5x} hold
   (1-2 day hold: 2-3 / 7 / 10-14 DTE; 3-7 day hold: 7 / 21 / 35 DTE). Hypothesis: 0.60-0.75 delta with
   DTE >= 3x hold beats ATM/OTM short-DTE after costs. (9 configs per hold.)
2. **IV/RV gate:** enter only if ATM IV (30d) / realized vol (20d, close-to-close) <= its cross-sectional
   median (or <= 1.1). Hypothesis (Goyal-Saretto): lower ratio -> better long-call P/L. Report by quintile.
3. **Event exclusion:** no earnings date within [entry, exit + 1 session]; for SPY/QQQ/sector ETFs flag
   holds spanning FOMC/CPI/NFP. Score excluded vs event-spanning trades separately.
4. **Liquidity gate:** quoted spread <= 5% of mid (single stocks) / <= 2% (ETFs), open interest >= 500,
   charge half-spread each side (sensitivity: full spread).
5. **Structure + calendar:** naked call vs 0.65/0.30-delta debit call spread on the same signal; and
   entry day Mon-Wed vs Thu-Fri (weekend carry). Hypothesis: spread and no-weekend-carry reduce VRP drag.

Each must be scored on the MCF underlying signal *and* on a random-entry same-side baseline (rule 6),
costs in, day-clustered SE, one-big-day/one-big-week check; locked block 2024-11-01..2025-02-28 never read.
