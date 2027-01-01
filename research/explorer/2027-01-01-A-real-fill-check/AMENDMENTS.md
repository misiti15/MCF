Educational only — not financial advice

# AMENDMENTS — A24 real-fill check, design only (critic, 2027-01-01, written BEFORE any pull or score; overrides PREREG.md where they differ)

Looked at: PREREG, A5 / A21 / A22 notes, amendments and code, the journal schema and how its clocks are stamped. No market data was
pulled and no number was computed. The 12 planned configurations stay; item 12 fixes how they are counted. Nothing here places an order.

**What is known beforehand (so the reader can judge the verdict).** A 1-share order in names around $90 (A21: median order 5 shares,
about $460) wins or loses cents, so the **-$500 bar is close to automatic**. A 0.25-spread gap against noise of about one spread needs
a few hundred orders, and Live gives hundreds of signals a day, so the order COUNT is easy too. What can really bind is (a) how much
orders inside one session move together (item 6), (b) real-order noise the tape cannot show (item 8). FAIL is unlikely at x1 noise.

**1. The null is "same as paper", not "zero".** Entries chase a moving price, so the quote drifts against the order after t0 (A5:
"same as normal quote drift"). A test of mean g = 0 against the touch at t0 would then "find" a cost that paper pays as well.
Binding: the real check compares g of the real order with g of the paper order on the same signal (N3). All SDs are taken about the
leg's own sample mean (never about 0). Report the mean of N1 and N3 per leg as "built-in drift". Every false-alarm simulation
(gap = 0) uses values centred per leg; a gap of 0.10 / 0.25 is then added to every order BEFORE clipping.
[added, 1 configuration] paired stand-in: SD of (N1 at L - N3) per leg, L = 0.25 / 1 / 2 s, with its sample sizes. No verdict.

**2. Clipping must be a rule a real check could follow.** Clip bounds = the pooled 0.5 / 99.5 percentiles of centred N1 (L = 1 s) of
each leg, written to `clip_bounds.json` as fixed numbers and used unchanged in every cell, design, bootstrap draw and simulation.
The proposed real test is "mean of g clipped at these fixed bounds". Unclipped SD and sample size are shown beside every clipped one.

**3. Unit = one order a real account would send, not one lot.** The same symbol is often traded by several accounts in the same
second (the 15:55 flatten above all). Before drawing, collapse lots to units: (date, symbol, leg, o, clock floored to the second),
clock = `signal_time` for entries, `exit_time` for exits. Representative lot = lowest (data branch, id); keep `n_lots`.
Draw 1,500 / 500 / 500 units with equal probability per unit (all of them if a leg has fewer): numpy `default_rng(2401)`, units sorted
by (date, symbol, o, clock, branch, id), draws in the order entry, stop, market, `rng.choice(N, n, replace=False)`, then one
`rng.permutation` = pull order. Write `sample.csv` and its md5 before the first request. Report lots -> units per leg.

**4. Clocks (journal facts: `signal_time` = broker created_at of the entry order; `entry_time`, `exit_time` = broker filled_at).**
- Entry: t0 = signal_time + 0.25 s. Workable as written.
- Stop exit: A21 amendment 7 exactly. Trigger = first eligible round-lot print at / through the journal stop in
  [max(entry_time, exit_time - 90 s), exit_time + 2 s]. Case a / b: t0 = trigger + 0.25 s (b falls to c if the paper exit beats the
  stop by > 0.02R). Case c (no trigger, or meta `stop_tight`): t0 = exit_time + 0.25 s. Report n per case; c cannot show paper's lag.
- Market exit: the exit order's submit time is not in the journal. Keep t0 = exit_time - 0.25 s, and the builder reports the
  quartiles of (entry_time - signal_time) = paper's own market-order lag. If its median is outside 0.25-1.0 s: [added] one line
  with t0 = exit_time - median lag + 0.25 s.
- Usable also needs t0 and t0 + 2 s inside the regular session of t0's own date (09:30-16:00 ET, 13:00 on 12-24). Locked or crossed
  quotes (spread <= 0) are left out and counted. Single-part lots only; target exits are not sampled.

