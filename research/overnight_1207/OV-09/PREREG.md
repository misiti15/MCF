Educational only — not financial advice.

# OV-09 "Borrow signals" — pre-registration (written 2026-12-08 ~04:00 ET, before any outcome was scored)

Research only: no config / setup / ledger change, no orders (Alpaca market-data GET only). Locked block 2024-11-01..2025-02-28
is outside every dataset here (all data is 2026-10..12) and asserted absent.

## Data that exists (checked before scoring)
- `mcf-data-borrow` branch (PRE1 recorder): only **7 days** (11-04, 11-05, 11-27, 11-30, 12-03, 12-04, 12-07) — the
  recorder was dead 11-06..11-25 (OPS-PRE1). Too short on its own.
- `universe.csv` git history on `mcf-data`: **40 daily snapshots 2026-10-07..12-07** with `shortable` / `easy_to_borrow`
  for the whole live universe (~4,700-5,200 names; shortable == easy_to_borrow on ~every row). Built 08:4x-10:00 ET,
  i.e. known before the 09:50 first entry. This is the flip history used (39 snapshot pairs, ~5,000 ETB->HTB and
  ~5,000 HTB->ETB flips: Alpaca's list churns ~130 names a day each way).
- Live journals run_id=1 (10 accounts) and the what-if run (runs.kind='whatif'): **13,234 ETB-blocked short signals,
  44 sessions 2026-10-06..12-07**, each priced by the what-if engine.
- Daily bars (Alpaca SIP, split-adjusted, market-data GET) for the snapshot names, 2026-10-05..12-07.

## Questions and pre-declared configs (10 in total)
Q1 — does a flip predict the move? Event = name's ETB flag differs between snapshot day b-1 and snapshot day b
(consecutive snapshots). Two directions × three horizons = **6 configs**:
  - dir A: ETB -> HTB (lost borrow); dir B: HTB -> ETB (regained)
  - h1: day b open->close (the session the flip is known for; MCF enters >= 09:50, daily bars give open->close only —
    labelled); h2: close b -> close b+1 (next day); h3: close b -> close b+2.
  Base rate / control = names ETB on both days (for A) or HTB on both days (for B), **matched** by snapshot day ×
  atr_pct quintile × prior-day return quintile (b-2 close -> b-1 close); effect = flip mean − matched-control mean per
  day, then day-clustered t over days. Also reported (not a config): share of h1 with high/open >= +10% ("squeeze").
  A "pass" for a short-side signal = dir A h1 or h2 effect >= +0.30% with day t >= 2.0 (|t| for either sign).
Q2 — live short setups in recently flipping names. Live run_id=1 closed lots, side = short, LR8 R. Flag "recent flip" =
  the name's ETB flag changed at least once in the last N snapshots up to and including the trade day. N ∈ {5, 10}
  = **2 configs**. Effect = within-setup difference (flag − no flag), weighted by flagged lots; day-clustered t on
  daily flagged-minus-unflagged means. Longs reported as a sanity row only.
Q3 — is the ETB block stable protection? (a) the 12 blocked-audit windows' "not shortable/ETB" net R (as audited, fixed
  audit cost model) — table; (b) rebuilt per session from the what-if run, **first signal per setup/symbol/day** (U9-ETB
  from 11-19 journals one row per setup/symbol/day; before that refires repeat), net R with the audit cost model
  (0.01+1bp entry, 0.01+1bp non-target exit, +0.02 stops) = **1 config**; stability = share of sessions where the block
  saved R (net < 0), day t, best-save-day share, saved R without the top 2 days, by account and ETF vs stock.
Q1b — inside the setups: ETB-blocked what-if shorts vs the same setup's taken live shorts on the same days (gross R,
  different engines: what-if engine vs live paper fills — labelled) = **1 config**.

Honesty: no borrow fee data exists (Alpaca gives flags, not rates) — a blocked short "saving" R ignores that it could not
be borrowed anyway. Rule changes inside the window: U9-ETB bulk list 11-19, LR8 11-12 (re-costed), ARENA 12-02,
HALT-SCALE-1202 12-03.
