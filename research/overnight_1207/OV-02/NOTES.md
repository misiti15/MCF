Educational only — not financial advice.

# OV-02 "Does form persist?" — FAIL (form does not persist; whole record and weekly refresh stay)

Pre-registered in PREREG.md (commit 2547a07cfd). 12 look-back x horizon configs + 2 event studies = 14.
Script: form.py (reuses OV-01/common.py loader = mcf.report.c20.read_journals). Output: results.json / results_raw.json.

Spearman rank correlation of a setup's avg R per trade over the look-back with its avg R over the next sessions,
per decision date, clustered by date:
| look-back | Live next 1 (IC, t) | Live next 5 | 2-yr next 1 | 2-yr next 5 |
|---|---|---|---|---|
| 1 session | 0.010, 0.2 | 0.021, 0.3 | 0.029, 1.5 | 0.012, 0.4 |
| 3 | 0.010, 0.3 | 0.018, 0.3 | 0.000, 0.0 | 0.022, 1.2 |
| 5 | 0.012, 0.5 | 0.004, 0.1 | 0.003, 0.3 | 0.002, 0.1 |
| 10 | 0.009, 0.4 | 0.013, 0.2 | 0.009, 0.8 | -0.010, -0.5 |
| last week | 0.036, 1.0 | 0.036, 0.5 | 0.000, 0.0 | -0.010, -0.5 |
| whole record | 0.004, 0.2 | 0.019, 0.4 | 0.007, 0.6 | -0.011, -0.6 |
Shuffled features give the same magnitude (|IC| <= 0.04). No look-back beats the whole record with t >= 2.

Events (next traded session vs the setup's own average, per trade, date-clustered):
- after a -2R day: Live +0.027 (t 0.8, 977 events; latch truncates these days), 2-yr -0.060 (t -3.9, 3,207 events).
- after a +5R day: Live -0.053 (t -0.7, 216 events), 2-yr -0.111 (t -4.4, 1,003 events).
No hot hand. The 2-year "worse after a big day of either sign" is probably market-volatility clustering; acting on it
would be a per-setup filter / sizing tilt (GUARDRAILS, rule 26) - analysis only, owner must approve.

Plain conclusion: session-to-session setup results are mostly noise around a slowly-moving average; no look-back
from 1 session to the whole record predicts the next 1-5 sessions. Weekly refresh is enough; don't chase recent form.
Caveats: live 44 sessions (H5 = 7 dates); 2-year = 58 survivor setups, many mined on the same history.
