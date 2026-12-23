Educational only — not financial advice

# PROPOSALS — B3 spread filter (2026-12-23). For the coordinating session to file; nothing has been changed.

## Testing-admission candidates: none
All ten finalists lost money on 2026 and none has a promising parent.

## Proposed decisions (process, not setups)
1. **Do not add a "spread across days" filter to the generator.** Recommended: yes, leave it out. The one-big-day check, the `1 day` tag and the under-50% rule stay as they are.
2. **Show three numbers for every generator pick: R before costs, cost, R after costs** (display only). Recommended: yes. It shows at once whether a pick has an entry edge or is only cheap to trade.
3. **Show each pick's older-period result without 2025-04-02 to 04-11** (display only). Recommended: yes. More than half of the profitable random setups owe their profit to those 8 sessions.
4. **Effective days column:** already proposed in B1. This study supports it as information, not as a filter.

## Backlog lines (proposed)
- `exp-1223-spread-filter`: status parked, 30 configs, FAIL. Do not re-propose choosing random generator setups by spread of past profit; the setups had almost no edge before costs.
- `exp-1223-gross-edge-first`: status idea. Look for entries with a clear edge before costs, then ask whether it beats cost (TOPICS B16).

## Not proposed
Any change to the live 0.15R cost filter (protected), or choosing books by share of winning days (rule 26).