**5. N2 was one-sided by construction: redefined.** "Same-direction by the quote rule" keeps only prints at or beyond the touch, so
its mean is positive whatever real orders cost. N2 = the FIRST eligible print (A5's condition list; odd lots kept) of <= 100 shares
in (t0, t0 + 2 s] whose price is on our side of the midpoint prevailing at the print (buy: above mid; sell: below; at mid: dropped).
One value per event. Report the share of events with such a print; the rest have no N2 (that is a selection toward busy names).

**6. Clustering: one design effect per leg is not enough, it grows with orders per session.** From the sample take
rho = (deff_obs - 1) / (m' - 1), floor 0, with deff_obs = session-bootstrap variance of the mean / (s^2 / n) and m' = sum(m^2) / sum(m)
over sessions (m = usable events in a session). For a check of S sessions: n = n0 x (1 - rho) / (1 - n0 x rho / S), with n0 the
unclustered size. If n0 x rho >= S, NO number of orders is enough in S sessions; sessions needed is at least n0 x rho. This is what
the 15- and 30-session bars are read against. 21 sessions (12-02..12-31) give a weak rho: show its 90% range and the sessions
needed at the upper end beside the point value. Symbol-day rho is a read-out; designs allow one order per symbol, leg and session.
Critical values: sessions are few, so use t with S - 1 degrees of freedom in place of z (or the simulation of item 9), and say which.

**7. Which gap the verdict is about (PREREG left it open: a design could pass on its easiest leg).** Verdict test = all market
orders pooled (entry + stop exit + market exit) in the mix a round trip gives: every entry brings its own exit, so legs cannot be
bought separately. Round trips needed = the pooled n / market orders per trip, with leg shares from the December units (A21:
stop 26.5%, market 54.7%, target 18.8% of lots; recount). Per-leg sessions are reported beside it with no bar (the stop leg will be
the slowest). Estimands, fixed: D1 = equal weight per unit. D2 = thirds of spread in bp at t0 (cut points from the usable entry
units, fixed), equal n per third, re-weighted to the Live shares of the thirds. D3 = the R-weighted ratio sum(o x move / risk) /
sum(spread / risk), tested through d = o x move / risk - gap x spread / risk. D3 is the one that matches A5's "a quarter of a
spread uses up the cushion", which is an R statement. All three are always reported. A PASS that D3 does not reach is written
"PASS in spread units only; R-weighted needs X sessions".

**8. PASS was close to automatic at x1 noise: one guard, bars unchanged.** The stand-ins have no execution noise at all (price
improvement, odd-lot and routing differences; N1 is exactly 0 whenever the quote does not move in L), so x1 is a floor, not an estimate.
PASS keeps its 15-session / -$500 / 90% bars at x1, and in addition must stay inside the PROMISING bars (30 sessions, -$2,000) at
**x2 noise**; if it does not, the verdict is PROMISING. Every headline carries the x2 number. FAIL and INFRA are unchanged.
Reason: fixes a known one-way error in the noise estimate; it does not move a bar.

**9. Stop rule.** Looks only after the close, at 25 / 50 / 75 / 100% of the planned SESSIONS (never inside a session). Boundary
z_k = c x sqrt(4 / k) on the session-clustered statistic, c solved numerically for an overall one-sided 5% (expect c near 1.73:
about 3.47, 2.45, 2.00, 1.73; compute it, do not copy it). Simulation = resampling whole sessions with replacement, all legs
together, 2,000 draws, seed 2401. If the simulated false-alarm rate at gap 0 is above 6%, say the rule is not usable as it stands.
Also report the one-sided 95% upper bound on the gap at the final look (what the owner would read if nothing is found), and
[no extra configuration] the share of runs stopped at each look.

**10. Dollars.** Per round trip of 1 share: the Live lot's P/L per share on the LR8 basis (`mcf.costs`), plus the assumed gap
(0, 0.10, 0.25 spread per market order) in dollars, plus real-account fees per sale rounded up as the public fee pages say. Also
the same at the lot's own Live share count. Short entries need a margin account and a borrow: give every sample size and dollar
figure for all signals and for long-only. Account rules (day-trade limits, minimum order, fractional handling) are marked
"public page, read on <date>"; where a page could not be opened, say so. Nothing here is a sizing or account proposal.

**11. Pull (safe, 2 requests per event).** PREREG's 2 requests do not cover quotes before and after t0 plus prints. Use:
- Quotes, 1 call: start = t0 - 30 s, end = t0 + 2 s, sort = desc, limit = 10000, feed = sip. Touch at t0 = latest valid quote
  (bid > 0, ask > 0, ask >= bid) at or before t0; none in the page = stale, unusable, counted. A page that ends after t0 = `trunc`:
  one extra page, else unusable.
- Trades, 1 call: entry / market exit [t0, t0 + 2 s]; stop [max(entry_time, exit_time - 90 s), exit_time + 4.25 s] (trigger and
  N2 in one call; this call comes first for stops). sort = asc, limit = 10000.
- A new script in this folder built on A21's `pull_size.py` (file lock, ONE process, one request at a time, resumable, request
  count in a state file). Gap between request starts >= 0.5 s (<= 120 / minute; the 150 allowed is not to be approached). 429 / 5xx:
  wait 60 s, 3 retries, then skip; 3 skips in a row or 5,600 requests: stop. Extra pages <= 2 per event, <= 150 in all.
  Refuses to start on a weekday 09:25-16:05 ET. Asserts every event date is in 2026-12-02..2026-12-31 and no request starts before
  2026-12-01. Host data.alpaca.markets only, GET only. A5's 48-thread runner is NOT used. Keys from the environment, never printed;
  error text is stored without headers. Scratch only in `_scratch/` (add the `.gitignore` first).

**12. Build gate and counting.**
- Journals: `git show <sha>:journal.db` of the 9 testing data branches (read only, never a checkout); record the commit of each.
  Gate: lots for 12-02..12-30 must equal A21's 7,681 (9 multi-part); state the 12-31 count; count null `signal_time` and risk <= 0.
  A mismatch = INFRA, stop before the pull. INFRA "fewer than 1,000 usable events" means usable ENTRY units.
- The 12: (1) N1 SD at 1 s, per leg and pooled; (2) rho / design effect; (3-6) the four sample-size cells; (7-9) D1, D2, D3;
  (10) fixed-n simulation; (11) 4-look simulation; (12) dollars. PREREG's listed lines (N1 at 0.25 / 2 s, N2, N3, noise x1.5 / x2 /
  x3, target side table) are counted as 9 "listed sensitivities". Added here: the paired stand-in (item 1), and the market-exit clock
  line only if item 4 triggers it. Anything else is [added] and counted by whoever runs it.

**13. Wording.** Every result line says: Live (Alpaca paper, run 1) against the SIP tape; stand-in noise, no real order sent; rule
changes in the window 12-02 ARENA (1R = 0.125% of equity) and 12-03 halt scale, 12-24 half day. A PASS means "a small real check
looks affordable on tape-based noise". It never means real costs are covered, and it is a proposal for the owner only.
