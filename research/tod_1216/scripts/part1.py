"""Part 1: per-setup time of day, Live lots (non-Graveyard accounts) 10-06..12-16, LR8 R after costs."""
import json, sys
import numpy as np, pandas as pd
W = "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216work"
sys.path.insert(0, "/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code")
from mcf.analytics.robust import day_t
t = pd.read_pickle(f"{W}/lots.pkl")
t = t[t.account != "graveyard"].copy()
assign = json.load(open("/tmp/claude-0/-home-user/9c6fc50d-b94d-5471-ba1f-4c82eb058810/scratchpad/tod1216code/docs/live/assignments.json"))
gy_only = set(assign["accounts"]["graveyard"]) - {s for a, ss in assign["accounts"].items() if a != "graveyard" for s in ss}
n = t.groupby("strategy").size()
keep = [s for s in n[n >= 30].index if s not in gy_only]
t = t[t.strategy.isin(keep)].copy()
m = t.entry_time_et.dt.hour * 60 + t.entry_time_et.dt.minute
t["hh"] = (m // 30 * 30).map(lambda v: f"{v // 60:02d}:{v % 60:02d}")
t["b3"] = np.select([m < 630, m < 750], ["open-10:30", "10:30-12:30"], "12:30-close")
t.to_pickle(f"{W}/lots_p1.pkl")

def stats(x):
    d = x.groupby("date")["r"].agg(["size", "sum", "mean"])
    tot = x.r.sum(); n = len(x)
    bd = d["sum"].idxmax() if len(d) else None
    exb = (tot - d.loc[bd, "sum"]) / (n - d.loc[bd, "size"]) if len(d) > 1 and n > d.loc[bd, "size"] else np.nan
    return {"n": n, "days": len(d), "total_r": tot, "avg_r": tot / n if n else np.nan, "avg_wo_best_day": exb,
            "best_day_share": (d["sum"].max() / tot) if tot > 0 else np.nan, "day_t": day_t(d["mean"]) if len(d) > 2 else 0.0}

def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 3 or len(b) < 3:
        return np.nan
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return (a.mean() - b.mean()) / se if se > 0 else np.nan

rows, hh_rows = [], []
for s, x in t.groupby("strategy"):
    al = stats(x)
    side = "short" if x.side.mean() < 0 else "long"
    for b, y in x.groupby("b3"):
        st = stats(y); rest = x[x.b3 != b]
        st.update(setup=s, side=side, bucket=b, setup_n=al["n"], setup_avg=al["avg_r"],
                  rest_avg=rest.r.mean() if len(rest) else np.nan,
                  vs_rest_day_t=welch(y.groupby("date").r.mean(), rest.groupby("date").r.mean()))
        rows.append(st)
    for h, y in x.groupby("hh"):
        st = stats(y); st.update(setup=s, side=side, half_hour=h); hh_rows.append(st)
B = pd.DataFrame(rows)[["setup", "side", "setup_n", "setup_avg", "bucket", "n", "days", "total_r", "avg_r", "avg_wo_best_day",
                       "best_day_share", "day_t", "rest_avg", "vs_rest_day_t"]]
H = pd.DataFrame(hh_rows)[["setup", "side", "half_hour", "n", "days", "total_r", "avg_r", "avg_wo_best_day", "best_day_share", "day_t"]]
B.round(4).to_csv(f"{W}/p1_setup_bucket.csv", index=False); H.round(4).to_csv(f"{W}/p1_setup_halfhour.csv", index=False)

# book-wide by bucket and by half-hour (all these setups), with pre/post ARENA split
def agg(g):
    s = stats(g); return pd.Series(s)
bk = t.groupby("b3").apply(agg); hh = t.groupby("hh").apply(agg)
bk_era = t.assign(era=np.where(t.date >= "2026-12-02", "ARENA 12-02..12-16", "10-06..12-01")).groupby(["era", "b3"]).apply(agg)
bk.round(3).to_csv(f"{W}/p1_book_bucket.csv"); hh.round(3).to_csv(f"{W}/p1_book_halfhour.csv"); bk_era.round(3).to_csv(f"{W}/p1_book_bucket_era.csv")
print(len(keep), len(t)); print(bk.round(3)); print(bk_era.round(3)); print(hh.round(3))

# within-setup midday verdicts
mid = B[B.bucket == "10:30-12:30"].copy()
bar = (mid.days >= 15) & (mid.n >= 30)
clear = bar & (mid.day_t <= -1.5) & (mid.vs_rest_day_t <= -1.5) & (mid.avg_wo_best_day < 0)
print("setups", len(B.setup.unique()), "with midday trades", len(mid), "meet bar", bar.sum(),
      "midday worse than rest", (mid.avg_r < mid.rest_avg).sum(), "vs_rest t<=-1.5", (mid.vs_rest_day_t <= -1.5).sum(),
      "midday day t<=-1.5", (mid.day_t <= -1.5).sum(), "clear", clear.sum())
for b in B.bucket.unique():
    z = B[B.bucket == b]; zb = (z.days >= 15) & (z.n >= 30)
    print(b, "n setups", len(z), "bar", zb.sum(), "neg day_t<=-1.5", ((z.day_t <= -1.5)).sum(), "w/ bar", (zb & (z.day_t <= -1.5) & (z.vs_rest_day_t <= -1.5) & (z.avg_wo_best_day < 0)).sum(),
          "pos day_t>=1.5", (z.day_t >= 1.5).sum(), "worse than rest share", round((z.avg_r < z.rest_avg).mean(), 2))
mid[clear].sort_values("vs_rest_day_t").to_csv(f"{W}/p1_clear_midday.csv", index=False)
print(mid[clear].sort_values("vs_rest_day_t")[["setup", "n", "days", "avg_r", "avg_wo_best_day", "day_t", "rest_avg", "vs_rest_day_t"]].to_string())
