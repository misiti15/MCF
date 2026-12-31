Educational only — not financial advice

# AMENDMENTS — A21 cost of size (pre-registration critic, 2026-12-31, written BEFORE any scoring; overrides PREREG.md where they differ)

Looked at before writing: code, A5's files, journal row counts, clocks, exit-reason counts, order sizes, which symbols have daily
volume data, and 6 plumbing requests (3 quote calls, 3 print windows; shape and size only). No cost-of-size number was computed.
The three readings (S, P10, M) and the 14 planned configurations stay.

**What is known beforehand (so the reader can judge the verdict).** A5 found that at 10x only 9.9% of the entry dollars sit beyond the
displayed quote. S charges one spread on that part only, and a spread is a small fraction of a stop distance, so S at 5x and 10x is
almost certainly far below the bar. P10 has no impact of our own and at 10x finishes within seconds in most names. So the two tape
readings were close to an automatic PASS, and FAIL (both S and P10 above the bar at 5x) could not happen. Amendments 2, 4 and 6 fix this.

**1. Window facts (counted now).** 7,681 lots, 20 sessions (12-02..12-30), 208 setups, 9 accounts. Exits: flatten / time stop / SPY exit
4,203 (54.7%), stop 2,032 (26.5%), target 1,446 (18.8%). 9 multi-part exits. Median order 5 shares, about $460.
Journals are frozen at these data-branch commits: mcf-data 04933b4061, -testing eeedf49b74, -testing2 1541877895, -explore1 e662cba4b8,
-livelab b9425e4401, -testingd f8db6fbebe, -testinge ee00564de1, -testingf 50c8ac40a7, -gen ded84b7cd1. Run 1 only.

**2. The yardstick was too generous: 0.029R becomes 0.021R.** Only entries and stop exits are priced here. A5's +0.029R also holds the
cushion earned on flatten / time exits (not priced here) and the small shortfall on targets. Using it would let legs we do not price
pay for the legs we do. REF = A5's own leg cushions from 12-02 (same rulebook as this window):
REF = 0.0086 (entry) + 0.0482 (per stop exit) x 0.2645 (stop share, 2,032 / 7,681) = **0.021R per trade**. Fixed now.
Every place PREREG says 0.029R, read 0.021R. The 0.029R line is still drawn on charts, labelled "whole-trade cushion (A5)".
Reason: 54.7% of trades end in a market order (most at 15:55-15:56, all accounts at once) that would also be 5x-25x bigger. That leg is
NOT measured (request budget). Every headline must say "entry and stop legs only; flatten / time exits not priced; targets are limit
orders whose fill chance at size is not priced".

**3. Signs and exact formulas.** q = Live shares, Q = k x q, k in {1, 5, 10, 25} (50 for the one S line). o = order direction:
entry o = side; stop exit o = -side. risk = |entry - stop| from the journal ($ per share; the same at any k, so R keeps its meaning).
bid, ask, sizes = NBBO at t0 (item 7); spread = max(ask - bid, 0.01); mid = (bid + ask) / 2.
- **S.** D = displayed shares on the side we take (ask size if o = +1, bid size if o = -1; Alpaca quote sizes are shares).
  x_k = max(0, Q - D) / Q. S_k = x_k x spread / risk. **Extra S(k) = S_k - S_1.** S_1 is shown on its own.
  S is a one-level reading, not a bound: the top quote hides size at other exchanges (too harsh) and says nothing about the price
  two levels down (too kind). Do not call the three readings "lowest to highest"; the order is not known.
- **P10.** Eligible prints with time in (t0, t0 + W], in time order; child fill = min(0.10 x print size, shares left), fractions allowed.
  If shares are left at the end, they are priced at the last eligible print + o x spread (mid if there was no print).
  PREREG priced that rest at the last print with no penalty, which hides the very names where size does not fit.
  V_k = share-weighted price of all Q. D_k = o x (V_k - mid) / risk. **Extra P10(k) = D_k - D_1.**
  The "half spread per child" is dropped from the formula: it is the same at every k and cancels, and prints already sit at bid or ask.
  Always report next to P10: share of events and of shares not done in W, and median seconds to finish, at each k.
