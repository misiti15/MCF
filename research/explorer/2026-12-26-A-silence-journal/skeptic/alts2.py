"""Share of silent seats' reasons each option gets right, counted from saved files (seats_rig_repaired, truth, base generated logs, A11). No new run."""
import pandas as pd, json, re
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"
R="/home/user/mcf-research/research/explorer/2026-12-26-A-silence-journal"
z=pd.read_pickle(S+"/skeptic/z.pkl"); z=z[z.a11.notna()&~z.a11.str.startswith("5")].copy()
q0=pd.read_csv(R+"/score/seats.csv.gz")[["account","date","seat","n"]].rename(columns={"n":"n0"})
z=z.merge(q0,on=["account","date","seat"])
want=lambda a: 2 if a[0]=="0" else 5 if a[0]=="1" else 11
z["want"]=z.a11.map(want)
t=pd.read_csv(R+"/truth/truth.csv.gz"); tk=set(zip(t.account,t.date,t.setup))
old=set(); olds=0; oldbar=set()
D=z[["account","date"]].drop_duplicates()
for a,d in D.itertuples(index=False):
    g=pd.read_csv(f"{S}/rig/base/{a}_{d}/generated.csv.gz")
    if a+d==D.iloc[0].account+D.iloc[0].date: print(g.columns.tolist(), g.head(3).to_string())
    globals().setdefault("G",{})[(a,d)]=g
def score(col,name):
    ok=(z[col]==z.want); s=z.want.eq(5)
    print(f"{name:70s} right {ok.sum()}/{len(z)} = {100*ok.mean():.1f}%   missed days {int((ok&s).sum())}/8   half-day {int((ok&z.want.eq(2)).sum())}/14   plain {int((ok&z.want.eq(11)).sum())}/{int(z.want.eq(11).sum())}")
cal=z.want.eq(2)   # known from the calendar and the setup's window alone (checked: A11 class 0 is a calendar rule)
z["always"]=11; score("always","always 'no trigger'")
z["cal"]=[2 if c else 11 for c in cal]; score("cal","calendar + always 'no trigger'")
z["pickle"]=0
z["off"]=[2 if c else 5 if (a,d,s) in tk else 11 for c,a,d,s in zip(cal,z.account,z.date,z.seat)]; score("off","nightly offline recompute (truth list) + calendar")
score("n0","prototype, first score"); score("n","prototype, rig repaired")
z.to_pickle(S+"/skeptic/z2.pkl")
print("---- one log line at the old-bar drop (generated.csv.gz of the UNPATCHED runs, ever_fresh = 0)")
rows=[]
for (a,d),g in G.items():
    for r in g[g.ever_fresh==0].itertuples(): rows.append((a,d,r.setup,r.symbol,r.bar))
L=pd.DataFrame(rows,columns=["account","date","setup","symbol","bar"])
sb=set(zip(L.account,L.date,L.setup))
z["one"]=[2 if c else 5 if (a,d,s) in sb else 11 for c,a,d,s in zip(cal,z.account,z.date,z.seat)]; score("one","one log line + calendar")
t["bar"]=t.decision_minute
T=set(zip(t.account,t.date,t.setup,t.symbol,t.bar)); K=set(zip(L.account,L.date,L.setup,L.symbol,L.bar))
print("one line vs truth: found",len(T&K),"of",len(T),"false",len(K-T)); print("not found",sorted(T-K))
print(z[(z.one!=z.want)][["account","date","seat","a11","one"]].to_string())
m=pd.read_csv(R+"/../2026-12-26-A-no-signal-day/t2_trace/missed_days_final.csv"); print("A11 missed name+bar found by one line:",[(r.account,r.date,r.symbol,r.deciding_minute,(r.account,r.date,r.setup,r.symbol,r.deciding_minute) in K,(r.account,r.date,r.setup,r.symbol,r.deciding_minute) in T) for r in m.itertuples() if (r.account,r.date) in G])
