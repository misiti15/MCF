Educational only — not financial advice.

# OV-05 "Consensus signals" — pre-registration (written 2026-12-08 before any score)

Question: when setups from 2+ DIFFERENT families signal the same symbol and side within W minutes (any account), is the
trade better than a lone signal? If yes it is a *confidence score* for existing signals, not a new setup.

## Data (read-only, no config / ledger change)
- **Live**: closed lots (journal run 1) of all 10 accounts, sessions 2026-11-02..2026-12-07, R after costs on the LR8
  basis (`mcf.report.c20.read_journals` -> `mcf.costs.cost_r_lr8`); identical setup|symbol|date|entry-minute counted once.
- **What-if (simulated)**: the runner's what-if run (run kind `whatif`, PaperRunner.what_if) for skipped / rejected live
  signals, R after LIVE-L costs (`mcf.report.missed_whatif.livel_r`, = research LR8 basis). Rows skipped for
  shortability ("not shortable", "ETB", "HTB", "borrow") are dropped (the trade could not exist). Kept SEPARATE from Live;
  never blended into one number.
- **Signal pool** for counting consensus: every live lot (entry minute) + every skipped live signal (signals table run 1,
  status skipped) + every what-if row (signal minute), all accounts, deduped by setup|symbol|side|minute.
- Rule changes inside the window: ARENA (2026-12-02: one rulebook, 1R = 0.125%, -2R per-setup stop everywhere),
  HALT-SCALE-1202 (2026-12-03). Results also shown split before / from 12-02.

## Definitions
- Family (primary, "coarse"): the setup id's first token (before the first "-"), with trailing digits / variant letters
  removed: CWT04..CWT14 -> CWT, RW1..RW7/RW3S/RW6G1 -> RW, NS1..NS5/NS3V1 -> NS, MF1..MF5 -> MF, ST1..ST8/ST7Q -> ST,
  LD1..LD8 -> LD, IDX1..5 -> IDX, NM/NM1 -> NM, L3 -> L3, GEN -> GEN, ULT -> ULT, LIQ, BEG, SR, ETFDISP; underscore names:
  heat_fade_long/short -> heat_fade, exhaustion_short -> exhaustion, orb20/orb20_a -> orb, intraday_momentum -> intraday_momentum.
  Sensitivity ("fine"): `mcf.research.shadow_calib.family_of` (first token: CWT14 != CWT09).
- Consensus count k for a signal of setup s on symbol X, side d at minute t: number of distinct families (own included)
  with a pool signal on X, side d, in [t - W, t] (backward only = known at decision time). Classes: lone (k = 1),
  2-family (k = 2), 3+-family (k >= 3). Threshold 2 = consensus k >= 2 vs lone; threshold 3 = k >= 3 vs k <= 2.
- Conflict: an opposite-side pool signal from a different family on X in [t - W, t].
- Descriptive only (not a decision config): symmetric window [t - W, t + W].

## Grid (pre-declared, every cell reported)
Windows W in {5, 15, 30} min x thresholds {2, 3} x family {coarse, fine} = 12 cells per source x 2 sources (Live,
What-if) = 24, + conflict 3 windows x 2 sources = 6, + symmetric descriptive 3 x 2 = 6. Total 36 configs.
Primary cell: Live, W = 15, threshold 2, coarse.

## Metrics per class
n, setup-days, days, avg R, total R, avg R w/o best day, best-day share, day-clustered t (per-day mean), avg R w/o top 2
days; and the key test: **within-setup lift** = R minus the setup's own mean R in that source (removes "consensus trades
just come from better setups"), averaged per day, day-clustered t. Baseline = lone signals (and the setup's own mean).

## Verdict rule
PASS: primary cell within-setup lift (consensus - lone) >= +0.05R with day-clustered t >= 2, same sign in What-if, and
consensus avg R w/o best day > lone avg R w/o best day. PROMISING: lift >= +0.05R in one source (t >= 1.5) and same sign in
the other. FAIL: lift <= 0 in the primary cell of both sources. Otherwise INCONCLUSIVE.

## 2-year backtest check
Only if per-setup trade lists across >= 2 families exist on disk for the 2-year backtest; otherwise reported as not
available (no new simulator, ENG1-A).

## Guardrails
A consensus score used to stack size or to cap/gate entries falls under CLAUDE.md Primary compatibility (stacked
same-bet exposure) and rule 26 (sizing tilts, cross-setup entry caps, gates on proven setups): analysis only; any use needs
the owner. 12-07 pile-up evidence (owner inbox 2026-12-07: CWT14-failbrk-orl-p10-long-WB5 19 lots -10.80R, GEN-261205-04
26 lots -8.06R, ...) is about same-setup lot stacking; this study reports how much R sits in multi-setup same-name stacks.
