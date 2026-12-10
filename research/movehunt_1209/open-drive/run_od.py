"""Score the pre-registered OD-A..OD-D Move Hunt setups (PREREG.md) on the EXISTING 2-year screen harness:
the same frame/context/day-flag join as pack scripts/score_rule.py and mcf.research.gates.lab_trades (no new simulator).
One pass over the open months computes all 90 configs. Locked block never read. Educational only - not financial advice."""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd, pyarrow.dataset as ds
sys.path.insert(0, "/home/user/MCF/research/history2y"); sys.path.insert(0, "/home/user/MCF")
import lib  # noqa
from mcf.research.gates import lab_trades  # noqa

PACK = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack")
OUT = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/open-drive")
LK = ("2024-11-01", "2025-02-28")
CAP = 20
GEOMS = ["t1s1", "t05s1", "t1s05"]
DAYF = ["earn_event", "earn_win4", "letf_or_inverse", "shortable_etb", "liquid", "tradable", "rel_sector_fo", "or_range_atr", "or_pos"]
P = pd.read_csv(PACK / "precursors.csv.gz", usecols=["symbol", "date"] + DAYF, low_memory=False).rename(columns={"shortable_etb": "short_ok"})
COLS = ["symbol", "date", "tod", "close", "high", "low", "fromOpen", "gap", "vwapDistPct", "volumeRatio", "dist_hod_atr", "dist_lod_atr",
        "atr_d"] + [f"{k}_{s}_{g}" for k in ("r", "win") for s in ("long", "short") for g in GEOMS]


def configs():
    C = []
    for side in ("long", "short"):
        for G in (0.6, 0.76):
            for E in (1030, 1130):
                for g in GEOMS:
                    C.append(dict(setup="OD-A", side=side, geom=g, G=G, E=E, win=(955, E), key=f"OD-A|{side}|G{G}|E{E}|{g}"))
        for F in (1.0, 2.0):
            for S in (True, False):
                for g in GEOMS:
                    C.append(dict(setup="OD-B", side=side, geom=g, F=F, S=S, win=(950, 1000), key=f"OD-B|{side}|F{F}|S{int(S)}|{g}"))
        for Pp in ("P1", "P2"):
            for E in (1130, 1300):
                for g in GEOMS:
                    C.append(dict(setup="OD-C", side=side, geom=g, P=Pp, E=E, win=(1000, E), key=f"OD-C|{side}|{Pp}|E{E}|{g}"))
        for U in ("earn", "allgap", "tradgap"):
            for g in GEOMS:
                C.append(dict(setup="OD-D", side=side, geom=g, U=U, win=(955, 1030), key=f"OD-D|{side}|{U}|{g}"))
    return C


CFG = configs()
assert len(CFG) == 90


def mask_for(f, c):
    lo, hi = c["win"]; tod = f.tod.to_numpy()
    L = c["side"] == "long"
    inw = (tod >= lo) & (tod <= hi)
    v = lambda k: f[k].to_numpy(float)
    s = c["setup"]
    with np.errstate(invalid="ignore"):
        if s == "OD-A":
            day = f.tradable.to_numpy() & (v("or_range_atr") >= c["G"]) & ((v("rel_sector_fo") > 0) if L else (v("rel_sector_fo") < 0))
            trig = ((v("close") > v("or_hi")) & (v("vwapDistPct") > 0) & (v("spy_fo") > 0)) if L else \
                   ((v("close") < v("or_lo")) & (v("vwapDistPct") < 0) & (v("spy_fo") < 0))
            m = day & trig
        elif s == "OD-B":
            F = c["F"]
            base = f.tradable.to_numpy() & (v("or_range_atr") >= 0.5) & (v("volumeRatio") >= 1.5)
            if L:
                m = base & (v("fromOpen") >= F) & (v("dist_hod_atr") <= 0.15) & (v("vwapDistPct") > 0)
                if c["S"]: m &= v("rel_sector_fo") >= 0.5
            else:
                m = base & (v("fromOpen") <= -F) & (v("dist_lod_atr") <= 0.15) & (v("vwapDistPct") < 0)
                if c["S"]: m &= v("rel_sector_fo") <= -0.5
        elif s == "OD-C":
            day = f.tradable.to_numpy() & (v("or_range_atr") >= 0.5)
            if L:
                day &= (v("fo950") >= 1.0) & (v("rel_sector_fo") > 0)
                pb = ((v("p_vwap") > 0) & (v("p_vwap") <= 0.4)) if c["P"] == "P1" else (v("p_dhod") >= 0.5)
                m = day & pb & (v("close") > v("p_high")) & (v("vwapDistPct") > 0)
            else:
                day &= (v("fo950") <= -1.0) & (v("rel_sector_fo") < 0)
                pb = ((v("p_vwap") < 0) & (v("p_vwap") >= -0.4)) if c["P"] == "P1" else (v("p_dlod") >= 0.5)
                m = day & pb & (v("close") < v("p_low")) & (v("vwapDistPct") < 0)
        else:  # OD-D
            U = c["U"]
            uni = f.liquid.to_numpy() & ~f.letf_or_inverse.to_numpy()
            if U == "earn": uni &= f.earn_event.to_numpy()
            elif U == "tradgap": uni &= f.tradable.to_numpy()
            if L:
                day = (v("gap") >= 2.5) & (v("fo950") >= 0.3) & (v("or_pos") >= 0.5)
                m = uni & day & (v("close") > v("or_hi")) & (v("vwapDistPct") > 0)
            else:
                day = (v("gap") <= -2.5) & (v("fo950") <= -0.3) & (v("or_pos") <= 0.5)
                m = uni & day & (v("close") < v("or_lo")) & (v("vwapDistPct") < 0)
    m = m & inw
    if not L:
        m &= f.short_ok.to_numpy()
    return np.nan_to_num(m, nan=0).astype(bool), inw if L else inw & f.short_ok.to_numpy()


