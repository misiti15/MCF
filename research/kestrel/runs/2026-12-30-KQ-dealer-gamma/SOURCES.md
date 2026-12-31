Educational only — not financial advice

# KQ-05 Dealer gamma and afternoon momentum — literature sources

Run 2026-12-30-KQ, lane Q. Written 2026-12-31 by the literature scout. No market data was pulled for this file.

## Numbers first: how much of this is verified

- 13 sources recorded. **1 page opened and read** (Quantpedia's summary of Adams et al.). **0 primary papers opened.**
- 12 sources are known **only from web-search summaries** (search-engine snippets and abstracts). Their numbers are
  repeated here as "search summary" and must not be treated as checked.
- 2 full searches of arxiv.org's API returned **no relevant paper** on dealer gamma and intraday returns (6 hits, all
  off-topic: option pricing, LLM benchmarks).
- Hosts that failed to resolve from this session (network policy), so the papers there could not be opened:
  www3.nd.edu / academicweb.nd.edu (Baltussen et al. PDF, End-of-day reversal PDF), repub.eur.nl, alexandria.unisg.ch
  (Barbon papers), abarbon.com, ideas.repec.org, econpapers.repec.org, twoquants.com, afajof.org, efmaefm.org,
  fernuni-hagen.de, optionmetrics.com, slopeofhope.com (GEX white paper copy), ecb.europa.eu, bankunderground.co.uk,
  harbourfrontquant.substack.com, danfin.net, concretumgroup.com, sfi.ch, cxoadvisory.com. Already known blocked:
  SSRN, cboe, alphaarchitect, squeezemetrics.
- Consequence: **the exact regression coefficients and t-statistics of the two key papers (Baltussen et al.; Gao et
  al.) are NOT in this file**, except where a search summary quoted them. Where a number comes from the scout's own
  recollection it is marked "recollection, unverified" and should not be cited onward.

Status tags used below: **[OPENED]** = page read this run; **[SEARCH]** = search summary only; **[NOT OPENED]** = host
blocked, content known only through [SEARCH].

---

## A. The core claim: rest-of-day return predicts the last half hour, more so when dealers are short gamma

### A1. Baltussen, Da, Lammers, Martens — "Hedging demand and market intraday momentum"
- Journal of Financial Economics 142(1), 2021, pp. 377-403. PDF at https://www3.nd.edu/~zda/intramom.pdf
  **[NOT OPENED]**; details below are **[SEARCH]** (abstract as quoted by tinbergen.nl / RePEc / Erasmus listings and
  one secondary summary).
- Claim: "The return during the last 30 minutes before the market close is positively predicted by the return during
  the rest of the day (from previous market close to the last 30 minutes)." Sample: intraday returns on **more than 60
  futures** (equities, bonds, commodities, currencies), **1974-2020**. The predictability "is economically and
  statistically highly significant, and reverts over the next days."
- Mechanism: "hedging short gamma exposure requires trading in the direction of price movements, thereby creating
  price momentum." Two pieces of evidence: S&P 500 index options and leveraged ETFs.
- Gamma split: net gamma exposure (NGE) from **S&P 500 index options, January 1996 - May 2020**, scaled by the market
  value of the index. Search summaries say intraday momentum "is only present when ... option market makers are net
  short gamma", gets stronger as NGE gets more negative, and that on positive-NGE days "there is no significant
  intraday momentum."
- NOT verified: the coefficient, t-statistic and R-squared of the S&P regression; the NGE formula (which expiries,
  which sign convention, what lag); strategy returns; cost treatment. Find them in the paper's tables before quoting.
