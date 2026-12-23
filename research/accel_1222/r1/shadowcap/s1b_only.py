import sys
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth")
import pandas as pd, numpy as np, truth, json
T = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/accel/truth/"
F = sys.argv[1]
seats = pd.read_csv(F+"/s4_shadow_seats.csv"); o = seats[(seats["mode"]=="only")&(seats.account=="testing2")][["day","strategy"]].drop_duplicates()
keys = set(zip(o.strategy, o.day))
tr = pd.read_csv(T+"trades.csv"); sh = pd.read_csv(T+"shadow_trades.csv")
sh = sh[(sh["mode"]=="only")&(sh.account=="testing2")]
L = tr[[k in keys for k in zip(tr.setup, tr.date)]].copy(); S = sh[[k in keys for k in zip(sh.setup, sh.date)]].copy()
for d in (L, S):
    t = pd.to_datetime(d.entry_time); d["m"] = t.dt.hour*60 + t.dt.minute
L["side_i"] = np.where(L.side.astype(str).isin(["short","-1"]), -1, 1); S["side_i"] = S.side.astype(int)
# greedy match +-2 min
Sg = {k: g for k, g in S.groupby(["setup","date","symbol","side_i"])}
used=set(); pairs=[]
for i, r in L.iterrows():
    g = Sg.get((r.setup, r.date, r.symbol, r.side_i))
    if g is None: continue
    c = g[(~g.index.isin(used)) & ((g.m - r.m).abs() <= 2)]
    if len(c):
        j = (c.m - r.m).abs().idxmin(); used.add(j); pairs.append((i, j))
sp = truth.split()["by_setup"]; tst = set(sp["test"])
res = {}
for nm, f in [("all", lambda s,d: True), ("bysetup_TEST", lambda s,d: s in tst), ("bysetup_fit", lambda s,d: s not in tst),
              ("oot_TEST_1202+", lambda s,d: d >= "2026-12-02"), ("oot_fit_<1202", lambda s,d: d < "2026-12-02")]:
    Lm = L[[f(s,d) for s,d in zip(L.setup,L.date)]]; Sm = S[[f(s,d) for s,d in zip(S.setup,S.date)]]
    pp = [(i,j) for i,j in pairs if i in Lm.index]
    bias = [S.loc[j,"r_shadow"] - L.loc[i,"r"] for i,j in pp]
    res[nm] = dict(setup_sessions=len({k for k in keys if f(*k)}), live_trades=len(Lm), only_trades=len(Sm), matched=len(pp),
                   match=round(len(pp)/len(Lm),3) if len(Lm) else None, extra=round((len(Sm)-len(pp))/len(Sm),3) if len(Sm) else None,
                   bias_r=round(float(np.mean(bias)),4) if bias else None,
                   live_r=round(float(Lm.r.sum()),1), only_r=round(float(Sm.r_shadow.sum()),1))
    print(nm, res[nm])
json.dump(res, open(F+"/s1b_only_summary.json","w"), indent=1)
