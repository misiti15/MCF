# winnersource — results (2026-12-23). Educational only — not financial advice.
Live run 1, LR8 R after costs, 10-06..12-21. PREREG.md (sha256 in PREREG.sha256) was written before any by-source table.
Files: ws.py -> results.json (pre-registered, 12 configs); added.py -> added.json ([added], 4 exploratory checks); arrivals.csv.

VERDICT: NOT FIRM. The hint reproduces (GEN 9/31 = 29% not-BAD vs non-GEN 11/98 = 11%; diff +0.18, group CI +0.01..+0.35,
Fisher p 0.024), but it fails bar items 1, 2 (C1), 3 and 4.
- Era: PRE +0.30 [-0.13, +0.89] (GEN n=5); ARENA +0.13 [-0.09, +0.34]; era x side stratified +0.19 [-0.02, +0.40].
- Verdict time-matched at the reps date (C1): +0.08 [-0.08, +0.26]; PRE 0.00. Non-GEN setups reach reps after a median
  17 seat-sessions vs 35 for GEN, and their eventual records are longer (median 27 vs 17 active). 10 non-GEN setups that
  were not-BAD at the reps date drifted to BAD later (6 of them copies).
- Forward 7-session blocks: GEN minus non-GEN -0.012 [-0.080, +0.065] pooled, which is the opposite sign.
- By-setup test part: +0.24 [-0.07, +0.57] (4/11 vs 4/32).
- Per-setup avg R (>= 30 trades): +0.057 [-0.006, +0.118]; avg R w/o best day -0.045 [-0.105, +0.018].
- Not-BAD per 100 testing seat-sessions: GEN 0.26 vs non-GEN 0.24 (+0.02 [-0.19, +0.24]).
  Reps arrivals per 100 seat-sessions: GEN 0.91 vs 2.15 (-1.24 [-1.70, -0.81]).
- Originals only: non-GEN originals are 1/50 not-BAD; COPY (-FD/-WB/-RQa) 10/48 (time-matched: 5/50 vs 12/48).
- Sources (eventual): LEGACY 0/15, SWARM 0/4, CWT 1/25, ADMIT 0/6, COPY 10/48, GEN 9/31. GOOD: 1 GEN, 1 COPY.
- 18 of the 20 not-BAD setups are UNDECIDED, and 9 of those have avg R w/o best day <= 0.
