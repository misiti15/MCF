"""Pocket bench: round 5 engine (r5lib/evalx/bench10) on the 58 WB-TOP30 roster; saves walked + costed trades BEFORE the
testing book so pocket filters can be applied ahead of the book. cwd = engine root (pk_wt).
    python bench.py raw WIN OUT ; python bench.py walk WIN OUT [workers]     WIN in T3, T2, T1 (2024-26 wbt raw hits)
Educational only - not financial advice. Locked block never read."""
import json, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, "/tmp/claude-0/s/804116598332/scratchpad/pk_wt/research/pyramid_1124/round5_1205")
import r5lib as R
ALL = sorted(json.load(open(R.WBT / "blocks_live.json")))
RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30"), "T1": ("2024-10-01", "2026-10-08")}
mode, win, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
if mode == "raw":
    TT = R.T2 if win == "T2" else R.T3
    for m in sorted(p.name.split("=", 1)[1] for p in (TT / "data/frames").glob("month=*")):
        p = out / f"raw_{win}_{m}.parquet"
        if not p.exists():
            h = R.raw_month(m, ALL, TT / "data", TT / "head.parquet"); h.to_parquet(p); print(win, m, len(h), flush=True)
else:
    nw = int(sys.argv[4]) if len(sys.argv) > 4 else 2
    a, b = RANGE[win]
    if win == "T1":
        H = R.E.load_hits(("raw",)); H = H[H.setup.isin(ALL)]
    else:
        H = pd.concat([pd.read_parquet(p) for p in sorted(out.glob(f"raw_{win}_*.parquet"))], ignore_index=True)
    H["setup"] = H.setup.astype(str); H = H[(H.date >= a) & (H.date <= b)]
    R.B.no_locked(H.date.unique())
    H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    T = []
    for p in ALL:
        t = R.E.build(H[H.setup == p], {"parent": p})
        if len(t): T.append(t.assign(var=p))
    T = pd.concat(T, ignore_index=True)
    print(win, "trades to walk", len(T), flush=True)
    R.use_cache(win)
    S = R.E.walk_all(T.reset_index(drop=True), workers=nw)
    A = R.costs(R.B.add_r(S))
    keep = [c for c in A.columns if A[c].dtype != object or c in ("symbol", "date", "var", "setup", "kname")]
    A[keep].to_parquet(out / f"walked_{win}.parquet"); print(win, "walked", len(A), flush=True)
