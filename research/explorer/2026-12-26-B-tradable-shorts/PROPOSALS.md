Educational only — not financial advice

# B13 proposals (nothing here changes a setup, filter, cap, exit or seat)

- **Testing-admission candidates:** none. Both survivors failed on the older years.
- **Proposed decision (process, for the owner):** show a **"2021-2024 check"** beside every new Setup Generator pick: its average R after costs on those years, on easy-to-borrow shares with a next-minute fill. Information only, never a pass mark on its own (rule 26).
  Why: the 111 pool shorts went from +0.080R published to −0.128R there, and only 3 of 111 stayed above zero. Cost: one stored set of older bars (about 1.7 GB) and about 20 minutes per batch. Recommended: yes.
- **Before any POOL1222 short is seated:** show its OLD result from `results/t3_rules_old.csv` next to the pool number. None has a seat today.
- **For anyone quoting a pool number:** add the equal-day average. On the recent years 101 of 111 are negative on it.
- **Housekeeping:** some recent bar packs mix split bases (SNDK; also BITO, QID, RWM), which creates false gaps. Worth a check on the pack builder.
- **Rule 31:** `mcf/research/generator/data.py sim` has no next-minute fill or gap-through-stop option. Adding both (default off) would remove the need for private simulators like this one.
- **Backlog line, record only:**
  `{"id": "b13-tradable-pool-shorts", "title": "Re-score the 111 GEN-POOL-1222 shorts on easy-to-borrow shares and on 2021-2024", "kind": "setup", "status": "failed", "evidence": "research/explorer/2026-12-26-B-tradable-shorts/NOTES.md: 0 of 2 survivors and 0 of 7 idea types pass; 111 rules average 0.000R before and -0.128R after costs on 2021-01..2024-09 (day t -6.7)"}`
