Educational only — not financial advice

# A24 PREREG: real-fill check, design only (Explorer-A, 2027-01-01, written before any pull or score)

**Nothing in this study places, changes or cancels an order. It designs a check the owner may or may not ever run.**

## Question
Paper fills copy the quote (A5), so paper cannot say what a real market order costs. A5: the LR8 cushion (+0.029R per trade) is gone
if a real order costs about a quarter of a quoted spread more than the quote. How many small real orders, in which names and hours,
would tell an extra cost of **10%** or **25% of the quoted spread** from zero, at what dollar risk, and with what stop rule?

## Definitions (fixed)
- **o** = order direction (+1 buy, -1 sell). **touch** = the NBBO side the order takes (ask for buys, bid for sells). **spread** = ask - bid at t0.
- **t0** = entry: `signal_time` + 0.25 s (A5 headline). Market exit: journal `exit_time` - 0.25 s. Stop exit: A5's trigger rule
  (first eligible round-lot print at / through the journal stop), else the quote at the paper exit.
- **g** (what a real check would measure per order) = o x (real fill - touch at t0) / spread. Positive = worse than the quote.
- No real fills exist, so the order-to-order noise of g is estimated from the tape by three stand-ins:
  - **N1 quote drift (PRIMARY, L = 1 s):** o x (touch at t0 + L - touch at t0) / spread. Sensitivity L = 0.25 s and 2 s.
  - **N2 prints:** o x (price - touch at t0) / spread for same-direction prints (quote rule) of <= 100 shares in (t0, t0 + 2 s].
  - **N3 paper:** o x (paper fill - touch at t0) / spread (the floor a paired design would subtract).
- Also in R: the same numerators divided by the journal risk per share (`abs(entry - stop)`), so "25% of a spread" has an R value per stratum.
- Usable event: quote at t0 not older than 30 s, spread > 0 and <= 5% of price (A5's `wide_stale` rule), regular session.
  Values clipped at the 0.5 / 99.5 percentiles for SDs (report unclipped too).

## Data
- Source: **Live** (Alpaca paper, run 1) lots of the 9 testing accounts (A-H, Gen), sessions 2026-12-02..2026-12-31, single-part lots,
  against **SIP** quotes and prints (GET only, feed=sip). Graveyard not used. LR8 (`mcf.costs`) wherever an R result is cited.
- Rule changes inside the window: 12-02 ARENA (1R = 0.125% of equity, one rulebook), 12-03 halt scale; 12-24 half day.
- Fixed random sample, seed **2401**, drawn before the first request: 1,500 entries + 500 stop exits + 500 market exits
  (flatten / time stop / SPY exit), equal probability per lot within each leg. At most 2 requests per event (+ <= 150 extra pages).
- The locked block 2024-11-01..2025-02-28 is not read (no data before 2026-12 is read at all).

## Scored configurations (12 planned; anything else is marked [added] and carries no verdict)
1. Noise: SD of N1 (L = 1 s) per leg (3), plus the pooled order-weighted SD. Sensitivities N1 at 0.25 s / 2 s, N2, N3 are reported, not verdict-bearing.
2. Clustering: design effect from session and from symbol-day clusters (one number per leg, session-clustered bootstrap, 2,000 draws).
3. Sample size for a one-sided 5% test of mean g = 0 against 0.10 and 0.25, power 80% and 90% (4 cells), fixed-n, with the design effect.
4. Three designs for "which names and hours": **D1 mirror** (every k-th Live signal as it comes), **D2 equal by spread third**,
   **D3 weighted to where a quarter-spread costs the most R** (spread / stop distance). Each gives orders and sessions needed.
5. Stop rule: fixed-n against a 4-look O'Brien-Fleming-type rule, simulated by session bootstrap with a true gap of 0, 0.10, 0.25:
   false alarm rate, power, average orders at the stop.
6. Dollar risk: 1 share per order (and the smallest order a live account accepts, if different), P/L per share from the Live journal,
   fees at LR8 rates; 5th-percentile and worst cumulative result over the needed orders (session bootstrap); account needs stated apart.
- Noise-multiplier sensitivity x1.5, x2, x3 on every sample size (real-order noise may exceed the stand-ins). [reported, no verdict]
- Targets (limit orders): fill-or-not is a yes / no question with its own sample size; reported as a side table only.

## Verdict rule (for the 25% gap; the 10% numbers are reported without a bar)
- **PASS:** some design finds a 0.25-spread gap with >= 90% power (one-sided 5%, clustering in) within **15 sessions** (the rehearsal length
  in the path-to-live gate) and a 5th-percentile cumulative result no worse than **-$500**, the verifier's own code agrees on the order
  count within 25%, and the skeptic finds no fatal flaw.
- **PROMISING:** feasible within 30 sessions or -$2,000, or PASS numbers but verifier disagreement above 25% / a skeptic limit that the noise-multiplier table covers.
- **FAIL:** more than 30 sessions or worse than -$2,000 at x1 noise.
- **INFRA:** fewer than 1,000 usable events, or the quote data cannot be pulled.
- If the build does not reproduce the Live lot count of the source journals, the run STOPS as INFRA before scoring.

## Known limits, stated before the numbers
- Stand-ins are not real orders: no queue, no routing, no price improvement or odd-lot handling. One-share orders say nothing about size (A21).
- A real check is real money: it is only ever a proposal for the owner (PROPOSALS.md). No guardrail topic (rule 26): this is not a latency, streaming or limit-entry project.
- Account rules (day-trading limits, margin for shorts, fractional shares) are read from public pages and marked as such.

## Process
Critic amends this plan (AMENDMENTS.md) before the pull. Builder makes the event table. Tracks: T1 noise, T3 names and hours, T4 dollars and account
rules, then T2 sample size and stop rule. Verifiers use their own code. One skeptic tries to break the conclusion. Every configuration tried is counted.
