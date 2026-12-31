Educational only — not financial advice

# B23 IPO lock-up expiry — published priors and mechanism

Written 2026-12-31 before any data was pulled or scored. Source of everything below: published papers and
practitioner notes (via web search abstracts/snippets) plus memory. Nothing here is a Live, Shadow or
backtest number. No returns around lock-up dates were computed or viewed for this note. 0 Alpaca requests.

Labels used on every figure:
- **[published]** = seen in a search result this session (abstract or a paper quoting it), source named.
- **[memory]** = from memory, unverified this session (the full papers are not reachable from this container).
- **[guess]** = our own reasoning, not from any source.

## 1. Mechanism in plain English

- At an IPO, the underwriters make insiders (founders, executives, employees, venture-capital and
  private-equity funds, other pre-IPO holders) sign a lock-up: they may not sell for a fixed period,
  typically 180 days. It is a contract with the underwriter, not a law. Insiders usually hold far more
  shares than the IPO sold, so the tradable float can multiply when it ends. [memory]
- Nobody *must* sell. Who usually does: venture funds (they distribute or sell to return money to their
  own investors), employees with most of their wealth in one stock, pre-IPO investors at a low cost basis.
  Field & Hanka: venture capitalists sell more aggressively than executives and other holders. [published, Field & Hanka 2001 abstract]
- The date is known in advance: the term is printed in the IPO prospectus, and calendars (Renaissance
  Capital, MarketBeat etc.) list it.
