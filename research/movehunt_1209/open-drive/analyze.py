"""Analyse run_od.py output per PREREG.md. Educational only - not financial advice."""
import json
from pathlib import Path
import numpy as np, pandas as pd

PACK = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/pack")
OUT = Path("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/mh/open-drive")
T = pd.read_csv(OUT / "trades.csv.gz"); R = pd.read_csv(OUT / "random.csv.gz")
J = json.load(open(OUT / "configs.json")); CFG = J["cfg"]; UNC = J["uncapped"]
BASE = {"FIT": 0.0318, "VALIDATE": 0.0264, "LIVE_OOS": 0.0246}
B = pd.read_csv(PACK / "big_moves.csv.gz")
B = B[(B.horizon == "h90") & (B["rank"] <= 25)][["date", "split", "side", "symbol", "decision", "extreme", "move_atr"]]
B["date"] = B.date.astype(str)


def stats(x):
    if not len(x):
        return dict(n=0)
    d = x.groupby("date").r.agg(["sum", "mean", "size"]); tot = x.r.sum(); best = d["sum"].idxmax(); top2 = d["sum"].nlargest(2).index
    wo = x[x.date != best].r.mean() if len(d) > 1 else np.nan
    wo2 = x[~x.date.isin(top2)].r.mean() if len(d) > 2 else np.nan
    t = d["mean"].mean() / (d["mean"].std(ddof=1) / np.sqrt(len(d))) if len(d) > 2 else np.nan
    return dict(n=len(x), sessions=len(d), avg_r=round(x.r.mean(), 4), wo_best=round(wo, 4),
                best_share=round(d["sum"].max() / tot, 3) if tot > 0 else None, wo_top2=round(wo2, 4), day_t=round(t, 2))


rows = []
for c in CFG:
    k = c["key"]; t = T[T.key == k]; r = R[R.key == k]
    tb = t.merge(B[B.side == c["side"]], on=["date", "symbol"], how="left", suffixes=("", "_m"))
    row = dict(key=k, setup=c["setup"], side=c["side"], geom=c["geom"], n_uncapped=UNC.get(k, 0))
    for s in ("FIT", "VALIDATE", "LIVE_OOS"):
        st = stats(t[t.split == s]); rs = stats(r[r.split == s])
        for kk, vv in st.items(): row[f"{s}_{kk}"] = vv
        row[f"{s}_rand_avg_r"] = rs.get("avg_r")
        x = tb[tb.split == s]
        row[f"{s}_prec"] = round(x.extreme.notna().mean(), 4) if len(x) else None
        row[f"{s}_prec_lift"] = round(x.extreme.notna().mean() / BASE[s], 2) if len(x) else None
        row[f"{s}_drift1500"] = round(x.drift1500_atr.mean(), 3) if len(x) else None
    cb = pd.concat([t[t.split.isin(["FIT", "VALIDATE"])]])
    row.update({f"COMB_{a}": b for a, b in stats(cb).items()})
    rows.append(row)
S = pd.DataFrame(rows); S.to_csv(OUT / "configs.csv", index=False)


def capture(keys, side):
    t = T[T.key.isin(keys)].sort_values("tod").drop_duplicates(["date", "symbol"])
    out = {}
    for s in ("FIT", "VALIDATE", "LIVE_OOS"):
        b = B[(B.split == s) & (B.side == side)]
        m = b.merge(t[["date", "symbol", "tod"]], on=["date", "symbol"], how="left")
        out[s] = dict(moves=len(b), any=round(m.tod.notna().mean(), 4), in_move=round((m.tod < m.extreme).mean(), 4))
    return out


# finalists (FIT-only selection)
fin = []
for (su, sd), g in S.groupby(["setup", "side"]):
    gg = g[g.FIT_n.fillna(0) >= 100]
    if not len(gg):
        gg = g
    best = gg.sort_values(["FIT_avg_r", "FIT_day_t"], ascending=False).iloc[0]
    fin.append(best)
F = pd.DataFrame(fin)

# live catalogue capture raise
L = pd.read_csv(PACK / "live_capture.csv"); L = L[L.primary_set == True].copy()
L["ext"] = L.extreme.str.replace(":", "").astype(int); L["date"] = L.date.astype(str)
Lf = L[L.date <= "2026-12-03"]
res = {}
for _, f in F.iterrows():
    k = f.key; t = T[T.key == k]
    m = Lf[Lf.side == f.side].merge(t[["date", "symbol", "tod", "r"]], on=["date", "symbol"], how="left")
    hit = m.tod.notna() & (m.tod < m.ext)
    res[k] = dict(live_moves=len(Lf), side_moves=len(m), setup_in=int(hit.sum()), new_vs_live=int((hit & ~m.caught.astype(bool)).sum()),
                  r_on_hits=round(m.loc[hit, "r"].sum(), 2), live_caught=int(Lf.caught.astype(bool).sum()),
                  cap=capture([k], f.side))
pool_keys = {"long": F[F.side == "long"].key.tolist(), "short": F[F.side == "short"].key.tolist()}
pool = {sd: capture(ks, sd) for sd, ks in pool_keys.items()}
# pooled live raise
tp = T[T.key.isin(F.key)].copy(); tp["side"] = tp.key.str.split("|").str[1]
m = Lf.merge(tp[["date", "symbol", "side", "tod"]].sort_values("tod").drop_duplicates(["date", "symbol", "side"]), on=["date", "symbol", "side"], how="left")
hit = m.tod.notna() & (m.tod < m.ext)
pool_live = dict(moves=len(Lf), live_caught=int(Lf.caught.astype(bool).sum()), setups_in=int(hit.sum()),
                 new=int((hit & ~m.caught.astype(bool)).sum()), new_tradable_nonblackout=int((hit & ~m.caught.astype(bool) & ~m.blackout.astype(str).isin(["True", "1"])).sum()))
json.dump(dict(finalists=F.to_dict("records"), live=res, pool=pool, pool_live=pool_live), open(OUT / "summary.json", "w"), indent=1, default=str)
pd.set_option("display.width", 250); pd.set_option("display.max_columns", 60)
print(S[["key", "n_uncapped", "FIT_n", "FIT_avg_r", "FIT_rand_avg_r", "FIT_prec_lift", "VALIDATE_n", "VALIDATE_avg_r", "VALIDATE_rand_avg_r", "VALIDATE_prec_lift", "LIVE_OOS_n", "LIVE_OOS_avg_r"]].to_string())
print(json.dumps(dict(live=res, pool=pool, pool_live=pool_live), indent=1, default=str))
