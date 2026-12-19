"""top5_1219 bench (copy of top5_1205/bench_1205.py): the PLAN.md grid (H trio x 5 exit rows + A pair x 12 rows = 39) on
T3 (train) and T2 (valid) through the round-5 engine (r5lib / evalx: chain -> 1-minute walk -> LIVE-L + LR8 costs ->
testing book). No new simulator (ENG1-A). Raw hits / bars read-only.
    cwd = engine root;  env WBT, R5_T2, R5_T3;  python bench_1219.py WIN OUTDIR [workers] [RAWDIR]
Educational only - not financial advice. Locked block 2024-11-01..2025-02-28 never read."""
import pickle, sys
from pathlib import Path
import pandas as pd
sys.path.insert(0, str(Path.cwd() / "research/pyramid_1124/round5_1205"))
import r5lib as R  # noqa: E402

RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30")}
HTRIO = ["RW5-heat30-flowsell-rsi5pop-gapdn-short-FD", "RW3-gapdn-rsi5pop-flowsell-short-FD", "L3-gap-slope-fromopen-FD"]
APAIR = ["NM-MF3-qqqdn-gapdn-FD", "CWT09-gapdn-bounce-g10-lowerhalf-short"]
PARTB = HTRIO + APAIR
HALF = {"NM-MF3-qqqdn-gapdn-FD": 1225, "CWT09-gapdn-bounce-g10-lowerhalf-short": 1245}


def kind(name: str) -> str:  # same rule as research/bdi/top20/conditions_live_1219.py
    n = (name or "").lower()
    lev = any(k in n for k in ("2x", "3x", "-1x", "ultra", "leveraged", "daily bull", "daily bear", "bull 2", "bull 3",
                               "bear 2", "bear 3", "inverse", "2x long", "short qqq"))
    etf = lev or any(k in n for k in (" etf", " etn", " fund", "ishares", "spdr", "proshares", "direxion", "invesco qqq",
                                       "vaneck", "graniteshares", "t-rex", "defiance", "tradr", "grayscale"))
    return "lev_etf" if lev else "etf" if etf else "stock"


UNI = pd.read_csv("data/universe.csv")[["symbol", "name"]]
KIND = dict(zip(UNI.symbol, UNI.name.map(kind)))


def grid(p):
    st = R.E.INV[p]; side = st["side"]; nt = bool(st["struct"])
    g = [("K01", {"stop_scale": 0.75}, None),
         ("K02", {"trail": (1.0, 1.0)} if nt else {"tgt_scale": 0.75}, None),
         ("K03", {"tstop": 30, "tstop_r": 0.25}, None),
         ("K04", {"tstop": 60, "tstop_r": 0.25}, None),
         ("K11", {"refire": False} if st["refire"] else {"refire": True, "cooldown": 6}, None)]
    if p in HTRIO:
        return g
    lo, hi, h = st["w_lo"], st["w_hi"], HALF[p]
    g += [("K05", {"window": (max(950, lo), h - 1)}, None),
          ("K06", {"window": (h, min(1500, hi))}, None),
          ("K07", {}, lambda x: x.entry >= 20),
          ("K08", {}, (lambda x: x.spy_fo >= -0.10) if side > 0 else (lambda x: x.spy_fo <= 0.10)),
          ("K09", {"min_adv": 1.2 * st["min_adv"]}, None),
          ("K10", {}, lambda x: x.symbol.map(KIND).fillna("stock") != "lev_etf")]
    k12 = {"NM-MF3-qqqdn-gapdn-FD": lambda x: ~((x.tod >= 1030) & (x.tod < 1130)),
           "CWT09-gapdn-bounce-g10-lowerhalf-short": lambda x: ~((x.entry >= 20) & (x.entry < 50))}[p]
    g.append(("K12", {}, k12))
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
        for k, spec, flt in grid(p):
            x = hp[flt(hp).to_numpy(bool)] if flt is not None else hp
            t = R.E.build(x, {"parent": p, **spec})
            nconf += 1
            if len(t):
                T.append(t.assign(var=f"{p}|{k}"))
    T = pd.concat(T, ignore_index=True)
    print(win, "configs", nconf, "trades to walk", len(T), flush=True)
    books = R.score_trades(T, workers=nw, cache=win)
    pickle.dump(books, open(out / f"books_{win}.pkl", "wb"))
    print("done", win, len(books), flush=True)
