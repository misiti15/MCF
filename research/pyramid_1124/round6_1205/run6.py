"""Round 6 census runner. cwd = engine root (this checkout); env WB_ONLY=<json list of census ids>.
    python run6.py prep WIN OUT          (rv table, daily features, sector map -> OUT/prep_WIN_*.parquet/json)
    python run6.py raw WIN OUT [ids.json] (raw hits per month)
    python run6.py score WIN OUT [ids.json] [workers]  (build, 1-min walk, LIVE-L/LR8 books, cards)
WIN: T3 | T2 | X (2024-26 FIT+CHECK). Educational only - not financial advice."""
import json, os, pickle, sys
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
import r6lib as L  # noqa: E402
BC = Path(os.environ.get("BENCH", "/tmp/claude-0/s/804116598332/scratchpad/bench_cache"))
WIN = {"T3": dict(data=BC / "t3/data", cache=BC / "t3/cache/1Min", lo="2021-01-04", hi="2022-12-30", ck="T3"),
       "T2": dict(data=BC / "t2/data", cache=BC / "t2/cache/1Min", lo="2023-01-03", hi="2024-09-13", ck="T2"),
       "X": dict(data=Path("/home/user/MCF/research/history2y/data"), cache=L.R.T1CACHE, lo="2024-10-01", hi="2026-10-08", ck="T1")}
SESS = {"T3": 503, "T2": 427, "FIT": 170, "CHECK": 256}


def months(w):
    ms = sorted(p.name.split("=", 1)[1] for p in (WIN[w]["data"] / "frames").glob("month=*"))
    lo, hi = WIN[w]["lo"][:7], WIN[w]["hi"][:7]
    return [m for m in ms if lo <= m <= hi and m not in ("2024-11", "2024-12", "2025-01", "2025-02")]


if __name__ == "__main__":
    mode, w, out = sys.argv[1], sys.argv[2], Path(sys.argv[3]); out.mkdir(parents=True, exist_ok=True)
    cfg = WIN[w]
    if mode == "prep_rv":
        L.rv_table(cfg["cache"], cfg["lo"], cfg["hi"]).to_parquet(out / f"prep_{w}_rv.parquet")
        L.daily_feats(L.read_daily(cfg["data"] / "daily.parquet")).to_parquet(out / f"prep_{w}_dfe.parquet")
        print("prep_rv done", w, flush=True)
        sys.exit()
    if mode == "prep":
        d = L.read_daily(cfg["data"] / "daily.parquet")
        L.daily_feats(d).to_parquet(out / f"prep_{w}_dfe.parquet")
        if w == "T3":
            sm = L.secmap(d, "2021-01-04", "2022-12-30")
        else:
            sm = json.load(open(out / "prep_T3_smap.json"))
            if w == "X":  # names absent from T3: map on FIT daily bars only
                fit = L.secmap(d[(pd.to_datetime(d.date) <= "2025-09-30")], "2024-10-01", "2025-09-30")
                sm = {**{k: v for k, v in fit.items() if k not in sm}, **sm}
        json.dump(sm, open(out / f"prep_{w}_smap.json", "w"))
        if not (out / f"prep_{w}_rv.parquet").exists():
            L.rv_table(cfg["cache"], cfg["lo"], cfg["hi"]).to_parquet(out / f"prep_{w}_rv.parquet")
        print("prep done", w, len(sm), flush=True)
        sys.exit()
    ids = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else list(L.BLOCKS)
    L.register()
    if mode == "raw":
        dfe = pd.read_parquet(out / f"prep_{w}_dfe.parquet"); rv = pd.read_parquet(out / f"prep_{w}_rv.parquet")
        rv["date"] = rv.date.astype(str)
        sm = json.load(open(out / f"prep_{w}_smap.json"))
        tag = os.environ.get("R6TAG", "base")
        pers = None
        if os.environ.get("R6PERS"):
            pp = out / f"prep_{w}_pers.parquet"
            if not pp.exists():
                L.pers_table(cfg["cache"], cfg["lo"], cfg["hi"]).to_parquet(pp)
            pers = pd.read_parquet(pp); pers["date"] = pers.date.astype(str)
        for m in months(w):
            p = out / f"raw_{tag}_{w}_{m}.parquet"
            if p.exists():
                continue
            dd = dfe[dfe.date.str[:7] == m]; rr = rv[rv.date.str[:7] == m]
            pm = pers[pers.date.str[:7] == m] if pers is not None else None
            h = L.raw_month6(m, ids, cfg["data"], dd, rr, sm, cfg["lo"], cfg["hi"], pm)
            h.to_parquet(p); print(w, m, len(h), flush=True)
    else:
        nw = int(sys.argv[5]) if len(sys.argv) > 5 else 3
        tag = os.environ.get("R6TAG", "base")
        rtag = os.environ.get("R6RAW", tag)
        import pyarrow.parquet as pq
        fs = [p for p in sorted(out.glob(f"raw_{rtag}_{w}_*.parquet")) if "setup" in pq.read_schema(p).names]
        H = pd.concat([pd.read_parquet(p, filters=[("setup", "in", ids)]) for p in fs], ignore_index=True)
        H["setup"] = H.setup.astype(str); H = H[(H.date >= cfg["lo"]) & (H.date <= cfg["hi"])]
        L.B.no_locked(H.date.unique())
        H = H.sort_values(["setup", "symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
        T = []
        for s in ids:
            sp = {"parent": s}
            if L.BLOCKS.get(s, {}).get("r_atr_frac"):
                sp["r_frac"] = float(L.BLOCKS[s]["r_atr_frac"])
            t = L.E.build(H[H.setup == s], sp)
            if len(t):
                T.append(t.assign(var=s))
        T = pd.concat(T, ignore_index=True)
        print(w, "trades to walk", len(T), flush=True)
        books = L.R.score_trades(T, workers=nw, cache=cfg["ck"])
        pickle.dump(books, open(out / f"books_{tag}_{w}.pkl", "wb"))
        cards = {}
        for v in books:
            c = L.R.card(books, v, SESS)
            for wn, st in c.items():
                x = books[v]["L"]; x = x[L.R.split_of(x.date) == wn]
                if len(x):
                    st["median_day"] = round(float(x.groupby("date").rl.sum().median()), 3)
            cards[v] = c
        json.dump(cards, open(out / f"cards_{tag}_{w}.json", "w"), indent=1, default=str)
        for v, c in cards.items():
            for wn, st in c.items():
                print(v, wn, st.get("n"), st.get("avg"), st.get("lr8"), st.get("gross"), st.get("wo_best"), st.get("best_share"), st.get("day_t"), st.get("green_days"), st.get("median_day"), flush=True)
