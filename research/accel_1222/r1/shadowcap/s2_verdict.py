import sys, json
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import pandas as pd, numpy as np, truth
from scipy.stats import spearmanr
T = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/"
tr = pd.read_csv(T+"trades.csv"); sh = pd.read_csv(T+"shadow_trades.csv"); ses = pd.read_csv(T+"shadow_sessions.csv")
sh = sh[sh["mode"]=="of_live"]; ses = ses[ses["mode"]=="of_live"]
keys = set(zip(ses.setup, ses.date, ses.account))
tr = tr[[k in keys for k in zip(tr.setup, tr.date, tr.account)]]
sp = truth.split()["by_setup"]; part = {s:"test" for s in sp["test"]} | {s:"fit" for s in sp["fit"]}
def rec(df, col):
    g = df.groupby(["setup","date"])[col].agg(["sum","size"]).reset_index()
    out = {}
    for s, x in g.groupby("setup"):
        n = x["size"].sum(); tot = x["sum"].sum(); best = x["sum"].max()
        wob = (tot-best)/(n - x.loc[x["sum"].idxmax(),"size"]) if n - x.loc[x["sum"].idxmax(),"size"] > 0 else np.nan
        out[s] = dict(n=n, act=len(x), avg=tot/n, wob=wob)
    return pd.DataFrame(out).T
def compare(lo, hi, label):
    L = rec(tr[(tr.date>=lo)&(tr.date<=hi)], "r"); S = rec(sh[(sh.date>=lo)&(sh.date<=hi)], "r_shadow")
    m = L.join(S, lsuffix="_L", rsuffix="_S", how="inner")
    m = m[(m.n_L>=20)&(m.act_L>=8)].copy()
    m["bad_L"] = (m.avg_L<=0)&(m.wob_L.fillna(0)<=0); m["bad_S"] = (m.avg_S<=0)&(m.wob_S.fillna(0)<=0)
    m["part"] = [part.get(s,"none") for s in m.index]
    res = {}
    for p, x in [("all", m), ("fit", m[m.part=="fit"]), ("TEST", m[m.part=="test"])]:
        if len(x) < 3: continue
        nb = x.bad_L.sum(); ng = (~x.bad_L).sum()
        res[p] = dict(setups=len(x), live_bad=int(nb), live_notbad=int(ng),
            agree=round(float((x.bad_L==x.bad_S).mean()),3),
            bad_recall=round(float((x.bad_S&x.bad_L).sum()/nb),3) if nb else None,
            notbad_called_bad=f"{int((x.bad_S&~x.bad_L).sum())}/{int(ng)}",
            spearman_avg=round(float(spearmanr(x.avg_L,x.avg_S)[0]),3),
            mean_diff_avgR=round(float((x.avg_S-x.avg_L).mean()),4),
            shadow_trades_per_live=round(float(x.n_S.sum()/x.n_L.sum()),3),
            shadow_act_per_live=round(float(x.act_S.sum()/x.act_L.sum()),3))
        if p=="TEST":
            res[p]["disagree_list"] = [(s, round(r.avg_L,3), round(r.avg_S,3)) for s, r in x[x.bad_L!=x.bad_S].iterrows()]
    print(label, json.dumps(res, indent=0, default=str)); m.to_csv(f"{sys.argv[1]}/s2_{label}.csv"); return res
out = {"window_1117_1221": compare("2026-11-17","2026-12-21","window")}
# OOT prediction
def avg(df, col, lo, hi):
    d = df[(df.date>=lo)&(df.date<=hi)].groupby("setup")[col].agg(["mean","size"]); return d
Lf = avg(tr,"r","2026-11-17","2026-12-01"); Sf = avg(sh,"r_shadow","2026-11-17","2026-12-01"); Lt = avg(tr,"r","2026-12-02","2026-12-21")
m = Lf.join(Sf, lsuffix="_Lf", rsuffix="_Sf").join(Lt.rename(columns={"mean":"mean_Lt","size":"size_Lt"}))
m = m[(m.size_Lf>=10)&(m.size_Lt>=10)&m.mean_Sf.notna()]
o = {}
for p, x in [("all", m), ("TEST", m[[part.get(s)=="test" for s in m.index]]), ("fit", m[[part.get(s)=="fit" for s in m.index]])]:
    o[p] = dict(setups=len(x), rho_live_fit_to_live_test=round(float(spearmanr(x.mean_Lf,x.mean_Lt)[0]),3),
                rho_shadow_fit_to_live_test=round(float(spearmanr(x.mean_Sf,x.mean_Lt)[0]),3))
print("OOT", o); out["oot_prediction"] = o
json.dump(out, open(sys.argv[1]+"/s2_summary.json","w"), indent=1, default=str)
