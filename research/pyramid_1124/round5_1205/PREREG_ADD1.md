Educational only — not financial advice

# Pyramid round 5 — addendum 1 (written and pushed BEFORE any T3 / washout number exists)

Context (already scored and recorded, PREREG.md): lane T 0/5 hold T2; lane 3 0/6; lane 2 has one TIER-B-by-rule item
(NM-RWN4 restructure, T2 +0.153 on 19 days, but its 2Y restructure is -0.239); lane 1 W2 (1-minute walk) T2 +0.172,
FIT +0.044, CHECK -0.001 -> still FAIL by the finalist gate, lead only.

## Lane 5 — a third clean window T3 = 2021-01-04..2022-12-30 (new data, never used by any round)
Bars: GET-only SIP 1-minute, the same 488-name list, 2020-10-01..2022-12-30 (warm-up from 2020-10), round-4/5 prep
scripts unchanged except the dates; frames + context + head rows with history2y/build_frames.py unchanged. 2021 = bull,
2022 = bear: the regime spread the earlier windows lack. Same 1-minute pipeline, LIVE-L decides.
Re-checks only (0 new configs; each already counted): W2, W1, B1 (lane 1) and NM-RWN4 restructure (lane 2).
**Decision rule for the W2 lead (fixed now):** W2 is upgraded to "TIER B lead (two clean windows)" only if on T3 its
LIVE-L avg R > 0, w/o best day > 0, best-day share < 50% and >= 30 trades; it is called "T2-only, likely noise" if T3
avg R <= 0. The same rule applies to NM-RWN4-RS (with its 2Y restructure -0.239 stated next to it).

## Lane 4 — WASH1 (backlog scout-1203-wash1, mechanism: exhaustion of persistent selling) as a long direction source (2 configs)
Washout session = SPY closed down on >= K of the prior 5 sessions AND the prior-5-session average share of the
universe closing down >= 60% (universe = the frames' daily file of that window: ~1,200 names T1, 472 T2/T3).
- WA4: K = 4.  - WA3: K = 3.
Score exactly as lane 3: long SPY at the 10:14 1-minute close, exit at the 15:55 open, R = 1 x SPY 14-day ATR, LIVE-L.
**Rule:** PASS only if the washout days' mean exceeds the all-days mean in T1 (FIT+CHECK+LIVE pooled) AND in T2+T3
pooled, with Welch t (washout vs other days) >= 1.5 in T2+T3 and >= 10 washout days there. Also reported as a gate on
the long lane-T / lane-2 setups' T2 trades (avg R on washout vs other days, how many setups improve / worsen).

Counting: +2 configs (lane 4) -> round 5 total 26; Pyramid lineage ~486.
