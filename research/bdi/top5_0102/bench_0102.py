"""top5_0102 bench (after top5_1219/bench_1219.py): the PLAN.md grid (ST3-FD 9 rows + 3 setups x 4 N rows = 21) on T3
(train) and T2 (valid) through the round-5 engine (r5lib / evalx: chain -> 1-minute walk -> LIVE-L + LR8 costs -> testing
book). No new simulator (ENG1-A). Raw hits read-only; 1-minute bars = tonight's rebuilt scratch cache (build_cache.py).
    cwd = engine root;  env WBT, R5_T2, R5_T3;  python bench_0102.py WIN OUTDIR [workers] [RAWDIR]
Educational only - not financial advice. Locked block 2024-11-01..2025-02-28 never read."""
import pickle, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "research/pyramid_1124/round5_1205"))
import r5lib as R  # noqa: E402

RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30")}
FIRST = "ST3-rsi5up-short-pm-t1s1-FD"
PARTB = ["ULT-05-withgap-cont-long", "NM-ETF-late-dip-di-long", "CWT05-flush-m05-v5-long", FIRST]


def grid(p):
    st = R.E.INV[p]; nt = bool(st["struct"])
    g = []
    if p == FIRST:
        assert not nt and not st["refire"]
        g += [("K01", {"stop_scale": 0.75}), ("K02", {"tgt_scale": 0.75}), ("K03", {"tstop": 30, "tstop_r": 0.25}),
              ("K04", {"tstop": 60, "tstop_r": 0.25}), ("K11", {"refire": True, "cooldown": 6})]
    g += [("N01", {"trail": (0.5, 0.5)}),
          ("N02", {"geom_up": 2.0} if nt else {"tgt_scale": 1.25}),
          ("N03", {"tstop": 45, "tstop_r": 0.5}),
          ("N04", {"tstop": 90, "tstop_r": 99.0} if st["tstop"] else {"tstop": 90, "tstop_r": 0.25})]
    return g


if __name__ == "__main__":
    win, out = sys.argv[1], Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    nw = int(sys.argv[3]) if len(sys.argv) > 3 else 3
    raw = Path(sys.argv[4]) if len(sys.argv) > 4 else Path("/tmp/claude-0/s/804116598332/scratchpad/pk/bench")
    a, b = RANGE[win]
    H = pd.concat([pd.read_parquet(f) for f in sorted(raw.glob(f"raw_{win}_*.parquet"))], ignore_index=True)
    H["setup"] = H.setup.astype(str); H = H[H.setup.isin(PARTB) & (H.date >= a) & (H.date <= b)]
    R.B.no_locked(H.date.unique())
    H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    T, nconf = [], 0
    for p in PARTB:
        hp = H[H.setup == p]
        T.append(R.E.build(hp, {"parent": p}).assign(var=f"{p}|P00"))
        for k, spec in grid(p):
            t = R.E.build(hp, {"parent": p, **spec})
            nconf += 1
            if len(t):
                T.append(t.assign(var=f"{p}|{k}"))
    T = pd.concat(T, ignore_index=True)
    print(win, "configs", nconf, "trades to walk", len(T), flush=True)
    books = R.score_trades(T, workers=nw, cache=win)
    pickle.dump(books, open(out / f"books_{win}.pkl", "wb"))
    print("done", win, len(books), flush=True)