- What it means for us:
  1. The signal window in the paper starts at the **previous close** (so it includes the overnight gap and the 09:30
     open). MCF anchors direction after ~09:50, so we need both versions: (a) the paper's prev-close -> 15:30 return
     as a replication check, (b) a 09:50 -> 15:30 return as the MCF-anchored version.
  2. The paper's NGE uses the **whole** S&P 500 index option book (all expiries, SPX). We only have the same-day-expiry
     slice of **SPY**. Ours is a proxy of a proxy; a null on our data does not refute the paper.
  3. The paper's sample ends May 2020, **before** daily expiries existed (SPX Tue/Thu added 2022; SPY daily expiries
     2022-23). Our whole window (2024-03 onward) is post-0DTE. That is a different regime, see section D.
  4. "Reverts over the next days" = the effect is price pressure, not information. Any trade-like test must exit at
     the close; holding overnight would give it back.
  5. MCF already tested the price-proxy version (research/outsider_1222 r03_rod_momentum_gated, 2-year backtest, check
     block: 1,352 trades, -8.1 bp/trade, day t -4.82, FAIL). The new part here is only the OI-based split.

### A2. Gao, Han, Li, Zhou — "Market intraday momentum"
- Journal of Financial Economics 129(2), 2018, pp. 394-414. **[SEARCH]** (RePEc listing, working-paper snippets).
- Claim: on the S&P 500 ETF (SPY), **1993-2013**, "the first half-hour return predicts the last half-hour return."
  Working-paper versions quoted in search: predictive **R-squared 1.6%** from the first half-hour return;
  out-of-sample R-squared **1.2%**; a timing strategy on the ETF with **Sharpe 1.08** vs 0.29 for a daily
  buy-and-hold (quoted via a secondary source); stronger on high-volatility, high-volume, recession and news days;
  "persists after accounting for reasonable transaction costs."
- Recollection, unverified: adding the second-to-last half hour raises the in-sample R-squared to about 2.6%.
- Sample-period conflict noted by the search: one secondary summary gives 1999-2012 instead of 1993-2013.
- What it means for us: the published effect size is small (R-squared 1-2% on a half-hour return whose typical size
  is a few basis points to ~20 bp). MCF's own test of this family failed after costs (2-year backtest, check block:
  -6.8 bp/trade, day t -4.1). With ~640 sessions in our study window, an R-squared of 1.6% is roughly t = 3.2 for a
  single full-sample slope **if** the effect were still at its 1993-2013 strength; a split into gamma terciles leaves
  ~210 sessions per bucket and cannot detect it reliably. Plan the study as a measurement with honest power, not as a
  trade search.

### A3. Barbon, Beckmeyer, Buraschi, Moerke — end-of-day momentum from leveraged ETFs and option gamma
- Listed on SSRN as "Liquidity Provision to Leveraged ETFs and Equity Options Rebalancing Flows: Evidence from
  End-of-Day Stock Prices" (abstract 3925725); a version was presented at EFMA 2021. **[NOT OPENED] / [SEARCH]**.
- Claim (search summary): "a large and negative (positive) aggregated gamma imbalance, relative to the average dollar
  volume, gives rise to an economically and statistically significant end-of-day momentum (reversal)"; the effects
  "quickly revert at the next day's open." One search snippet of the EFMA version gives an estimate of **18 basis
  points for each one percentage point move until half an hour before the close** (unverified; context of that
  number, e.g. which stocks and which imbalance level, not seen).
- What it means for us: (i) scale the gamma estimate by **dollar volume** (gamma dollars per 1% move divided by SPY's
  average daily dollar volume), not raw OI; (ii) the prediction is two-sided: negative gamma -> momentum, positive
  gamma -> **reversal**. A reversal finding on high-positive-gamma days is as much a result as momentum on negative
  days; (iii) leveraged-ETF rebalancing is a second end-of-day flow in the same direction as the day's move; it scales
  with |day return|, so the gamma test must control for the size of the move.

### A4. Barbon & Buraschi — "Gamma fragility"
- Working paper (University of St. Gallen; last revised 2021-03-19 per its repository page).
  https://www.alexandria.unisg.ch/261487 and https://abarbon.com/papers/gamma-fragility **[NOT OPENED] / [SEARCH]**.
  Note: the repository abstract page lists Buraschi only; other pages name Barbon and Buraschi.
