Educational only — not financial advice.

# GW18 EARNFAULT — measurement definitions

This is a fault diagnosis, not a setup test: no hypothesis to pass, no pass bar, **0 configurations**. The impact
definitions below were fixed in `impact.py` before it was run once; nothing was re-cut afterwards (the "without BHP"
line in NOTES is a data-quality note shown next to the full number, not a replacement for it).

- Lots: closed Live lots (journal run 1), all 10 accounts incl. Graveyard, R after costs (LR8 `cost_r_lr8`), sessions
  2026-12-02..12-17 (CONTROL, Nasdaq blackout working) and 2026-12-18..12-31 (FAULT, fallback).
- NASDAQ calendar = union of the live `earnings/<d>.json` files on `mcf-data` with `source: nasdaq` (11-20..12-17).
  Report dates only (no time of day); it covers report dates through 2026-12-23.
- `nas_e0` (reaction day): the symbol reports on the session or the prior session (time unknown, so both counted).
- `nas_b4`: a report date within ±4 weekdays (what the live ±4 blackout removes).
- `news_e0`: an Alpaca news release headline (results reported, quarterly wording, ≤ 2 symbols) published after the
  prior session's 15:55 ET and by 09:35 ET of the session. Noisy (foreign-ticker collisions); cross-check only.
- Sanity check required: CONTROL `nas_b4` must be 0 lots (the working blackout removed them).
