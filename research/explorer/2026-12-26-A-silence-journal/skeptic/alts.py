import pandas as pd, json
S="/tmp/claude-0/-home-user-MCF/c478fa22-61fc-5bfc-9ed0-90fb08d322a1/scratchpad"
q=pd.read_csv("score/seats_rig_repaired.csv.gz"); q0=pd.read_csv("score/seats.csv.gz")
t=pd.read_csv("truth/truth.csv.gz")
M=pd.read_csv("../2026-12-26-A-no-signal-day/t2_trace/missed_days_final.csv")
mc=json.load(open("score/miss_check.json")); print(type(mc), str(mc)[:900])
q["agree"]=q.agree.astype(str)
z=q[q.silent_replay&q.silent_live]; print("silent both",len(z)); print(z.groupby(["a11","n"],dropna=False).size())
z.to_pickle(S+"/skeptic/z.pkl")