- Why the price might still move although everyone knows the date:
  1. Downward-sloping demand: a bigger supply of shares needs a lower price to find buyers
     (Ofek & Richardson's reading). [published, Ofek & Richardson 2000 abstract: "even though the event is totally anticipated"]
  2. The *amount* sold is not known in advance; heavy selling (especially by venture funds) is news. [memory, Field & Hanka's partial explanation]
  3. Shorting recent IPOs is costly or impossible for many names, so the known drop cannot be fully
     traded away beforehand; wide spreads eat the rest. [memory: Ofek & Richardson argue costs block the arbitrage]
  4. Counter-evidence to keep in mind: Bradley et al. are cited as *ruling out* the pure demand-curve
     story (the effect sits in venture-backed names, not everywhere). [published, as cited by a later paper]
- Field & Hanka's own conclusion: "limited support for several hypotheses ... but no complete explanation". [published]

## 2. Published effect sizes

| Study | Sample | Finding | Label |
|---|---|---|---|
| Field & Hanka, J. Finance 2001 | 1,948 lock-ups | 3-day abnormal return **−150 bp** around expiry; **permanent +40% trading volume**; return and volume "much larger" when venture-backed | [published, abstract] |
| same | 1988–1997 | venture-backed roughly −200 to −250 bp vs non-venture under −100 bp over 3 days; effect bigger in the later years of the sample | [memory] |
| Ofek & Richardson, NYU WP 2000 | IPOs 1996–1998 | **−100 to −300 bp** price drop and **+40% volume** when the lock-up ends | [published, abstract] |
| Bradley, Jordan, Roten & Yi, J. Financial Research 2001 | ~2,500 IPOs 1988–1997 [memory] | negative abnormal returns larger for venture-backed than non-venture | [published, as cited] |
| same | | venture-backed about −300 bp in a 5-day window, non-venture about zero; worst in high-tech, names that ran up after the IPO, top underwriters, high pre-expiry volume | [memory] |
| Brav & Gompers, RFS 2003 | 2,794 IPOs | insiders are released EARLY more often after larger excess returns, with venture backing, with top underwriters | [published, abstract] |
| same | 1988–1996 | price falls roughly −200 bp around expiry, larger for venture-backed | [memory] |
| Cao, Field & Hanka and others | | drop is permanent, no rebound in the following weeks | [published, as cited] |
| Keasler 2001 | | early-release ANNOUNCEMENTS have negative abnormal returns, and the scheduled release day is then weaker | [published, as cited] |
| Geczy, Musto & Reed, JFE 2002 | 1 year of stock-loan data | underperformance around lock-up expiry is significant "even for the IPOs that are cheap and easy to borrow" | [published, as cited] |
| Gibbs & Hao, J. Banking & Finance 2018 | | short selling rises BEFORE the lock-up date and falls after | [published, as cited] |
| Erasmus student thesis | US IPOs 2000–2020 | **no significant drop on the expiry day**; drop comes before: **−58 bp** over the 3 days prior, **−94 bp** over the 5 days prior | [published, thesis, not peer reviewed] |
| Thesis, 730 US IPOs 2001–2011 | | lock-ups LONGER than 180 days show positive abnormal returns around expiry; weakness sits in shorter lock-ups | [published, thesis] |
| Nordic study 2018 | 141 IPOs 2009–2017 | −110 bp cumulative around expiry | [published, thesis, non-US] |
| Nowak 2004 | German Neuer Markt | venture-backed worse than non-venture | [published] |

Timing (before vs on the day):
- 1990s samples: centred on the day, measured as a 3-day window (−1..+1), with some drift starting about a
  week earlier. [published for the 3-day number; drift is memory]
- 2000–2020: the measurable part has moved to the days BEFORE expiry; the day itself is about zero
  on average. [published, thesis] This is what one expects once a known effect is traded: shorts go in
  early (Gibbs & Hao) and cover into the event.
- Anecdotes: Uber fell about 17% in the week before its Nov 2019 expiry (earnings in the same week) and
  rose about 5% in the days after; Beyond Meat fell about 19–22% on its Oct 2019 expiry day after a +322%
  run from the IPO (it also reported earnings the evening before [memory]). [published, press] Single
  names, both confounded by earnings: colour only, not evidence.

How the effect changed over time: about −150 bp (3 days) in 1988–1997, −100 to −300 bp in the late-1990s
tech boom, then smaller and earlier in 2000–2020 samples. No peer-reviewed US estimate for 2021–2026 was
found. [published pieces as above; the trend reading is ours]

Subgroups to pre-register (direction from the literature): venture-backed (strongest and best replicated),
large run-up since the IPO, tech, large unlocked share count relative to float [guess for the last one;
the first three are memory of Bradley et al. plus the Field & Hanka abstract].

## 3. Typical lock-up terms and what we can assume

- 180 days is the standard: "virtually standardised at 180 days in US IPOs" [published, citing Field & Hanka];
  still "predominantly 180 days" for tech IPOs since 2017 [published, Fenwick survey] and "typical" in
  2024/25 [published, Mayer Brown]. The share at exactly 180 days rose from about 43% (1988) to about
  91% (1996) [memory, Field & Hanka]. Modern guess: 80–90% of ordinary IPOs. [guess]
- Other terms: 90 days (some large or sponsor-backed deals), 270/365 days (small caps, some foreign
  issuers); SPAC mergers usually 6–12 months for sponsors and direct listings often have none. [memory]
  SPACs and direct listings should be excluded from our event list.
- Early and staggered releases:
  - Fenwick (80+ US tech IPOs since 2017): 14% had an early release if the 180-day date fell inside an
    earnings blackout (e.g. release 10 days before the blackout starts); a few had price triggers, most
    commonly +33% over the IPO price. [published]
  - 2021: 91 IPOs, about one quarter of the year, had early-release provisions, more than 5 times the
    2020 count; 60 of the 91 (66%) were tech. [published, Renaissance Capital via TechCrunch]
  - Typical shapes: a slice (e.g. 15–25%) freed after the first earnings report if the price is 20–50%
    above the IPO price; the rest at the earlier of day 180 or 2 trading days after the second earnings
    report. Snowflake let employees sell up to 25% of vested stock early. [published, Cooley / Skadden /
    press for the examples; the percentages of the "typical shape" are memory]
  - 2024/25: "a return to traditional lock-up structures" after the 2020–21 boom. [published, Mayer Brown]
  - Underwriters can also waive a lock-up at any time (Brav & Gompers: more likely after strong returns).
- Day count. The usual wording is "180 days after the date of the prospectus". The prospectus date is the
  pricing date, normally the evening BEFORE the first trading day. So the restriction ends at the end of
  calendar day pricing+180 = first trading day + 179, and the first session on which insiders can sell is
  **first trading day + 180 calendar days**. [memory + reasoning; the search confirmed only that the clock
  runs from pricing and can differ from the first trading day by one day]
- Weekend/holiday: one compliance note says agreements "typically" roll to the next business day. [published,
  single blog] Either way the first possible selling session is the next trading day.
- **Safe assumption when the true terms are not observable:** day 0 = the first trading session on or
  after (first trading day + 180 calendar days). Expect the true unlock to be off by one session in a
  share of names (pricing-date ambiguity, calendars listing the expiry rather than the first selling day),
  so the day −1..+1 block is the honest unit, and the "10 sessions earlier" control is far enough to stay
  clean. Expect roughly 10–25% of 2020–2022 events (more in tech) to be mis-dated or partly pre-released,
  and 10–20% of all events to have a non-180 term [guess]. Both dilute the measured effect toward zero;
  they do not flip its sign. One date definition only, to keep the configuration count at 1.
- Earnings overlap: 180 days after an IPO often lands near the second earnings report. Events with an
  earnings date inside the window should be flagged or dropped if earnings dates are available. [guess]

## 4. How much of a close-to-close effect can sit inside 09:50–15:55 ET

All of this is **[guess]**; no published intraday decomposition of lock-up returns was found.

- Pre-positioned shorts and funds de-risking act in the days before: not in our window at all.
- Block trades and marketed secondary offerings timed for the unlock are priced after the close or
  overnight and show up as a gap at 09:30: not in our window.
- Venture-fund share distributions reach their investors over days; those investors then sell through
  ordinary brokers during the day, spread over days 0 to +3 and beyond: partly in our window.
- Employee sales go through the company's broker during regular hours, often at or just after the open:
  partly in the 09:30–09:50 slice we skip.
- IPO-age names carry a large share of their daily move in the overnight gap and the first 20 minutes.
- Working guess: 30–50% of whatever close-to-close effect exists on days 0..+3 falls inside 09:50–15:55.
  If the modern day-0 effect is about zero (thesis above), the intraday piece is about zero too.

## 5. Realistic expected size for our test

- Published close-to-close: 1990s −150 bp over 3 days, about −50 bp per day; 2000–2020 about −20 bp per
  day in the 3–5 days BEFORE expiry and about zero on the day. [published, arithmetic ours]
- Our window (day 0 to +3, 09:50–15:55, hedged) is later than where the modern effect sits, and intraday
  only. Expected all-names average: **0 to −10 bp per day**, with −5 bp as the central guess. Subgroups
  (venture-backed, big run-up, large unlock vs float): perhaps −10 to −30 bp per day. [guess]
- Against cost: one intraday round trip per day costs about 10–30 bp for small/mid caps (LR8 basis), and
  recent IPOs sit at the expensive end (wide spreads, high volatility). An all-names short of the unlock
  window is therefore expected to be **negative after costs**. Only a subgroup effect of at least
  −40 bp per day gross would leave a margin worth a setup, which is above anything the modern literature
  supports for the day itself. [guess]
- Power: recent-IPO intraday moves have a standard deviation of roughly 300–400 bp, so 1,000 events give
  a standard error near 10–13 bp per day. An effect of −5 to −10 bp cannot be told from zero at that
  size; only −30 bp or more would show clearly. A null here will mean "too small to trade", not
  "proved absent". [guess]
- Short borrow: recent IPOs are among the hardest names to borrow; shorting demand peaks into the expiry
  and eases after, as the unlocked shares enter the lending pool (Gibbs & Hao; securities-lending studies
  report constraints peaking around expiry). [published, as cited] Geczy-Musto-Reed's finding that the
  effect survives in easy-to-borrow names is from 1998–99 data. [published] An intraday short pays no
  overnight fee but still needs a locate. Alpaca's easy-to-borrow flag is today's status, not the status
  on the event date, so the "easy-to-borrow" split is an approximation and biased toward survivors and
  toward names that became liquid later; delisted names have no flag at all. Say so next to any ETB number.
- What would still be useful from the test even if the short does not pay: (a) whether days 0..+3 are a
  period to AVOID long entries in these names; (b) whether the sign is positive after the event (shorts
  covering, overhang removed) — the long side needs no borrow.

## Honesty notes

- The four classic papers were confirmed only through abstracts and citations. Field & Hanka (−150 bp,
  +40% volume, venture-backed larger) and Ofek & Richardson (−100 to −300 bp, +40% volume) are verified at
  abstract level. The Bradley et al. and Brav & Gompers return numbers are from memory.
- The only post-2000 US evidence found is a student thesis; treat "no day-0 effect, −58 bp in the 3 days
  before" as a lead, not a settled fact.
- The day-count rule (first trading day + 180) is reasoned from standard contract wording, not confirmed
  from a source.

## Sources

- Field & Hanka 2001 abstract: https://ideas.repec.org/a/bla/jfinan/v56y2001i2p471-500.html
- Ofek & Richardson 2000 working paper: https://archive.nyu.edu/bitstream/2451/27072/2/wpa99054.pdf
- Brav & Gompers 2003 abstract: https://ideas.repec.org/a/oup/rfinst/v16y2003i1p1-29.html
- Nowak 2004 (cites Field & Hanka, Bradley et al.): https://folia.unifr.ch/documents/317901/files/nowak_AFE_2004.pdf
- Erasmus theses (US 2000–2020; 2001–2011): https://thesis.eur.nl/pub/67687/572140.pdf , https://thesis.eur.nl/pub/60187/Bachelor-Thesis-Final-Version-498076ll.pdf , https://thesis.eur.nl/pub/33660/Achmadsyah-V.A.-415674-.pdf
- Nordic study: https://research-api.cbs.dk/ws/portalfiles/portal/59780561/453324_Master_Thesis_vF.pdf
- Kelly, Lv & Twite 2024 (early release): https://fbe.unimelb.edu.au/__data/assets/pdf_file/0006/5175618/UoMFinanceWP_2024_05.pdf
- Geczy, Musto & Reed 2002: https://ideas.repec.org/a/eee/jfinec/v66y2002i2-3p241-269.html
- Gibbs & Hao 2018: https://ideas.repec.org/a/eee/jbfina/v88y2018icp30-43.html
- Short-sales constraints and aftermarket IPO pricing (MIT): https://mitsloan.mit.edu/sites/default/files/inline-files/Short-Sales%20Constraints%20and%20Aftermarket%20IPO%20Pricing.pdf
- Fenwick lock-up survey: https://www.fenwick.com/insights/publications/terms-of-ipo-lock-up-agreements-for-technology-companies-shift-as-direct-listings-and-spacs-gain-traction
- TechCrunch / Renaissance, 2021 early releases: https://techcrunch.com/2022/01/04/the-year-of-the-disappearing-lock-up
- Mayer Brown market trends 2020/21 and 2024/25: https://www.mayerbrown.com/-/media/files/perspectives-events/publications/2021/10/market-trends-2020_21-lockup-agreements.pdf , https://www.mayerbrown.com/en/insights/publications/2025/07/market-trends-2024-2025-lock-up-agreements
- Cooley, early lock-up releases: https://capx.cooley.com/2025/01/20/early-lock-up-releases-overview-and-trends/
- Skadden 2022 (Riskified example): https://www.skadden.com/-/media/files/publications/2022/02/strongipodemandofferedoneroutetopublicmarketsothercompaniesoptedfordespacsordirectlistings.pdf
- Day-count / weekend note: https://www.finrep.ai/blog/ipo-lock-up-expiration-the-compliance-walkthrough-for-finance-teams
- Uber / Beyond Meat press: https://www.cnbc.com/2019/11/05/ubers-lockup-expiration-may-be-muted-because-many-shares-are-in-red.html , https://www.renaissancecapital.com/IPO-Center/News/65748/Ubers-lock-up-the-largest-of-2019-is-about-to-expire

---
**Note added by the pre-scoring review (2026-12-31, finding S12):** the reading in section 5(a) above, "a period to AVOID long entries in
these names", is a filter on live setups. That is a rule-26 / STOP2 item: it is not part of this study, it is not written into NOTES.md,
and anyone who wants it asks the owner first. PREREG.md ("Rule 26" paragraph) is the binding text.
