"""P2 pack: 2-year backtest trades of the top-20 study set with entry-time features.
ENGINE (label: "2-year backtest, 5-min lab engine"): signals = research/ultimate_1119/top10/bench10.py signal stage
(live module mask + YAML window/min_adv/prefilter/refire chain, decision-bar close entry); exits = the Setup Generator's
existing 5-minute path simulator mcf.research.generator.data.sim (stop first, then target, trailing for holdtr, flat at
the symbol-day's last row incl. the 15:05-15:55 tail rows), production LR8 research costs (1c+1bp x tod mult, +2c stops,
x3 extended tier) + 1.2bp borrow on shorts (as bench10). The 1-minute walk of bench10 needs data/cache_hist (absent here).
Locked block 2024-11-01..2025-02-28 never read (lib refuses; asserted). Educational only - not financial advice.
usage: python bt_build.py <setups.csv> <outdir> [months...]   (optional extra gate: --gate 'expr on feature cols')"""
import sys, os, re, json, importlib.util, math
from pathlib import Path
CODE = os.environ.get("P2_CODE", "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/dd1209/scout/code")
sys.path.insert(0, CODE)
import numpy as np, pandas as pd, yaml
from mcf.research import gates  # noqa  (snapshot copy)
from mcf.research.generator.data import sim
sys.path.insert(0, "/home/user/MCF/research/ultimate_1119/top10")
import bench10 as B
import research.history2y.lib as lib
lib.DATA = Path("/home/user/MCF/research/history2y/data")
HT = Path("/home/user/MCF/research/bdi/cwt/test_b/data/headtail.parquet")
LOCK = ("2024-11-01", "2025-02-28")
SIMG = {"t1s1": (1, 1, 0, 0), "t05s1": (.5, 1, 0, 0), "t1s05": (1, .5, 0, 0), "t05s05": (.5, .5, 0, 0),
        "hold": (0, 1, 0, 0), "holdtr": (0, 1, 1, 1)}
for g, (u, d, _, _) in SIMG.items():
    B.GEOMS.setdefault(g, (u, d))
FEAT = ["close", "gap", "atr_d", "atrPct", "adv20", "volumeRatio", "volumeSurge", "vwapDistPct", "fromOpen", "rsi", "rsi5",
        "heat", "momentum", "sma20_dist_pct", "sma50_dist_pct", "dist_hod_atr", "dist_lod_atr", "pricePosition",
        "spy_fo", "qqq_fo", "breadth", "breadth_open", "qqq_vwap"]


def load_cfg():
    cfg = {}
    for f in sorted(Path(CODE, "config").glob("*.yaml")):
        y = yaml.safe_load(f.read_text()) or {}
        for k, v in (y.get("strategies") or {}).items():
            if isinstance(v, dict) and v.get("module") and k not in cfg:
                cfg[k] = (f.name, v)
    return cfg


def load_mod(name, module):
    p = Path(CODE) / module
    sys.path.insert(0, str(p.parent))
    spec = importlib.util.spec_from_file_location(name, p)   # name = setup id (ULT-05 reads its side from it)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def inventory(setups):
    cfg = load_cfg()
    inv, mods, bad = [], {}, {}
    for s in setups:
        if s not in cfg:
            bad[s] = "no module-based config block (production 1-minute engine setup)"; continue
        f, p = cfg[s]
        try:
            m = load_mod(s, p["module"])
        except Exception as e:
            bad[s] = f"module load failed: {e}"; continue
        geom = p.get("geom") or getattr(m, "GEOM", None)
        if geom not in SIMG and not hasattr(m, "stop_price"):
            bad[s] = f"geom {geom} not simulated"; continue
        w = p.get("window") or list(getattr(m, "WINDOW", (950, 1500)))
        inv.append(dict(setup=s, module=p["module"], side=1 if m.SIDE == "long" else -1, geom=geom,
                        w_lo=int(w[0]), w_hi=int(w[1]), min_adv=float(p.get("min_adv", getattr(m, "MIN_ADV", 0)) or 0),
                        refire=bool(p.get("refire", False)), cooldown=int(p.get("refire_cooldown", 1)),
                        prefilter=p.get("prefilter") or "", struct=geom not in SIMG, cwt=("/cwt/" in p["module"]) or geom == "S",
                        time_stop_min=p.get("time_stop_min"), cfg=f))
        mods[s] = m
    # optional exit/entry overrides for a Workbench-style copy: P2_OVERRIDES='{"<setup>": {"geom": "holdtr", "window": [1000, 1400], "time_stop_min": 30, "min_adv": 5e7, "refire": false, "prefilter": "gap_le:-2"}}'
    ov = json.loads(os.environ.get("P2_OVERRIDES", "{}") or "{}")
    for st in inv:
        o = ov.get(st["setup"]) or {}
        if "window" in o:
            st["w_lo"], st["w_hi"] = int(o["window"][0]), int(o["window"][1])
        for k in ("geom", "time_stop_min", "min_adv", "refire", "prefilter"):
            if k in o:
                st[k] = o[k]
        if "geom" in o:
            st["struct"] = st["geom"] not in SIMG
    return inv, mods, bad


