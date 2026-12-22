Educational only — not financial advice

# WB-QUEUE-1222 — notes (2026-12-22)

**Task:** prepare the ODPREP Workbench tune queue for promising, never-tuned testing-arena setups. This is research only: no config, assignments, ledger or seat changes were made.

**Result:** 6 never-tuned setups were shortlisted (live avg R > 0 and > 0 w/o best day). ETFDISP is not scorable. 5 went through the FIT screen (51 configurations).
4 copies were pre-registered (commit 6284b34c, before scoring): GEN-261028-06-WB1 and LD7-WB1/2/3. **0 of 4 pass**: each has 8-9 CHECK trades, below the 10-trade bar, and 3 of them also fail 2Y.
No seat-fill candidates. The WB2 hold is not a blocker (PREREG §0). No setup is down-day-only. GEN-261028-06 is down-heavy, and its 2Y record is carried by one day.

**Files:** PREREG.md (shortlist, method, deviations, pre-registered copies), QUEUE.md (the table), PROPOSALS.md, live.json,
split.json, screen.json, prereg.json, results.json, copies/ (research-only modules + stubs; no account loads them), code/.

**Data / engine:** lab frames were rebuilt from GET-only Alpaca SIP 1-minute bars (1,226 symbols, 0 failed; heavy pulls after 16:05 ET; the slow pre-close pull ran at 45 requests a minute).
The locked block was never requested, and 2025-03 is warm-up only. Raw-hit vs 1-minute check: 0 bad symbol-days. Module/stub parity: 8/8.
The engine is WB-TOP25-1216, with one fix: setups load under the live name, so H5V picks leg X for ULT-HV1, and copies pin the parent's leg.
The CHECK window ends 12-18 (no parent hit on 12-21).

**Next (suggestion):** re-run once the parents have about 15 live active days. LD7-WB1 (60-min time stop: 2Y PASS, worst day halved) is the one to re-check.
