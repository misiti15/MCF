"""Analyse SE-1..SE-4 trades (run_se.py): money stats per split vs RANDOM, finalists (FIT-only pick), precision / capture vs
the 2-year screen big-move labels, Live catalogue capture lift. Educational only - not financial advice."""
import json
from pathlib import Path
import numpy as np, pandas as pd
OUT = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/short-etb")
PACK = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack")
T = pd.read_csv(OUT / "trades.csv.gz"); R = pd.read_csv(OUT / "random.csv.gz"); C = json.load(open(OUT / "configs.json"))
SPL = ("FIT", "VALIDATE", "LIVE_OOS")


def stats(x):
    if not len(x): return dict(n=0)
    d = x.groupby("date").r.agg(["sum", "mean", "size"]); tot = x.r.sum(); best = d["sum"].idxmax(); top2 = d["sum"].nlargest(2).index
    wo = x[x.date != best].r.mean() if len(d) > 1 else np.nan; wo2 = x[~x.date.isin(top2)].r.mean() if len(d) > 2 else np.nan
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
    return dict(n=len(x), sess=len(d), avg=round(x.r.mean(), 4), wo_best=round(wo, 4), best_share=round(d["sum"].max() / tot, 3) if tot > 0 else None,
                wo_top2=round(wo2, 4), day_t=round(t, 2), tot=round(tot, 1))


P = pd.read_csv(PACK / "precursors.csv.gz", usecols=["symbol", "date", "split", "liquid", "tradable", "shortable_etb", "letf_or_inverse",
                "top25_short_h90", "top25_short_rod", "short_h90_ext", "short_rod_ext", "short_h90_dec", "short_rod_dec"], low_memory=False)
E = pd.read_csv(OUT / "etb_universe.csv")[["symbol", "etb_ok"]]
P = P.merge(E, on="symbol", how="left"); P["etb_ok"] = P.etb_ok.fillna(False).astype(bool)
P = P[P.liquid]; P["top"] = P.top25_short_h90 | P.top25_short_rod
P["univ_trad"] = P.tradable & P.etb_ok; P["univ_allx"] = ~P.letf_or_inverse & P.etb_ok
base = {u: P[P[f"univ_{u}"]].groupby("split").top.mean() for u in ("trad", "allx")}
den_all = P.groupby("split").top.sum(); den_te = P[P.univ_trad].groupby("split").top.sum()
L = T.merge(P[["symbol", "date", "top", "top25_short_h90", "top25_short_rod", "short_h90_ext", "short_rod_ext"]], on=["symbol", "date"], how="left")
L["caught"] = (L.top25_short_h90.fillna(False) & (L.tod < L.short_h90_ext)) | (L.top25_short_rod.fillna(False) & (L.tod < L.short_rod_ext))

rows = []
for c in C["cfg"]:
    k = c["key"]; t = L[L.key == k]; r = R[R.key == k]; row = dict(key=k, setup=c["setup"], uncapped=C["uncapped"][k])
    u = c.get("U", "trad")
    for s in SPL:
        ts = t[t.split == s]; st = stats(ts); rs = stats(r[r.split == s])
        for kk, vv in st.items(): row[f"{s}_{kk}"] = vv
        row[f"{s}_rand_avg"] = rs.get("avg"); row[f"{s}_rand_wo_best"] = rs.get("wo_best")
        row[f"{s}_prec"] = round(ts.top.mean(), 4) if len(ts) else None
        row[f"{s}_lift"] = round(ts.top.mean() / base[u][s], 2) if len(ts) else None
        row[f"{s}_capt_all"] = round(ts.caught.sum() / den_all[s], 4); row[f"{s}_capt_te"] = round(ts.caught.sum() / den_te[s], 4)
        row[f"{s}_caught"] = int(ts.caught.sum())
    fv = t[t.split.isin(["FIT", "VALIDATE"])]; sc = stats(fv)
    row["COMB_avg"] = sc.get("avg"); row["COMB_wo_best"] = sc.get("wo_best"); row["COMB_t"] = sc.get("day_t")
    rows.append(row)
G = pd.DataFrame(rows); G.to_csv(OUT / "grid.csv", index=False)
pd.set_option("display.width", 250)
print(G[["key", "uncapped", "FIT_n", "FIT_avg", "FIT_rand_avg", "FIT_lift", "VALIDATE_n", "VALIDATE_avg", "VALIDATE_rand_avg", "VALIDATE_lift", "LIVE_OOS_n", "LIVE_OOS_avg"]].to_string())
print("base rates", {u: base[u].round(4).to_dict() for u in base}, "den_all", den_all.to_dict(), "den_te", den_te.to_dict())

# finalists: best FIT capped avg R, tie -> more FIT trades
fin = G.sort_values(["setup", "FIT_avg", "FIT_n"], ascending=[True, False, False]).groupby("setup").head(1)
# live catalogue capture (short side, primary_set, dates with frames)
LC = pd.read_csv(PACK / "live_capture.csv"); LC = LC[LC.primary_set.astype(str).eq("True")]
LCs = LC[(LC.side == "short") & (LC.date >= "2026-11-02") & (LC.date <= "2026-12-03")].copy()
LCs["ext"] = LCs.extreme.str.replace(":", "").astype(int)
LCall_dates = LC[(LC.date >= "2026-11-02") & (LC.date <= "2026-12-03")]
out = {}
union = set()
for _, fr in fin.iterrows():
    k = fr.key; t = T[T.key == k]; d = fr.to_dict()
    m = LCs.merge(t[["symbol", "date", "tod"]], on=["symbol", "date"], how="left")
    m["setup_in"] = m.tod.notna() & (m.tod <= m.ext)
    new = m[m.setup_in & ~m.caught.astype(bool)]
    union |= set(zip(new.symbol, new.date))
    d["live_moves_short"] = len(LCs); d["live_moves_all"] = len(LCall_dates); d["live_setup_in"] = int(m.setup_in.sum())
    d["live_new_catches"] = len(new); d["live_new_list"] = sorted(f"{a} {b}" for a, b in zip(new.date, new.symbol))
    d["live_capture_before"] = round(LCall_dates.caught.astype(bool).mean(), 4)
    d["live_capture_lift_pp"] = round(100 * len(new) / len(LCall_dates), 2)
    for s in SPL:
        d[f"{s}_STATS"] = stats(t[t.split == s]); d[f"{s}_RAND"] = stats(R[(R.key == k) & (R.split == s)])
    out[fr.setup] = d
fv_all = T[T.key.isin(fin.key)]
cu = L[L.key.isin(fin.key) & L.caught].drop_duplicates(["symbol", "date"])
out["UNION"] = dict(live_new_catches=len(union), live_capture_lift_pp=round(100 * len(union) / len(LCall_dates), 2),
                    capt_all={s: round(int((cu.split == s).sum()) / den_all[s], 4) for s in SPL},
                    capt_te={s: round(int((cu.split == s).sum()) / den_te[s], 4) for s in SPL})
json.dump(out, open(OUT / "finalists.json", "w"), indent=1, default=str)
for s, d in out.items():
    print("==", s, json.dumps({k: v for k, v in d.items() if not k.endswith("_list")}, default=str)[:3000])
