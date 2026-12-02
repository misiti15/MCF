# STEADY_1201 round 12: frozen rows re-scored under the round-11 cost proposal

Educational only — not financial advice.

Information only, no tuning, 0 configs tried (cumulative about 3,133,615). P11 is a proposal; `mcf/costs.py`, LIVE-L and the ledger are unchanged.

**Result: no frozen row from any steady_1201 round passes strict or SOLID under P11-hi (deciding view) or P11-pt.** 64 row × split cells from rounds 4, 6, 7, 8, 9 and 10 were re-scored exactly from committed trades. The LIVE-L column reproduces every original R and t. Best under P11-hi: 1/7 strict (always "beats random p95"), 0/5 SOLID. Deflated Sharpe 0.000 everywhere. Full tables: `out/tables.md`; approximate shifts for mechanism / round 3 / neutral: `out/approx12.json`.

- Nearest: R10B CHECK −0.004R (t −0.18), 44 % green days; −0.043R on T2.
- The double-count only moves rounds 9-10 (−0.008 to +0.016R). At narrow widths (rounds 4, 6, 7, 8) a flat 16 bps P11-hi charge costs more than LIVE-L.
- Live/gate code does not use LIVE-L (gates.py, CF filter and mcf/costs.py use production / LR8 cost). About 43 research scripts outside steady_1201 use `cells_live.json` with possible leg-2 exposure at wide stops (gapnews_1127, pairs_1127, opendrive_1127, movehunt_1127, qqqopen_1127, idxdip_1127, turns_1130, and others; forward shadows in research/forward/). Listed only; nothing changed.

Rule-change context: LR8 fees live 2026-11-12 (inside CHECK). P11 parameters come from fills 2026-10-06..12-01, a window that includes Primary size ~$5k → ~$4k (10-28), CF (10-30), LR1/LR7 (11-12), TSZ1 (11-17), recorded quotes (11-18), U9-TGT (11-19), stop rounding (11-20) and BRAKE-BURST (11-23).

Report written by the main session from the round-12 agent's hand-back (commit 55033ca6f9).
