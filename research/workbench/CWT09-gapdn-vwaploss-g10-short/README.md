# Workbench: Gap-Down VWAP Loss Short (10% gap) (`CWT09-gapdn-vwaploss-g10-short`)

Teardown copies of `CWT09-gapdn-vwaploss-g10-short`: each is a brand-new setup (new id, parent link). The original is
never edited. Copies are research only until placed per research/workbench/RULES.md. Educational only — not financial advice.

## Log
- 2026-11-16 `-WB1`: P9 + signal-bar close below the day open (fromOpen < 0). PASS.
- 2026-11-16 `-WB2`: P9 + a 5-minute close above VWAP during 09:35-10:30 (a real bounce, not a wick). PASS.
- 2026-11-16 `-WB3`: WB1 + WB2. PASS.
- 2026-11-16 `-WB4`: WB1 + WB2 + P2 min_adv $1M -> $20M. PASS, recommended (replay -0.139 -> +0.041R, 2-year +0.079 ->
  +0.134R after costs); pending for Testing E after the close, not applied. 54 configs counted. RESULTS.md.
- 2026-12-04 `CWT09-gapdn-vwaploss-g10-short-WB5`: `spy_exit_pct` None -> 0.3 - WB-TOP30-1204: SPY exit: out when SPY moves 0.3% against the lot. Status: research only; next: backtest.
- 2026-12-04 `CWT09-gapdn-vwaploss-g10-short-WB6`: add a 1R trail once +1R (trail_r 1, trail_after_r 1). Status: research only; scored in WB-TOP30-1204.
- 2026-12-04 `CWT09-gapdn-vwaploss-g10-short-WB7`: `spy_exit_pct` None -> 0.3 - WB-TOP30-1204: SPY exit: out when SPY moves 0.3% against the lot + add a 1R trail once +1R (trail_r 1, trail_after_r 1). Status: research only; next: backtest.
