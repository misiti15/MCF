Educational only — not financial advice

# WB-TOP30-1204 — progress

- 2026-12-04 AM: inventory (52 parents), live split, new frames 11-05..12-03 (GET-only Alpaca SIP 1-minute bars), raw hits, walker parity 532/532.
- 2026-12-04: FIT screen 1384 configurations; 116 copies on 49 parents pre-registered and pushed (PREREG.md, sha256) before any scoring.
- 2026-12-04: owner GY-REVIEW addendum — 6 Graveyard comeback parents: teardown (best day vs losing days), FIT screen 213 configurations,
  15 copies pre-registered (PREREG_GY.md, sha256) before scoring; module parity 15 / 15 OK.
- 2026-12-04 midday: first scoring run was killed by the container memory limit (pool workers); restarted per parent, resumable
  (scored/<parent>.parquet), 2 workers, slim worker payloads. No results were read before the restart (none had been written).
- Pending: CHECK + 2Y scoring of all copies, module parity of the 116 round copies, RESULTS.md, catalogue evidence rows.

CHECK ends 2026-12-03 (the last session on disk); 12-04 is not added (disk headroom ~0.5 GB; one more session would not change a verdict's footing).

## 2026-12-04 ~12:50 ET — container replaced; rebuild (pre-registrations unchanged)
Everything local was lost (data, frames, raw hits, partial scores; no verdict had been written). Rebuild in a fresh scratchpad:
- 1-minute bars: research/history2y/download.py unchanged (only its 10-09 stop time lifted), GET-only Alpaca SIP, lab universe
  (research/lab_symbols.txt), 2024-09-16..2026-12-03 in ONE cache (the old run used the 10-08 cache + a separate 11-05.. fetch).
- Frames + context: research/history2y/build_frames.py --context (same build; covers 2026-11/12 directly, so build_new /
  sigraw_new are no longer needed: evalx NEWCUT moved past the data).
- CWT head rows: headtail.parquet rebuilt with research/bdi/cwt/test_b/prep.one (the original source) for every month.
- ETB rate (short filter >= 90%): the old etb_rate.parquet was a scratch file; rebuilt from the mcf-data-borrow records
  (share of recorded mornings shortable + easy-to-borrow, 5 files 11-04..12-03). Same file for parent and copy.
- Parent blocks: trunk 55accc7dfd config merged per account (MCF_ASOF 2026-12-04) -> blocks_live.json (58 parents).
- pandas pinned < 3 (2.3.3) as the project range allows.
Then: module parity (verify.py) for all 131 copies, CHECK + 2Y scoring (score.py, resumable per parent, 2 workers).
- 2026-12-04 13:28 ET (coordinator GENX-FILL request): shared, git-ignored inputs in place in /home/user/MCF (never committed) —
  research/history2y/data (frames 2024-10, 2025-03..2026-12-03 + context + daily.parquet; locked/ kept separate as before;
  built 13:05-13:27 ET from bars downloaded 12:51-13:05 ET), research/bdi/cwt/test_b/data/headtail.parquet + rvol12.parquet
  (prep.one via headtail_wrapper, 13:27 ET), research/bdi/earnings/data/earnings_yf.parquet (origin/research-data, 12:59 ET).
- 2026-12-04 14:26 ET: rebuild done (bars 1226/1226, frames, context, head rows, raw hits 27 months); scoring started ~13:38 ET.
  Interim (results_partial.json, not final): 20 of 55 parents with copies scored, 46 copies, 2 PASS so far
  (GEN-261021-04-...-WB2, RW5-heat30-...-WB6). Module parity so far 98 OK / 0 mismatch.
- 2026-12-04 15:11 ET: DONE. Module parity 131 / 131 OK (116 round + 15 comeback copies). Scoring CHECK (through 2026-12-03)
  + 2Y for every pre-registered copy: round 116 copies -> 22 PASS (results.json); comebacks 15 copies -> 3 PASS (results_gy.json).
  RESULTS.md (sections 1-5, with honesty flags on passes), per-parent DIAGNOSIS_1204.md + BLUEPRINT_1204.md, variants.jsonl verdicts,
  131 PARTS_CATALOGUE evidence rows. Pre-registrations unchanged (sha256 re-checked).
