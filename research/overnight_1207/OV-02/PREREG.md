# OV-02 "Does form persist?" — pre-registration (written 2026-12-08 before any scoring)

Educational only — not financial advice. Research only.

Question: how fast does setup quality change — does a setup's recent R predict its next 1 / 5 sessions, and which
look-back predicts best (sets the picker's refresh cadence and look-back for OV-01 / primary_candidates)?

Data: (A) Live — closed live lots of all 10 journals (run_id=1, LR8 R after costs, identical signals once,
mcf.report.c20.read_journals), 2026-10-06..2026-12-07 (44 sessions). (B) 2-year backtest — WB-TOP30-1204 parent run
(bench10 engine, LR8 + borrow, testing book), 58 setups, 427 sessions, locked block absent.

Unit: setup x session (sum R, trades). For each decision session d (after the close of d) and each setup:
- feature = avg R per trade over the look-back window ending at d, needing >= 3 trades in it.
  Look-backs (market sessions): L1, L3, L5, L10, last calendar week (Mon-Fri week containing d, through d), and ALL
  prior (expanding whole record = the reference).
- target = avg R per trade over the next H sessions (H = 1, 5), needing >= 1 trade.
Grid: 6 look-backs x 2 horizons = 12 configs; + 2 event studies = 14.
Scores per config: cross-sectional Spearman rank correlation per decision date (needs >= 8 setups), mean IC and t over
dates (H = 5 uses non-overlapping decision dates every 5th session); quintile spread = top-minus-bottom quintile
forward avg R per trade, mean and t over dates (day-clustered by construction). Base rate: IC = 0, spread = 0 (and a
shuffled-feature check).
Event studies (Live and 2-year): after a setup-day with closed R <= -2R ("latch day") and after a +5R day, the setup's
next traded session avg R per trade minus the setup's own whole-record avg R per trade (excluding that next session);
mean over events, clustered by date (mean of per-date means, t over dates).
Rule changes inside the live window: ARENA 2026-12-02 (-2R per-setup stop on closed R in every account, so latch days
are truncated from then), HALT-SCALE-1202 2026-12-03; before 12-02 the -2R latch ran only in some accounts.
Conclusion form: "setup quality changes over about X sessions; refresh the pick every Y with look-back Z".
Decision: a short look-back "beats" ALL-prior if its IC is higher on BOTH sources with t of the IC difference >= 2 on
the 2-year source; otherwise the whole record remains the better guide.