- Claim (search summary): "Intra-day momentum (reversal) is explained by the interaction of negative (positive)
  aggregate gamma imbalance and market illiquidity"; stronger for the least liquid underlyings; gamma imbalance is
  related to the frequency and magnitude of flash-crash events. Built from a large panel of single-stock options. A
  secondary blog mentions effects of roughly 5-25 bp per sigma of gamma imbalance (unverified, do not cite).
- What it means for us: the effect is an **interaction with illiquidity**. SPY is the most liquid instrument there is,
  so the paper's own logic predicts the **weakest** effect on SPY. A positive design choice: add an illiquidity /
  stress interaction (high realised volatility in 09:30-09:50, wide ranges), where the effect should be largest.

### A5. "Where does gamma hedge drive the intraday market move?" (AFA paper listing, dated June 2, 2024)
- https://afajof.org/management/viewp.php?n=129472 **[NOT OPENED] / [SEARCH]**; authors not seen.
- Claim (search summary of abstract): market makers' short-gamma positions expose them to gamma and theta risk, which
  produces a **nonlinear** intraday momentum effect.
- What it means for us: test a nonlinear form (momentum only after a large move, e.g. |09:50->15:30 return| above its
  trailing median), not only a linear slope. Treat as a lead only: nothing verified.

### A6. Ni, Pearson, Poteshman, White — "Does option trading have a pervasive impact on underlying stock prices?"
- Review of Financial Studies 34(4), 2021, pp. 1952-1986. **[SEARCH]**.
- Claim: with data that identify who holds what, "a highly significant negative relationship" between the net gamma
  of likely delta hedgers and the stock's absolute return / volatility: positive hedger gamma lowers volatility,
  negative raises it.
- What it means for us: the best-identified result in this literature is about **volatility**, not direction. The
  cleanest first test of any gamma estimate is "does it predict the size of the post-09:50 move?". If our OI-based
  number cannot even do that, it is not measuring dealer gamma and the momentum test is moot.

---

## B. The naive GEX convention and its known weaknesses

### B1. SqueezeMetrics — "Gamma Exposure (GEX): Quantifying hedge rebalancing in SPX options" (white paper, March 2016, rev. Dec 2017)
- Host squeezemetrics blocked; mirror on slopeofhope.com blocked. **[NOT OPENED] / [SEARCH]**.
- Convention (as reported by secondary sources): dealers are **long the calls** that customers sold (overwriting) and
  **short the puts** that customers bought (protection). Per contract: GEX = sign x gamma x OI x 100 x spot^2 x 0.01
  (dollar gamma per 1% move), sign +1 for calls, -1 for puts; total = signed sum over strikes and expiries.
- Known weaknesses (vendor documentation from SpotGamma, Moomoo, FlashAlpha, Glassnode; all **[SEARCH]**):
  1. **The sign is an assumption.** Public OI does not say whether dealers are long or short a contract.
  2. **OI is stale.** It updates once a day (after the close); same-day (0DTE) trading, which is most of the volume in
     same-day-expiry contracts, is invisible in it.
  3. Vendors now replace the assumed sign with trade-direction inference (buyer- or seller-initiated flow); we cannot.
  4. Vendors themselves say GEX is "more of a volatility indicator" than a direction signal.
- What it means for us: a result must not hinge on the naive sign. Carry at least one **unsigned** measure (total
  gamma near the money) next to the signed one, and say so.

### B2. Cboe — "Much Ado About 0DTEs" (Sept 2023) and "0DTEs Decoded" (May 2025)
- cboe.com blocked. **[NOT OPENED] / [SEARCH]**. Cboe is the exchange that lists the product: self-interested source.
- Claims (search summaries): customer 0DTE flow in SPX is "remarkably balanced" between buying and selling. Example
  day 2023-08-15: market makers ended short about 3k contracts (52k bought vs 55k sold), about 3% of gross volume.
  Market-maker net 0DTE gamma ranged **$170mm to $670mm** through the day, against roughly **$400bn** a day of S&P
  futures trading; secondary sources restate this as 0.04%-0.17% of S&P futures liquidity. The 2025 note: net
  market-maker gamma hedging "at most 0.2%" of SPX daily liquidity; only 4% of SPX 0DTE trading is naked short options.