- **M (model).** sigma = atr_pct / 100 and ADV = avg_volume (shares) from universe.csv on mcf-data at the commit above (built 12-30
  before the open, 20 days to 12-29; mcf-data-gen's file for a missing symbol). P = journal entry price (entry leg) or exit price (stop leg).
  **Extra M(k) = sigma x P x (sqrt(k x q / ADV) - sqrt(q / ADV)) / risk.** So M(5) = 0.572 x M(10) and M(25) = 1.850 x M(10): one configuration.
  Inputs exist for 99.8% of traded names (7 symbols missing: counted, left out of M). No Alpaca daily pull is needed or allowed.
  Say with it: ATR is about 1.3-1.6x the usual daily volatility (reads high); the 20 days overlap the window; the rule was fitted on
  orders far larger than ours; it would also charge flatten exits, which are not in it here.
- **Per trade.** Each reading: Total(k) = entry mean + 0.2645 x stop mean (per stop exit). Legs always shown separately.

**4. The k = 1 check row was empty: replaced.** P10's "extra" subtracts k = 1, so its k = 1 row is zero by construction and checks nothing.
New checks, on the sampled entries, weighted:
- C1 (clocks, sides, joins): mean of side x (far side of the NBBO at t0 - paper entry price) / risk must be within +-0.005R.
  A5 measured this at about 0.000-0.001R.
- C2: S_1 must be <= 0.005R (A5: 0.3% of entries above the quote at 1x).
- D_1 (entry and stop) is reported with its range. It is the "do our orders chase" reading at 1x, not a pass / fail check.
**INFRA** = fewer than 1,500 usable entries, or C1 or C2 fails, or the pull stops before 80% of the sampled events are done.

**5. Sample: same seed, different shares (budget and precision).** PREREG's sample is 4,096 events = about 8,200 requests, over the 7,000
target, and its equal caps make the weights very uneven (worth about 1,580 entries and 430 stops). Replace with:
- Entries: per setup n = min(N, max(20, ceil(0.10 x N))). 2,833 entries (worth about 1,500 equal-weight ones). 85 setups get >= 20.
- Stop exits (single-part, exit_reason = stop): per setup n = min(N, max(2, ceil(0.22 x N))). 593 stops (worth about 520).
- Draw: numpy default_rng(2112); setups in sorted id order; inside a setup the lots sorted by (data branch name, journal id); all
  entry draws first, then all stop draws, each `rng.choice(N, n, replace=False)`. Write the sample file before the first request.
- Weight = N / n of the setup, per leg; if a sampled event is unusable, N / (usable n) for that setup; a setup with none usable is
  dropped and counted. Report the equal-weight-equivalent sample size.
- The pull works through the events in one seeded random order (`rng.permutation` after the draws), so a pull that is cut short is
  still a fair sample.

**6. Verdict rule (REF = 0.021R; entry + stop legs; pooled, weighted).**
- Upper bound = the larger of (a) the 95th percentile of 2,000 session-bootstrap means (whole sessions, all accounts and both legs
  together, weights fixed) and (b) estimate + 1.729 x leave-one-session-out standard error (20 sessions are few).
- **PASS:** at 10x the upper bound is < REF on both S and P10, AND the model reading M at 10x is < REF, AND fewer than 5% of entry
  shares are left undone by P10 at 10x. Reason for the M clause: it is the only reading with our own impact in it; without it PASS was
  close to automatic. If M covers < 95% of events, the verdict is at most PROMISING.
- **FAIL:** at 5x the P10 point estimate is >= REF. (S is dropped from FAIL: A5's numbers show it cannot get there.) The model can
  block a PASS but can never cause a FAIL.
- **PROMISING:** everything else.
- Also shown, no verdict: the largest k in {5, 10, 25} at which each reading stays below REF; the result leaving out each session in
  turn (worst and best); the weighted share of entries whose own S extra at 10x is >= REF.
- Wording: PASS means "the tape-visible cost of 10x is smaller than the paper cushion on these two legs". It never means size is safe:
  no real order was sent, and A5 showed the cushion itself is partly built in because paper copies the quote. Not a sizing proposal (rule 26).

**7. Clocks and requests (2 per event, tested with 6 requests today).**
- Entry: t0 = signal_time + 0.25 s. One trades call [t0, t0 + 300 s], then one quotes call.
- Stop exit (A5 amendment 3, unchanged): one trades call [max(entry_time, exit_time - 90 s), exit_time + 303 s]. Trigger = first
  eligible round-lot print at / through the journal stop up to exit_time + 2 s. (a) trigger at or before the paper exit: t0 = trigger
  + 0.25 s. (b) trigger after the paper exit: the same, unless the paper exit beats the stop by > 0.02R, then (c). (c) no trigger, or
  meta `stop_tight`: t0 = exit_time + 0.25 s. Then the quotes call. Report n and the stop-leg mean by case.
- Quotes call: start = t0 - 600 s, end = t0, sort = desc, limit = 10, feed = sip; use the first quote with bid > 0, ask > 0, ask >= bid.
  None = event unusable, counted. Keep time, bid, ask, both sizes, age.
- Trades call: sort = asc, limit = 10000, feed = sip. Eligible = A5's rule (drop conditions 4 5 6 7 9 B C G H L M N P Q R T U V W Z;
  odd lots kept and flagged). Keep per print: seconds from t0, price, size, odd-lot flag, exchange.
- W = min(300 s, time from t0 to the close: 16:00 ET, 13:00 on 12-24). W < 30 s: no P10 for that event (counted), S kept.
- A second page only if the first ends before the 25x order is done at 10% (or, for stops, before the trigger window ends); at most
  2 extra pages per event and 150 in total; still short = `cut`, out of P10, counted.
- One process, one request at a time, >= 1.25 s apart (<= 48 / min). 429 or 5xx: wait 60 s, retry up to 3 times, then skip the event.
  Three skipped events in a row, or 7,000 requests: stop and report. Planned: 3,426 events = 6,852 requests + <= 148 spare.
- A5's puller refuses to run in market hours and uses 48 threads: reuse its `get`, eligibility set and trigger logic only.

**8. "Can carry size" list: three labels, not two.** With 20-25 trades the P10 number of one setup is mostly noise, so a yes / no list
would be a coin toss near the line. For the 85 setups with >= 20 sampled entries (86% of all lots), entry leg, 10x, REF_entry = 0.0086R:
- **can carry:** S upper bound < REF_entry, P10 point estimate < REF_entry, and M < REF_entry.
- **cannot carry:** S point estimate >= REF_entry, or the P10 lower bound >= REF_entry, or M >= 2 x REF_entry.
- **unclear:** the rest. Show n, all three numbers and the P10 range; no setup is judged, promoted or demoted from this.
The splits by kind of name (price, dollar volume, spread / stop, time, side, account) are the main "who can carry" result.
"Dollar volume of the minute" = dollars of eligible prints in (t0, t0 + 60 s]; it is measured after our order time and says so.

**9. Smaller points.**
- Same-symbol, same-minute line: Q = k x the Live shares of ALL lots in the 9 accounts (sampled or not) with that symbol, order
  direction and clock minute (signal_time for entries; exit_time and exit_reason = stop for stops). Cost per own share.
- The headline is never trimmed. Allowed as [added], no verdict: one line without quotes > 5% wide or > 30 s old.
- P10 counts off-exchange prints as volume we could join. That is kind to us; say so.
- Waiting for a fill also changes the trade itself (the target or stop may be reached first). Not modelled; say so.
- Rule changes in the window, to print with every table: 12-02 ARENA (1R = 0.125% of equity), 12-03 halt scale; 12-24 was a half day.
- `_scratch/` is now ignored by a `.gitignore` in this folder (it was not ignored before).

**Configurations: still 14 planned** (6 headline + 8 secondary, as in PREREG). The checks C1 / C2 / D_1, the not-done shares, the
leave-one-session-out line and the three-label list are read-outs of those 14, not new configurations. The wide / stale line is [added] = 15.

Educational only — not financial advice
