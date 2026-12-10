"""P2-A2 exit variants on the 2-year backtest (5-min lab engine). Same signal stage and the SAME path simulator
(mcf.research.generator.data.sim) as p2/scripts/bt_build.py; exit rules are expressed only through sim's own inputs
(path end index dend, trail trr/tra). No new simulator. Locked block never read (asserted by bench10/lib).
usage: python a2_bt.py <configs.json> <outdir> months...   Educational only - not financial advice."""
import sys, os, json, math
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/scripts")
import bt_build as BB          # sets paths, imports bench10 / lib / sim
import numpy as np, pandas as pd
from pathlib import Path
B, lib, sim, SIMG = BB.B, BB.lib, BB.sim, BB.SIMG


def turn_bars(ctx, kind, theta, t0):
    """per date: first bar-close tod >= t0 with bounce (kind 'up') or drop (kind 'dn') >= theta (from 09:50)."""
    out = {}
    for d, g in ctx.sort_values("tod").groupby("date"):
        x = g.spy_fo.to_numpy(float); t = g.tod.to_numpy(int)
        mv = x - np.minimum.accumulate(x) if kind == "up" else np.maximum.accumulate(x) - x
        hit = np.flatnonzero((t >= t0) & (mv >= theta))
        if hit.size:
            out[str(d)] = int(t[hit[0]])
    return out


def month_job(month, setups, cfgs):
    assert month not in ("2024-11", "2024-12", "2025-01", "2025-02")
    inv, mods, bad = BB.inventory(setups)
    f = lib.load_month(month, context=True)
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    B.no_locked(f["date"].unique())
    head = B.head_rows_t1(month, f)
    fx = B.with_head(f, head)
    sig = []
    for st in inv:
        try:
            o = B.signals(f, fx, [st], mods)
        except Exception as e:
            continue
        if len(o):
            o["time_stop_min"] = st["time_stop_min"] or 0; o["geom"] = st["geom"]; sig.append(o)
    S = pd.concat(sig, ignore_index=True)
    a = pd.Timestamp(month + "-01")
    ht = pd.read_parquet(BB.HT, columns=["symbol", "date", "tod", "h", "l", "c"],
                         filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date.astype(str)
    tail = ht[ht["tod"] > 1500].merge(f[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"])
    P = pd.concat([pd.DataFrame({"symbol": f.symbol, "date": f.date, "tod": f.tod.astype(np.int64), "h": f.high.astype(float),
                                 "l": f.low.astype(float), "c": f.close.astype(float)}),
                   pd.DataFrame({"symbol": tail.symbol, "date": tail.date, "tod": tail.tod.astype(np.int64), "h": tail.h.astype(float),
                                 "l": tail.l.astype(float), "c": tail.c.astype(float)})], ignore_index=True)
    P = P.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = P.symbol + "|" + P.date
    new = np.r_[True, key.to_numpy()[1:] != key.to_numpy()[:-1]]
    last = np.r_[np.flatnonzero(new)[1:] - 1, len(P) - 1]
    dend0 = last[np.cumsum(new) - 1].astype(np.int64)
    pos = pd.Series(np.arange(len(P)), index=pd.MultiIndex.from_arrays([P.symbol, P.date, P.tod]))
    S["pidx"] = pos.reindex(pd.MultiIndex.from_arrays([S.symbol, S.date, S.tod.astype(np.int64)])).to_numpy()
    S = S[S.pidx.notna()].reset_index(drop=True)
    S["pidx"] = S.pidx.astype(np.int64)
    ph, pl, pc, pt = P.h.to_numpy(float), P.l.to_numpy(float), P.c.to_numpy(float), P.tod.to_numpy(np.int64)
    cm = np.where((np.abs(S.gap.to_numpy(float)) >= 20) | (S.entry.to_numpy(float) < 5), 3.0, 1.0)
    ctx = lib.load_context(month); ctx["date"] = ctx["date"].astype(str)
    borrow = np.where(S.side < 0, B.BORROW * S.entry / S.risk, 0.0)

    def cut_index(i, tcut):   # first path row of this symbol-day with tod >= tcut (bar close), else day end
        e = dend0[i]
        k = i + int(np.searchsorted(pt[i:e + 1], tcut))
        return min(k, e)

    def run(cfg):
        r = np.full(len(S), np.nan)
        kind = cfg["kind"]
        tb = turn_bars(ctx, "up" if kind == "X1" else "dn", cfg["theta"], cfg["t0"]) if kind in ("X1", "X2") else {}
        for (g, side, tsm), idx in S.groupby(["geom", "side", "time_stop_min"]).indices.items():
            dend = dend0.copy(); ent = S.pidx.to_numpy()[idx]
            if tsm:
                dend[ent] = np.minimum(dend0[ent], ent + int(math.ceil(tsm / 5)))
            if kind in ("X1", "X2") and side == (-1 if kind == "X1" else 1):
                for j, i in zip(idx, ent):
                    tc = tb.get(S.date.iat[j])
                    if tc is not None and S.tod.iat[j] < tc:
                        dend[i] = min(dend[i], cut_index(i, tc))
            for j, i in zip(idx, ent):     # one trade at a time keeps per-trade dend exact when pidx are shared
                pass
            if g in SIMG:
                up, dn, trr, tra = SIMG[g]
                if kind == "X3":
                    trr, tra = (cfg["trr"], cfg["tra"]) if trr == 0 else (min(trr, cfg["trr"]), min(tra, cfg["tra"]))
                r[idx] = sim(ph, pl, pc, pt, dend, ent, S.risk.to_numpy(float)[idx] / dn, cm[idx], int(side), float(up), float(dn), float(trr), float(tra))
            else:
                for j in idx:
                    rk = float(S.risk.iat[j]); tg = S.tgt.iat[j]
                    up = abs(tg - S.entry.iat[j]) / rk if tg == tg else 0.0
                    trr, tra = (cfg["trr"], cfg["tra"]) if kind == "X3" else (0.0, 0.0)
                    r[j] = sim(ph, pl, pc, pt, dend, np.array([S.pidx.iat[j]]), np.array([rk]), cm[[j]], int(side), up, 1.0, trr, tra)[0]
        return r - borrow

    out = S[["setup", "symbol", "date", "tod", "side"]].copy()
    out["r_base"] = run({"kind": "base"})
    for c in cfgs:
        out["r_" + c["id"]] = run(c)
    B.no_locked(out.date.unique())
    return out


if __name__ == "__main__":
    cfgs = json.load(open(sys.argv[1]))
    outd = Path(sys.argv[2]); outd.mkdir(parents=True, exist_ok=True)
    setups = pd.read_csv("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack/setups.csv").setup.tolist()
    ms = [m for m in sys.argv[3:] if not (outd / f"a2_{m}.parquet").exists()]
    from multiprocessing import Pool
    def job(m):
        o = month_job(m, setups, cfgs); o.to_parquet(outd / f"a2_{m}.parquet"); return m, len(o)
    with Pool(int(os.environ.get("P2_WORKERS", "2"))) as pool:
        for x in pool.imap_unordered(job, ms):
            print(x, flush=True)