- What it means for us: the **true** net dealer gamma in same-day-expiry options is a small residual of two large,
  nearly cancelling sides. "Calls minus puts" on OI will produce large numbers that do not correspond to that
  residual. Expect a weak signed signal; the honest prior is "no lift".

---

## C. 0DTE options, intraday volatility and pinning

### C1. Adams, Fontaine, Ornthanalai (and co-authors) — "Do S&P500 Options Increase Market Volatility? Evidence from 0DTEs"
- SSRN abstract 5641974 (blocked). Read through Quantpedia's summary dated 2026-02-02:
  https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/ **[OPENED]** (the summary, not the paper).
- Claims, as stated on that page:
  - S&P 500 return volatility is about **60 annualized basis points lower** on days when 0DTEs are present, identified
    from Tuesdays/Thursdays before May 2022 (0DTEs existed only on some weekdays); the weekday gap vanished once
    expiries became daily in 2022.
  - Market makers' hedging need was about 1% before 2022; a 0DTE day raises it by about 0.15 percentage points. A
    two-stage estimate gives a multiplier of about **-4**: +1 bp of hedging need -> about -4 bp of realised volatility.
  - **Most of the extra hedging need comes from older, longer-dated positions that roll into 0DTE status: about
    24 bp on expiration days, versus about 3 bp from positions opened on the expiry day itself.**
  - Market makers hold **positive** net gamma throughout expiration days.
  - Intraday: higher net gamma predicts lower S&P 500 volatility over the next 10 minutes, stronger order-flow
    reversal in E-mini futures, and **negative momentum** (mean reversion) in high-frequency returns; all of it
    **fades after about one hour**.
  - Hedging measure follows Ni, Pearson, Poteshman and White: the fraction of S&P 500 shares market makers must trade
    to hedge a 1% index move. Built from data that identify market-maker positions (not from public OI).
- What it means for us (the most useful source for our exact data):
  1. The 24 bp vs 3 bp split says the part that matters is the inventory **carried into** the expiry day. That is
     exactly what start-of-day OI of same-day-expiry contracts measures. Our data limit is less damaging than B1.2
     suggests.
  2. The sign found with real position data is **positive** on expiry days: the opposite of "puts = short gamma". So
     the first-order prediction for a large same-day-expiry gamma is **dampening and mean reversion**, not momentum.
  3. The effect horizon is 10-60 minutes. A 09:50 reading may say more about 09:50-11:00 than about 15:30-16:00, and
     gamma at 15:30 depends on where spot is at 15:30 relative to the strikes, which we can recompute from the same
     start-of-day OI and the 15:30 price with no look-ahead.

