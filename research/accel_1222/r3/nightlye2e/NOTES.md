# nightlye2e (r3): results. Educational only, not financial advice.
Engine: Setup Generator 2-year screen, open months only (locked block never reachable from the scratch trees).
Code: decafa46d4 (code branch) + r2 draft_pr.diff (K1 screen V2, K2 int date codes, K3 memo) + K4 ekcache2 + K5 month cache.

## Part 1: real nightly CLI, single batch, full open panel (30.3M rows), build_workers 3, screen workers 4, lab seeds on
Page cache dropped before every run; 3 reps, pre-registered alternating order; seeds 20270111-13.
| variant | median s | range s | per-rep ratio OLD/x |
|---|---|---|---|
| OLD | 760 | 746-772 | - |
| NEW (K1+K2) | 512 | 512-513 | 1.51 / 1.46 / 1.48 |
| K4 warm (K1+K2+K4) | 285 | 205-372 | 2.08 / 2.62 / 3.70 |
K4 cold fill (empty cache): 753 s (existing_keys 315 s vs 250 s in NEW: the audit hook costs ~25% on a fill).
K4 spread comes from panel_load (121-234 s) and screen (74-126 s), stages K4 does not touch, so it reflects box load from other
agents (load 3-10); K4's own gain is existing_keys ~250 s -> 1.4 s. NEW minus that gives ~265 s, in line with the median.
Stage medians OLD -> NEW: panel load 211 -> 156 s, screen 262 -> 96 s, existing_keys 266 -> 250 s, prior_eval 21 -> 7 s.
Identity: 0 differences in all 9 runs + cold fill (3000 spec dicts, ranking, tier-1, 60 setups / 47,399 overlap keys + 13
not-checked, 143 prior_eval, report, 10 picks, 80 panel arrays sha256).
OOM kills (shared 14.3 GB cgroup, other agents 1-3.6 GB): r1_new x1, r2_new x2, r2_k4 x1; one host restart during r2_new.
All retried per prereg; see out/attempts.log, PREREG_ADDENDA 1B.

## Part 2: K4 true staleness (sample months 2025-06, 2026-03, real panel builder map)
Cold fill == fresh reference (62 setups, 0 diffs). Edits: ULT-26 JSON (C5 top symbol GDXU), ULT-22 JSON (SOXS removed),
cwt_live_lib a7 excludes GDXU, G2 parquet META->INTC. Fresh reference changes keys for 6 setups (ULT-22-wb4, NM1-cwt09,
C5-NMW-S, CWT09 g10, CWT09-WB4, ZZ-G2): all 6 would have been served stale by r1's key. Warm K4 after edits: 84 hits,
40 dep-changed misses, result == fresh reference, 0 diffs.
Guard (addendum 2B, the pre-registered G1 premise was false: pandas read_parquet on a Path goes through Python open, so
the hook sees it): G3 pyarrow C++ reader with literal name -> refused 2/2, always correct; G4 pyarrow C++ reader with a
dynamic path -> cached and STALE after its file changed (residual risk, demonstrated). Forced-cold vs warm on full
panel: 0 diffs.

## Part 3: K5 exact incremental panel build (3 months: 2025-07, 2025-09, 2026-04)
Fresh vs cached: 74/74 arrays per month bit-identical, 80/80 panel hashes identical. Build 11-12 s/month; warm load
0.11-0.14 s (page cache hot). Stat change on 2025-09 context file -> only 2025-09 rebuilt, still identical. Code edit ->
all 3 keys change. Draft wiring in data.load (MCF_GEN_PANEL_CACHE), 2 months: plain 16.4 s, cold 15.8 s, warm 2.4 s, 0 diffs.
Disk ~210 MB/month (~4.8 GB for 23 months): not usable on this box. End-to-end nightly with K5 NOT measured.

## Limits
Shared, loaded box (other agents' jobs); absolute seconds not production. K4 residual risk: C++ reads with dynamic paths.
No effect on time-to-verdict. If saved time buys more specs, report n_tried. Configs: 5 (+2 synthetic guard modules,
addendum 2B). No repo writes.