def month_job(month, setups):
    assert month not in ("2024-11", "2024-12", "2025-01", "2025-02")
    inv, mods, bad = inventory(setups)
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
            bad.setdefault(st["setup"], f"{month}: signal error {type(e).__name__}: {e}"[:200]); continue
        if len(o):
            o["time_stop_min"] = st["time_stop_min"] or 0; o["geom"] = st["geom"]; sig.append(o)
    if not sig:
        return month, None, bad
    S = pd.concat(sig, ignore_index=True)
    # 5-minute path (frame rows + 15:05-15:55 tail rows), generator.data convention
    a = pd.Timestamp(month + "-01")
    ht = pd.read_parquet(HT, columns=["symbol", "date", "tod", "h", "l", "c"],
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
    S["r"] = np.nan
    cm = np.where((np.abs(S.gap.to_numpy(float)) >= 20) | (S.entry.to_numpy(float) < 5), 3.0, 1.0)
    for (g, side, tsm), idx in S.groupby(["geom", "side", "time_stop_min"]).indices.items():
        dend = dend0
        if tsm:   # YAML time stop: path ends ceil(tsm/5) bars after entry
            dend = dend0.copy(); ii = S.pidx.to_numpy()[idx]
            dend[ii] = np.minimum(dend0[ii], ii + int(math.ceil(tsm / 5)))
        ent = S.pidx.to_numpy()[idx]
        if g in SIMG:
            up, dn, trr, tra = SIMG[g]
            S.loc[idx, "r"] = sim(ph, pl, pc, pt, dend, ent, S.risk.to_numpy(float)[idx] / dn, cm[idx], int(side), float(up), float(dn), float(trr), float(tra))
        else:   # structural stop/target: per trade, R = |entry-stop|, dn 1, up = target distance in R (0 = none)
            for j in idx:
                rk = float(S.risk.iat[j]); tg = S.tgt.iat[j]
                up = abs(tg - S.entry.iat[j]) / rk if tg == tg else 0.0
                S.loc[j, "r"] = sim(ph, pl, pc, pt, dend, np.array([S.pidx.iat[j]]), np.array([rk]), cm[[j]], int(side), up, 1.0, 0.0, 0.0)[0]
    S["r"] = S.r - np.where(S.side < 0, B.BORROW * S.entry / S.risk, 0.0)   # short borrow 1.2 bp (bench10)
    # features at the decision bar
    S = S.merge(f[["symbol", "date", "tod"] + [c for c in FEAT if c in f.columns]], on=["symbol", "date", "tod"], how="left")
    hh = pd.concat([head[["symbol", "date", "high", "low"]], f.loc[f.tod == 950, ["symbol", "date", "high", "low"]]])
    orr = hh.groupby(["symbol", "date"]).agg(or_hi=("high", "max"), or_lo=("low", "min")).reset_index()
    S = S.merge(orr, on=["symbol", "date"], how="left")
    S["or_range_atr"] = (S.or_hi - S.or_lo) / S.atr_d
    s950 = f.loc[f.tod == 950, ["symbol", "date", "close"]].rename(columns={"close": "c950"})
    S = S.merge(s950, on=["symbol", "date"], how="left")
    S["stock_from0950_pct"] = (S.entry / S.c950 - 1) * 100
    ctx = f.loc[f.tod == 950, ["date", "spy_fo", "qqq_fo"]].drop_duplicates("date").rename(columns={"spy_fo": "spy_fo950", "qqq_fo": "qqq_fo950"})
    S = S.merge(ctx, on="date", how="left")
    S["spy_from0950_pct"] = ((1 + S.spy_fo / 100) / (1 + S.spy_fo950 / 100) - 1) * 100
    S["qqq_from0950_pct"] = ((1 + S.qqq_fo / 100) / (1 + S.qqq_fo950 / 100) - 1) * 100
    # SPY 09:30-09:50 range from SPY head + 09:50 rows
    spy = hh[hh.symbol == "SPY"].groupby("date").agg(h=("high", "max"), l=("low", "min"))
    S["spy_or_range_pct"] = S.date.map((spy.h / spy.l - 1) * 100)
    S["stop_cost_r"] = (2 * (0.01 + S.entry * 1e-4) + 0.02) / S.risk
    S["month"] = month
    B.no_locked(S.date.unique())
    keep = [c for c in S.columns if c not in ("pidx", "or_hi", "or_lo", "c950", "spy_fo950", "qqq_fo950", "tgt")] + ["tgt"]
    return month, S[keep], bad


if __name__ == "__main__":
    setups = pd.read_csv(sys.argv[1]).setup.tolist()
    out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
    ms = sys.argv[3:] or [m for m in lib.months() if "2024-10" <= m <= "2026-10" and m not in B.LOCKED_MONTHS]
    ms = [m for m in ms if not (out / f"bt_{m}.parquet").exists()]
    from multiprocessing import Pool
    def run(m):
        mm, S, bad = month_job(m, setups)
        if S is not None:
            S.to_parquet(out / f"bt_{m}.parquet")
        json.dump(bad, open(out / f"bad_{m}.json", "w"), indent=1)
        return m, 0 if S is None else len(S), len(bad)
    with Pool(int(os.environ.get("P2_WORKERS", "3"))) as pool:
        for r in pool.imap_unordered(run, ms):
            print(r, flush=True)
