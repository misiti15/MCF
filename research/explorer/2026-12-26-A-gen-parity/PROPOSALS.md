Educational only — not financial advice

# A13 proposals (nothing applied; for the coordinating session)

1. **Report-only note.** Wherever Generator-account setups are compared with Testing A-H by active days or trades, say that since 12-03 the two run different daily stops: fixed -20R halt and
   closed-R setup stop there; no fixed halt, and open losses counted, in Testing A-H. Signal-days are comparable, trades are not. This is not a proposal to change the halt.
2. **Shadow lane: check before counting.** Testing A's lane had a signal on 43 of 82 GEN setup-days on which Live signalled (12-02..12-22). Until topic A59 explains it, treat a silent lane day as "unknown", not "no signal".
3. **Housekeeping check.** `mcf/execution/session.py:129` builds its list with `for s in st.get("symbols", [])`. With `symbols: module` that yields single letters. First confirm by running it and see
   whether any ETF setup reads that profile. If a fix would change which trades are taken, it is a strategy change and needs the usual route.

No backlog lines. No setup, seat, gate or halt change is suggested.
