"""POST-TRIGGER RANDOM baseline (random bar at/after the trigger bar, same symbol-day). Score SE-1..SE-4 (PREREG.md) on the EXISTING 2-year screen harness (same join as pack score_rule.py +
mcf.research.gates.lab_trades). One pass over the open months for all 48 configs. Locked block never read.
Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import lab_trades  # noqa

PACK = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack")
OUT = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/short-etb")
LK = ("2024-11-01", "2025-02-28"); CAP = 10; GEOMS = ["t1s1", "t05s1", "t1s05"]
DAYF = ["liquid", "tradable", "shortable_etb", "earn_event", "letf_or_inverse", "rel_sector_fo", "or_range_atr", "ret_1d", "ret_20d",
        "prev_close_loc", "prev_rvol", "atr_pct_d"]
P = pd.read_csv(PACK / "precursors.csv.gz", usecols=["symbol", "date"] + DAYF, low_memory=False).rename(columns={"shortable_etb": "short_ok"})
E = pd.read_csv(OUT / "etb_universe.csv")[["symbol", "etb_snaps"]]
P = P.merge(E, on="symbol", how="left")
P["etb_ok"] = P.short_ok.fillna(False).astype(bool) & P.etb_snaps.fillna(0).ge(10)
q90 = P[P.liquid].groupby("date").ret_20d.quantile(0.9).rename("r20q90")
P = P.merge(q90, on="date", how="left"); P["crowded"] = P.liquid & (P.ret_20d >= P.r20q90)
P = P.drop(columns=["short_ok", "etb_snaps", "r20q90"])
COLS = ["symbol", "date", "tod", "close", "high", "low", "gap", "fromOpen", "vwapDistPct", "dist_lod_atr", "dist_pdl_atr", "atr_d"] + \
       [f"{k}_short_{g}" for k in ("r", "win") for g in GEOMS]


def configs():
    C = []
    for G in (1.5, 3.0):
        for U in ("trad", "allx"):
            for g in GEOMS: C.append(dict(setup="SE-1", G=G, U=U, win=(950, 1200), geom=g, key=f"SE-1|G{G}|{U}|{g}"))
    for V in (1.5, 2.5):
        for Ee in (1100, 1300):
            for g in GEOMS: C.append(dict(setup="SE-2", V=V, win=(950, Ee), geom=g, key=f"SE-2|V{V}|E{Ee}|{g}"))
    for K in (0.5, 1.0):
        for Ee in (1100, 1300):
            for g in GEOMS: C.append(dict(setup="SE-3", K=K, win=(950, Ee), geom=g, key=f"SE-3|K{K}|E{Ee}|{g}"))
    for V in (1.0, 2.0):
        for Ee in (1100, 1300):
            for g in GEOMS: C.append(dict(setup="SE-4", V=V, win=(950, Ee), geom=g, key=f"SE-4|V{V}|E{Ee}|{g}"))
    return C


CFG = configs(); assert len(CFG) == 48


def mask_for(f, c):
    v = lambda k: f[k].to_numpy(float); b = lambda k: f[k].to_numpy(bool)
    lo, hi = c["win"]; tod = f.tod.to_numpy(); inw = (tod >= lo) & (tod <= hi)
    trad = b("tradable") & b("etb_ok")
    s = c["setup"]
    with np.errstate(invalid="ignore"):
        if s == "SE-1":
            uni = trad if c["U"] == "trad" else (b("liquid") & ~b("letf_or_inverse") & b("etb_ok"))
            m = uni & (v("gap") >= c["G"]) & ((1 + v("gap") / 100) * (1 + v("fromOpen") / 100) < 1) & (v("vwapDistPct") < 0)
            base = uni
        elif s == "SE-2":
            m = trad & (v("prev_rvol") >= c["V"]) & (v("ret_1d") <= -1.5) & (v("prev_close_loc") <= 0.3) & (v("dist_pdl_atr") < 0) \
                & (v("vwapDistPct") < 0) & (v("rel_sector_fo") < 0)
            base = trad
        elif s == "SE-3":
            m = trad & b("crowded") & (v("unwind") <= -c["K"]) & (v("fromOpen") <= -1.0) & (v("vwapDistPct") < 0)
            base = trad
        else:
            m = trad & (v("vxx_fo") >= c["V"]) & (v("spy_fo") <= -0.3) & (v("atr_pct_d") >= 3.5) & (v("fromOpen") <= -1.0) \
                & (v("dist_lod_atr") <= 0.05) & (v("vwapDistPct") < 0)
            base = trad
    m = np.nan_to_num(m, nan=0).astype(bool) & inw
    return m, inw & base


TR = {c["key"]: [] for c in CFG}; RN = {c["key"]: [] for c in CFG}
rng = np.random.default_rng(20261210)
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={mth}"), format="parquet").to_table(columns=COLS).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    vxx = f[f.symbol == "VXX"][["date", "tod", "fromOpen"]].rename(columns={"fromOpen": "vxx_fo"})
    cx = pd.read_parquet(lib.DATA / "context" / f"month={mth}.parquet", columns=["date", "tod", "spy_fo"])
    cx["date"] = pd.to_datetime(cx.date).dt.strftime("%Y-%m-%d")
    f = f.merge(P, on=["symbol", "date"], how="inner")
    for k in ["liquid", "tradable", "etb_ok", "earn_event", "letf_or_inverse", "crowded"]:
        f[k] = f[k].fillna(False).astype(bool)
    f = f[f.liquid]
    allm = f.groupby(["date", "tod"]).fromOpen.median(); crm = f[f.crowded].groupby(["date", "tod"]).fromOpen.median()
    uw = (crm - allm).rename("unwind").reset_index()
    f = f.merge(cx, on=["date", "tod"], how="left").merge(vxx, on=["date", "tod"], how="left").merge(uw, on=["date", "tod"], how="left")
    f = f.sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    sd_all = pd.Series(list(zip(f.symbol, f.date)))
    for c in CFG:
        m, inw = mask_for(f, c)
        t = lab_trades(f, m, "short", c["geom"])
        if not len(t): continue
        t["date"] = t.date.astype(str)
        t = t.merge(f[["symbol", "date", "or_range_atr"]].drop_duplicates(["symbol", "date"]), on=["symbol", "date"], how="left")
        TR[c["key"]].append(t)
        sd = set(zip(t.symbol, t.date))
        cand = f[inw & sd_all.isin(sd).to_numpy()]
        cand = cand.merge(t[["symbol", "date", "tod"]].rename(columns={"tod": "ttod"}), on=["symbol", "date"], how="left").set_index(cand.index)
        cand = cand[cand.tod >= cand.ttod]
        pick = cand.groupby(["symbol", "date"]).sample(1, random_state=int(rng.integers(1e9))).index
        rm = np.zeros(len(f), bool); rm[pick] = True
        r = lab_trades(f, rm, "short", c["geom"]); r["date"] = r.date.astype(str); RN[c["key"]].append(r)
    print(mth, len(f), flush=True)
    del f

sp = lambda d: "FIT" if d < "2025-09-01" else ("VALIDATE" if d <= "2026-10-31" else "LIVE_OOS")
allT, allR, UNC = [], [], {}
for c in CFG:
    k = c["key"]
    t = pd.concat(TR[k]) if TR[k] else pd.DataFrame(columns=["date", "symbol", "tod", "r", "or_range_atr"])
    UNC[k] = len(t)
    t = t.sort_values(["date", "tod", "or_range_atr"], ascending=[True, True, False]).groupby("date").head(CAP)
    t["key"] = k; t["split"] = t.date.map(sp); allT.append(t)
    r = pd.concat(RN[k]) if RN[k] else pd.DataFrame(columns=["date", "symbol", "tod", "r"])
    r = r.merge(t[["date", "symbol"]], on=["date", "symbol"]); r["key"] = k; r["split"] = r.date.map(sp); allR.append(r)
pd.concat(allT).to_csv(OUT / "trades_post_dummy.csv.gz", index=False); pd.concat(allR).to_csv(OUT / "random_post.csv.gz", index=False)
json.dump(dict(cfg=CFG, uncapped=UNC), open(OUT / "configs_post.json", "w"), default=str)
print("done")
