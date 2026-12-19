"""Live check: arena LONG trades (journals run_id 1, LR8 basis) entered at/after the decision time, state days vs not.
Educational only - not financial advice."""
import numpy as np, pandas as pd
from mcf.report.daily_post import _journal, ACCOUNTS
from mcf.costs import with_cost_r
W = "<scratch>/work/studyB"
fr = []
for k, name, br, _ in ACCOUNTS:
    db = _journal(br)
    if db is None: print("missing", br); continue
    df = pd.read_sql("SELECT * FROM trades WHERE run_id = 1 AND exit_time IS NOT NULL AND date >= '2026-10-01'", db)
    df["acct"] = name; fr.append(df)
T = pd.concat(fr, ignore_index=True)
T = with_cost_r(T)
T["R"] = pd.to_numeric(T["r_multiple"], errors="coerce")
et = pd.to_datetime(T["entry_time"], utc=True, format="mixed").dt.tz_convert("America/New_York")
T["hm"] = et.dt.hour * 100 + et.dt.minute
T = T[(T.side == 1) & T.R.notna() & (T.acct != "Graveyard")]
S = pd.concat([pd.read_csv(f"{W}/states.csv"), pd.read_csv(f"{W}/states_live.csv")])
S = S[S.sym == "SPY"].drop_duplicates("date", keep="last")
DEC = dict(S1=1000, S2=950, S3=950, S4=1000, S5=1030, S6=950)
def dt(a): return a.mean() / (a.std(ddof=1) / np.sqrt(len(a))) if len(a) > 2 else np.nan
rows = []
print("long trades", len(T), "days", T.date.nunique(), "accounts", T.acct.nunique(), "first", T.date.min(), "last", T.date.max())
for s, d in DEC.items():
    x = T[T.hm >= d].merge(S[["date", s]], on="date")
    for flag, g in x.groupby(s):
        day = g.groupby("date").R.sum()
        dmean = g.groupby("date").R.mean()
        best = day.idxmax()
        rows.append(dict(state=s, decision=d, state_day=bool(flag), days=len(day), trades=len(g), avg_R=g.R.mean(),
            avg_wo_best_day=g[g.date != best].R.mean(), best_share=day.max() / day.sum() if day.sum() > 0 else np.nan,
            day_t=dt(dmean), total_R=g.R.sum()))
R = pd.DataFrame(rows); R.to_csv(f"{W}/results_live.csv", index=False)
pd.set_option("display.width", 200); print(R.round(3).to_string())
x = T[T.hm >= 950]; print("all long >=09:50", len(x), round(x.R.mean(), 3))
