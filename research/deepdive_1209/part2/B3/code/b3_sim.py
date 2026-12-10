"""P2-B3 exit variants on the 2-year backtest (5-min lab engine). Re-uses the pack's signal rows (bench10 signal stage,
already in bt_trades.csv.gz) and the SAME path simulator mcf.research.generator.data.sim with the SAME path build as
p2/scripts/bt_build.py; exit changes are expressed only through sim's own inputs (stop/target multiples, trail trr/tra,
path end dend). No new simulator (ENG1-A). Locked block never read (lib refuses; asserted).
usage: python b3_sim.py <configs.json> <outdir> <FIT|VALIDATE> [frozen.json]   Educational only - not financial advice."""
import sys, json, math, glob
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code")
import numpy as np, pandas as pd
from pathlib import Path
from mcf.research.generator.data import sim
import research.history2y.lib as lib
lib.DATA = Path("/home/user/MCF/research/history2y/data")
HT = Path("/home/user/MCF/research/bdi/cwt/test_b/data/headtail.parquet")
PK = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/p2/pack"
G = {"t1s1": (1, 1, 0, 0), "t05s1": (.5, 1, 0, 0), "t1s05": (1, .5, 0, 0), "t05s05": (.5, .5, 0, 0), "hold": (0, 1, 0, 0), "holdtr": (0, 1, 1, 1)}
BORROW = 1.2e-4
LOCKED = {"2024-11", "2024-12", "2025-01", "2025-02"}


def params(c, base, rows):
    """per-row sim params in base-STOP units (s = |entry-stop|): k, up_s, trr_s, tra_s, tsm. base: setup dict."""
    geom = base["geom"]; n = len(rows)
    if geom in G:
        u, d, trr, tra = G[geom]; dn = d
        up_s = np.full(n, u / d); trr_s, tra_s = trr / d, tra / d
    else:
        dn = 1.0; t = rows.tgt.to_numpy(float)
        up_s = np.where(np.isfinite(t), np.abs(t - rows.price.to_numpy(float)) / rows.risk.to_numpy(float), 0.0); trr_s = tra_s = 0.0
    tsm = base["tsm"]; k = 1.0
    if c is not None:
        k = c.get("k", 1.0)
        if "tgt" in c:
            kind, v = c["tgt"]
            if kind == "abs": up_s = np.full(n, v / dn)
            elif v == "none": up_s = np.zeros(n)
            else: up_s = up_s * v
        if "trail" in c:
            trr_s, tra_s = c["trail"][0] / dn, c["trail"][1] / dn
        if "tsm" in c: tsm = c["tsm"]
    return dn, k, up_s, trr_s, tra_s, tsm


def run_rows(ph, pl, pc, pt, dend0, ent, s, cm, side, dn, k, up_s, trr_s, tra_s, tsm):
    """returns R in the setup's BT unit scaled by k (equal $ risk): sim with R = k*s, result x dn."""
    out = np.full(len(ent), np.nan)
    saved = None
    if tsm:
        saved = dend0[ent].copy()
        dend0[ent] = np.minimum(dend0[ent], ent + int(math.ceil(tsm / 5)))
    try:
        # group by up value (sim takes scalar up/trail)
        ups = np.round(up_s / k, 9)
        for u in np.unique(ups):
            ix = np.flatnonzero(ups == u)
            out[ix] = sim(ph, pl, pc, pt, dend0, ent[ix], k * s[ix], cm[ix], int(side), float(u), 1.0, float(trr_s / k), float(tra_s / k))
    finally:
        if saved is not None:
            dend0[ent] = saved
    return out * dn


