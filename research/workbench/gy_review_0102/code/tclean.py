"""T3 / T2 clean-window check (round-5 bench, read-only bench_cache) for GY-REVIEW 1205 parents and copies.
  python tclean.py raw WIN [workers]        raw hits of every blocks_live parent per month -> WBT/t_raw/
  python tclean.py score WIN specs.json     specs {var: spec} -> WBT/t_cards_WIN.json (LIVE-L verdict book + LR8)
cwd = engine root; env WBT, R5_T3, R5_T2. Locked block never read. Educational only - not financial advice."""
import json, os, sys
from multiprocessing import Pool
from pathlib import Path
import pandas as pd
sys.path.insert(0, os.environ["R5LIB"])
import r5lib as R  # noqa
E = R.E
SP = Path(os.environ["WBT"]); OUT = SP / "t_raw"; OUT.mkdir(exist_ok=True)
RANGE = {"T2": ("2023-01-03", "2024-09-13"), "T3": ("2021-01-04", "2022-12-30")}
IDS = sorted(json.load(open(os.environ["TONLY"]))) if os.environ.get("TONLY") else sorted(json.load(open(SP / "blocks_live.json")))
OUT = SP / os.environ.get("TRAW", "t_raw"); OUT.mkdir(exist_ok=True)


def job(a):
    m, win = a
    p = OUT / f"raw_{win}_{m}.parquet"
    if p.exists():
        return m, -1
    TT = R.T2 if win == "T2" else R.T3
    h = R.raw_month(m, IDS, TT / "data", TT / "head.parquet")
    h.to_parquet(p); return m, len(h)


if __name__ == "__main__":
    mode, win = sys.argv[1], sys.argv[2]
    TT = R.T2 if win == "T2" else R.T3
    if mode == "raw":
        ms = sorted(p.name.split("=", 1)[1] for p in (TT / "data/frames").glob("month=*"))
        with Pool(int(sys.argv[3]) if len(sys.argv) > 3 else 2) as pl:
            for r in pl.imap_unordered(job, [(m, win) for m in ms]):
                print(win, r, flush=True)
    else:
        specs = json.load(open(sys.argv[3]))
        a, b = RANGE[win]
        H = pd.concat([pd.read_parquet(p) for p in sorted(SP.glob(f"t_raw*/raw_{win}_*.parquet"))], ignore_index=True)
        H["setup"] = H.setup.astype(str); H = H[(H.date >= a) & (H.date <= b)]
        R.B.no_locked(H.date.unique())
        H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
        T = []
        for v, sp in specs.items():
            t = E.build(H[H.setup == sp["parent"]], sp)
            if len(t):
                T.append(t.assign(var=v))
        T = pd.concat(T, ignore_index=True)
        print(win, "trades to walk", len(T), flush=True)
        books = R.score_trades(T, workers=int(os.environ.get("WB_WORKERS", "3")), cache=win)
        cards = {}
        for v in specs:
            if v not in books:
                cards[v] = {"n": 0}; continue
            bl, b8 = books[v]["L"], books[v]["8"]
            st = R.dstats(bl, "rl"); st["lr8"] = round(float(b8.r8.mean()), 4) if len(b8) else None
            st["gross"] = round(float(bl.rg.mean()), 4) if len(bl) else None
            cards[v] = st
            print(win, v[:60], {k: st.get(k) for k in ("n", "days", "avg", "wo_best", "best_share", "day_t", "lr8")}, flush=True)
        fp = SP / f"t_cards_{win}.json"
        old = json.load(open(fp)) if fp.exists() else {}
        old.update(cards); json.dump(old, open(fp, "w"), indent=1, default=str)
