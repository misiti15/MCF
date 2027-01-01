Educational only — not financial advice

# Outside-ideas scout — sources

Strictly read-only toward every source (no posts, votes, sign-ups, messages). A source that fails 2 consecutive runs is skipped and retried on Mondays; a block is never worked around.

| Source | How | Last tried | Reachable | Consecutive failures | Status |
|---|---|---|---|---|---|
| arXiv q-fin.TR / ST | export.arxiv.org API (last 7-14 days; https, http times out) | 2026-12-31 | y | 0 | active (12-01: HTTP 403, one failure; 12-02: recovered, HTTP 200 with a plain request) |
| Quantocracy | front page (daily list) | 2026-12-31 | y | 0 | active (post list in the static HTML; qo-title entries; 11-27: a bare client gets HTTP 400, the normal browser user-agent loads it) |
| Quantpedia | RSS + article pages | 2026-12-31 | y | 0 | active |
| Robot Wealth | RSS | 2026-12-31 | y | 0 | active (no post since 2026-10-13) |
| Alpha Architect | RSS | 2026-12-31 | n | 1 | active (RSS only; article pages blocked by the session network 11-24, not worked around; 12-31: RSS HTTP 429 (rate limit) twice, first failure, not worked around — titles still seen via the Quantocracy list) |
| Elite Trader | forum RSS | 2026-12-31 | y | 0 | active |
| Hacker News front page | RSS | 2026-12-21 | n | 3 | skip; Monday 2026-12-28 retry missed (no scout run 12-28 / 12-29, owner's pause); retry Monday 2027-01-04 (11-30: hnrss.org timed out, news.ycombinator.com/rss used instead; 12-17, 12-18 and the 12-21 Monday retry: HTTP 419 (rate limit), not worked around) |
| Hacker News search (Algolia) | API | 2026-12-21 | n | 7 | skip; failed the Monday retries 11-23, 11-30, 12-07 and 12-21 (host outside the session network, proxy 403); 12-14 retry refused by the session's permission check before any request (not worked around); Monday 2026-12-28 retry missed (no scout run 12-28 / 12-29, owner's pause); retry Monday 2027-01-04 |
| TradingView public ideas | ideas page (titles only) | 2026-12-31 | y | 0 | active (chart calls, rarely rule specs) |
| WebSearch | standard (extended only if thin) | 2026-12-31 | y | 0 | active (11-25: fmg.ac.uk PDF; 11-26: tommijohnsen/algoadvantage substack, fx2owl, quantbeckman article hosts outside the session network; 11-27: nber.org, fernuni-hagen.de; 11-30: yuratrading.com, fx2owl.com, quantifiableedges.com; 12-01: forex.in.rs, mdpi.com, nasdaqtrader.com read via WebSearch summaries only; 12-02: www3.nd.edu (EOD-reversal paper, already backlog wi-eod-reversal) outside the session network; 12-07: nulliusresearch.substack.com, nikolai-alexander.com outside the session network; 12-09: summaries only, no host blocked; 12-10: summaries only, no host blocked; 12-11: summaries only, no host blocked; 12-14: summaries only, no host blocked; 12-15: summaries only, no host blocked; 12-16: summaries only, no host blocked; 12-17: summaries only, no host blocked; 12-18: summaries only, no host blocked; 12-21: summaries only, no host blocked; 12-22: summaries only, no host blocked; 12-23: summaries only, no host blocked; 12-24: summaries only, no host blocked; 12-25: summaries only, no host blocked; 12-30: summaries only, no host blocked; 12-31: summaries only, no host blocked; read via WebSearch summaries where useful, not worked around) |
| SSRN | papers.ssrn.com (403) | 2026-12-21 | n | 7 | skip; failed the Monday retries 11-23, 11-30, 12-07 and 12-21 (HTTP 403); 12-14 retry refused by the session's permission check before any request (not worked around); Monday 2026-12-28 retry missed (no scout run 12-28 / 12-29, owner's pause); retry Monday 2027-01-04 (items still seen via WebSearch summaries) |
| Reddit (r/ai_trading, r/Daytrading, r/algotrading, ...) | — | 2026-11-19 | n | 2 | **blocked**: anonymous reads return 403 / login redirect; awaits the owner's "REDDIT-YES" for official API access. Not tried and not worked around. |
| SEC / FINRA / exchange notices (direct) | sec.gov, finra.org pages | 2026-12-21 | n | 6 | skip; failed the Monday retries 11-30, 12-07 and 12-21 (hosts outside the session network, proxy 403); 12-14 retry refused by the session's permission check before any request (not worked around); Monday 2026-12-28 retry missed (no scout run 12-28 / 12-29, owner's pause); retry Monday 2027-01-04; notices found via WebSearch instead |
| ETF issuers' new-product pages (ProShares, Direxion, Tradr, GraniteShares) | direct | 2026-12-21 | n | 6 | skip; failed the Monday retries 11-30, 12-07 and 12-21 (proshares.com, direxion.com outside the session network, proxy 403); 12-14 retry refused by the session's permission check before any request (not worked around); Monday 2026-12-28 retry missed (no scout run 12-28 / 12-29, owner's pause); retry Monday 2027-01-04; launches found via WebSearch |
| MCF own gaps | research/backlog.jsonl (research/bdi/GAPS.md does not exist) | 2026-12-31 | y | 0 | active (used to dedupe by mechanism) |

Educational only — not financial advice.