### C2. Dim, Eraker, Vilkov — "0DTEs: Trading, Gamma Risk and Volatility Propagation"
- SSRN working paper (blocked). **[NOT OPENED] / [SEARCH]** (Oxford seminar abstract, one blog summary).
- Claims: "high open-interest gamma in 0DTEs does not propagate past volatility"; no evidence that market-maker 0DTE
  gamma unconditionally raises index volatility; intraday 0DTE **volume shocks do not amplify recent past index
  returns** (i.e. no evidence of extra momentum from 0DTE flow); integration between 0DTEs and the underlying has
  grown, giving a "marginally stronger" volatility link over time. Uses OI-based gamma (the phrase "open-interest
  gamma" appears in the abstract summary), so its measure is close in spirit to ours.
- What it means for us: an academic paper using an OI-style gamma found **no** amplification. This is the main
  "the effect is absent in the 0DTE era" source. A null on our data would agree with it.

### C3. Brogaard, Han, Won — "How does zero-day-to-expiry options trading affect the volatility of underlying assets?"
- University of Utah working paper. **[NOT OPENED] / [SEARCH]** (press coverage: Bloomberg 2023-05-18 via
  fa-mag.com).
- Claims: on five-minute S&P 500 data over about a decade, heavier 0DTE trading coincides with wider intraday swings;
  press coverage quotes a one-standard-deviation rise in 0DTE volume going with a rise of "almost 14%" in S&P 500
  daily volatility (exact measure not seen). Brogaard is quoted arguing that if 0DTEs were as dangerous as feared the
  market would show strong intraday trend-following, **which it does not**.
- What it means for us: conflicts with C1 on the sign of the volatility effect (volume-based vs inventory-based
  measure, and volume rises on volatile days, so reverse causality is likely). Both sides agree on one thing: no
  strong intraday trend-following in the 0DTE era. Our variable is inventory (OI), so C1 is the closer comparison.

### C4. Pinning: Ni, Pearson, Poteshman (2005) "Stock price clustering on option expiration dates"; Golez & Jackwerth (2012) "Pinning in the S&P 500 futures"
- Neither opened. **[SEARCH]**, citations as given in secondary papers; details partly cut off.
- Claims (search summary): on expiry days prices tend to close near a strike with heavy OI; for S&P 500 futures
  options, market makers' delta hedging causes "price pressure toward strikes". Recollection, unverified: Golez &
  Jackwerth attribute it to the time-decay (charm) of hedges and report shifts of roughly 100 million dollars of
  notional on expiry days.
- What it means for us: a direction-free test that needs only our data: does SPY's 16:00 close end nearer the
  heaviest-OI strike (within reach at 09:50 or 15:30) than a placebo strike would predict? Pinning is a
  mean-reversion-toward-a-level effect; it is the positive-gamma counterpart of afternoon momentum.

---

## D. Has the effect weakened?

- **No paper found that tests SPY last-half-hour momentum on 2021-2026 split by gamma.** This gap is the reason the
  KQ-05 measurement is worth doing.
- For "weakened or absent": C2 (no amplification of past returns by 0DTE flow, OI gamma does not propagate
  volatility), C1 (dealers net long gamma on expiry days; mean reversion within the hour), B2 (net dealer gamma is
  tiny), Brogaard's quoted remark in C3, and MCF's own two failed 2-year backtests (-8.1 bp and -6.8 bp per trade).
- A search hit says a Journal of Futures Markets (2022, vol. 42(12), pp. 2218-2234) paper on a related signal
  (overnight return -> last half hour) finds the predictability "disappears in the out-of-sample period". Title and
  authors not seen. **[SEARCH]**, lead only.
- For "still there": Zarattini, Aziz, Barbon — "Beat the Market: An Effective Intraday Momentum Strategy for S&P500
  ETF (SPY)", Swiss Finance Institute Research Paper 24-97 (first version 2024-05-10). **[NOT OPENED] / [SEARCH]**.
  Reported: 2007 to early 2024, total return 1,985% net of costs, 19.6% a year, Sharpe 1.33. This is a different
  rule (trend-following on breaks out of an intraday "noise area", entries through the day, not a last-half-hour
  bet). The abstract says the authors "tested whether the estimated gamma imbalance of dealers could predict changes
  in market regimes"; the result was cut off in the snippet and is **unknown**. Per CLAUDE.md guardrails, a published
  net-of-cost backtest is not evidence for MCF; listed only because it is the one recent paper that pairs SPY
  intraday momentum with a dealer-gamma estimate.
- Soebhag, Baltussen, Da — "End-of-day reversal" (working paper, 2025 version; PDF at nd.edu **[NOT OPENED]**,
  **[SEARCH]**): in the **cross-section of individual stocks** returns **reverse** in the last 30 minutes, an effect
  unique to the final half hour; the OptionMetrics listing says it "cannot be explained by liquidity or gamma hedging
  effects" (an earlier version reportedly gave long-gamma hedging a partial role). Relevant to MCF's single-name
  setups: index-level momentum and stock-level reversal are different objects; do not carry an SPY result over to
  3,000 names without testing it.

---

## E. Sources that disagree, in one table

| Question | Says yes | Says no / opposite |
|---|---|---|
| Negative dealer gamma -> end-of-day momentum | A1 (index options 1996-2020), A3, A4 | C2 (0DTE era: no amplification) |
| Positive dealer gamma -> reversal / lower volatility | A3, A4, A6, C1 | — |
| Dealers are net short gamma in same-day-expiry options | naive GEX on put-heavy OI (B1) | C1 (net long on expiry days), B2 (roughly flat) |
| 0DTE trading raises volatility | C3 (volume-based) | C1 (-60 bp annualised), C2, B2 |
| Public OI is good enough to sign dealer gamma | A1 uses an OI-based proxy | B1 weaknesses, B2 |

---

## Design implications

For a study that has ONLY start-of-day OI of same-day-expiry SPY options plus SPY minute bars. These are suggestions
for the pre-registration; nothing here proposes a live switch or gate (rule 26: this run measures).

1. **Lead with volatility, then direction.** The best-identified result (A6, C1) is that hedger gamma predicts the
   *size* of moves. First test: does the 09:50 gamma estimate predict the 09:50-16:00 (and 09:50-11:00) realised
   range, after controlling for 09:30-09:50 realised volatility and weekday? If it cannot, stop calling it dealer
   gamma and report the momentum split as exploratory.
2. **Carry two measures, signed and unsigned.** (a) Naive signed GEX: sum of gamma x OI x 100 x S^2 x 1%, calls +,
   puts -. (b) Unsigned total gamma near the money (same sum, all +). C1 and B2 say the true sign on expiry days is
   positive or near zero, so (b) is the fairer test of "dampening / reversal"; (a) is the test of the popular
   convention. Report both; do not pick the better one afterwards.
3. **Compute gamma at the 09:50 price, with no implied volatility.** Use Black-Scholes gamma with time = minutes to
   16:00 and sigma from trailing SPY realised volatility (bars only, never reaching into the locked block). Same-day
   gamma is a narrow spike around the money, so the estimate is essentially "OI at strikes within about one expected
   afternoon move of spot". A simpler bar-free variant worth one configuration: OI within +/-0.5% of the 09:50 price.
4. **Scale it.** Divide dollar gamma by SPY's trailing 20-session average dollar volume (A3) and rank it against its
   own trailing window (walk-forward terciles from the previous 60 sessions only). Same-day-expiry OI is far larger
   on Fridays, monthly and quarterly expiries: control for weekday / expiry type or the "gamma" split is just a
   calendar split.
5. **Test both directions of the hypothesis.** Low / negative gamma -> rest-of-day return continues into
   15:30-16:00 (A1); high positive gamma -> it reverses or shrinks (A3, C1). Use the paper's signal window
   (prev close -> 15:30) as the replication and 09:50 -> 15:30 as the MCF-anchored version; add one nonlinear version
   (only days with a large move, A5). Keep the count small (about 6-8 configurations in total) and write it down.
6. **Re-read the same OI later in the day.** Start-of-day OI is fixed, but where spot sits relative to the strikes at
   15:30 is known at 15:30. A second, still look-ahead-clean reading (gamma at the 15:30 price) fits the 10-60 minute
   horizon in C1 better than a 09:50 reading held for six hours. Say plainly that intraday 0DTE trading after the
   open is not in the OI (B1.2); C1's 24 bp vs 3 bp split suggests the carried-in inventory is the larger part.
7. **Add a pinning check.** Does the 16:00 close land closer to the heaviest-OI strike near the 15:30 price than to
   placebo strikes (the same strike grid shifted, or the prior day's heavy strike)? Direction-free, needs no sign
   assumption, and is the natural positive-gamma prediction (C4).
8. **Be honest about power and costs.** About 640 sessions in the study window; a tercile holds about 210. The
   published R-squared is 1-2% (A2) and the last half hour moves a few basis points on a typical day, while MCF's two
   earlier cost-in tests of this family lost 7-8 bp per trade. Report descriptive results as "measurement"; anything
   called a trade carries LR8 costs and the full robustness row (n, avg, avg w/o best day, best-day share,
   day-clustered t, avg w/o top 2 days). A lift that depends on 1-2 days (e.g. 2025-04 tariff sessions) must be
   called out.
9. **State the proxy limits up front.** SPY options are a minor share of S&P 500 gamma next to SPX and futures
   options, SPY holders are more retail, and only one expiry is visible. The published effect (A1) used the full SPX
   book and ended before daily expiries existed. A null here means "this public-OI slice carries no usable signal",
   not "the paper is wrong".
10. **What would count as salvageable.** (i) The unsigned measure predicts afternoon range: useful as a volatility
    input for Kestrel-M or a day-size tag, even with no directional edge. (ii) A pinning effect: a measurable target
    level for late-day SPY behaviour. (iii) A momentum / reversal split with day-clustered |t| >= 2 in both halves of
    the window: worth a backlog card for owner review, as a measurement, not a switch.

---

## Source list (URLs seen; none of the blocked ones were opened)

- Baltussen, Da, Lammers, Martens (2021): https://www3.nd.edu/~zda/intramom.pdf ; https://repub.eur.nl/pub/131621 ;
  https://tinbergen.nl/publication/168044/hedging-demand-and-market-intraday-momentum ;
  https://econpapers.repec.org/RePEc:eee:jfinec:v:142:y:2021:i:1:p:377-403
- Gao, Han, Li, Zhou (2018): https://econpapers.repec.org/RePEc:eee:jfinec:v:129:y:2018:i:2:p:394-414 ;
  https://profiles.wustl.edu/en/publications/market-intraday-momentum/
- Barbon, Buraschi, "Gamma fragility": https://www.alexandria.unisg.ch/261487 ; https://abarbon.com/papers/gamma-fragility
- Barbon, Beckmeyer, Buraschi, Moerke: https://papers.ssrn.com/abstract=3925725
- "Where does gamma hedge drive the intraday market move?": https://afajof.org/management/viewp.php?n=129472
- Ni, Pearson, Poteshman, White (2021): https://econpapers.repec.org/RePEc:oup:rfinst:v:34:y:2021:i:4:p:1952-1986.
- SqueezeMetrics GEX white paper (mirror): https://slopeofhope.com/wp-content/uploads/2020/11/GEX-white_paper.pdf ;
  vendor notes on the convention: https://spotgamma.com/gamma-exposure-gex/
- Cboe: https://www.cboe.com/insights/posts/volatility-insights-evaluating-the-market-impact-of-spx-0-dte-options ;
  https://www.cboe.com/insights/posts/0-dt-es-decoded-positioning-trends-and-market-impact
- Adams et al. (opened summary): https://quantpedia.com/do-sp500-0dtes-options-increase-market-volatility/ ;
  paper: https://papers.ssrn.com/sol3/papers.cfm?abstract_id=5641974
- Dim, Eraker, Vilkov: seminar abstract https://www.maths.ox.ac.uk/node/67396
- Brogaard, Han, Won (press): https://www.fa-mag.com/news/zero-day-options-are-reordering-the-way-the-stock-market-behaves-73247.html
- Zarattini, Aziz, Barbon: https://www.sfi.ch/fr/publications/n-24-97-beat-the-market-an-effective-intraday-momentum-strategy-for-s-p500-etf-spy
- Soebhag, Baltussen, Da, "End-of-day reversal": https://www3.nd.edu/~zda/EOD.pdf ;
  https://optionmetrics.com/research/a-soebhag-g-baltussen-and-z-da-end-of-day-reversal/
- Journal of Futures Markets 42(12), 2022, pp. 2218-2234 (title not seen):
  https://ideas.repec.org/a/wly/jfutmk/v42y2022i12p2218-2234.html
- arXiv API queries (no relevant hits): export.arxiv.org/api/query, terms "gamma exposure", "0DTE", "gamma hedging",
  "intraday".