def month_job(month, bt, cfgs, which):
    assert month not in LOCKED
    f = lib.load_month(month, columns=["symbol", "date", "tod", "high", "low", "close"])
    f["symbol"] = f["symbol"].astype(str); f["date"] = f["date"].astype(str)
    a = pd.Timestamp(month + "-01")
    ht = pd.read_parquet(HT, columns=["symbol", "date", "tod", "h", "l", "c"], filters=[("date", ">=", a), ("date", "<", a + pd.offsets.MonthBegin(1))])
    ht["symbol"] = ht["symbol"].astype(str); ht["date"] = pd.to_datetime(ht["date"]).dt.date.astype(str)
    tail = ht[ht["tod"] > 1500].merge(f[["symbol", "date"]].drop_duplicates(), on=["symbol", "date"])
    P = pd.concat([pd.DataFrame({"symbol": f.symbol, "date": f.date, "tod": f.tod.astype(np.int64), "h": f.high.astype(float), "l": f.low.astype(float), "c": f.close.astype(float)}),
                   pd.DataFrame({"symbol": tail.symbol, "date": tail.date, "tod": tail.tod.astype(np.int64), "h": tail.h.astype(float), "l": tail.l.astype(float), "c": tail.c.astype(float)})], ignore_index=True)
    del f, ht, tail
    P = P.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    key = (P.symbol + "|" + P.date).to_numpy()
    new = np.r_[True, key[1:] != key[:-1]]
    last = np.r_[np.flatnonzero(new)[1:] - 1, len(P) - 1]
    dend0 = last[np.cumsum(new) - 1].astype(np.int64)
    pos = pd.Series(np.arange(len(P)), index=pd.MultiIndex.from_arrays([P.symbol, P.date, P.tod]))
    S = bt[bt.month == month].reset_index(drop=True)
    S["pidx"] = pos.reindex(pd.MultiIndex.from_arrays([S.symbol, S.date, S.tod.astype(np.int64)])).to_numpy()
    assert S.pidx.notna().all(), "signal row without path"
    S["pidx"] = S.pidx.astype(np.int64)
    ph, pl, pc, pt = P.h.to_numpy(float), P.l.to_numpy(float), P.c.to_numpy(float), P.tod.to_numpy(np.int64)
    del P, pos
    out = []
    for st, rows in S.groupby("setup"):
        if st not in cfgs: continue
        base = cfgs[st]; ent = rows.pidx.to_numpy(); s = rows.risk.to_numpy(float); side = base["side"]
        cm = np.where((np.abs(rows.gap_pct.to_numpy(float)) >= 20) | (rows.price.to_numpy(float) < 5), 3.0, 1.0)
        lst = [None] + [c for c in base["configs"] if which is None or c["id"] in which.get(st, [])]
        for c in lst:
            dn, k, up_s, trr_s, tra_s, tsm = params(c, base, rows)
            r = run_rows(ph, pl, pc, pt, dend0, ent, s, cm, side, dn, k, up_s, trr_s, tra_s, tsm)
            r = r - (np.where(side < 0, BORROW * rows.price.to_numpy(float) / (k * s / dn), 0.0))
            o = rows[["setup", "symbol", "date", "tod"]].copy(); o["cfg"] = "base" if c is None else c["id"]; o["r"] = r.astype(np.float32)
            if c is None:
                o["r_pack"] = rows.r_lr8.to_numpy(np.float32)
            out.append(o)
    return pd.concat(out, ignore_index=True)


if __name__ == "__main__":
    cfgs = json.load(open(sys.argv[1])); outd = Path(sys.argv[2]); outd.mkdir(parents=True, exist_ok=True); split = sys.argv[3]
    which = json.load(open(sys.argv[4])) if len(sys.argv) > 4 else None
    if which is not None:
        cfgs = {k: v for k, v in cfgs.items() if k in which}
    bt = pd.read_csv(PK + "/bt_trades.csv.gz", usecols=["setup", "symbol", "date", "tod", "side", "price", "risk", "tgt", "gap_pct", "r_lr8", "month", "sim_split"], low_memory=False)
    bt = bt[(bt.sim_split == split) & bt.setup.isin(cfgs)]
    bt["date"] = bt.date.astype(str); bt["symbol"] = bt.symbol.astype(str)
    assert not ((bt.date >= "2024-11-01") & (bt.date <= "2025-02-28")).any()
    for m in sorted(bt.month.unique()):
        fo = outd / f"b3_{m}.parquet"
        if fo.exists(): continue
        o = month_job(m, bt, cfgs, which)
        o.to_parquet(fo); b = o[o.cfg == "base"]
        print(m, len(o), "base max|r-pack|", float(np.nanmax(np.abs(b.r - b.r_pack))), flush=True)
