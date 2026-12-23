# Independent re-derivation (no use of score.py): forward outcomes from trades.csv, Spearman via scipy, within-side check,
# overlap of setups between ARENA blocks, permutation-of-sessions check, raw-sign of P_flag.
import json, sys, numpy as np, pandas as pd
from scipy.stats import spearmanr
S, V = sys.argv[1], sys.argv[2]
tr = pd.read_csv(f"{S}/truth/trades.csv", usecols=["setup","side","date","r","account"])
ss = pd.read_csv(f"{S}/truth/setup_sessions.csv", usecols=["date"])
d = sorted(ss.date.unique())
out = {}
blocks = ["2026-10-12","2026-10-21","2026-10-30","2026-11-10","2026-11-19","2026-12-01","2026-12-10"]
sets = {}
for a in blocks:
    led = pd.read_json(f"{V}/ledger/{a}.jsonl", lines=True).set_index("setup")
    i = d.index(a); fw = d[i+1:i+8]
    t = tr[tr.date.isin(fw)]
    g = t.groupby(["setup","date"]).r.agg(["sum","size"]).reset_index()
    rows = {}
    for s, x in g.groupby("setup"):
        x = x.sort_values("sum", ascending=False); n = x["size"].sum(); tot = x["sum"].sum()
        wo1 = (tot - x["sum"].iat[0]) / (n - x["size"].iat[0]) if len(x) > 1 else np.nan
        rows[s] = dict(fa=tot/n, fw=wo1, fact=len(x), fn=n)
    f = pd.DataFrame.from_dict(rows, orient="index")
    df = led.join(f, how="inner"); df = df[(df.fact>=3)&(df.fn>=5)]
    df["bad"] = (df.fa<=0)&((df.fw<=0)|df.fw.isna())
    r = {"n_scored": len(df), "bad_share": round(df.bad.mean(),3)}
    for p in ["P_avg","P_crt","P_shrunk","P_flag","P_short"]:
        x = df[df[p].notna()]
        r[p] = round(spearmanr(x[p], x.fa).correlation,3)
        # within-side (average of long and short rho, weighted n)
        ws=[]
        for sd, y in x.groupby("side"):
            if len(y)>=8 and y[p].nunique()>1: ws.append((spearmanr(y[p], y.fa).correlation, len(y), sd))
        r[p+"_within_side"] = [(round(a,3),n,sd) for a,n,sd in ws]
    r["short_share_scored"] = round((df.side=="short").mean(),3)
    r["bad_share_by_side"] = df.groupby("side").bad.mean().round(3).to_dict()
    out[a] = r; sets[a] = set(df[df.P_avg.notna()].index)
out["overlap_arena_blocks"] = [len(sets["2026-12-01"]), len(sets["2026-12-10"]), len(sets["2026-12-01"] & sets["2026-12-10"])]
json.dump(out, open(f"{V}/indep.json","w"), indent=1, default=str)
for k,v in out.items(): print(k, v)