TR = {c["key"]: [] for c in CFG}; RN = {c["key"]: [] for c in CFG}
rng = np.random.default_rng(20261210)
for mth in lib.months():
    assert mth not in lib.LOCKED_MONTHS
    f = ds.dataset(str(lib.DATA / "frames" / f"month={mth}"), format="parquet").to_table(columns=COLS).to_pandas()
    f["symbol"] = f.symbol.astype(str); f["date"] = pd.to_datetime(f.date).dt.strftime("%Y-%m-%d")
    assert not f.date.between(*LK).any()
    cx = pd.read_parquet(lib.DATA / "context" / f"month={mth}.parquet", columns=["date", "tod", "spy_fo"])
    cx["date"] = pd.to_datetime(cx.date).dt.strftime("%Y-%m-%d")
    f = f.merge(cx, on=["date", "tod"], how="left").merge(P, on=["symbol", "date"], how="inner")
    for b in ["earn_event", "earn_win4", "letf_or_inverse", "short_ok", "liquid", "tradable"]:
        f[b] = f[b].fillna(False).astype(bool)
    f = f[f.liquid].sort_values(["symbol", "date", "tod"], kind="mergesort").reset_index(drop=True)
    o = f[f.tod == 950][["symbol", "date", "close", "dist_hod_atr", "dist_lod_atr", "atr_d", "fromOpen"]].copy()
    o["or_hi"] = o.close + o.dist_hod_atr * o.atr_d; o["or_lo"] = o.close - o.dist_lod_atr * o.atr_d
    f = f.merge(o[["symbol", "date", "or_hi", "or_lo", "fromOpen"]].rename(columns={"fromOpen": "fo950"}), on=["symbol", "date"], how="left")
    g = f.groupby(["symbol", "date"], sort=False)
    for k, n in (("high", "p_high"), ("low", "p_low"), ("vwapDistPct", "p_vwap"), ("dist_hod_atr", "p_dhod"), ("dist_lod_atr", "p_dlod")):
        f[n] = g[k].shift(1)
    c1500 = f[f.tod == 1500].set_index(["symbol", "date"]).close
    for c in CFG:
        m, inw = mask_for(f, c)
        t = lab_trades(f, m, c["side"], c["geom"])
        if len(t):
            t["date"] = t.date.astype(str)
            t = t.merge(f[["symbol", "date", "or_range_atr"]].drop_duplicates(["symbol", "date"]), on=["symbol", "date"], how="left")
            ent = f.loc[m].groupby(["symbol", "date"]).first()[["close", "atr_d"]]
            t = t.join(ent, on=["symbol", "date"]).join(c1500.rename("c1500"), on=["symbol", "date"])
            sg = 1 if c["side"] == "long" else -1
            t["drift1500_atr"] = sg * (t.c1500 - t.close) / t.atr_d
            t = t.drop(columns=["close", "atr_d", "c1500"])
            TR[c["key"]].append(t)
            sd = set(zip(t.symbol, t.date))
            cand = f[inw & pd.Series(list(zip(f.symbol, f.date))).isin(sd).to_numpy()]
            pick = cand.groupby(["symbol", "date"]).sample(1, random_state=int(rng.integers(1e9))).index
            rm = np.zeros(len(f), bool); rm[pick] = True
            r = lab_trades(f, rm, c["side"], c["geom"]); r["date"] = r.date.astype(str); RN[c["key"]].append(r)
    print(mth, len(f), flush=True)
    del f

sp = lambda d: "FIT" if d < "2025-09-01" else ("VALIDATE" if d <= "2026-10-31" else "LIVE_OOS")
allT, allR = [], []
UNC = {}
for c in CFG:
    k = c["key"]
    t = pd.concat(TR[k]) if TR[k] else pd.DataFrame(columns=["date", "symbol", "tod", "r", "or_range_atr", "drift1500_atr"])
    t["n_uncapped_day"] = t.groupby("date").symbol.transform("size")
    UNC[k] = len(t)
    t = t.sort_values(["date", "tod", "or_range_atr"], ascending=[True, True, False]).groupby("date").head(CAP)
    t["key"] = k; t["split"] = t.date.map(sp); allT.append(t)
    r = pd.concat(RN[k]) if RN[k] else pd.DataFrame(columns=["date", "symbol", "tod", "r"])
    r = r.merge(t[["date", "symbol"]], on=["date", "symbol"]); r["key"] = k; r["split"] = r.date.map(sp); allR.append(r)
T = pd.concat(allT); R = pd.concat(allR)
T.to_csv(OUT / "trades.csv.gz", index=False); R.to_csv(OUT / "random.csv.gz", index=False)
json.dump(dict(cfg=CFG, uncapped=UNC), open(OUT / "configs.json", "w"), default=str)
print("done", len(T))
